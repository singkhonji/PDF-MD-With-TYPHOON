# QA Audit Report (structure + numeric)

- coverage issues: **0**
- structure issues: **0**
- number-consistency checks run: **23**, mismatches: **3**
- unit-drop flags: **1**
- garbage markers (`?` / `�`): **0** occurrences on **0** pages
- repetition/loop flags: **0**
- truncation/short-coverage flags: **0**
- ragged-table flags: **21**
- dangling Thai-mark flags: **0**
- structure-fallback / HTML-table pages (info): **8** [16, 40, 82, 108, 142, 165, 167, 168]
- **TOTAL issues to review: 25**

## Coverage
- ✅ none

## Structure
- ✅ none

## Number-consistency mismatches (check vs page image)
- p99: `23×10 = 2300` → computed 230
- p102: `20x1 = 200` → computed 20
- p102: `1500x1 = 1800` → computed 1500

## Possible dropped units
- p166: unit 'kVA' in PDFX but not in OCR

## Garbage markers ? / � (undecoded glyphs — check vs page image)
- ✅ none

## Repetition / loop (VLM decoding instability — check vs page image)
- ✅ none

## Truncation / short coverage (OCR << PDFX — possible dropped content)
- ✅ none

## Ragged tables (inconsistent column counts)
- p29: ragged GFM table, |-counts per row = [3, 12, 13]
- p32: ragged GFM table, |-counts per row = [3, 9]
- p109: ragged GFM table, |-counts per row = [3, 4]
- p130: ragged GFM table, |-counts per row = [7, 8, 9]
- p131: ragged GFM table, |-counts per row = [3, 7, 8]
- p132: ragged GFM table, |-counts per row = [3, 4]
- p133: ragged GFM table, |-counts per row = [2, 3, 8]
- p135: ragged GFM table, |-counts per row = [6, 7]
- p137: ragged GFM table, |-counts per row = [3, 4, 5]
- p138: ragged GFM table, |-counts per row = [6, 10, 11]
- p139: ragged GFM table, |-counts per row = [13, 14]
- p140: ragged GFM table, |-counts per row = [13, 14]
- p144: ragged GFM table, |-counts per row = [2, 3]
- p144: ragged GFM table, |-counts per row = [4, 6]
- p146: ragged GFM table, |-counts per row = [4, 5]
- p150: ragged GFM table, |-counts per row = [3, 4]
- p151: ragged GFM table, |-counts per row = [3, 4]
- p160: ragged GFM table, |-counts per row = [9, 10]
- p161: ragged GFM table, |-counts per row = [5, 7]
- p166: ragged GFM table, |-counts per row = [6, 11, 13]
- p171: ragged GFM table, |-counts per row = [13, 14]

## Dangling Thai tone/vowel marks (misplaced)
- ✅ none

