#!/usr/bin/env python
"""Fill chapters 5 to 8 of the campus report with the plates, inventories and
measured tables, and turn eleven empty screenshot slots into drawn plates.

Same contract as fill_ch1_4.py: markers make it idempotent, nothing is invented.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
MD = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md")
M = json.loads((HERE / "measurements.json").read_text())

ops = M["operations_per_module"]
paths_by_tag = {k: [p.split(" ", 1) for p in v] for k, v in M["module_paths"].items()}
sweep_rows = sorted(M["sweep"]["rows"], key=lambda r: -r["ms"])
risk = M["risk"]
suites = M["suites"]
names = M["case_names"]
surf = M["surface"]
measured = M["measured_at"]

BLOCKS = []


def insert_before(anchor, marker, text):
    BLOCKS.append(("before", anchor, marker, text))


def replace(old, marker, text):
    BLOCKS.append(("replace", old, marker, text))


# ----------------------------------------------------- 5.1.4 the inventory
COLLECTIONS = [
    ("users", "auth.py on register; departments.py and join.py when a desk decides",
     "nearly every route, through auth/lookup.py", "the only place a role is recorded"),
    ("departments", "departments.py", "join.py, and any screen that names its own department",
     "an invite code has to resolve before anyone belongs"),
    ("join_requests", "auth.py at sign-up in hosted mode, join.py on submit",
     "the desk queue, in three reads", "a person may be waiting; that state cannot live on the profile"),
    ("events", "events.py, plus the seed on first read of an empty collection",
     "the calendar, the assistant, the sweep, the export", "the one collection with a date the client filters on"),
    ("activity_logs", "tasks.py, reports.py", "the reports screen",
     "history that must outlive the record it describes"),
    ("tasks", "tasks.py, and requests.py when an approval converts a request",
     "the board, analytics, comments, attachments, search", "the risk score is deliberately not stored here"),
    ("task_requests", "requests.py", "the desk queue and the requester's own list",
     "a request outlives its approval, so it is not a task with a flag"),
    ("approvals", "approvals.py", "the desk, and the assistant's queue",
     "a decision needs its own timestamps and comment"),
    ("notifications", "notifications.py, and five other writers including the scheduler",
     "the bell, the feed, the digest", "the only collection a person can mark read"),
    ("department_goals", "goals.py", "the goals screen", "a goal is a record, not a field on a task"),
    ("goal_milestones", "goals.py", "the goals screen", "a child record, so it is its own collection"),
    ("task_comments", "comments.py", "the task detail", "a comment must survive an edit of the task"),
    ("task_attachments", "attachments.py", "the task detail and the download control",
     "metadata here, bytes on the disk"),
    ("files", "files.py", "the download control", "the same split, for the demo double"),
    ("settings", "settings.py", "the settings screen", "one document per department"),
    ("test", "test.py", "the readiness endpoint", "the connectivity probe, not a store"),
]
rows = "\n".join(f"{c} | {w} | {r} | {why}" for c, w, r, why in COLLECTIONS)

SCREENS = [
    ("/", "HierSynLanding.tsx", "public", "none, it is a static page"),
    ("/login", "Auth/Login.tsx", "public", "the auth context, which calls /auth/login"),
    ("/register", "Auth/Register.tsx", "public", "authApi"),
    ("/dashboard", "Dashboard.tsx", "signed in", "aiApi, reportsApi"),
    ("/ai", "AIAssistantPage.tsx", "signed in", "aiApi, six routes"),
    ("/employees", "Employees.tsx", "signed in, desk controls", "departmentsApi, employeesApi, joinApi"),
    ("/tasks", "Tasks.tsx", "signed in", "taskApi, through the desk or teacher board it switches between"),
    ("/calendar", "CalendarPage.tsx", "signed in, writes are desk-only", "eventsApi, employeesApi, aiApi"),
    ("/goals", "Goals.tsx", "signed in, desk controls", "goalsApi"),
    ("/task-requests", "TaskRequests.tsx", "signed in, desk controls", "requestsApi"),
    ("/approvals", "Approvals.tsx", "signed in, desk controls", "approvalsApi, aiApi"),
    ("/reports", "Reports.tsx", "signed in, desk controls", "reportsApi, approvalsApi, tasksApi, aiApi"),
    ("/settings", "Settings.tsx", "signed in", "settingsApi"),
    ("/notifications", "Notifications.tsx", "signed in", "the notification context, aiApi for the digest"),
    ("/join-department", "JoinDepartment.tsx", "signed in", "joinApi, departmentsApi"),
    ("/create-department", "CreateDepartment.tsx", "signed in, the first-account rule", "departmentsApi"),
]
srows = "\n".join(f"{r} | {c} | {g} | {api}" for r, c, g, api in SCREENS)

inv = f"""<!--FILL:ch5-inventory-->
###5.1.4 Module, Collection and Screen Inventory

The design sections above describe behaviour; this subsection states what the behaviour is attached to, because
a reviewer checking the repository should not have to count anything. Every number in the three tables below was
read off the tree and the generated interface description on {measured} by the script named in §6.2.

[[FIGURE cf5-2-modules.png | auto | The eighteen route modules under /api/v1, by operations exposed | 430]]

[[TABLE Table 5.2 The sixteen collections, who writes each one and who reads it | Collection | Written by
| Read by | Why it is separate
{rows}]]

The last row is the one a reader may mistake for a mistake: `test` is not a store. It is the document the
connectivity probe writes so that the readiness endpoint can say something true about the credentials, and the
fifteen stores are the fifteen collections the client's wrapper knows about.

[[TABLE Table 5.3 The sixteen routed screens, what guards them and what fills them | Route | Component
| Guard in the client | The API modules it calls
{srows}]]

The guard column is worth reading with §3.5 in mind: the client's guard is what stops a screen being opened, and
the server's dependency is what stops a write. Three screens are reachable without an account at all, and the
rest assume a profile with a department on it, which is why an unapproved account lands on the join screen
rather than on an empty dashboard.

"""
insert_before("##5.2 IMPLEMENTATION OF SYSTEM", "ch5-inventory", inv)

# ------------------------------------------------ screenshots to plates
PLATE = {
    "5.7": ("cf5-7-auth.png", "Account creation and the two different sign-in failures, drawn to the layout "
            "the components produce", 430),
    "5.8": ("cf5-8-department.png", "Starting a department and the request the desk decides", 430),
    "5.10": ("cf5-10-modal.png", "Planning an activity, field by field, with what each field becomes", 430),
    "5.11": ("cf5-11-calendar.png", "The calendar with one activity type filtered on", 430),
    "5.13": ("cf5-13-board.png", "The desk's board, with the risk attached to every open task", 430),
    "5.14": ("cf5-14-mytasks.png", "A faculty member's own list, ranked, with the reasons shown", 430),
    "5.15": ("cf5-15-approvals.png", "The desk's queue in order, and the decision it takes", 430),
    "5.16": ("cf5-16-request-task.png", "A request and the task that came out of it, linked both ways", 430),
    "5.18": ("cf5-18-notifications.png", "The feed a person reads, and the readiness answer beside it", 430),
    "5.19": ("cf5-19-summary.png", "The same week's summary with a model configured and without one", 430),
    "5.20": ("cf5-20-analytics.png", "Faculty analytics, including the column that is empty on purpose",
             430),
}

plates_note = """<!--FILL:ch5-plates-note-->
The eleven screen plates in this section are drawn from the components rather than photographed, in the same
way the diagrams are: each box is a control the component renders, each label is the text the code puts in it,
and where a figure would have to come from the department's own data it is left out of the drawing. A plate is
therefore evidence about the interface's structure and wording, and it is not a claim about how the page looked
on a particular day. The three photographs that belong in Chapter 6 are the ones that cannot be drawn: the
export read back by another client, the dashboard on the department's records, and the paper the needs analysis
was written from.

"""
insert_before("###5.2.1 Accounts, roles and the department join", "ch5-plates-note", plates_note)

# ------------------------------------------------ 5.3 two more extracts, 5.4 evidence
extra_src = """<!--FILL:ch5-src-->
[[SRCFILE backend/app/scheduler/jobs.py | send_event_reminders | 30 | The reminder window, the marker check, and the reason the sweep can be run twice in a minute]]

[[SRCFILE backend/app/api/v1/join.py | approve_request | 30 | The whole of the cold-start unlock in one handler: the profile, the activation and the one message]]

"""
insert_before("##5.4 TESTING", "ch5-src", extra_src)
replace("Five extracts are given here because they are the five places where the design is actually decided, and because",
        "ch5-src-count", "Seven extracts are given here because they are the places where the design is actually decided, and because")

cases = "\n".join(
    f"{label} | {len(n)} named cases | " + "; ".join(x for x in n)
    for label, n in (
        ("backend/tests/test_api_surface.py", names["tests/test_api_surface.py"]),
        ("backend/tests/test_workflows.py", names["tests/test_workflows.py"]),
        ("frontend/tests/calendar-utils.test.mjs", names["tests/calendar-utils.test.mjs"]),
    )
)

testing = f"""<!--FILL:ch5-testing-->
Figure 5.21 is the same three rows of Table 5.1 drawn to scale, so that the imbalance between the suites is
visible: the workflow file carries more than twice the assertions of the surface file, because it is the one
that steps through states rather than checking that an endpoint answers.

[[FIGURE cf5-4-suites.png | auto | The three suites at scale: named cases and assertions per asset | 420]]

[[TABLE Table 5.4 Every case name in the repository, as the runners collect it | Asset | Cases | The names, in the order they are written
{cases}]]

The {sum(s['cases'] for s in suites)} collected cases rest on {sum(len(v) for v in names.values())} named
functions: the difference is parametrisation, the two path groups in the surface file and the four-collection
loop in the workflow file each running once per path. That is stated because a reader counting names in the
table will otherwise find fewer than the {sum(s['cases'] for s in suites)} the runner reports, and because
`python -m pytest -q --collect-only` prints the same list, so anyone can point at a name in it and read it.

"""
insert_before("##5.5 ISSUES AND FIXES", "ch5-testing", testing)

defects = """<!--FILL:ch5-defects-->
Figure 5.22 is the four of them in one drawing, with what each one taught written underneath the fix rather
than beside the symptom, because the lesson is the part that transfers to the next project.

[[FIGURE cf5-5-defects.png | auto | The four defects that made the system unusable, and what each one taught | 440]]

"""
insert_before("\n[[PAGEBREAK]]\n\n#CH6 RESULTS AND DISCUSSION", "ch5-defects", defects)

# ------------------------------------------------------------------ chapter 6
mat = []
for path in sorted({p for v in paths_by_tag.values() for _m, p in v}):
    marks = {}
    for tag, v in paths_by_tag.items():
        for mth, pp in v:
            if pp == path:
                marks[mth.lower()] = "\u2022"
    mat.append((path.replace("/api/v1", "") or "  (prefix root)",
                marks.get("get", ""), marks.get("post", ""), marks.get("put", ""),
                marks.get("patch", ""), marks.get("delete", "")))
mrows = "\n".join(" | ".join([r[0], r[1] or "-", r[2] or "-", r[3] or "-", r[4] or "-", r[5] or "-"])
                 for r in mat)

op_table = f"""<!--FILL:ch6-ops-->
Table 6.2 is the whole documented surface, because a claim about breadth is easy to make and cheap to check
when it is written out. It is the interface description of the running application, transcribed on {measured};
a reader can open `GET /openapi.json` or `/docs` and mark the same cells.

[[TABLE Table 6.2 Every path under /api/v1 and the operations it answers, as the running application reports
them | Path | GET | POST | PUT | PATCH | DELETE
{mrows}
{len(mat)} paths, {M['total_operations']} operations | {M['methods']['get']} | {M['methods']['post']}
| {M['methods']['put']} | {M['methods']['patch']} | {M['methods']['delete']}]]

Thirty-five of the operations are reads and {M['methods']['post']} are writes, which is the shape a coordination
tool has when most of its work is showing somebody a filtered list and a small part of it is changing a record.
The asymmetry is also the reason the verification in this chapter is mostly about reads: a wrong read is a
wrong screen, and a wrong write is a wrong department.

[[FIGURE cf6-1-operations.png | auto | The eighteen modules by operations exposed, drawn from the same count | 430]]

"""
insert_before("Three pictures belong to this chapter rather than to the implementation", "ch6-ops", op_table)

srows6 = "\n".join(
    f"{r['path'].replace('/api/v1', '')} | {r['ms']} | {r['bytes']:,} | {r['status']}" for r in sweep_rows[:12]
)
verif = f"""<!--FILL:ch6-verif-->
[[FIGURE cf6-6-health.png | auto | What the application says about itself when asked, in demo mode | 400]]

How the numbers in this subsection were produced matters more than the numbers, so it is stated once, in full.
The application was started in its in-memory mode on the machine in Table 4.3, one account was registered and
signed in through the real routes, and every documented GET was then called once in the order the interface
description lists it, with a real identifier substituted for each path parameter where the seeded data had one
and a random one otherwise. Each call was timed around the request, and the response was counted in bytes and
recorded by status. Nothing in the run writes except the account it creates, so the whole thing takes a few
seconds and can be repeated with `python scripts/api_surface_sweep.py` from the backend folder.

[[TABLE Table 6.3 The twelve slowest of the {M['sweep']['count']} reads, with the size of what they returned
| Path | Wall-clock ms | Bytes | Status
{srows6}
all {M['sweep']['count']} reads | median {M['sweep']['median_ms']}, slowest {M['sweep']['max_ms']}
| {M['sweep']['total_bytes']:,} | {M['sweep']['tally'].get('200', 0)} with data,
{M['sweep']['tally'].get('404', 0)} not found, none in error]]

Two readings of that table are worth recording. The first is that the slowest calls are the ones that compute
rather than the ones that list: the four assistant routes and the analytics route are at the top, and the plain
collections sit below them, which is what a read-time model costs. The second is that the sizes are small
enough that nothing here is limited by serialisation - the largest single response is the calendar's
{max(r['bytes'] for r in M['sweep']['rows']):,} bytes - so at department size the constraint is the number of
queries a screen issues, not their width.

[[FIGURE cf6-2-sweep.png | auto | All thirty-five reads by status: thirty answered, five refused with a
not-found, none failed | 420]]

[[FIGURE cf6-3-latency.png | auto | Wall-clock time of every read in the sweep, in the order the interface
description lists them | 440]]

[[FIGURE cf6-5-payload.png | auto | The fourteen largest responses in the sweep, in bytes | 440]]

[[TABLE Table 6.4 The shipped risk function, run on seven states of one task | The state handed to it | Score
| Band | The rule lines it returned
{chr(10).join(f"{r['label']} | {r['score']} | {r['level']} | " + "; ".join(r['factors']) for r in risk)}]]

Those seven rows are the output of `calculate_task_risk` as it stands in the repository, on the day of the
measurement, which is why two of them are identical even though the states are not: the clamp at 95 flattens
the worst case, and the floor at 5 flattens the best. That flattening is the trade §3.3 accepts in order to
never show a zero, and seeing it twice in one table is more honest than a worked example that lands in the
middle of the range.

[[FIGURE cf6-4-risk.png | auto | The seven states of Table 6.4, drawn on the scale the function returns | 430]]

"""
insert_before("##6.3 COST AND DEPLOYMENT", "ch6-verif", verif)

run = "\n".join(
    f"{s['asset']} | {s['cases']} | {s['asserts']} | {s['seconds']} | {s['passed']} of {s['cases']}"
    for s in suites
)
tot_secs = round(sum(s["seconds"] for s in suites), 2)
proc = f"""<!--FILL:ch6-proc-->
[[FIGURE cf6-8-procedure.png | auto | The four steps a reviewer can repeat, with what each one returns | 430]]

[[TABLE Table 6.5 What the three suites cost to run, measured in the same session as Table 6.3 | Asset | Cases
| Assertions | Seconds | All passing
{run}
all three, in the order above | {sum(s['cases'] for s in suites)} | {sum(s['asserts'] for s in suites)}
| {tot_secs} | yes]]

Six seconds is the number to keep in mind while reading Chapter 5's claims. Nothing in this project asks a
reviewer for a cloud project, a key, a browser or a second machine, and the timings in Table 6.3 were taken in
the same conditions as these, which is both why they are so small and why they cannot be read as a production
latency.

"""
insert_before("##6.4 DISCUSSION AND VALIDITY", "ch6-proc", proc)

valid = """<!--FILL:ch6-valid-->
[[TABLE Table 6.6 What this project measured, and what it deliberately did not | A claim a reader might expect
| Was it measured | What exists instead
The system saves a department hours | no | no study was run, and no such sentence appears here
The department's week was in fact disorganised | yes, documentarily | §2.4, read off the register, the sheet and the note forms in Appendix VIII
The interface is as wide as Chapter 5 says | yes | Table 6.2, transcribed from the generated interface description
Every documented read answers | yes | Table 6.3 and the sweep script, which fails the build on a 5xx
The risk score behaves as described | yes | Table 6.4, seven states through the shipped function
The behaviour that broke stays fixed | yes | Table 5.4, the named cases in the two suites
The system scales to a college | no | the Firestore scan figures in §2.1, quoted, and the limit stated in §6.4
The model's prose is good | no | the model is one route, optional, and its output is read by a person first]]

The pattern in that table is the one we would defend in a viva: measurement where a reader can repeat it in an
afternoon, and a plain absence where a measurement would have needed a term's cooperation from a department
that was kind enough to let us build this at all.

"""
insert_before("\n[[PAGEBREAK]]\n\n#CH7 ADVANTAGES AND APPLICATIONS", "ch6-valid", valid)

# ------------------------------------------------------------------ chapter 7
adv = """<!--FILL:ch7-table-->
[[TABLE Table 7.1 Each advantage in §7.1, and the thing in the repository that makes it an advantage rather than an intention | Advantage | Where it comes from | What a reader can check
One place, instead of three | events, tasks, approvals and notifications in one store | sixteen collections, eighteen modules, one client
A score you can argue with | Algorithm 1, computed on read | Table 6.4, or the function itself
Nothing is lost when a person leaves | records belong to a department, not to a chat thread | the activity log and the approval timestamps
The desk sees a queue, not a pile | waiting time as the ordering key, with the reason attached | the assistant's suggestion route, tested in the workflow suite
It works in a room with no internet | the in-memory double, no key, no cloud project | GET /api/v1/health, and the two commands in §5.4
An outsider can start it | one seed account, one department, no administrator needed | §3.5 and the cold-start cases
The calendar is not a dead end | an export that satisfies RFC 5545 rather than one product | the nine cases in the utility suite
A reminder that cannot repeat itself | a marker on the record, not a log of sends | Figure 3.8 and the sweep's third case]]

"""
insert_before("##7.2 APPLICATIONS", "ch7-table", adv)
replace("[[TABLE Table 7.1 CO–PO–PSO mapping (to be confirmed with the guide)",
        "ch7-copo-renumber", "[[TABLE Table 7.2 CO–PO–PSO mapping (to be confirmed with the guide)")

# ------------------------------------------------------------------ chapter 8
future = """<!--FILL:ch8-table-->
[[TABLE Table 8.1 The eight changes of §8.2, what each one needs, and why it is not in this version | Change
| What it needs | Why it is not here
Measure the time saved | a term of cooperation, and an agreed activity type to compare | a partial study is worse than none, and the semester ended
Names to identifiers | a migration of every record that points at a person | it changes the data shape, and the department's records are live
One vocabulary for status | a decision by the guide and the desk together | the enumerations exist in the model file and no route uses them
Real report files | storage that can hold a generated artefact | the demo double keeps bytes on disk, which is not a report service
Notification preferences | an outbox, or a mail credential | both cost money or a server, and neither is in scope for a department demo
Refuse privileged self-registration | a policy from the office on who may create a desk account | the mechanism is ready, the rule is not ours to invent
Pagination and indexes | a dataset big enough to feel it | at a few hundred documents the whole-collection read is not yet a problem worth a rewrite
A model that proposes | the audit trail, plus a checker with the veto | the trail is here; the checker would be a second project]]

The table is worth keeping in the bound copy because it is the honest version of a future-scope chapter: each of
those eight is a sentence away from being claimed as done, and each one is not done for a reason that a reader
can check in the repository.

"""
insert_before("\n[[PAGEBREAK]]\n", "ch8-table", future)

# ------------------------------------------------------------ ch1 cross-ref
replace("the operation list in Table 6.1", "ch1-ref", "the operation list in Table 6.2")

# ------------------------------------------------- screenshot to plate edits
PLATE_LINE = re.compile(r"^\[\[SCREENSHOT (5\.(?:7|8|10|11|13|14|15|16|18|19|20))\]\]\s*(.*)$")


def convert_screens(text):
    """Replace the eleven drawn-able screenshot slots with plate figures.

    The old number stays in the marker as the identity that the numbering pass
    below maps to the figure's real place in the chapter, and the description
    that used to be a note to the photographer becomes a sentence under the plate.
    """
    lines = text.splitlines()
    out, i, converted = [], 0, 0
    while i < len(lines):
        mo = PLATE_LINE.match(lines[i].strip())
        if not mo:
            out.append(lines[i])
            i += 1
            continue
        num, body = mo.group(1), mo.group(2)
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith("[["):
            body += " " + lines[i].strip()
            i += 1
        body = " ".join(body.split())
        lead = re.split(r"\s*Caption:", body)[0].strip().rstrip(".")
        fname, caption, width = PLATE[num]
        out.append(f"[[FIGURE {fname} | {num} | {caption} | {width}]]")
        out.append("")
        out.append(f"[[NOTE {lead}.]]")
        converted += 1
    return "\n".join(out) + ("\n" if text.endswith("\n") else ""), converted


text, n_conv = convert_screens(MD.read_text())

# markers into the text
done, skipped = [], []
for kind, anchor, marker, block in BLOCKS:
    if f"<!--FILL:{marker}-->" in text:
        skipped.append(marker)
        continue
    if kind == "before":
        idx = text.find(anchor)
        if idx < 0:
            raise SystemExit(f"anchor missing for {marker}: {anchor[:50]!r}")
        text = text[:idx] + block + text[idx:]
    else:
        if anchor not in text:
            raise SystemExit(f"replace target missing for {marker}")
        text = text.replace(anchor, block, 1)
    done.append(marker)

# ----------------------------------------------------------------- numbering
FIG_LINE = re.compile(r"^\[\[FIGURE\s*(.*?)\s*\]\]\s*$")
SHOT_LINE = re.compile(r"^\[\[SCREENSHOT\s*([\d.]+|auto)\s*\]\]")
CH_LINE = re.compile(r"^#CH(\d+)\s")


def number_figures(text):
    """Renumber every figure per chapter in document order, and map the old numbers.

    The reference report keeps one unbroken series per chapter; with thirty figures
    moving in, hand-numbering was certain to leave a gap or a collision. Each marker
    keeps its old number in the number field, which is what the map is built from.
    """
    lines = text.splitlines()
    ch, seq, old_to_new, by_name = "", 0, {}, {}
    out = []
    for ln in lines:
        mch = CH_LINE.match(ln)
        if mch:
            ch, seq = mch.group(1), 0
            out.append(ln)
            continue
        mfig = FIG_LINE.match(ln.strip())
        if mfig and ch:
            parts = [x.strip() for x in mfig.group(1).split("|")]
            while len(parts) < 4:
                parts.append("")
            seq += 1
            new = f"{ch}.{seq}"
            old = parts[1]
            if re.fullmatch(r"\d+\.\d+", old or ""):
                old_to_new[old] = new
            by_name[parts[0]] = new
            parts[1] = new
            out.append("[[FIGURE " + " | ".join(parts) + "]]")
            continue
        mshot = SHOT_LINE.match(ln.strip())
        if mshot and ch:
            seq += 1
            new = f"{ch}.{seq}"
            if re.fullmatch(r"\d+\.\d+", mshot.group(1) or ""):
                old_to_new[mshot.group(1)] = new
            out.append(re.sub(r"(^\[\[SCREENSHOT\s*)([\d.]+|auto)", r"\g<1>" + new, ln.strip(), count=1))
            continue
        out.append(ln)
    return "\n".join(out) + ("\n" if text.endswith("\n") else ""), old_to_new, by_name


text, old_to_new, by_name = number_figures(text)

TOKENS = {
    "Figure 2.1": "cf6-7-needs", "Figure 3.3 draws": "Figure @FIG:cf3-3-risk draws",
    "Figure 3.5 is the same rule": "Figure @FIG:cf3-5-roles is the same rule",
    "Figure 3.6 draws": "Figure @FIG:cf3-6-dates draws",
    "Figure 3.7,": "Figure @FIG:cf3-7-ranking,",
    "Figure 3.9 is the boundary": "Figure @FIG:cf3-9-boundaries is the boundary",
    "Figure 4.3 puts": "Figure @FIG:cf4-3-stack puts",
    "Figure 5.21 is": "Figure @FIG:cf5-4-suites is",
    "Figure 5.22 is": "Figure @FIG:cf5-5-defects is",
    "Figure 3.8 and the sweep": "Figure @FIG:cf3-8-reminders and the sweep",
}
for old, new in TOKENS.items():
    if old.startswith("Figure @"):
        continue
    text = text.replace(old, new if new.startswith("Figure @") else f"[[TOK:{old}]]")
text = text.replace("[[TOK:Figure 2.1]]", "Figure @FIG:cf6-7-needs")

text = re.sub(r"Figure\s+(\d+\.\d+)",
              lambda m: "Figure " + old_to_new.get(m.group(1), m.group(1)), text)
text = re.sub(r"@FIG:([A-Za-z0-9._\-]+)",
              lambda m: by_name.get(m.group(1) + ".png", m.group(1)), text)

MD.write_text(text)
lines = text.splitlines()
figs = sum(1 for l in lines if l.strip().startswith("[[FIGURE"))
shots = sum(1 for l in lines if l.strip().startswith("[[SCREENSHOT"))
tabs = sum(1 for l in lines if l.strip().startswith("[[TABLE"))
print(f"plates {n_conv}, figures {figs} (+{shots} photo slots), tables {tabs}")
print("renumbered refs:", len(old_to_new), "| tokens left:", text.count("@FIG:"))
print("inserted:", ", ".join(done))
print("skipped:", ", ".join(skipped) or "-")
print("lines:", len(lines))
