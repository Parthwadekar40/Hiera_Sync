#!/usr/bin/env python
"""Compress the running text so the bound report fits its page budget.

Every paragraph over the length limit keeps its first sentence (which is the one that
states what the paragraph is about), every sentence carrying a number, a file, a
section or a quoted string, and then stops. Nothing factual is dropped on purpose:
what goes is the sentence that explained why the sentence before it was written. The
tables, the figures, the code and the measurements are untouched by this script.

    python trim_prose.py [max_words]

Idempotent: running it again on trimmed text changes nothing.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MD = HERE / "thesis_content2.md"
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 96

SENT = re.compile(r"(?<=[.!?])(?:\s+|\n)(?=[A-Z0-9§`\"-])")
ESSENTIAL = re.compile(r"\d|§|\.py|\.tsx|\.ts|\.mjs|\.json|`|\"|/api/|/health|Firestore|FastAPI|React|TypeScript")
ORPHAN = re.compile(r"(?i)^(and |but |so that |which is why |that is why |for the same reason |this is why "
                    r"|it is stated |that is stated |which is why |so a reader |both halves |the second |the first )")


def words(t):
    return len(t.split())


def keep_order(sents):
    """First sentence, then the ones that carry a fact, then nothing else."""
    if not sents:
        return []
    out, rest = [sents[0]], []
    for s in sents[1:]:
        if ESSENTIAL.search(s) or len(s.split()) <= 9:
            out.append(s)
        else:
            rest.append(s)
    for s in rest:
        if sum(len(x.split()) for x in out) + len(s.split()) <= LIMIT:
            out.append(s)
    return sorted(out, key=lambda x: sents.index(x))


def main():
    text = MD.read_text()
    lines = text.split("\n")
    blocks, cur = [], []
    for ln in lines:
        if ln.strip() == "":
            if cur:
                blocks.append("\n".join(cur))
                cur = []
            blocks.append("")
        else:
            cur.append(ln)
    if cur:
        blocks.append("\n".join(cur))

    n, cutw = 0, 0
    for i, b in enumerate(blocks):
        st = b.strip()
        if not st or st.startswith(("[[", "#", "<!--", "```", "|", "- ", "1. ", "2. ", "3. ", "4. ", "5. ",
                                    "6. ", "7. ", "8. ")) or words(st) <= LIMIT:
            continue
        sents = [s for s in SENT.split(re.sub(r"\s+", " ", st)) if s.strip()]
        if len(sents) < 3:
            continue
        kept = keep_order(sents)
        new = " ".join(kept).strip()
        if words(new) < words(st):
            cutw += words(st) - words(new)
            n += 1
            blocks[i] = new
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(blocks))
    # a trimmed paragraph must not end on a sentence that now points at nothing
    out = re.sub(r"(?m)^\s*((?:And|But|So|Which|That) [a-z][^\n]{0,44})\.\s*$", "", out)
    MD.write_text(out if out.endswith("\n") else out + "\n")
    w = words(out)
    print(f"paragraphs trimmed: {n} | words removed: {cutw} | md now {w} words")


main()
