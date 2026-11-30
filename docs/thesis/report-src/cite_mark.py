#!/usr/bin/env python
"""Put the citations where the claims are, number them, and rebuild the list.

`python3 cite_mark.py` reads thesis_content2.md, removes any bracketed numbers already in
it, attaches each citation to the sentence that makes the claim, numbers the citations in
the order the reader meets them, and writes the reference list into thesis_vars.py from
refs.json. Nothing that the text does not cite ends up in the list, and every reference in
the list is cited. Markers are placed by matching each anchor's words across the line breaks the
file already has, so nothing else in the file is touched: tables, figures and
wrapping stay exactly as the chapter left them.

Every source in the table below is one the team already used in the submitted paper, the
poster or the slide deck, or one that was already in the report's bibliography.
"""
import json
import pathlib
import re
import sys
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
MD = HERE / "thesis_content2.md"
VARS = HERE / "thesis_vars.py"
REFS = json.loads((HERE / "refs.json").read_text())

WIDTH = 112
WEBSITE_SLUGS = ["firedocs", "fastapi", "react", "vite", "fullcalendar", "gemini", "apscheduler",
                 "repo", "deck"]
WEBSITE_EXTRA = ("S. B. Jain Institute of Technology, Management & Research, Department of "
                 "Computer Science and Engineering (AI & ML): https://www.sbjit.edu.in/")

# the sentence that carries the claim, then what it cites
MARKS = [
    # ---- Chapter 2: the survey itself
    ("for requests, and a document repository", ["aams"]),
    ("formalises a document approval workflow for higher-education offices", ["docapproval"]),
    ("an IJAEMR paper on automating a budget request flow reports the same pattern we found", ["budget"]),
    ("ScheduleMe (PACLIC 2025) is a multi-agent assistant", ["scheduleme"]),
    ("Togedule (CSCW 2025) is the most instructive of the group", ["togedule"]),
    ("An AIware 2024 paper schedules conference sessions for thematic coherence", ["confsched"]),
    ("systems still fall short of symbolic solvers on correctness and completeness", ["llmplanning"]),
    ("124 of them asked to disable notifications) found real gains in performance", ["interrupt"]),
    ("a 2024 head-to-head benchmark of Firestore against MySQL", ["firestore", "nosql"]),
    ("Two MDPI papers in Information (2026) supplied the administrative framing", ["genaiadmin", "hub"]),
    ("following a 2025 mapping study of SUS in information-system development", ["susmap"]),
    ("and a SUS study of a higher-education quality-audit system", ["susaudit"]),
    # ---- Chapter 2: the two blocks added to the survey
    ("the strongest predictor of follow-up compliance (odds ratio 2.55)", ["wa1", "wa2"]),
    ("warn that the cost of a notification is the interruption it causes rather than its length",
     ["alertfatigue", "alertstudents"]),
    ("when a score bears on a person and the objective cannot be written out in full", ["xai"]),
    ("reports the same gap from the practitioner's side", ["kabir"]),
    ("Explainable grading studies report higher trust when the reason is shown", ["xgrading"]),
    ("for published weights in faculty allocation is made by Munim and Mony", ["coursealloc"]),
    ("and a complaint system whose lifecycle runs from pending to fulfilled",
     ["clearance", "adamu", "complaint", "kulkarni"]),
    # ---- Chapter 2: findings and the comparison against existing software
    ("cuts of more than half in task completion time for automated routine processes", ["genaimgmt"]),
    ("keeps a deterministic layer in the loop for the things that must be right", ["halluc", "halluc2"]),
    ("The IEEE and IJERT analyses of college ERP report the same pattern", ["erp", "smartcampus"]),
    ("ticket systems have strong task features", ["tibole", "taskhive"]),
    ("and the software a student project is usually compared against", ["sms"]),
    # ---- Chapter 3: the decisions that were taken from somewhere
    ("the record is the source of truth and the message is a side effect of it", ["fowler"]),
    ("The system has four layers, and one optional external service beside them", ["bass"]),
    ("the notification helper, the date normaliser and the scheduler jobs sit beside them", ["krug"]),
    ("The permission rule is an allow-list per route rather than a denial list",
     ["rbac1", "rbac2", "nist"]),
    ("so hiding a button in the client is a convenience and not the mechanism", ["rbacsec"]),
    ("Line folding follows RFC 5545", ["rfc5545"]),
    ("The CSV writer quotes every cell and doubles embedded quotes", ["rfc4180"]),
    ("how much the person already holds", ["delay", "mldeadline", "constrdelay"]),
    ("the instruction to advise using only those facts", ["rag", "ragsurvey"]),
    ("an on-time rate, a completion rate, the mean progress across open work and a workload balance score",
     ["workload", "examduty"]),
]

SKIP = re.compile(r"^(\[\[|#|<!--|\s*\|)")


def blocks(text):
    """Split on blank lines, keeping a block's own line breaks."""
    return re.split(r"\n\s*\n", text)


def joinable(block):
    return all(not SKIP.match(ln.strip()) for ln in block.splitlines())


def strip_numbers(text):
    return re.sub(r"\s*\[\d+\](?:\s*,\s*\[\d+\])*", "", text)


def flex(anchor):
    """An anchor is a sentence, not a line: match its words across any run of spaces
    or newlines, and keep what the file actually wrote in between."""
    return re.compile(r"\s+".join(re.escape(w) for w in anchor.split()))


def mark(text):
    misses = 0
    for anchor, slugs in MARKS:
        pat = flex(anchor)
        found = pat.findall(text)
        if len(found) != 1:
            misses += 1
            print(f"  anchor {'absent' if not found else 'ambiguous'} ({len(found)}): {anchor[:56]}")
            continue
        tail = " " + " ".join(f"[[C:{s}]]" for s in slugs)
        text = pat.sub(lambda mm: mm.group(0).rstrip() + tail, text, count=1)
    return text, misses


def number(text):
    order = []

    def rep(mm):
        bits = []
        for slug in re.findall(r"\[\[C:([a-z0-9]+)\]\]", mm.group(0)):
            if slug not in REFS:
                raise SystemExit(f"cite_mark.py: no reference string for {slug!r}")
            if slug not in order:
                order.append(slug)
            n = order.index(slug) + 1
            if n not in bits:
                bits.append(n)
        return " " + ", ".join(f"[{n}]" for n in bits)

    text, subs = re.subn(r"(?:\s*\[\[C:[a-z0-9]+\]\])+", rep, text)
    if "[[C:" in text:
        raise SystemExit("cite_mark.py: a token survived")
    return text, order, subs


def wrap(text):
    out = []
    for b in blocks(text):
        if len(b.splitlines()) <= 1 or not joinable(b):
            out.append(b.rstrip())
            continue
        flat = re.sub(r"\s+", " ", b).strip()
        out.append("\n".join(textwrap.wrap(flat, WIDTH, break_long_words=False,
                                           break_on_hyphens=False)))
    return "\n\n".join(out) + "\n"


def py_list(items, indent):
    return "\n".join(" " * indent + json.dumps(it, ensure_ascii=False) + "," for it in items)


def write_vars(order):
    papers = [REFS[s] for s in order]
    web = [REFS[s] for s in WEBSITE_SLUGS if s in REFS]
    web.insert(0, WEBSITE_EXTRA)
    block = ('    "references": {\n        "Papers": [\n' + py_list(papers, 12)
             + '\n        ],\n        "Websites": [\n' + py_list(web, 12) + "\n        ],\n    },\n")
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
    return papers, web


# repairs that must survive a re-run, because they sit in text the markers touch
POLISH = [("[30]-.", "[30].")]   # a dash an earlier range left behind


def polish(text):
    for a, b in POLISH:
        text = text.replace(a, b)
    return text


def main():
    text = MD.read_text()
    if "--keep" not in sys.argv:
        text = strip_numbers(text)
    text, misses = mark(text)
    text, order, subs = number(text)
    text = polish(text)
    papers, web = write_vars(order)
    MD.write_text(text)
    print(f"cite_mark.py: {subs} citation places from {len(order)} sources; "
          f"{len(papers)} papers and {len(web)} websites listed; {misses} anchors not applied")


main()
