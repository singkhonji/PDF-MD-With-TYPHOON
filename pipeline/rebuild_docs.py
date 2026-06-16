#!/usr/bin/env python3
"""Rebuild output/<doc>/<base>.md from per-page cache files (cache/<doc>/).

Reads the current output/<doc>/<base>.md for its frontmatter + page anchors
(the "skeleton"), then swaps in the current OCR text from cache/<doc>/.
Emits .webp image refs.

If <base>.md doesn't exist yet (first build), constructs a skeleton from the
cache files and a boilerplate frontmatter.

usage: python pipeline/rebuild_docs.py "output/<doc>"   # doc folder under output/
"""
import re
import datetime

from common import project_from_argv


def rebuild(proj):
    """Rebuild proj.output_md from cache files. Returns page count."""
    out_md = proj.output_md
    cache = proj.cache

    # --- skeleton source: current output document (or build from scratch) ---
    if out_md.exists():
        skeleton = out_md.read_text(encoding="utf-8")
    else:
        cache_files = sorted(cache.glob("p*.md"))
        if not cache_files:
            raise SystemExit(f"No cache files found in {cache}")
        pages = []
        for cf in cache_files:
            pg = int(cf.stem[1:])
            raw = cf.read_text(encoding="utf-8").strip()
            pages.append((pg, raw))
        skeleton = _make_skeleton(pages)

    fm_match = re.match(r"^(---\n.*?\n---\n)(.*)$", skeleton, re.S)
    if not fm_match:
        raise SystemExit("No YAML frontmatter in skeleton")
    fm = fm_match.group(1)
    body = fm_match.group(2)

    # --- update frontmatter date ---
    today = datetime.date.today().isoformat()
    fm = re.sub(r"reassembled:.*", f"reassembled: {today}", fm)
    fm_lines = fm.rstrip("\n").split("\n")
    if not any(l.startswith("reprocessed:") for l in fm_lines):
        fm_lines.insert(-1, f"reprocessed: {today}")
    fm = "\n".join(fm_lines) + "\n"

    # --- extract page anchors from skeleton ---
    anchor_re = re.compile(r"<!--\s*page\s+(\d+)(?:\s*\|\s*(.*?))?\s*-->")
    anchors = anchor_re.findall(body)
    if not anchors:
        raise SystemExit("No page anchors found in skeleton")

    # --- merge: skeleton anchor + cache body ---
    out = [fm.rstrip() + "\n"]
    for pg_str, header in anchors:
        pg = int(pg_str)
        header = header.strip() if header else ""
        anchor = f"<!-- page {pg} | {header} -->" if header else f"<!-- page {pg} -->"
        img = f"![Page {pg}](images/page-{pg:03d}.webp)"
        cf = proj.cache_page(pg)

        if cf.exists() and cf.stat().st_size > 0:
            raw = cf.read_text(encoding="utf-8").strip()
            # Strip lines that the merge adds (avoid duplicate image refs)
            lines = raw.split("\n")
            cleaned = []
            for line in lines:
                if line.startswith("![Page") and "(images/page-" in line:
                    continue
                if line.startswith("<!-- ref: pdf_page=") and "source_image=" in line:
                    continue
                cleaned.append(line)
            ocr = "\n".join(cleaned).strip()
        else:
            ocr = "_[OCR missing — see page image above]_"

        out.append("\n---\n")
        out.append(
            f"\n{anchor}\n{img}\n"
            f"<!-- ref: pdf_page={pg} source_image=images/page-{pg:03d}.webp -->"
            f"\n\n{ocr}\n"
        )

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("".join(out), encoding="utf-8")
    return len(anchors)


def _make_skeleton(pages):
    """Minimal frontmatter + anchors from cache files (first-build fallback)."""
    lines = [
        "---",
        "pages: " + str(len(pages)),
        "parser: typhoon-ocr",
        "model: typhoon-ocr (Typhoon OCR 1.5 / 2B)",
        "language: tha+eng",
        "---",
        "",
    ]
    for pg, _ in sorted(pages):
        lines.append(f"<!-- page {pg} -->")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    proj = project_from_argv()
    n = rebuild(proj)
    print(f"{proj.root.name}: rebuilt {n} pages -> {proj.output_md}")
