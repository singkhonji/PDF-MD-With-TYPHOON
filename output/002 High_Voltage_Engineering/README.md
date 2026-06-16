# วิศวกรรมไฟฟ้าแรงสูง — Typhoon OCR Knowledge Base

**ผู้แต่ง:** ณัฐพงศ์ ตัณฑนุช | **สำนักพิมพ์:** คณะวิศวกรรมศาสตร์ มธ., 2564 | **420 หน้า** | **ภาษา:** ไทย+อังกฤษ

---

## 📦 Structure

ทั้งโปรเจกต์วางแบบ flat — `input/` (PDF ต้นฉบับรวม), `output/<doc>/` (deliverable),
`cache/<doc>/` (OCR ต่อหน้า, gitignored). โฟลเดอร์ `output/<doc>/` มี **3 ชนิดไฟล์** เท่านั้น:

```
input/
  High_Voltage_Engineering.pdf      ← source PDF (master + citation)
output/002 High_Voltage_Engineering/
  images/                           ← page-001.webp … page-420.webp (อ้างอิงต่อหน้า)
  High_Voltage_Engineering.md       ← 420-page merged knowledge base
  README.md                         ← ไฟล์นี้ (เมตาดาทา + QA reports ครบในตัว)
cache/002 High_Voltage_Engineering/ ← p001.md … p420.md (gitignored, regenerable)
```

| Artifact | Size |
|---------|------|
| `images/` (420 หน้า, WebP q90 ≤1600px) | ~40 MB |
| `High_Voltage_Engineering.md` | ~1.3 MB |

## 🏗️ Markdown Structure

```markdown
<!-- page N | context -->
![Page N](images/page-NNN.webp)
<!-- ref: pdf_page=N source_image=images/page-NNN.webp -->
```

- รูปต่อหน้าเป็น **WebP q90 (≤1600px)** — ขนาดที่ AI อ่านจริง คุณภาพเท่าต้นฉบับ
- สมการเป็น LaTeX `$...$` / `$$...$$` — ผ่าน KaTeX validate ทั้งหมด
- ตารางเป็น GFM — `<!-- verify: ... -->` กำกับทุกสมการ
- รูป/ไดอะแกรม → `> 📷 ...` footer — ต้องดูจาก page image

## 🔧 วิธีแก้ไข + Rebuild

ทุกสคริปต์รับ path ของโฟลเดอร์ doc ใต้ `output/`:

1. แก้ไข `cache/002 High_Voltage_Engineering/p<NNN>.md` (หน้าใดหน้าหนึ่ง)
2. Rebuild: `python pipeline/rebuild_docs.py "output/002 High_Voltage_Engineering"`
3. QA: `python pipeline/qa_formulas.py "output/002 High_Voltage_Engineering"` +
   `python pipeline/qa_audit.py "output/002 High_Voltage_Engineering"`
4. Re-OCR ถ้าจำเป็น: `python pipeline/reocr_pages.py "output/002 High_Voltage_Engineering" <page> --mode v1.5`
5. Finalize (webp + ฝัง QA เข้า README): `python pipeline/finalize_output.py "output/002 High_Voltage_Engineering"`

## 📊 QA Status (2026-06-16)

| Check | Result |
|---|---|
| KaTeX | **0** failures ✅ (from 32) |
| Coverage | 420/420 ✅ |
| Structure | 0 issues ✅ |
| Numeric mismatches | 0 ✅ |
| Garbage (`?`/`�`) | 3 (false positive — URLs) |
| Repetition | 0 ✅ |
| Ragged tables | 12 หน้า |
| Truncation flags | 5 (3 from pdfx≠ocr) |
| Re-OCR'd | p015 (บทที่ 8), p210 (formula loop) |

### Systematic Fixes Applied
- `&lt;/&gt;` HTML entities → `<`/`>` (33 files)
- `\sqrt[3]}` → `\sqrt{3}}` cube-root misread
- `E_{1}_{max}` → `E_{1,\max}` double subscript
- Bracket mismatches (p062, p086, p129)
- `\\right` → `\right`, `rac{` → `\frac{`

## 🔍 Golden Rules สำหรับ AI

1. เนื้อหาต้องตรงกับ source PDF — อย่า "แก้ไข" ตัวเลข/ศัพท์เทคนิค
2. Page image คือ authoritative source — ถ้าสงสัยสมการ/ตาราง ให้ยึดภาพ
3. ศัพท์เทคนิค/มาตรฐาน (IEC/IEEE) คงรูปเดิม
4. เลขหลักพันใช้ `,` (เช่น `1,000`), ทศนิยมใช้ `.`

---

<!-- QA-REPORTS:START -->

## 📋 Formula-Fidelity QA Report

- formulas detected: **1002** across **178** pages
- KaTeX render-back failures: **0**
- total flagged (render or numeric-risk): **5**

> Check each flagged formula against the authoritative page image `images/page-NNN.webp`.
> KaTeX fail = invalid syntax (likely OCR slip). numeric flag = check coefficient/decimal.

| page | image | kind | formula | issue |
| --- | --- | --- | --- | --- |
| 357 | [img](images/page-357.webp) | inline | `U_m = 1,2 \text{ kV}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 357 | [img](images/page-357.webp) | inline | `U_m = 1,2 \text{ kV}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 357 | [img](images/page-357.webp) | inline | `U_m = 1,2 \text{ kV}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 357 | [img](images/page-357.webp) | inline | `U_m = 3,6 \text{ kV}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 357 | [img](images/page-357.webp) | inline | `U_m = 7,2 \text{ kV}` | comma-decimal (e.g. 12,5 should be 12.5?) |

## 📋 QA Audit Report (structure + numeric)

- coverage issues: **0**
- structure issues: **0**
- number-consistency checks run: **0**, mismatches: **0**
- unit-drop flags: **0**
- garbage markers (`?` / `�`): **3** occurrences on **3** pages
- repetition/loop flags: **0**
- truncation/short-coverage flags: **0**
- ragged-table flags: **12**
- dangling Thai-mark flags: **8**
- structure-fallback / HTML-table pages (info): **3** [83, 210, 316]
- **TOTAL issues to review: 23**

## Coverage
- ✅ none

## Structure
- ✅ none

## Number-consistency mismatches (check vs page image)
- ✅ none

## Possible dropped units
- ✅ none

## Garbage markers ? / � (undecoded glyphs — check vs page image)
- p25: 1× question mark ? → …ng.com/m/board/m.view.php?id=666855&amp;onlyuserid…
- p81: 1× question mark ? → …d-tbn0.gstatic.com/images?q=tbn:&amp;q=tb:n:\AND9G…
- p368: 1× question mark ? → …rned.faa.gov/IIL/main.cfm?TabID=3&amp;LLID=46&amp;…

## Repetition / loop (VLM decoding instability — check vs page image)
- ✅ none

## Truncation / short coverage (OCR << PDFX — possible dropped content)
- ✅ none

## Ragged tables (inconsistent column counts)
- p212: ragged GFM table, |-counts per row = [3, 5]
- p288: ragged GFM table, |-counts per row = [4, 7]
- p304: ragged GFM table, |-counts per row = [2, 3]
- p305: ragged GFM table, |-counts per row = [3, 13]
- p306: ragged GFM table, |-counts per row = [3, 14]
- p308: ragged GFM table, |-counts per row = [3, 13]
- p309: ragged GFM table, |-counts per row = [3, 6, 7, 14]
- p352: ragged GFM table, |-counts per row = [3, 4]
- p376: ragged GFM table, |-counts per row = [3, 4, 6]
- p376: ragged GFM table, |-counts per row = [3, 6]
- p378: ragged GFM table, |-counts per row = [4, 5]
- p380: ragged GFM table, |-counts per row = [2, 4]

## Dangling Thai tone/vowel marks (misplaced)
- p63: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p101: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p157: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p247: 2× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p263: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p349: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p370: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p387: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')

<!-- QA-REPORTS:END -->

