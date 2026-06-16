# มาตรฐานระบบแจ้งเหตุเพลิงไหม้ฉบับร่าง — Typhoon OCR Knowledge Base

**ผู้จัดทำ:** วิศวกรรมสถานแห่งประเทศไทย (วสท.) | **EIT Standard 02-2002** | **181 หน้า** | **ภาษา:** ไทย+อังกฤษ

**สถานะ:** ฉบับร่าง สำหรับเทคนิคพิจารณ์ 20 กรกฎาคม 2561 | **เวอร์ชัน:** V.3-2017

---

## 📦 Structure

```
input/
  มาตรฐานระบบแจ้งเหตุเพลิงไหม้ฉบับร่าง.pdf   ← source PDF
output/003 มาตรฐานระบบแจ้งเหตุเพลิงไหม้ฉบับร่าง/
  images/                                    ← page-001.webp … page-181.webp
  มาตรฐานระบบแจ้งเหตุเพลิงไหม้ฉบับร่าง.md    ← 181-page merged knowledge base
  README.md                                  ← ไฟล์นี้ (เมตาดาทา + QA reports)
cache/003 มาตรฐานระบบแจ้งเหตุเพลิงไหม้ฉบับร่าง/  ← p001.md … p181.md (gitignored)
```

| Artifact | Size |
|---------|------|
| `images/` (181 หน้า, WebP q90 ≤1600px) | ~19.7 MB |
| `มาตรฐานระบบแจ้งเหตุเพลิงไหม้ฉบับร่าง.md` | ~534 KB |

## ✅ QA Summary

| ตรวจ | ผล |
|------|-----|
| KaTeX failures | **0** / 66 formulas |
| Structure issues | **0** |
| Truncation/loop | **0** |
| Ragged tables | **0** |
| Dangling Thai marks | **0** |
| Garbage markers | **0** |
| **TOTAL issues** | **0** ✅ |

---

<!-- QA-REPORTS:START -->

## 📋 Formula-Fidelity QA Report

- formulas detected: **66** across **15** pages
- KaTeX render-back failures: **0**
- total flagged (render or numeric-risk): **0**

> Check each flagged formula against the authoritative page image `images/page-NNN.webp`.
> KaTeX fail = invalid syntax (likely OCR slip). numeric flag = check coefficient/decimal.

| page | image | kind | formula | issue |
| --- | --- | --- | --- | --- |

## 📋 QA Audit Report (structure + numeric)

- coverage issues: **0**
- structure issues: **0**
- number-consistency checks run: **3**, mismatches: **0**
- unit-drop flags: **0**
- garbage markers (`?` / `�`): **0** occurrences on **0** pages
- repetition/loop flags: **0**
- truncation/short-coverage flags: **0**
- ragged-table flags: **0**
- dangling Thai-mark flags: **0**
- structure-fallback / HTML-table pages (info): **2** [20, 157]
- **TOTAL issues to review: 0**

## Coverage
- ✅ none

## Structure
- ✅ none

## Number-consistency mismatches (check vs page image)
- ✅ none

## Possible dropped units
- ✅ none

## Garbage markers ? / � (undecoded glyphs — check vs page image)
- ✅ none

## Repetition / loop (VLM decoding instability — check vs page image)
- ✅ none

## Truncation / short coverage (OCR << PDFX — possible dropped content)
- ✅ none

## Ragged tables (inconsistent column counts)
- ✅ none

## Dangling Thai tone/vowel marks (misplaced)
- ✅ none

<!-- QA-REPORTS:END -->

