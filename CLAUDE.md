# CLAUDE.md — guidance for AI agents working in this repo

## What this is
A reusable pipeline that converts Thai+English technical PDFs into high-fidelity
Markdown knowledge bases. Uses **Typhoon OCR 1.5** (accurate Thai/English + LaTeX
formulas + GFM tables) with per-page images as ground truth.

## Project structure
Flat, repo-root relative. Source PDFs share one `input/`; each document gets one
`output/<doc>/` deliverable folder and a sibling `cache/<doc>/`. A document is
identified by its `output/<doc>/` folder; `<base>` = `<doc>` minus any leading
`NNN ` numeric prefix, and is the PDF/markdown stem.
```
<repo-root>/
├── input/
│   └── <base>.pdf            # source PDF (gitignored — large)
├── cache/                    # per-page OCR (gitignored, regenerable)
│   └── <doc>/p001.md … pNNN.md
└── output/                   # deliverables (tracked) — exactly 3 artifact types per doc
    └── <doc>/                # e.g. "002 High_Voltage_Engineering"
        ├── images/           # page-001.webp … page-NNN.webp (AI re-read reference)
        ├── <base>.md         # merged knowledge base
        └── README.md         # metadata + embedded formula/audit QA (no standalone reports, no zip)
```
**Output rule:** `output/<doc>/` contains only `images/` + `<base>.md` + `README.md`.
QA reports are embedded into README between `<!-- QA-REPORTS:START/END -->` markers by
`finalize_output.py`; no standalone `*_report.md`, no `.zip` packs.

## Golden rules
1. **Fidelity over prettiness.** The `.md` must match the source PDF. If the source
   document is itself inconsistent (e.g. prints `23×10 = 2300`), reproduce it
   verbatim — do **not** "correct" it. The page image is always authoritative.
2. **Never commit secrets.** The Typhoon key lives in `.env` (gitignored). Code reads
   it via `TYPHOON_OCR_API_KEY` (see `pipeline/common.py:get_api_key`).
3. **Only fix markup, not content.** Legitimate fixes: invalid LaTeX that won't render
   (`}}`, unescaped `%`), HTML entities in formulas (`&lt;`→`<`), `\sqrt[3]`→`\sqrt{3}`
   cube-root misread. These change *rendering/encoding*, not the meaning.
4. **Edit the cache, then rebuild.** Per-page OCR lives in `cache/<doc>/p<NNN>.md`.
   Fix there and run `rebuild_docs.py` so changes are reproducible; don't hand-edit
   `output/<doc>/<base>.md` (it's regenerated).

## Pipeline (all scripts take an `output/<doc>` ref; see `pipeline/common.py:Project`)
- `build_ocr.py` — OCR from PDF (`input/<base>.pdf`), `task_type="default"`. Concurrency 2,
  throttled <20 req/min, retries then falls back to `structure` mode. Resumable (skips cached).
- `rebuild_docs.py` — **Primary merge tool.** Reads frontmatter + anchors from
  current `output/<doc>/<base>.md` (the "skeleton"), swaps in OCR text from `cache/<doc>/`.
  Emits `.webp` image refs; strips duplicate image refs from cache automatically.
- `merge_pipeline.py` — **Deprecated.** Redirects to `rebuild_docs.py`.
- `qa_formulas.py` + `validate_katex.js` — KaTeX render-back of every formula.
- `qa_audit.py` — 9 checks (coverage, structure, numeric-consistency, units, garbage
  `?`/`�`, repetition/loop, truncation, ragged tables, dangling Thai marks).
- `reocr_pages.py` — Targeted re-OCR. Usage:
  `python pipeline/reocr_pages.py "output/<doc>" <page> --mode v1.5`
- `finalize_output.py` — Collapse to the 3-artifact output: `images/*.png → *.webp`
  (q90, ≤1600px), rewrite `.md` refs, embed formula+audit reports into README between
  `<!-- QA-REPORTS:START/END -->`, delete the standalone reports. **Run last** (it
  consumes the report files). Idempotent if QA is re-run first.
- `run_all.py` — Orchestrates build → rebuild → QA → finalize; `--auto-remediate`
  re-OCRs truncation/loop pages then re-merges + re-QAs before finalize.

## task_type cheat-sheet
- **v1.5** → Clean markdown + Thai figure descriptions (`<figure>...</figure>`).
  Best for general re-OCR. No HTML entities, no structure artifacts.
- **default** → LaTeX `$$\frac{}{}$$` + GFM tables. Good for numeric tables.
- **structure** → HTML tables; recovers dense pages where default loops/truncates.
  Emits malformed `rowspan='"2"'` that needs cleanup.

## Common OCR fixes (edit cache → rebuild → QA)
| Symptom | Fix | Script |
|---------|-----|--------|
| `&lt;` `&gt;` in LaTeX | Replace with `<` `>` | Manual |
| `\sqrt[3]{3}` | Replace with `\sqrt{3}` | Manual |
| `E_{1}_{max}` | Replace with `E_{1,\max}` | Manual |
| `}}` extra closing brace | Remove one `}` | Manual |
| `%` in `\text{}` | Escape as `\%` | Manual |
| `dotdotdot...` loop | Re-OCR page | `reocr_pages.py` |
| `\quad\quad...` loop | Re-OCR page | `reocr_pages.py` |
| Content dropped/truncated | Re-OCR page | `reocr_pages.py` |

## Known failure modes (small-VLM)
- **Looping** on dense pages → `qa_audit` repetition check → re-OCR.
- **Truncation/drops** (content vanishes) → truncation check → re-OCR.
- **HTML entities in LaTeX** (`&lt;` `&gt;` `&amp;`) → KaTeX fails → fix cache.
- **`\sqrt[3]` misread** (cube-root for square-root) → formula QA flags → fix cache.
- **Coefficient misreads** (`1.25`→`125`, `12.5`→`12,5`) → number-consistency check.

## QA workflow (per document; `<doc>` = the folder under output/)
```
# 1. Run QA
python pipeline/qa_formulas.py "output/<doc>"
python pipeline/qa_audit.py   "output/<doc>"

# 2. Fix issues in cache/<doc>/p<NNN>.md

# 3. Rebuild
python pipeline/rebuild_docs.py "output/<doc>"

# 4. Re-run QA to verify

# 5. (optional) Re-OCR broken pages
python pipeline/reocr_pages.py "output/<doc>" <comma-separated-pages> --mode v1.5

# 6. Finalize: images→webp, embed QA into README (no standalone reports, no zip)
python pipeline/finalize_output.py "output/<doc>"
```
> Note: step 6 deletes the standalone `*_report.md`. To re-QA later, re-run steps 1+6
> (the QA scripts regenerate the report files, then finalize re-embeds them).

## When adding a new document
1. Put the source PDF at `input/<base>.pdf`.
2. Create the output folder `output/<doc>/` (e.g. `output/003 My_Book`); `<base>` is
   `<doc>` minus any leading `NNN ` prefix and must match the PDF stem.
3. Render full-page images to `output/<doc>/images/` (webp; `finalize_output.py` will
   convert any PNGs).
4. `python pipeline/build_ocr.py "output/<doc>"`  → OCR to `cache/<doc>/`.
5. `python pipeline/rebuild_docs.py "output/<doc>"`  → build `output/<doc>/<base>.md`.
6. Run the QA suite, then `python pipeline/finalize_output.py "output/<doc>"`.
   (Or just `python pipeline/run_all.py "output/<doc>"` for steps 4–6.)
7. Hand-author the top of `output/<doc>/README.md` (metadata + QA summary); the QA
   report block is filled in automatically.
