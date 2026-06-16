#!/usr/bin/env python3
"""Phase 1: OCR every page of the project PDF with Typhoon OCR 1.5 (default mode).

Idempotent: skips pages already in <project>/cache/. Concurrency=2, rate-limited
under the hosted 20 req/min cap, retry + structure-mode fallback per page.

usage: python pipeline/build_ocr.py "output/<doc>"   # doc folder under output/
"""
import time
import json
import threading
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import fitz
from typhoon_ocr import ocr_document

from common import project_from_argv, get_api_key

proj = project_from_argv()
proj.ensure_dirs()
KEY = get_api_key()
N = len(fitz.open(str(proj.pdf)))

MIN_INTERVAL = 3.2  # seconds between request starts -> ~18-19/min (< 20/min cap)
_lock = threading.Lock()
_last = [0.0]


def throttle():
    with _lock:
        wait = MIN_INTERVAL - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()


def page_source(pg):
    """Return (path, page_num) for the OCR call. Prefer pre-rendered image over PDF+Poppler."""
    for ext in (".png", ".webp"):
        img = proj.images / f"page-{pg:03d}{ext}"
        if img.exists():
            return str(img), 1
    return str(proj.pdf), pg


def ocr_page(pg, tries=4):
    out = proj.cache_page(pg)
    if out.exists() and out.stat().st_size > 0:
        return pg, "cached", 0.0
    src, pnum = page_source(pg)
    last = None
    for attempt in range(tries):
        throttle()
        t0 = time.time()
        try:
            md = ocr_document(src, task_type="default", page_num=pnum,
                              api_key=KEY, model="typhoon-ocr")
            out.write_text(md, encoding="utf-8")
            return pg, "ok", time.time() - t0
        except json.JSONDecodeError as e:
            last = f"json:{e}"
        except Exception as e:
            last = repr(e)
        time.sleep(2.0 * (attempt + 1))  # backoff (also covers 429)
    try:  # fallback: structure mode once
        throttle()
        md = ocr_document(src, task_type="structure", page_num=pnum,
                          api_key=KEY, model="typhoon-ocr")
        out.write_text(md, encoding="utf-8")
        return pg, "ok(structure-fallback)", 0.0
    except Exception as e:
        return pg, f"FAILED {last} | {e!r}", 0.0


def main():
    todo = [p for p in range(1, N + 1) if not proj.cache_page(p).exists()]
    print(f"{proj.root.name}: {N} pages, {N - len(todo)} cached, {len(todo)} to OCR")
    done = ok = fail = 0
    t_start = time.time()
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(ocr_page, p): p for p in todo}
        for f in as_completed(futs):
            pg, status, _ = f.result()
            done += 1
            if status.startswith("ok"):
                ok += 1
            elif status != "cached":
                fail += 1
                print(f"  !! p{pg:03d} {status}")
            if done % 20 == 0 or done == len(todo):
                print(f"  {done}/{len(todo)} done ({ok} ok, {fail} fail) "
                      f"elapsed {(time.time() - t_start) / 60:.1f}min")
    failed = [p for p in range(1, N + 1)
              if not proj.cache_page(p).exists() or proj.cache_page(p).stat().st_size == 0]
    print(f"DONE in {(time.time() - t_start) / 60:.1f}min. "
          f"cached={N - len(failed)}/{N}, failed={failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
