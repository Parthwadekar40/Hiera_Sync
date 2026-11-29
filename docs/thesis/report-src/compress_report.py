#!/usr/bin/env python
"""Cut the report down to the page budget the college binding allows.

The document has to stay inside eighty pages once the team's own screenshots and
scans are pasted into it, so the mechanical part of that reduction is done here and
kept as a script rather than by pushing paragraphs about in Word:

  * the figure set goes from forty-three slots to the fourteen that carry a design
    decision or a measurement nobody could otherwise see, plus the one photograph;
  * the three tables that list things already listed elsewhere go, and the endpoint
    table becomes one row per route module instead of one row per path;
  * five of the seven source extracts go; the two that stay are the two the
    chapters argue about;
  * every sentence that pointed at something removed is removed with it, so no
    "Figure 5.12" is left asking after a figure that is no longer in the file.

    python compress_report.py

It edits thesis_content2.md in place. Run cite_mark.py afterwards to renumber the
citations, then renumber.py, force_tables.py and build_campus.py.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
MD = HERE / "thesis_content2.md"
MEAS = json.loads((HERE / "measurements.json").read_text())

FIG_KEEP = {
    "fig1-architecture.png", "fc-risk.png",              # the architecture and the algorithm
    "use-case.png", "dfd-level0.png", "dfd-level1.png",  # the three required diagrams
    "er-diagram.png", "sequence.png", "flowchart.png",   # data, one round trip, the activity path
    "cf6-1-operations.png",                               # the measured surface
}
TAB_DROP = {"3.5", "5.2", "5.4", "3.4", "4.2", "6.6", "7.1", "6.3", "5.1", "6.1"}
TAB_CAP = {"4.1": 8, "6.4": 8, "6.5": 13, "1.1": 8, "2.1": 7, "2.2": 7}
CODE_KEEP = {("backend/app/api/v1/tasks.py", "calculate_task_risk")}


def api_table_rows():
    """One row per route module: the paths it owns and the methods they answer."""
    rows, tot, allpaths = [], [0, 0, 0, 0, 0], set()
    for mod, ops in sorted(MEAS["module_paths"].items()):
        c = [0, 0, 0, 0, 0]                      # GET POST PUT DELETE PATCH
        paths = set()
        for o in ops:
            m, p = o.split(" ", 1)
            paths.add(p)
            allpaths.add(p)
            i = {"GET": 0, "POST": 1, "PUT": 2, "DELETE": 3, "PATCH": 4}.get(m.upper())
            if i is not None:
                c[i] += 1
        for k in range(5):
            tot[k] += c[k]
        rows.append(f"{mod}.py | {len(paths)} | {c[0]} | {c[1]} | {c[2]} | "
                    + (f"{c[3]} + {c[4]}" if c[4] else f"{c[3]}"))
    rows.append(f"the eighteen modules | {len(allpaths)} | {tot[0]} | {tot[1]} | {tot[2]} | "
                f"{tot[3]} + {tot[4]}")
    return rows


def rebuild_api_table(text):
    m = re.search(r"^\[\[TABLE Table 6\.2[^\n]*\n(?:[^\n]*\n)*?[^\n]*\]\][ \t]*$", text, re.M)
    if not m:
        print("  !! Table 6.2 not matched, left alone")
        return text, 0
    head = ("[[TABLE Table 6.2 The route modules under /api/v1, the paths each owns and the operations "
            "it answers, from the generated interface description\n"
            "Module file | Paths | GET | POST | PUT | DELETE + PATCH")
    rows = api_table_rows()
    return text[:m.start()] + head + "\n" + "\n".join(rows) + " ]]\n" + text[m.end():], len(rows) + 1


def table_block(lines, i):
    j, blk = i, [lines[i]]
    while not blk[-1].rstrip().endswith("]]") and j + 1 < len(lines) and lines[j + 1].strip():
        j += 1
        blk.append(lines[j])
    return blk, j


def drop_slots(text):
    gone_fig, gone_tab = set(), set()
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^\[\[FIGURE\s+(\S+)\s*\|\s*([\d.]+)\s*\|", ln)
        if m:
            if m.group(1) not in FIG_KEEP:
                gone_fig.add(m.group(2))
            else:
                out.append(ln)
            i += 1
            continue
        if re.match(r"^\[\[SCREENSHOT", ln):
            out.append(ln)
            i += 1
            continue
        m = re.match(r"^\[\[TABLE\s+Table\s+([\d.]+)", ln)
        if m:
            blk, j = table_block(lines, i)
            lbl = m.group(1)
            if lbl in TAB_DROP:
                gone_tab.add(lbl)
            elif lbl in TAB_CAP and len(blk) > TAB_CAP[lbl] + 1:
                keep = blk[:TAB_CAP[lbl] + 1]
                if not keep[-1].rstrip().endswith("]]"):
                    keep = keep[:-1] + [keep[-1].rstrip() + " ]]"]
                out.extend(keep)
            else:
                out.extend(blk)
            i = j + 1
            continue
        m = re.match(r"^\[\[SRCFILE\s+(\S+)\s*\|\s*([\w_]+)", ln)
        if m and (m.group(1), m.group(2)) not in CODE_KEEP:
            i += 1
            continue
        out.append(ln)
        i += 1
    return "\n".join(out) + "\n", gone_fig, gone_tab


SENT = re.compile(r"(?<=[.!?])(?:\s+|\n)(?=[A-Z0-9§`])")


def scrub_refs(text, gone_fig, gone_tab):
    """Drop the sentences that pointed at a removed figure, table or extract."""
    pats = [re.compile(r"Figure\s+" + re.escape(lbl) + r"\b") for lbl in gone_fig]
    pats += [re.compile(r"Table\s+" + re.escape(lbl) + r"\b") for lbl in gone_tab]
    pats += [re.compile(r"(?:lines \d+|the extract above|the listing above)")]
    removed, out = 0, []
    for para in text.split("\n\n"):
        if para.lstrip().startswith("[[") or not para.strip():
            out.append(para)
            continue
        if not any(p.search(para) for p in pats):
            out.append(para)
            continue
        keep = []
        for sent in SENT.split(para):
            if any(p.search(sent) for p in pats):
                removed += 1
            else:
                keep.append(sent)
        out.append(" ".join(keep) if keep else "")
    text = "\n\n".join(p for p in out if p is not None)
    return re.sub(r"\n{3,}", "\n\n", text), removed


# paragraphs whose whole job was to explain why something is written down; each
# claim in them is made again in the table or the section that follows
CUT = [
    r"The size of the work is easier to read as counts than as adjectives.*?commands that produce them\.",
    r"Two things can be read off that table\..*?coverage is complete\.",
    r"Three things were not done, and saying so is more useful than pretending\..*?shown\.",
    r"The rule behind that table is easy to state\..*?did not attempt it\.",
    r"The two costs are the ones a department would feel\.",
]


def tighten(text):
    n = 0
    blocks = text.split("\n\n")
    for i, b in enumerate(blocks):
        if b.lstrip().startswith("[["):
            continue
        for pat in CUT:
            if re.search(pat, b, re.S) and "\n\n" not in b:
                blocks[i] = ""
                n += 1
                break
    text = "\n\n".join(b for b in blocks if b is not None)
    text = text.replace(
        "Seven extracts are given here because they are the places where the design is actually decided, and "
        "because\n§3.3 is better read in the code than in this report.",
        "Two extracts are given here: the scoring function and the permission dependency, the two places where "
        "the\ndesign is actually decided.")
    return text, n


def main():
    text = MD.read_text()
    w0 = len(re.findall(r"[A-Za-z']+", text))
    text, nrows = rebuild_api_table(text)
    text, gone_fig, gone_tab = drop_slots(text)
    text = re.sub(r"^(\[\[FIGURE [^|]*\| [\d.]+ \| [^|]*\| )4[0-9]{2}( \]\])", r"\g<1>404\g<2>", text, flags=re.M)
    text, removed = scrub_refs(text, gone_fig, gone_tab)
    text, cut = tighten(text)
    # the risk extract keeps its head and its clamp, and loses the middle comment block
    text = text.replace("| calculate_task_risk | 26+18 |", "| calculate_task_risk | 26+6 |")
    MD.write_text(text)
    w1 = len(re.findall(r"[A-Za-z']+", text))
    print(f"figures out {len(gone_fig)} | tables out {len(gone_tab)} | api table rows {nrows} | "
          f"sentences out {removed} | paragraphs out {cut}")
    print(f"words {w0} -> {w1}  (-{100 * (w0 - w1) // max(w0, 1)}%)")
    for pat in [r"\[\[FIGURE", r"\[\[TABLE", r"\[\[SRCFILE", r"\[\[SCREENSHOT"]:
        print(f"  {pat}: {len(re.findall(pat, text))}")


main()
