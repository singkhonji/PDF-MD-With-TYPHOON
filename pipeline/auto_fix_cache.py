#!/usr/bin/env python3
"""Auto-fix common OCR encoding artifacts in cache files.

Phase 1.5: runs after build_ocr, before rebuild_docs. No page images required.

Fixes applied (high-confidence, no visual inspection needed):
  1. HTML entities in markdown/LaTeX: &gt;→>, &lt;→<, &amp;→&
     OCR sometimes emits HTML-escaped comparisons inside formulas.
  2. Latin-letter-before-Thai-vowel misreads:
     l/L before Thai following vowel → ล  (l ≈ ล in many fonts)
     d/D before Thai following vowel → ด  (d ≈ ด)
     O   before sara-u/sara-uu       → อ  (O ≈ อ)
     These only fire when the Latin letter is at a word boundary
     (not inside an English word), so false-positives are negligible.

usage: python pipeline/auto_fix_cache.py "output/<doc>"
"""
import re
import pathlib
from common import project_from_argv

# Thai following (after-consonant) marks: vowels + tone marks + special
_TH_FOLLOWING = (
    "ั"  # ั  mai han akat (short a)
    "ิ"  # ิ  sara i
    "ี"  # ี  sara ii
    "ึ"  # ึ  sara ue
    "ื"  # ื  sara uee
    "ุ"  # ุ  sara u
    "ู"  # ู  sara uu
    "ฺ"  # ฺ  phinthu
    "็"  # ็  maitaikhu
    "่"  # ่  mai ek
    "้"  # ้  mai tho
    "๊"  # ๊  mai tri
    "๋"  # ๋  mai jattawa
    "์"  # ์  thanthakhat
    "ํ"  # ํ  nikhahit
    "๎"  # ๎  yamakkan
)

_NOT_ALNUM = r"(?<![A-Za-z0-9])"  # negative lookbehind: not inside an English word

# Patterns: Latin letter at word-start immediately followed by Thai vowel mark
_RE_L = re.compile(_NOT_ALNUM + r"[lL]" + r"(?=[" + _TH_FOLLOWING + r"])")
_RE_D = re.compile(_NOT_ALNUM + r"[dD]" + r"(?=[" + _TH_FOLLOWING + r"])")
_RE_O = re.compile(_NOT_ALNUM + r"O"   + r"(?=[ุู])")  # only before sara-u / sara-uu


def _fix(text: str) -> tuple[str, dict]:
    stats: dict[str, int] = {}

    # 1. HTML entities
    for entity, char in [("&gt;", ">"), ("&lt;", "<"), ("&amp;", "&")]:
        n = text.count(entity)
        if n:
            text = text.replace(entity, char)
            stats[entity] = n

    # 2. Latin-before-Thai misreads
    for pat, replacement, label in [
        (_RE_L, "ล", "l→ล"),
        (_RE_D, "ด", "d→ด"),
        (_RE_O, "อ", "O→อ"),
    ]:
        result, n = pat.subn(replacement, text)
        if n:
            text = result
            stats[label] = n

    return text, stats


def main():
    proj = project_from_argv()
    cache_files = sorted(proj.cache.glob("p*.md"))
    if not cache_files:
        print(f"No cache files in {proj.cache}")
        return

    total_files = total_changes = 0
    summary: dict[str, int] = {}

    for cf in cache_files:
        original = cf.read_text(encoding="utf-8")
        fixed, stats = _fix(original)
        if stats:
            cf.write_text(fixed, encoding="utf-8")
            total_files += 1
            total_changes += sum(stats.values())
            for k, v in stats.items():
                summary[k] = summary.get(k, 0) + v
            pg = cf.stem  # e.g. "p013"
            print(f"  {pg}: " + ", ".join(f"{k}×{v}" for k, v in stats.items()))

    if total_changes:
        print(f"auto_fix: {total_files} files, {total_changes} fixes — " +
              ", ".join(f"{k}:{v}" for k, v in summary.items()))
    else:
        print("auto_fix: nothing to fix")


if __name__ == "__main__":
    main()
