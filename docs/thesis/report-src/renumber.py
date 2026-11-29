#!/usr/bin/env python
"""Repair the marker numbering after the fill scripts, once and for all.

1. the Chapter 8 future-work table landed in Chapter 1, because its anchor was the
   first page break in the file rather than the last;
2. two figure markers were written across two lines, so the numbering pass could not
   see them and their prose tokens were left unresolved;
3. every figure and every table is then renumbered per chapter in document order, with
   the old numbers mapped across, which is what keeps Chapter 5's tables in the order
   the reader meets them and the cross-references honest.
"""
import pathlib
import re

MD = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md")
text = MD.read_text()

# ---------------------------------------------------------------- 1. move ch8
start = text.find("<!--FILL:ch8-table-->")
if start >= 0:
    end = text.find("[[PAGEBREAK]]", start)
    block = text[start:end]
    text = text[:start] + text[end:]
    last = text.rfind("[[PAGEBREAK]]")
    text = text[:last] + block.rstrip() + "\n\n" + text[last:]
    print("moved the future-scope table to the end of Chapter 8")

# ------------------------------------------- 2. one marker, one line, no wrapping
parts = text.splitlines()
out, i = [], 0
while i < len(parts):
    ln = parts[i]
    if ln.lstrip().startswith("[[FIGURE") and not ln.rstrip().endswith("]]"):
        buf = ln
        while i + 1 < len(parts) and not parts[i + 1].rstrip().endswith("]]"):
            i += 1
            buf += " " + parts[i].strip()
        i += 1
        buf += " " + parts[i].strip()
        out.append(re.sub(r"\s+", " ", buf))
    else:
        out.append(ln)
    i += 1
text = "\n".join(out) + "\n"
print("figure markers now on one line each:", len(re.findall(r"^\[\[FIGURE", text, re.M)))

# tokens the first pass could not resolve fell back to the file name
text = re.sub(r"Figure\s+(cf[0-9][A-Za-z0-9\-]*)", r"Figure @FIG:\1", text)

# ------------------------------------------------------------- 3. renumber both
FIG_LINE = re.compile(r"^\[\[FIGURE\s*(.*?)\s*\]\]\s*$")
SHOT_LINE = re.compile(r"^\[\[SCREENSHOT\s*([\d.]+|auto)\s*\]\]")
TABLE_LINE = re.compile(r"^\[\[TABLE\s+Table\s+([\d.]+)(.*)$")
CH_LINE = re.compile(r"^#CH(\d+)\s")

lines = text.splitlines()
ch, fseq, tseq = "", 0, 0
fig_map, tab_map, by_name = {}, {}, {}
out = []
for ln in lines:
    m = CH_LINE.match(ln)
    if m:
        ch, fseq, tseq = m.group(1), 0, 0
        out.append(ln)
        continue
    m = FIG_LINE.match(ln.strip())
    if m and ch:
        parts = [x.strip() for x in m.group(1).split("|")]
        while len(parts) < 4:
            parts.append("")
        fseq += 1
        new = f"{ch}.{fseq}"
        if re.fullmatch(r"\d+\.\d+", parts[1] or ""):
            fig_map[parts[1]] = new
        by_name[parts[0]] = new
        parts[1] = new
        out.append("[[FIGURE " + " | ".join(parts) + "]]")
        continue
    m = SHOT_LINE.match(ln.strip())
    if m and ch:
        fseq += 1
        new = f"{ch}.{fseq}"
        if re.fullmatch(r"\d+\.\d+", m.group(1)):
            fig_map[m.group(1)] = new
        out.append(re.sub(r"^(\[\[SCREENSHOT\s*)([\d.]+|auto)", r"\g<1>" + new, ln.strip(), count=1))
        continue
    m = TABLE_LINE.match(ln.strip())
    if m and ch:
        tseq += 1
        new = f"{ch}.{tseq}"
        if re.fullmatch(r"\d+\.\d+", m.group(1)):
            tab_map[m.group(1)] = new
        out.append(f"[[TABLE Table \x01{new}{m.group(2)}")   # sentinel: a title must not be remapped twice
        continue
    out.append(ln)
text = "\n".join(out) + "\n"

# cross-references follow the numbers, never the other way round
for word, mapping in (("Figure", fig_map), ("Table", tab_map)):
    text = re.sub(word + r"\s+(\d+\.\d+)",
                  lambda mm: word + " " + mapping.get(mm.group(1), mm.group(1)), text)
text = re.sub(r"@FIG:([A-Za-z0-9._\-]+)",
              lambda mm: by_name.get(mm.group(1) if mm.group(1).endswith(".png") else mm.group(1) + ".png",
                                     "?" + mm.group(1)), text)

# captions inside figure markers sometimes restate the number; they must not
text = re.sub(r"(\[\[FIGURE [^\n]*?\| \d+\.\d+ \| [^\n]*?)Figure \d+\.\d+", r"\g<1>the figure", text)

text = text.replace("\x01", "")   # now the numbers in the titles are final
MD.write_text(text)
print("figures per chapter:", {c: text.count(f"| {c}.") for c in "12345678" if True})
for c in "12345678":
    nf = len(re.findall(rf"^\[\[(?:FIGURE|SCREENSHOT)[^\n]*\| {c}\.\d+", text, re.M))
    nt = len(re.findall(rf"^\[\[TABLE Table {c}\.\d+", text, re.M))
    print(f"  ch{c}: {nf} figures, {nt} tables")
print("unresolved tokens:", text.count("@FIG"), "| auto left:", len(re.findall(r"\|\s*auto\s*\|", text)))
