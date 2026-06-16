#!/usr/bin/env python3
"""Phase 2: merge Typhoon OCR (<project>/cache/) into the PDFX skeleton.

Keeps PDFX frontmatter (updated), per-page anchors `<!-- page N | header -->`,
and full-page image refs `![Page N](images/page-NNN.png)`. Replaces the
pdfplumber body text (which mangles Thai "ำ" and formulas) with Typhoon OCR text.
Adds a `> source: <pdf> p.N` fallback line per page so the PDF stays citable.

usage: python pipeline/merge_pipeline.py projects/<name>
"""
import re
import shutil
import datetime

from common import project_from_argv

proj = project_from_argv()
proj.ensure_dirs()
PDF_NAME = proj.pdf.name

raw = proj.pdfx_md.read_text(encoding="utf-8")
m = re.match(r"^(---\n.*?\n---\n)(.*)$", raw, re.S)
if not m:
    raise SystemExit("PDFX skeleton has no YAML frontmatter")
fm_block, body = m.group(1), m.group(2)

# --- updated frontmatter ---
today = datetime.date.today().isoformat()
fm = fm_block
fm = re.sub(r"parser:.*", "parser: PDFX structure + Typhoon OCR 1.5 (default mode)", fm)
fm = re.sub(r"ocr:.*", "ocr: true", fm)
fm = re.sub(r"images_note:.*",
            "images_note: equations and figures are authoritative in the page images; "
            "OCR text via Typhoon OCR 1.5 — verify formula-flagged pages against the image",
            fm)
fm_lines = fm.rstrip("\n").split("\n")  # [0]=='---', [-1]=='---'
if not any(l.startswith("reprocessed:") for l in fm_lines):
    fm_lines.insert(-1, f"reprocessed: {today}")
fm = "\n".join(fm_lines) + "\n"

# --- split PDFX body into per-page blocks ---
anchor_re = re.compile(r"<!--\s*page\s+(\d+)(?:\s*\|\s*(.*?))?\s*-->")
matches = list(anchor_re.finditer(body))


def clean_ocr(txt):
    # normalize malformed HTML attrs from structure-fallback pages
    txt = txt.replace("rowspan='\"", 'rowspan="').replace("colspan='\"", 'colspan="')
    txt = txt.replace("\"'", '"')
    return txt.strip()


out = [fm.rstrip() + "\n"]
missing = []
for mt in matches:
    pg = int(mt.group(1))
    header = (mt.group(2) or "").strip()
    anchor = f"<!-- page {pg} | {header} -->" if header else f"<!-- page {pg} -->"
    img = f"![Page {pg}](images/page-{pg:03d}.png)"
    cache_f = proj.cache_page(pg)
    if cache_f.exists() and cache_f.stat().st_size > 0:
        ocr = clean_ocr(cache_f.read_text(encoding="utf-8"))
    else:
        ocr = "_[OCR missing — see page image above]_"
        missing.append(pg)
    out.append("\n---\n")
    out.append(f"\n{anchor}\n{img}\n\n{ocr}\n\n> source: {PDF_NAME} p.{pg}\n")

proj.output_md.write_text("".join(out), encoding="utf-8")

# images: reuse PDFX full-page renders
dst_img = proj.output / "images"
if not dst_img.exists() and proj.pdfx_images.exists():
    shutil.copytree(proj.pdfx_images, dst_img)

print(f"merged {len(matches)} pages -> {proj.output_md}")
print(f"images: {len(list(dst_img.glob('*.png'))) if dst_img.exists() else 0}")
print("all pages have OCR text" if not missing else f"WARNING: {len(missing)} missing OCR: {missing}")
