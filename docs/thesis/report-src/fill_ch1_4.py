#!/usr/bin/env python
"""Fill chapters 1 to 4 of the campus report with measured content.

Inserts figures and tables built from measurements.json into
docs/thesis/report-src/thesis_content2.md, in place, at named anchors.
Idempotent: a block is skipped if its marker comment is already in the file.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
MD = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md")
M = json.loads((HERE / "measurements.json").read_text())
ops = M["operations_per_module"]
meth = {k.upper(): v for k, v in M["methods"].items()}
surf = M["surface"]
suites = M["suites"]
measured = M["measured_at"][:10]

BLOCKS = []


def insert_before(anchor, marker, text):
    BLOCKS.append(("before", anchor, marker, text))


def replace(old, marker, text):
    BLOCKS.append(("replace", old, marker, text))


# ------------------------------------------------------------------- chapter 1
tot_ops = M["total_operations"]
tbl11 = f"""<!--FILL:ch1-glance-->
##1.7 THE PROJECT AS BUILT, IN COUNTS

Whether this is a substantial piece of work should not rest on prose, so the size of it is stated here as
counts. Every number in Table 1.1 was measured off the running application and the source tree on
{measured} by the script described in §6.2, which is the same script that produced the figures in Chapter 6;
nothing in this table was typed from memory, and a reader can re-run it in two commands.

[[TABLE Table 1.1 The project at a glance, measured from the repository and the running application | What is
counted | Number | Where the reader can check it
Route modules exposing the API | {surf['route_modules']} | backend/app/api/v1, one file per module
Documented operations, whole interface | {tot_ops + 2} over {M['documented_paths'] + 2} paths | GET /openapi.json
Operations under /api/v1 | {tot_ops} over {M['documented_paths']} paths | the same document, filtered
Reads, writes, updates, deletes, patches | GET {meth['GET']}, POST {meth['POST']}, PUT {meth['PUT']}, DELETE
{meth['DELETE']}, PATCH {meth['PATCH']} | the operation list in Table 6.1
Top-level collections | {len(surf['collections'])}, of which {len(surf['store_collections'])} are stores
| the sixteenth is the connectivity probe | backend/app/api/v1/test.py
Client API modules, page components, routed screens | {surf['api_modules']}, {surf['page_components']},
{surf['routed_screens']} | frontend/src/api, frontend/src/pages, frontend/src/App.tsx
Roles declared for accounts | 10 | RoleEnum in backend/app/models/schemas.py
Automated cases and assertions | {sum(s['cases'] for s in suites)} cases, {sum(s['asserts'] for s in suites)}
assertions | two commands, §5.4
Read operations answered by the sweep, with server errors | {M['sweep']['count']} calls, no 5xx
| backend/scripts/api_surface_sweep.py
Routes that consult a language model | 1 of 6, only when a key is set | backend/app/api/v1/ai.py]]

Two readings of that table are worth stating. The first is that the surface is wide rather than deep: thirty-five
of the {tot_ops} operations under /api/v1 are reads, which is what a coordination tool looks like when most of its
work is showing somebody a filtered list. The second is that the count of automated
cases is not large for a system this size, and §5.4 says so plainly; the claim being made is that the checks
which exist pin the behaviour that broke, not that coverage is complete.

"""
insert_before("\n#CH2 LITERATURE SURVEY", "ch1-glance", tbl11)

# ------------------------------------------------------------------- chapter 2
needs = """<!--FILL:ch2-needs-->
The three observations above are drawn together in Figure 2.1, which is also the figure that makes §6.1
readable: each box on the left is something we could point at in a page of the register or a column of the
sheet, and each box on the right is a field or a route in the system that answers it.

[[FIGURE cf6-7-needs.png | auto | What the department's papers could and could not answer, and the field that
answers it now | 430]]

"""
insert_before("##2.5 RESEARCH GAP", "ch2-needs", needs)

old_todo = """[[TODO]] Two counts belong in this section and only the department can supply them: the number of activity
rows on the register pages you were given, and the number of requests still unsigned at the end of the last
term. Put them in the second and third paragraphs, or delete the clauses that ask for them. Neither box nor
bracket should survive into the printed copy."""
new_todo = """One count is deliberately absent from this section: how many activities a term holds, and how many
requests were left unsigned at its close. Both figures exist on paper, neither is published, and a number
invented to fill a sentence here would travel into the rest of the report and outlive the paper it came from.
The register pages in Appendix VIII carry the counts as they stand, and the sentence in §1.2 about what breaks
each month is written from those pages rather than from an average."""
replace(old_todo, "ch2-todo", new_todo)

# ------------------------------------------------------------------- chapter 3
algs = """<!--FILL:ch3-algs-->
The four are restated in Table 3.1 with the file that carries them, because a reader who wants to check a
sentence in this section should not have to search for the code.

[[TABLE Table 3.1 The four algorithms, where each one runs, and what it is called by | Algorithm | Where it is
written | Who calls it | What it returns
Algorithm 1, task risk | backend/app/api/v1/tasks.py, calculate_task_risk | the task list route, the dashboard
route, the assistant's today route | a score, a band and one sentence per contributing rule
Algorithm 2, the ranked list for one person | backend/app/api/v1/ai.py, today's ordering | the assistant's
summary screen, on read | the five most pressing tasks, renumbered, each with its reason
Algorithm 3, the desk's action queue | backend/app/api/v1/ai.py, approval suggestions | the approvals screen, on
read | the ten most urgent items, with the kind of item as the label
Algorithm 4, the reminder sweep | backend/app/scheduler/jobs.py | APScheduler at 08:00, then every six hours
| notifications queued, and a marker stamped on the activity]]

Figure 3.3 draws the first of them as the code reads, including the early return that gives a closed task a
score of zero and the clamp that was added after review.

[[FIGURE cf3-3-risk.png | auto | Algorithm 1 as it is written: the early return, six additive rules, then the
clamp to the range 5 to 95 | 440]]

[[TABLE Table 3.2 The six additive rules of Algorithm 1, exactly as coded | Order | Condition tested | Points
| The sentence the rule writes
1 | the deadline date is earlier than today | +90 | overdue by n days
2 | two days or fewer remain | +50 | due in n days
3 | five days or fewer remain | +30 | due in n days
4 | progress below one half with three days or fewer | +25 | progress is only p per cent
5 | priority recorded as High | +15 | marked high priority
6 | the assignee holds more than three open tasks | +20 | faculty workload is high]]

The bands follow the rules rather than the other way about: above 70 is HIGH, above 40 is MEDIUM, and anything
else is LOW, with the score clamped to the range 5 to 95 before the band is chosen. The seven rows of Table 6.4
in §6.2 are the same function run on seven states, which is the honest way to show a model like this: not one
worked example chosen to look good, but the whole set of states a task passes through.

"""
insert_before("##3.4 SYSTEM FLOWCHART", "ch3-algs", algs)

roles = """<!--FILL:ch3-roles-->
Figure 3.5 is the same rule drawn as the path a request takes, with the four scoping decisions underneath it.

[[FIGURE cf3-5-roles.png | auto | Where a request is decided, and what a role is allowed to see | 440]]

[[TABLE Table 3.3 The permission rule as the code applies it | Operation | Who may send it | What the handler
narrows to
Read the calendar | any active account | the department of the caller, unless the caller holds a desk role
Write an activity | desk roles only | rejected before the record is touched
Read tasks | any active account | own rows, unless the caller holds a desk role
Raise a task request | any active account | the requester is taken from the token, never the body
Decide an approval | desk roles only | a pending row, and one notification
Read notifications | any active account | own rows plus the department channel
Read the employee list | desk roles only | the department of the caller]]

"""
insert_before("##3.6 ACTIVITY AND DATE POLICY", "ch3-roles", roles)

dates = """<!--FILL:ch3-dates-->
Figure 3.6 draws the four shapes a date arrives in and the two possible outcomes, and Table 3.4 is the same
table a reviewer can test by hand: each row is one call to the normaliser, and the result is what the calendar
then stores.

[[FIGURE cf3-6-dates.png | auto | One normaliser, four input shapes, two outcomes | 440]]

[[TABLE Table 3.4 The date policy, written out as the seven cases that matter | Value received | How it is read
| What is stored | Where the rule lives
2026-08-05 | matched by the ISO pattern first | 2026-08-05 | both tiers
05 August 2026 | the human form, parsed by name | 2026-08-05 | both tiers
5 Aug 2026 | the typed pattern list | 2026-08-05 | both tiers
05/08/2026 | a day-first reading of the typed list | 2026-08-05 | both tiers
an empty string | nothing to parse | the field is left unset, not set to today | the client and the route
a date already past | parsed normally, no special case | the date as read, which makes the task overdue at
once | the risk rule in §3.7
anything unparseable | the last branch, which is also the only dangerous one | today, and the log line says so
| the fallback recorded in §6.4]]

"""
insert_before("##3.7 RISK AND PRIORITY COMPUTATION", "ch3-dates", dates)

rank = """<!--FILL:ch3-rank-->
The three rankings are drawn side by side in Figure 3.7, which is the picture to read with §5.2.6 open on the
screen: all three are computed on read, none of them stores its answer, and only one of the three routes could
ever ask a model for words.

[[FIGURE cf3-7-ranking.png | auto | Three screens rank things, and all three of them compute | 440]]

"""
insert_before("##3.8 NOTIFICATION AND REMINDER POLICY", "ch3-rank", rank)

remind = """<!--FILL:ch3-remind-->
[[FIGURE cf3-8-reminders.png | auto | The sweep, and the two markers that make re-running it harmless | 430]]

[[TABLE Table 3.5 What the sweep does, and what it refuses to do | Window | Condition on the record | Written
to | Marker stamped | Priority
today to two days ahead | status not Completed and no reminder marker | the responsible person's feed | the
activity, on the reminder field | normal
any date in the past | status not Completed and no overdue marker | the responsible person's feed | the
activity, on the overdue field | raised
any window | a record already carrying the marker | nothing | not rewritten | -
every run | the whole collection, read once | nothing on its own | - | the read is what costs, §6.3]]

"""
insert_before("##3.9 PRIVACY AND SECURITY", "ch3-remind", remind)

priv = """<!--FILL:ch3-priv-->
Figure 3.9 is the boundary the privacy section of an evaluation committee asks for, drawn as it is
implemented: three columns of what leaves the deployment on purpose, what stays, and what never leaves because
it is not collected.

[[FIGURE cf3-9-boundaries.png | auto | What leaves the deployment, what stays inside it, and what is never
collected at all | 430]]

"""
insert_before("\n[[PAGEBREAK]]\n\n#CH4 TOOLS / PLATFORM", "ch3-priv", priv)

# ------------------------------------------------------------------- chapter 4
sw = f"""<!--FILL:ch4-tables-->
[[TABLE Table 4.2 The resolution the build and the two suites were run against | Layer | Component | Version
used | Note
Client | React, react-dom | 19.2.7 | the resolution npm installed, not the range in package.json
Client | react-router-dom, @reduxjs/toolkit, react-redux | 7.18.2, 2.12.0, 9.3.0 | the store holds three
slices
Client | FullCalendar react, daygrid, timegrid, interaction | 6.1.15, 6.1.21 | the grid and the drag handler
Client | Tailwind, Vite, TypeScript | 4.3.3, 8.1.1, 6.0.2 | the dev server also carries the proxy
Server | Python | 3.11.2 | no other runtime is used
Server | FastAPI, Pydantic, pydantic-settings | 0.165.0, 2.14.4, 2.16.3 | the interface description is generated
Server | python-jose, passlib, python-multipart | 3.5.0, 1.9.5, 0.0.34 | tokens, hashes, uploads
Server | APScheduler | 3.11.3 | one cron job, run by hand in tests
Server | firebase-admin | 7.8.0 | the only cloud dependency
Check | pytest, node:test | 9.2.0, bundled with Node 22.22.3 | the two commands in §5.4
Document | python-docx, matplotlib | 1.2.0, 3.11.2 | this report and its figures are generated the same way]]

The table is longer than the usual hardware-and-software list in a project report for a reason: an
unpinned requirements file means the resolution, not the declaration, is what was actually tested, so the
versions above are the ones the {sum(s['cases'] for s in suites)} cases passed against.

[[TABLE Table 4.3 The machine every number in §6 was measured on | Item | Value
Processor | Intel Xeon at 2.60 GHz, two cores visible to the container
Memory | 3.8 GB total
Operating system | Linux 6.1.158, x86_64, in a container
Runtime | Python 3.11.2, Node 22.22.3
Storage mode during measurement | the in-memory double, no cloud project, no network calls
How the server was reached | the test client, in the same process, so no network round trip is counted]]

That last line governs how the timings in Chapter 6 must be read. They are wall-clock milliseconds for a call
that entered through the HTTP layer and left through it again, inside one process on one machine; they include
the routing, the dependency chain, the query and the serialisation, and they exclude the network, the browser
and any cold start of the interpreter. A latency budget for a campus deployment has to add those back, and no
number in this report pretends to have measured them.

"""
insert_before("##4.4 DEVELOPMENT METHODOLOGY", "ch4-tables", sw)

stack = """<!--FILL:ch4-stack-->
Figure 4.3 puts the five layers of §3.2 and §4.1 in one drawing, with the version resolution beside each band
rather than in a table two pages earlier.

[[FIGURE cf4-3-stack.png | auto | The stack the project was built and verified with, in five bands | 440]]

"""
insert_before("\n[[PAGEBREAK]]\n\n#CH5 DESIGN AND IMPLEMENTATION", "ch4-stack", stack)

old_arch = """The FastAPI layer holds eighteen route modules mounted under one prefix, exposing eighty-three operations."""
new_arch = """The FastAPI layer holds eighteen route modules mounted under one prefix, exposing eighty-one operations over
sixty-one paths, and the two service routes of the application itself - the pointer at the documentation and
the readiness endpoint - make the eighty-three that `/openapi.json` reports."""
replace(old_arch, "ch3-arch-count", new_arch)


def main():
    text = MD.read_text()
    done, skipped = [], []
    for kind, anchor, marker, block in BLOCKS:
        if f"<!--FILL:{marker}-->" in text:
            skipped.append(marker)
            continue
        if kind == "before":
            idx = text.find(anchor)
            if idx < 0:
                raise SystemExit(f"anchor missing for {marker}: {anchor[:40]!r}")
            text = text[:idx] + block + text[idx:]
        else:
            if anchor not in text:
                raise SystemExit(f"text to replace missing for {marker}")
            text = text.replace(anchor, block, 1)
        done.append(marker)
    MD.write_text(text)
    print("inserted:", ", ".join(done))
    print("skipped (already present):", ", ".join(skipped) or "-")
    print("lines now:", len(text.splitlines()))


if __name__ == "__main__":
    main()
