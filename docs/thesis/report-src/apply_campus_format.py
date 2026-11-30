#!/usr/bin/env python
"""Set the builder on the approved Campus Connect report: Letter sheet, Times New
Roman 12 pt body, 15 pt chapter heads, 12 pt bold ALL CAPS section heads, a single
continuous upper-case roman folio at the bottom centre (the number every page of the
approved report carries), the two lists on one page, and a border round each sheet.

    python apply_campus_format.py
"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TARGET = HERE / "build_campus.py"

REPL = [
    # the sheet of the approved report
    ("PAGE_W, PAGE_H = 595.3, 841.9          # A4, as the sample is set",
     "PAGE_W, PAGE_H = 612.0, 792.0          # Letter, as the approved report is set"),
    ("M_LEFT, M_RIGHT, M_TOP, M_BOT, M_FOOT = 72.0, 72.0, 72.0, 72.0, 36.0",
     "M_LEFT, M_RIGHT, M_TOP, M_BOT, M_FOOT = 64.0, 59.0, 57.6, 57.6, 34.0"),
    ("TABLE_W = 430.0", "TABLE_W = 451.0"),
    # heads: 15 pt for the chapter and the front titles, 12 pt for n.n, 11 pt for n.n.n
    ('b.centred(f"CHAPTER {no}", 16, after=0', 'b.centred(f"CHAPTER {no}", 15, after=0'),
    (", 16, mark=anchors[", ", 15, mark=anchors["),
    ("def list_page(b, title, cols, rows, mark, size=16, break_after=True):",
     "def list_page(b, title, cols, rows, mark, size=15, break_after=True):"),
    ("                _font(run, 14, True, name=SANS)\n            write_text(p, title.upper(), size=14, bold=True)",
     "                _font(run, 12, True, name=SANS)\n            write_text(p, title.upper(), size=12, bold=True)"),
    ("                _font(run, 12, True, name=SANS)\n            write_text(p, title.upper(), size=12, bold=True)\n        else:",
     "                _font(run, 11, True, name=SANS)\n            write_text(p, title.upper(), size=11, bold=True)\n        else:"),
    # one numbering for the whole file, upper-case roman, as the approved report has
    ('def folio(section, fmt="lowerRoman", start=1):', 'def folio(section, fmt="upperRoman", start=1):'),
    ('FOLIO_MODE = (os.environ.get("THESIS_FOLIO") or "two-section").strip().lower()',
     'FOLIO_MODE = (os.environ.get("THESIS_FOLIO") or "roman").strip().lower()'),
    ('        folio(body, "decimal", 1)', '        folio(body, "upperRoman", 1)'),
]

# the two lists share a sheet, as they do in the approved report; the abbreviations
# sheet then carries the publication table under them
TAIL_FIX = [
    (r'    list_page\(b, "LIST OF FIGURES", \("Fig\. No\.", "Title of Figure", "Page"\)',
     '    list_page(b, "LIST OF FIGURES", ("Fig. No.", "Title of Figure", "Page"),'),
]


def patch(p):
    s = p.read_text()
    done, miss = [], []
    for a, b in REPL:
        if b in s and a not in s:
            done.append("already " + a[:32])
        elif a in s:
            s = s.replace(a, b)
            done.append(a[:32])
        else:
            miss.append(a[:52])
    p.write_text(s)
    print(f"{p.name}: {len(done)} set")
    for m in miss:
        print("   NOT FOUND |", m)


patch(TARGET)

# ------------------------------------------------------------------ the lists
s = TARGET.read_text()
m = re.search(r"^(\s*)list_page\(b, \"LIST OF FIGURES\".*?\n\1list_page\(b, \"LIST OF TABLES?\"[^\n]*\n", s, re.S)
print("list block:", bool(m), (m.group(0)[:200].replace("\n", " | ") if m else ""))
