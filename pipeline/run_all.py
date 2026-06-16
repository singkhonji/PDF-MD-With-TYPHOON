#!/usr/bin/env python3
"""Orchestrator: run the whole PDF→MD pipeline for one project.

  phase 1  build_ocr      OCR every page (Typhoon 1.5 default mode)
  phase 2  merge          merge OCR into the PDFX skeleton
  phase 3a qa_formulas    formula QA (KaTeX render-back)
  phase 3b qa_audit       structure / numeric / garbage / repetition QA

With --auto-remediate, pages flagged for truncation or table-loops are
re-OCR'd once in structure mode, then merge + QA re-run (the validated recipe).

usage: python pipeline/run_all.py projects/<name> [--auto-remediate]
"""
import sys
import re
import subprocess
import argparse
import pathlib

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

    if run("build_ocr.py", proj_dir) != 0:
        sys.exit("build_ocr reported failed pages — re-run to resume, then continue.")
    run("merge_pipeline.py", proj_dir)
    run("qa_formulas.py", proj_dir)
    run("qa_audit.py", proj_dir)

    if a.auto_remediate:
        report = pathlib.Path(proj_dir) / "output" / "qa_audit_report.md"
        pages = flagged_pages(report)
        if pages:
            print(f"\n>>> auto-remediate: re-OCR {pages} in structure mode")
            run("reocr_pages.py", proj_dir, ",".join(map(str, pages)), "--mode", "structure")
            run("merge_pipeline.py", proj_dir)
            run("qa_formulas.py", proj_dir)
            run("qa_audit.py", proj_dir)
        else:
            print("\n>>> auto-remediate: no truncation/loop pages flagged")

    print(f"\nDONE → {proj_dir}/output/  (document.md + formula_qa_report.md + qa_audit_report.md)")


if __name__ == "__main__":
    main()
