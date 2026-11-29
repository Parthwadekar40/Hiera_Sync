#!/usr/bin/env python
"""Shrink the back matter: the manual to one line per topic, the appendix slots to
one page per item the office actually has to fill, and no stale figure pointer.

Edit the two keys in thesis_vars.py in place, keeping the section heads the format
asks for so the appendix still reads like the sample's.

    python compress_back.py
"""
import importlib.util
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
VARS = HERE / "thesis_vars.py"

spec = importlib.util.spec_from_file_location("tv0", VARS)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
V = mod.V

SENT = re.compile(r"(?<=[.!?])(?:\s+|\n)(?=[A-Z0-9§`\"-])")


def one_line(blocks):
    """The first sentence of the first paragraph that carries the topic."""
    for kind, *rest in [(b[0], b[1]) for b in blocks]:
        txt = rest[0]
        s = SENT.split(txt)[0].strip()
        if len(s.split()) < 6:
            continue
        s = re.sub(r"\s+", " ", s)
        if len(s.split()) > 34:
            s = " ".join(s.split()[:30]).rstrip(",;:") + "."
        return s
    return blocks[0][1]


manual = []
for head, blocks in V["user_manual"]:
    keep = [b for b in blocks if b[0] in ("p", "x")]
    manual.append((head, [("p", one_line(keep))] if keep else blocks))

SLOTS = {
    "APPENDIX I": ["Similarity report: first page with the percentage, and the matching-source pages after it"],
    "APPENDIX II": ["The paper as submitted: first page with the venue header, then the covering or acceptance mail"],
    "APPENDIX III": ["Publication or conference certificate"],
    "APPENDIX IV": ["Copyright or patent acknowledgement, and any competition certificate"],
    "APPENDIX V": ["The PPT handout, two slides per page, every page of it"],
    "APPENDIX VI": ["The user manual that follows, printed as it is in this file"],
    "APPENDIX VII": ["Registration or allotment letter, the two review marking sheets, no-dues and clearance",
                     "Fee receipt of the current semester, and the bonafide certificate",
                     "Receipts for anything paid for the project, invoice and proof on one page"],
    "APPENDIX VIII": ["The register pages and the shared calendar sheet, photographed as handed over",
                      "The note forms and the approval side of the sheet, the pages §2.4 counts"],
}

text = VARS.read_text()


def splice(text, key, new_src):
    i = text.index(f'    "{key}": ')
    depth = 0
    j = text.index("{", i) if key == "appendix_slots" else text.index("[", i)
    opener = text[j]
    closer = {"{": "}", "[": "]"}[opener]
    while True:
        if text[j] == opener:
            depth += 1
        elif text[j] == closer:
            depth -= 1
            if depth == 0:
                break
        j += 1
    end = text.index("\n", j)
    tail = "," if text[j + 1:end + 1].strip().endswith(",") else ""
    return text[:i] + f'    "{key}": ' + new_src + tail + text[end:]


pp = "    \"appendix_slots\": {\n" + "".join(
    f'        "{k}": [{", ".join(repr(x) for x in v)}],\n' for k, v in SLOTS.items()) + "    },"
mm = ("    \"user_manual\": [\n" + "".join(
    f'        ({h!r}, [{", ".join(f"({a!r}, {b!r})" for a, b in items)}]),\n' for h, items in manual) + "    ],")
text = splice(text, "user_manual", mm[mm.index("["):mm.rindex("]") + 1])
text = splice(text, "appendix_slots", pp[pp.index("{"):pp.rindex("}") + 1])

# no sentence in the front or back matter may point at a figure that is no longer in the file
DROP_SENT = [r"Figure 5\.8", r"Figure 5\.12", r"Figure 3\.4", r"Table 7\.1"]
lines = text.split("\n")
out, gone = [], 0
for ln in lines:
    if any(re.search(p, ln) for p in DROP_SENT):
        seg = re.search(r'"((?:[^"\\]|\\.)*?(?:Figure \d\.\d|Table \d\.\d)[^"]*)"', ln)
        if seg:
            s = seg.group(1)
            keep = [x for x in SENT.split(re.sub(r"\s+", " ", s)) if not any(re.search(p, x) for p in DROP_SENT)]
            new = " ".join(keep).strip()
            if len(new) < 24:
                gone += 1
                continue
            ln = ln.replace(s, new)
    out.append(ln)
text = "\n".join(out)
VARS.write_text(text)
print(f"manual: {len(manual)} topics, {sum(len(b) for _, b in manual)} blocks | slots: "
      f"{sum(len(v) for v in SLOTS.values())} pages | sentences dropped: {gone}")
