#!/usr/bin/env python3
"""Phase 3a: formula-fidelity QA over the merged Markdown.

For every LaTeX formula: (1) KaTeX render-back (catches syntax errors like a
stray `}}` or an unescaped `%`), (2) heuristic numeric-risk flags (comma-decimal
like `12,5`, unbalanced braces). Writes formula_qa_report.md listing flagged
formulas with page + image link so each can be checked against the page render.

Requires Node + katex (npm install).
usage: python pipeline/qa_formulas.py "output/<doc>"   # doc folder under output/
"""
import re
import json
import subprocess
import pathlib

from common import project_from_argv

proj = project_from_argv()
MD = proj.output_md
REPORT = proj.output / "formula_qa_report.md"
VALIDATOR = pathlib.Path(__file__).resolve().parent / "validate_katex.js"

text = MD.read_text(encoding="utf-8")
parts = re.split(r"<!--\s*page\s+(\d+).*?-->", text)
page_bodies = [(int(parts[i]), parts[i + 1]) for i in range(1, len(parts), 2)]

display_re = re.compile(r"\$\$(.+?)\$\$", re.S)
inline_re = re.compile(r"(?<!\$)\$(?!\$)([^\$\n]+?)\$(?!\$)")

formulas = []  # (page, kind, tex)
for pg, body in page_bodies:
    for mt in display_re.finditer(body):
        formulas.append((pg, "display", mt.group(1).strip()))
    body_wo_disp = display_re.sub(" ", body)
    for mt in inline_re.finditer(body_wo_disp):
        t = mt.group(1).strip()
        if re.search(r"[\\^_=]|\d", t):  # skip plain-text $...$
            formulas.append((pg, "inline", t))

# --- KaTeX render-back ---
items = [{"id": i, "tex": f[2], "display": f[1] == "display"} for i, f in enumerate(formulas)]
katex_fail = {}
try:
    p = subprocess.run(["node", str(VALIDATOR)], input=json.dumps(items),
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    for f in json.loads(p.stdout or "[]"):
        katex_fail[f["id"]] = f["error"]
except Exception as e:
    print("katex validation skipped (is `npm install` done?):", e)


def numeric_flags(tex):
    flags = []
    if re.search(r"\d,\d", tex):
        flags.append("comma-decimal (e.g. 12,5 should be 12.5?)")
    if tex.count("{") != tex.count("}"):
        flags.append("unbalanced braces")
    return flags


rows = []
for i, (pg, kind, tex) in enumerate(formulas):
    reasons = []
    if i in katex_fail:
        reasons.append(f"KaTeX: {katex_fail[i]}")
    reasons += numeric_flags(tex)
    if reasons:
        rows.append((pg, kind, tex, "; ".join(reasons)))

n_pages = len({f[0] for f in formulas})
lines = [
    "# Formula-Fidelity QA Report", "",
    f"- formulas detected: **{len(formulas)}** across **{n_pages}** pages",
    f"- KaTeX render-back failures: **{len(katex_fail)}**",
    f"- total flagged (render or numeric-risk): **{len(rows)}**", "",
    "> Check each flagged formula against the authoritative page image `images/page-NNN.webp`.",
    "> KaTeX fail = invalid syntax (likely OCR slip). numeric flag = check coefficient/decimal.", "",
    "| page | image | kind | formula | issue |",
    "| --- | --- | --- | --- | --- |",
]
for pg, kind, tex, reason in sorted(rows):
    safe = tex.replace("|", "\\|").replace("\n", " ")[:120]
    lines.append(f"| {pg} | [img](images/page-{pg:03d}.webp) | {kind} | `{safe}` | {reason} |")

REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"formulas={len(formulas)} pages_with_formulas={n_pages} "
      f"katex_fail={len(katex_fail)} flagged={len(rows)} -> {REPORT}")
