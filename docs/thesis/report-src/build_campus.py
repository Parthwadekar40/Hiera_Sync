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

FOLIO_MODE = (os.environ.get("THESIS_FOLIO") or "two-section").strip().lower()

TNR = "Times New Roman"
SANS = "Arial"
INK = RGBColor(0, 0, 0)
TODO_INK = RGBColor(0x6B, 0x4A, 0x00)
TODO_EDGE = "9A7B1F"

# the sample's text block, in pt, and the cm values Word needs
PAGE_W, PAGE_H = 595.3, 841.9          # A4, as the sample is set
M_LEFT, M_RIGHT, M_TOP, M_BOT, M_FOOT = 72.0, 72.0, 72.0, 72.0, 36.0
TEXT_W = PAGE_W - M_LEFT - M_RIGHT          # 489 pt
TABLE_W = 430.0                              # the width every table in the sample uses
PT_CM = 0.0352778                            # 1 pt in cm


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
        self.doc = doc
        self.V = V
        self.dry = dry
        self.toc = []
        self.figure_rows = []
        self.table_rows = []
        self.chapter = ""
        self.figc = {}
        self.src = 0

    # body paragraph: 11 pt, 1.5, justified, indent 0.51 cm / first line 1.17 cm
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
        return p

    def centred(self, text, size=15, bold=True, italic=False, before=0, after=7, mark=None, name=TNR):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.5, before, after)
        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        return p

    def heading(self, number, title, level=2, mark=None):
        """12 bold ALL CAPS for n.n, 11 bold italic sentence case for n.n.n."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if level == 2:
            _spacing(p, 1.5, 13, 0)
            p.paragraph_format.left_indent = cm(14.6)
            p.paragraph_format.tab_stops.add_tab_stop(cm(29.4 + 14.6), WD_TAB_ALIGNMENT.LEFT)
            if number:
                run = p.add_run(f"{number}\t")
                _font(run, 14, True, name=SANS)
            write_text(p, title.upper(), size=14, bold=True)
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

    def code(self, lines, caption=""):
        if caption:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.5, 11, 0)
            p.paragraph_format.left_indent = cm(43.5)
            write_text(p, caption, size=10, bold=True)
            p.paragraph_format.keep_with_next = True
        for ln in lines:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.5, 0, 7)
            p.paragraph_format.left_indent = cm(64 + 165)  # sample: code at x=128.7
            p.paragraph_format.left_indent = cm(64.7)
            run = p.add_run(ln.rstrip() if ln.strip() else " ")
            _font(run, 11, name=TNR)

    def figure(self, path, number, caption, width_pt=443.0):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.0, 6, 0)
        img = figure_image(path)
        if img:
            p.add_run().add_picture(str(img), width=cm(min(float(width_pt), TEXT_W)))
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
        self.figure_rows.append((number, caption, name))

    def next_fig(self, number):
        """An `auto` or empty number becomes the next one in this chapter."""
        if str(number).strip().lower() in ("", "auto"):
            self.figc[self.chapter] = self.figc.get(self.chapter, 0) + 1
            return f"{int(self.chapter)}.{self.figc[self.chapter]}"
        self.figc[self.chapter] = max(self.figc.get(self.chapter, 0), int(str(number).split(".")[1]))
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
        body = [list(header)] + [list(r) + [""] * (ncols - len(r)) for r in rows]
        for r, row in enumerate(body):
            for c in range(ncols):
                par = tbl.cell(r, c).paragraphs[0]
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                _spacing(par, 1.15, 2, 2)
                write_text(par, str(row[c]), size=size, bold=(r == 0))
        for c, w in enumerate(widths):
            for r in range(len(body)):
                tbl.cell(r, c).width = Emu(int(w * 12700))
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
            end = min(len(lines) - 1, start + 40)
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


def folio(section, fmt="lowerRoman", start=1):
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
def index_page(b, V, toc, anchors):
    doc = b.doc
    b.centred("INDEX", 16, mark=anchors["index"], after=14)

    def row(text, page_field, arabic=False, indent=57.1, bold=True, extra_tab=None):
        p = doc.add_paragraph()
        _spacing(p, 1.5, 0, 2.7)
        p.paragraph_format.left_indent = cm(indent)
        p.paragraph_format.tab_stops.add_tab_stop(cm(406.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        write_text(p, text, size=11, bold=bold)
        run = p.add_run("\t")
        _font(run, 11, name=SANS)
        if page_field:
            field(p, f"PAGEREF {page_field} \\h" + (" \\* ARABIC" if arabic else " \\* ROMAN"),
                  size=11, bold=bold)
        else:
            write_text(p, extra_tab or "\u2014", size=11, bold=bold)
        return p

    for text, anchor in (("CERTIFICATE", anchors["certificate"]), ("DECLARATION", anchors["declaration"]),
                         ("ACKNOWLEDGEMENT", anchors["acknowledgement"]), ("ABSTRACT", anchors["abstract"]),
                         ("INDEX", anchors["index"]), ("LIST OF FIGURES", anchors["figures"]),
                         ("LIST OF TABLE", anchors["tables"]), ("ABBREVIATION", anchors["abbreviations"]),
                         ("LIST OF PUBLICATION/PARTICIPATION/COPYRIGHT", anchors["publications"])):
        row(text, anchor)
    for level, number, title, mark in toc:
        if level == 1:
            row(f"CHAPTER {number}  {title}", mark, arabic=True, indent=25.9)
        elif level == 2:
            row(f"{number} {title}", mark, arabic=True, indent=57.8, bold=False)
        else:
            row(f"{number} {title}", mark, arabic=True, indent=79.2, bold=False)
    row("REFERENCES", anchors["references"], arabic=True, indent=25.9)
    for tag, title in V["appendix_titles"]:
        row(f"{tag} {title}", anchors.get(tag) or None, arabic=True, indent=25.9)
    doc.add_page_break()


def list_page(b, title, cols, rows, mark, size=16, break_after=True):
    doc = b.doc
    b.centred(title, size, mark=mark, after=12)
    if not rows:
        rows = [("\u2014", "nothing listed in this draft", "")]
    tbl = doc.add_table(rows=len(rows) + 1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    dotted_table_style(tbl)
    widths = (46.0, TABLE_W - 46.0 - 46.0, 46.0)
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
        if bm:
            field(par, f"PAGEREF {bm} \\h \\* ARABIC", size=9, placeholder="\u2014")
        else:
            write_text(par, "\u2014", size=9)
    for c, w in enumerate(widths):
        for r in range(len(rows) + 1):
            tbl.cell(r, c).width = Emu(int(w * 12700))
    if break_after:
        doc.add_page_break()


def abbreviation_page(b, V, anchors):
    doc = b.doc
    b.centred("ABBREVIATION", 16, mark=anchors["abbreviations"], after=12)
    rows = V["abbreviations"]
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
            if not (no == "1" and not first_chapter_break):
                doc.add_page_break()
            for _ in range(11):
                par = doc.add_paragraph()
                _spacing(par, 1.5, 0, 0)
            b.centred(f"CHAPTER NO. {no}", 26, before=0, after=23)
            b.centred(title, 24.5, after=7)
            doc.add_page_break()
            b.centred(f"CHAPTER {no}", 16, after=0, mark=bkey("c", no))
            if b.toc is not None:
                b.toc.append((1, no, title, bkey("c", no)))
            b.centred(title, 15, after=15)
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
            if num:
                cap = re.search(r"Caption:\s*Figure\s+[\d.]+\s+(.+?)\.?\s*$", txt) or \
                    re.search(r"Figure\s+[\d.]+\s+(.+?)\.?\s*$", txt)
                b.figure("", b.next_fig(num.group(1)), cap.group(1) if cap else txt[:70])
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
            b.heading(m2.group(1) or "", m2.group(2).strip(), level=3)
            i += 1
            continue

        if line.startswith("##"):
            m2 = re.match(r"^##\s*(\d+(?:\.\d+)*)?\s*(.*)$", line)
            b.heading(m2.group(1) or "", m2.group(2).strip(), level=2)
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
    b.centred("REFERENCES", 16, mark=anchors["references"], after=12)
    bracketed = 0
    for group, entries in V["references"].items():
        # the sample groups the list and numbers the websites "1." rather than "[1]"
        plain = group.strip().lower().startswith("websit")
        if len(V["references"]) > 1:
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
        for item in V["appendix_slots"].get(tag, []):
            box = doc.add_paragraph()
            box.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(box, 1.0, 14, 2)
            _shading(box, "F2F2F2")
            _dotted_box(box)
            write_text(box, f"[ {item} — paste the scan here, {round(466 * PT_CM, 1)} cm wide ]",
                       size=10, bold=True)
            b.para(item, italic=True, first=0, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)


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
    lines = re.sub(r"^[ \t]*<!--.*?-->[ \t]*$", "", CONTENT.read_text(),
                   flags=re.M | re.S).splitlines()
    anchors = {"certificate": "bm_cert", "declaration": "bm_dec", "acknowledgement": "bm_ack",
               "abstract": "bm_abs", "index": "bm_idx", "figures": "bm_figs", "tables": "bm_tabs",
               "abbreviations": "bm_abb", "publications": "bm_pub", "references": "bm_ref"}
    for tag, _ in V["appendix_titles"]:
        anchors[tag] = "bm_" + tag.lower().replace(" ", "_")

    scratch = Builder(new_doc(), V, dry=True)
    render(scratch, lines)

    def by_number(rows):
        def key(r):
            parts = re.split(r"[.]", str(r[0]))
            return tuple(int(x) if x.isdigit() else 0 for x in parts) + (str(r[0]),)
        try:
            return sorted(rows, key=key)
        except Exception:
            return rows

    doc = new_doc()
    folio(doc.sections[0])
    b = Builder(doc, V)

    cover(doc, b, V)
    doc.add_page_break()
    vision_page(b, V)
    doc.add_page_break()
    certificate_page(b, V, anchors)
    doc.add_page_break()
    declaration_page(b, V, anchors)
    doc.add_page_break()
    simple_page(b, V, "ACKNOWLEDGEMENT", anchors["acknowledgement"], V["acknowledgement"])
    doc.add_page_break()
    simple_page(b, V, "ABSTRACT", anchors["abstract"], V["abstract"],
                keywords="Keywords/Index Terms — " + V["keywords"])
    doc.add_page_break()
    index_page(b, V, scratch.toc, anchors)
    list_page(b, "LIST OF FIGURES", ("Fig. No.", "Title of Figure", "Page"), by_number(scratch.figure_rows),
              anchors["figures"], break_after=False)
    list_page(b, "LIST OF TABLES", ("Table No.", "Table Name", "Page"), by_number(scratch.table_rows),
              anchors["tables"])
    abbreviation_page(b, V, anchors)
    publication_page(b, V, anchors, break_after=(FOLIO_MODE != "two-section"))

    if FOLIO_MODE == "two-section":
        body = doc.add_section(WD_SECTION.NEW_PAGE)
        setup(body)
        folio(body, "decimal", 1)
    render(b, lines, first_chapter_break=(FOLIO_MODE != "two-section"))
    references(b, V, anchors)
    appendices(b, V, anchors)

    marks = [p.text[2:].split("]  ", 1)[1] for p in doc.paragraphs
             if p.text.startswith("[ ") and "]  " in p.text and not p.text.startswith("[ paste")]
    if marks:
        pass  # the yellow boxes in the body are their own checklist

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
