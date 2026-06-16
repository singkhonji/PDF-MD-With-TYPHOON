# QA checks reference

The pipeline does not guarantee 100% accuracy — it produces a **worklist** of pages
to confirm against the authoritative page image (`output/images/page-NNN.png`).
Two reports are written to `output/`.

## `formula_qa_report.md` (from `qa_formulas.py`)
Every `$...$` / `$$...$$` formula is checked.

| check | catches | confidence |
|---|---|---|
| **KaTeX render-back** | invalid LaTeX that won't render — stray `}}`, unescaped `%` inside `\text{}`, broken `\frac` | high — a failure is almost always a real OCR/markup slip |
| **comma-decimal** | `12,5` that should be `12.5` | medium |
| **unbalanced braces** | `{`/`}` count mismatch | high |

What it **cannot** catch: a formula that is valid LaTeX but has a **wrong value**
(e.g. `1.25` misread as `125`). Use the number-consistency check below and human review.

## `qa_audit.md` (from `qa_audit.py`) — 9 checks
| check | catches | notes |
|---|---|---|
| **coverage** | any page with missing/empty OCR | must be 0 |
| **structure** | wrong anchor/image count, missing image file, missing frontmatter | must be 0 |
| **number-consistency** | `a/b=c`, `a×b=c`, `\frac{a}{b}=c` arithmetic that doesn't match (catches `1.25`→`125`) | may be a faithfully-OCR'd source error — verify, don't blindly "fix" |
| **units** | electrical units (kVA/kV/Ω/cosφ) present in PDFX but dropped by OCR | can false-positive when OCR is *more* correct than PDFX |
| **garbage** | `?` and `�` (U+FFFD) — glyphs that failed to decode | in a Thai doc `?` is almost always an artifact |
| **repetition/loop** | a prose line repeated ≥3–4×, or a table row ≥6× (small-VLM looping) | table markup excluded to avoid false positives |
| **truncation** | OCR text <50% the length of PDFX text — possible dropped content | the highest-value check; caught whole dropped tables |
| **ragged tables** | GFM tables whose rows have inconsistent `|` counts | **noisy** — complex merged headers legitimately differ; eyeball only |
| **dangling Thai marks** | tone/vowel mark after a space/ASCII char — misplaced or leaked ` ำ` | catches `ส`→`g`, `ต`→`t` consonant misreads |

## Recommended human pass
1. Fix everything in `formula_qa_report.md` (re-render with KaTeX until clean).
2. For each **number-consistency** and **truncation** flag, open the page image:
   - if OCR is wrong → fix the cache file, re-merge;
   - if the **source itself** is inconsistent → leave it (fidelity).
3. Skim **ragged tables** quickly; most are fine.
4. Spot-check the densest formula/table pages even if unflagged — automated checks
   miss "valid-but-wrong-value" errors.

## Pass criteria before using as a knowledge base
- coverage = 0, structure = 0, KaTeX failures = 0, garbage = 0, repetition = 0.
- truncation flags all reviewed (re-OCR'd or confirmed legitimately short).
- a human has eyeballed the formula-heavy pages against the images.
