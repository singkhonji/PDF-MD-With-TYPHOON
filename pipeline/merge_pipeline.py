#!/usr/bin/env python3
"""DEPRECATED — use rebuild_docs.py instead.

This script was designed for a two-source workflow (PDFX skeleton from
pdfplumber + Typhoon OCR overlay). The current workflow uses a single
source (Typhoon OCR only).

Redirects to rebuild_docs.py.
"""
import sys
import pathlib

print("merge_pipeline.py is deprecated. Use rebuild_docs.py instead.")
rebuild = pathlib.Path(__file__).resolve().parent / "rebuild_docs.py"

# Forward to rebuild_docs
sys.argv[0] = str(rebuild)
with open(rebuild) as f:
    exec(f.read())
