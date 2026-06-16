#!/usr/bin/env python3
"""Orchestrator: run the whole PDF→MD pipeline for one project.

  phase 1  build_ocr        OCR every page (Typhoon 1.5 default mode)
  phase 1.5 auto_fix_cache  auto-fix HTML entities + Latin-before-Thai misreads
  phase 2  rebuild_docs     merge OCR cache into <base>.md
  phase 3a qa_formulas      formula QA (KaTeX render-back)
  phase 3b qa_audit         structure / numeric / garbage / repetition QA
  phase 4  finalize_output  images->webp, embed QA into README (3-artifact output)

With --auto-remediate, pages flagged for truncation or table-loops are
re-OCR'd once in structure mode, then rebuild + QA re-run (the validated recipe)
before the finalize step.

usage: python pipeline/run_all.py <output-doc> [--auto-remediate]
       (<output-doc> = the doc folder under output/, e.g. "output/002 High_Voltage_Engineering")
"""
import sys
import re
import subprocess
import argparse
import pathlib

from common import Project

HERE = pathlib.Path(__file__).resolve().parent


def run(script, *args):
    cmd = [sys.executable, str(HERE / script), *args]
    print(f"\n===== {script} {' '.join(args)} =====")
    r = subprocess.run(cmd)
    return r.returncode


def flagged_pages(report_path):
    """Pages listed under truncation or repetition sections of the audit report."""
    if not report_path.exists():
        return []
    txt = report_path.read_text(encoding="utf-8")
    pages = set()
    for sec in ("Truncation / short coverage", "Repetition / loop"):
        m = re.search(rf"## {re.escape(sec)}.*?(?=\n## |\Z)", txt, re.S)
        if m:
            pages.update(int(p) for p in re.findall(r"\bp(\d+):", m.group(0)))
    return sorted(pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--auto-remediate", action="store_true",
                    help="re-OCR truncation/loop pages in structure mode, then re-merge + re-QA")
    a = ap.parse_args()
    proj_dir = a.project
    proj = Project(proj_dir)

    if run("build_ocr.py", proj_dir) != 0:
        sys.exit("build_ocr reported failed pages — re-run to resume, then continue.")
    run("auto_fix_cache.py", proj_dir)
    run("rebuild_docs.py", proj_dir)
    run("qa_formulas.py", proj_dir)
    run("qa_audit.py", proj_dir)

    if a.auto_remediate:
        report = proj.output / "qa_audit_report.md"
        pages = flagged_pages(report)
        if pages:
            print(f"\n>>> auto-remediate: re-OCR {pages} in structure mode")
            run("reocr_pages.py", proj_dir, ",".join(map(str, pages)), "--mode", "structure")
            run("rebuild_docs.py", proj_dir)
            run("qa_formulas.py", proj_dir)
            run("qa_audit.py", proj_dir)
        else:
            print("\n>>> auto-remediate: no truncation/loop pages flagged")

    # phase 4: collapse to the 3-artifact output (must run last — it consumes the
    # standalone QA reports by embedding them into README).
    run("finalize_output.py", proj_dir)

    print(f"\nDONE → {proj.output}  (images/*.webp + {proj.base}.md + README.md)")


if __name__ == "__main__":
    main()
