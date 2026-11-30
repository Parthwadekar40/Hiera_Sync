#!/usr/bin/env python
"""Put the back matter and the reference list in the shape the approved sample has.

Seventeen sources: eleven papers, two books, four sites - the sample lists its
papers bracketed, its websites numbered 1. 2. 3., and keeps a Books/Articles head
of its own. Six appendices, with the sample's titles. The manual keeps the
sample's fifteen numbered topics.

    python align_vars_exact.py
"""
import importlib.util
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
VARS = HERE / "thesis_vars.py"

spec = importlib.util.spec_from_file_location("tvx", VARS)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
V = mod.V

PAPERS = [1, 2, 4, 8, 9, 11, 13, 24, 28, 30, 22]          # the eleven the text still cites
BOOKS = [35, 36]
SITES = [2, 3, 4, 9]

old_p = V["references"]["Papers"]
old_w = V["references"]["Websites"]
refs = {"Papers": [old_p[i - 1] for i in PAPERS],
        "Websites": [old_w[i - 1] for i in SITES],
        "Books/Articles": [old_p[i - 1] for i in BOOKS]}

TITLES = [("APPENDIX I", "PLAGIARISM REPORT"),
          ("APPENDIX II", "PUBLISHED PAPER"),
          ("APPENDIX III", "PUBLICATION / CONFERENCE CERTIFICATE"),
          ("APPENDIX IV", "CERTIFICATES OF COMPETITION / COPYRIGHT"),
          ("APPENDIX V", "PPT HANDOUTS"),
          ("APPENDIX VI", "USER MANUAL")]

SLOTS = {"APPENDIX I": ["The similarity report: first page with the percentage, then the matching-source pages"],
         "APPENDIX II": ["The paper as submitted: first page with the venue header, then the acceptance mail"],
         "APPENDIX III": ["The publication or conference certificate"],
         "APPENDIX IV": ["Competition and copyright certificates, the review marking sheets and the receipts, "
                         "one document per page"],
         "APPENDIX V": ["The handout pages, six slides to a page, every page of it"],
         "APPENDIX VI": []}

NOTES = {"APPENDIX I": ["Attach the report the institute's checker produced, with the percentage on the first page."],
         "APPENDIX II": ["Attach the manuscript and the mail that says where it went and when."],
         "APPENDIX III": ["Attach the certificate as issued, front side, nothing cropped."],
         "APPENDIX IV": ["The register pages and the shared calendar sheet belong here too, photographed as "
                         "they were handed over, together with the receipts for anything paid for the project."],
         "APPENDIX V": ["Print the handout six slides to a page, the way the department asks for it."],
         "APPENDIX VI": []}

M = V["user_manual"]
def grab(prefix):
    for head, blocks in M:
        if head.startswith(prefix):
            return blocks
    return []

def first(prefix):
    b = grab(prefix)
    return b[0][1] if b else ""

manual = [
    ("1. Overview", [("p", first("1. Overview") or
                      "HieraSync AI is a web application a department uses to plan its activities, assign the "
                      "work those activities need, move the approvals that hang over both, and see the state of "
                      "it all on one screen. It runs in a browser on a laptop or a phone and nothing is "
                      "installed. What a person sees depends on the role on their account, and the server "
                      "applies the same rule again before it answers.")]),
    ("2. Aim", [("p", "To design, build and verify a role-aware departmental coordination system with a "
                      "calendar at its centre, and to keep every computed figure on its screens re-derivable "
                      "from the records behind it.")]),
    ("3. Objectives", [("b", [
        "To model the department's work as records with state: activities, tasks, task requests, approvals, "
        "notifications, comments, attachments and goals.",
        "To enforce the access rules on the server for the ten roles, and to keep the client in agreement.",
        "To build a calendar that accepts dates typed in human form, filters them on the server and exports a "
        "file another calendar program opens.",
        "To implement a risk and priority layer whose reasons travel with the score.",
        "To verify all of it with tests that run on any laptop, with no cloud account and no key."])]),
    ("4. The screens and what they are for", grab("4. The screens") or
     [("p", "Sixteen routed screens: sign-in and the department join, the calendar, the task board, the "
            "activity and task forms, the request list, the approval queue, the notification feed, the "
            "employee desk, the analytics page, the assistant, search, settings, the reports page and the "
            "goals page. A person sees the ones their role may open.")]),
    ("5. Software Requirements", [("b", [
        "Operating System - Windows 10 or 11, or any Linux that runs Python 3.11.",
        "Implementation tool - Visual Studio Code.",
        "Language - Python 3.11 for the server, TypeScript for the client.",
        "Framework - FastAPI on the server, React 19 with Vite on the client.",
        "Database - Cloud Firestore, with the in-memory double for a machine with no cloud project.",
        "Designing tool - draw.io for every diagram in this report."])]),
    ("6. Hardware Requirements", [("b", [
        "Processor: Intel Core i5 and above (2.5+ GHz).",
        "Hard disk: minimum 256 GB.",
        "RAM: minimum 8 GB.",
        "Display: 1366 x 768 or wider, since the calendar grid wants the width."])]),
    ("7. Flowchart", [("p", "The flow charts in §3.4 of the report and the diagram in §5.1.1 are these same "
                            "drawings, with the branch words on the arrows.")]),
    ("8. Steps to Run the Project", grab("8. Steps") or [("p", first("8. Steps") or
        "Start the server from the backend folder with uvicorn, then the client from the frontend folder with "
        "npm run dev; the browser opens on the sign-in page, and the sample accounts are on the page. With no "
        "Firestore credentials the application runs on the in-memory store and says so on the readiness "
        "endpoint.")]),
    ("9. Output / Graph / Observations", grab("9. Output") or [("p",
        "The pages to look at in a demonstration are the calendar with the filters on, the task list sorted by "
        "risk with the reasons beside the numbers, the approval queue with one decision open, and the export "
        "read back in another calendar. Figure 6.1 counts what the interface exposes; the run behind it is in "
        "Table 6.1.")]),
    ("10. Project Outcome", [("b", [
        "CO 1:- Apply: identify and propose solutions to complex engineering problems of industry and society.",
        "CO 2:-Evaluate: critically evaluate alternate assumptions, approaches, procedures and trade-offs.",
        "CO 3:-Apply: apply engineering knowledge for the design and development of systems in an ethical and "
        "eco-friendly manner, as a member or leader of a team.",
        "CO 4:-Analyze: analyse the system and communicate the inferences in written and oral form.",
        "CO 5:-Create: innovate, design and develop systems that address real problems, and keep learning "
        "after the project ends."])]),
    ("11. PO and PSO Mapping", [("p", "The mapping of those outcomes to the programme outcomes and the "
                                       "programme specific outcomes is Table 8.1 of the report, to be "
                                       "completed with the guide before binding.")]),
    ("12. Future Scope", grab("12.") or [("p", "Four things are ready to be built on top of what is here: "
        "identifiers instead of display names at the identity edges, more than one department per deployment, "
        "a checker that vetoes a score, and the attendance sheet as a record of its own.")]),
    ("13. Limitations", grab("13.") or [("p", "The system is one department's shape of a workflow. There is no "
        "mobile application, no offline editing, no timetable constraint solver, and no attestation of an "
        "uploaded file.")]),
    ("14. Achievement Details", [("b", ["Best paper award details - none to report for this semester.",
                                        "Competition winner or runner-up details - the institute round entry, "
                                        "certificate in Appendix IV.",
                                        "Consultancy details - none."])]),
    ("15. Privacy note for users", [("p", first("18.") or
        "What is stored about a person is their name, their institute e-mail address, their role, their "
        "department and the work they own. Passwords are hashed, the assistant keeps no transcript, and a "
        "file is kept by identifier with its owner recorded beside it.")]),
]


import pprint

V["references"] = refs
V["appendix_titles"] = TITLES
V["appendix_slots"] = SLOTS
V["appendix_notes"] = NOTES
V["user_manual"] = manual
V["abbreviations"] = V["abbreviations"][:16]
V["manual_appendix"] = "APPENDIX VI"

head = VARS.read_text().split("STUDENTS = [")[0]
body = "STUDENTS = " + pprint.pformat(mod.STUDENTS, width=112, sort_dicts=False) + "\n\n"
body += "V = " + pprint.pformat(V, width=112, sort_dicts=False, indent=4) + "\n"
VARS.write_text(head + body)

spec2 = importlib.util.spec_from_file_location("tvy", VARS)
m2 = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(m2)
W = m2.V
print("keys:", len(W), "| references:", {k: len(v) for k, v in W["references"].items()},
      "| total", sum(len(v) for v in W["references"].values()))
print("appendices:", [t for t, _ in W["appendix_titles"]])
print("manual topics:", len(W["user_manual"]), "| abbreviations:", len(W["abbreviations"]),
      "| students:", len(m2.STUDENTS))
