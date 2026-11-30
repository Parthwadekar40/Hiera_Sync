#!/usr/bin/env python
"""Make the builder produce the friend's page: A4, 12 pt, 1 in margins, a page
border on every sheet, section-numbered figures ("Fig 3.2 System Architecture"),
tables headed "Table 3.1: ...", lower-case roman folios in the front matter.

Idempotent string replaces; run it once after any edit to the builder that
reverts one of them:

    python apply_exact_format.py [path ...]
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TARGETS = [HERE / "build_campus.py"]

# --------------------------------------------------------------------- the sheet
SHEET = [
    ("PAGE_W, PAGE_H = 612.0, 792.0",
     "PAGE_W, PAGE_H = 595.3, 841.9          # A4, as the sample is set"),
    ("M_LEFT, M_RIGHT, M_TOP, M_BOT, M_FOOT = 64.0, 59.0, 57.6, 57.6, 34.0",
     "M_LEFT, M_RIGHT, M_TOP, M_BOT, M_FOOT = 72.0, 72.0, 72.0, 72.0, 36.0"),
    ("TABLE_W = 451.0", "TABLE_W = 430.0"),
]

# ---------------------------------------------------------------------- the body
BODY = [
    ("def _font(run, size=11, bold=False, italic=False, name=TNR):",
     "def _font(run, size=12, bold=False, italic=False, name=TNR):"),
    ("def write_text(par, text, size=11, bold=False, italic=False, name=TNR):",
     "def write_text(par, text, size=12, bold=False, italic=False, name=TNR):"),
    ("def para(self, text, size=11,", "def para(self, text, size=12,"),
    ("write_text(p, it, size=11)", "write_text(p, it, size=12)"),
    ("_font(run, 11.5, name=SANS)", "_font(run, 12, name=SANS)"),
    ("def list_page(b, title, cols, rows, mark, size=15, break_after=True):",
     "def list_page(b, title, cols, rows, mark, size=16, break_after=True):"),
    ('b.centred(f"CHAPTER {no}", 15, after=0', 'b.centred(f"CHAPTER {no}", 16, after=0'),
    (", 15, mark=anchors[", ", 16, mark=anchors["),
]

# ------------------------------------------------------------------- the heads
HEAD2_OLD = '''                _font(run, 12, True, name=SANS)
            write_text(p, title.upper(), size=12, bold=True)'''
HEAD2_NEW = '''                _font(run, 14, True, name=SANS)
            write_text(p, title.upper(), size=14, bold=True)'''
HEAD3_OLD = '''                _font(run, 11, True, True, name=SANS)
            write_text(p, title, size=11, bold=True, italic=True)'''
HEAD3_NEW = '''                _font(run, 12, True, name=SANS)
            write_text(p, title.upper(), size=12, bold=True)'''

# --------------------------------------------------------- captions and tables
CAP_OLD = 'write_text(cap, f"Figure {number} {caption}", size=10, italic=True)'
CAP_NEW = 'write_text(cap, f"Fig {number} {caption}", size=11, italic=False)'
TABCAP_OLD = ('            write_text(cap, title, size=10, bold=True)\n'
              '            cap.paragraph_format.keep_with_next = True\n'
              '            m = re.match(r"Table\\s*([\\d.]+)", title)\n'
              '            number = m.group(1) if m else ""\n'
              '            label = re.sub(r"^Table\\s*[\\d.]+\\s*", "", title)')
TABCAP_NEW = ('            m = re.match(r"Table\\s*([\\d.]+)", title)\n'
              '            number = m.group(1) if m else ""\n'
              '            label = re.sub(r"^Table\\s*[\\d.]+\\s*", "", title)\n'
              '            write_text(cap, (f"Table {number}: {label}" if number else title),\n'
              '                         size=11, bold=True)\n'
              '            cap.paragraph_format.keep_with_next = True')

MISC = [
    ("[ paste the picture for Figure {number} here", "[ paste the picture for Fig {number} here"),
    ('def folio(section, fmt="upperRoman", start=1):', 'def folio(section, fmt="lowerRoman", start=1):'),
    ("    def table(self, title, header, rows, widths=None, size=9):",
     "    def table(self, title, header, rows, widths=None, size=10):"),
]

BORDER_FN = '''def _page_border(section):
    """Word's default page border: a single box, half a point, 24 pt off the edge."""
    sectpr = section._sectPr
    gone = sectpr.find(qn("w:pgBorders"))
    if gone is not None:
        sectpr.remove(gone)
    box = OxmlElement("w:pgBorders")
    box.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "24")
        el.set(qn("w:color"), "auto")
        box.append(el)
    sectpr.insert_element_before(box, "w:lnNumType", "w:pgNumType", "w:cols", "w:formProt",
                                 "w:vAlign", "w:noEndnote", "w:titlePg", "w:textDirection",
                                 "w:bidi", "w:rtlGutter", "w:docGrid", "w:printerSettings")


'''


def patch(p):
    s = p.read_text()
    done, missing = [], []
    for a, b in SHEET + BODY + MISC + [(HEAD2_OLD, HEAD2_NEW), (HEAD3_OLD, HEAD3_NEW),
                                       (CAP_OLD, CAP_NEW), (TABCAP_OLD, TABCAP_NEW)]:
        if b in s:
            done.append("already")
        elif a in s:
            s = s.replace(a, b)
            done.append(a[:38])
        else:
            missing.append(a[:38])
    if "def _page_border" not in s:
        s = s.replace("def folio(section, fmt=", BORDER_FN + "def folio(section, fmt=")
        done.append("page border fn")
    if "_page_border(section)" not in s:
        s = s.replace("    section.different_first_page_header_footer = False",
                      "    section.different_first_page_header_footer = False\n    _page_border(section)")
        done.append("page border call")
    p.write_text(s)
    print(f"{p.name}: {len(done)} set, missing {len(missing)}")
    for m in missing:
        print("   NOT FOUND |", m)


for arg in (sys.argv[1:] or [str(t) for t in TARGETS]):
    q = pathlib.Path(arg)
    if q.exists():
        patch(q)
    else:
        print("absent, skipped:", q)
