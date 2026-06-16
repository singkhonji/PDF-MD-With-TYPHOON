#!/usr/bin/env python3
"""Finalize an output document folder to the 3-artifact layout:

    output/<doc>/
    ├── images/page-NNN.webp   # compressed page renders (AI re-read reference)
    ├── <doc>.md               # merged knowledge base
    └── README.md              # metadata + QA reports embedded (no standalone reports)

What it does (idempotent — safe to re-run):
  1. images/*.png  ->  images/*.webp  (q90, long edge <= --max-edge), then drop the PNG.
     ~1600 px is what Claude/most VLMs downscale to anyway, so AI-visible quality is
     unchanged while storage drops ~50% vs PNG.
  2. Rewrite `images/page-NNN.png` -> `.webp` inside the main <doc>.md (both the
     `![Page N](...)` link and the `<!-- ref: ... source_image=... -->` comment).
  3. Embed formula_qa_report.md + qa_audit_report.md into README.md between
     <!-- QA-REPORTS:START/END --> markers (replaced on re-run), then delete the two
     standalone report files. Also rewrites png->webp and drops .zip lines in README.

usage: python pipeline/finalize_output.py "output/<doc>" [--quality 90] [--max-edge 1600] [--keep-png]
"""
import re
import sys
import argparse
import pathlib

from PIL import Image

PNG_REF_RE = re.compile(r"(images/page-\d+)\.png")
QA_START = "<!-- QA-REPORTS:START -->"
QA_END = "<!-- QA-REPORTS:END -->"


def convert_images(images_dir: pathlib.Path, quality: int, max_edge: int, keep_png: bool):
    pngs = sorted(images_dir.glob("page-*.png"))
    converted = bytes_before = bytes_after = 0
    for png in pngs:
        webp = png.with_suffix(".webp")
        bytes_before += png.stat().st_size
        im = Image.open(png).convert("RGB")
        w, h = im.size
        if max(w, h) > max_edge:
            sc = max_edge / max(w, h)
            im = im.resize((round(w * sc), round(h * sc)), Image.LANCZOS)
        im.save(webp, "WEBP", quality=quality, method=6)
        bytes_after += webp.stat().st_size
        if not keep_png:
            png.unlink()
        converted += 1
    return converted, bytes_before, bytes_after


def rewrite_md_refs(md_path: pathlib.Path) -> int:
    text = md_path.read_text(encoding="utf-8")
    new, n = PNG_REF_RE.subn(r"\1.webp", text)
    if n:
        md_path.write_text(new, encoding="utf-8")
    return n


def _demote(report_md: str, heading: str) -> str:
    """Drop the report's top-level `# Title` and present its body under `## heading`."""
    body = re.sub(r"^#\s+.*\n", "", report_md, count=1).strip()
    return f"## {heading}\n\n{body}\n"


def embed_reports(readme: pathlib.Path, formula: pathlib.Path, audit: pathlib.Path) -> bool:
    # Re-run safety: finalize deletes the standalone reports, so if neither exists
    # the embedded block in README is the source of truth — leave it untouched.
    if not formula.exists() and not audit.exists():
        return False
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# README\n"
    # drop any line that references a .zip package (no longer produced)
    text = "\n".join(l for l in text.splitlines() if ".zip" not in l).rstrip() + "\n"

    block_parts = [QA_START, ""]
    if formula.exists():
        block_parts.append(_demote(formula.read_text(encoding="utf-8"),
                                   "📋 Formula-Fidelity QA Report"))
    if audit.exists():
        block_parts.append(_demote(audit.read_text(encoding="utf-8"),
                                   "📋 QA Audit Report (structure + numeric)"))
    block_parts.append(QA_END)
    block = "\n".join(block_parts).rstrip() + "\n"

    if QA_START in text and QA_END in text:
        # function repl: `block` is a literal string (may contain \A, \g etc. from
        # report URLs) — never interpret it as a regex replacement template.
        text = re.sub(re.escape(QA_START) + r".*?" + re.escape(QA_END),
                      lambda _m: block, text, flags=re.S)
    else:
        text = text.rstrip() + "\n\n---\n\n" + block
    # png->webp across the whole composed README (incl. links inside embedded reports)
    text = PNG_REF_RE.sub(r"\1.webp", text)
    readme.write_text(text, encoding="utf-8")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc_dir", help='output document folder, e.g. "output/002 High_Voltage_Engineering"')
    ap.add_argument("--quality", type=int, default=90)
    ap.add_argument("--max-edge", type=int, default=1600)
    ap.add_argument("--keep-png", action="store_true", help="keep original PNGs (default: delete)")
    a = ap.parse_args()

    doc = pathlib.Path(a.doc_dir).resolve()
    if not doc.is_dir():
        sys.exit(f"ERROR: not a directory: {doc}")
    images = doc / "images"
    reserved = {"README.md", "formula_qa_report.md", "qa_audit_report.md"}
    mds = [p for p in doc.glob("*.md") if p.name not in reserved]
    if len(mds) != 1:
        sys.exit(f"ERROR: expected exactly one <doc>.md in {doc}, found {[m.name for m in mds]}")
    md = mds[0]
    readme = doc / "README.md"
    formula = doc / "formula_qa_report.md"
    audit = doc / "qa_audit_report.md"

    n_img, b0, b1 = (0, 0, 0)
    if images.is_dir():
        n_img, b0, b1 = convert_images(images, a.quality, a.max_edge, a.keep_png)
    n_ref = rewrite_md_refs(md)
    embed_reports(readme, formula, audit)
    for rpt in (formula, audit):
        if rpt.exists():
            rpt.unlink()

    print(f"{doc.name}:")
    print(f"  images: {n_img} png->webp  {b0/1024/1024:.1f}MB -> {b1/1024/1024:.1f}MB "
          f"({(1 - b1/b0)*100:.0f}% smaller)" if b0 else "  images: none")
    print(f"  {md.name}: {n_ref} image refs rewritten png->webp")
    print(f"  README.md: QA reports embedded; standalone report files removed")


if __name__ == "__main__":
    main()
