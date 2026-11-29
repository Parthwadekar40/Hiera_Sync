"""Build the project report (.docx) in the college format.

Format measured from "Project Report Format ML.pdf" (the SBJIT sample report, a
Google-Docs export, A4):

  body            Times New Roman 12, 1.5 line spacing, justified, first-line indent 1.27 cm
  section head    14 bold, ALL CAPS, "1.1<TAB>PROJECT BACKGROUND"
  sub-head        12 bold; inline heads 12 bold
  chapter divider "CHAPTER NO. n" 28 bold centred + title 26 bold centred
  chapter opener  "CHAPTER n" 16 bold centred + title 16 bold centred
  figure caption  "Fig. - n.n: Title" 10 bold centred; table title above the grid, 10 bold centred
  references      14 bold head, 14 bold group heads, 12 pt hanging-indent entries
  appendix tag    28 bold centred
  folio           centred; front matter lower-roman, main matter arabic, cover unnumbered
  margins         left 3.5 cm, right 3.2 cm, top 2.4 cm, bottom 2.2 cm

Page numbers in the INDEX and in the two lists are real Word PAGEREF fields, so
they fill themselves when Word updates the fields (updateFields is set, so Word
offers to do it on open). Nothing else in the file is a field: everything is
plain text and can be edited.

Run: /home/user/tools/thesisenv/bin/python /home/user/tools/thesis/build_thesis.py
"""

from __future__ import annotations

import collections
import json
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
from docx.shared import Cm, Pt, RGBColor

HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path(__file__).resolve().parents[2]
if not (REPO / "docs").is_dir():                     # running from the sandbox tool folder
    REPO = pathlib.Path("/home/user/Hiera_Sync")
CONTENT = HERE / "thesis_content.md"
VARS = HERE / "thesis_vars.py"
FIGDIR = REPO / "docs" / "thesis" / "figures"
PAPERFIG = REPO / "docs" / "figures"
OUT = pathlib.Path(os.environ.get("THESIS_OUT") or
                    (REPO / "docs" / "thesis" / "HieraSync_Project_Report.docx"))

SERIF = "Times New Roman"
MONO = "Consolas"
INK = RGBColor(0, 0, 0)
TODO_INK = RGBColor(0x7A, 0x54, 0x00)
TODO_EDGE = RGBColor(0x8A, 0x6D, 0x0B)
USABLE_CM = 21.0 - 3.5 - 3.2  # 14.3 cm of text width on an A4 page with these margins

_BOOKMARK_ID = [1000]


def next_bookmark_id() -> int:
    _BOOKMARK_ID[0] += 1
    return _BOOKMARK_ID[0]


# ------------------------------------------------------------------ run helpers
def _set_font(run, size=12, bold=False, italic=False, name=SERIF, colour=INK):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = colour
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def _spacing(par, line=1.5, before=0, after=0):
    pf = par.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)


def _shade(par, fill, dashed_border=False, colour="8A6D0B"):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)
    if dashed_border:
        borders = OxmlElement("w:pBdr")
        for side in ("top", "left", "bottom", "right"):
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:val"), "dashed")
            el.set(qn("w:sz"), "8")
            el.set(qn("w:space"), "6")
            el.set(qn("w:color"), colour)
            borders.append(el)
        ppr.append(borders)


def _outline(par, level):
    ppr = par._p.get_or_add_pPr()
    el = OxmlElement("w:outlineLvl")
    el.set(qn("w:val"), str(level))
    ppr.append(el)


def bookmark(par, name):
    """Wrap a paragraph in a named bookmark so a PAGEREF can point at its page."""
    if not name:
        return
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(next_bookmark_id()))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), start.get(qn("w:id")))
    par._p.insert(0, start)
    par._p.append(end)


def field(par, instr, size=12, bold=False, name=SERIF, placeholder="\u2014"):
    """A real Word field (PAGEREF, PAGE ...) that updates in place."""
    def new_run():
        r = par.add_run()
        _set_font(r, size, bold, name=name)
        return r

    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    new_run()._r.append(begin)
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = f" {instr} "
    new_run()._r.append(instr_el)
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    new_run()._r.append(sep)
    new_run().text = placeholder
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    new_run()._r.append(end)


def update_fields_on_open(doc):
    """Ask Word to refresh the PAGEREF fields when the file is opened."""
    st = doc.settings.element
    if st.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        st.insert(0, el)


INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def write_text(par, text, size=12, bold=False, italic=False, colour=INK, name=SERIF):
    """Bold / italic / code spans, and hard breaks inside a paragraph."""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            body, b, i = part[2:-2], True, italic
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            body, b, i = part[1:-1], bold, italic
            name = MONO
            size = size - 0.5
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            body, b, i = part[1:-1], bold, True
        else:
            body, b, i = part, bold, italic
        pieces = body.split("\n")
        for k, seg in enumerate(pieces):
            run = par.add_run(seg)
            _set_font(run, size, b, i, name=name, colour=colour)
            if k < len(pieces) - 1:
                run.add_break()
    return par


# ------------------------------------------------------------------- page setup
def setup(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(3.2)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.footer_distance = Cm(1.25)


def page_folio(par, roman=False, font=SERIF, size=12):
    run = par.add_run()
    _set_font(run, size, name=font)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE \\* roman" if roman else "PAGE \\* arabic")
    inner = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    rf.set(qn("w:ascii"), font)
    rf.set(qn("w:hAnsi"), font)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rpr.append(rf)
    rpr.append(sz)
    inner.append(rpr)
    t = OxmlElement("w:t")
    t.text = "1"
    inner.append(t)
    fld.append(inner)
    par._p.append(fld)


def set_pgnum(section, fmt, start=None):
    sectpr = section._sectPr
    pg = sectpr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectpr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    if start is None:
        pg.attrib.pop(qn("w:start"), None)
    else:
        pg.set(qn("w:start"), str(start))


def footer_for(section, roman=False, font=SERIF, size=12, blank_first=False):
    section.footer.is_linked_to_previous = False
    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, line=1.0)
    for r in list(par.runs):
        r._element.getparent().remove(r._element)
    page_folio(par, roman=roman, font=font, size=size)
    if blank_first:
        section.different_first_page_header_footer = True
        fpar = section.first_page_footer.paragraphs[0]
        for r in list(fpar.runs):
            r._element.getparent().remove(r._element)


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = SERIF
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SERIF)
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.line_spacing = 1.5
    for s in doc.sections:
        setup(s)
    return doc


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


def bname(kind, number):
    return f"bm_{kind}_{number}".replace(".", "_") if number else ""


# ---------------------------------------------------------------------- builder
class Builder:
    """Emits formatted blocks. In dry mode the document is thrown away and only
    the tables of contents, figure and table lists are collected."""

    def __init__(self, doc, V, dry=False):
        self.doc = doc
        self.V = V
        self.dry = dry
        self.figure_rows = []
        self.table_rows = []
        self.toc = []          # (level, number, title, bookmark name)
        self.src_count = 0

    # -- primitives ---------------------------------------------------------
    def para(self, text, size=12, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.5,
             before=0, after=0, bold=False, italic=False, mark=None):
        p = self.doc.add_paragraph()
        p.alignment = align
        _spacing(p, line, before, after)
        if indent:
            p.paragraph_format.first_line_indent = Cm(1.27)
        write_text(p, text, size=size, bold=bold, italic=italic)
        if mark:
            bookmark(p, mark)
        return p

    def heading(self, number, title, size=14, before=14, after=6, level=1, mark=None):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _spacing(p, 1.5, before, after)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(1.7), WD_TAB_ALIGNMENT.LEFT)
        write_text(p, f"{number}\t{title}" if number else title, size=size, bold=True)
        for run in p.runs:
            run.font.all_caps = True
        _outline(p, min(level - 1, 8))
        p.paragraph_format.keep_with_next = True
        name = mark or (bname("s", number) if number else "")
        bookmark(p, name)
        if number:
            self.toc.append((level, number, title, name))
        return p

    def bullets(self, items, numbered=False, size=12, indent_cm=1.0, lead=""):
        if lead:
            self.para(lead, indent=False, bold=True, after=0)
        for idx, it in enumerate(items):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _spacing(p, 1.5)
            p.paragraph_format.left_indent = Cm(indent_cm + 0.63)
            p.paragraph_format.first_line_indent = Cm(-0.63)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(indent_cm + 0.63), WD_TAB_ALIGNMENT.LEFT)
            marker = f"{idx + 1}." if numbered else "\u2022"
            run = p.add_run(marker + "\t")
            _set_font(run, size)
            write_text(p, it, size=size)

    def code(self, lines, caption=""):
        if caption:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.15, 6, 2)
            write_text(p, caption, size=10, bold=True)
            p.paragraph_format.keep_with_next = True
        for ln in lines:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _spacing(p, 1.0)
            p.paragraph_format.left_indent = Cm(0.4)
            p.paragraph_format.right_indent = Cm(0.2)
            _shade(p, "F5F5F5")
            run = p.add_run(ln.rstrip() if ln.strip() else " ")
            _set_font(run, 9.5, name=MONO)
        self.doc.add_paragraph()

    def figure(self, path, number, caption, width_cm=14.0):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.0, 6, 0)
        img = figure_image(path)
        if img:
            p.add_run().add_picture(str(img), width=Cm(min(float(width_cm), USABLE_CM)))
        else:
            _shade(p, "F2F2F2", dashed_border=True)
            write_text(p, "[ paste the picture for this figure here, then delete this box ]"
                       if not path else f"[ paste {path} here, then delete this box ]",
                       size=11, bold=True, colour=TODO_EDGE)
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(cap, 1.15, 4, 10)
        write_text(cap, f"Fig. - {number}: {caption}", size=10, bold=True)
        name = bname("f", number)
        bookmark(cap, name)
        self.figure_rows.append((number, caption, name))
        return cap

    def table(self, title, header, rows, widths=None, size=None):
        name = ""
        if title:
            cap = self.doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(cap, 1.15, 6, 3)
            write_text(cap, title, size=10, bold=True)
            cap.paragraph_format.keep_with_next = True
            m = re.match(r"Table\s*[-\u2013]?\s*([\d.]+)", title)
            number = m.group(1) if m else ""
            label = re.sub(r"^Table\s*[-\u2013]?\s*[\d.]+\s*[:\u2013-]?\s*", "", title)
            name = bname("t", number)
            bookmark(cap, name)
            self.table_rows.append((number, label or title, name))
        ncols = len(header)
        size = size or (10 if ncols >= 4 else 11)
        tbl = self.doc.add_table(rows=len(rows) + 1, cols=ncols)
        tbl.style = "Table Grid"
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        body = [header, *[r for r in rows]]
        body = [r + [""] * (ncols - len(r)) for r in body]
        if widths is None:
            weights = []
            for c in range(ncols):
                longest = max(len(str(r[c])) for r in body)
                weights.append(max(6.0, min(longest + 1, 46.0)))
            total = sum(weights)
            widths = [round(USABLE_CM * w / total, 2) for w in weights]
        for r, row in enumerate(body):
            for c in range(ncols):
                par = tbl.cell(r, c).paragraphs[0]
                _spacing(par, 1.15 if r else 1.0)
                write_text(par, str(row[c]), size=size, bold=(r == 0))
                if r == 0:
                    _shade(par, "F2F2F2")
        for c, w in enumerate(widths):
            for r in range(len(body)):
                tbl.cell(r, c).width = Cm(w)
        self.doc.add_paragraph()
        return tbl

    def todo(self, text, label="PLACE HERE"):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _spacing(p, 1.3, 6, 8)
        _shade(p, "FFF6DA", dashed_border=True)
        write_text(p, f"[ {label} ]  {text}", size=10.5, bold=True, colour=TODO_INK)

    def note(self, text):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _spacing(p, 1.15, 4, 6)
        _shade(p, "EDF3FB")
        write_text(p, text, size=10, italic=True, colour=RGBColor(0x22, 0x40, 0x66))

    def source_extract(self, path, spec, span, note):
        """Pull a real excerpt out of the repository, unedited."""
        f = REPO / path
        if not f.exists():
            self.todo(f"backend file {path} not found; the extract was skipped.", "SOURCE")
            return
        lines = f.read_text().splitlines()
        start = end = None
        if re.match(r"^\d+$", spec):
            start = int(spec) - 1
            end = len(lines)
        else:
            clean = re.sub(r"^(?:export\s+)?(?:def|function|const|let)\s+", "", spec).strip()
            pat = re.compile(rf"^(\s*)(?:export\s+)?(?:def|function|const|let)\s+{re.escape(clean)}\b")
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
        if start is None:
            self.todo(f"could not find “{spec}” in {path}.", "SOURCE")
            return
        end = end or (start + 40)
        head_end = end + 1
        omitted = ""
        maxlines = 0
        if "+" in span:                      # "34+16" keeps a head and a tail
            head, tail = (int(x) for x in span.split("+"))
            maxlines = head + tail
            if (end - start + 1) > maxlines:
                body = lines[start:start + head] + lines[end - tail + 1:end + 1]
                omitted = f"{end - start + 1 - maxlines} lines in the middle left out"
                head_end = start + head
            else:
                body = lines[start:end + 1]
        else:
            maxlines = int(span)
            if (end - start + 1) > maxlines:
                body = lines[start:start + maxlines]
                omitted = f"{end - start + 1 - maxlines} lines at the end left out"
                head_end = start + maxlines
            else:
                body = lines[start:end + 1]
        rng = f"{start + 1}\u2013{head_end + 1}"
        caption = f"{path}, lines {rng}"
        if omitted:
            caption += f" ({omitted})"
        if note:
            caption = f"{note}. {caption}"
        self.src_count += 1
        self.code(body, caption=f"Code {self.src_count}. {caption}")


# --------------------------------------------------------------- front matter
def cover(doc, V, b):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(p, 1.0, 0, 6)
    logo = FIGDIR / "college-logo.png"
    if logo.exists():
        p.add_run().add_picture(str(logo), width=Cm(4.0))
    else:
        _shade(p, "F2F2F2", dashed_border=True)
        write_text(p, f"[ LOGO — paste the institute emblem here, {V['logo_px']} ]",
                   size=10.5, bold=True, colour=TODO_INK)

    for text, size, bold, italic, before, after in (
        ("PROJECT REPORT", 15, False, False, 16, 0),
        ("On", 15, False, False, 0, 0),
        (V["project_title"], 20, True, False, 12, 6),
        (V["tagline"], 12, False, True, 0, 14),
        ("Submitted By", 14, False, True, 8, 6),
    ):
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, before, after)
        write_text(par, text, size=size, bold=bold, italic=italic)
    for name in V["students_list"]:
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15)
        write_text(par, name, size=14, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15, 12, 0)
    write_text(par, f"Group No. {V['group_no']}", size=13, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15, 10, 0)
    write_text(par, V["fulfilment"], size=14, italic=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15, 12, 2)
    write_text(par, "Guided By,", size=14, italic=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15)
    write_text(par, V["guide"], size=14, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15, 14, 0)
    write_text(par, V["department_line"], size=14, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15)
    write_text(par, "S. B. JAIN INSTITUTE OF TECHNOLOGY, MANAGEMENT & RESEARCH,\nNAGPUR",
               size=16, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15)
    write_text(par, "(An Autonomous Institute, Affiliated to RTMNU, Nagpur)", size=11, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15, 10, 0)
    write_text(par, V["session"], size=14, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.15, 2, 0)
    write_text(par, f"© S.B.J.I.T.M.R Nagpur {V['year']}", size=10, bold=True)


def signature_grid(doc, V):
    """The five signatures of the certificate page, in two borderless columns."""
    rows = [
        ("", "External Examiner", "", "Name of Guide"),
        ("", "", "", V["guide"]),
        ("", "(Signature)", "", "(Assistant Professor)"),
        ("", "Project Coordinator", "", "Head of Department"),
        ("", V["coordinator"], "", V["hod"]),
        ("", "(Assistant Professor)", "", ""),
        ("", "Principal", "", f"Date: {V['date_line']}"),
        ("", V["principal"], "", ""),
    ]
    tbl = doc.add_table(rows=len(rows), cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            par = tbl.cell(r, c).paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.15, 8 if c % 2 else 16, 0)
            emphasise = c % 2 and text and not text.startswith(("(", "Date"))
            write_text(par, text, size=13 if emphasise else 11, bold=bool(emphasise))
    for c, w in enumerate((1.4, 5.7, 1.4, 5.7)):
        for r in range(len(rows)):
            tbl.cell(r, c).width = Cm(w)
    return tbl


def front_matter(b, V, anchors):
    doc = b.doc
    def head(text, size=16, mark=None, after=12, align=WD_ALIGN_PARAGRAPH.CENTER):
        par = doc.add_paragraph()
        par.alignment = align
        _spacing(par, 1.2, 0, after)
        write_text(par, text, size=size, bold=True)
        _outline(par, 0)
        bookmark(par, mark or "")
        return par

    # ---- vision / mission / PEO page -------------------------------------
    head("S. B. JAIN INSTITUTE OF TECHNOLOGY, MANAGEMENT & RESEARCH, NAGPUR", 14, after=2)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.2, 0, 12)
    write_text(par, "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n"
                    "(ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)", size=13, bold=True)
    groups = [
        ("Institute Vision:", [V["institute_vision"]]),
        ("Institute Mission:", V["institute_mission"]),
        ("Department Vision:", [V["department_vision"]]),
        ("Department Mission:", V["department_mission"]),
        ("Program Educational Objectives (PEOs):", V["peos"]),
    ]
    for label, items in groups:
        par = doc.add_paragraph()
        _spacing(par, 1.5, 8, 0)
        write_text(par, label, size=12, bold=True)
        b.bullets(items, indent_cm=0.6)
    b.note("These statements are copied word for word from the institute website (sbjit.edu.in, Department "
           "of Emerging Technologies). Do not rephrase them; the reviewers compare this page with the site.")
    doc.add_page_break()

    # ---- certificate ------------------------------------------------------
    head("S. B. JAIN INSTITUTE OF TECHNOLOGY, MANAGEMENT & RESEARCH, NAGPUR", 15, after=2)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.2, 0, 2)
    write_text(par, "(An Autonomous Institute, Affiliated to RTMNU, Nagpur)", size=11)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.2, 0, 2)
    write_text(par, "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", size=13, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.2, 0, 2)
    write_text(par, "(ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)", size=13, bold=True)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.2, 0, 8)
    write_text(par, V["session"], size=11, bold=True)
    head("CERTIFICATE", 20, mark=anchors["certificate"], after=12)
    b.para(f"This is to certify that the project report entitled “{V['project_title']}” submitted "
           f"by {V['students_inline']} of {V['semester']}, Batch {V['batch']}, has been accepted under the "
           f"guidance of {V['guide']}. The work reported here is original project work carried out in the "
           f"Department of Computer Science and Engineering (Artificial Intelligence and Machine Learning) of "
           f"S. B. Jain Institute of Technology, Management & Research, Nagpur, an Autonomous Institute "
           f"Affiliated to RTMNU, Nagpur, in partial fulfilment of {V['course']} for the award of the degree "
           f"of Bachelor of Technology in Computer Science and Engineering.")
    for extra in V.get("certificate_extra", []):
        b.para(extra)
    b.todo("Paste the scanned, signed and stamped certificate on this page or on its reverse, then delete "
           "this box. The signed original goes in the office copy.", "CERTIFICATE")
    doc.add_paragraph()
    signature_grid(doc, V)
    doc.add_page_break()

    # ---- declaration ------------------------------------------------------
    head("DECLARATION", 16, mark=anchors["declaration"])
    b.para(f"We hereby declare that the project report entitled “{V['project_title']}” submitted "
           f"herein is the record of work carried out by us in the Department of Computer Science and "
           f"Engineering (Artificial Intelligence and Machine Learning) of S. B. Jain Institute of Technology, "
           f"Management & Research, Nagpur, under the guidance of {V['guide']}. The work has not been "
           f"submitted earlier, in whole or in part, for the award of any degree or diploma at this or any "
           f"other institution or university.")
    doc.add_paragraph()
    for name in V["students_first_names"]:
        par = doc.add_paragraph()
        _spacing(par, 1.5)
        write_text(par, name, size=12, bold=True)
    par = doc.add_paragraph()
    _spacing(par, 1.5, 14, 0)
    write_text(par, f"Date:      {V['date_line']}", size=12, bold=True)
    par = doc.add_paragraph()
    _spacing(par, 1.5, 0, 0)
    write_text(par, "Place: Nagpur", size=12, bold=True)
    doc.add_page_break()

    # ---- acknowledgement --------------------------------------------------
    head("ACKNOWLEDGEMENT", 16, mark=anchors["acknowledgement"])
    for text in V["acknowledgement"]:
        b.para(text)
    doc.add_page_break()

    # ---- abstract ---------------------------------------------------------
    head("ABSTRACT", 16, mark=anchors["abstract"], after=10)
    for text in V["abstract"]:
        b.para(text)
    par = doc.add_paragraph()
    _spacing(par, 1.5, 8, 0)
    write_text(par, "Keywords/Index Terms— ", size=12, bold=True)
    write_text(par, V["keywords"], size=12, italic=True)
    doc.add_page_break()


# ------------------------------------------------------------------ index pages
def index_page(b, V, toc, anchors):
    doc = b.doc
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.5, 0, 10)
    write_text(par, "INDEX", size=18, bold=True)
    _outline(par, 0)
    bookmark(par, anchors["index"])

    def row(text, page_field=None, size=12, bold=True, indent=0.0, page_size=None):
        p = doc.add_paragraph()
        _spacing(p, 1.5, 4 if indent == 0 else 0, 0)
        if indent:
            p.paragraph_format.left_indent = Cm(indent)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(USABLE_CM - 0.6), WD_TAB_ALIGNMENT.RIGHT,
                                                  WD_TAB_LEADER.DOTS)
        write_text(p, text, size=size, bold=bold)
        p.add_run("\t")
        _set_font(p.runs[-1], size)
        if page_field:
            field(p, f"PAGEREF {page_field} \\h", size=page_size or size, bold=bold)
        else:
            run = p.add_run("\u2014")
            _set_font(run, page_size or size, bold)
        return p

    front = [("CERTIFICATE", anchors["certificate"]), ("DECLARATION", anchors["declaration"]),
             ("ACKNOWLEDGEMENT", anchors["acknowledgement"]), ("ABSTRACT", anchors["abstract"]),
             ("INDEX", anchors["index"]), ("LIST OF FIGURES", anchors["figures"]),
             ("LIST OF TABLE", anchors["tables"]), ("ABBREVIATION", anchors["abbreviations"]),
             ("LIST OF PUBLICATION / PARTICIPATION / COPYRIGHT", anchors["publications"])]
    for text, anchor in front:
        row(text, anchor, size=10)
    for level, number, title, mark in toc:
        if level == 1:
            row(f"CHAPTER {number}\t{title}", mark, size=12)
        elif level == 2:
            row(f"{number}\t{title}", mark, size=10, indent=1.1, page_size=10)
        else:
            row(f"{number}\t{title}", mark, size=10, indent=2.1, page_size=10, bold=False)
    row("REFERENCES", anchors["references"], size=12)
    for tag, title in V["appendix_titles"]:
        row(f"{tag}  {title}", anchors.get(tag) or None, size=12)
    doc.add_page_break()


def list_page(b, title, first_col, second_col, rows, anchors, mark):
    doc = b.doc
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.5, 0, 10)
    write_text(par, title, size=16, bold=True)
    _outline(par, 0)
    bookmark(par, mark)
    tbl = doc.add_table(rows=len(rows) + 1, cols=3)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = (2.6, 8.6, 2.5)
    for c, w in enumerate(widths):
        for r in range(len(rows) + 1):
            tbl.cell(r, c).width = Cm(w)
    for c, text in enumerate((first_col, second_col, "PAGE NO.")):
        p = tbl.cell(0, c).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.15)
        write_text(p, text, size=12, bold=True)
        _shade(p, "F2F2F2")
    if not rows:
        rows = [("—", "no figure in this draft yet", "")] if first_col.startswith("FIG") else [("—", "no table in this draft yet", "")]
    for i, (number, caption, bm) in enumerate(rows, start=1):
        for c, text in enumerate((number, caption)):
            p = tbl.cell(i, c).paragraphs[0]
            _spacing(p, 1.15)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c == 0 else WD_ALIGN_PARAGRAPH.LEFT
            write_text(p, text, size=11 if c else 12, bold=(c == 0))
        p = tbl.cell(i, 2).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(p, 1.15)
        if bm:
            field(p, f"PAGEREF {bm} \\h", size=11)
        else:
            write_text(p, "\u2014", size=11)
    doc.add_page_break()


def abbreviation_page(b, V, anchors):
    doc = b.doc
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.5, 0, 10)
    write_text(par, "ABBREVIATION", size=16, bold=True)
    _outline(par, 0)
    bookmark(par, anchors["abbreviations"])
    body = [["ABBREVIATION", "FULL FORM"], *V["abbreviations"]]
    tbl = doc.add_table(rows=len(body), cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for r, row in enumerate(body):
        for c, text in enumerate(row):
            par = tbl.cell(r, c).paragraphs[0]
            _spacing(par, 1.15)
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            write_text(par, text, size=11, bold=(r == 0))
            if r == 0:
                _shade(par, "F2F2F2")
            tbl.cell(r, c).width = Cm(4.6 if c == 0 else 9.6)
    doc.add_page_break()


def publication_page(b, V, anchors):
    doc = b.doc
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.5, 0, 10)
    write_text(par, "LIST OF PUBLICATION / PARTICIPATION / COPYRIGHT", size=16, bold=True)
    _outline(par, 0)
    bookmark(par, anchors["publications"])
    rows = V["publications"]
    header = ["S. NO.", "TITLE / EVENT", "TYPE", "STATUS", "PROOF"]
    tbl = doc.add_table(rows=len(rows) + 1, cols=5)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = (1.2, 6.2, 3.0, 2.4, 1.5)
    body = [header, *[r + [""] * (5 - len(r)) for r in rows]]
    for r, row in enumerate(body):
        for c, text in enumerate(row):
            par = tbl.cell(r, c).paragraphs[0]
            _spacing(par, 1.15)
            write_text(par, str(text), size=9.5 if r else 10.5, bold=(r == 0))
            if r == 0:
                _shade(par, "F2F2F2")
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER if c in (0, 3, 4) else WD_ALIGN_PARAGRAPH.LEFT
    for c, w in enumerate(widths):
        for r in range(len(body)):
            tbl.cell(r, c).width = Cm(w)
    doc.add_paragraph()
    b.todo("Replace these rows with what actually exists and delete the rows that do not. The reviewers "
           "check Appendix II, III and IV against this list, so an entry here with no paper behind it is a "
           "problem, not a boast.", "EDIT THIS PAGE")
    doc.add_page_break()


# ------------------------------------------------------------------ content read
FIG_RE = re.compile(r"^\[\[FIGURE\s*(.*?)\s*\]\]\s*$")
SRC_RE = re.compile(r"^\[\[SRCFILE\s*(.*?)\s*\]\]\s*$")
BLOCK_START = re.compile(r"^(#CH|#\s*CH)\s*(\d+)\s+(.*)$")
STOPPERS = ("#CH", "[[", "- ", "###", "##", "####")


def is_marker(line):
    s = line.strip()
    if not s:
        return True
    if s.startswith("[[") or s.startswith("#"):
        return True
    if s.startswith("- ") or re.match(r"^\d+\.\s", s):
        return True
    return False


def render(b, lines):
    i, n = 0, len(lines)
    while i < n:
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        m = BLOCK_START.match(line)
        if m:
            no, title = m.group(2), m.group(3).strip().upper()
            doc = b.doc
            doc.add_page_break()
            for _ in range(6):
                par = doc.add_paragraph()
                _spacing(par, 1.5)
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.2)
            write_text(par, f"CHAPTER NO. {no}", size=28, bold=True)
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.2, 10, 0)
            write_text(par, title, size=26, bold=True)
            doc.add_page_break()
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.2, 12, 0)
            write_text(par, f"CHAPTER {no}", size=16, bold=True)
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _spacing(par, 1.2, 0, 18)
            write_text(par, title, size=16, bold=True)
            _outline(par, 0)
            mark = bname("c", no)
            bookmark(par, mark)
            b.toc.append((1, no, title, mark))
            i += 1
            continue

        fm = FIG_RE.match(line)
        if fm:
            parts = [p.strip() for p in fm.group(1).split("|")]
            while len(parts) < 3:
                parts.append("")
            b.figure(parts[0], parts[1], parts[2], float(parts[3]) if len(parts) > 3 and parts[3] else 14.0)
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
                    cur = cur[:-2].rstrip()
                    closed = True
                block.append(cur)
                i += 1
            while i < n and lines[i].strip() in ("]]", "[[/TABLE]]"):
                i += 1
            title_and_head = block[0]
            cells = [c.strip() for c in title_and_head.split("|")]
            title = cells[0] if cells and not cells[0].startswith("-") else ""
            if title.lower().startswith("table]") or title == "table":
                title = ""
            header = [c for c in cells[1:] if c]
            if not header:                     # [[TABLE]] block form: header on the next line
                header = [c.strip() for c in block[1].split("|")] if len(block) > 1 else []
                data = block[2:]
            else:
                data = block[1:]
            rows = [[c.strip() for c in r.split("|")] for r in data]
            rows = [r for r in rows if not set("".join(r)) <= set("-: ")]
            if header:
                b.table(title if title.lower().startswith("table") else "", header, rows)
            continue

        marker = re.match(r"^\[\[([A-Z][A-Z0-9 .\-/]*?)\]\]?\s*(.*)$", line)
        if marker and marker.group(1).strip().split()[0] in ("TODO", "SCREENSHOT", "PASTE", "SIGN", "DATE"):
            label = marker.group(1).strip()
            txt = marker.group(2).strip()
            i += 1
            while i < n and lines[i].strip() and not is_marker(lines[i]):
                txt += " " + lines[i].strip()
                i += 1
            extra = re.match(r"^([^|\]]{1,26})\|\|(.*)$", txt)
            if extra:
                label = f"{label} {extra.group(1).strip()}"
                txt = extra.group(2).strip()
            num = re.match(r"^[A-Z]+ ([\d.]+)$", label)
            if num:
                caption = re.search(r"Fig\. - [\d.]+:\s*(.+?)\.\s*$", txt)
                b.figure("", num.group(1),
                         caption.group(1) if caption else txt[:70], 0.1)
                b.todo("Take this shot as soon as the system is running; docs/thesis/prompt.txt holds the "
                       "settings for the whole set. Paste it over the box above, keep the caption with it, "
                       "and delete both boxes. " + txt, label)
            else:
                b.todo(txt, label)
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
            b.para(line[4:].strip(), indent=False, bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT,
                   before=4, after=1)
            i += 1
            continue

        if line.startswith("###"):
            m2 = re.match(r"^###\s*(\d+(?:\.\d+)*)?\s*(.*)$", line)
            b.heading(m2.group(1) or "", m2.group(2).strip(), size=12, before=10, after=4, level=3)
            i += 1
            continue

        if line.startswith("##"):
            m2 = re.match(r"^##\s*(\d+(?:\.\d+)*)?\s*(.*)$", line)
            b.heading(m2.group(1) or "", m2.group(2).strip(), size=14, level=2)
            i += 1
            continue

        if line.startswith("- ") or re.match(r"^\d+\.\s", line):
            numbered = bool(re.match(r"^\d+\.\s", line))
            pattern = re.compile(r"^\d+\.\s") if numbered else None
            items = []
            while i < n:
                cur = lines[i].strip()
                if not cur:
                    break
                if numbered:
                    if not pattern.match(cur):
                        break
                    items.append(pattern.sub("", cur))
                else:
                    if not cur.startswith("- "):
                        break
                    items.append(cur[2:])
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
        # a short line that introduces a list or names a tool reads as a head
        if len(buf) == 1 and (text.endswith(":") or re.match(r"^Algorithm \d+:", text)
                             or re.match(r"^Procedure for", text)) and len(text) < 80:
            b.para(text, indent=False, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=2)
        else:
            b.para(text)


# ------------------------------------------------------------------- tail pages
def references(b, V, anchors):
    doc = b.doc
    doc.add_page_break()
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _spacing(par, 1.5, 0, 8)
    write_text(par, "REFERENCES", size=14, bold=True)
    _outline(par, 0)
    bookmark(par, anchors["references"])
    for group, entries in V["references"].items():
        p = doc.add_paragraph()
        _spacing(p, 1.5, 8, 2)
        write_text(p, group + ":", size=14, bold=True)
        p.paragraph_format.keep_with_next = True
        for idx, text in enumerate(entries, start=1):
            p = doc.add_paragraph()
            _spacing(p, 1.5)
            p.paragraph_format.left_indent = Cm(1.2)
            p.paragraph_format.first_line_indent = Cm(-1.2)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            write_text(p, (f"[{idx}] {text}" if group == "Papers" else f"{idx}. {text}"), size=12)
    b.note("Every entry here was consulted while writing the report; the ones marked in the text carry the "
           "figure quoted from them. Trim anything the team did not actually read before binding the copy.")


def appendices(b, V, anchors):
    doc = b.doc
    for tag, title in V["appendix_titles"]:
        doc.add_page_break()
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.2, 30, 4)
        write_text(par, tag, size=28, bold=True)
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.2, 0, 16)
        write_text(par, title, size=20, bold=True)
        _outline(par, 0)
        bookmark(par, anchors.get(tag, ""))
        for text in V["appendix_notes"].get(tag, []):
            b.para(text)
        if tag == "APPENDIX VI":
            for task, what in V["user_manual"]:
                p = doc.add_paragraph()
                _spacing(p, 1.5, 6, 0)
                write_text(p, task, size=12, bold=True)
                p.paragraph_format.keep_with_next = True
                b.para(what)
                b.todo("Screenshot of the screen described above: full browser window, address bar visible, "
                       "the same zoom on every figure.", "SCREENSHOT")
        else:
            for item in V["appendix_slots"].get(tag, []):
                b.todo(item, "PASTE SCAN HERE")


def checklist(b, V, todo_marks):
    doc = b.doc
    doc.add_page_break()
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _spacing(par, 1.2, 6, 10)
    write_text(par, "FILL-IN CHECKLIST — DELETE THIS PAGE BEFORE BINDING", size=14, bold=True)
    counted = collections.Counter(todo_marks)
    for (line, times) in counted.items():
        if times > 1:
            line = f"{line}   × {times} places"
        p = doc.add_paragraph()
        _spacing(p, 1.3)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        _set_font(p.add_run("\u25a1  "), 11)
        write_text(p, line, size=10.5)
    b.para("The boxes with a yellow border in the body are the same items in place. Search the document for "
           "[ to find them, fix the page, and delete the box.", indent=False, size=11)


# ------------------------------------------------------------------- variables
def load_vars():
    ns = {"__builtins__": {}}
    exec(compile(VARS.read_text(), str(VARS), "exec"), ns)
    V = ns["V"]
    V.setdefault("batch", "2023-2027")
    V.setdefault("publications", [])
    V.setdefault("appendix_titles", [])
    return V


def main():
    if not CONTENT.exists():
        sys.exit(f"missing {CONTENT}")
    V = load_vars()
    lines = CONTENT.read_text().splitlines()

    anchors = {
        "certificate": "bm_front_cert", "declaration": "bm_front_dec",
        "acknowledgement": "bm_front_ack", "abstract": "bm_front_abs",
        "index": "bm_front_idx", "figures": "bm_front_figs", "tables": "bm_front_tabs",
        "abbreviations": "bm_front_abb", "publications": "bm_front_pub",
        "references": "bm_ref",
    }
    for tag, _ in V["appendix_titles"]:
        anchors[tag] = "bm_" + tag.lower().replace(" ", "_")

    def by_number(rows):
        def key(r):
            parts = re.split(r"[.]", str(r[0]))
            return tuple(int(x) if x.isdigit() else 0 for x in parts) + (str(r[0]),)
        try:
            return sorted(rows, key=key)
        except Exception:
            return rows

    # pass 1: collect the contents, the figure list and the table list
    scratch = Builder(new_doc(), V, dry=True)
    render(scratch, lines)

    # pass 2: the real document
    doc = new_doc()
    s1 = doc.sections[0]
    footer_for(s1, roman=True, font="Tahoma", size=12, blank_first=True)
    set_pgnum(s1, "lowerRoman", start=2)

    b = Builder(doc, V)
    cover(doc, V, b)
    doc.add_page_break()
    front_matter(b, V, anchors)
    index_page(b, V, scratch.toc, anchors)
    list_page(b, "LIST OF FIGURES", "FIG NO.", "TITLE OF FIGURE", by_number(scratch.figure_rows),
              anchors, anchors["figures"])
    list_page(b, "LIST OF TABLES", "TABLE NO.", "TABLE NAME", by_number(scratch.table_rows), anchors,
              anchors["tables"])
    abbreviation_page(b, V, anchors)
    publication_page(b, V, anchors)

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup(s2)
    footer_for(s2, roman=False, font=SERIF, size=12)
    set_pgnum(s2, "decimal", start=1)
    s2.header.is_linked_to_previous = False

    render(b, lines)
    references(b, V, anchors)
    appendices(b, V, anchors)

    marks = []
    for para in doc.paragraphs:
        txt = para.text
        if txt.startswith("[ ") and "]  " in txt:
            label, rest = txt[2:].split("]  ", 1)
            marks.append(f"{label}: {rest}")
    if marks:
        checklist(b, V, marks)

    update_fields_on_open(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    paras = len(doc.paragraphs)
    words = sum(len(p.text.split()) for p in doc.paragraphs)
    imgs = len(doc.inline_shapes)
    print(f"saved {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"paragraphs {paras} | words {words:,} | tables {len(doc.tables)} | images {imgs}")
    print(f"figures listed {len(b.figure_rows)} | tables listed {len(b.table_rows)} | "
          f"index rows {len(b.toc)} | code extracts {b.src_count} | fill-in boxes {len(marks)}")
    (HERE / "fillin.txt").write_text("\n".join(marks) or "none")
    (HERE / "contents.json").write_text(json.dumps(
        {"toc": b.toc, "figures": b.figure_rows, "tables": b.table_rows}, indent=2))


if __name__ == "__main__":
    main()
