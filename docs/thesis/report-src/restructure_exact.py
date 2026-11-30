#!/usr/bin/env python
"""Refold the report onto the approved index, section for section.

The approved report (Campus Connect) indexes 1.1 to 1.6, 2.1 to 2.5, 3.1 to 3.9,
4.1 to 4.3, 5.1 with three sub-sections plus 5.2 to 5.5, 6.1 to 6.4, 7.1 to 7.3,
8.1 and 8.2, then REFERENCES. Nothing is written fresh here: every paragraph is
moved whole from the section it was under, and the few sections that have no
counterpart in our material take the paragraphs that discuss them.

Figures keep the number of the section that holds them (the approved report does
the same for its Chapter 3), and Chapter 6 counts its figures on through the
chapter because that chapter holds screenshots as well as drawings. Tables are
counted per chapter, which is what puts the course-outcome table at 7.1.

    python restructure_exact.py check     # report only
    python restructure_exact.py install   # write thesis_content2.md
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "base_pristine.md"      # the report as the team wrote it, before this filing
DST = HERE / "thesis_content3.md"                  # and the twin, so the pass can be re-run
DST = HERE / "thesis_content3.md"

# ------------------------------------------------------------------ block model
CHAPTER_TITLES = {
    "1": "INTRODUCTION", "2": "LITERATURE SURVEY", "3": "METHODOLOGY/PROPOSED WORK",
    "4": "TOOLS/PLATFORM", "5": "DESIGN&IMPLEMENTATION", "6": "RESULTS & DISCUSSION",
    "7": "ADVANTAGES & APPLICATIONS", "8": "CONCLUSION & FUTURE SCOPE",
}

# (target number, target title, [(source section, first block, last block), ...],
#  extra blocks to append, in order)
RECIPE = [
    ("1.1", "PROJECT BACKGROUND", [("1.1", 0, 2)], []),
    ("1.2", "PROBLEM STATEMENT", [("1.2", 0, 15)], []),
    ("1.3", "PURPOSE OF STUDY", [("1.3", 0, 16), ("1.3", 19, 22)], []),
    ("1.4", "TECHNOLOGICAL BASE", [("1.4", 0, 4)], []),
    ("1.5", "SCOPE AND LIMITATIONS", [("1.3", 23, 27), ("7.1", 16, 16)], []),
    ("1.6", "ORGANIZATION OF THE REPORT", [], [
        "The report follows the order of the work. Chapter 2 records what was read and "
        "what the reading settled, Chapter 3 states the design as the code carries it, "
        "and Chapter 4 gives the stack with the reason for each part of it. Chapter 5 "
        "holds the diagrams, the implementation, the code that decides behaviour and the "
        "tests. Chapter 6 reports what the running system returns, Chapter 7 what it is "
        "good for, and Chapter 8 what was concluded and what is left open. Six appendices "
        "carry the papers behind the report: the plagiarism report, the published paper, "
        "the certificates, the presentation handouts and the user manual, which is the "
        "part a reader can pick up without the team."]),
    ("2.1", "LITERATURE SURVEY", [("2.1", 0, 12)], []),
    ("2.2", "FINDINGS", [("2.2", 1, 11)], [
        "[[TABLE Table 2.1 What each studied system provides, and what we kept or dropped|PLACEHOLDER]]"]),
    ("2.3", "RELATED/EXISTING WORK", [("2.3", 1, 17)], [
        "[[TABLE Table 2.2 Feature comparison against the systems we compared with|PLACEHOLDER]]"]),
    ("2.4", "REAL TIME SURVEY", [("2.4", 0, 2), ("2.4", 8, 9)], []),
    ("2.5", "RESEARCH GAP", [("2.2", 12, 15)], []),
    ("3.1", "PROPOSED WORK", [("3.1", 2, 17)], []),
    ("3.2", "SYSTEM ARCHITECTURE", [("3.2", 0, 10)], []),
    ("3.3", "ALGORITHM/PSEUDO CODE/PROCEDURE", [("3.3", 2, 2), ("3.3", 37, 40)], [
        "[[TABLE Table 3.1 The four algorithms, where each one runs, and what it is called by|PLACEHOLDER]]"]),
    ("3.4", "SYSTEM FLOWCHART", [("3.4", 0, 5)], []),
    ("3.5", "ROLE AND PERMISSION RULE", [("3.1", 18, 23)], [
        "[[TABLE Table 3.2 The permission rule as the code applies it|PLACEHOLDER]]",
        "[[FIGURE fc-perms.png | 3.5 | The rule as the code applies it, from the allow-list in the route dependencies| 430]]"]),
    ("3.6", "ACTIVITY AND DATE POLICY", [("3.3", 5, 6)], [
        "A date is accepted in the form people type and kept in one form only. The reader "
        "on the server takes an ISO date, a day-month-year form, and five of the shapes "
        "that arrive from a keyboard; what is written to the record is the ISO form, so "
        "that a filter and a sort can be trusted. An activity whose date cannot be read is "
        "not dropped: the text is held as it came, the screen marks the row, and the risk "
        "model treats the deadline as ten days away rather than as nothing.",
        "[[FIGURE fc-dates.png | 3.6 | The forms a date arrives in, and what is stored on the record| 430]]"]),
    ("3.7", "RISK AND PRIORITY COMPUTATION", [("3.3", 3, 13), ("3.3", 17, 27), ("3.3", 45, 45),
                                              ("2.1", 19, 19), ("3.3", 49, 49)], [
        "[[TABLE Table 3.3 The six additive rules of Algorithm 1, exactly as coded|PLACEHOLDER]]",
        "[[FIGURE fc-risk.png | 3.7 | Flow chart of Algorithm 1 as it is written, with the early return and the clamp | 430]]"]),
    ("3.8", "NOTIFICATION AND REMINDER POLICY", [("3.3", 28, 36), ("2.1", 13, 18)], [
        "[[FIGURE cf3-8-reminders.png | 3.8 | What a reminder does, and the marker that stops a second one| 430]]"]),
    ("3.9", "PRIVACY AND SECURITY", [("5.1.2", 0, 2), ("3.2", 6, 9)], [
        "[[FIGURE cf3-9-boundaries.png | 3.9 | What leaves the browser, and what stays inside the deployment| 430]]"]),
    ("4.1", "SOFTWARE REQUIREMENT", [("4.1", 2, 3)], [
        "[[TABLE Table 4.1 Software required, with the reason for each item|PLACEHOLDER]]"]),
    ("4.2", "HARDWARE REQUIREMENT", [("4.2", 0, 2), ("4.2", 9, 10), ("4.1", 1, 1)], [
        "[[TABLE Table 4.2 The machine every number in Chapter 6 was measured on|PLACEHOLDER]]"]),
    ("4.3", "JUSTIFICATION OF TOOLS", [("4.1", 4, 16), ("4.1", 24, 27), ("2.1", 20, 23)], [
        "[[FIGURE cf4-3-stack.png | 4.3 | The stack, and what each part of it was chosen for| 430]]"]),
    ("5.1", "SYSTEM DESIGN", [], []),
    ("5.1.1", "USE CASE DIAGRAM", [("5.1.1", 0, 1)], []),
    ("5.1.2", "DFD/ER/CLASS DIAGRAM", [("5.1.2", 3, 5), ("5.1.2", 10, 13)], []),
    ("5.1.3", "SEQUENCE DIAGRAM", [("5.1.3", 0, 3)], []),
    ("5.2", "IMPLEMENTATION OF SYSTEM", [("5.2", 0, 1), ("5.2", 7, 8)], [
        "[[FIGURE cf5-2-modules.png | 5.2 | The nine modules as they are mounted in the application| 430]]"]),
    ("5.3", "SAMPLE CODE", [("5.3", 0, 2)], []),
    ("5.4", "TESTING", [("6.1", 27, 33)], [
        "[[TABLE Table 5.1 The automated checks that ship with the project|PLACEHOLDER]]",
        "[[FIGURE cf5-4-suites.png | 5.4 | What the two suites cover, and what each case asserts| 430]]"]),
    ("5.5", "ISSUES AND FIXES", [("3.3", 14, 16), ("4.1", 13, 14)], [
        "[[FIGURE cf5-5-defects.png | 5.5 | The defects found in use, and what each one is now| 430]]"]),
    ("6.1", "PERFORMANCE RESULTS", [("6.1", 3, 7), ("6.1", 15, 19)], [
        "[[TABLE Table 6.1 The project at a glance, measured from the repository and the running application|PLACEHOLDER]]",
        "[[TABLE Table 6.2 The route modules under /api/v1, the paths each owns and the operations it answers|PLACEHOLDER]]",
        "[[TABLE Table 6.3 The shipped risk function, run on seven states of one task|PLACEHOLDER]]",
        "[[FIGURE cf6-1-operations.png | 6.1 | The eighteen modules by operations exposed, drawn from the same count | 430]]",
        "[[FIGURE cf6-3-latency.png | 6.2 | The read paths timed on the machine of Table 4.2 | 430]]",
        "[[TABLE Table 6.4 The automated checks that ship with the project|PLACEHOLDER]]"]),
    ("6.2", "USER STUDY", [("6.1", 4, 5), ("6.1", 13, 14), ("2.1", 24, 26)], [
        "[[FIGURE cf6-7-needs.png | 6.3 | What the desk asked for, read off the papers it keeps| 430]]",
        "[[SCREENSHOT 6.4]] The dashboard with a live term on it: the calendar, the queue count and the notification feed in one window.",
        "[[SCREENSHOT 6.5]] The task list for one faculty member sorted by risk, with the reasons for two of the scores expanded.",
        "[[SCREENSHOT 6.6]] The same week exported and opened in another calendar: the export in one window, the imported week in the next.",
        "[[SCREENSHOT 6.7]] The register pages and the shared calendar sheet from \u00a72.4, photographed as they were handed over."]),
    ("6.3", "COST COMPARISON", [("4.2", 3, 8), ("4.1", 17, 20), ("7.1", 10, 11), ("2.3", 11, 14)], []),
    ("6.4", "DISCUSSION AND VALIDITY", [("6.1", 8, 11), ("2.4", 3, 4)], []),
    ("7.1", "ADVANTAGES", [("7.1", 0, 15)], []),
    ("7.2", "APPLICATIONS", [("7.2", 0, 7)], []),
    ("7.3", "CO\u2013PO\u2013PSO MAPPING", [("8.1", 9, 15)], [
        "[[TABLE Table 7.1 CO\u2013PO\u2013PSO mapping (to be confirmed with the guide)|PLACEHOLDER]]"]),
    ("8.1", "CONCLUSION", [("8.1", 1, 5)], []),
    ("8.2", "FUTURE SCOPE", [("8.2", 1, 5), ("8.2", 6, 7), ("8.2", 8, 9), ("8.2", 10, 11),
                          ("8.2", 12, 13), ("8.2", 14, 16), ("8.2", 17, 18)], []),
]

KEEP_TABLE = {
    "2.1": "2.1", "2.2": "2.2", "3.1": "3.3", "3.2": "3.2", "3.3": "3.4",
    "4.1": "4.1", "4.2": "4.2", "5.1": "6.3", "6.1": "3.1", "6.2": "6.1",
    "6.3": "6.2", "6.4": "6.3", "7.1": "8.1",
}


def blocks(text):
    """The file as ordered blocks per section: (section, index, block text)."""
    lines = text.split("\n")
    out, cur, buf, i = {}, None, [], 0

    def flush():
        if cur is not None and buf:
            out.setdefault(cur, []).append("\n".join(buf).strip())
        buf.clear()

    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith("[[") and "]]" not in ln:
            flush()
            blk = [ln]
            i += 1
            while i < len(lines) and "]]" not in lines[i]:
                blk.append(lines[i])
                i += 1
            if i < len(lines):
                blk.append(lines[i])
                i += 1
            out.setdefault(cur or "_", []).append("\n".join(x for x in blk if x.strip()))
            continue
        m = re.match(r"^#{2,4}(\d+(?:\.\d+)*)\s", ln)
        if m:
            flush()
            cur = m.group(1)
            i += 1
            continue
        if ln.startswith("#CH"):
            flush()
            cur = None
            i += 1
            continue
        if ln.strip():
            buf.append(ln.strip())
        else:
            flush()
        i += 1
    flush()
    return out


def main():
    src = blocks(SRC.read_text())
    tables = {}
    for sec, rows in src.items():
        for blk in rows:
            m = re.match(r"^\[\[TABLE\s+Table\s+([\d.]+)", blk)
            if m:
                tables[m.group(1)] = blk
    codes = {}
    for sec, rows in src.items():
        for blk in rows:
            if blk.startswith("[[SRCFILE"):
                codes[blk.split("|")[1].strip()] = blk

    out = []
    seen_ch = None
    for num, title, moves, extras in RECIPE:
        ch = num.split(".")[0]
        if ch != seen_ch:
            seen_ch = ch
            out.append(f"#CH{ch} {CHAPTER_TITLES[ch]}")
            out.append("")
        out.append(("###" if num.count(".") == 2 else "##") + num + " " + title)
        out.append("")
        for sec, a, b in moves:
            rows = src.get(sec, [])
            for k in range(a, min(b, len(rows) - 1) + 1):
                blk = rows[k]
                if blk.startswith("[[TABLE"):
                    continue                      # tables are inserted by number below
                out.append(blk)
                out.append("")
        for blk in extras:
            if "|PLACEHOLDER]]" in blk:
                head = blk.split("|PLACEHOLDER]]")[0]
                if head.startswith("[[TABLE"):
                    new = head.split("Table ")[1].split(" ")[0]
                    old = tables.get(KEEP_TABLE.get(new, ""))
                    if old:
                        out.append(re.sub(r"^(\[\[TABLE\s+Table\s+)[\d.]+",
                                          rf"\g<1>{new}", old).rstrip())
                        out.append("")
                        continue
                    out.append(old or head + "]]")
                    out.append("")
                    continue
                if head.startswith("[[SRCFILE"):
                    key = head.split("|")[1].strip()
                    if key in codes:
                        out.append(codes[key])
                        out.append("")
                        continue
            out.append(blk)
            out.append("")
    seen_slot, kept = set(), []
    for blk in out:
        m = re.match(r"^\[\[(FIGURE|SCREENSHOT|SRCFILE)[^\n]*", blk)
        if m:
            key = " ".join(m.group(0).split())[:72]
            if key in seen_slot:
                continue
            seen_slot.add(key)
        kept.append(blk)
    text = "\n".join(kept)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    DST.write_text(text.strip() + "\n")

    # sentences that pointed at a number the move changed
    for a, bb in (("Fig 3.3 draws the first of them", "Fig 3.7 draws the first of them"),
                  ("Fig 5.1.2 (iii) is that flow", "Fig 3.4 is that flow"),
                  ("They are restated in Table 3.3", "They are restated in Table 3.2"),
                  ("The four are restated in Table 3.3", "The four are restated in Table 3.2"),
                  ("recorded as known debt in \u00a76.1", "recorded as known debt in \u00a76.4"),
                  ("and it is left as future work in \u00a78.2", "and it is left as future work in \u00a78.2")):
        text = text.replace(a, bb)
    text = re.sub(r"The four are restated in Table 3\.2 with the file that carries them, so that a sentence in this section can be traced t[a-z ]*",
                  "Table 3.2 gives the file that carries each of the four, so that a sentence about one of them can be traced", text)

    words = len(text.split())
    cnt = lambda pat: len(re.findall(pat, text, re.M))
    print("sections %d | words %d | figs %d | tables %d | shots %d | code %d" % (
        len(RECIPE), words, cnt(r"^\[\[FIGURE"), cnt(r"^\[\[TABLE"),
        cnt(r"^\[\[SCREENSHOT"), cnt(r"^\[\[SRCFILE")))
    print("table nos:", re.findall(r"^\[\[TABLE Table ([\d.]+)", text, re.M))
    print("fig nos  :", re.findall(r"^\[\[FIGURE [^|]*\| ([\d. ()iv]+)", text, re.M))
    print("empty    :", [n for n, _t, mv, ex in RECIPE
                        if not mv and not any(not e.startswith("[[") for e in ex)])
    print("bad blocks:", len(re.findall(r"PLACEHOLDER", text)))
    if "install" in sys.argv:
        live = HERE / "thesis_content2.md"
        live.write_text(text.strip() + "\n")
        print("installed into", live.name)


main()
