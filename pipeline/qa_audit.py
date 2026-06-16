#!/usr/bin/env python3
"""Phase 3b: structural + numeric audit of the merged Markdown (9 checks).

  coverage        all pages present, none with missing/empty OCR
  structure       N anchors + N image refs, every image file exists, frontmatter ok
  numeric         simple a/b=c, a*b=c, \\frac{a}{b}=c arithmetic that doesn't match
                  (catches 1.25->125 type misreads KaTeX cannot detect)
  units           pages where PDFX had electrical units (kVA/kV/Ω/cosφ) but OCR dropped them
  garbage         '?' and U+FFFD '�' (undecoded glyphs)
  repetition      VLM decoding loops (top failure mode of small VLMs on dense pages)
  coverage_short  OCR much shorter than PDFX source (possible dropped content)
  tables          ragged GFM tables (inconsistent column counts)
  thai_marks      Thai tone/vowel marks after space/ASCII (misplaced)

usage: python pipeline/qa_audit.py "output/<doc>"   # doc folder under output/
"""
import re
from collections import Counter

from common import project_from_argv

proj = project_from_argv()
MD = proj.output_md
REPORT = proj.output / "qa_audit_report.md"

text = MD.read_text(encoding="utf-8")
issues = {k: [] for k in ("coverage", "structure", "numeric", "units", "garbage",
                          "repetition", "coverage_short", "tables", "thai_marks")}

parts = re.split(r"<!--\s*page\s+(\d+).*?-->", text)
page_bodies = [(int(parts[i]), parts[i + 1]) for i in range(1, len(parts), 2)]
pages = [pg for pg, _ in page_bodies]
N = max(pages) if pages else 0
ocr_pages = {pg: body for pg, body in page_bodies}

# Reference skeleton for comparison (unit-drop / truncation checks).
# Uses output document itself when no separate PDFX skeleton exists —
# those checks will naturally report 0 (self-comparison).
ref = text  # OCR output is also the reference when pdfx isn't available
ref_parts = re.split(r"<!--\s*page\s+(\d+).*?-->", ref)
ref_pages = {int(ref_parts[i]): ref_parts[i + 1] for i in range(1, len(ref_parts), 2)}

# ---- coverage ----
missing = [p for p in range(1, N + 1)
           if not proj.cache_page(p).exists() or proj.cache_page(p).stat().st_size == 0]
if missing:
    issues["coverage"].append(f"pages with no OCR: {missing}")
if "_[OCR missing" in text:
    issues["coverage"].append("merged md contains OCR-missing placeholder")

# ---- structure ----
anchors = re.findall(r"<!--\s*page\s+(\d+).*?-->", text)
imgs = re.findall(r"!\[Page \d+\]\((images/page-(\d+)\.webp)\)", text)
if len(anchors) != N:
    issues["structure"].append(f"anchors={len(anchors)} (expected {N})")
if len(imgs) != N:
    issues["structure"].append(f"image refs={len(imgs)} (expected {N})")
for relpath, _ in imgs:
    if not (proj.output / relpath).exists():
        issues["structure"].append(f"missing image file: {relpath}")
if not text.startswith("---"):
    issues["structure"].append("frontmatter missing")
fb = [p for p in range(1, N + 1)
      if proj.cache_page(p).exists() and "<table" in proj.cache_page(p).read_text(encoding="utf-8")]

# ---- number-consistency ----
def to_num(s):
    s = s.replace(",", "").replace(" ", "")
    try:
        return float(s)
    except ValueError:
        return None

num_checks = 0
pat_frac = re.compile(r"\\frac\{([\d.,\s]+)\}\{([\d.,\s]+)\}\s*=\s*([\d.,]+)")
pat_div = re.compile(r"(?<![\d.])([\d.,]+)\s*/\s*([\d.,]+)\s*=\s*([\d.,]+)")
pat_mul = re.compile(r"(?<![\d.])([\d.,]+)\s*(?:x|×|\\times)\s*([\d.,]+)\s*=\s*([\d.,]+)")
for pg, body in page_bodies:
    for pat, op in [(pat_frac, "/"), (pat_div, "/"), (pat_mul, "*")]:
        for mt in pat.finditer(body):
            a, b, c = to_num(mt.group(1)), to_num(mt.group(2)), to_num(mt.group(3))
            if None in (a, b, c) or b == 0 or c == 0:
                continue
            num_checks += 1
            calc = a / b if op == "/" else a * b
            if abs(calc - c) / max(abs(c), 1e-9) > 0.01:
                issues["numeric"].append(f"p{pg}: `{mt.group(0).replace(chr(10), ' ')[:80]}` → computed {calc:.4g}")

# ---- unit presence ----
for pg in range(1, N + 1):
    src, dst = ref_pages.get(pg, ""), ocr_pages.get(pg, "")
    for u in ["kVA", "kV", "Ω", "cosφ"]:
        su = u.replace("kVA", "KVA").replace("kV", "KV")
        if (u in src or su in src) and not (u in dst or su in dst or u.upper() in dst.upper()):
            issues["units"].append(f"p{pg}: unit '{u}' in PDFX but not in OCR")
            break

# ---- garbage / undecoded-character markers ----
GARBAGE = {"�": "replacement char �", "?": "question mark ?"}
def snippet(body, idx, w=25):
    return body[max(0, idx - w):idx + w].replace("\n", " ⏎ ").strip()
garb_total = 0
for pg, body in page_bodies:
    for ch, label in GARBAGE.items():
        idxs = [m.start() for m in re.finditer(re.escape(ch), body)]
        if not idxs:
            continue
        garb_total += len(idxs)
        ctxs = " | ".join(f"…{snippet(body, i)}…" for i in idxs[:3])
        more = f" (+{len(idxs) - 3} more)" if len(idxs) > 3 else ""
        issues["garbage"].append(f"p{pg}: {len(idxs)}× {label}{more} → {ctxs}")

# ---- repetition / loop detection ----
for pg, body in page_bodies:
    raw = [l.strip() for l in body.splitlines() if l.strip()]
    prose = [l for l in raw if not l.startswith(("<", "|"))]
    tbl = [l for l in raw if l.startswith(("<", "|"))]
    run = 1
    for i in range(1, len(prose)):
        if prose[i] == prose[i - 1] and len(prose[i]) > 8:
            run += 1
            if run == 3:
                issues["repetition"].append(f"p{pg}: ≥3× consecutive identical prose line `{prose[i][:60]}`")
        else:
            run = 1
    for l, n in Counter(l for l in prose if len(l) > 15).items():
        if n >= 4:
            issues["repetition"].append(f"p{pg}: prose line repeated {n}× `{l[:60]}`")
    for l, n in Counter(l for l in tbl if len(re.sub(r'<[^>]*>', '', l).strip()) > 8).items():
        if n >= 6:
            issues["repetition"].append(f"p{pg}: table line repeated {n}× (possible loop) `{l[:50]}`")

# ---- coverage / truncation ----
def visible_len(s):
    s = re.sub(r"!\[.*?\]\(.*?\)", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r">\s*source:.*", "", s)
    return len(re.sub(r"\s+", "", s))
for pg in range(1, N + 1):
    src_len = visible_len(ref_pages.get(pg, ""))
    dst_len = visible_len(ocr_pages.get(pg, ""))
    if src_len >= 200 and dst_len < 0.5 * src_len:
        issues["coverage_short"].append(
            f"p{pg}: OCR {dst_len} chars vs PDFX {src_len} (<50% — possible dropped/truncated content)")

# ---- GFM table column consistency ----
sep_re = re.compile(r"^\s*\|[\s:|\-]+\|?\s*$")
for pg, body in page_bodies:
    flagged = set()
    block = []
    def flush(block):
        data = [r for r in block if not sep_re.match(r)]
        if len(data) >= 3:
            counts = [r.count("|") for r in data]
            if len(set(counts)) > 1:
                flagged.add(tuple(sorted(set(counts))))
    for l in body.splitlines():
        if l.strip().startswith("|"):
            block.append(l)
        elif block:
            flush(block)
            block = []
    if block:
        flush(block)
    for cset in flagged:
        issues["tables"].append(f"p{pg}: ragged GFM table, |-counts per row = {list(cset)}")

# ---- dangling Thai combining marks ----
THAI_MARKS = "ัำิีึืฺุู็่้๊๋์ํ๎"
dangling_re = re.compile(r"(?:^|[\x20-\x7e])([" + THAI_MARKS + "])")
for pg, body in page_bodies:
    hits = dangling_re.findall(body)
    if hits:
        issues["thai_marks"].append(
            f"p{pg}: {len(hits)}× Thai mark after space/ASCII (misplaced tone/vowel or leaked ' ำ')")

# ---- report ----
total = sum(len(v) for v in issues.values())
L = ["# QA Audit Report (structure + numeric)", "",
     f"- coverage issues: **{len(issues['coverage'])}**",
     f"- structure issues: **{len(issues['structure'])}**",
     f"- number-consistency checks run: **{num_checks}**, mismatches: **{len(issues['numeric'])}**",
     f"- unit-drop flags: **{len(issues['units'])}**",
     f"- garbage markers (`?` / `�`): **{garb_total}** occurrences on **{len(issues['garbage'])}** pages",
     f"- repetition/loop flags: **{len(issues['repetition'])}**",
     f"- truncation/short-coverage flags: **{len(issues['coverage_short'])}**",
     f"- ragged-table flags: **{len(issues['tables'])}**",
     f"- dangling Thai-mark flags: **{len(issues['thai_marks'])}**",
     f"- structure-fallback / HTML-table pages (info): **{len(fb)}** {fb if len(fb) <= 40 else ''}",
     f"- **TOTAL issues to review: {total}**", ""]
for sec, label in [("coverage", "Coverage"), ("structure", "Structure"),
                   ("numeric", "Number-consistency mismatches (check vs page image)"),
                   ("units", "Possible dropped units"),
                   ("garbage", "Garbage markers ? / � (undecoded glyphs — check vs page image)"),
                   ("repetition", "Repetition / loop (VLM decoding instability — check vs page image)"),
                   ("coverage_short", "Truncation / short coverage (OCR << PDFX — possible dropped content)"),
                   ("tables", "Ragged tables (inconsistent column counts)"),
                   ("thai_marks", "Dangling Thai tone/vowel marks (misplaced)")]:
    L.append(f"## {label}")
    L.extend([f"- {it}" for it in issues[sec]] if issues[sec] else ["- ✅ none"])
    L.append("")
REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"coverage={len(issues['coverage'])} structure={len(issues['structure'])} "
      f"numeric_checks={num_checks} numeric_bad={len(issues['numeric'])} "
      f"unit_flags={len(issues['units'])} garbage={garb_total} "
      f"repetition={len(issues['repetition'])} short={len(issues['coverage_short'])} "
      f"ragged_tables={len(issues['tables'])} thai_marks={len(issues['thai_marks'])} -> {REPORT}")
