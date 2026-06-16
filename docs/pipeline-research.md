# Method & tool comparison

## The problem
Convert a 171-page Thai+English engineering manual (formulas, tables, figures) to
clean Markdown for an AI knowledge base, with **near-100% formula fidelity**.

## Why PDFX alone wasn't enough
PDFX gives an excellent skeleton (heading hierarchy, page anchors, one full-page
image per page) but extracts body text with `pdfplumber` (`ocr: false`). On Thai it
breaks combining marks — `ข้อกำหนด` → `ข้อก าหนด` (the vowel `ำ` splits off) — and on
formulas it drops the middle of stacked fractions (`I = 6000/220` becomes `I = / 220`).

## Why Typhoon OCR 1.5 (hosted)
[Typhoon OCR 1.5](https://opentyphoon.ai/model/typhoon-ocr) is a 2B Qwen3-VL-based
bilingual document OCR. It reads the rendered page image, so it fixes the Thai marks
and recovers formulas as LaTeX. It is the **only** option in the field with direct
evidence on Thai documents (most competitors benchmark EN/CH only). The "slowness"
originally observed came from running it locally without a GPU — the **hosted** API
does 171 pages in ~10–20 min.

## Options considered (summary)
| option | Thai | formula | tables | notes |
|---|---|---|---|---|
| **Typhoon OCR 1.5 (hosted)** ✅ | High | Med-High | High | proven Thai; LaTeX in `default` mode; no GPU |
| PaddleOCR-VL 0.9B | Med-High? | High | High | fast, but Thai-specific accuracy unverified; needs self-host |
| dots.ocr 1.7B | Med-High? | Med-High | High | strong multilingual layout; Thai unverified; self-host |
| olmOCR 2 / Marker / MinerU | Low-Med | Med-High | High | EN-focused; Thai weak/unverified; self-host |
| Nanonets-OCR2 | Low? | High | High | Thai not in announced language list |
| **Mathpix** | Med | **High (best)** | High | gold standard for equations→LaTeX; good as a formula QA cross-check |
| Azure DI / Google DocAI / Textract | Med | Low | High | Thai OK, but no real formula→LaTeX |

> Confidence: Typhoon's Thai accuracy is confirmed (official benchmarks + our pilot).
> Thai-specific accuracy of the self-host VLMs is **inferred, not verified** — their
> public benchmarks are EN/CH or multilingual aggregates.

## The chosen hybrid
`PDFX skeleton (structure + page images)` + `Typhoon OCR 1.5 default mode (body text,
LaTeX, tables)`, merged page-by-page, with the page image kept as the authoritative
fallback for equations. `structure` mode is used as a targeted fallback for dense
tables where `default` mode loops or truncates.

## Validated findings from the pilot (14 pages, then full 171)
- **Thai marks + subscripts**: fixed vs PDFX. ✅
- **`default` mode emits real LaTeX** (`$$\frac{P}{V}$$`); `structure` mode mangles
  formula definitions into HTML tables → use `default` as the global default.
- For **numeric data tables**, `default`/GFM is often *cleaner* than `structure`/HTML.
- **Even Typhoon isn't perfect**: occasional coefficient misreads (`1.25`→`125`),
  LaTeX slips (`}}`), and — on dense load-schedule tables — **looping/truncation**.
  Hence the QA layer + `structure`-mode auto-remediation.
- Typhoon was faithful even where the **source document itself** was inconsistent
  (it reproduced `23×10 = 2300` exactly) — strong evidence of OCR accuracy.

## Formula-fidelity strategy
1. Force LaTeX output (`default` mode).
2. KaTeX render-back to catch syntax-broken formulas (`qa_formulas.py`).
3. Number-consistency check to catch arithmetic-inconsistent formulas (`qa_audit.py`).
4. Keep the page image as the cited authoritative fallback (PDFX frontmatter says so).
5. Optional: cross-check critical pages with Mathpix for a second LaTeX opinion.
