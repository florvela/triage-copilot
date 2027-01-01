"""Arma el corpus ampliado y las consultas a partir del bundle STIX oficial de ATT&CK.

  python build_attack_corpus.py --bundle enterprise-attack-20.1.json           # genera
  python build_attack_corpus.py --bundle enterprise-attack-20.1.json --check   # regenera y compara hashes

Salida: <repo>/corpus_experimento2/ (Markdown, mismo encabezado que corpus/) y queries_mitre.jsonl.
Los 30 documentos propios siguen en corpus/ y no se tocan. Las consultas son "procedure examples":
su texto nunca se escribe en el corpus, para que la respuesta no quede regalada.
"""
import argparse, hashlib, json, random, re, shutil, sys, tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "src/app/eval/retrieval_benchmark/data"
sys.dont_write_bytecode = True
sys.path.insert(0, str(REPO / "scripts"))
from fetch_mitre import _doc_markdown  # el mismo código que generó las 706 fichas originales

SEED = 20261231
FOLDERS = ("campaign", "detection", "group", "mitigation", "mitre", "software")
OFFICIAL_SHA256 = "539a843a7b53ed9749740b2123dddae3726b1a4831841c32aca740b011b910b5"  # v20.1
NOTICE = ("ATT&CK content (c) The MITRE Corporation. This work is reproduced and distributed with the "
          "permission of The MITRE Corporation. https://attack.mitre.org/resources/legal-and-branding/terms-of-use/\n")


def ext_id(o):
    return next((r.get("external_id") for r in o.get("external_references", [])
                 if r.get("source_name") == "mitre-attack"), None)


def clean(t):
    t = re.sub(r"\(Citation:.*?\)", "", t or "")
    t = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", t)
    t = re.sub(r"</?code>", "", t)
    return re.sub(r"[ \t]+", " ", t).strip()


def tree_hash(root):
    """Solo lo que genera este script: playbook/ y runbook/ los verifica add_playbooks.py."""
    h = hashlib.sha256()
    for p in sorted(p for f in FOLDERS for p in (root / f).glob("*.md")):
        h.update(str(p.relative_to(root)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def build(objs, out, queries_path):
    live = {o["id"]: o for o in objs if not o.get("revoked") and not o.get("x_mitre_deprecated")}
    version = next(o["x_mitre_version"] for o in objs if o["type"] == "x-mitre-collection")
    rels = [r for r in live.values() if r["type"] == "relationship"
            and r["source_ref"] in live and r["target_ref"] in live]
    is_t = lambda i: live[i]["type"] == "attack-pattern"
    counts = defaultdict(int)

    def save(folder, doc_id, text):
        (out / folder).mkdir(parents=True, exist_ok=True)
        (out / folder / f"{doc_id}.md").write_text(text, encoding="utf-8")
        counts[folder] += 1

    def write(folder, doc_id, title, tecs, body):
        head = f"---\ndocumento: {title}\nversion: ATT&CK v{version}\nfuente: {folder}\n"
        if tecs:
            head += "tecnicas: " + ", ".join(sorted(tecs)) + "\n"
        save(folder, doc_id, head + f"---\n\n# {title}\n\n{body}\n")

    # 1. Fichas de técnicas, idénticas a las del experimento 1
    for o in live.values():
        if o["type"] == "attack-pattern" and ext_id(o):
            save("mitre", ext_id(o), _doc_markdown(o, version))
    # 2. Estrategias de detección, con el texto de sus analíticas
    det = {}
    for r in rels:
        if r["relationship_type"] == "detects" and is_t(r["target_ref"]):
            s, t = live[r["source_ref"]], ext_id(live[r["target_ref"]])
            det[t] = ext_id(s)
            body = "\n\n".join(f"Platforms: {', '.join(live[x].get('x_mitre_platforms', []))}. {clean(live[x]['description'])}"
                               for x in s.get("x_mitre_analytic_refs", []) if x in live)
            write("detection", ext_id(s), clean(s["name"]), {t}, body)
    # 3. Guías de mitigación: una por técnica, uniendo la guía de cada mitigación
    guide = defaultdict(list)
    for r in rels:
        if r["relationship_type"] == "mitigates" and is_t(r["target_ref"]):
            guide[r["target_ref"]].append((live[r["source_ref"]]["name"], clean(r["description"])))
    for tid, items in guide.items():
        t = live[tid]
        write("mitigation", f"MIT-{ext_id(t)}", f"Mitigation guide: {t['name']}", {ext_id(t)},
              "\n\n".join(f"{n}: {d}" for n, d in sorted(items)))
    # 4. Inteligencia de amenazas: solo la descripción, etiquetada con todas las técnicas que usa.
    #    Son los distractores: comparten etiqueta con la respuesta pero no la responden.
    uses, proc = defaultdict(set), defaultdict(list)
    for r in rels:
        if r["relationship_type"] == "uses" and is_t(r["target_ref"]):
            t = ext_id(live[r["target_ref"]])
            uses[r["source_ref"]].add(t)
            proc[t].append(r)
    kinds = {"campaign": "campaign", "intrusion-set": "group", "malware": "software", "tool": "software"}
    for o in live.values():
        if o["type"] in kinds:
            write(kinds[o["type"]], ext_id(o), o["name"], uses[o["id"]], clean(o.get("description", "")))
    (out / "NOTICE.txt").write_text(NOTICE)

    # Consultas: un ejemplo real por técnica, al azar con semilla fija y con los actores enmascarados
    rng = random.Random(SEED)
    actors = {x for o in live.values() if o["type"] in ("intrusion-set", "campaign")
              for x in [o["name"], *o.get("aliases", [])] if len(x) > 4}
    tactics = {ext_id(o): {p["phase_name"] for p in o.get("kill_chain_phases", [])}
               for o in live.values() if o["type"] == "attack-pattern"}
    guides = {ext_id(live[t]) for t in guide}
    rows = []
    for t in sorted(proc):
        cands = sorted(proc[t], key=lambda r: r["id"])
        rng.shuffle(cands)
        for r in cands:
            s, q = live[r["source_ref"]], clean(r.get("description", ""))
            own = {s["name"], *s.get("aliases", []), *s.get("x_mitre_aliases", [])}
            for name in sorted(own | actors, key=lambda n: (-len(n), n)):
                if name.lower() in q.lower():
                    q = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", "the adversary", q, flags=re.I)
            q = re.sub(r"\bthe the adversary", "the adversary", q, flags=re.I)
            if len(q.split()) >= 8:
                break
        else:
            continue
        rel = [t] + ([det[t]] if t in det else []) + ([f"MIT-{t}"] if t in guides else [])
        # etiqueta equivocada pero plausible: comparte táctica y no es de la misma familia
        pool = sorted(x for x in tactics if tactics[x] & tactics[t] and x.split(".")[0] != t.split(".")[0])
        rows.append({"id": r["id"], "query": q, "tecnicas": [t], "wrong": [rng.choice(pool)], "relevant_docs": rel})
    queries_path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")
    return dict(version=version, documentos=dict(sorted(counts.items())), consultas=len(rows), semilla=SEED,
                sha256_corpus=tree_hash(out), sha256_consultas=hashlib.sha256(queries_path.read_bytes()).hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    raw = Path(a.bundle).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != OFFICIAL_SHA256:
        sys.exit(f"El bundle no es ATT&CK Enterprise v20.1 (sha256 {sha}).")
    objs = json.loads(raw)["objects"]
    manifest_path = DATA / "manifest_mitre.json"
    with tempfile.TemporaryDirectory() as tmp:
        out, qp = Path(tmp) / "corpus", Path(tmp) / "consultas.jsonl"
        m = {"sha256_bundle": sha, **build(objs, out, qp)}
        if a.check:
            saved, disk = json.loads(manifest_path.read_text()), tree_hash(REPO / "corpus_experimento2")
            ok = saved == m and disk == m["sha256_corpus"] and hashlib.sha256(
                (DATA / "queries_mitre.jsonl").read_bytes()).hexdigest() == m["sha256_consultas"]
            sys.exit(print("OK: el corpus y las consultas se regeneran idénticos.") if ok else "DIFERENTE: algo cambió.")
        dest = REPO / "corpus_experimento2"
        if dest.exists():
            sys.exit(f"{dest} ya existe. Usá --check, o borralo vos si querés regenerarlo.")
        shutil.copytree(out, dest)
        shutil.copy(qp, DATA / "queries_mitre.jsonl")
        manifest_path.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(m, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
