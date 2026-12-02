"""Build the project report in the approved campus format.

Everything below is measured from campus.pdf (78 pages, the report the guide
approved): produced by Word, US Letter 8.5 x 11 in, Times New Roman throughout,
bullet and leader glyphs in Arial, one continuous upper-roman folio from the
cover (I, II ... LXXVIII) at 10 pt centred in the footer.

  page            Letter 612 x 792 pt; left margin 64 pt, right 59 pt, top 57.6 pt,
                  bottom 57.6 pt, footer 34 pt
  body            11 pt, 1.5 line spacing (19.5 pt pitch), justified,
                  left indent 0.51 cm, first-line indent 1.17 cm, 7 pt after
  chapter divider "CHAPTER NO. n" 26 bold centred at 44% of the page height,
                  title 24.5 bold centred 23 pt below it
  chapter opener  "CHAPTER n" 15 bold centred at the top, title 15 bold centred
  section head    12 bold, number in Arial Bold, tab 1.04 cm, ALL CAPS, 13 pt before
  sub head        11 bold italic, sentence case, 11 pt before
  caption below a figure  "Figure n.n Title", 10 pt italic, centred
  title above a table     "Table n.n Title", 10 pt bold, centred
  tables          centred, 451 pt wide, dotted borders, 9 pt, header 9 bold, all
                  cells centred, row pitch about 20.8 pt
  code            the body style with a 2.28 cm left indent, one line per paragraph
  references      15 bold centred head; 11 pt, single spacing, 12 pt after, no hang
  appendix page   "APPENDIX n" 15 bold centred, title 13 bold centred, instruction
                  in 11 pt italic, then the scan
  index rows      11 pt, 22.2 pt pitch, label then Arial dot leader then the page at
                  a right tab at 14.3 cm; front matter lower-roman, chapters arabic

Page numbers in the INDEX and in the two lists are Word PAGEREF fields:
"PAGEREF x \\h \\* roman" for the front matter and "... \\* ARABIC" for the body,
which reproduces the sample (folios in roman, index in arabic) and still updates.

Run:  /home/user/tools/thesisenv/bin/python /home/user/tools/thesis/build_campus.py
"""

from __future__ import annotations

import collections
import json
from collections import Counter
import os
import pathlib
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Emu, Pt, RGBColor

HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path(__file__).resolve().parents[2]
if not (REPO / "docs").is_dir():
    REPO = pathlib.Path("/home/user/Hiera_Sync")
CONTENT = pathlib.Path(os.environ.get("THESIS_CONTENT") or HERE / "thesis_content2.md")
VARS = HERE / "thesis_vars.py"
FIGDIR = REPO / "docs" / "thesis" / "figures"
PAPERFIG = REPO / "docs" / "figures"
OUT = pathlib.Path(os.environ.get("THESIS_OUT") or
                   REPO / "docs" / "thesis" / "HieraSync_Project_Report.docx")

FOLIO_MODE = (os.environ.get("THESIS_FOLIO") or "roman").strip().lower()

TNR = "Times New Roman"
SANS = "Arial"
INK = RGBColor(0, 0, 0)
TODO_INK = RGBColor(0x6B, 0x4A, 0x00)
TODO_EDGE = "9A7B1F"

# the sample's text block, in pt, and the cm values Word needs
PAGE_W, PAGE_H = 612.0, 792.0          # Letter, as the approved report is set
M_LEFT, M_RIGHT, M_TOP, M_BOT, M_FOOT = 64.0, 59.0, 57.6, 57.6, 34.0
TEXT_W = PAGE_W - M_LEFT - M_RIGHT          # 489 pt
TABLE_W = 451.0                              # the width every table in the sample uses
PT_CM = 0.0352778                            # 1 pt in cm



# The approved index, page for page. A number here is a page the document is made
# to start on; entries that share a sheet there share a page here and take their
# number from the height model instead.
BODY_PT = PAGE_H - M_TOP - M_BOT           # 670 pt of text a page carries
# THESIS_FLOW=1 lays the report out the way the department's own file does: every
# numbered section runs on after the one above it and a sheet is closed only where a
# chapter or a block of front matter must have one to itself. Nothing is padded, and
# every page number printed in the index is the sheet the section really starts on,
# written the way that file writes it: one continuous upper-roman folio.
FLOW = os.environ.get("THESIS_FLOW") == "1"
NODIV = os.environ.get("THESIS_NODIV") == "1"


def pnum(n):
    """A page number for the index: roman in flow mode, arabic in the pinned build."""
    n = int(n)
    if not FLOW:
        return str(n)
    out = ""
    for v, sym in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
                   (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
                   (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += sym
            n -= v
    return out


LINE_PT = 19.0                             # one 11 pt line at the sample's spacing
WORDS_LINE = 17.0                             # a justified line takes 442 pt of 11 pt text
FIG_MAX_W = 360.0                            # the widest a drawing is drawn, as in the sample                          # words a justified line takes at 442 pt




# The height a pasted appendix page takes, in points, measured off the assembled
# report: the plagiarism page, the paper, the certificate, three pages of competition
# and copyright papers, and the handouts at six slides to a sheet. A box is charged at
# this rather than at its own line height, so the INDEX stays right after the pictures
# are pasted in, and nothing has to be renumbered by hand afterwards.
APPENDIX_RESERVE = {
    "APPENDIX I": 300.0,        # the similarity page, as wide as the text block
    "APPENDIX II": 260.0,       # the paper's first page and the acceptance mail, when they come
    "APPENDIX III": 260.0,      # the conference or publication certificate, when it comes
    "APPENDIX IV": 1700.0,      # competition and copyright papers, one per page
    "APPENDIX V": 3300.0,       # the handouts, six slides to a sheet
}

# Sections that share a sheet in the approved index, and so run on without a break.
SHARED = {"1.5", "2.4", "2.5", "3.2", "4.2", "5.1.1", "5.1.2", "6.2", "7.2", "8.2"}

# The approved index gives these sections a sheet of their own. A break is cheaper
# here than a page of white space would be for the reader, and the chapters that
# carry a section the drawing runs past are left to flow.
FILL = {"1.2", "1.3", "1.4", "1.6", "3.3", "3.4", "3.5", "6.3"}


# Every sheet the approved index names, and the section it holds. The document is
# padded with page breaks until a section begins on the sheet the index gives it,
# so the number printed in the INDEX is the number at the foot of the page without
# a single field in the file. A section whose own pages already run past its target
# keeps its content and simply starts on the sheet it reached; that is reported.
WANT = {
    "CERT": 1, "DEC": 2, "ACK": 3, "ABS": 4, "IDX": 5, "FIGS": 7, "TABS": 8,
    "ABB": 9, "PUB": 10,
    "CH1": 12, "1.1": 13, "1.2": 14, "1.3": 15, "1.4": 16, "1.5": 16, "1.6": 17,
    "CH2": 18, "2.1": 19, "2.2": 20, "2.3": 21, "2.4": 21, "2.5": 22,
    "CH3": 23, "3.1": 24, "3.2": 24, "3.3": 25, "3.4": 26, "3.5": 27, "3.6": 28,
    "3.7": 30, "3.8": 31, "3.9": 32,
    "CH4": 34, "4.1": 35, "4.2": 35, "4.3": 36,
    "CH5": 38, "5.1": 39, "5.1.1": 39, "5.1.2": 39, "5.1.3": 40, "5.2": 41,
    "5.3": 43, "5.4": 44, "5.5": 45,
    "CH6": 47, "6.1": 48, "6.2": 48, "6.3": 55, "6.4": 57,
    "CH7": 58, "7.1": 59, "7.2": 59, "7.3": 60,
    "CH8": 61, "8.1": 62, "8.2": 62, "REF": 63, "APP": 64,
}

def cm(pt):
    return Cm(round(pt * PT_CM, 3))


# --------------------------------------------------------------------- plumbing
def _font(run, size=12, bold=False, italic=False, name=TNR):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = INK
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def _spacing(par, line=1.5, before=0, after=7):
    pf = par.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)


# the elements that must follow each of the three properties we set by hand,
# in the order ECMA-376 gives them inside w:pPr
_AFTER_SHD = ("w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
              "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
              "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
              "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
              "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr",
              "w:sectPr", "w:pPrChange")
_AFTER_PBDR = ("w:shd",) + _AFTER_SHD
_AFTER_OUTLINE = ("w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")


def _shading(par, fill):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    ppr.insert_element_before(shd, *_AFTER_SHD)


def _dotted_box(par):
    ppr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "dashed")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "5")
        el.set(qn("w:color"), TODO_EDGE)
        borders.append(el)
    ppr.insert_element_before(borders, *_AFTER_PBDR)


def _outline(par, level):
    ppr = par._p.get_or_add_pPr()
    el = OxmlElement("w:outlineLvl")
    el.set(qn("w:val"), str(level))
    ppr.insert_element_before(el, *_AFTER_OUTLINE)


_BM = [2000]


def bookmark(par, name):
    if not name:
        return
    _BM[0] += 1
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(_BM[0]))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(_BM[0]))
    par._p.insert(0, start)
    par._p.append(end)


def field(par, instr, size=11, bold=False, name=TNR, placeholder="\u2014"):
    def run():
        r = par.add_run()
        _font(r, size, bold, name=name)
        return r

    for kind, text in (("begin", None), ("instr", instr), ("separate", None),
                       ("text", placeholder), ("end", None)):
        r = run()
        if kind == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = f" {text} "
            r._r.append(el)
        elif kind in ("begin", "separate", "end"):
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
            r._r.append(el)
        else:
            r.text = text


def update_fields_on_open(doc):
    """Ask Word to fill the PAGEREF fields the first time the file is opened,
    which is how the index and the two lists get their page numbers. Placed in
    the position w:settings gives it, after w:savePreviewPicture."""
    st = doc.settings.element
    if st.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        st.insert_element_before(el, "w:hdrShapeDefaults", "w:footnotePr", "w:endnotePr",
                                 "w:compat", "w:docVars", "w:rsids", "w:mathPr",
                                 "w:attachedSchema", "w:themeFontLang", "w:clrSchemeMapping",
                                 "w:doNotIncludeSubdocsInStats", "w:shapeDefaults",
                                 "w:decimalSymbol", "w:listSeparator")


def dotted_table_style(tbl):
    """Word's dotted single-line grid, as every table in the sample is drawn.

    The children go in the order the schema wants them (tblBorders before
    tblLayout, tblCellMar before tblLook) so that Word reads the file without
    offering to repair it."""
    tblpr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "dotted")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblpr.insert_element_before(borders, "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook",
                                "w:tblCaption", "w:tblDescription")
    cellmar = OxmlElement("w:tblCellMar")
    for side, w in (("top", 40), ("left", 60), ("bottom", 40), ("right", 60)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(w))
        el.set(qn("w:type"), "dxa")
        cellmar.append(el)
    tblpr.insert_element_before(cellmar, "w:tblLook", "w:tblCaption", "w:tblDescription")


INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def write_text(par, text, size=12, bold=False, italic=False, name=TNR):
    """Bold / italic / code spans and hard breaks; **bold** is what the sample
    uses inside the certificate and acknowledgement paragraphs."""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            body, b, i = part[2:-2], True, italic
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            body, b, i = part[1:-1], bold, italic
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            body, b, i = part[1:-1], bold, True
        else:
            body, b, i = part, bold, italic
        pieces = body.split("\n")
        for k, seg in enumerate(pieces):
            run = par.add_run(seg)
            _font(run, size, b, i, name=name)
            if k < len(pieces) - 1:
                run.add_break()
    return par


def fig_height(name, width_pt):
    """The height a picture takes at the width it is drawn at, in points."""
    img = figure_image(name)
    if img is None:
        return 250.0
    try:
        from PIL import Image
        with Image.open(img) as im:
            w, h = im.size
        return max(60.0, float(width_pt) * h / float(w))
    except Exception:
        return 250.0


def figure_image(name):
    if not name:
        return None
    for base in (FIGDIR, PAPERFIG):
        cand = base / name
        if cand.exists():
            return cand
        hits = sorted(base.glob(name.split(".")[0] + ".*"))
        if hits:
            return hits[0]
    return None


def bkey(kind, number):
    return f"bm_{kind}_{number}".replace(".", "_") if number else ""


# --------------------------------------------------------------------- builder
class Builder:
    def __init__(self, doc, V, dry=False):
        self.page = 1
        self.pt_used = 0.0
        self.page_of = {}
        self.spans = []
        self.used = {}
        self.shift = {}
        self.missed = []
        self.fresh = True
        self.group = ""
        self.doc = doc
        self.V = V
        self.dry = dry
        self.toc = []
        self.figure_rows = []
        self.table_rows = []
        self.chapter = ""
        self.figc = {}
        self.src = 0

    # Height model. Every emitter charges what it drew, so the page a thing began on
    # is known without asking Word to count pages, and a group that runs past the
    # number pinned for the next group is reported instead of being quietly wrong.
    def _tall(self, pts, mark=None):
        if mark:
            self.page_of.setdefault(mark, self.page_now)
        self.pt_used += pts

    @property
    def page_now(self):
        return self.page + int(self.pt_used // BODY_PT)

    def new_page(self):
        """The model moves to the next sheet without a Word section restart."""
        self.page = self.page_now + 1
        self.pt_used = 0.0

    def reach(self, key, fresh=False):
        """Pad with blank sheets until the section sits on the sheet the index names.

        ``fresh`` is for the things that must have a sheet to themselves, a chapter
        opening: the sheet in hand is closed even when it is only half written on.
        A numbered section is not like that, because the approved index gives two
        and sometimes three of them the same sheet."""
        if FLOW:
            if self.pt_used > 20:
                self.doc.add_page_break()
                self.new_page()
            return True
        target = WANT.get(str(key))
        if target is None:
            return False
        close = self.page_now + 1 <= target
        if self.pt_used > 20 and close and (fresh or str(key) not in SHARED):
            self.doc.add_page_break()
            self.new_page()
        guard = 0
        while self.page_now < target and guard < 24:
            self.doc.add_page_break()
            self.new_page()
            guard += 1
        self.missed.append(str(key)) if self.page_now > target else None
        return True

    def pin(self, key):
        """Start a page whose printed number is the one the approved index gives."""
        if FLOW:
            return False
        page = WANT.get(str(key))
        if page is None:
            return False
        if not self.reach(key):
            return False
        if getattr(self, "group", None):
            self.used[self.group] = self.page_now + (1 if self.pt_used > 0 else 0) - self.group_start
        self.group = str(key)
        self.group_start = page
        if os.environ.get("THESIS_DEBUG"):
            print(f"  pin {key} -> sheet {self.page_now} used {self.pt_used:.0f}")
            self.spans.append((str(key), self.page_now))
        # a section that shares its sheet with the one above it carries on the sheet
        # in hand; wiping the count there would hide what the two of them really take
        if str(key) not in SHARED:
            self.pt_used = 0.0
        self.fresh = True
        self.spans.append((str(key), page))
        return True

    def fit_report(self):
        """Sections that had to start later than the approved index says."""
        late = sorted({m for m in self.missed})
        return [f"{m} starts later than the approved index" for m in late]

    def _fit_unused(self):
        """Where the document had to start a chapter later than the index says."""
        self.used[getattr(self, "group", "end")] = self.page_now + (
            1 if self.pt_used > 0 else 0) - getattr(self, "group_start", self.page)
        return [f"{k}: starts {v} sheet(s) later than the approved index"
                for k, v in sorted(self.shift.items())]

    def para(self, text, size=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             line=1.5, before=0, after=7, left=14.6, first=33.1, mark=None, name=TNR):
        p = self.doc.add_paragraph()
        p.alignment = align
        _spacing(p, line, before, after)
        if left:
            p.paragraph_format.left_indent = cm(left)
        if first:
            p.paragraph_format.first_line_indent = cm(first)
        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        chars = int(WORDS_LINE) * 6
        self._tall(max(1, -(-len(text) // chars)) * 19.0 + before + after, mark)
        return p

    def centred(self, text, size=15, bold=True, italic=False, before=0, after=7, mark=None, name=TNR):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.5, before, after)
        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        self._tall(size * 1.72 + before + after, mark)
        return p

    def heading(self, number, title, level=2, mark=None):
        """12 bold ALL CAPS for n.n, 11 bold italic sentence case for n.n.n."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if level == 2:
            _spacing(p, 1.5, 13, 0)
            p.paragraph_format.left_indent = cm(14.6)
            p.paragraph_format.tab_stops.add_tab_stop(cm(14.6 + 29.4), WD_TAB_ALIGNMENT.LEFT)
            if number:
                run = p.add_run(f"{number}\t")
                _font(run, 11, True, name=SANS)
            write_text(p, title.upper(), size=11, bold=True)
        else:
            _spacing(p, 1.5, 11, 0)
            p.paragraph_format.left_indent = cm(25.9)
            p.paragraph_format.tab_stops.add_tab_stop(cm(25.9 + 30.0), WD_TAB_ALIGNMENT.LEFT)
            if number:
                run = p.add_run(f"{number}\t")
                _font(run, 12, True, name=SANS)
            write_text(p, title.upper(), size=12, bold=True)
        _outline(p, level - 1)
        p.paragraph_format.keep_with_next = True
        name = mark or (bkey("s", number) if number else "")
        bookmark(p, name)
        self._tall(13.0 if level == 2 else 11.0, name)
        if number:
            self.toc.append((level, number, title, name))
        return p

    def bullets(self, items, numbered=False):
        for idx, it in enumerate(items):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _spacing(p, 1.5, 0, 7)
            p.paragraph_format.left_indent = cm(52.5)
            p.paragraph_format.first_line_indent = cm(-33.0)
            p.paragraph_format.tab_stops.add_tab_stop(cm(52.5), WD_TAB_ALIGNMENT.LEFT)
            mark = f"{idx + 1}." if numbered else "\u2022"
            run = p.add_run(mark + "\t")
            _font(run, 11, name=SANS)
            write_text(p, it, size=12)
            self._tall(max(1, -(-len(it) // 88)) * 19.0 + 7)

    def code(self, lines, caption=""):
        if caption:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.5, 11, 0)
            p.paragraph_format.left_indent = cm(43.5)
            write_text(p, caption, size=10, bold=True)
            p.paragraph_format.keep_with_next = True
        # one line per sheet of code, at the sample's single spacing: fifty of these
        # fit a sheet, so a module of 367 lines reads as seven pages, not fourteen
        for ln in lines:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.0, 0, 0)
            p.paragraph_format.left_indent = cm(64.7)
            run = p.add_run(ln.rstrip() if ln.strip() else " ")
            _font(run, 11, name=TNR)
            self._tall(13.4)

    def figure(self, path, number, caption, width_pt=443.0):
        """Draw one figure slot: the picture if the file is there, a box to paste into if not."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.0, 6, 0)
        img = figure_image(path)
        if img:
            w = min(float(width_pt), FIG_MAX_W, TEXT_W)
            p.add_run().add_picture(str(img), width=cm(w))
            self._fig_w = w
        else:
            box = self.doc.add_paragraph()
            box.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(box, 1.0, 4, 0)
            _shading(box, "F2F2F2")
            _dotted_box(box)
            write_text(box, f"[ paste the picture for Fig {number} here, then delete this box ]",
                       size=10, bold=True)
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(cap, 1.5, 3, 7)
        write_text(cap, f"Fig {number} {caption}", size=11, italic=False)
        name = bkey("f", number)
        bookmark(cap, name)
        self._tall(fig_height(path, getattr(self, "_fig_w", float(width_pt))) + 6
                   + 19.0 + 7 + 19.0, name)
        self.figure_rows.append((number, caption, name))
        return bool(img)

    def next_fig(self, number):
        """An `auto` or empty number becomes the next one in this chapter."""
        if str(number).strip().lower() in ("", "auto"):
            self.figc[self.chapter] = self.figc.get(self.chapter, 0) + 1
            return f"{int(self.chapter)}.{self.figc[self.chapter]}"
        m = re.match(r"(\d+)\.(\d+)", str(number).strip())
        if m:
            self.figc[self.chapter] = max(self.figc.get(self.chapter, 0), int(m.group(2)))
        return str(number)

    def check_numbers(self):
        bad = []
        for kind, rows in (("figure", self.figure_rows), ("table", self.table_rows)):
            seen = {}
            for number, _label, _bm in rows:
                if not number:
                    continue
                seen.setdefault(number, 0)
                seen[number] += 1
            bad += [f"duplicate {kind} number {k} x{v}" for k, v in seen.items() if v > 1]
        return bad

    def table(self, title, header, rows, widths=None, size=10):
        tname = ""
        if title:
            cap = self.doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(cap, 1.5, 6, 3)
            m = re.match(r"Table\s*([\d.]+)", title)
            number = m.group(1) if m else ""
            label = re.sub(r"^Table\s*[\d.]+\s*", "", title)
            write_text(cap, (f"Table {number}: {label}" if number else title),
                         size=11, bold=True)
            cap.paragraph_format.keep_with_next = True
            tname = bkey("t", number)
            bookmark(cap, tname)
            self.table_rows.append((number, label, tname))
        ncols = len(header)
        tbl = self.doc.add_table(rows=len(rows) + 1, cols=ncols)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        dotted_table_style(tbl)
        if widths is None:
            weights = []
            for c in range(ncols):
                longest = max(len(str(r[c])) if c < len(r) else 0 for r in [header, *rows])
                weights.append(max(9.0, min(longest + 2.0, 44.0)))
            total = sum(weights)
            widths = [round(TABLE_W * w / total, 1) for w in weights]
        body = [list(header)[:ncols]] + [(list(r) + [""] * ncols)[:ncols] for r in rows]
        for r, row in enumerate(body):
            for c in range(ncols):
                par = tbl.cell(r, c).paragraphs[0]
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                _spacing(par, 1.15, 2, 2)
                write_text(par, str(row[c]), size=size, bold=(r == 0))
        for c, w in enumerate(widths):
            for r in range(len(body)):
                tbl.cell(r, c).width = Emu(int(w * 12700))
        pitch = []
        for row in body:
            ln = 1
            for c, cell in enumerate(row[:len(widths)]):
                chars = max(6.0, widths[c] / 4.2)
                ln = max(ln, -(-len(str(cell)) // int(chars)))
            pitch.append(ln)
        self._tall(sum(pitch) * 15.5 + 6.0 + 22.0 + 26.0, tname)
        self.doc.add_paragraph()
        return tbl

    def todo(self, text, label="PLACE HERE"):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _spacing(p, 1.3, 6, 8)
        p.paragraph_format.left_indent = cm(14.6)
        _shading(p, "FFF6DA")
        _dotted_box(p)
        write_text(p, f"[ {label} ]  {text}", size=10, bold=True)
        self._tall(46.0)

    def note(self, text):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _spacing(p, 1.15, 4, 6)
        p.paragraph_format.left_indent = cm(14.6)
        write_text(p, text, size=10, italic=True)

    def source_extract(self, path, spec, span, note):
        f = REPO / path
        if not f.exists():
            self.todo(f"the file {path} is not in this checkout, so the extract was skipped.", "SOURCE")
            return
        lines = f.read_text().splitlines()
        start = None
        if re.match(r"^\d+$", spec):
            start = int(spec) - 1
            take = 40
            if "+" in span or span.isdigit():
                take = max(40, sum(int(x) for x in span.split("+") if x.strip().isdigit()))
            end = min(len(lines) - 1, start + take - 1)
        else:
            clean = re.sub(r"^(?:export\s+)?(?:def|function|const|let)\s+", "", spec).strip()
            pat = re.compile(rf"^(\s*)(?:export\s+)?(?:def|function|const|let)\s+{re.escape(clean)}\b")
            end = None
            for idx, ln in enumerate(lines):
                m = pat.match(ln)
                if m:
                    start = idx
                    indent = len(m.group(1))
                    last = idx
                    for j in range(idx + 1, len(lines)):
                        s = lines[j]
                        if s.strip() and len(s) - len(s.lstrip()) <= indent and not s.strip().startswith("@"):
                            break
                        if s.strip():
                            last = j
                    end = last
                    break
        if start is None or end is None:
            self.todo(f"“{spec}” was not found in {path}.", "SOURCE")
            return
        head_end, omitted, body = end, "", lines[start:end + 1]
        if "+" in span or span.isdigit():
            maxlines = sum(int(x) for x in span.split("+"))
            if (end - start + 1) > maxlines:
                if "+" in span:
                    head, tail = (int(x) for x in span.split("+"))
                    body = lines[start:start + head] + lines[end - tail + 1:end + 1]
                    omitted = f"{end - start + 1 - maxlines} lines in the middle left out"
                    head_end = start + head
                else:
                    body = lines[start:start + maxlines]
                    omitted = f"{end - start + 1 - maxlines} lines at the end left out"
                    head_end = start + maxlines
        caption = f"{note}. {path}, lines {start + 1}\u2013{head_end + 1}" if note else \
                  f"{path}, lines {start + 1}\u2013{head_end + 1}"
        if omitted:
            caption += f" ({omitted})"
        self.src += 1
        self.code(body, caption=caption)


# ------------------------------------------------------------------- page setup
def setup(section, first_page=False):
    section.page_width = cm(PAGE_W)
    section.page_height = cm(PAGE_H)
    section.left_margin = cm(M_LEFT)
    section.right_margin = cm(M_RIGHT)
    section.top_margin = cm(M_TOP)
    section.bottom_margin = cm(M_BOT)
    section.footer_distance = cm(M_FOOT)
    section.different_first_page_header_footer = False
    _page_border(section)


def _page_border(section):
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


def folio(section, fmt="upperRoman", start=1):
    """A centred 10 pt folio, styled the way the sample styles it.

    The field itself is a plain PAGE: the format and the restart live on the
    section (`w:pgNumType`), which is what lets the front matter run I, II, III
    and the body restart at 1 without a second footer. Two sections is the
    default; THESIS_FOLIO=roman keeps the sample's single continuous roman
    sequence, which is also what its printed footers do - the approved report's
    own index then disagrees with them, and the INDEX rows here never do."""
    section.footer.is_linked_to_previous = False
    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.0, 0, 0)
    for r in list(par.runs):
        r._element.getparent().remove(r._element)
    run = par.add_run()
    _font(run, 10)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    inner = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    rf.set(qn("w:ascii"), TNR)
    rf.set(qn("w:hAnsi"), TNR)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")
    rpr.append(rf)
    rpr.append(sz)
    inner.append(rpr)
    t = OxmlElement("w:t")
    t.text = "I"
    inner.append(t)
    fld.append(inner)
    par._p.append(fld)
    sectpr = section._sectPr
    existing = sectpr.find(qn("w:pgNumType"))
    if existing is not None:      # add_section copies the previous properties
        sectpr.remove(existing)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(int(start)))
    sectpr.insert_element_before(pg, "w:cols", "w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg",
                                 "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid",
                                 "w:printerSettings")


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = TNR
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), TNR)
    st.paragraph_format.space_after = Pt(7)
    st.paragraph_format.line_spacing = 1.5
    for s in doc.sections:
        setup(s)
    return doc


# --------------------------------------------------------------------- cover
def cover(doc, b, V):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _spacing(p, 1.5, 0, 7)
    p.paragraph_format.left_indent = cm(13.2)
    write_text(p, "PROJECT REPORT", size=15, bold=True)

    p = doc.add_paragraph()
    _spacing(p, 1.5, 7, 7)
    p.paragraph_format.left_indent = cm(13.4)
    write_text(p, "On", size=13)

    b.centred(V["project_title"], 15, before=8, after=7)

    p = doc.add_paragraph()
    _spacing(p, 1.5, 10, 7)
    p.paragraph_format.left_indent = cm(13.2)
    write_text(p, "Submitted By", size=12, italic=True)

    grid = doc.add_table(rows=(len(V["students_list"]) + 1) // 2, cols=2)
    grid.alignment = WD_TABLE_ALIGNMENT.CENTER
    grid.autofit = False
    half = int(TABLE_W / 2)
    for i, name in enumerate(V["students_list"]):
        cell = grid.cell(i // 2, i % 2)
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, 2, 2)
        write_text(par, name, size=13, bold=True)
        cell.width = Emu(int(half * 12700))
    doc.add_paragraph()

    b.centred(V["fulfilment"], 11, italic=True, before=8, after=10)
    p = doc.add_paragraph()
    _spacing(p, 1.5, 6, 7)
    p.paragraph_format.left_indent = cm(13.3)
    write_text(p, "Guided By,", size=12, italic=True)
    p = doc.add_paragraph()
    _spacing(p, 1.5, 0, 14)
    p.paragraph_format.left_indent = cm(13.5)
    write_text(p, V["guide"], size=13, bold=True)

    logo = FIGDIR / "college-logo.png"
    box = doc.add_paragraph()
    box.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(box, 1.0, 0, 14)
    if logo.exists():
        box.add_run().add_picture(str(logo), width=cm(94 * PT_CM))
    else:
        _shading(box, "F2F2F2")
        _dotted_box(box)
        write_text(box, f"[ college logo, {round(94 * PT_CM, 1)} x {round(106 * PT_CM, 1)} cm, centred here ]",
                   size=9, bold=True)

    b.centred("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", 11)
    b.centred("(ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)", 11, after=6)
    b.centred("S. B. JAIN INSTITUTE OF TECHNOLOGY,", 12)
    b.centred("MANAGEMENT & RESEARCH, NAGPUR", 12, after=6)
    b.centred("(An Autonomous Institute, Affiliated to RTMNU, Nagpur)", 10, bold=False, italic=True)
    b.centred(V["year_line"], 13, after=6)
    b.centred(f"© S.B.J.I.T.M.R Nagpur {V['year']}", 9, bold=False)


# ----------------------------------------------------------- certificate pages
def vision_page(b, V):
    head = b.doc.add_paragraph()
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(head, 1.0, 0, 10)
    _shading(head, "F2F2F2")
    _dotted_box(head)
    write_text(head, f"[ paste the institute letterhead here, {round(485 * PT_CM, 1)} x "
                     f"{round(91 * PT_CM, 1)} cm ]", size=9, bold=True)

    groups = [("Institute Vision:", [V["institute_vision"]]),
              ("Institute Mission:", V["institute_mission"]),
              ("Department Vision:", [V["department_vision"]]),
              ("Department Mission:", V["department_mission"]),
              ("Program Educational Objectives (PEO's):", V["peos"])]
    for label, items in groups:
        p = b.doc.add_paragraph()
        _spacing(p, 1.5, 8, 3)
        p.paragraph_format.left_indent = cm(21.7)
        run = p.add_run("\u2756 ")
        _font(run, 13, True, name="Wingdings")
        write_text(p, label, size=13, bold=True)
        for it in items:
            q = b.doc.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _spacing(q, 1.5, 0, 3)
            q.paragraph_format.left_indent = cm(52.5)
            q.paragraph_format.first_line_indent = cm(-24.0)
            run = q.add_run("\u2022 ")
            _font(run, 11, name=SANS)
            write_text(q, it, size=11)
    b.note("Copied from the institute website as it stands there (S. B. Jain Institute of Technology, "
           "Management & Research, Department of Computer Science and Engineering, AI & ML). Do not "
           "reword these: the page is compared with the site.")


def certificate_page(b, V, anchors):
    b.centred("S. B. JAIN INSTITUTE OF TECHNOLOGY, MANAGEMENT", 11)
    b.centred("& RESEARCH, NAGPUR.", 11, after=3)
    b.centred("(An Autonomous Institute, Affiliated to RTMNU, Nagpur)", 10, bold=False, italic=True)
    b.centred("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", 11)
    b.centred("(ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)", 11, after=6)
    b.centred(V["session_line"], 10, after=14)
    b.centred("CERTIFICATE", 16.5, mark=anchors["certificate"], after=14)
    b.para(f"This is to certify that the Project Report titled **\u201c{V['project_title']}\u201d** submitted by "
           f"**{V['students_and']}** has been accepted under the guidance of **{V['guide']}**. This Project "
           f"work is carried out for the partial fulfillment of **{V['course']}** Course Work of "
           f"**{V['semester']}** of Bachelor of Technology in Computer Science and Engineering (Artificial "
           f"Intelligence and Machine Learning), S. B. Jain Institute of Technology, Management & Research, "
           f"An Autonomous Institute, Affiliated to RTMNU, Nagpur.")
    for extra in V.get("certificate_extra", []):
        b.para(extra)
    b.todo("Print this page, get it signed and stamped on the reverse, then scan it back in here; the "
           "signature space below is left empty on purpose.", "CERTIFICATE")

    doc = b.doc
    sig = doc.add_table(rows=2, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig.autofit = False
    cols = ((V["coordinator"], "Assistant Professor", "(Project Coordinator)"),
            (V["guide"], "Assistant Professor", "(Project Guide)"),
            (V["hod"], "Head of Department", ""),
            (V["principal"], "Principal", ""))
    half = int(TABLE_W / 2)
    for i, (name, role, extra) in enumerate(cols):
        cell = sig.cell(i // 2, i % 2)
        cell.width = Emu(int(half * 12700))
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.0, 26, 0)
        write_text(par, name, size=11, bold=True)
        for line in filter(None, (role, extra)):
            q = cell.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(q, 1.0, 0, 0)
            write_text(q, line, size=9, italic=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(p, 1.5, 26, 0)
    write_text(p, "External Examiner", size=12, bold=True)
    for line in ("Mr/Mrs/Ms/Dr.", "Designation:", "Institution:", f"Date:        /        /"):
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _spacing(q, 1.5, 0, 0)
        q.paragraph_format.left_indent = cm(262.7)
        write_text(q, line, size=11)


def declaration_page(b, V, anchors):
    p = b.doc.add_paragraph()
    _spacing(p, 1.5, 0, 12)
    write_text(p, "DECLARATION", size=15, bold=True)
    _outline(p, 0)
    bookmark(p, anchors["declaration"])
    b.para(f"We hereby declare that the Project Report titled **\u201c{V['project_title']}\u201d** submitted herein "
           f"has been carried out by us in the Department of Computer Science and Engineering (Artificial "
           f"Intelligence and Machine Learning) of S. B. Jain Institute of Technology, Management and "
           f"Research, Nagpur under the guidance of **{V['guide']}**. The work is original and has not been "
           f"submitted earlier as a whole or in part for the award of any degree/diploma at this or any "
           f"other Institution/University.")
    for name in V["students_signed"]:
        q = b.doc.add_paragraph()
        _spacing(q, 1.5, 8, 0)
        q.paragraph_format.left_indent = cm(25.9)
        write_text(q, name, size=11)
    q = b.doc.add_paragraph()
    _spacing(q, 1.5, 210, 0)
    q.paragraph_format.left_indent = cm(25.9)
    write_text(q, f"Date:      {V['date_dots']}", size=11)


def simple_page(b, V, title, anchor, paras, keywords=None):
    p = b.doc.add_paragraph()
    _spacing(p, 1.5, 0, 12)
    write_text(p, title, size=15, bold=True)
    _outline(p, 0)
    bookmark(p, anchor)
    for text in paras:
        b.para(text)
    if keywords:
        q = b.doc.add_paragraph()
        _spacing(q, 1.5, 8, 0)
        q.paragraph_format.left_indent = cm(14.6)
        q.paragraph_format.first_line_indent = cm(33.1)
        write_text(q, keywords, size=11, italic=True)


# ---------------------------------------------------------------- index & lists
def index_page(b, V, toc, anchors, pages=None):
    doc = b.doc
    b.centred("INDEX", 15, mark=anchors["index"], after=14)

    holds = []

    def row(text, page_field, arabic=False, indent=0, bold=True, extra_tab=None, hold=None):
        # one 11 pt line at the sample's spacing plus the 2.7 pt after: sixty-odd rows
        # are two sheets, and a page not charged is a page the count loses
        b._tall(21.7)
        p = doc.add_paragraph()
        _spacing(p, 1.5, 0, 2.7)
        p.paragraph_format.left_indent = cm(indent)
        p.paragraph_format.tab_stops.add_tab_stop(cm(406.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        write_text(p, text, size=11, bold=bold)
        run = p.add_run("\t")
        _font(run, 11, name=SANS)
        if extra_tab is not None:
            write_text(p, str(extra_tab), size=11, bold=bold)
            if hold is not None:
                hold.append(p.runs[-1])
        elif page_field:
            field(p, f"PAGEREF {page_field} \\h" + (" \\* ARABIC" if arabic else " \\* ROMAN"),
                  size=11, bold=bold)
        else:
            write_text(p, "\u2014", size=11, bold=bold)
        return p

    pages = pages if pages is not None else b.page_of
    FRONT = [("certificate", "CERTIFICATE", "i"), ("declaration", "DECLARATION", "ii"),
             ("acknowledgement", "ACKNOWLEDGEMENT", "iii"), ("abstract", "ABSTRACT", "iv"),
             ("index", "INDEX", "v-vi"), ("figures", "LIST OF FIGURES", "vii"),
             ("tables", "LIST OF TABLE", "viii"), ("abbreviations", "ABBREVIATION", "ix"),
             ("publications", "LIST OF PUBLICATION/PARTICIPATION/COPYRIGHT", "x")]
    for tag, text, folio_text in FRONT:
        # in flow mode the sheet is whatever the running build reached, so the row
        # cannot go stale when a section is shortened or a picture is pasted in
        here = pages.get(anchors[tag]) if FLOW else None
        row(text, None, extra_tab=pnum(here) if here else folio_text, indent=63.5,
            hold=(holds.append([]) or holds[-1]) if tag == "index" and FLOW else None)
    if FLOW and holds and holds[-1]:
        start = pages.get(anchors["index"], b.page_now)
        holds[-1][0].text = pnum(start) + ("-" + pnum(b.page_now) if b.page_now > start else "")
    # every number below is typed, not a field: what the index says is what the
    # page is made to carry, and a reader never has to select a page and refresh it
    def shown(number, mark):
        # the sheet the approved index names for this section, which is the sheet the
        # padding above puts it on; a heading that keeps with its first lines has to
        # begin a sheet, so the model alone would read a sheet early here
        return pnum(pages.get(mark, WANT.get(str(number), 1)) if FLOW
                    else WANT.get(str(number), pages.get(mark, 1)))
    for level, number, title, mark in toc:
        if level == 1:
            row(f"CHAPTER {number}  {title}", mark,
                extra_tab=pnum(pages.get(mark, WANT["CH" + number])), indent=0)
        elif level == 2:
            row(f"{number} {title}", mark, extra_tab=shown(number, mark), indent=63.5)
        else:
            row(f"{number} {title}", mark, extra_tab=shown(number, mark), indent=76.1)
    row("REFERENCES", anchors["references"], extra_tab=pnum(pages.get(anchors["references"],
                                                          WANT["REF"])), indent=63.5)
    for tag, title in V["appendix_titles"]:
        row(f"{tag}  {title}", None, extra_tab="\u2014", indent=0)


def section_of(number):
    """The numbered section a figure or table sits in: 5.1.2 (ii) and 6.3 both work."""
    txt = re.sub(r"\s*\((?:i|ii|iii|iv)\)\s*$", "", str(number).strip())
    parts = txt.split(".")
    for k in range(len(parts), 0, -1):
        cand = ".".join(parts[:k])
        if cand in WANT:
            return cand
    return txt


def list_page(b, title, cols, rows, mark, size=15, break_after=True, pages=None):
    doc = b.doc
    b.centred(title, size, mark=mark, after=12)
    if not rows:
        rows = [("\u2014", "nothing listed in this draft", "")]
    tbl = doc.add_table(rows=len(rows) + 1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    dotted_table_style(tbl)
    widths = (46.0, TABLE_W - 46.0 - 46.0, 46.0)
    b._tall(17.0 * (len(rows) + 1))
    for c, text in enumerate(cols):
        par = tbl.cell(0, c).paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, 2, 2)
        write_text(par, text, size=9, bold=True)
    for i, (number, caption, bm) in enumerate(rows, start=1):
        for c, text in enumerate((number, caption)):
            par = tbl.cell(i, c).paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.15, 2, 2)
            write_text(par, text, size=9)
        par = tbl.cell(i, 2).paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, 2, 2)
        got = (pages or {}).get(bm) if FLOW else ((pages or {}).get(bm) or WANT.get(section_of(number)))
        if FLOW and not got:
            got = WANT.get(section_of(number))
        write_text(par, (pnum(got) if FLOW else str(got)) if got else "—", size=9)
    for c, w in enumerate(widths):
        for r in range(len(rows) + 1):
            tbl.cell(r, c).width = Emu(int(w * 12700))
    if break_after:
        doc.add_page_break()


def abbreviation_page(b, V, anchors):
    doc = b.doc
    b.centred("ABBREVIATION", 15, mark=anchors["abbreviations"], after=12)
    rows = V["abbreviations"]
    b._tall(17.0 * (len(rows) + 1))
    tbl = doc.add_table(rows=len(rows) + 1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    dotted_table_style(tbl)
    for c, text in enumerate(("Abbreviation", "Full Form")):
        par = tbl.cell(0, c).paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, 2, 2)
        write_text(par, text, size=9, bold=True)
    for i, (abbr, full) in enumerate(rows, start=1):
        for c, text in enumerate((abbr, full)):
            par = tbl.cell(i, c).paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.15, 2, 2)
            write_text(par, text, size=9)
    for c, w in enumerate((200.0, TABLE_W - 200.0)):
        for r in range(len(rows) + 1):
            tbl.cell(r, c).width = Emu(int(w * 12700))


def publication_page(b, V, anchors, break_after=True):
    """The sample puts this list under the abbreviation table, on the same page.

    ``break_after`` is switched off when the body opens with a section break,
    because a page break followed by a next-page section break prints a blank
    page between the front matter and the first chapter divider."""
    doc = b.doc
    b.centred("LIST OF PUBLICATION / PARTICIPATION / COPYRIGHT", 13,
              mark=anchors["publications"], before=18, after=12)
    rows = V["publications"]
    header = ("Sr. No.", "Title", "Event / Journal / Diary No.", "Date", "Remark")
    tbl = doc.add_table(rows=len(rows) + 1, cols=5)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    dotted_table_style(tbl)
    widths = (32.0, 130.0, 150.0, 62.0, 77.0)
    body = [list(header)] + [list(r) + [""] * (5 - len(r)) for r in rows]
    b._tall(34.0 * len(body))
    for r, row in enumerate(body):
        for c, text in enumerate(row):
            par = tbl.cell(r, c).paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.15, 2, 2)
            write_text(par, str(text), size=9, bold=(r == 0))
    for c, w in enumerate(widths):
        for r in range(len(body)):
            tbl.cell(r, c).width = Emu(int(w * 12700))
    doc.add_paragraph()
    b.todo("Replace these rows with what actually exists and delete the rows without a paper behind them; "
           "the list is checked against Appendix II, III and IV.", "EDIT THIS PAGE")
    if break_after:
        doc.add_page_break()
    return


# ------------------------------------------------------------------- markup
FIG_RE = re.compile(r"^\[\[FIGURE\s*(.*?)\s*\]\]\s*$")
SRC_RE = re.compile(r"^\[\[SRCFILE\s*(.*?)\s*\]\]\s*$")
CH_RE = re.compile(r"^#CH\s*(\d+)\s+(.*)$")


def is_marker(line):
    s = line.strip()
    if not s or s.startswith("[[") or s.startswith("#"):
        return True
    return bool(s.startswith("- ") or re.match(r"^\d+\.\s", s))


def reflow(lines):
    """Join the soft-wrapped lines of one paragraph back into one paragraph.

    The content file is wrapped at a fixed width, with a blank line after every
    visual line, so a paragraph arrives here as a run of short lines. Word would
    set each of them as its own paragraph, which is what makes a report look as
    though no formatting was applied at all. A line is folded into the one above
    when it starts in lower case, or when the line above stops without finishing
    the sentence. Directives, headings, table rows and list items are left alone.
    """
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        if ln.lstrip().startswith("[["):
            out.append(ln)
            while i < n and "]]" not in lines[i]:
                i += 1
                out.append(lines[i])
            i += 1
            continue
        if not ln.strip() or ln.lstrip().startswith("#") or ln.lstrip().startswith("|"):
            out.append(ln)
            i += 1
            continue
        cur = ln.rstrip()
        i += 1
        while i < n:
            j = i
            while j < n and not lines[j].strip():
                j += 1
            if j >= n:
                break
            nxt = lines[j].strip()
            if (nxt.startswith(("[[", "#", "- ", "|")) or re.match(r"^\d+\.\s", nxt)
                    or len(nxt) < 3):
                break
            keeps = cur[-1] not in ".:)" and not cur.endswith('."')
            if nxt[0].islower() or keeps:
                cur = cur + " " + nxt
                i = j + 1
                continue
            break
        out.append(cur)
        out.append("")
    return out


def render(b, lines, first_chapter_break=True):
    i, n = 0, len(lines)
    while i < n:
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        m = CH_RE.match(line)
        if m:
            no, title = m.group(1), m.group(2).strip().upper()
            b.chapter = no
            doc = b.doc
            b.reach("CH" + no, fresh=True)
            b.page_of[bkey("c", no)] = b.page_now
            if NODIV:
                # THESIS_NODIV=1 prints the chapter's own heading at the top of the sheet
                # its sections start on and skips the divider, which is eight sheets of
                # white paper: the index row then names the sheet the reader lands on
                b.centred(f"CHAPTER {no}", 15, after=0, mark=bkey("c", no))
                if b.toc is not None:
                    b.toc.append((1, no, title, bkey("c", no)))
                b.centred(title, 15, after=15)
                i += 1
                continue
            for _ in range(11):
                par = doc.add_paragraph()
                _spacing(par, 1.5, 0, 0)
            b.centred(f"CHAPTER NO. {no}", 26, before=0, after=23)
            b.centred(title, 24.5, after=7)
            doc.add_page_break()
            b.new_page()
            b.centred(f"CHAPTER {no}", 15, after=0, mark=bkey("c", no))
            if b.toc is not None:
                b.toc.append((1, no, title, bkey("c", no)))
            b.centred(title, 15, after=15)
            b.fresh = False
            i += 1
            continue

        fm = FIG_RE.match(line)
        if fm:
            parts = [p.strip() for p in fm.group(1).split("|")]
            while len(parts) < 3:
                parts.append("")
            width = float(parts[3]) if len(parts) > 3 and parts[3] else 443.0
            b.figure(parts[0], b.next_fig(parts[1]), parts[2], width)
            i += 1
            continue

        sm = SRC_RE.match(line)
        if sm:
            parts = [p.strip() for p in sm.group(1).split("|")]
            b.source_extract(parts[0], parts[1], parts[2] if len(parts) > 2 else "40",
                             parts[3] if len(parts) > 3 else "")
            i += 1
            continue

        if line.startswith("[[TABLE"):
            folded = 0
            block = []
            first = re.sub(r"^\[\[TABLE\s*", "", line)
            block.append(first)
            closed = first.rstrip().endswith("]]")
            i += 1
            while i < n and not closed:
                cur = lines[i].strip()
                if not cur:
                    break
                if cur.endswith("]]"):
                    cur, closed = cur[:-2].rstrip(), True
                block.append(cur)
                i += 1
            # A long row or a long header is often wrapped in the source; this markup
            # means one row per line, so the wraps are folded back before parsing. The
            # widest line below the header fixes the column count, and a header line is
            # complete when it holds that many cells plus the title.
            def _cells(txt):
                return [c.strip() for c in txt.split("|")]

            def _fold(a, b):
                if not _cells(a)[-1] or not _cells(b)[0]:
                    return a.rstrip().rstrip("|").rstrip() + " | " + b.lstrip().lstrip("|").lstrip()
                return a.rstrip() + " " + b.lstrip()

            counts = [len(_cells(x)) for x in block[1:]]
            target = Counter(counts).most_common(1)[0][0] if counts else 1
            k = 0
            while k + 1 < len(block):
                want = target + 1 if k == 0 else target
                while k + 1 < len(block) and len(_cells(block[k])) < want:
                    trial = _fold(block[k], block[k + 1])
                    if len(_cells(trial)) > want:
                        break
                    block[k] = trial
                    del block[k + 1]
                    folded += 1
                k += 1
            title_and_head = block[0]
            cells = [c.strip() for c in title_and_head.split("|")]
            title = cells[0] if cells[0].lower().startswith("table") else ""
            header = [c for c in cells[1:] if c]
            data = block[1:]
            if not header and len(block) > 1:
                header = [c.strip() for c in block[1].split("|")]
                data = block[2:]
            rows = [[c.strip() for c in r.split("|")] for r in data]
            rows = [r for r in rows if not set("".join(r)) <= set("-: ")]
            if header:
                b.table(title, header, rows)
            continue

        marker = re.match(r"^\[\[([A-Z][A-Z0-9 .\-/]*?)\]\]?\s*(.*)$", line)
        if marker and marker.group(1).strip().split()[0] in ("TODO", "SCREENSHOT", "PASTE", "SCAN", "SIGN"):
            label, txt = marker.group(1).strip(), marker.group(2).strip()
            i += 1
            while i < n and lines[i].strip() and not is_marker(lines[i]):
                txt += " " + lines[i].strip()
                i += 1
            num = re.match(r"^[A-Z]+ ([\d.]+|auto)$", label)
            drawn = False
            if num:
                cap = re.search(r"Caption:\s*Figure\s+[\d.]+\s+(.+?)\.?\s*$", txt) or \
                    re.search(r"Figure\s+[\d.]+\s+(.+?)\.?\s*$", txt)
                want = "shot-" + num.group(1)
                drawn = b.figure(want + ".png" if figure_image(want + ".png") else "",
                                 b.next_fig(num.group(1)),
                                 cap.group(1) if cap else txt[:70])
            if not drawn:
                # only a slot with no picture in it needs the yellow instruction box
                b.todo(re.sub(r"\s*Caption:\s*$", "", txt), label)
            continue

        if line.startswith("[[NOTE"):
            txt = re.sub(r"^\[\[NOTE\]?\]?\s*", "", line).rstrip("]").strip()
            i += 1
            while i < n and lines[i].strip() and not is_marker(lines[i]):
                txt += " " + lines[i].strip()
                i += 1
            b.note(txt)
            continue

        if line.startswith("[[PAGEBREAK"):
            b.doc.add_page_break()
            i += 1
            continue

        if line.startswith("####"):
            b.para(line[4:].strip(), size=11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                   before=8, after=2, first=0)
            i += 1
            continue

        if line.startswith("###"):
            m2 = re.match(r"^###\s*(\d+(?:\.\d+)*)?\s*(.*)$", line)
            num = m2.group(1) or ""
            if num and num in WANT:
                b.pin(num)
            else:
                b.reach(num)
            b.heading(num, m2.group(2).strip(), level=3)
            b.fresh = False
            i += 1
            continue

        if line.startswith("##"):
            m2 = re.match(r"^##\s*(\d+(?:\.\d+)*)?\s*(.*)$", line)
            num = m2.group(1) or ""
            if num and num in WANT:
                b.pin(num)
            else:
                b.reach(num)
            b.heading(num, m2.group(2).strip(), level=2)
            b.fresh = False
            i += 1
            continue

        if line.startswith("- ") or re.match(r"^\d+\.\s", line):
            numbered = bool(re.match(r"^\d+\.\s", line))
            pat = re.compile(r"^\d+\.\s") if numbered else None
            items = []
            while i < n:
                cur = lines[i].strip()
                if not cur:
                    break
                if numbered and not pat.match(cur):
                    break
                if not numbered and not cur.startswith("- "):
                    break
                items.append(pat.sub("", cur) if numbered else cur[2:])
                i += 1
                while i < n and lines[i].strip() and not is_marker(lines[i]):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            b.bullets(items, numbered=numbered)
            continue

        buf = [line]
        i += 1
        while i < n and lines[i].strip() and not is_marker(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        text = " ".join(buf)
        if len(buf) == 1 and len(text) < 82 and (
                text.endswith(":") or re.match(r"^(Algorithm|Procedure|Figure|Table) \d", text)):
            p = b.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.5, 8, 2)
            p.paragraph_format.left_indent = cm(14.6)
            write_text(p, text, size=11, bold=True)
            p.paragraph_format.keep_with_next = True
        else:
            b.para(text)


# ----------------------------------------------------------------- tail pages
def references(b, V, anchors):
    doc = b.doc
    doc.add_page_break()
    b.centred("REFERENCES", 15, mark=anchors["references"], after=12)
    bracketed = 0
    for group, entries in V["references"].items():
        # the sample groups the list and numbers the websites "1." rather than "[1]"
        plain = group.strip().lower().startswith("websit")
        if len(V["references"]) > 1 and entries:   # a group with nothing in it prints nothing
            p = doc.add_paragraph()
            _spacing(p, 1.5, 10, 4)
            p.paragraph_format.left_indent = cm(7.1 if plain else 14.6)
            write_text(p, group.rstrip(":") + ":", size=11)
        start = 1
        if not plain:
            start, bracketed = bracketed + 1, bracketed + len(entries)
        for off, text in enumerate(entries):
            idx = start + off
            p = doc.add_paragraph()
            _spacing(p, 1.0, 0, 4)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = cm(35.3 if plain else 7.1)
            run = p.add_run(f"{idx}.  " if plain else f"[{idx}]  ")
            _font(run, 12, name=SANS)
            write_text(p, text, size=11)


def manual_head(doc, text, size=12, italic=False, left=25.9):
    """The numbered topic heads of the user manual: the number and its dot in
    Arial Bold, the words in Times bold, exactly as the sample sets them."""
    par = doc.add_paragraph()
    _spacing(par, 1.5, 11, 0)
    par.paragraph_format.left_indent = cm(left)
    m = re.match(r"^(\d+(?:\.\d+)*\.?\s)(.*)$", text)
    if m:
        run = par.add_run(m.group(1))
        _font(run, size, True, italic, name=SANS)
        write_text(par, m.group(2), size=size, bold=True, italic=italic)
    else:
        write_text(par, text, size=size, bold=True, italic=italic)
    par.paragraph_format.keep_with_next = True
    return par


def manual(b, doc, V):
    """The user manual appendix, in the order the approved sample uses: a short
    cover of its own, then numbered topics, a paragraph or a bullet list under
    each, and a box where a screenshot has to be pasted."""
    b.centred("On", 11, after=6)
    b.centred(f"\u201c{V['project_title']}\u201d", 13, after=10)
    b.centred("Submitted By", 11, after=4)
    for name in V["students_signed"]:
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(q, 1.15, 0, 0)
        write_text(q, name, size=11)
    b.centred("Under the Guidance of", 11, before=10, after=2)
    b.centred(V["guide"], 11, after=14)
    b.centred("Department of Computer Science and Engineering (Artificial Intelligence and Machine "
              "Learning)", 15, bold=False, after=4)
    b.centred("S. B. Jain Institute of Technology, Management & Research, Nagpur", 16.5, after=2)
    b.centred("(An Autonomous Institute, Affiliated to RTMNU, Nagpur)", 10, bold=False, after=4)
    b.centred(V["year_line"], 11, after=4)
    b.centred(f"\u00a9 S.B.J.I.T.M.R {V['year']}", 11, after=10)
    doc.add_page_break()

    for head, blocks in V["user_manual"]:
        manual_head(doc, head)
        for kind, payload in blocks:
            if kind == "p":
                b.para(payload, left=25.9)
            elif kind == "b":
                for idx, it in enumerate(payload):
                    q = doc.add_paragraph()
                    q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    _spacing(q, 1.5, 0, 2)
                    q.paragraph_format.left_indent = cm(52.5)
                    q.paragraph_format.first_line_indent = cm(-33.0)
                    q.paragraph_format.tab_stops.add_tab_stop(cm(52.5), WD_TAB_ALIGNMENT.LEFT)
                    run = q.add_run("\u2022\t")
                    _font(run, 11, name=SANS)
                    write_text(q, it, size=11)
            elif kind == "s":
                manual_head(doc, payload, size=11, italic=True)
            elif kind == "x":
                q = doc.add_paragraph()
                _spacing(q, 1.5, 3, 4)
                q.paragraph_format.left_indent = cm(176.5)
                write_text(q, payload, size=11)
            elif kind == "t":
                box = doc.add_paragraph()
                box.alignment = WD_ALIGN_PARAGRAPH.CENTER
                _spacing(box, 1.0, 6, 2)
                _shading(box, "F2F2F2")
                _dotted_box(box)
                write_text(box, "[ screenshot here \u2014 full window, address bar visible, the same zoom "
                                "as every other figure in this appendix ]", size=10, bold=True)
                b.para(payload, size=10, italic=True, left=14.6, first=0,
                       align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


def appendices(b, V, anchors):
    doc = b.doc
    for tag, title in V["appendix_titles"]:
        doc.add_page_break()
        b.centred(tag, 15, after=2, mark=anchors.get(tag))
        b.centred(title, 13, after=12)
        for text in V["appendix_notes"].get(tag, []):
            b.para(text, italic=True, first=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        if tag == V.get("manual_appendix"):
            manual(b, doc, V)
            continue
        stem = "appendix-" + tag.split()[-1].lower()
        pasted = sorted(FIGDIR.glob(stem + "-*.png"), key=lambda f: f.name)
        for f in pasted:
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.0, 6, 0)
            par.add_run().add_picture(str(f), width=cm(round(TEXT_W * PT_CM, 3)))
            b._tall(fig_height(f.name, TEXT_W) + 12)
        if pasted:
            continue
        for item in V["appendix_slots"].get(tag, []):
            box = doc.add_paragraph()
            box.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(box, 1.0, 14, 2)
            _shading(box, "F2F2F2")
            _dotted_box(box)
            write_text(box, f"[ {item} — paste the scan here, {round(466 * PT_CM, 1)} cm wide ]",
                       size=10, bold=True)
            b.para(item, italic=True, first=0, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)
            b._tall(APPENDIX_RESERVE.get(tag, 46.0))


def checklist(b, marks):
    doc = b.doc
    doc.add_page_break()
    b.centred("FILL-IN CHECKLIST — DELETE THIS PAGE BEFORE BINDING", 12, after=12)
    counted = collections.Counter(marks)
    for (line, times) in counted.items():
        p = doc.add_paragraph()
        _spacing(p, 1.15, 0, 4)
        p.paragraph_format.left_indent = cm(28.0)
        p.paragraph_format.first_line_indent = cm(-14.0)
        _font(p.add_run("\u25a1 "), 11, name=SANS)
        write_text(p, line + (f"   ({times} places)" if times > 1 else ""), size=10)
    b.para("Each box above is one of the yellow dashed boxes in the body; search for “[ ” to jump between "
           "them. The figures and the letterhead are the only pages that cannot be written in words.",
           size=10, first=0, indent=0) if False else None


# ---------------------------------------------------------------------- main
def load_vars():
    ns = {"__builtins__": {}}
    exec(compile(VARS.read_text(), str(VARS), "exec"), ns)
    return ns["V"]


def main():
    if not CONTENT.exists():
        sys.exit(f"missing {CONTENT}")
    V = load_vars()
    # a line of <!-- ... --> is markup for the fill scripts and for a reader of the
    # source, never text for the document
    lines = reflow(re.sub(r"^[ \t]*<!--.*?-->[ \t]*$", "", CONTENT.read_text(),
                        flags=re.M | re.S).splitlines())
    anchors = {"certificate": "bm_cert", "declaration": "bm_dec", "acknowledgement": "bm_ack",
               "abstract": "bm_abs", "index": "bm_idx", "figures": "bm_figs", "tables": "bm_tabs",
               "abbreviations": "bm_abb", "publications": "bm_pub", "references": "bm_ref"}
    for tag, _ in V["appendix_titles"]:
        anchors[tag] = "bm_" + tag.lower().replace(" ", "_")

    def by_number(rows):
        ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8}
        def key(r):
            # "5.2 (ii)" sorts inside "5.2": the part letter is the last thing compared,
            # not part of the number, or a section that splits its drawings reorders
            txt = str(r[0]).strip()
            m = re.match(r"^(.*?)(?:\s*\((i{1,3}v?|v?i{1,3})\))?$", txt)
            stem, part = (m.group(1), m.group(2)) if m else (txt, None)
            parts = re.split(r"[.]", stem.strip())
            return (tuple(int(x) if x.isdigit() else 0 for x in parts),
                    ROMAN.get(str(part), 0 if part is None else 99), txt)
        try:
            return sorted(rows, key=key)
        except Exception:
            return rows

    def front_matter(bb, toc_rows, fig_rows, tab_rows, pages):
        """Every sheet in front of Chapter 1, in the order the department puts them.

        The body's index numbers are these sheets plus the ones the body takes, so the
        count is measured on the same content rather than assumed from an old build.
        """
        # each of these three pages writes its own title paragraph, so the sheet it
        # begins on is recorded here rather than by a centred heading: every one of them
        # starts on a fresh sheet, which is what makes recording it before the call right
        def at(mark, fn, *a, **kw):
            bb.page_of.setdefault(mark, bb.page_now)
            return fn(*a, **kw)

        bb.reach("CERT")
        at(anchors["certificate"], certificate_page, bb, V, anchors)
        bb.reach("DEC")
        at(anchors["declaration"], declaration_page, bb, V, anchors)
        bb.reach("ACK")
        at(anchors["acknowledgement"], simple_page, bb, V, "ACKNOWLEDGEMENT",
           anchors["acknowledgement"], V["acknowledgement"])
        bb.reach("ABS")
        at(anchors["abstract"], simple_page, bb, V, "ABSTRACT", anchors["abstract"],
           V["abstract"], keywords="Keywords/Index Terms — " + V["keywords"])
        bb.reach("IDX")
        at(anchors["index"], index_page, bb, V, toc_rows, anchors, pages=pages)
        bb.reach("FIGS")
        at(anchors["figures"], list_page, bb, "LIST OF FIGURES",
           ("Fig. No.", "Title of Figure", "Page"), by_number(fig_rows), anchors["figures"],
           break_after=False, pages=pages)
        if not FLOW:
            bb.reach("TABS")
        at(anchors["tables"], list_page, bb, "LIST OF TABLE",
           ("Table No.", "Table Name", "Page"), by_number(tab_rows), anchors["tables"],
           break_after=False, pages=pages)
        bb.reach("ABB")
        at(anchors["abbreviations"], abbreviation_page, bb, V, anchors)
        bb.reach("PUB")
        at(anchors["publications"], publication_page, bb, V, anchors, break_after=False)

    # measured twice: the body once, for its rows and its own spans; the front matter
    # once, for the number of sheets it fills. The numbers the index prints are the
    # front sheets plus the body's own, which is what the build then lands on.
    scratch = Builder(new_doc(), V, dry=True)
    scratch.page, scratch.pt_used = 1, 0.0
    render(scratch, lines, first_chapter_break=False)
    body_pages = dict(scratch.page_of)
    real_rows = (list(scratch.figure_rows), list(scratch.table_rows))

    fp = Builder(new_doc(), V, dry=True)
    fp.page, fp.pt_used = 1, 0.0
    front_matter(fp, scratch.toc, real_rows[0], real_rows[1], None)
    front = dict(fp.page_of)
    front_sheets = fp.page_now if fp.pt_used > 0 else fp.page
    if os.environ.get("THESIS_DEBUG"):
        print("  front pass: page_now {:.0f} pt_used {:.0f} -> front_sheets {}".format(
            fp.page_now, fp.pt_used, front_sheets), "| front marks", sorted(front.items(), key=lambda kv: kv[1]))

    pages = dict(front)
    pages.update({k: front_sheets + v for k, v in body_pages.items()})



    doc = new_doc()
    b = Builder(doc, V)

    # the cover and the vision sheet stay out of the numbering: the department's file
    # counts the certificate as the first sheet, and nothing before it
    cover(doc, b, V)
    doc.add_page_break()
    vision_page(b, V)
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    setup(sec)
    folio(sec, "upperRoman", 1)
    b.page, b.pt_used = 1, 0.0
    front_matter(b, scratch.toc, real_rows[0], real_rows[1], pages)
    if os.environ.get("THESIS_DEBUG"):
        print("  real pass: after front matter page_now {:.0f} pt_used {:.0f}".format(
            b.page_now, b.pt_used))

    render(b, lines, first_chapter_break=False)
    b.reach("REF", fresh=True)
    references(b, V, anchors)
    b.reach("APP", fresh=True)
    appendices(b, V, anchors)

    marks = [p.text[2:].split("]  ", 1)[1] for p in doc.paragraphs
             if p.text.startswith("[ ") and "]  " in p.text and not p.text.startswith("[ paste")]
    if marks:
        pass  # the yellow boxes in the body are their own checklist

    drift = [(m, pages.get(m), b.page_of.get(m)) for m in sorted(set(pages) | set(b.page_of))
             if pages.get(m) is not None and pages.get(m) != b.page_of.get(m)]
    if FLOW:
        if drift:
            print("INDEX OUT OF STEP WITH THE BUILD: " + "; ".join(
                "{}: index {}, built {}".format(m, x, y) for m, x, y in drift[:12]))
        else:
            print("index and build agree sheet for sheet: {} marks, last sheet {}".format(
                len(pages), b.page_now))

    over = b.fit_report()
    if over:
        print("GROUPS OVER THEIR PAGES:", "; ".join(over))
    else:
        print("every pinned group fits the pages the index gives it")
    print("layout:", "; ".join(f"{k}@{pg}={b.used.get(k, 1)}sh" for k, pg in b.spans))
    bad = b.check_numbers()
    if bad:
        print("NUMBER PROBLEMS:", "; ".join(bad))
    else:
        print("number check: no duplicate figure or table numbers")
    update_fields_on_open(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    words = sum(len(p.text.split()) for p in doc.paragraphs)
    print(f"saved {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"paragraphs {len(doc.paragraphs)} | words {words:,} | tables {len(doc.tables)} | "
          f"images {len(doc.inline_shapes)}")
    print(f"index rows {len(b.toc)} | figures {len(b.figure_rows)} | tables listed {len(b.table_rows)} | "
          f"code {b.src} | boxes {len(marks)}")
    (HERE / "contents2.json").write_text(json.dumps(
        {"toc": b.toc, "figures": b.figure_rows, "tables": b.table_rows}, indent=2))


if __name__ == "__main__":
    main()
