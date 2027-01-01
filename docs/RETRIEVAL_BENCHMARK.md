# Retrieval benchmark

Measures which models, strategies and evidence depth retrieve the right documents. It evaluates retrieval
only: it does not call the LLM or score the triage report.

## Run it

Open `notebooks/retrieval_benchmark.ipynb` in Google Colab with a T4 GPU. The notebook only clones the
repository and launches experiments. Each one commits its results and full log to a
`benchmark-results-<date>` branch; `main` is never touched.

On any machine with a GPU, after `uv pip install -e .`:

```bash
python -m app.eval.retrieval_benchmark.run control
```

To add a model or an experiment, edit `src/app/eval/retrieval_benchmark/experiments.json`. Model revisions are pinned.

## Experiments

| Name | Question |
|---|---|
| `control` | Does the code reproduce the numbers already reported? Run it first |
| `strategies` | BM25, dense, fusion, technique and source filters, graph and boosting |
| `embeddings` | MiniLM (current), BGE small/base, E5 base, ATTACK-BERT, BGE-M3 |
| `rerankers` | None, MS MARCO MiniLM (current), BGE base, BGE v2-M3 |
| `depth` | How much evidence to send: `top_final`, `per_doc_cap`, `top_retrieve` |

`top_final` counts **chunks**, not documents: today the LLM gets 5 chunks, at most 2 per document, and up to
2 of the 5 are reserved for playbooks and runbooks. Every experiment that includes today's strategy reports recall, number of documents
and words of context for 3 to 30 chunks. The benchmark measures each search on its own, without that reservation.

## Query sets

| Set | Queries | Correct answer |
|---|---|---|
| `base` | 10, written by hand | `src/app/eval/goldens.json` |
| `mitre` | 617 ATT&CK procedure examples | Page, detection and mitigation of that technique |
| `aws` | 73 GuardDuty findings and 70 Security Hub controls, each with and without its identifier | The playbooks or runbook that AWS assigns to it |

`base` uses 736 documents; `mitre` and `aws` use `corpus/` plus `corpus_experimento2/` (3,415).
The origin and licence of every document and query is in [CORPUS_SOURCES.md](CORPUS_SOURCES.md).

## Output

`results/retrieval_benchmark/<date>_<name>/`: `summary.md` (start here), `metrics.json`, `per_query.csv` and `log.txt`.

## How to read it

- Differences are paired, with 95% bootstrap intervals. If an interval includes 0, the difference may be chance.
- Many configurations are compared, so the best one is partly luck. Prefer one that wins on both `mitre` and `aws`.
- More chunks can only raise recall here. Whether the extra text helps or distracts the LLM needs a separate test.
- With the `correct` label, the same technique defines the filter and the relevant documents. That is a best case.
- AWS lists are incomplete: a useful playbook from another source counts as a miss.

## Rebuild the data

```bash
python scripts/build_attack_corpus.py --bundle enterprise-attack-20.1.json --check
python scripts/add_playbooks.py --check
python scripts/build_aws_queries.py --check
```
