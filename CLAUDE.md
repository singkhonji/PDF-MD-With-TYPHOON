# CLAUDE.md — guidance for AI agents working in this repo

## What this is
A reusable pipeline that converts a Thai+English technical PDF into a high-fidelity
Markdown knowledge base. It merges a **PDFX skeleton** (structure + page images) with
**Typhoon OCR 1.5** text (accurate Thai/English + LaTeX formulas + tables).

## Golden rules
1. **Fidelity over prettiness.** The `.md` must match the source PDF. If the source
   document is itself inconsistent (e.g. prints `23×10 = 2300`), reproduce it
   verbatim — do **not** "correct" it. The page image is always authoritative.
2. **Never commit secrets.** The Typhoon key lives in `.env` (gitignored). Code reads
   it via `TYPHOON_OCR_API_KEY` (see `pipeline/common.py:get_api_key`). There is no
   `api_key.env` in the repo.
3. **Only fix markup, not content.** Legitimate fixes: invalid LaTeX that won't render
   (`}}`, unescaped `%`), a Thai consonant misread as a Latin look-alike (`ส`→`g`,
   `ต`→`t`). These change *rendering/encoding*, not the meaning.
4. **Edit the cache, then re-merge.** Per-page OCR lives in `projects/<name>/cache/
   p<NNN>.md`. Fix there and re-run `merge_pipeline.py` so changes are reproducible;
   don't hand-edit `output/document.md` (it's regenerated).

## Pipeline (all scripts take a project dir; see `pipeline/common.py:Project`)
- `build_ocr.py` — OCR every page, `task_type="default"` (emits LaTeX + GFM tables).
  Resumable (skips cached pages), concurrency 2, throttled <20 req/min, retries then
  falls back to `structure` mode.
- `merge_pipeline.py` — keeps PDFX frontmatter + `<!-- page N | header -->` +
  `![Page N](images/page-NNN.png)`, swaps in OCR body, adds `> source: … p.N`.
- `qa_formulas.py` + `validate_katex.js` — KaTeX render-back of every formula.
- `qa_audit.py` — 9 checks (coverage, structure, numeric-consistency, units, garbage
  `?`/`�`, repetition/loop, truncation, ragged tables, dangling Thai marks).
- `reocr_pages.py` — targeted re-OCR (default mode loops/drops on dense pages;
  `structure` mode recovers them). Only overwrites if the new output is larger.
- `run_all.py` — orchestrates the above; `--auto-remediate` re-OCRs truncation/loop
  pages in structure mode then re-merges + re-QAs.

## task_type cheat-sheet (validated)
- **default** → LaTeX `$$\frac{}{}$$` + GFM tables. Best default; cleaner numeric tables.
- **structure** → HTML tables; better for complex merged-header tables and recovers
  dense pages where default loops/truncates. Emits malformed `rowspan='"2"'` that
  `merge_pipeline.clean_ocr` normalizes.

## Known failure modes to watch (small-VLM)
- **Looping** on dense tables (a row repeats 20×) → `qa_audit` repetition check → re-OCR structure.
- **Truncation/drops** (a whole table vanishes, sometimes with hallucinated filler) →
  truncation check → re-OCR structure.
- **Coefficient misreads** (`1.25`→`125`, `12.5`→`12,5`) → number-consistency check;
  always confirm against the page image.

## When adding a new document
Create `projects/<slug>/{input/source.pdf, pdfx/skeleton.md, pdfx/images/}` then
`python pipeline/run_all.py projects/<slug> --auto-remediate`. Only `output/document.md`
and the two QA reports are tracked by git; the rest is regenerable and gitignored.
