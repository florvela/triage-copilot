"""Arma las consultas de AWS: alertas reales cuya respuesta correcta la define AWS, no nosotros.

  python build_aws_queries.py            # descarga (1 MB, no usa modelos) y genera
  python build_aws_queries.py --check    # regenera y compara

Dos fuentes, en commits fijos:
  guardduty  texto oficial de cada tipo de hallazgo de GuardDuty.
             Relevantes: los playbooks del corpus que lo listan entre los hallazgos que cubren,
             más la guía de remediación a la que manda esa misma página.
  control    texto oficial de cada control de Security Hub.
             Relevante: el runbook que la solución Automated Security Response ejecuta para ese control.
Cada consulta va en dos versiones: solo la descripción, y con el identificador adelante (grupos "+id").
Salida: queries_aws.jsonl (con la evidencia de cada etiqueta) y manifest_aws.json.
"""
import hashlib, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from add_playbooks import LINK, fetch

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "src/app/eval/retrieval_benchmark/data"
CORPUS = REPO / "corpus_experimento2"
OUT, MANIFEST = DATA / "queries_aws.jsonl", DATA / "manifest_aws.json"

GD = ("awsdocs/amazon-guardduty-user-guide", "3156450fda50c0931799a497b0c90127b768cc2f")
SH = ("awsdocs/aws-security-hub-user-guide", "bda5bf7ddbdf498557b2ac6a538577528004e6d5")
ASR = ("aws-solutions/automated-security-response-on-aws", "fa5a3d70216e24c28f61081e1b4428e004ab2b9c")
REMEDIAR = {"compromised-ec2": "guardduty-remediate-ec2", "compromised-s3": "guardduty-remediate-s3", "compromised-creds": "guardduty-remediate-credentials"}
# Secciones donde un playbook dice qué hallazgos cubre. Una mención en otro lado no alcanza.
CUBRE = re.compile(r"Applicable Finding Types|Potential AWS GuardDuty|^#+ Detection$|Incident Type|The threat|Analysis - Validation")
# Playbooks de un servicio puntual que la alerta no nombra: no cuentan ni a favor ni en contra
PUNTUALES = re.compile(r"AgentCore|SatelliteOperations|IdentityCenter|SES-Events")
TIPO = re.compile(r"\b[A-Z]\w+:(?:EC2|IAMUser|S3)/[A-Za-z0-9.&!\-]+")


def get(src, path):
    return fetch(f"https://raw.githubusercontent.com/{src[0]}/{src[1]}/{path}").decode("utf-8-sig")


def plain(text):
    text = LINK.sub(r"\1", re.sub(r"<a [^>]*>|</a>", "", text))
    text = re.sub(r"\\([^\w\s])", r"\1", text)
    return " ".join(re.sub(r"[`*]", "", text).split())


def link(src, path, anchor):
    return f"https://github.com/{src[0]}/blob/{src[1]}/{path}#{anchor}"


def guardduty():
    cubre, menciona = {}, {}
    for p in sorted(CORPUS.glob("*book/*.md")):
        head = ""
        for line in p.read_text(encoding="utf-8").split("\n"):
            head = line.replace("*", "").strip() if line.startswith("#") else head
            for t in TIPO.findall(line):
                ok = CUBRE.search(head) and not PUNTUALES.search(p.stem)
                (cubre if ok else menciona).setdefault(t.rstrip("."), {}).setdefault(p.stem, head.lstrip("# "))
    paths = [f"doc_source/guardduty_finding-types-{x}.md" for x in ("ec2", "iam", "s3")]
    for path in paths:
        for part in re.split(r"^## ", get(GD, path), flags=re.M)[1:]:
            head, _, body = part.partition("\n")
            name = plain(re.sub(r"<a.*", "", head))
            if not re.fullmatch(TIPO, name):
                continue
            anchor = re.search(r'name="([^"]+)"', head)[1]
            title = plain(re.search(r"^### (.*)$", body, re.M)[1])
            full = re.search(r'_full"></a>\s*(.*?)(?:\n\s*\n|\Z)', body, re.S)
            ev = {d: f"lo lista en «{h}»" for d, h in cubre.get(name, {}).items()}
            for a in re.findall(r"guardduty_remediate\.md#([\w-]+)", body):
                if a in REMEDIAR:
                    ev[REMEDIAR[a]] = "la página del hallazgo manda a esta guía"
            yield "guardduty", name, f"{title} {plain(full[1])}", ev, sorted(set(menciona.get(name, {})) - set(ev)), link(GD, path, anchor)


def controles():
    base = "source/playbooks/SC/"
    listado = re.findall(r"\{ control: '([^']+)'(?:, executes: '([^']+)')?", get(ASR, base + "lib/sc_remediations.ts"))
    propios = [c for c, ex in listado if not ex and re.fullmatch(r"\w+\.\d+", c)]
    with ThreadPoolExecutor(8) as ex:
        code = dict(zip(propios, ex.map(lambda c: get(ASR, f"{base}ssmdocs/SC_{c}.ts"), propios)))
    runbook = {}
    for c, ts in code.items():
        m = re.search(r"remediationName(?::| =) '(\w+)'", ts)
        if m and (CORPUS / f"runbook/asr-{m[1]}.md").exists():
            runbook[c] = "asr-" + m[1]
    # Security Hub documenta cada servicio en su propia página
    servicios = sorted({c.split(".")[0].lower() for c in runbook})
    vistos = {}
    for s in servicios:
        path = f"doc_source/{s}-controls.md"
        try:
            page = get(SH, path)
        except Exception as e:
            print(f"  sin página de controles: {s} ({e})")
            continue
        for part in re.split(r"^## ", page, flags=re.M)[1:]:
            head, _, body = part.partition("\n")
            m = re.match(r"\[([\w.]+)\] (.*)", plain(re.sub(r"<a.*", "", head)))
            c = next((x for x in runbook if m and x.lower() == m[1].lower()), None)
            full = re.search(r"^(This (?:AWS )?control (?!is not supported).*?)(?:\n\s*\n|\Z)", body, re.M | re.S)
            if not full:  # los que vienen de CIS no dicen "This control checks": va el primer párrafo de texto
                full = re.search(r"^((?![*+|`\s]|This control is not|Note).+?)(?:\n\s*\n|\Z)", body, re.M | re.S)
            if c and full:
                vistos[c] = (f"{m[2]}. {plain(full[1])}", link(SH, path, re.search(r'name="([^"]+)"', head)[1]))
    usados = set()
    for c in propios:  # una consulta por runbook: si varios controles usan el mismo, queda el primero
        if c in vistos and runbook[c] not in usados:
            usados.add(runbook[c])
            q, url = vistos[c]
            yield "control", c, q, {runbook[c]: f"lo ejecuta {base}ssmdocs/SC_{c}.ts"}, [], url
    print(f"  controles con runbook propio: {len(runbook)}; con texto en la guía: {len(vistos)}; runbooks distintos: {len(usados)}")


def build():
    rows, textos = [], set()
    for grupo, name, query, ev, dudosos, url in [*guardduty(), *controles()]:
        if not ev or query in textos:
            print(f"  descartada {name}: {'texto repetido' if ev else 'sin respuesta en el corpus'}")
            continue
        textos.add(query)
        row = {"relevant_docs": sorted(ev), "dudosos": dudosos, "evidencia": ev, "origen": url}
        rows += [{"id": name, "grupo": grupo, "query": query, **row}, {"id": name, "grupo": grupo + "+id", "query": f"{name}: {query}", **row}]
    rows.sort(key=lambda r: ("guardduty", "guardduty+id", "control", "control+id").index(r["grupo"]))
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    n = {}
    for r in rows:
        n[r["grupo"]] = n.get(r["grupo"], 0) + 1
    return text, {"consultas": n, "sha256": hashlib.sha256(text.encode()).hexdigest(),
                  "fuentes": [{"repo": r, "commit": c, "licencia": l} for (r, c), l in ((GD, "CC-BY-SA-4.0"), (SH, "CC-BY-SA-4.0"), (ASR, "Apache-2.0"))]}


if __name__ == "__main__":
    text, m = build()
    if "--check" in sys.argv:
        ok = OUT.read_text(encoding="utf-8") == text and json.loads(MANIFEST.read_text()) == m
        sys.exit(print("OK: las consultas de AWS se regeneran idénticas.") if ok else "DIFERENTE: las consultas de AWS no coinciden.")
    OUT.write_text(text, encoding="utf-8")
    MANIFEST.write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(m, indent=1, ensure_ascii=False))
