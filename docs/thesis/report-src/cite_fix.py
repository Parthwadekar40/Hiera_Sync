#!/usr/bin/env python
"""Re-number the bracketed citations in document order and rebuild the list to match.

`cite.py` writes the markers and the list in one pass. This is the repair pass: it
expands any "[a]-[b]" range back into single markers, assigns contiguous numbers in the
order the reader meets them, and rewrites `thesis_vars.py` so that reference n is the
nth marker in the document. It reads the list already in `thesis_vars.py` as the source
of the strings, so it can be run as often as the markers are edited.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
MD = HERE / "thesis_content2.md"
VARS = HERE / "thesis_vars.py"


def read_groups(src):
    """The two lists of strings inside V["references"], kept in file order."""
    out = {}
    body = src[src.index('"references": {'):]
    for name in ("Papers", "Websites"):
        s = body.index(f'"{name}": [') + len(f'"{name}": [')
        e = body.index("\n        ],", s)
        items = []
        for ln in body[s:e].splitlines():
            ln = ln.strip()
            if not ln:
                continue
            ln = re.sub(r",$", "", ln)
            items.append(json.loads(ln))
        out[name] = items
    return out


def py_list(items, indent):
    return "\n".join(" " * indent + json.dumps(it, ensure_ascii=False) + "," for it in items)


src = VARS.read_text()
groups = read_groups(src)
papers = groups["Papers"]
web = groups["Websites"]

text = MD.read_text()

# 1. ranges and run-on pairs, written out
text = re.sub(r"\[(\d+)\]\s*-\s*\[(\d+)\]",
              lambda mm: ", ".join(f"[{i}]" for i in range(int(mm.group(1)), int(mm.group(2)) + 1)), text)
text = re.sub(r"\[(\d+)\]\[(\d+)\]", r"[\1], [\2]", text)

# 2. contiguous numbers by first appearance
nums = [int(n) for n in re.findall(r"(?<!\d)\[(\d+)\]", text)]
order = []
for n in nums:
    if n not in order:
        order.append(n)
bad = [n for n in order if not 1 <= n <= len(papers)]
if bad:
    raise SystemExit(f"cite_fix.py: markers outside the list: {bad} (list has {len(papers)})")
mapping = {old: i + 1 for i, old in enumerate(order)}
new_papers = [papers[old - 1] for old in order]
text = re.sub(r"(?<!\d)\[(\d+)\]", lambda mm: f"[{mapping[int(mm.group(1))]}]", text)

# 3. the list, in the order the reader meets it
block = ('    "references": {\n        "Papers": [\n' + py_list(new_papers, 12)
         + '\n        ],\n        "Websites": [\n' + py_list(web, 12) + "\n        ],\n    },\n")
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
MD.write_text(text)
print(f"cite_fix.py: {len(nums)} markers, {len(order)} sources, list rewritten to {len(new_papers)}")
for i, p in enumerate(new_papers, 1):
    print(f"  [{i}] {p[:96]}")
