#!/usr/bin/env python3
"""Targeted re-OCR of specific pages (default mode can loop / drop content on dense
pages; structure mode usually recovers tables and long text). Backs up the old
cache file to p<NNN>.<oldmode>.bak and overwrites only if the new output is
meaningfully larger (so a worse result never replaces a good one).

usage: python pipeline/reocr_pages.py "output/<doc>" 40,88,108 [--mode structure]
       ("output/<doc>" = the doc folder under output/)
"""
import sys
import time
import argparse

from typhoon_ocr import ocr_document

from common import Project, get_api_key


def page_source(proj, pg):
    """Return (path, page_num) — prefer pre-rendered image over PDF+Poppler."""
    for ext in (".png", ".webp"):
        img = proj.images / f"page-{pg:03d}{ext}"
        if img.exists():
            return str(img), 1
    return str(proj.pdf), pg


def robust(proj, pg, task, key, tries=4):
    src, pnum = page_source(proj, pg)
    for _ in range(tries):
        try:
            return ocr_document(src, task_type=task, page_num=pnum, api_key=key, model="typhoon-ocr")
        except Exception:
            time.sleep(2)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("pages", help="comma-separated page numbers, e.g. 40,88,108")
    ap.add_argument("--mode", default="structure", choices=["structure", "default"])
    ap.add_argument("--force", action="store_true", help="overwrite even if shorter")
    a = ap.parse_args()

    proj = Project(a.project)
    key = get_api_key()
    pages = [int(x) for x in a.pages.split(",") if x.strip()]

    for pg in pages:
        cf = proj.cache_page(pg)
        old = cf.read_text(encoding="utf-8") if cf.exists() else ""
        md = robust(proj, pg, a.mode, key)
        if md and (a.force or len(md) > len(old) * 0.9):
            if old:
                (proj.cache / f"p{pg:03d}.prev.bak").write_text(old, encoding="utf-8")
            cf.write_text(md, encoding="utf-8")
            print(f"p{pg}: re-OCR {a.mode} PROMOTED {len(old)}->{len(md)}ch")
        else:
            print(f"p{pg}: kept existing ({a.mode}={len(md) if md else 'FAIL'}ch vs {len(old)}ch)")


if __name__ == "__main__":
    main()
