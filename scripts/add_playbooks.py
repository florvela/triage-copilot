"""Agrega playbooks y runbooks públicos al corpus ampliado, con licencia y origen de cada uno.

  python add_playbooks.py            # descarga y agrega (unos 3 MB, no usa modelos)
  python add_playbooks.py --check    # descarga de nuevo, regenera y compara

Baja archivos puntuales de commits fijos de GitHub; data/playbook_sources.json guarda el SHA-256 de cada
original. La conversión es mecánica: no resume ni reescribe. Salida: corpus_experimento2/playbook/,
corpus_experimento2/runbook/, corpus_experimento2/licencias/, NOTICE_PLAYBOOKS.txt y el registro de origen (FUENTES.csv y docs/CORPUS_SOURCES.md).
"""
import argparse, csv, hashlib, json, re, sys, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "src/app/eval/retrieval_benchmark/data"
OUT = REPO / "corpus_experimento2"
FUENTES = DATA / "playbook_sources.json"
MANIFEST = DATA / "manifest_playbooks.json"

LINK = re.compile(r"!?\[((?:[^\[\]]|\[[^\]]*\])*)\]\(<?[^()\s>]*(?:\([^()]*\)[^()\s]*)*>?(?:\s+\"[^\"]*\")?\)")
AVISOS = ("This document is provided for informational purposes only", "The contents of this library are provided",
          "© 20", "This AWS Content is provided subject", "> ⚠️ **Disclaimer:**", "[[_TOC_]]", "[TOC]")
# Secciones de mantenimiento del documento, sin contenido de respuesta
FUERA = ("points of contact", "addressed backlog items", "current backlog items", "backlog items", "revision history", "table of contents")


def is_fence(line):
    s = line.strip()
    return s.startswith("```") and s.count("```") == 1


def clean_md(text):
    """Saca avisos legales repetidos (van al NOTICE), imágenes, URLs y secciones de mantenimiento."""
    out, fence, skip = [], False, 0
    for line in text.replace("\r\n", "\n").split("\n"):
        if is_fence(line):
            fence = not fence
            if not skip:
                out.append(line)
            continue
        if fence:  # un comentario "# ..." al inicio de línea se leería como título
            if not skip:
                out.append(" " + line if line.startswith("#") else line)
            continue
        h = re.match(r"(#+)\s*(.*)", line)
        if h:
            name = re.sub(r"[^\w\s]", "", h[2]).strip().lower()
            if skip and len(h[1]) <= skip:
                skip = 0
            if not skip and name in FUERA:
                skip = len(h[1])
        if skip or line.strip().startswith(AVISOS):
            continue
        line = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)
        line = LINK.sub(r"\1", line)
        line = re.sub(r"`TODO:?[^`]*`", "", line)
        line = re.sub(r"<br\s*/?>", " ", re.sub(r"<a [^>]*>|</a>|<!--.*?-->", "", line))
        out.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def from_markdown(raw):
    body = clean_md(raw)
    m = re.search(r"^#+\s*(.+)$", body, re.M)
    return m[1].strip(), [], body


def section(raw, name):
    """Una sola sección de un documento largo, con sus subsecciones."""
    out, level, fence = [], 0, False
    for line in raw.replace("\r\n", "\n").split("\n"):
        if is_fence(line):
            fence = not fence
        h = None if fence else re.match(r"(#+)\s*(.*)", line)
        if h and level and len(h[1]) <= level:
            break
        if h and not level and re.sub(r"<a [^>]*>|</a>", "", h[2]).strip() == name:
            level = len(h[1])
        if level:
            out.append(line)
    if not out:
        sys.exit(f"No encuentro la sección {name!r}")
    return "\n".join(out)


def from_notebook(raw):
    cells = []
    for c in json.loads(raw)["cells"]:
        text = "".join(c["source"]).strip()
        if text:
            cells.append(f"```python\n{text}\n```" if c["cell_type"] == "code" else text)
    title, tecs, body = from_markdown("\n\n".join(cells))
    return title.replace("Jupyter Notebook - ", ""), tecs, body


def from_xsoar(raw, name):
    title = re.sub(r"^playbook-|_README$", "", name).replace("_", " ")
    raw = re.split(r"^## Playbook Image", raw, flags=re.M)[0]
    raw = re.sub(r"^### [\w -]+\n+This playbook does not use any [\w-]+\.\n", "", raw, flags=re.M)
    raw = re.sub(r"^## Playbook Outputs\s*(---)?\s*There are no outputs for this playbook\.\n?", "", raw, flags=re.M)
    return title, [], f"# {title}\n\n{clean_md(raw)}"


def from_guardsight(raw):
    raw = re.sub(r"\\([\[\]_*\-])", r"\1", raw)
    title = re.search(r"\*\*GSPBC\s?-\s?\d+ - (.+?)\*\*", raw)[1]
    body, refs = raw.split("**References:**", 1)
    refs = refs.split("**Resources:**")[0]
    # Solo cuenta como etiqueta la técnica citada en las referencias de la tarjeta
    tecs = {t.replace("/", ".") for t in re.findall(r"attack\.mitre\.org/techniques/(T\d{4}(?:/\d{3})?)", refs)}
    body = re.sub(r"^\*\*\((\w)\) (.+?)\*\*\s*$", r"## \2", body.split("\n", 1)[1], flags=re.M)
    return title, tecs, f"# {title}\n\n{clean_md(body)}"


def from_aisoc(raw):
    d = json.loads(raw)
    tecs = {t.split(".", 1)[1].upper() for t in d["tags"] if re.fullmatch(r"mitre\.t\d{4}(\.\d{3})?", t)}
    topics = [t for t in d["tags"] if not t.startswith("mitre.")]
    trig = d["trigger"]
    lines = [f"# {d['name']}", "", d["description"], "", "## Trigger", "",
             f"Severity: {', '.join(trig.get('severity', [])) or 'any'}. Tags: {', '.join(trig.get('tags') or topics)}."]
    if d.get("inputs"):
        lines += ["", "## Inputs", "", *(f"- {k}: {v.get('description', '')}" for k, v in d["inputs"].items())]
    lines += ["", "## Steps", ""]
    for n, s in enumerate(d["steps"], 1):
        msg = s["params"].get("message") or s["params"].get("message_template")
        lines.append(f"{n}. {s['name']} (action: {s['type']})" + (f". Message: {' '.join(str(msg).split())}" if msg else ""))
        if s.get("condition"):
            lines.append(f"   Condition: {s['condition']}")
        if s["on_failure"] != "continue":
            lines.append(f"   On failure: {s['on_failure']}")
    return d["name"], tecs, "\n".join(lines)


def yaml_block(lines, i):
    """Texto de un 'description:' que empieza en lines[i], de una línea o en bloque."""
    ind = len(lines[i]) - len(lines[i].lstrip())
    first = lines[i].split("description:", 1)[1].strip()
    if first and first[0] not in "|>":
        return first.strip("'\"")
    block = []
    for line in lines[i + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) <= ind:
            break
        block.append(line.strip())
    return "\n".join(block).strip()


def from_ssm(raw, name):
    lines = raw.split("\n")
    title = "AWS remediation runbook: " + re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", name)
    desc = yaml_block(lines, next(i for i, l in enumerate(lines) if l.startswith("description:")))
    desc = "\n".join(l for l in desc.split("\n") if not re.match(r"#* ?Document [Nn]ame", l))
    steps, start = [], next(i for i, l in enumerate(lines) if l.startswith("mainSteps:"))
    for i in range(start + 1, len(lines)):
        if not re.match(r"\s*-( \S|$)", lines[i]):
            continue
        ind = lines[i].index("-") + 2
        lines[i] = " " * ind + lines[i][ind:]  # el primer campo del paso puede ser name o action
        own = [i]
        for j in range(i + 1, len(lines)):
            if lines[j].strip() and len(lines[j]) - len(lines[j].lstrip()) < ind:
                break
            own.append(j)
        get = lambda k: next((j for j in own if re.match(rf"\s{{{ind}}}{k}:", lines[j])), None)
        name_, act, d = get("name"), get("action"), get("description")
        if name_ is None or act is None:  # los "- name:" de las salidas no son pasos
            continue
        val = lambda j: lines[j].split(":", 1)[1].strip().strip("'\"")
        text = yaml_block(lines, d) if d is not None else ""
        text = " ".join(l.lstrip("# ") for l in text.split("\n") if l.strip() and l.lstrip("# ").strip() != val(name_))
        text = text.split("Outputs *")[0].strip()
        steps.append(f"{len(steps) + 1}. {val(name_)} ({val(act)})" + (f": {text}" if text else ""))
    return title, [], clean_md(f"# {title}\n\n{desc}\n\n## Steps\n\n" + "\n".join(steps))


def from_react(raw):
    field = lambda k: (re.search(rf"\*\*{k}\*\*\s*\|\s*(.*?)\s*\|", raw) or [0, ""])[1]
    title = re.search(r"\| Title\s*\|\s*(.*?)\s*\|", raw)[1]
    flow = clean_md(raw.split("### Workflow", 1)[1])
    return title, [], f"# {title}\n\n{field('Description')}. Stage: {LINK.sub(r'\1', field('Stage')).split(': ')[-1]}.\n\n## Workflow\n\n{flow}"


def fetch(url):
    for n in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except OSError:
            if n == 3:
                raise
            time.sleep(2 * (n + 1))


def same(a, b):
    return a.exists() and b.exists() and a.read_bytes() == b.read_bytes()


def tree_hash(root):
    h = hashlib.sha256()
    for p in sorted(p for f in ("playbook", "runbook") for p in (root / f).glob("*.md")):
        h.update(str(p.relative_to(root)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def registry(rows, fuentes):
    """docs/CORPUS_SOURCES.md: el mismo registro que FUENTES.csv, para leer. Está fuera del corpus para que no se indexe."""
    md = ["# De dónde salió cada documento", "", "Lo genera `add_playbooks.py`; no lo edites a mano. La versión para procesar es",
          "`corpus_experimento2/FUENTES.csv`. Descargado el 31/12/2026, siempre de un commit fijo.", "",
          "## Resto del corpus", "", "| Documentos | Origen |", "|---|---|",
          "| `corpus/playbooks/` (25) | Adaptados de `beenuar/AiSOC`, `detections/playbooks/*.yaml`, con licencia MIT al convertirlos (16/11/2026) |",
          "| `corpus/*.md` (5) | Propios: 2 playbooks, 1 runbook y 2 incidentes |",
          "| `mitre`, `detection`, `mitigation`, `campaign`, `group`, `software` | MITRE ATT&CK Enterprise v20.1, archivo STIX oficial (`build_attack_corpus.py`) |",
          "", "## Consultas", "", "| Archivo | Origen |", "|---|---|",
          "| `queries_mitre.jsonl` (617) | Ejemplos de uso de MITRE ATT&CK Enterprise v20.1 (`build_attack_corpus.py`) |",
          "| `queries_aws.jsonl` (286) | Textos de `awsdocs/amazon-guardduty-user-guide` y `awsdocs/aws-security-hub-user-guide` (CC BY-SA 4.0); respuestas de los controles, de `aws-solutions/automated-security-response-on-aws` (Apache 2.0). Cada línea trae el link al original y de dónde sale cada respuesta (`build_aws_queries.py`) |"]
    for s in fuentes:
        own = [r for r in rows if r[0] == s["repo"]]
        md += ["", f"## {s['repo']}", "", f"Licencia: {s['licencia']}. Commit: `{s['commit']}`. {s['atribucion']}", "",
               "| Documento | Tipo | Título | Original |", "|---|---|---|---|"]
        for r in own:
            md.append(f"| `{r[3]}` | {r[1]} | {r[4].replace('|', '/')} | [{'sección: ' + r[5] if r[5] else 'archivo'}]({r[6]}) |")
    return "\n".join(md) + "\n"


def build(out):
    fuentes = json.loads(FUENTES.read_text())
    url = lambda s, p: f"https://raw.githubusercontent.com/{s['repo']}/{s['commit']}/{quote(p)}"
    jobs = [(s, d, url(s, d["path"])) for s in fuentes for d in s["docs"]] + \
           [(s, {"path": p, "sha256": h}, url(s, p)) for s in fuentes for p, h in s["licencias"].items()]
    with ThreadPoolExecutor(8) as ex:
        blobs = list(ex.map(lambda j: fetch(j[2]), jobs))
    active = {p.stem for p in (OUT / "mitre").glob("*.md")}  # técnicas vigentes en v20.1
    rows, retired = [], 0
    for (s, d, u), raw in zip(jobs, blobs):
        if hashlib.sha256(raw).hexdigest() != d["sha256"]:
            sys.exit(f"El original cambió: {u}")
        if "id" not in d:
            f = out / "licencias" / f"{s['repo'].replace('/', '_')}_{Path(d['path']).stem}.txt"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(raw)
            continue
        text = raw.decode("utf-8-sig")
        if "seccion" in d:
            text = section(text, d["seccion"])
        if s["repo"].startswith("awsdocs/"):  # la documentación de AWS escapa la puntuación
            text = re.sub(r"\\([^\w\s])", r"\1", text)
        conv = {"markdown": from_markdown, "guardsight": from_guardsight, "aisoc": from_aisoc, "react": from_react,
                "notebook": from_notebook, "xsoar": lambda t: from_xsoar(t, Path(d["path"]).stem),
                "ssm": lambda t: from_ssm(t, Path(d["path"]).stem)}[s["formato"]]
        title, tecs, body = conv(text)
        retired += len(set(tecs) - active)
        tecs = sorted(set(tecs) & active)
        if title.endswith("Playbook Template"):  # AWS dejó el título de la plantilla en un archivo
            title = "Incident Response Playbook: " + Path(d["path"]).stem.replace("_", " ")
            body = re.sub(r"^#.*", f"# {title}", body, count=1)
        title = re.sub(r"[*`]", "", title)
        head = f"---\ndocumento: {title}\nfuente: {d['tipo']}\n" + (f"tecnicas: {', '.join(tecs)}\n" if tecs else "")
        f = out / d["tipo"] / f"{d['id']}.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"{head}origen: {u}\nlicencia: {s['licencia']}\n---\n\n{body}\n", encoding="utf-8")
        page = f"https://github.com/{s['repo']}/blob/{s['commit']}/{quote(d['path'])}"
        rows.append((s["repo"], d["tipo"], bool(tecs), d["id"], title, d.get("seccion", ""), page, s["licencia"], s["commit"]))
    notice = ["Playbooks and runbooks in playbook/ and runbook/ come from the repositories below. They were modified:",
              "converted to Markdown, with images, link targets, boilerplate notices and maintenance sections removed.",
              "Each file names its original (origen) and licence (licencia). Full licence texts are in licencias/.",
              "The original authors do not endorse this project. The material is provided as-is, without warranties.", ""]
    for s in fuentes:
        notice += [f"{s['repo']} @ {s['commit']}", f"  Licence: {s['licencia']}", f"  {s['atribucion']}", ""]
    (out / "NOTICE_PLAYBOOKS.txt").write_text("\n".join(notice), encoding="utf-8")
    with open(out / "FUENTES.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "tipo", "titulo", "repositorio", "commit", "licencia", "seccion_del_original", "original"])
        w.writerows((r[3], r[1], r[4], r[0], r[8], r[7], r[5], r[6]) for r in rows)
    count = lambda k: sum(r[1] == k for r in rows)
    return {"playbook": count("playbook"), "runbook": count("runbook"), "con_tecnica": sum(r[2] for r in rows),
            "por_repo": {f"{s['repo']} ({k})": n for s in fuentes for k in ("playbook", "runbook")
                         if (n := sum(r[:2] == (s["repo"], k) for r in rows))},
            "tecnicas_retiradas_descartadas": retired, "sha256": tree_hash(out)}, registry(rows, fuentes)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        m, reg = build(Path(tmp))
        if a.check:
            ok = m == json.loads(MANIFEST.read_text()) and tree_hash(OUT) == m["sha256"] and \
                (REPO / "docs/CORPUS_SOURCES.md").read_text(encoding="utf-8") == reg and \
                all(same(Path(tmp) / n, OUT / n) for n in ("FUENTES.csv", "NOTICE_PLAYBOOKS.txt"))
            sys.exit(print("OK: los playbooks y runbooks se regeneran idénticos.") if ok else "DIFERENTE: algo cambió.")
        if (OUT / "playbook").exists() or (OUT / "runbook").exists():
            sys.exit("Ya están agregados. Usá --check, o borrá playbook/ y runbook/ vos si querés regenerarlos.")
        for p in sorted(Path(tmp).rglob("*")):
            if p.is_file():
                dest = OUT / p.relative_to(tmp)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(p.read_bytes())
        (REPO / "docs/CORPUS_SOURCES.md").write_text(reg, encoding="utf-8")
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(m, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
