# การออกแบบระบบไฟฟ้า — Typhoon OCR Knowledge Base

**ผู้แต่ง:** รศ. ธนบูรณ์ ศศิกานุเดช | **สำนักพิมพ์:** ซีเอ็ดยูเคชั่น, 2566 | **698 หน้า** | **ภาษา:** ไทย+อังกฤษ

---

## 📦 Structure

ทั้งโปรเจกต์วางแบบ flat — `input/` (PDF ต้นฉบับรวม), `output/<doc>/` (deliverable),
`cache/<doc>/` (OCR ต่อหน้า, gitignored). โฟลเดอร์ `output/<doc>/` มี **3 ชนิดไฟล์** เท่านั้น:

```
input/
  หนังสือการออกแบบไฟฟ้า.pdf            ← source PDF (master + citation)
output/001 หนังสือการออกแบบไฟฟ้า/
  images/                           ← page-001.webp … page-698.webp (อ้างอิงต่อหน้า)
  หนังสือการออกแบบไฟฟ้า.md            ← 698-page merged knowledge base
  README.md                         ← ไฟล์นี้ (เมตาดาทา + QA reports ครบในตัว)
cache/001 หนังสือการออกแบบไฟฟ้า/      ← p001.md … p698.md (gitignored, regenerable)
```

| Artifact | Size |
|---------|------|
| `images/` (698 หน้า, WebP q90 ≤1600px) | ~83 MB |
| `หนังสือการออกแบบไฟฟ้า.md` | ~2.2 MB |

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

1. แก้ไข `cache/001 หนังสือการออกแบบไฟฟ้า/p<NNN>.md` (หน้าใดหน้าหนึ่ง)
2. Rebuild: `python pipeline/rebuild_docs.py "output/001 หนังสือการออกแบบไฟฟ้า"`
3. QA: `python pipeline/qa_formulas.py "output/001 หนังสือการออกแบบไฟฟ้า"` +
   `python pipeline/qa_audit.py "output/001 หนังสือการออกแบบไฟฟ้า"`
4. Re-OCR ถ้าจำเป็น: `python pipeline/reocr_pages.py "output/001 หนังสือการออกแบบไฟฟ้า" <page> --mode v1.5`
5. Finalize (webp + ฝัง QA เข้า README): `python pipeline/finalize_output.py "output/001 หนังสือการออกแบบไฟฟ้า"`

## 📊 QA Status (2026-06-16)

| Check | Result |
|---|---|
| KaTeX | **0** failures ✅ |
| Coverage | 698/698 ✅ |
| Structure | 0 issues ✅ |
| Numeric mismatches | 23 (check page images) |
| Garbage (`?`/`�`) | 10 จุด, 4 หน้า |
| Repetition flags | 26 (false positive — ตาราง spec) |
| Ragged tables | 97 หน้า (ภาคผนวก) |
| Re-OCR'd | p628 |

## 🔍 Golden Rules สำหรับ AI

1. เนื้อหาต้องตรงกับ source PDF — อย่า "แก้ไข" ตัวเลข/ศัพท์เทคนิค
2. Page image คือ authoritative source — ถ้าสงสัยสมการ/ตาราง ให้ยึดภาพ
3. ศัพท์เทคนิค/มาตรฐาน (IEC/TIS/NEC/IEEE) คงรูปเดิม
4. เลขหลักพันใช้ `,` (เช่น `1,000`), ทศนิยมใช้ `.`

---

<!-- QA-REPORTS:START -->

## 📋 Formula-Fidelity QA Report

- formulas detected: **1182** across **175** pages
- KaTeX render-back failures: **0**
- total flagged (render or numeric-risk): **137**

> Check each flagged formula against the authoritative page image `images/page-NNN.webp`.
> KaTeX fail = invalid syntax (likely OCR slip). numeric flag = check coefficient/decimal.

| page | image | kind | formula | issue |
| --- | --- | --- | --- | --- |
| 37 | [img](images/page-037.webp) | display | `\begin{aligned} & = 3,319.64 \times 0.4 \\ & = 1,327.86 \text{ mm}^2 \end{aligned}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 37 | [img](images/page-037.webp) | display | `\begin{aligned} & = \frac{1,327.86}{167.48} \\ & = 7.9 \text{ เส้น} \end{aligned}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 37 | [img](images/page-037.webp) | display | `\begin{aligned} & = \frac{22 \times 65 \times 65}{7 \times 4} \\ & = 3,319.64 \text{ mm}^2 \end{aligned}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 64 | [img](images/page-064.webp) | display | `= 5,000 \times 0.2 \text{ (หรือ } 20\%) = 1,000 \text{ mm}^2` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 64 | [img](images/page-064.webp) | display | `= \text{กว้าง} \times \text{ยาว} = 50 \times 100 = 5,000 \text{ mm}^2` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 64 | [img](images/page-064.webp) | inline | `2'' \times 4'' = 1,000/47.80 = 20.9` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 75 | [img](images/page-075.webp) | inline | `1,250 \text{kVA} 24 \text{ KV}/416-240 \text{ V}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 75 | [img](images/page-075.webp) | inline | `1,735 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 75 | [img](images/page-075.webp) | inline | `I_n = 1,600 \text{ A} \leq I_b = 1,735 \text{ A} = \text{ขนาดกระแสของเบรกเกอร์ } (I_{CB})` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 75 | [img](images/page-075.webp) | inline | `I_n = I_{CB} = 1,600 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 75 | [img](images/page-075.webp) | inline | `I_{CB} = 1,600 \text{ A} \times I_r` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 75 | [img](images/page-075.webp) | inline | `I_{CB} = 1,600 \times 1 = 1,600 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 78 | [img](images/page-078.webp) | display | `I_t = \frac{In}{Ca \times C_g} = \frac{1,600 \text{ A}}{1 \times 0.95} = 1,684 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 78 | [img](images/page-078.webp) | inline | `1,684/4 = 421 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 78 | [img](images/page-078.webp) | inline | `1,688 \geq 1,684 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 78 | [img](images/page-078.webp) | inline | `422 \times 4 = 1,688 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | display | `I_t = \frac{I_n}{C_a \times C_g} = \frac{800 \text{ A}}{1 \times 0.75} = 1,066 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | inline | `1,066/3 = 355 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | inline | `1,066/3 = 355 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | inline | `1,068 \geq 1,066 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | inline | `1,083 \geq 1,066 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | inline | `356 \times 3 \text{ A} = 1,068 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 87 | [img](images/page-087.webp) | inline | `361 \times 3 \text{ A} = 1,083 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 89 | [img](images/page-089.webp) | display | `รวม \ 3 \text{ กลุ่มวงจรรับกระแสได้ } 362 \times 3 \text{ A} = 1,086 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 89 | [img](images/page-089.webp) | inline | `1,086 \text{ A} \geq 1,000 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 89 | [img](images/page-089.webp) | inline | `= 1,000/3 = 333 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 91 | [img](images/page-091.webp) | display | `\begin{aligned} \Delta V &= 2.4 \text{ mV/A/m (สายเดินในท่อ)} \\&\text{แรงดันตก } \Delta V = \frac{2.4 \times 50 \times ` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 91 | [img](images/page-091.webp) | display | `\text{แรงดันตก } \Delta V = \frac{\Delta V (\text{ตาราง}) \times I \times L}{1,000} \quad \ldots (1.6)` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 91 | [img](images/page-091.webp) | inline | `\Delta V = \frac{\Delta V (\text{ตาราง}) \times I \times L}{1,000}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 109 | [img](images/page-109.webp) | inline | `\frac{1,500 \text{kVA}}{(\sqrt{3} \times 0.416 \text{kV})}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 109 | [img](images/page-109.webp) | inline | `\frac{1,500 \text{kVA}}{(\sqrt{3} \times 22 \text{kV})}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 110 | [img](images/page-110.webp) | inline | `1,000 \times 1.3` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 165 | [img](images/page-165.webp) | display | `= 1,440 A` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 165 | [img](images/page-165.webp) | display | `= \frac{1,000 \times 1,000}{\sqrt{3} \times 400}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 165 | [img](images/page-165.webp) | display | `= \frac{100}{6} \times 1,440 A` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 165 | [img](images/page-165.webp) | display | `I_{FL}(T) = \frac{kVA \times 1,000}{\sqrt{3} \times E}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 175 | [img](images/page-175.webp) | inline | `I_n = 10,000 \text{ A (10 kA)} 400 \text{ V 50/60 Hz}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 178 | [img](images/page-178.webp) | inline | `= \frac{2,000 \times 12}{1} = 24,000` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 178 | [img](images/page-178.webp) | inline | `I_n > 2,500 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 178 | [img](images/page-178.webp) | inline | `I_n \leq 2,500 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 185 | [img](images/page-185.webp) | display | `CB = \frac{3.5 \times 1,000}{230} = 15.22 A = 16 A` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 213 | [img](images/page-213.webp) | inline | `I = \frac{22.8 \times 1,000}{1.732 \times 400} = 32.91` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 271 | [img](images/page-271.webp) | inline | `1,440 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 272 | [img](images/page-272.webp) | inline | `I = 15,132/230 = 65.80 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 283 | [img](images/page-283.webp) | inline | `5 \times 790.9 = 3,954.5\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 285 | [img](images/page-285.webp) | inline | `5 \times 180 = 1,080 \text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 285 | [img](images/page-285.webp) | inline | `\frac{1,080}{230} = 4.70 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 292 | [img](images/page-292.webp) | inline | `I = \frac{6,678}{230} = 29` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 292 | [img](images/page-292.webp) | inline | `I = \frac{7,015}{230} = 30.5` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 293 | [img](images/page-293.webp) | inline | `I = \frac{43,392}{1.732 \times 400} = 62.6` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 307 | [img](images/page-307.webp) | inline | `1,003 + 1,338 + 1,400 = 3,741 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 307 | [img](images/page-307.webp) | inline | `1,338 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 307 | [img](images/page-307.webp) | inline | `1,400 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 307 | [img](images/page-307.webp) | inline | `1,400 \text{ วัตต์}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 307 | [img](images/page-307.webp) | inline | `3,741 \times 3 = 11,223 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 309 | [img](images/page-309.webp) | display | `L = \frac{VD \times 1,000}{VD \text{ (ตาราง) } \times I} = \frac{8 \times 1,000}{6.4 \times 20.88} = 59 \text{ m}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 309 | [img](images/page-309.webp) | display | `\text{แรงดันตก} \quad V_D = \frac{VD}{1,000}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 311 | [img](images/page-311.webp) | display | `V_D = \frac{VD \text{ (ตารางที่ 1.7)} \times I \times L}{1,000}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 311 | [img](images/page-311.webp) | inline | `\frac{19,170}{\sqrt{3} \times 400}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 315 | [img](images/page-315.webp) | inline | `12,669` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 315 | [img](images/page-315.webp) | inline | `13,700 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 315 | [img](images/page-315.webp) | inline | `13,700/\left(\sqrt{3} \times 400\right)` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 315 | [img](images/page-315.webp) | inline | `15,800` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 321 | [img](images/page-321.webp) | inline | `(1.732 \times 400 \times (43 + 22)) + 5,958 = 45,032 + 5,958` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 321 | [img](images/page-321.webp) | inline | `= 1.732 \times 400 \times 8.6 = 5,958` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 324 | [img](images/page-324.webp) | display | `L = \frac{VD \times 1,000}{VD(\text{ตาราง}) \times I} = \frac{12 \times 1,000}{0.35 \times 230.95} = 148 \text{ m}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 324 | [img](images/page-324.webp) | inline | `VD = \frac{VD \times (\text{ตารางที่ 1.7}) \times I \times L}{1,000}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 346 | [img](images/page-346.webp) | display | `\frac{90 \times \text{พื้นที่ห้อง } (m^2) + 1,500 \text{ VA}}{V} = \frac{(90 \times 40) + 1,500 \text{ VA}}{230} = \frac` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 348 | [img](images/page-348.webp) | inline | `\frac{38,250}{\sqrt{3} \times 400}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 348 | [img](images/page-348.webp) | inline | `\frac{38,750}{\sqrt{3} \times 400}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 349 | [img](images/page-349.webp) | inline | `\frac{110,000}{\sqrt{3} \times 400}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 363 | [img](images/page-363.webp) | inline | `(90 \times 40) + 1,500 \text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 363 | [img](images/page-363.webp) | inline | `I = \frac{VA}{V} = \frac{5,100}{230} = 22.17 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 366 | [img](images/page-366.webp) | display | `\text{กระแสสายป้อน} \quad I = \frac{\text{VA}}{\sqrt{3} \times 400} = \frac{100,980}{1.732 \times 400} = 145.76 \text{ A` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 366 | [img](images/page-366.webp) | inline | `10 \times 5,100 \times 0.8` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 366 | [img](images/page-366.webp) | inline | `10 \times 5,100 \times 0.9` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 366 | [img](images/page-366.webp) | inline | `4 \times 5,100 \times 0.7` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 370 | [img](images/page-370.webp) | inline | `I = \frac{\text{VA}}{\sqrt{3} \times 400} = \frac{100,000}{1.732 \times 400} = 144.34` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | display | `กระแสสายป้อน \mathcal{I} = \frac{\text{VA}}{\sqrt{3} \times 400} = \frac{400,000}{1.732 \times 400} = 577.36\text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `10 \times 5,100 \times 0.6` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `10 \times 5,100 \times 0.7` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `10 \times 5,100 \times 0.8` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `10 \times 5,100 \times 0.9` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `100,000\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `142,800\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `30,600\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `35,700\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `395,800\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `40,800\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `400,000\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `45,900\text{ VA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 371 | [img](images/page-371.webp) | inline | `56 \times 5,100 \times 0.5` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 376 | [img](images/page-376.webp) | display | `\text{กระแสสายป้อน } I = \frac{\text{VA}}{\sqrt{3} \times 400} = \frac{800,000}{1.732 \times 400} = 1,154.73 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 376 | [img](images/page-376.webp) | inline | `(12,000 \times 5) + (6,000 \times 5)] \times 0.6` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 376 | [img](images/page-376.webp) | inline | `10 \times 12,000 \times 0.7` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 376 | [img](images/page-376.webp) | inline | `10 \times 12,000 \times 0.8` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 376 | [img](images/page-376.webp) | inline | `10 \times 12,000 \times 0.9` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 376 | [img](images/page-376.webp) | inline | `75 \times 6,000 \times 0.5` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 463 | [img](images/page-463.webp) | display | `\begin{align*} & = \frac{11.19 \times 1,000 \times 30}{1.732 \times 400} \\ & = 484 \text{ A เท่านั้น} \end{align*}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 499 | [img](images/page-499.webp) | display | `\text{รอบทำงาน} = \frac{6,000 \times 100}{180,000} = 3.3%` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 499 | [img](images/page-499.webp) | inline | `400 \times 15 = 6,000` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 499 | [img](images/page-499.webp) | inline | `50 \times 60 \times 60 = 180,000` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 499 | [img](images/page-499.webp) | inline | `\frac{กำลังไฟฟ้าปรากฏด้านไฟเข้า \text{kVA} \times 1,000}{แรงดันไฟฟ้าด้านเข้า \text{V}}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 500 | [img](images/page-500.webp) | display | `I_{\text{พิกัดกระแสด้านไฟฟ้าเข้า}} = \frac{7 \times 1,000}{220} = 31.82 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 515 | [img](images/page-515.webp) | inline | `(5 \times 1,000)/(1.732 \times 400) = 7.2` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 533 | [img](images/page-533.webp) | display | `I = \frac{10 \times 1,000}{220} = 45.45 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 533 | [img](images/page-533.webp) | display | `I = \frac{15 \times 1,000}{220} = 68.18 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 543 | [img](images/page-543.webp) | inline | `\frac{1,155}{4} = 288.75` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 543 | [img](images/page-543.webp) | inline | `\frac{1,155}{4} = 288.75` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 545 | [img](images/page-545.webp) | inline | `I_{\text{ป้องกันสายป้อน}} \leq 400 + 642.4 + 76.37 + 36 + 125 + 140 \leq 1,420` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 554 | [img](images/page-554.webp) | display | `I = \frac{21 \times 1,000}{\sqrt{3} \times 400} = 30.31 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 559 | [img](images/page-559.webp) | inline | `(1.732 \times 400 \times 2.6)/1,000 = 1.8` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 559 | [img](images/page-559.webp) | inline | `(1.732 \times 400 \times 7.8)/1,000 = 5.4` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 559 | [img](images/page-559.webp) | inline | `(230 \times 4.3)/1,000 = 0.99` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 559 | [img](images/page-559.webp) | inline | `(230 \times 4.3)/1,000 = 0.99` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 561 | [img](images/page-561.webp) | display | `I = 20 + \left[ \frac{14.23 \times 1,000}{\sqrt{3 \times 400}} \right] = 20 + 20.54 = 40.54 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 561 | [img](images/page-561.webp) | display | `I = \left[ \frac{64.69 \times 1,000}{\sqrt{3 \times 400}} \right] = 93.37 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 561 | [img](images/page-561.webp) | inline | `A \geq \frac{85.67 \times 1,000}{1.732 \times 400} \geq 123.66 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 565 | [img](images/page-565.webp) | inline | `I = \frac{16.43 \times 1,000}{1.732 \times 400} = 23.72 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 574 | [img](images/page-574.webp) | inline | `\frac{897.6}{1,056} = 0.85 = 85%` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 574 | [img](images/page-574.webp) | inline | `\frac{\sqrt{3 \times 400 \times 1,200}}{1,000} = 832 \text{ KVA}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 577 | [img](images/page-577.webp) | display | `I_2 = I_1 \frac{\cos \phi_1}{\cos \phi_2} = 1,200 \times \frac{0.6}{0.95}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 581 | [img](images/page-581.webp) | display | `= 1,070.61 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 581 | [img](images/page-581.webp) | display | `= 1,337.40 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 581 | [img](images/page-581.webp) | display | `= 1,625.29 \text{ บาทต่อปี}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 581 | [img](images/page-581.webp) | inline | `1,337.40 - 1,070.61` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 581 | [img](images/page-581.webp) | inline | `\frac{266.79 \times 100}{1,337.40} = 19.95%` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 581 | [img](images/page-581.webp) | inline | `\frac{266.79 \times 160 \times 12}{1,000}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 585 | [img](images/page-585.webp) | display | `I_2^2 R = 6,000 \left[ \frac{0.6}{0.95} \right]^2 = 2,393 \text{ W}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 589 | [img](images/page-589.webp) | inline | `(250,000 / 19,960.92) = 12` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 596 | [img](images/page-596.webp) | display | `\text{kvar}_C \leq \frac{0.9 \times 10 \times 400 \times \sqrt{3}}{1,000} \leq 6.24 \text{kvar}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 620 | [img](images/page-620.webp) | inline | `1,250 \text{ A}` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 623 | [img](images/page-623.webp) | display | `h = \sqrt{\frac{1,000 \times 0.75}{250 \times 0.06}} = 7.07 \text{ หรือ } (50 \text{ Hz} \times 7.07 = 354 \text{ Hz})` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 623 | [img](images/page-623.webp) | display | `h = \sqrt{\frac{1,000 \times 0.75}{400 \times 0.06}} = 5.59 \text{ หรือ } (50 \text{ Hz} \times 5.59 = 280 \text{ Hz})` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 624 | [img](images/page-624.webp) | display | `h = \sqrt{\frac{1,000 \times 0.75}{100 \times 0.06}} = 11.18 \text{ หรือ } (50 \text{ Hz} \times 11.18 = 559 \text{ Hz})` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 682 | [img](images/page-682.webp) | inline | `22.5 \times 12,000 = 270,000` | comma-decimal (e.g. 12,5 should be 12.5?) |
| 682 | [img](images/page-682.webp) | inline | `= 270,000 / 5 = 54,000` | comma-decimal (e.g. 12,5 should be 12.5?) |

## 📋 QA Audit Report (structure + numeric)

- coverage issues: **0**
- structure issues: **0**
- number-consistency checks run: **178**, mismatches: **23**
- unit-drop flags: **0**
- garbage markers (`?` / `�`): **10** occurrences on **4** pages
- repetition/loop flags: **26**
- truncation/short-coverage flags: **0**
- ragged-table flags: **97**
- dangling Thai-mark flags: **7**
- structure-fallback / HTML-table pages (info): **1** [211]
- **TOTAL issues to review: 157**

## Coverage
- ✅ none

## Structure
- ✅ none

## Number-consistency mismatches (check vs page image)
- p111: `24.06 x 1.8 = 44` → computed 43.31
- p167: `\frac{9.34}{24} = 2.24` → computed 0.3892
- p268: `\frac{142.4}{230} = 1.53` → computed 0.6191
- p285: `5 \times 180 = 1,080` → computed 900
- p286: `\frac{523.7}{230} = 2.13` → computed 2.277
- p294: `7.64 x 0.5 = 3.28` → computed 3.82
- p306: `4 × 3 = 4.56` → computed 12
- p306: `4 \times 3 = 4.56` → computed 12
- p307: `4 \times 4 = 6.08` → computed 16
- p320: `5,452/230 = 23` → computed 23.7
- p321: `400 \times 8.6 = 5,958` → computed 3440
- p323: `6 × 400 = 4,157` → computed 2400
- p323: `22 × 400 = 15,242` → computed 8800
- p323: `43 × 400 = 29,790` → computed 1.72e+04
- p492: `0.95 \times 29.8 = 56.6` → computed 28.31
- p499: `60 \times 60 = 180,000` → computed 3600
- p521: `19.2 × 400 = 13,302` → computed 7680
- p529: `642.4 × 400 = 445,055` → computed 2.57e+05
- p537: `1.25 \times 7.8 = 11.5` → computed 9.75
- p566: `18.4 × 230 = 22.86` → computed 4232
- p607: `4.5 \times 0.015 = 1.62` → computed 0.0675
- p609: `200 / 1000 = 20` → computed 0.2
- p609: `200 / 1000 = 53` → computed 0.2

## Possible dropped units
- ✅ none

## Garbage markers ? / � (undecoded glyphs — check vs page image)
- p290: 2× question mark ? → …เป็นอย่างไรให้ทำอะไรบ้าง? ⏎   - มีแผนการปรับปรุงโคร… | …งานในอนาคตอยู่แล้วหรือไม่? ⏎  ⏎ > 📷 หน้านี้มีรูป/ไดอะแ…
- p380: 1× replacement char � → …คารชุดจะเป็นผู้ชำระค่าไฟฟ�ากับทางการ ⏎  ⏎ นอกจากนี้ระบ…
- p437: 4× question mark ? (+1 more) → …าใช้จ่ายในการใช้งานเท่าใด? ⏎  ⏎ ##### ตัวอย่างที่ 9.2 ⏎… | …าใช้จ่ายในการใช้งานเท่าใด? ⏎  ⏎ ##### ตัวอย่างที่ 9.3 ⏎… | …าใช้จ่ายในการใช้งานเท่าไร? ⏎  ⏎ ##### ตัวอย่างที่ 9.4 ⏎…
- p621: 3× question mark ? → …ีปัญหาต่อระบบไฟฟ้าหรือไม่? อย่างไร? แล้วจะแก้ปัญหา… | …ระบบไฟฟ้าหรือไม่? อย่างไร? แล้วจะแก้ปัญหาได้อย่างไ… | …แล้วจะแก้ปัญหาได้อย่างไร? ⏎  ⏎ ![รูปที่ 13.32](image)…

## Repetition / loop (VLM decoding instability — check vs page image)
- p85: prose line repeated 4× `![ภาพวาด](image)`
- p109: prose line repeated 6× `![Diagram](image_url)`
- p109: prose line repeated 6× `- อายุใช้งาน Zk = 5.75%`
- p109: prose line repeated 4× `- แรงดัน 22 kV - 400/230 V`
- p109: prose line repeated 4× `- หม้อแปลง Dyn1 1-1,000/1,300 kVA OA/FA`
- p135: prose line repeated 4× `- **ชั้นดาดฟ้า:**`
- p135: prose line repeated 4× `- **หน่วยสถานีไฟฟ้าย่อย:**`
- p135: prose line repeated 6× `- กำลังไฟฟ้าจ่ายลง 3Ø 400/230 V`
- p238: prose line repeated 4× `![Image](image_url)`
- p258: prose line repeated 4× `![Image Description](image_url)`
- p305: table line repeated 6× (possible loop) `| ระยะทางจากเสาไฟฟ้าแรงดันสูงสุดถึงจุดปล่อยไฟฟ้าแร`
- p331: prose line repeated 4× `![Image Description](image)`
- p472: prose line repeated 4× `\[ I_{\text{สายวงจรย่อย}} \geq 1.25 \times I_M \]`
- p530: table line repeated 6× (possible loop) `| 3×10, 1×6 G THW, 1" C | 3×10, 1×6 G NYY, 1½" C |`
- p530: table line repeated 6× (possible loop) `| 3×25, 1×6 G NYY, 2" C | 3×25, 1×6 G NYY, 2" C |`
- p629: prose line repeated 6× `- จำนวนแหนบ: แกนเดียว`
- p629: prose line repeated 5× `- อุณหภูมิตัวนำ: 70 °C`
- p629: prose line repeated 6× `- เปอร์เซ็นต์ออกนอก: ไม่มี`
- p629: prose line repeated 7× `- เดินในช่องเดินสายและต้องป้องกันน้ำเข้าช่องเดินสาย`
- p629: prose line repeated 7× `- ห้ามร้อยท่อฝังดินหรือฝังดินโดยตรง`
- p629: prose line repeated 5× `- แรงดันไฟฟ้า U/V: 300/500`
- p632: prose line repeated 5× `![Image Description](image_url)`
- p633: prose line repeated 4× `- **ข้อมูลทางกายภาพ:**`
- p633: prose line repeated 4× `#### กราฟิกแสดงการเชื่อมต่อ`
- p633: prose line repeated 4× `![กราฟิกแสดงการเชื่อมต่อ](image)`
- p690: prose line repeated 5× `![Image Description](image-url)`

## Truncation / short coverage (OCR << PDFX — possible dropped content)
- ✅ none

## Ragged tables (inconsistent column counts)
- p35: ragged GFM table, |-counts per row = [4, 6]
- p50: ragged GFM table, |-counts per row = [3, 4]
- p72: ragged GFM table, |-counts per row = [3, 4, 6, 9]
- p74: ragged GFM table, |-counts per row = [5, 10]
- p95: ragged GFM table, |-counts per row = [3, 4]
- p98: ragged GFM table, |-counts per row = [18, 19]
- p99: ragged GFM table, |-counts per row = [3, 4]
- p101: ragged GFM table, |-counts per row = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17]
- p102: ragged GFM table, |-counts per row = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18]
- p103: ragged GFM table, |-counts per row = [9, 10, 11, 13, 15, 16, 17, 18]
- p108: ragged GFM table, |-counts per row = [4, 6, 9]
- p109: ragged GFM table, |-counts per row = [4, 6, 9]
- p110: ragged GFM table, |-counts per row = [4, 7]
- p112: ragged GFM table, |-counts per row = [4, 6, 7]
- p120: ragged GFM table, |-counts per row = [3, 5]
- p148: ragged GFM table, |-counts per row = [4, 5, 7, 8]
- p152: ragged GFM table, |-counts per row = [4, 5]
- p158: ragged GFM table, |-counts per row = [3, 5]
- p164: ragged GFM table, |-counts per row = [3, 7, 8]
- p169: ragged GFM table, |-counts per row = [4, 9]
- p171: ragged GFM table, |-counts per row = [3, 7, 8]
- p273: ragged GFM table, |-counts per row = [9, 10]
- p291: ragged GFM table, |-counts per row = [6, 8, 9, 10]
- p292: ragged GFM table, |-counts per row = [7, 8]
- p295: ragged GFM table, |-counts per row = [10, 13, 16]
- p312: ragged GFM table, |-counts per row = [11, 12, 16]
- p313: ragged GFM table, |-counts per row = [5, 8, 9]
- p313: ragged GFM table, |-counts per row = [13, 14]
- p316: ragged GFM table, |-counts per row = [5, 10, 19, 20]
- p317: ragged GFM table, |-counts per row = [5, 7, 11, 14, 15]
- p318: ragged GFM table, |-counts per row = [10, 13, 14, 15, 16]
- p320: ragged GFM table, |-counts per row = [11, 17, 18]
- p352: ragged GFM table, |-counts per row = [7, 8]
- p353: ragged GFM table, |-counts per row = [7, 8]
- p368: ragged GFM table, |-counts per row = [1, 9, 10]
- p371: ragged GFM table, |-counts per row = [3, 4]
- p376: ragged GFM table, |-counts per row = [3, 4]
- p391: ragged GFM table, |-counts per row = [4, 5]
- p457: ragged GFM table, |-counts per row = [3, 6]
- p479: ragged GFM table, |-counts per row = [3, 7]
- p520: ragged GFM table, |-counts per row = [12, 19]
- p521: ragged GFM table, |-counts per row = [12, 16, 18]
- p528: ragged GFM table, |-counts per row = [8, 10]
- p536: ragged GFM table, |-counts per row = [6, 16, 17]
- p566: ragged GFM table, |-counts per row = [5, 8, 9]
- p566: ragged GFM table, |-counts per row = [4, 8, 9]
- p579: ragged GFM table, |-counts per row = [4, 12]
- p590: ragged GFM table, |-counts per row = [4, 6, 8, 9, 11, 13, 14, 15, 16, 17, 18, 19, 20]
- p601: ragged GFM table, |-counts per row = [4, 10]
- p602: ragged GFM table, |-counts per row = [2, 7, 9]
- p603: ragged GFM table, |-counts per row = [4, 10]
- p630: ragged GFM table, |-counts per row = [8, 9]
- p637: ragged GFM table, |-counts per row = [3, 9]
- p637: ragged GFM table, |-counts per row = [3, 4]
- p637: ragged GFM table, |-counts per row = [4, 8]
- p638: ragged GFM table, |-counts per row = [4, 8]
- p638: ragged GFM table, |-counts per row = [3, 6]
- p639: ragged GFM table, |-counts per row = [3, 4]
- p640: ragged GFM table, |-counts per row = [3, 4, 6, 8]
- p641: ragged GFM table, |-counts per row = [3, 4, 6, 8, 9]
- p642: ragged GFM table, |-counts per row = [5, 10]
- p643: ragged GFM table, |-counts per row = [3, 4, 6, 8, 10, 11]
- p643: ragged GFM table, |-counts per row = [5, 10, 11]
- p644: ragged GFM table, |-counts per row = [3, 4, 6, 9, 10]
- p646: ragged GFM table, |-counts per row = [3, 4, 6, 8, 9]
- p647: ragged GFM table, |-counts per row = [3, 4, 6, 10]
- p648: ragged GFM table, |-counts per row = [4, 6, 10]
- p648: ragged GFM table, |-counts per row = [3, 10]
- p649: ragged GFM table, |-counts per row = [3, 9, 10]
- p650: ragged GFM table, |-counts per row = [3, 4, 6, 7, 10]
- p652: ragged GFM table, |-counts per row = [3, 7]
- p653: ragged GFM table, |-counts per row = [3, 13, 14]
- p655: ragged GFM table, |-counts per row = [3, 11, 14]
- p657: ragged GFM table, |-counts per row = [3, 11, 12]
- p657: ragged GFM table, |-counts per row = [3, 4, 5]
- p658: ragged GFM table, |-counts per row = [3, 11, 12]
- p659: ragged GFM table, |-counts per row = [3, 10, 11]
- p660: ragged GFM table, |-counts per row = [7, 13]
- p667: ragged GFM table, |-counts per row = [2, 5]
- p669: ragged GFM table, |-counts per row = [4, 5]
- p670: ragged GFM table, |-counts per row = [4, 5]
- p672: ragged GFM table, |-counts per row = [7, 8, 9]
- p673: ragged GFM table, |-counts per row = [8, 9]
- p674: ragged GFM table, |-counts per row = [7, 10]
- p675: ragged GFM table, |-counts per row = [7, 11]
- p676: ragged GFM table, |-counts per row = [5, 9]
- p678: ragged GFM table, |-counts per row = [7, 10]
- p679: ragged GFM table, |-counts per row = [7, 10, 11]
- p680: ragged GFM table, |-counts per row = [6, 7, 9, 10, 11]
- p683: ragged GFM table, |-counts per row = [5, 7]
- p685: ragged GFM table, |-counts per row = [7, 8, 9, 10]
- p687: ragged GFM table, |-counts per row = [7, 8]
- p688: ragged GFM table, |-counts per row = [5, 6]
- p690: ragged GFM table, |-counts per row = [3, 7, 8]
- p691: ragged GFM table, |-counts per row = [4, 5, 7, 8]
- p692: ragged GFM table, |-counts per row = [4, 6, 7]
- p693: ragged GFM table, |-counts per row = [2, 5, 7]

## Dangling Thai tone/vowel marks (misplaced)
- p26: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p113: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p257: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p290: 10× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p292: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p395: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')
- p486: 1× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')

<!-- QA-REPORTS:END -->
