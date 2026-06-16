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
output/<doc>/              # exactly 3 artifact types
├── images/                # page-001.webp … (compressed page renders, AI reference)
├── <base>.md              # merged Markdown knowledge base
└── README.md              # metadata + embedded formula/audit QA (no standalone reports)
```
Every page keeps `<!-- page N -->`, `![Page N](images/page-NNN.webp)`, and a
`<!-- ref: pdf_page=N ... -->` line so the source PDF stays citable.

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
Flat, repo-root layout — source PDFs share one `input/`, each document gets one
`output/<doc>/` folder (and a sibling `cache/<doc>/`). `<base>` = `<doc>` minus any
leading `NNN ` prefix, and matches the PDF stem.
```
input/<base>.pdf                 # the source PDF
output/<doc>/                    # e.g. output/002 High_Voltage_Engineering/
└── images/                      # page renders (PNG or WebP; finalize converts to WebP)
cache/<doc>/                     # per-page OCR (created by the pipeline)
```
```bash
python pipeline/run_all.py "output/<doc>" --auto-remediate
```
`--auto-remediate` re-OCRs any page flagged for truncation or table-loops in
**structure mode** (which recovers dense tables), re-merges + re-runs QA, then finalizes.

### Or run phases individually
```bash
python pipeline/build_ocr.py       "output/<doc>"   # 1. OCR all pages (resumable)
python pipeline/rebuild_docs.py    "output/<doc>"   # 2. merge OCR cache into <base>.md
python pipeline/qa_formulas.py     "output/<doc>"   # 3a. formula QA (KaTeX)
python pipeline/qa_audit.py        "output/<doc>"   # 3b. structural/numeric QA
python pipeline/reocr_pages.py     "output/<doc>" 40,88,108 --mode structure  # fix bad pages
python pipeline/finalize_output.py "output/<doc>"   # 4. images→webp + embed QA into README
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
pipeline/   reusable engine — every script takes an "output/<doc>" ref
input/      source PDFs (gitignored — large)
cache/      per-page OCR, cache/<doc>/ (gitignored, regenerable)
output/     deliverables, output/<doc>/ = images/ + <base>.md + README.md (tracked)
docs/       method + QA reference
```
A document is identified by its `output/<doc>/` folder. Source PDFs and the OCR cache
are gitignored; the per-doc `images/` (WebP), `<base>.md`, and `README.md` are tracked.
