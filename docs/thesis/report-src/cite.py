#!/usr/bin/env python
"""Turn the [[C:slug]] markers into numbered references, then rebuild the list.

The rule is the one the department's own sample follows: one flat bracketed
list, numbered in the order the reader first meets each source, and a short
"Websites" list of the documentation the project was built against, numbered
plainly at the end. Nothing is put in the list that the text does not cite,
and nothing is cited that is not in the list.

Run before renumber.py. It writes two files:
  docs/thesis/report-src/thesis_content2.md   tokens replaced by [n]
  docs/thesis/report-src/thesis_vars.py       the "references" block rewritten
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
MD = HERE / "thesis_content2.md"
VARS = HERE / "thesis_vars.py"
REFS = json.loads((HERE / "refs.json").read_text())

WEBSITE_SLUGS = ["firedocs", "fastapi", "react", "vite", "fullcalendar", "gemini",
                 "apscheduler", "repo", "deck"]

text = MD.read_text()
TOKEN = re.compile(r"(?:\s*\[\[C:([a-z0-9]+)\]\])+")

order = []


def number_for(slug):
    if slug not in REFS:
        raise SystemExit(f"cite.py: no reference string for slug {slug!r}")
    if slug not in order:
        order.append(slug)
    return order.index(slug) + 1


# --- 1. group adjacent tokens into one "[3], [4]" and number them
def replace(mm):
    slugs = re.findall(r"\[\[C:([a-z0-9]+)\]\]", mm.group(0))
    bits = []
    for s in slugs:
        n = number_for(s)
        if not bits or bits[-1] != n:
            bits.append(n)
    return " " + ", ".join(f"[{n}]" for n in bits)


# a citation belongs to the sentence it sits in, so pull it back inside a
# closing bracket or in front of a period it has drifted past
text = re.sub(r"\)\s*\[\[C:([a-z0-9]+)\]\]", r" [[C:\1]])", text)
text = re.sub(r"\[\[C:([a-z0-9]+)\]\](\s*)([.,;:])", r" [[C:\1]]\3", text)
new, subs = TOKEN.subn(replace, text)
if "[[C:" in new:
    raise SystemExit("cite.py: a token survived the replacement pass")

# --- 2. rebuild the list: cited sources first, then the documentation
paper = [REFS[s] for s in order]
leftovers = sorted(set(REFS) - set(order) - set(WEBSITE_SLUGS) - {"sbit"})
web = [REFS[s] for s in WEBSITE_SLUGS]
web.insert(0, "S. B. Jain Institute of Technology, Management & Research, Department of Computer "
              "Science and Engineering (AI & ML): https://www.sbjit.edu.in/")

print(f"cite.py: {subs} citation places, {len(order)} distinct sources")
print("        uncited in the pool (not listed):", len(leftovers))


def py_list(items, indent):
    """One entry per line. No line-length cleverness: the strings carry quotes
    and commas, and a long line in a data file costs nothing."""
    return "\n".join(" " * indent + json.dumps(it, ensure_ascii=False) + "," for it in items)


block = ('    "references": {\n        "Papers": [\n'
         + py_list(paper, 12) + "\n        ],\n        \"Websites\": [\n"
         + py_list(web, 12) + "\n        ],\n    },\n")

src = VARS.read_text()
start = src.index('    "references": {')
depth, i = 0, start + len('    "references": ')
while True:
    if src[i] == "{":
        depth += 1
    elif src[i] == "}":
        depth -= 1
        if depth == 0:
            break
    i += 1
end = src.index("\n", i) + 1
VARS.write_text(src[:start] + block + src[end:])
MD.write_text(new)
print("cite.py: wrote thesis_vars.py references (", len(paper), "papers,", len(web), "websites )")
