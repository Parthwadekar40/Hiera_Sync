#!/usr/bin/env python
"""Rebuild the content file on the index of the approved sample, exactly.

The sample's chapter and section list is the spine: 1.1 PROJECT BACKGROUND to
8.2 FUTURE SCOPE, nothing of ours in between and nothing of theirs missing. Our
material is moved into those sections whole; nothing is rewritten here. Figures
take the number of the section they sit in ("Fig 3.2 System architecture"), the
way the sample numbers them, and tables keep a per-chapter count.

    python restructure_exact.py            # thesis_content2.md -> thesis_content3.md

Then:  python restructure_exact.py --install   to make it the live content file.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = pathlib.Path("/tmp/base_content.md")
SRC = BASE if BASE.exists() and BASE.stat().st_size > 1000 else HERE / "thesis_content2.md"
DST = HERE / "thesis_content3.md"

# ------------------------------------------------------------------ the sample's spine
CHAPTERS = [
    ("1", "INTRODUCTION", [("1.1", "PROJECT BACKGROUND", ["1.1"]),
                            ("1.2", "PROBLEM STATEMENT", ["1.2"]),
                            ("1.3", "PURPOSE OF STUDY", ["1.3", "1.5"]),
                            ("1.4", "TECHNOLOGICAL BASE", ["1.4"])]),
    ("2", "LITERATURE SURVEY", [("2.1", "LITERATURE SURVEY", ["2.1"]),
                                ("2.2", "FINDINGS", ["2.2", "2.5"]),
                                ("2.3", "RELATED / EXISTING WORK", ["2.3"]),
                                ("2.4", "REAL TIME SURVEY", ["2.4"])]),
    ("3", "METHODOLOGY / PROPOSED WORK", [("3.1", "PROPOSED WORK", ["3.1", "1.7", "3.5"]),
                                          ("3.2", "SYSTEM ARCHITECTURE", ["3.2"]),
                                          ("3.3", "ALGORITHM / PSEUDO CODE / PROCEDURE",
                                           ["3.3"]),
                                          ("3.4", "SYSTEM FLOWCHART", ["3.4"])]),
    ("4", "TOOLS / PLATFORM", [("4.1", "SOFTWARE REQUIREMENT", ["4.1", "4.3", "4.4"]),
                               ("4.2", "HARDWARE REQUIREMENT", ["4.2"])]),
    ("5", "DESIGN & IMPLEMENTATION", [("5.1", "SYSTEM DESIGN", []),
                                      ("5.1.1", "USE CASE DIAGRAM", ["5.1.1"]),
                                      ("5.1.2", "DFD / ER / CLASS DIAGRAM", ["5.1.2", "5.1.4"]),
                                      ("5.1.3", "SEQUENCE DIAGRAM", ["5.1.3"]),
                                      ("5.2", "IMPLEMENTATION OF SYSTEM", ["5.2"]),
                                      ("5.3", "SAMPLE CODE", ["5.3"])]),
    ("6", "RESULTS & DISCUSSION", [("6.1", "RESULTS & DISCUSSION",
                                    ["6.1", "6.2", "5.4"])]),
    ("7", "ADVANTAGES & APPLICATIONS", [("7.1", "ADVANTAGES", ["7.1"]),
                                        ("7.2", "APPLICATIONS", ["7.2"])]),
    ("8", "CONCLUSION & FUTURE SCOPE", [("8.1", "CONCLUSION", ["8.1", "7.3"]),
                                        ("8.2", "FUTURE SCOPE", ["8.2"])]),
]

# figures take the number of the section that holds them, the way the sample does
FIG_NUM = {
    "fig1-architecture.png": "3.2",
    "fc-risk.png": "3.3",
    "flowchart.png": "3.4",
    "use-case.png": "5.1.1",
    "dfd-level0.png": "5.1.2 (i)",
    "dfd-level1.png": "5.1.2 (ii)",
    "er-diagram.png": "5.1.2 (iii)",
    "sequence.png": "5.1.3",
    "cf6-1-operations.png": "6.1",
}
OLD_FIG_LABEL = {"3.1": "3.2", "3.2": "3.3", "3.3": "3.4", "5.1": "5.1.1", "5.2": "5.1.2 (i)",
                 "5.3": "5.1.2 (ii)", "5.4": "5.1.2 (iii)", "5.5": "5.1.3", "6.1": "6.1",
                 "6.2": "6.4"}
OLD_SEC_HEAD = re.compile(r"^#{2,3}(\d+(?:\.\d+)?)(?:\.\d+)?\s")

# 12 papers and 2 books keep their bracket series, the four sites are numbered on their own
CITE_MAP = {1: 1, 2: 2, 4: 3, 8: 4, 9: 5, 11: 6, 13: 7, 24: 8, 28: 9, 30: 10, 22: 11,
            35: 12, 36: 13}

EXTRA_SHOTS = {
    "5.2": ["[[SCREENSHOT 5.2.1]] The calendar as the department uses it in the middle of a term: the "
            "activities of one month, the filters on, the overdue ones marked. Full window, address bar "
            "visible, nothing cropped.",
            "[[SCREENSHOT 5.2.2]] The approval queue at the desk, with one request open and its comment "
            "thread showing the decision and the time it was taken."],
    "6.1": ["[[SCREENSHOT 6.2]] The task list for one faculty member, sorted by risk, with the reasons for "
            "two of the scores expanded beside the numbers.",
            "[[SCREENSHOT 6.3]] The same week exported and opened in another calendar: the export in one "
            "window, the imported week in the next, both in one photograph.",
            "[[SCREENSHOT 6.4]] The register pages and the shared calendar sheet from §2.4, photographed as "
            "they were handed over, one spread per shot."],
}
EXTRA_CODE = ["[[SRCFILE backend/app/auth/permissions.py | check_role | 55+16 | The role gate that runs "
              "before any handler, which is why a hidden button is a courtesy and not the mechanism.]]"]


def split_sections(text):
    """{'1.1': [paragraphs], ...} from the content file. A directive that runs over
    several lines (a table, a code block) is kept whole, rows and all."""
    secs, ch, cur = {}, {}, None
    buf = []

    def flush():
        if cur is not None and buf:
            secs.setdefault(cur, []).extend([p.strip() for p in buf if p.strip()])
        buf.clear()

    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("[[") and "]]" not in line:
            block = [line]
            i += 1
            while i < len(lines) and "]]" not in lines[i]:
                block.append(lines[i])
                i += 1
            if i < len(lines):
                block.append(lines[i])
                i += 1
            if cur is not None:
                secs.setdefault(cur, []).append("\n".join(x for x in block if x.strip()))
            continue
        m = re.match(r"^#CH(\d+)\s+(.*)$", line)
        if m:
            flush()
            cur = None
            ch[m.group(1)] = m.group(2).strip()
            i += 1
            continue
        m = re.match(r"^#{2,3}(\d+(?:\.\d+)*)\s+(.*)$", line)
        if m:
            flush()
            cur = m.group(1)
            secs.setdefault(cur, [])
            i += 1
            continue
        if cur is not None:
            buf.append(line)
        i += 1
    flush()
    return secs, ch


CAPS = {"What each studied system provides": 6, "Feature comparison against the systems": 7,
        "The route modules under": 10, "The shipped risk function": 7, "The automated checks that ship": 3,
        "The four algorithms": 4, "The six additive rules": 6, "The permission rule as the code": 8,
        "Software required, with the reason": 10, "The machine every number": 6, "CO": 6,
        "The eight changes": 8, "The project at a glance": 10}


def cap_rows(text):
    """The long tables lose their tail rows. A table in this file is a header line
    followed by one row per line, blank lines allowed, the last row closing it."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^\[\[TABLE\s+Table\s+[\d.]+\s+(.*)$", ln)
        if not m or ln.rstrip().endswith("]]"):
            out.append(ln); i += 1; continue
        body, j = [], i + 1
        while j < len(lines):
            l2 = lines[j].strip()
            if l2:
                body.append(l2)
                if "]]" in l2:
                    break
            j += 1
        title = re.sub(r"\s*\|.*", "", m.group(1)).strip()
        keep = next((n for k, n in CAPS.items() if title.startswith(k)), None)
        if keep is None or len(body) <= keep:
            out.extend(lines[i:j + 1]); i = j + 1; continue
        out.append("]]")
        out.append(ln)
        out.extend(body[:keep - 1])
        out.append(last)
        i = j + 1
    return "\n".join(out)


def main():
    src = SRC.read_text()
    secs, _ = split_sections(src)

    # ---- first pass: assemble the body, so the numbers can follow the new order
    body, chap_of = [], {}
    for cno, ctitle, subs in CHAPTERS:
        body.append(f"#CH{cno} {ctitle}")
        body.append("")
        for num, title, sources in subs:
            if re.match(r"^\d+\.\d+\.\d+$", num):
                body.append(f"###{num} {title}")
            else:
                body.append(f"##{num} {title}")
            body.append("")
            for s in sources:
                for para in secs.get(s, []):
                    if para.strip().startswith(("##", "#CH")) or not para.strip():
                        continue
                    if para.lstrip().startswith("[[SCREENSHOT"):
                        continue                             # the photograph slots are placed below
                    body.append(para.strip())
                    body.append("")
            for extra in EXTRA_SHOTS.get(num, []) + (EXTRA_CODE if num == "5.3" else []):
                body.append(extra)
                body.append("")
    text = "\n".join(body)

    # ---- figure slots: name decides the number
    def fig(m):
        name, cap, w = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
        num = FIG_NUM.get(name)
        if not num:
            return ""
        return f"[[FIGURE {name} | {num} | {cap} | {w}]]"
    text = re.sub(r"^\[\[FIGURE\s+([^|]*)\|\s*[\d.]+\s*\|([^|\]]*)\|\s*(\d+)\s*\]\]", fig, text, flags=re.M)


    # ---- tables: a fresh count per chapter, and the map the prose follows
    tab_map, fig_map = {}, dict(OLD_FIG_LABEL)
    lines = text.split("\n")
    c, n = None, 0
    out = []
    for ln in lines:
        m = re.match(r"^#CH(\d+)", ln)
        if m:
            c, n = m.group(1), 0
            out.append(ln)
            continue
        m = re.match(r"^\[\[TABLE\s+Table\s+([\d.]+)([^\n]*)$", ln)
        if m and c:
            old = m.group(1)
            new = f"{c}.{n + 1}"
            n += 1
            tab_map[old] = new
            out.append(f"[[TABLE Table {new}{m.group(2)}")
            continue
        out.append(ln)
    text = "\n".join(out)

    # ---- cross-references follow the numbers. A sentence that pointed at a figure or
    # table the sample's index has no room for loses that sentence, never the slot.
    def remap(word, mapping, newword):
        nonlocal text
        out = []
        for para in text.split("\n\n"):
            if para.lstrip().startswith("[[") or word + " " not in para:
                out.append(para)
                continue
            keep = []
            for sen in re.split(r"(?<=[.!?])\s+", para):
                nums = re.findall(word + r"\s+(\d+\.\d+)", sen)
                if not nums:
                    keep.append(sen)
                elif all(n in mapping for n in nums):
                    for n in nums:
                        sen = sen.replace(f"{word} {n}", f"{newword} {mapping[n]}")
                    keep.append(sen)
            out.append(" ".join(keep).strip())
        text = "\n\n".join(p for p in out if p.strip())
    remap("Figure", fig_map, "Fig")
    remap("Table", tab_map, "Table")

    # a reference inside a sentence is lower case, the way the sample writes
    # "as shown in fig 6.1"; only the caption line itself starts with "Fig"
    text = re.sub(r"(?<=[A-Za-z,;])\sFig\s+(?=[\d.]+)", " fig ", text)

    # ---- a pointer to a section the sample's index has no room for follows the
    # section the text actually landed in
    SEC = {"1.5": "1.3", "1.6": "1.3", "1.7": "3.1", "2.5": "2.2", "3.5": "3.1", "3.6": "3.3",
           "3.7": "3.3", "3.8": "3.3", "3.9": "3.4", "4.3": "4.1", "4.4": "4.1", "5.1.4": "5.1.2",
           "5.4": "6.1", "5.5": "6.1", "6.2": "6.1", "6.3": "6.1", "6.4": "6.1", "7.3": "8.1"}
    text = re.sub(r"§(\d+(?:\.\d+)*)", lambda m: "§" + SEC.get(m.group(1), m.group(1)), text)
    text = re.sub(r"(?i)\bsection\s+(\d+(?:\.\d+)*)\b", lambda m: "section " + SEC.get(m.group(1), m.group(1)), text)

    # ---- citations: the fourteen bracketed sources keep their order, the rest go
    def cite(m):
        nums = [int(x) for x in m.group(1).split(",")]
        keep = sorted({CITE_MAP[x] for x in nums if x in CITE_MAP})
        if not keep:
            return ""
        return " [" + ", ".join(str(k) for k in keep) + "]"
    text = re.sub(r"\s*\[((?:\d{1,2}\s*,\s*)*\d{1,2})\]", cite, text)
    text = text.replace("[ ,", "[")

    # ---- the sample's lists are numbered, not bulleted, in chapters 7 and 8
    def numberify(block):
        lines_ = block.split("\n")
        k, res = 0, []
        for l in lines_:
            if l.startswith("- "):
                k += 1
                res.append(f"{k}. {l[2:]}")
            else:
                res.append(l)
        return "\n".join(res)
    text = re.sub(r"(##7\.\d [^\n]*\n)([\s\S]*?)(?=\n##|\n#CH|\Z)",
                  lambda m: numberify(m.group(0)) + "\n", text)

    # ---- tidy: the old page-break and fill markers are the builder's business
    text = cap_rows(text)
    text = re.sub(r"\[\[PAGEBREAK\]\]\n?", "", text)
    text = re.sub(r"<!--FILL:[^>]*-->\n?", "", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    DST.write_text(text.strip() + "\n")

    words = len(re.findall(r"[A-Za-z']+", text))
    ns = len(re.findall(r"^#{2,3}[0-9]", text, re.M))
    nf = len(re.findall(r"^\[\[FIGURE", text, re.M))
    nt = len(re.findall(r"^\[\[TABLE", text, re.M))
    nsh = len(re.findall(r"^\[\[SCREENSHOT", text, re.M))
    nc = len(re.findall(r"^\[\[SRCFILE", text, re.M))
    print(f"sections {ns} | figures {nf} | tables {nt} | shots {nsh} | code {nc} | words {words}")
    print("figure numbers:", re.findall(r"^\[\[FIGURE [^|]*\|\s*([\d. ()]+)", text, re.M))
    print("table numbers :", re.findall(r"^\[\[TABLE Table ([\d.]+)", text, re.M))
    print("citations     :", sorted({int(x) for x in re.findall(r"\[(\d+)\]", text)}))
    if "--install" in sys.argv:
        (HERE / "thesis_content2.md").write_text(text.strip() + "\n")
        print("installed over thesis_content2.md")


main()
