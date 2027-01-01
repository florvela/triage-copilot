"""Run retrieval experiments defined in experiments.json.

    python -m app.eval.retrieval_benchmark.run control
    python -m app.eval.retrieval_benchmark.run embeddings rerankers depth --publish

Each experiment writes results/retrieval_benchmark/<date>_<name>/ with summary.md, metrics.json,
per_query.csv and log.txt (everything printed). See docs/RETRIEVAL_BENCHMARK.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import platform
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

from app.adapters.local.corpus_loader import parse_document
from app.eval import metrics
from app.eval.retrieval_benchmark.models import Models
from app.eval.retrieval_benchmark.publish import publish
from triage_copilot.graph.build import build_corpus_graph
from triage_copilot.graph.retriever import graph_candidate_chunk_ids
from triage_copilot.rag.bm25_index import BM25Index, tokenize
from triage_copilot.rag.chunking import chunk_sections
from triage_copilot.rag.fusion import reciprocal_rank_fusion

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RESULTS = REPO / "results" / "retrieval_benchmark"
METRICS = ("Recall@5", "nDCG@5", "MRR", "Hit@5", "Recall@10", "Hit@10")
TAGS = {"base": ("correct",), "mitre": ("correct", "predicted", "wrong"), "aws": ("source", "predicted")}
# What the system does today: technique filter + graph to investigate, source filter to remediate.
PRODUCTION = {"base": "filter_post_graph:correct", "mitre": "filter_post_graph:correct", "aws": "filter_post:source"}
# Reported values (Recall@5, nDCG@5, MRR). MRR after re-ranking was reported on a list cut to 10 chunks.
REPORTED = {
    ("none", "rrf"): (0.5667, 0.4822, 0.5433),
    ("none", "filter_post:correct"): (0.9167, 0.8660, 0.9000),
    ("none", "filter_post_graph:correct"): (1.0, 0.8842, 0.8500),
    ("msmarco-minilm", "rrf"): (0.5167, 0.3861),
    ("msmarco-minilm", "filter_post:correct"): (0.9167, 0.8274),
    ("msmarco-minilm", "filter_post_graph:correct"): (1.0, 0.8740),
}


class Dataset:
    """Corpus, queries and everything that does not depend on a model."""

    def __init__(self, name: str, cfg: dict):
        self.name = name
        own, extra = REPO / "corpus", REPO / "corpus_experimento2"
        mine = [p for p in own.rglob("*.md") if "mitre" not in p.relative_to(own).parts]
        rest = list((extra / "mitre" if name == "base" else extra).rglob("*.md"))
        # Same order as a single corpus folder, so ties resolve the same way.
        order = [(p.relative_to(own).parts, p) for p in mine] + [(p.relative_to(extra).parts, p) for p in rest]
        self.paths = [p for _, p in sorted(order)]
        sections = [s for p in self.paths for s in parse_document(p)]
        if name == "base":
            self.queries = json.loads((REPO / "src/app/eval/goldens.json").read_text(encoding="utf-8"))
        else:
            self.queries = [json.loads(line) for line in open(HERE / f"data/queries_{name}.jsonl", encoding="utf-8")]
        self.texts = [q["query"] for q in self.queries]
        self.chunks = chunk_sections(sections, cfg["chunking"]["max_tokens"], cfg["chunking"]["overlap"])
        self.by_id = {c.id: c for c in self.chunks}
        self.ids = [c.id for c in self.chunks]
        self.words = {c.id: len(c.text.split()) for c in self.chunks}
        self.graph = build_corpus_graph(sections)
        self.by_technique: dict[str, set[str]] = {}
        for c in self.chunks:
            for t in c.tecnicas:
                self.by_technique.setdefault(t, set()).add(c.id)
        self.guidance = {c.id for c in self.chunks if c.metadata["fuente"] in ("playbook", "runbook")}
        bm25 = BM25Index(self.chunks, cache_dir=None)._bm25
        self.bm25 = [np.argsort(-bm25.get_scores(tokenize(t)), kind="stable") for t in self.texts]
        self.relevant = [set(q["relevant_docs"]) for q in self.queries]
        self.unjudged = [set(q.get("dudosos", ())) for q in self.queries]
        self.groups: dict[str, list[int]] = {}
        for i, q in enumerate(self.queries):
            self.groups.setdefault(q.get("grupo", name), []).append(i)
        self._graph_cache: dict = {}

    def graph_ids(self, i: int, techniques: list[str], cfg: dict) -> list[str]:
        key = (i, tuple(techniques))
        if key not in self._graph_cache:
            self._graph_cache[key] = graph_candidate_chunk_ids(
                self.graph, self.chunks, self.texts[i], techniques, hops=cfg["graph"]["hops"], top=cfg["graph"]["top"]
            )
        return self._graph_cache[key]


def strategies_for(wanted, dataset: str) -> list[str]:
    if wanted == "all":
        kinds = ("filter_post", "filter_post_graph", "filter_pre", "boost")
        return ["bm25", "dense", "rrf"] + [
            f"{k}:{t}" for t in TAGS[dataset] for k in kinds if not (t == "source" and k == "filter_post_graph")
        ]
    return list(dict.fromkeys(PRODUCTION[dataset] if s == "production" else s for s in wanted))


def rank(data: Dataset, dense: list[np.ndarray], strategy: str, top: int, cfg: dict) -> list[list[str]]:
    """Ranked chunk ids per query."""
    rrf_k = cfg["retrieval"]["rrf_k"]
    fuse = lambda lists: [x for x, _ in reciprocal_rank_fusion(lists, rrf_k)]
    kind, _, tag = strategy.partition(":")
    out = []
    for i, query in enumerate(data.queries):
        orders = (data.bm25[i], dense[i])
        base = [[data.ids[j] for j in o[:top]] for o in orders]
        if kind in ("bm25", "dense"):
            out.append(base[kind == "dense"])
            continue
        rrf = fuse(base)
        if kind == "rrf":
            out.append(rrf)
            continue
        if tag == "source":
            techniques, allow = [], data.guidance
        else:
            if tag == "correct":
                techniques = query["tecnicas"]
            elif tag == "wrong":
                techniques = query["wrong"]
            else:  # technique of the first MITRE page found without a filter
                techniques = next(([data.by_id[x].tecnicas[0]] for x in rrf if data.by_id[x].metadata["fuente"] == "mitre"), [])
            allow = set().union(*(data.by_technique.get(t, set()) for t in techniques))
        post = [[x for x in ids if x in allow] for ids in base]
        if kind == "filter_post":
            ranked = fuse(post)
        elif kind == "filter_post_graph":
            ranked = fuse(post + [[x for x in data.graph_ids(i, techniques, cfg) if x in allow]])
        else:
            pre = []
            for o in orders:
                ids = []
                for j in o:
                    if data.ids[j] in allow:
                        ids.append(data.ids[j])
                        if len(ids) == top:
                            break
                pre.append(ids)
            if kind == "filter_pre":
                ranked = fuse(pre)
            else:  # boost: nothing is dropped, tagged chunks get the equivalent of one more first place
                scores = dict(reciprocal_rank_fusion(base + pre, rrf_k))
                ranked = sorted(scores, key=lambda x: -(scores[x] + (1 / (rrf_k + 1) if x in allow else 0)))
        out.append(ranked or rrf)  # an empty filter falls back to no filter
    return out


def score_docs(data: Dataset, ranked: list[list[str]]) -> dict[str, np.ndarray]:
    rows = []
    for i, ids in enumerate(ranked):
        docs = [d for d in dict.fromkeys(data.by_id[x].doc_id for x in ids) if d not in data.unjudged[i]]
        rel = data.relevant[i]
        rows.append((metrics.recall_at_k(docs, rel, 5), metrics.ndcg_at_k(docs, rel, 5), metrics.mrr(docs, rel), float(bool(rel & set(docs[:5]))),
                     metrics.recall_at_k(docs, rel, 10), float(bool(rel & set(docs[:10])))))
    return dict(zip(METRICS, np.array(rows, dtype=float).T))


def score_context(data: Dataset, ranked: list[list[str]], n: int, cap: int) -> dict[str, np.ndarray]:
    """What reaches the LLM with top_final=n: at most ``cap`` chunks per document, as in production."""
    rows = []
    for i, ids in enumerate(ranked):
        per_doc: dict[str, int] = {}
        kept = []
        for x in ids:
            doc = data.by_id[x].doc_id
            if per_doc.get(doc, 0) < cap:
                per_doc[doc] = per_doc.get(doc, 0) + 1
                kept.append(x)
                if len(kept) == n:
                    break
        found = data.relevant[i] & set(per_doc)
        rows.append((len(found) / len(data.relevant[i]), float(bool(found)), len(per_doc), sum(data.words[x] for x in kept)))
    return dict(zip(("recall", "hit", "documents", "words"), np.array(rows, dtype=float).T))


def bootstrap(data: Dataset, idx: list[int]):
    """95% interval. AWS alerts that share an answer are resampled together: they are not independent."""
    idx = np.array(idx)
    keys = [tuple(sorted(data.relevant[i])) if data.name == "aws" else int(i) for i in idx]
    position = {k: n for n, k in enumerate(dict.fromkeys(keys))}
    cluster = np.array([position[k] for k in keys])
    sizes = np.bincount(cluster)
    sample = np.random.default_rng(0).integers(0, len(sizes), (10000, len(sizes)))
    total = sizes[sample].sum(1)

    def summary(values: np.ndarray) -> dict:
        means = np.bincount(cluster, values[idx])[sample].sum(1) / total
        return {"mean": round(float(values[idx].mean()), 4), "ci95": [round(float(v), 4) for v in np.percentile(means, [2.5, 97.5])]}

    return summary


def table(header: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header), *("| " + " | ".join(map(str, r)) + " |" for r in rows), ""]


def cell(s: dict, sign: str = "") -> str:
    return f"{s['mean']:{sign}.3f} [{s['ci95'][0]:{sign}.3f}, {s['ci95'][1]:{sign}.3f}]"


def run_experiment(name: str, catalog: dict, cfg: dict, models: Models, datasets: dict, out: Path) -> None:
    exp, start = catalog["experiments"][name], time.time()
    tops, caps = exp.get("top_retrieve", [cfg["retrieval"]["top_retrieve"]]), exp.get("per_doc_cap", [cfg["retrieval"]["per_doc_cap"]])
    git = lambda *c: subprocess.run(["git", "-C", str(REPO), *c], capture_output=True, text=True).stdout.strip()
    versions = {}
    for package in ("torch", "sentence_transformers", "transformers"):
        versions[package] = __import__(package).__version__
    import torch

    meta = {"experiment": name, "about": exp["about"], "date": time.strftime("%Y-%m-%d %H:%M:%S"), "commit": git("rev-parse", "HEAD"),
            "uncommitted_code": bool(git("status", "--porcelain", "src", "config")), "python": platform.python_version(), **versions,
            "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"}
    md = [f"# Retrieval benchmark: {name}", "", exp["about"], "", *(f"- {k}: {v}" for k, v in meta.items() if k not in ("experiment", "about")), ""]
    report, per_query = {"run": meta, "definition": exp, "sets": {}}, []
    for set_name in exp["sets"]:
        if set_name not in datasets:
            print(f"  loading {set_name}", flush=True)
            datasets[set_name] = Dataset(set_name, cfg)
        data = datasets[set_name]
        print(f"  {set_name}: {len(data.paths)} documents, {len(data.chunks)} chunks, {len(data.queries)} queries", flush=True)
        strategies = strategies_for(exp["strategies"], set_name)
        ranked = {}
        for emb in exp["embeddings"]:
            M, Q = models.embed(emb, [c.text for c in data.chunks], data.texts)
            dense = [np.argsort(-(M @ q), kind="stable") for q in Q]
            for top in tops:
                for s in strategies:
                    ranked[emb, "none", top, s] = rank(data, dense, s, top, cfg)
        candidates = dict(ranked)
        pairs = {(data.texts[i], data.by_id[x].text) for v in candidates.values() for i, ids in enumerate(v) for x in ids}
        for rr in exp["rerankers"]:
            if rr == "none":
                continue
            scores = models.rerank(rr, pairs)
            for (emb, _, top, s), v in candidates.items():
                ranked[emb, rr, top, s] = [
                    sorted(ids, key=lambda x: -scores[data.texts[i], data.by_id[x].text]) for i, ids in enumerate(v)
                ]
        if "none" not in exp["rerankers"]:
            ranked = {k: v for k, v in ranked.items() if k[1] != "none"}
        docs = {k: score_docs(data, v) for k, v in ranked.items()}
        for k, v in docs.items():
            for i in range(len(data.queries)):
                top5 = list(dict.fromkeys(data.by_id[x].doc_id for x in ranked[k][i]))[:5]
                per_query.append([set_name, data.queries[i].get("grupo", ""), data.queries[i].get("id", i), *k, *(round(float(v[m][i]), 4) for m in METRICS), " ".join(top5)])
        first = next(iter(docs))
        for group, idx in data.groups.items():
            stat = bootstrap(data, idx)
            entry = {"queries": len(idx), "ranking": [], "context": []}
            md += [f"## {group} ({len(idx)} queries)", "", "Document ranking, mean and 95% interval. The last column is the paired nDCG@5 difference with the first row"
                   " of the same strategy; if its interval includes 0, the difference may be chance.", ""]
            rows = []
            for k, v in docs.items():
                reference = next(r for r in docs if r[3] == k[3]) if len(strategies) < 5 else first
                item = dict(zip(("embedding", "reranker", "top_retrieve", "strategy"), k)) | {m: stat(v[m]) for m in METRICS}
                item["nDCG@5_vs_first"] = None if k == reference else stat(v["nDCG@5"] - docs[reference]["nDCG@5"])
                entry["ranking"].append(item)
                rows.append([*k, *(cell(item[m]) for m in METRICS), cell(item["nDCG@5_vs_first"], "+") if k != reference else "(reference)"])
            md += table(["embedding", "re-ranker", "top_retrieve", "strategy", *METRICS, "Δ nDCG@5"], rows)
            production = {k: v for k, v in ranked.items() if k[3] == PRODUCTION[set_name]}
            if production:
                md += ["Evidence that reaches the LLM for each `top_final` (chunks), with today's strategy. Δ is the paired recall gain over the previous row.", ""]
                rows = []
                for k, v in production.items():
                    for cap in caps:
                        previous = None
                        for n in catalog["top_final"]:
                            c = score_context(data, v, n, cap)
                            gain = None if previous is None else stat(c["recall"] - previous)
                            item = dict(zip(("embedding", "reranker", "top_retrieve", "strategy"), k)) | {"per_doc_cap": cap, "top_final": n}
                            item |= {"recall": stat(c["recall"]), "hit": stat(c["hit"]), "recall_gain": gain,
                                     "documents": round(float(c["documents"][idx].mean()), 1), "words": round(float(c["words"][idx].mean()))}
                            entry["context"].append(item)
                            rows.append([*k[:3], cap, n, cell(item["recall"]), cell(gain, "+") if gain else "", cell(item["hit"]), item["documents"], item["words"]])
                            previous = c["recall"]
                md += table(["embedding", "re-ranker", "top_retrieve", "per_doc_cap", "top_final", "recall", "Δ recall", "hit", "documents", "words"], rows)
            report["sets"][group] = entry
        if set_name == "base":
            rows = []
            for (emb, rr, top, s), v in docs.items():
                for m, expected in zip(METRICS, REPORTED.get((rr, s), ())):
                    got = float(v[m].mean())
                    rows.append([rr, s, m, f"{expected:.4f}", f"{got:.4f}", "OK" if abs(got - expected) < 0.0002 else "DIFFERENT"])
            md += ["## Check against the reported numbers", "", *table(["re-ranker", "strategy", "metric", "reported", "now", ""], rows)]
            print("  check against the report:", "OK" if all(r[-1] == "OK" for r in rows) else "DIFFERENT, see summary.md", flush=True)
    report["run"]["seconds"] = round(time.time() - start)
    (out / "metrics.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(out / "per_query.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["set", "group", "query", "embedding", "reranker", "top_retrieve", "strategy", *METRICS, "top5"])
        writer.writerows(per_query)
    print("\n".join(md))


class Tee:
    """Print to the screen and to the log file."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for s in self.streams:
            s.write(text)
        return len(text)

    def flush(self):
        for s in self.streams:
            s.flush()


def main() -> None:
    catalog = json.loads((HERE / "experiments.json").read_text(encoding="utf-8"))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("experiments", nargs="+", choices=list(catalog["experiments"]))
    ap.add_argument("--publish", action="store_true", help="commit and push the results when each experiment ends (needs GITHUB_TOKEN)")
    args = ap.parse_args()
    cfg = json.loads((REPO / "config/config.json").read_text())
    models, datasets, failed = Models(catalog, REPO / ".models" / "benchmark_cache"), {}, False
    for name in args.experiments:
        out = RESULTS / f"{time.strftime('%Y%m%d-%H%M%S')}_{name}"
        out.mkdir(parents=True)
        screen = sys.stdout
        with open(out / "log.txt", "w", encoding="utf-8") as log:
            sys.stdout = Tee(screen, log)
            try:
                print(f"== {name} -> {out.relative_to(REPO)}", flush=True)
                run_experiment(name, catalog, cfg, models, datasets, out)
            except Exception:
                failed = True
                print(traceback.format_exc())
            finally:
                sys.stdout = screen
        if args.publish:
            publish(REPO)
    sys.exit(failed)


if __name__ == "__main__":
    main()
