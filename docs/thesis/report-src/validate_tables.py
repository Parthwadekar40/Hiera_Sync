#!/usr/bin/env python
"""Report every table row whose cell count does not match its header, after folding.

Same fold the builder uses, so anything this script calls clean renders clean.
"""
import pathlib
from collections import Counter
import re
import sys

MD = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                  "/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md")


def cells(t):
    return [c.strip() for c in t.split("|")]


def fold(a, b):
    if not cells(a)[-1] or not cells(b)[0]:
        return a.rstrip().rstrip("|").rstrip() + " | " + b.lstrip().lstrip("|").lstrip()
    return a.rstrip() + " " + b.lstrip()


lines = MD.read_text().splitlines()
i, problems, tables = 0, [], 0
while i < len(lines):
    ln = lines[i].strip()
    if not ln.startswith("[[TABLE"):
        i += 1
        continue
    block, j = [re.sub(r"^\[\[TABLE\s*", "", ln)], i
    while j + 1 < len(lines) and not block[-1].rstrip().endswith("]]"):
        nxt = lines[j + 1].strip()
        if not nxt:
            break
        j += 1
        block.append(re.sub(r"\s*\]\]\s*$", "", nxt))
    counts = [len(cells(x)) for x in block[1:]]
    target = Counter(counts).most_common(1)[0][0] if counts else 1
    k = 0
    while k + 1 < len(block):
        want = target + 1 if k == 0 else target
        while k + 1 < len(block) and len(cells(block[k])) < want:
            trial = fold(block[k], block[k + 1])
            if len(cells(trial)) > want:
                break
            block[k] = trial
            del block[k + 1]
        k += 1
    tables += 1
    head = cells(block[0])
    ncols = len(head) - 1
    for r, row in enumerate(block[1:], 1):
        c = cells(row)
        if len(c) != ncols:
            problems.append((head[0][:46], r, len(c), ncols, row[:64]))
    i = j + 1

print(f"{tables} tables checked, {len(problems)} rows whose width does not match its header")
for t, r, got, want, txt in problems:
    print(f"  {t:48} row {r:3} has {got} cells, wants {want}: {txt}")
