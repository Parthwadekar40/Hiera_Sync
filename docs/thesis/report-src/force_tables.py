#!/usr/bin/env python
"""One pass: every table gets its header on one line and one row per line."""
import pathlib, re
import os
MD = pathlib.Path(os.environ.get("THESIS_CONTENT",
                       "/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md"))
NCOLS = {"1.1":3,"2.1":4,"2.2":5,"3.1":4,"3.2":4,"3.3":3,"3.4":4,"3.5":5,
         "4.1":3,"4.2":4,"4.3":2,"5.1":4,"5.2":4,"5.3":4,"5.4":3,
         "6.1":3,"6.2":6,"6.3":4,"6.4":4,"6.5":4,"6.6":5,"6.7":3,
         "7.1":3,"7.2":15,"8.1":3}
def cells(t): return [c.strip() for c in t.split("|")]
def fold(a,b):
    if not cells(a)[-1] or not cells(b)[0]:
        return a.rstrip().rstrip("|").rstrip()+" | "+b.lstrip().lstrip("|").lstrip()
    return a.rstrip()+" "+b.lstrip()
lines = MD.read_text().splitlines(); out=[]; i=0; fixed=0
while i < len(lines):
    ln = lines[i].strip()
    if not ln.startswith("[[TABLE"):
        out.append(lines[i]); i+=1; continue
    block=[re.sub(r"^\[\[TABLE\s*","",ln)]; j=i
    while j+1 < len(lines) and not block[-1].endswith("]]"):
        nxt=lines[j+1].strip()
        if not nxt: break
        j+=1; block.append(re.sub(r"\s*\]\]\s*$","",nxt))
    m=re.match(r"Table\s+(\d+\.\d+)", block[0]); ncols=NCOLS.get(m.group(1) if m else "", 0)
    if ncols:
        k=0
        while k+1<len(block):
            want = ncols+1 if k==0 else ncols
            while len(cells(block[k]))<want and k+1<len(block):
                block[k]=fold(block[k],block[k+1]); del block[k+1]; fixed+=1
            k+=1
        if len(cells(block[-1]))!=ncols:
            block[-1]=block[-1]+" ]]"; block[-2]=re.sub(r"\s*\]\]\s*$","",block[-2]) if block[-2].endswith("]]") else block[-2]
    if not block[-1].rstrip().endswith("]]"): block[-1]=re.sub(r"\s*\]\]\s*$","",block[-1])+" ]]"
    block[0]="[[TABLE "+block[0]
    out.extend(block); i=j+1
MD.write_text("\n".join(out)+"\n")
print("folds:",fixed)
