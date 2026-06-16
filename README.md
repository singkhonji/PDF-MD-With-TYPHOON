# PDF → Markdown with Typhoon OCR

High-fidelity PDF→Markdown pipeline for **Thai + English technical documents** with
**formulas, tables, and figures** — built for use as an AI/RAG knowledge base.

It combines two things:

- **PDFX skeleton** — heading hierarchy, page anchors, and one full-page image per page (the structure you want).
- **[Typhoon OCR 1.5](https://opentyphoon.ai/model/typhoon-ocr)** (hosted) — accurate Thai/English text, LaTeX formulas, and tables that replace PDFX's `pdfplumber` body text.

> **Why?** `pdfplumber` (what PDFX uses for text) breaks Thai vowel/tone marks
> (`ข้อกำหนด` → `ข้อก าหนด`) and drops parts of formulas. Typhoon OCR reads the
> rendered page image instead and fixes both — while we keep PDFX's clean structure
> and the page images as the **authoritative fallback** for equations.

## What you get per document
```
projects/<name>/output/
├── document.md            # merged Markdown: PDFX structure + Typhoon OCR body
├── images/                # full-page renders (authoritative for formulas/figures)
├── formula_qa_report.md   # every flagged LaTeX formula + page image link
└── qa_audit_report.md     # 9-category structural/numeric QA
```
Every page keeps `<!-- page N -->`, `![Page N](images/page-NNN.png)`, and a
`> source: <pdf> p.N` line so the PDF stays citable.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # typhoon-ocr, pymupdf
npm install                              # katex (for formula QA)
brew install poppler                     # pdftoppm, used by typhoon-ocr
cp .env.example .env                     # then put your TYPHOON_OCR_API_KEY in .env
```
Get a key at <https://opentyphoon.ai>.

## Run
Lay out a project, then run the whole pipeline:
```
projects/<name>/
├── input/source.pdf       # the PDF
└── pdfx/
    ├── skeleton.md        # PDFX Markdown (frontmatter + <!-- page N --> anchors)
    └── images/            # page-001.png … (one full-page render per page)
```
```bash
python pipeline/run_all.py projects/<name> --auto-remediate
```
`--auto-remediate` re-OCRs any page flagged for truncation or table-loops in
**structure mode** (which recovers dense tables), then re-merges and re-runs QA.

### Or run phases individually
```bash
python pipeline/build_ocr.py      projects/<name>   # 1. OCR all pages (resumable)
python pipeline/merge_pipeline.py projects/<name>   # 2. merge into PDFX skeleton
python pipeline/qa_formulas.py    projects/<name>   # 3a. formula QA (KaTeX)
python pipeline/qa_audit.py       projects/<name>   # 3b. structural/numeric QA
# fix a few bad pages by hand if needed:
python pipeline/reocr_pages.py    projects/<name> 40,88,108 --mode structure
```

## Performance & cost (hosted API)
- ~6–7 s/page; **171 pages ≈ 10–20 min** (rate-limited to <20 req/min, concurrency 2).
- `build_ocr.py` is **checkpointed** — it skips cached pages, so a re-run resumes.
- No GPU required. Cost is per-page Typhoon API usage only.

## Quality assurance
The pipeline can't guarantee 100% on its own — it produces a **reviewable worklist**.
See [docs/qa-checks.md](docs/qa-checks.md). Key idea: automated checks catch
*syntax-broken* formulas and *dropped/looped* content; a human confirms the few
flagged pages against the page image, which is always the source of truth.

Two things automated QA **cannot** catch and that need human eyes:
- a formula that is valid LaTeX but has a wrong value (e.g. `1.25` read as `125`)
  — the number-consistency check catches the arithmetic ones, not all;
- content the OCR reproduced faithfully from a source that is itself wrong.

## Method & trade-offs
See [docs/pipeline-research.md](docs/pipeline-research.md) for the tool comparison
(Typhoon vs dots.ocr / PaddleOCR-VL / olmOCR / Marker / Mathpix / commercial APIs)
and why this hybrid was chosen.

## Layout
```
pipeline/   reusable engine (generic — takes a project dir)
docs/       method + QA reference
projects/   per-document working dirs (data gitignored; only output .md + QA reports tracked)
```
