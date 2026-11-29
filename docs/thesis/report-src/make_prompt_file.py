#!/usr/bin/env python
"""Rewrite docs/thesis/prompt.txt from the report's own source.

Two parts of that file are generated, because they are the parts that go stale:
the inventory of every numbered figure, and the brief a drawing can be rebuilt
from. The inventory is read out of the content file after renumber.py has run, so
the numbers in it are the numbers in the document. The briefs are read out of the
three drawing programs and out of the SVGs committed beside the paper, so every
label quoted there is a label the drawing actually carries. The prose around them
is the parts a person wrote, and this script leaves it alone.

    python make_prompt_file.py
"""
import pathlib
import re
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
MD = pathlib.Path("/home/user/tools/thesis/thesis_content2.md")
if not MD.exists():
    MD = HERE / "thesis_content2.md"
PROMPT = REPO / "docs" / "thesis" / "prompt.txt"
WIDTH = 38                     # the column the descriptions start in
RIGHT = 78                     # wrap the file at this column


def tidy(text, width=79):
    """Rewrap the paragraphs this file writes, leaving anything laid out in columns
    (a figure row, a label list, a command) exactly as it was authored."""
    out, para = [], []

    def flush():
        if para:
            out.extend(textwrap.wrap(" ".join(x.strip() for x in para), width,
                                     break_long_words=False, break_on_hyphens=False))
            para.clear()

    for ln in text.splitlines():
        st = ln.strip()
        prose = (st and not ln.startswith(" ") and "  " not in ln
                 and not st.startswith(("- ", "* ", "Fig.", "|", "$", "#"))
                 and not re.match(r"^\S+\.(py|png|md|json)\b", st))
        if prose:
            para.append(ln)
        else:
            flush()
            out.append(ln.rstrip())
    flush()
    return "\n".join(out) + "\n"


def figlist():
    """(number, file, caption) in the order the reader meets them."""
    out = []
    lines = MD.read_text().splitlines()
    for i, ln in enumerate(lines):
        m = re.match(r"^\[\[FIGURE\s+(\S+)\s*\|\s*([\d.]+)\s*\|\s*([^|\]]*?)\s*\|", ln)
        if m:
            out.append((m.group(2), m.group(1), m.group(3).rstrip(".")))
            continue
        m = re.match(r"^\[\[SCREENSHOT\s+([\d.]+)\s*\]\]", ln)
        if m:
            cap = re.sub(r"\s+", " ", " ".join(lines[i + 1:i + 4]))
            t = re.search(r"Caption: Figure [\d.]+\s+(.*?)(?:\s+##|\s*$)", cap)
            out.append((m.group(1), "(supplied by the team, not drawn)",
                        t.group(1).rstrip(".") if t else "the department's own papers"))
    return out


def flowchart_briefs():
    """The eighteen flow charts, as the shapes and arrows their program lists."""
    src = (HERE / "make_flowcharts.py").read_text()
    shape = {"end": "ellipse, start or end", "box": "rectangle, a step",
             "dec": "diamond, a test", "io": "parallelogram, a message in or an answer out",
             "store": "lidded box, a collection read or written"}
    out = {}
    for f in src.split("\ndef "):
        m = re.match(r"(\w+)\(\):\n(.*?)\n    c\.render\(\"([\w\-\.]+)\"\)", f, re.S)
        if not m:
            continue
        _, body, png = m.groups()
        title = re.search(r'c = Chart\(\s*"([^"]+)"', body)
        nodes, order = {}, []
        for nid, sh, lab in re.findall(r'c\.n\("(\w+)",\s*"(\w+)",\s*"([^"]*)"', body):
            nodes[nid] = (sh, lab)
            order.append(nid)
        edges = re.findall(r'\("(\w+)",\s*"(\w+)",\s*"([^"]*)",\s*"(\w+)"\)', body)
        lines = ["  Shapes, in the order the reader meets them (ANSI symbols, black ink on white):"]
        for nid in order:
            sh, lab = nodes[nid]
            for k, piece in enumerate(textwrap.wrap(f"{lab}", RIGHT - WIDTH)):
                head = f'    - {shape[sh]:<40}' if k == 0 else " " * WIDTH
                lines.append(f"{head}{piece}")
        if edges:
            lines.append("  Arrows, with the branch word where a test has two answers:")
            for a, b, word, d in edges:
                la = nodes.get(a, ("", a))[1][:52]
                lb = nodes.get(b, ("", b))[1][:52]
                seg = f'    - "{la}" to "{lb}"'
                if word:
                    seg += f"  [{word}]"
                lines.append(seg)
        if title:
            t = textwrap.fill(f'Title carried inside the drawing: "{title.group(1)}"', RIGHT - 2,
                              initial_indent="  ", subsequent_indent="  ", break_long_words=False)
            lines.insert(0, t)
        out[png] = "\n".join(lines)
    return out


def diagram_briefs():
    """The six engineering diagrams, as the labels their program draws."""
    path = HERE / "make_thesis_diagrams.py"
    if not path.exists():
        return {}
    src = path.read_text()
    out = {}
    marks = list(re.finditer(r'fig\.savefig\(OUT / "([\w\-]+)\.svg"\)', src))
    prev = 0
    for i, m in enumerate(marks):
        body = src[m.end():(marks[i + 1].start() if i + 1 < len(marks) else len(src))]
        name = m.group(1)
        labs = []
        for fn in ("rect", "cyl", "actor", "ellipse"):
            for mm in re.finditer(rf'{fn}\(ax,[^,]+,[^,]+,[^,]+,[^,]+,\s*"([^"]+)"', body):
                labs.append((fn, mm.group(1)))
        for mm in re.finditer(r'ax\.text\([^,]+,[^,]+,\s*"([^"]+)"', body):
            if len(mm.group(1)) > 3:
                labs.append(("note", mm.group(1)))
        seen, uniq = set(), []
        for kind, lab in labs:
            lab = re.sub(r"\s+", " ", lab.replace("\\n\\n", " - ").replace("\\n", " ")).strip()
            if lab and lab.lower() not in seen and not re.fullmatch(r"[\d.%\- ]+", lab):
                seen.add(lab.lower())
                uniq.append((kind, lab))
        if uniq:
            lines = ["  The marks it has to carry, in the order the file draws them:"]
            for kind, lab in uniq[:26]:
                lines.append(textwrap.fill(lab, RIGHT - 8, initial_indent=f"    - {kind + ' ':<7}",
                                           subsequent_indent=" " * 12, break_long_words=False)[:RIGHT])
            out[name + ".png"] = "\n".join(lines)
        prev = m.end()
    return out


def svg_briefs():
    """The five figures the paper drew as SVG, as the text inside them."""
    out = {}
    for svg in sorted((REPO / "docs" / "figures").glob("fig*.svg")):
        s = svg.read_text()
        labs = []
        for t in re.findall(r">([^<>]{2,70})</text>", s):
            t = re.sub(r"\s+", " ", t).strip()
            for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&#39;", "'"), ("&quot;", '"')):
                t = t.replace(a, b)
            if t and t.lower() not in [x.lower() for x in labs] and not re.fullmatch(r"[\d.%·|/:,\- ]+", t):
                labs.append(t)
        lines = ["  The marks it has to carry, in the order the file draws them:"]
        for lab in labs[:30]:
            lines.extend(textwrap.wrap(lab, RIGHT - 8, initial_indent="    - ",
                                       subsequent_indent="        ", break_long_words=False)[:2])
        out[svg.stem + ".png"] = "\n".join(lines)
    return out


def inventory(figs):
    out, ch = [], None
    for num, name, cap in figs:
        c = num.split(".")[0]
        if c != ch:
            ch = c
            out.append(f"\nChapter {ch}")
        words = cap.split()
        first, rest = words[:4], " ".join(words[4:])
        head = f"  Fig. {num:<5}{name:<26}"
        out.append(head + " ".join(first))
        for piece in textwrap.wrap(rest, RIGHT - 39, break_long_words=False) if rest else []:
            out.append(" " * 39 + piece)
    return "\n".join(out).strip("\n")


def prompts_section(figs, fc, dg, sv):
    drawn, scripted, other = [], [], []
    for num, name, cap in figs:
        if name in fc:
            drawn.append((num, name, cap, fc[name]))
        elif name in dg:
            drawn.append((num, name, cap, dg[name]))
        elif name in sv:
            drawn.append((num, name, cap, sv[name]))
        elif name.startswith("cf"):
            scripted.append((num, name, cap))
        else:
            other.append((num, name, cap))
    out = []
    out.append("Paste the house rules, then one block, into whatever draws the picture. The\n"
               "labels below are quoted from the program or the file that made the figure, so a\n"
               "redrawing that drops one of them is a redrawing that lost something.")
    for num, name, cap, brief in drawn:
        cap_w = "\n".join(textwrap.wrap(cap, RIGHT - 2, initial_indent="  ", subsequent_indent="  ",
                                          break_long_words=False))
        out.append(f"\nFig. {num}  {name}\n{cap_w}\n{brief}\n"
                   '  Style: black ink on white, no colour, no shadow, no gradient, no 3-D, no glossy\n'
                   "  rounded boxes; one decision path; nothing invented, every label above present.")
    if scripted:
        rows = []
        for n, f, c in scripted:
            pieces = textwrap.wrap(c, RIGHT - 39, break_long_words=False) or [""]
            rows.append(f"    Fig. {n:<5}{f:<26}{pieces[0]}")
            rows.extend(" " * 39 + t for t in pieces[1:])
        lines = "\n".join(rows)
        out.append("\nThese are plots of a run, not drawings. They are not to be redrawn from words, because\n"
                   "a model would put different numbers on the axis; the figure is regenerated instead:\n\n"
                   "    cd docs/thesis/report-src && python measure_report_facts.py && python make_campus_figures.py\n\n"
                   f"{lines}")
    for num, name, cap in other:
        out.append(f"\nFig. {num}  {name}\n  {cap}\n  Nothing to draw: this one is a photograph, supplied for the appendix.")
    return "\n".join(out)


def main():
    figs = figlist()
    fc, dg, sv = flowchart_briefs(), diagram_briefs(), svg_briefs()
    text = PROMPT.read_text() if PROMPT.exists() else ""

    def cut(text, head):
        i = text.find(head)
        if i < 0:
            return text, None
        j = text.index("-" * 68, i)                       # the rule under the heading
        k = text.find("\n" + "-" * 68 + "\n", j)
        return text[:text.rindex("\n", 0, i)] + ("\n\n" + text[k:] if k > 0 else ""), text[i:k]

    # keep sections 1 and 2, drop the old 3 and 4, keep the rest and renumber
    head3 = "3. "
    head5 = "\n5. THE SPACES ONLY THE OFFICE CAN FILL"
    keep_tail = ""
    i3 = text.find(head3)
    tail = re.search(r"\n([56])\. THE SPACES ONLY THE OFFICE CAN FILL", text)
    i5 = tail.start() + 1 if tail else -1
    if i3 > 0 and i5 > 0:
        keep_tail = text[i5:]
        text = text[:text.rindex("\n", 0, i3)]
    rule = "-" * 68
    n_drawn = sum(1 for _, f, _ in figs if f in fc or f in dg or f in sv)
    n_script = sum(1 for _, f, _ in figs if f.startswith("cf"))
    sec3 = (f"3. THE FIGURES IN THE REPORT, NUMBERED AS THE DOCUMENT NUMBERS THEM\n{rule}\n\n"
            f"{inventory(figs)}\n\n"
            f"{n_script} of these are plots or bar charts of a run, and {n_drawn} are drawings: flow charts,\n"
            "DFDs, the use-case, the data model and the state machines. There is no drawn picture of a\n"
            "screen anywhere in the report; the one photograph is of the department's own papers.\n")
    sec4 = (f"4. REBUILDING THE REPORT, AND THE PROMPT FOR EVERY DRAWING\n{rule}\n\n"
            "The report is generated, so the source is edited and the file rebuilt rather than the\n"
            "paragraphs being pushed about by hand:\n\n"
            "  docs/thesis/report-src/thesis_content2.md   the eight chapters, the figure slots,\n"
            "      the numbered tables and the source extracts\n"
            "  docs/thesis/report-src/thesis_vars.py       the cover names, guide, coordinator, HOD,\n"
            "      principal, session and course code, the vision and PEO page, the abstract, the\n"
            "      acknowledgement, the abbreviations, the references, the publication rows, the\n"
            "      appendix slots and the user manual\n"
            "  docs/thesis/report-src/make_flowcharts.py   the eighteen flow charts\n"
            "  docs/thesis/report-src/make_thesis_diagrams.py  the DFDs, the use-case, the sequence\n"
            "      diagram, the ER diagram and the activity flow chart\n"
            "  docs/thesis/report-src/make_campus_figures.py  the measurement charts, from\n"
            "      measurements.json\n"
            "  docs/thesis/report-src/measure_report_facts.py regenerates measurements.json by reading\n"
            "      the repository and running the suites\n"
            "  docs/thesis/report-src/cite_mark.py         puts the citations on the sentences that\n"
            "      need them and rewrites the reference list from refs.json\n"
            "  build, in this order:\n"
            "      python renumber.py        renumbers every figure and table per chapter and rewrites\n"
            "                                the cross-references to follow\n"
            "      python force_tables.py    one table row per line, headers kept on one line\n"
            "      python build_campus.py    writes the .docx\n"
            "      python make_prompt_file.py  regenerates this file from the two above\n\n"
            "The markup in the content file is five lines' worth:\n\n"
            "  #CH1 TITLE                     divider page plus chapter opener, indexed\n"
            "  ##1.1 TITLE / ###5.1.1 Title   section head (printed in caps) / sub-head\n"
            "  [[FIGURE file.png | 3.2 | caption | 470]]   file, number, caption, width in pt\n"
            "  [[TABLE Table 4.1 title | A | B | C]]       then one row per line, split by |\n"
            "  [[SRCFILE path | symbol | lines | note]]    a real excerpt, read from the repo\n"
            "  [[PAGEBREAK]]\n\n"
            "Figure numbers are never typed by hand: renumber.py assigns them in document order and\n"
            "carries every \"Figure 5.12\" in the prose along with them.\n\n"
            "The house rules the drawings keep, which a redrawn one has to keep too so the set still\n"
            "looks like one set:\n\n"
            "* ANSI symbols only: an ellipse for a terminator, a rectangle for a process, a diamond\n"
            "  for a test with the branch words on the arrows, a parallelogram for input or output,\n"
            "  a lidded box for a store that is read or written.\n"
            "* black ink on white, one grey fill for \"this is what the system refuses\"; no colour, no\n"
            "  shadow, no gradient, no 3-D, no rounded-and-glossy boxes.\n"
            "* 600 dpi PNG, and 7 pt minimum inside the drawing at the width the report places it,\n"
            "  which is 15.5 cm; a smaller label reads as a smudge in print.\n"
            "* one decision path per figure; a legend of more than four entries means split it.\n"
            "* the words the report uses: \"the desk\", \"activity\", \"the responsible person\", \"marker\n"
            "  on the record\". A figure that invents a new noun gets asked about, because captions are\n"
            "  read against the text.\n"
            "* every label has to be findable in the file named under the figure. If it is a number, it\n"
            "  is a number the run printed.\n\n"
            f"The blocks below are what each of the {n_drawn} drawings has to carry.\n\n"
            + prompts_section(figs, fc, dg, sv) + "\n")
    body = text.rstrip("\n") + "\n\n\n" + sec3 + "\n\n\n" + sec4
    if keep_tail:
        body += "\n\n\n" + keep_tail.lstrip("\n")
    body = re.sub(r"\n{4,}", "\n\n\n", body)
    n = [0]
    def bump(m):
        n[0] += 1
        return f"{n[0]}. "
    body = re.sub(r"^\d+\. (?=[A-Z])", bump, body, flags=re.M)
    PROMPT.write_text(body)
    print(f"prompt.txt: {len(figs)} figures listed, {n_drawn} with a brief, {n_script} regenerated by script")


main()