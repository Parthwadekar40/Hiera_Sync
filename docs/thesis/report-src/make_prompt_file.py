#!/usr/bin/env python
"""Write docs/thesis/prompt.txt for the figures that are actually in the report.

The report carries ten numbered pictures: one architecture drawing, two flow charts,
the four required engineering diagrams, one sequence diagram, one measured chart and
one photograph. Each of the nine drawn ones gets a block below that lists what it has
to carry, read out of the program or the file that produced it, so a redrawing cannot
 quietly drop a step. The measured chart is regenerated rather than redrawn, and the
photograph is supplied.

    python make_prompt_file.py
"""
import pathlib
import re
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
MD = HERE / "thesis_content2.md"
OUT = REPO / "docs" / "thesis" / "prompt.txt"
FLOW = HERE / "make_flowcharts.py"
W = 79

SH = {"end": "ellipse (start or end)", "box": "rectangle (a step)", "dec": "diamond (a test)",
      "io": "parallelogram (a message in, or an answer out)", "store": "lidded box (a store read or written)"}

# the four required diagrams and the sequence diagram are laid out, not stepped
PROSE = {
    "fig1-architecture.png":
        "Four stacked bands, black on white, with an arrow down through each boundary. Band 1 BROWSER: "
        "React 19 + Vite, sixteen routed screens, FullCalendar, the auth and notification contexts. Band 2 "
        "FASTAPI APP mounted at /api/v1: eighteen route modules, dependencies that resolve the role, the "
        "deterministic domain layer (risk and ranking, the date normaliser, the notification helper, the "
        "scheduler jobs). Band 3 PERSISTENCE: the Firestore double and the in-memory double behind one "
        "interface, sixteen collections. Band 4, drawn beside band 2 and marked optional: GOOGLE GEMINI, "
        "reached only from ai.py, only when a key is configured. Label the one thing the drawing argues: "
        "the number on the screen is computed in band 2, never in band 4.",
    "use-case.png":
        "Actors in a column on the left: Faculty / TA, HOD (desk), Principal / Admin, Student representative, "
        "Department admin. A rectangle round the ovals is the system boundary. Inside it: sign in and pick up a "
        "profile; join a department by code; create an activity; edit or delete an activity; mark an activity "
        "complete; record progress on a task; raise a task request; raise a leave or purchase request; approve or "
        "reject at the desk; view the queue; receive a reminder; open the calendar; export .ics and .csv; ask the "
        "assistant; view analytics; set notification preferences. Join each actor by lines only to what its role "
        "may reach; the desk's approvals never cross into the student representative's set.",
    "dfd-level0.png":
        "One process in the middle, a rounded rectangle: HieraSync AI System (0). Three external entities on the "
        "left, Faculty / TA, HOD (desk), Principal / Admin, each with an arrow in (tasks, requests, progress "
        "updates; assignments, decisions; governance, final sign-off) and an arrow back (reminders, notifications; "
        "queue, analytics; reports). One cylinder on the right, Firebase Firestore + Auth, joined to the process by "
        "an arrow labelled documents, tokens.",
    "dfd-level1.png":
        "Six numbered processes: 1.0 Authenticate and resolve role; 2.0 Register or join a department; 3.0 Write and "
        "read the calendar; 4.0 Assign, progress and close a task; 5.0 Decide a request or an approval; 6.0 Notify, "
        "remind and summarise. Ten stores as open-ended bars: D1 users, D2 departments, D3 members, D4 events, D5 "
        "tasks, D6 task_requests, D7 approvals, D8 notifications, D9 comments and files, D10 goals. Arrows carry the "
        "words the code uses: activity, task, marker on the record, one message per person.",
    "er-diagram.png":
        "Eleven entity boxes with the key underlined: users, departments, department_members, events, tasks, "
        "task_requests, approvals, notifications, comments, files, goals. Cardinalities as 1 and N at each end and "
        "0..1 where the far side is optional. users 1:N department_members N:1 departments; departments 1:N events "
        "1:N tasks; users 1:N tasks as the responsible person; task_requests 1:1 approvals; events 1:N "
        "notifications; tasks 1:N comments and 1:N files; users 1:N goals. One dashed line marks the reference held "
        "by display name rather than by identifier.",
    "sequence.png":
        "Five lifelines: Browser, Auth router, Activity router, Store, Scheduler. Messages in order: POST "
        "/auth/login; 200 with a token and a role; POST /events carrying the token; check_role on the token; PUT "
        "events/{id}; a new document; one notification row for the responsible person; 200 with the record; the "
        "scheduler waking, reading the window, writing the reminder marker and the overdue flag, queuing one message "
        "per person; the browser refetching the feed. No arrow for a reply the code does not send.",
}


def wrap(s, ind=""):
    return textwrap.wrap(s, W - len(ind), initial_indent=ind, subsequent_indent=ind,
                         break_long_words=False, break_on_hyphens=False)


def flow(name):
    """(title, [(shape, label)], [(a, b, branch)]) for one chart in make_flowcharts.py."""
    for f in FLOW.read_text().split("\ndef "):
        m = re.match(r"(\w+)\(\):\n(.*?)\n    c\.render\(\"([\w\-\.]+)\"\)", f, re.S)
        if not m or m.group(3) != name:
            continue
        body = m.group(2)
        t = re.search(r'c = Chart\(\s*"([^"]+)"', body)
        nodes, order = {}, []
        for nid, sh, lab in re.findall(r'c\.n\("(\w+)",\s*"(\w+)",\s*"([^"]*)"', body):
            nodes[nid] = (sh, lab)
            order.append(nid)
        edges = re.findall(r'\("(\w+)",\s*"(\w+)",\s*"([^"]*)",\s*"(\w+)"\)', body)
        return (t.group(1) if t else ""), [(nodes[n][0], nodes[n][1]) for n in order], edges, nodes
    return "", [], {}, {}


def figure_blocks():
    lines = MD.read_text().splitlines()
    out = []
    for ln in lines:
        m = re.match(r"^\[\[FIGURE\s+(\S+)\s*\|\s*([\d.]+(?:\s*\([ivx]+\))?)\s*\|\s*([^|\]]*?)\s*\|\s*(\d+)", ln)
        if m:
            out.append((m.group(2), m.group(1), m.group(3)))
        m = re.match(r"^\[\[SCREENSHOT\s+([\d.]+)\]\]\s*(.*)", ln)
        if m:
            out.append((m.group(1), "(photograph)", re.sub(r"\s+", " ", m.group(2))[:150]))
    return out


def main():
    figs = figure_blocks()
    rule = "-" * W
    o = []
    o.append("HIERASYNC AI - PROJECT REPORT: THE FIGURES AND THE PROMPTS FOR THEM\n" + "=" * W)
    o.append("\nCompanion to HieraSync_Project_Report.docx, which follows the department's format file\n"
             "page for page: nine drawn pictures and five boxes for the photographs and screenshots the\n"
             "department's own run supplies. Each drawn one has a block below saying exactly what it must\n"
             "carry, read out of the program or the file that produced it, so nothing in them is a guess\n"
             "at what the drawing shows.\n")
    o.append(f"{rule}\n1. THE HOUSE STYLE, PASTED IN FRONT OF WHICHEVER BLOCK YOU USE\n{rule}\n")
    o.append("\n".join(wrap(
        "One engineering diagram, black ink on white, no colour, no shading, no gradient, no shadow, no "
        "3-D, no glossy rounded boxes. ANSI symbols only: an ellipse for a start or end, a rectangle for a "
        "step, a diamond for a test with the branch words written on the arrows, a parallelogram for a "
        "message in or an answer out, a lidded box or a cylinder for a store that is read or written. One "
        "decision path per drawing. 600 dpi PNG. Each slot says what wide it is (11 to 16 cm, most about 14), so nothing inside it "
        "may be smaller than 7 pt at that width. Words to use: the desk, activity, the responsible person, "
        "marker on the record. No new nouns, and no numbers that a run did not print.")))
    o.append(f"\n{rule}\n2. THE PROMPTS, NUMBERED AS THE REPORT NUMBERS ITS FIGURES\n{rule}")
    for num, name, cap in figs:
        if name.startswith("("):
            o.append(f"\nFig {num}  paste box")
            for l in wrap("Nothing to draw: " + re.sub(r"\s+", " ", cap).strip()[:300], "  "):
                o.append(l)
            continue
        o.append(f"\nFig {num}  {name}")
        o.append("\n".join(wrap("Caption under it: " + cap, "  ")))
        if name in PROSE:
            o.append("  Prompt:\n" + "\n".join(wrap(PROSE[name], "    ")))
        elif name.startswith("cf"):
            o.append("  Not redrawn from words. It is a plot of the run described in §6.2, so regenerate it:\n"
                     "    cd docs/thesis/report-src\n"
                     "    python measure_report_facts.py && python make_campus_figures.py")
        else:
            title, nodes, edges, byid = flow(name)
            if title:
                o.append("\n".join(wrap('Title inside the drawing: "' + title + '"', "  ")))
            o.append("  Shapes, in the order the reader meets them:")
            for sh, lab in nodes:
                o.append("\n".join(wrap(f"- {SH.get(sh, sh)}: {lab}", "    ")))
            if edges:
                o.append("  Arrows, with the branch word where a test has two answers:")
                for a, b, word, d in edges:
                    la = byid.get(a, ("", a))[1]
                    lb = byid.get(b, ("", b))[1]
                    o.append("\n".join(wrap(f'- "{la}" to "{lb}"' + (f" [{word}]" if word else ""), "    ")))
    o.append(f"\n{rule}\n3. WHAT THE REPORT NO LONGER CARRIES\n{rule}\n")
    o.append("\n".join(wrap(
        "The earlier draft of this report held forty-three figures: a chart for every table, a flow chart "
        "for every route, and sixteen drawn mock-ups of screens. All of that is out, because a bound report "
        "has a page budget and a drawn mock-up of a screen is the weakest evidence a project can offer. The "
        "programs still draw them; the content file simply no longer reserves a slot for them, so deleting "
        "a line that starts with [[FIGURE takes a picture out and renumber.py moves the numbers up. The "
        "figures still on disk but not in the report are in docs/thesis/figures/ and are left there on "
        "purpose: Appendix VIII and the handout pages may want them.")))
    o.append(f"\n{rule}\n4. REBUILDING THE DOCUMENT AFTER A CHANGE\n{rule}\n")
    o.append("  docs/thesis/report-src/thesis_content2.md   the eight chapters, the figure slots,\n"
             "      the tables, the one code extract\n"
             "  docs/thesis/report-src/thesis_vars.py        cover names, guide, session, abstract,\n"
             "      references, the user manual, the appendix boxes\n"
             "  docs/thesis/report-src/compress_report.py    the figure and table set, from the keep lists\n"
             "  docs/thesis/report-src/trim_prose.py         one sentence per claim, for the page budget\n"
             "  docs/thesis/report-src/cite_mark.py          citations onto sentences, reference list out\n"
             "  docs/thesis/report-src/restructure_exact.py  the format file's section list, the\n"
             "      figure numbers by section, the table row caps and the citation set\n"
             "  build, in this order:\n"
             "      python restructure_exact.py --install    the content file, from the format spine\n"
             "      python align_vars_exact.py              the 17 sources, six appendices, the manual\n"
             "      python build_campus.py                  writes the .docx\n"
             "      python make_prompt_file.py              rewrites this file from the content file\n"
             "  The figures live in docs/thesis/figures/ (drawn by make_flowcharts.py and\n"
             "  make_thesis_diagrams.py) and docs/figures/ (fig1, fig3, fig4, from the paper).")
    OUT.write_text("\n".join(x for x in o if x != "") + "\n")
    n = sum(1 for x in o if x.startswith("\nFig "))
    print(f"prompt.txt written: {n} blocks, {len(OUT.read_text().splitlines())} lines")


main()
