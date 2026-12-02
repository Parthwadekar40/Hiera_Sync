#!/usr/bin/env python
"""Pin the report to the approved page numbers, and print those numbers as text.

The approved report (Campus Connect) puts every numbered section on a page whose
number its own index names. Word is told the same thing from the other end: each
chapter and each section that starts a page in that index starts a Word section
here whose page number is restarted at the number the index prints. The folio is
the same upper-case roman the approved report prints, so the page under a reader's
eyes and the page in the INDEX are the same number by construction.

The INDEX and the two lists then print plain digits, taken from the same table, so
nothing has to be selected and refreshed. A running height model of what has been
emitted gives the number for the entries that share a page (1.4 and 1.5 are on the
same sheet there), which a restart cannot decide on its own.

    /tmp/venv/bin/python apply_campus_format2.py
"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
T = HERE / "build_campus.py"
s = T.read_text()
done, missed = [], []


def sub(old, new, tag):
    global s
    if old in s:
        s = s.replace(old, new, 1)
        done.append(tag)
    else:
        missed.append(tag)


# --------------------------------------------------------------------- 1. the pins
PIN_BLOCK = '''
# The approved index, page for page. A number here is a page the document is made
# to start on; entries that share a sheet there share a page here and take their
# number from the height model instead.
PIN = {
    "CERT": 1, "DEC": 2, "ACK": 3, "ABS": 4, "IDX": 5, "FIGS": 7, "TABS": 8,
    "ABB": 9, "PUB": 10,
    "CH1": 12, "1.1": 13, "1.2": 14, "1.3": 15, "1.4": 16, "1.6": 17,
    "CH2": 18, "2.1": 19, "2.2": 20, "2.3": 21, "2.5": 22,
    "CH3": 23, "3.1": 24, "3.3": 25, "3.4": 26, "3.5": 27, "3.6": 28, "3.7": 30,
    "3.8": 31, "3.9": 32,
    "CH4": 34, "4.1": 35, "4.3": 36,
    "CH5": 38, "5.1": 39, "5.1.3": 40, "5.2": 41, "5.3": 43, "5.4": 44, "5.5": 45,
    "CH6": 47, "6.1": 48, "6.3": 55, "6.4": 57,
    "CH7": 58, "7.1": 59, "7.3": 60,
    "CH8": 61, "8.1": 62, "REF": 63, "APP": 64,
}
BODY_PT = PAGE_H - M_TOP - M_BOT           # 670 pt of text a page carries
LINE_PT = 19.0                             # one 11 pt line at the sample's spacing
WORDS_LINE = 14.5                          # words a justified line takes at 442 pt


'''
sub("\ndef cm(pt):", "\n" + PIN_BLOCK + "\ndef cm(pt):", "PIN table")

sub('''    def para(self, text, size=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             line=1.5, before=0, after=7, left=14.6, first=33.1, mark=None, name=TNR):''',
    '''    def _tall(self, pts, mark=None):
        """Charge a height to the page, and note where the marked thing began."""
        if mark:
            self.page_of.setdefault(mark, self.page + int(self.pt_used // BODY_PT))
        self.pt_used += pts
        if self.pt_used > BODY_PT:
            self.page_of.setdefault("over", 0)
            self.page_of["over"] += 1

    def pin(self, key):
        """Start a page whose printed number is the one the approved index gives."""
        page = PIN.get(str(key))
        if page is None:
            self.doc.add_page_break()
            return False
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        setup(sec)
        folio(sec, "upperRoman", page)
        self.page = page
        self.pt_used = 0.0
        return True

    def para(self, text, size=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             line=1.5, before=0, after=7, left=21.0, first=33.1, mark=None, name=TNR):''',
    "para indent 21 + pin/_tall helpers")

# bookkeeping in each emitter -------------------------------------------------
sub('''        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        return p''',
    '''        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        self._tall(max(1, -(-len(text.split()) // int(WORDS_LINE))) * LINE_PT * line
                    + before + after, mark)
        return p''', "para height")

sub('''        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        return p

    def heading''',
    '''        write_text(p, text, size=size, bold=bold, italic=italic, name=name)
        if mark:
            bookmark(p, mark)
        self._tall(size * 1.72 + before + after, mark)
        return p

    def heading''', "centred height")

sub('''        p.paragraph_format.left_indent = cm(14.6)
            p.paragraph_format.tab_stops.add_tab_stop(cm(29.4 + 14.6), WD_TAB_ALIGNMENT.LEFT)''',
    '''        p.paragraph_format.left_indent = cm(21.0)
            p.paragraph_format.tab_stops.add_tab_stop(cm(29.4 + 21.0), WD_TAB_ALIGNMENT.LEFT)''',
    "heading indent")
sub('''            if number:
                run = p.add_run(f"{number}\\t")
                _font(run, 11, True, name=SANS)
            write_text(p, title.upper(), size=11, bold=True)''',
    '''            if number:
                run = p.add_run(f"{number}\\t")
                _font(run, 12, True, name=SANS)
            write_text(p, title.upper(), size=12, bold=True)''', "n.n head 12 pt")
sub('''            if number:
                run = p.add_run(f"{number}\\t")
                _font(run, 12, True, name=SANS)
            write_text(p, title.upper(), size=12, bold=True)''',
    '''            if number:
                run = p.add_run(f"{number}\\t")
                _font(run, 11, True, name=SANS)
            write_text(p, title.upper(), size=11, bold=True)''', "n.n.n head 11 pt")
sub('''        name = mark or (bkey("s", number) if number else "")
        bookmark(p, name)''',
    '''        name = mark or (bkey("s", number) if number else "")
        bookmark(p, name)
        self._tall(13.0 if level == 2 else 11.0, name)''', "heading height")

sub('''            run = p.add_run(mark + "\\t")
            _font(run, 11, name=SANS)
            write_text(p, it, size=12)''',
    '''            run = p.add_run(mark + "\\t")
            _font(run, 11, name=SANS)
            write_text(p, it, size=12)
            self._tall(max(1, -(-len(it.split()) // 13)) * 19.0 + 7)''', "bullets height")

sub('''            run = p.add_run(ln.rstrip() if ln.strip() else " ")
            _font(run, 11, name=TNR)''',
    '''            run = p.add_run(ln.rstrip() if ln.strip() else " ")
            _font(run, 11, name=TNR)
            self._tall(26.0)''', "code height")

sub('''        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(cap, 1.5, 3, 7)
        write_text(cap, f"Fig {number} {caption}", size=11, italic=False)
        name = bkey("f", number)
        bookmark(cap, name)''',
    '''        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(cap, 1.5, 3, 7)
        write_text(cap, f"Fig {number} {caption}", size=11, italic=False)
        name = bkey("f", number)
        bookmark(cap, name)
        self._tall(fig_height(path, float(width_pt)) + 6 + 19.0 + 7 + 19.0)''',
    "figure height")

sub('''        for c, w in enumerate(widths):
            for r in range(len(body)):
                tbl.cell(r, c).width = Emu(int(w * 12700))
        self.doc.add_paragraph()
        return tbl''',
    '''        for c, w in enumerate(widths):
            for r in range(len(body)):
                tbl.cell(r, c).width = Emu(int(w * 12700))
        pitch = []
        for row in body:
            ln = 1
            for c, cell in enumerate(row):
                chars = max(6.0, widths[c] / 5.0)
                ln = max(ln, -(-len(str(cell)) // int(chars)))
            pitch.append(ln)
        self._tall(sum(pitch) * 15.5 + 6.0 + 22.0 + 26.0, tname)
        self.doc.add_paragraph()
        return tbl''', "table height")

sub('''        write_text(p, f"[ {label} ]  {text}", size=10, bold=True)''',
    '''        write_text(p, f"[ {label} ]  {text}", size=10, bold=True)
        self._tall(46.0)''', "todo height")

sub('''    def __init__(self, doc, V, dry=False):''',
    '''    def __init__(self, doc, V, dry=False):
        self.page = 1
        self.pt_used = 0.0
        self.page_of = {}''', "builder state")

sub('''def figure_image(name):''',
    '''def fig_height(name, width_pt):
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


def figure_image(name):''', "fig_height helper")

# ------------------------------------------------------------------- 2. reflow
sub('''    lines = re.sub(r"^[ \\t]*<!--.*?-->[ \\t]*$", "", CONTENT.read_text(),
                   flags=re.M | re.S).splitlines()''',
    '''    lines = reflow(re.sub(r"^[ \\t]*<!--.*?-->[ \\t]*$", "", CONTENT.read_text(),
                        flags=re.M | re.S).splitlines())''', "reflow call")
sub("def render(b, lines, first_chapter_break=True):",
    '''def reflow(lines):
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
            if (nxt.startswith(("[[", "#", "- ", "|")) or re.match(r"^\\d+\\.\\s", nxt)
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


def render(b, lines, first_chapter_break=True):''', "reflow function")

# ---------------------------------------------------------------- 3. pin in render
sub('''            no, title = m.group(1), m.group(2).strip().upper()
            b.chapter = no
            doc = b.doc
            if not (no == "1" and not first_chapter_break):
                doc.add_page_break()''',
    '''            no, title = m.group(1), m.group(2).strip().upper()
            b.chapter = no
            doc = b.doc
            pinned = b.pin("CH" + no)
            if not pinned and not (no == "1" and not first_chapter_break):
                doc.add_page_break()''', "pin chapter divider")
sub('''        if line.startswith("###"):
            m2 = re.match(r"^###\\s*(\\d+(?:\\.\\d+)*)?\\s*(.*)$", line)
            b.heading(m2.group(1) or "", m2.group(2).strip(), level=3)''',
    '''        if line.startswith("###"):
            m2 = re.match(r"^###\\s*(\\d+(?:\\.\\d+)*)?\\s*(.*)$", line)
            if m2.group(1):
                b.pin(m2.group(1))
            b.heading(m2.group(1) or "", m2.group(2).strip(), level=3)''', "pin 5.1.3")
sub('''        if line.startswith("##"):
            m2 = re.match(r"^##\\s*(\\d+(?:\\.\\d+)*)?\\s*(.*)$", line)
            b.heading(m2.group(1) or "", m2.group(2).strip(), level=2)''',
    '''        if line.startswith("##"):
            m2 = re.match(r"^##\\s*(\\d+(?:\\.\\d+)*)?\\s*(.*)$", line)
            if m2.group(1):
                b.pin(m2.group(1))
            b.heading(m2.group(1) or "", m2.group(2).strip(), level=2)''', "pin sections")

# ------------------------------------------------------------- 4. typed-in numbers
sub('''    def row(text, page_field, arabic=False, indent=57.1, bold=True, extra_tab=None):''',
    '''    def row(text, page_field, arabic=False, indent=0, bold=True, extra_tab=None):''',
    "index row defaults")
sub('''    for level, number, title, mark in toc:
        if level == 1:
            row(f"CHAPTER {number}  {title}", mark, arabic=True, indent=25.9)
        elif level == 2:
            row(f"{number} {title}", mark, arabic=True, indent=57.8, bold=False)
        else:
            row(f"{number} {title}", mark, arabic=True, indent=79.2, bold=False)
    row("REFERENCES", anchors["references"], arabic=True, indent=25.9)
    for tag, title in V["appendix_titles"]:
        row(f"{tag}  {title}", None, extra_tab="\\u2014", indent=25.9)''',
    '''    # every number below is typed, not a field: what the index says is what the
    # page is made to carry, and a reader never has to select a page and refresh it
    def shown(mark):
        return str(b.page_of.get(mark, PIN.get(str(mark), "\\u2014")))
    for level, number, title, mark in toc:
        if level == 1:
            row(f"CHAPTER NO. {number}  {title}", mark, extra_tab=str(PIN["CH" + number]),
                indent=0)
        elif level == 2:
            row(f"{number} {title}", mark, extra_tab=shown(number, mark), indent=63.5)
        else:
            row(f"{number} {title}", mark, extra_tab=shown(number, mark), indent=76.1)
    row("REFERENCES", anchors["references"], extra_tab=str(PIN["REF"]), indent=63.5)
    for tag, title in V["appendix_titles"]:
        row(f"{tag}  {title}", None, extra_tab="\\u2014", indent=0)''',
    "index rows typed")
sub('''    for text, folio_text in FRONT:
        row(text, None, extra_tab=folio_text)''',
    '''    for text, folio_text in FRONT:
        row(text, None, extra_tab=folio_text, indent=63.5)''', "front rows indent")

sub('''        par = tbl.cell(i, 2).paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, 2, 2)
        if bm:
            field(par, f"PAGEREF {bm} \\\\h \\\\* ARABIC", size=9, placeholder="\\u2014")
        else:
            write_text(par, "\\u2014", size=9)''',
    '''        par = tbl.cell(i, 2).paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _spacing(par, 1.15, 2, 2)
        if bm:
            write_text(par, str(b.page_of.get(bm, "\\u2014")), size=9)
        else:
            write_text(par, "\\u2014", size=9)''', "lists typed")

# ------------------------------------------------------- 5. front matter and tail
sub('''    doc = new_doc()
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
    index_page(b, V, scratch.toc, anchors, pages=scratch.page_of)
    list_page(b, "LIST OF FIGURES", ("Fig. No.", "Title of Figure", "Page"), by_number(scratch.figure_rows),
              anchors["figures"], break_after=False, pages=scratch.page_of)
    list_page(b, "LIST OF TABLES", ("Table No.", "Table Name", "Page"), by_number(scratch.table_rows),
              anchors["tables"])
    abbreviation_page(b, V, anchors)
    publication_page(b, V, anchors, break_after=False)''',
    '''    doc = new_doc()
    b = Builder(doc, V)

    cover(doc, b, V)
    doc.add_page_break()
    vision_page(b, V)
    b.pin("CERT")
    certificate_page(b, V, anchors)
    b.pin("DEC")
    declaration_page(b, V, anchors)
    b.pin("ACK")
    simple_page(b, V, "ACKNOWLEDGEMENT", anchors["acknowledgement"], V["acknowledgement"])
    b.pin("ABS")
    simple_page(b, V, "ABSTRACT", anchors["abstract"], V["abstract"],
                keywords="Keywords/Index Terms — " + V["keywords"])
    b.pin("IDX")
    index_page(b, V, scratch.toc, anchors, pages=scratch.page_of)
    b.pin("FIGS")
    list_page(b, "LIST OF FIGURES", ("Fig. No.", "Title of Figure", "Page"), by_number(real_rows[0]),
              anchors["figures"], break_after=False, pages=scratch.page_of)
    b.pin("TABS")
    list_page(b, "LIST OF TABLES", ("Table No.", "Table Name", "Page"), by_number(real_rows[1]),
              anchors["tables"], pages=scratch.page_of)
    b.pin("ABB")
    abbreviation_page(b, V, anchors)
    b.pin("PUB")
    publication_page(b, V, anchors, break_after=False)''', "front matter pins")

sub('''    scratch = Builder(new_doc(), V, dry=True)
    render(scratch, lines)''',
    '''    scratch = Builder(new_doc(), V, dry=True)
    render(scratch, lines)
    real_rows = (list(scratch.figure_rows), list(scratch.table_rows))''', "scratch rows")

sub('''    update_fields_on_open(doc)''',
    '''    update_fields_on_open(doc)''', "front pages into the builder")

sub('''    if FOLIO_MODE == "two-section":
        body = doc.add_section(WD_SECTION.NEW_PAGE)
        setup(body)
        folio(body, "upperRoman", 1)
    render(b, lines, first_chapter_break=(FOLIO_MODE != "two-section"))
    references(b, V, anchors)
    appendices(b, V, anchors)''',
    '''    render(b, lines, first_chapter_break=False)
    b.pin("REF")
    references(b, V, anchors)
    b.pin("APP")
    appendices(b, V, anchors)''', "body pins")

T.write_text(s)
import ast
ast.parse(s)
print(f"applied {len(done)} | missed {len(missed)}")
for m in missed:
    print("   NOT FOUND:", m)
