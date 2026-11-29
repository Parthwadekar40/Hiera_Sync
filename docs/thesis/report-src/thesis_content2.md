#CH1 INTRODUCTION

##1.1 PROJECT BACKGROUND

S. B. Jain Institute of Technology, Management & Research runs its departmental work on three channels: a chat group for announcements, a shared spreadsheet for the calendar of activities, and paper notes that are signed at the Head of Department's desk. The people in that loop are not the problem; the medium is.

**HieraSync AI** is the PROJECT–I response to that. The scope was kept narrow. Fees, admissions, examinations and marks stay with the college ERP; this project covers the departmental layer above them, the part that had been running on paper and in the announcement group.

The word "AI" in the name needs an early explanation because it means something specific here. The system computes priorities from the records it already holds: how close a deadline is, how much progress has been made, how many tasks a person is holding, how long an approval has been waiting.

##1.2 PROBLEM STATEMENT

The problem can be written in one sentence: a department has no single place in which administrative work is
assigned, tracked, approved and measured, so the same information is repeated across chat, a spreadsheet and
paper, and each copy disagrees with the others. That breaks in five ways we could see happening every month,
and each one became a requirement.

- Announcements disappear. A circular posted in a group has no per-person state, so "did you see it" and "did
  you do it" collapse into one unanswered question.
- Deadlines carry no urgency. A task on paper is as urgent as a task due tomorrow, so everything looked equal
  and nothing looked important.
- Approvals go invisible once submitted. The requester cannot see where the note is, and the desk cannot see
  what has been waiting longest.
- Dates do not agree with each other. "05 August 2026" and "2026-08-05" in the same column cannot be sorted
  or filtered. This bit us in our own code during development: an activity saved in the human form silently
  vanished from the calendar grid.
- Workload is not visible. When the desk wants to know who is carrying the most, somebody rebuilds a
  spreadsheet, and by the time it is ready the numbers have moved.

The aim was therefore not to add another register but to make the state of the work the thing that is stored.

##1.3 PURPOSE OF STUDY

The purpose of the study was to find out how much of a department's coordination work can be moved into a
small, cheap, self-checking system without asking anyone to learn a new way of working. Three questions
guided the design.

1. Can a document database hold a department's workflow with enough discipline to be trustworthy, without an
   enterprise system built around it?
2. How much of the intelligent behaviour of such a system can be produced by plain rules, and what is left
   over for a model?
3. How far can the claims of the system be checked without a cloud project, an API key or access to our laptops?

The third question changed the project more than the first two. It is the reason the application has a second
database implementation that runs entirely in memory, a readiness endpoint that states which one is live, and
a test suite committed with the code instead of a paragraph in this report saying that testing was done.

Aim: to design, build and verify a role-aware departmental coordination system with a calendar at its centre,
and to keep every computed figure on its screens re-derivable from the records behind it.

Objectives:

- To model the department's work as records with state: activities, tasks, task requests, approvals,
  notifications, comments, attachments, goals with milestones.
- To enforce access rules on the server for ten roles, and to keep the client in agreement with them.
- To build a calendar that accepts dates typed in human form, filters them on the server, and exports in a
  shape other calendar software accepts.
- To implement an explainable risk and priority layer, with the reasons attached to every score.
- To connect a language model for prose only, in a way that leaves the system correct without it.
- To schedule reminders that cannot fire twice for the same activity.
- To verify the above with automated tests that run on any laptop, with no cloud account and no key.

##1.4 TECHNOLOGICAL BASE

The technological base of HieraSync AI is a three-tier web stack. The presentation tier is React 19 with
TypeScript, bundled by Vite, styled with Tailwind, with the calendar drawn by FullCalendar. The application
tier is FastAPI with Pydantic v2: eighteen route modules, validation at the boundary, and the role checks
expressed as dependencies. The data tier is Cloud Firestore with sixteen top-level collections, reached
through one client wrapper that has a second implementation backed by memory.

React 19 renders the screens from a description of what the interface should look like; TypeScript checks the shape of the data going into it. FullCalendar 6 supplies the month, week and day views and the drag handling, and is styled through its own CSS variables so that it takes the colours of the rest of the system. FastAPI gives typed request and response bodies and a machine-readable description of every endpoint at one address, which turned out to be the most reliable way to count what the server actually offers. Firestore needs no server of our own and has a free layer that comfortably covers one department; the trade-off is real and is taken up in §2.2 and §4.3. Google Gemini 1.5 Flash is the optional part: one call, to rephrase a summary of the coming week, with a twenty second timeout and no key required.

##1.5 SCOPE AND LIMITATIONS

The scope is one department of one institute, running on one deployment. The client covers the calendar of
activities, tasks and task requests, two approval queues, comments and attachments, goals with milestones,
notifications and reminders, department analytics, search, personal settings, and six assistant screens. The
server exposes eighty-three operations over sixteen collections and enforces ten roles.

Out of scope, stated so that nothing here is promised on a poster: fees, admissions, examination duty, marks and attendance, which remain in the college ERP; e-mail delivery, since a mail helper exists in the code and is never called; mobile installation, because a browser is the client; and any claim that the department got faster, because no study measured it. Some records point at people by display name instead of identifier, which works while names are unique and is listed in §5.5.

##1.6 ORGANIZATION OF THE REPORT

Chapter 2 reads the published systems that schedule or approve, and states what each of them contributed to
this design. Chapter 3 sets out the proposed work, the architecture, the four computations that carry the
intelligence, the permission rule, the calendar and date policy, the notification policy and the privacy
position. Chapter 4 lists the tools and platforms with the reason for each, and justifies the stack. Chapter 5
gives the design as four diagrams, the implementation module by module, five extracts of real source, the
tests, and the defects that were found and fixed. Chapter 6 reports what runs, what was measured and what was
not, the cost of keeping it alive, and the validity of the figures. Chapter 7 states the advantages and the
applications against the practice it replaces, and leaves the outcome mapping to be completed with the guide.
Chapter 8 concludes. References follow, then the appendices: the similarity report, the paper, the
certificates, the handouts, the user manual, the receipts, and the pages the needs analysis was written from.
[[PAGEBREAK]]
<!--FILL:ch1-glance-->
##1.7 THE PROJECT AS BUILT, IN COUNTS

[[TABLE Table 1.1 The project at a glance, measured from the repository and the running application | What is counted | Number | Source of the figure
Route modules exposing the API | 18 | backend/app/api/v1, one file per module
Documented operations, whole interface | 83 over 63 paths | GET /openapi.json
Operations under /api/v1 | 81 over 61 paths | the same document, filtered
Reads, writes, updates, deletes, patches | GET 35, POST 21, PUT 14, DELETE 8, PATCH 3 | the operation list in Table 6.1
Top-level collections | 16, of which 15 are stores | the sixteenth is the connectivity probe | backend/app/api/v1/test.py
Client API modules, page components, routed screens | 18, 16, 16 | frontend/src/api, frontend/src/pages, frontend/src/App.tsx
Roles declared for accounts | 10 | RoleEnum in backend/app/models/schemas.py
Automated cases and assertions | 91 cases, 244 assertions | two commands, §5.4 ]]

#CH2 LITERATURE SURVEY

##2.1 LITERATURE SURVEY

Two groups of published work were read: systems that schedule or prioritise, and systems built for college
administration. The reading was narrow on purpose, because the question was what a department-scale tool must
contain and what it must not attempt.

The closest published system to ours in structure is an Academic Affairs Management System described in a
2025 IJCRT paper, which has role-based dashboards for employee, head, principal and admin, an approval chain
for requests, and a document repository [1]. It covers more of college life than we do, and its approval chain is
the model for our own two-stage design; a Springer chapter from the same period formalises a document approval
workflow for higher-education offices [2] and is the reason our approval records carry comments and decision
timestamps rather than only a status. On the budget side, an IJAEMR paper on automating a budget request flow
reports the same pattern we found [3]: the request is easy to capture and hard to follow, so the value is in the
queue rather than the form.

On scheduling, ScheduleMe (PACLIC 2025) is a multi-agent assistant [4] that creates events, checks availability and resolves conflicts through conversation, sitting on top of Google Calendar. Togedule (CSCW 2025) is the most instructive of the group [5]: an LLM adapts which candidate meeting slots are shown, based on representations of group availability, and the authors measured reduced cognitive load for attendees and faster, better decisions for organisers in two controlled studies with sixty-six participants in total. An AIware 2024 paper schedules conference sessions for thematic coherence [6], which is the same trade-off we handle by hand: a hard constraint, no double booking, against a soft preference, spread the load.

The caution comes from the planning literature. The ICAPS 2024 survey of LLM-based planners reports that these systems still fall short of symbolic solvers on correctness and completeness [7], which is the main external reason our ranking is deterministic. A field experiment in the Journal of Occupational Health (Ohly and Bastin, 247 participants, 124 of them asked to disable notifications) found real gains in performance [8] and lower strain when notifications were switched off, moderated by fear of missing out.

The same cluster of reading covers how a reminder should arrive. WhatsApp reminders raised adherence in a controlled
field study, and a 2026 hospital study found them to be the strongest predictor of follow-up compliance
(odds ratio 2.55) [9], [10]. Against that, a scoping review of alert fatigue and a mixed-methods
study of 160 university students warn that the cost of a notification is the interruption it causes rather
than its length [11], [12]. Both halves of that finding are in §3.8: the message is
worth sending when it ends a wait, and the volume of them is a budget.

On the scoring side, the argument for publishing the weights comes from two places. Interpretability is treated as a requirement rather than a nicety when a score bears on a person and the objective cannot be written out in full [13], and a 2025 review of explainable systems reports the same gap from the practitioner's side [14]. Explainable grading studies report higher trust when the reason is shown [15], and the fairness argument for published weights in faculty allocation is made by Munim and Mony [16].

For storage we read the Firestore industrial paper and a 2024 head-to-head benchmark of Firestore against
MySQL [17], [18], which gives the fair picture: cheap writes and cheap storage at scale, but a million-document range
scan measured at 66.7 seconds against 0.9 seconds in the relational system. Two MDPI papers in Information
(2026) supplied the administrative framing [19], [20]: generative services in university administration, and a smart
innovation hub for an institution. For evaluating usability in a later round we adopted the System Usability
Scale instrument, following a 2025 mapping study of SUS in information-system development [21] and a SUS study of a
higher-education quality-audit system [22].

##2.2 FINDINGS

Three findings shaped the design, and each is visible in the code.

First, the workload-reduction numbers reported for generative assistants in university administration are large: a 2026 Frontiers systematic review reports about 62 per cent reduction in faculty administrative workload and cuts of more than half in task completion time for automated routine processes [23].

Second, an LLM that decides is a liability at this scale while an LLM that words is a convenience. Every
published scheduling assistant we read keeps a deterministic layer in the loop for the things that must be
right [24], [25]. Our equivalent is that the model may rewrite a sentence but never a number.

Third, choosing a document store has to be paid for with discipline in the application. Firestore gives no
join, no schema and no transaction across collections here, so the rules a relational design would have
enforced, such as an approved request creating exactly one task, are enforced in the route handlers, in code
that is now covered by tests. The benchmark figures above set the limit of the choice: at department size it is
comfortable, and the queries that would break it are exactly the "read everything and filter in Python" reads
we wrote. That is recorded as known debt in §6.4 rather than left out.

[[TABLE Table 2.1 What each studied system provides, and what we kept or dropped | System | What it does | What we took | What we did not
Approvals and affairs systems | Roles, approval chain, document store | Approval state with comments and timestamps | College-wide modules
ScheduleMe | Multi-agent calendar assistant over Google Calendar | Natural-language entry as an optional surface | Making a model the writer
Togedule | LLM selects candidate slots, the human decides | Ranking plus explanation, measured on load | Meeting-level scope
ICAPS survey | LLM planners lag solvers on correctness | A deterministic core with the model as a rephraser | Trusting generated plans
Firestore papers | Serverless document store | Free-tier scale, no server to run | Believing it behaves like SQL at scale ]]

##2.3 RELATED / EXISTING WORK

Two kinds of existing work sit next to ours: what the department used before, and the software a student
project is usually compared against [26].

The department's own practice is the first comparison, and §1.2 states its failures. Against those, this
system stores state, normalises dates on write, and puts the timestamps of decisions on the record. The
advantage is not automation but accountability: every number on a screen can be traced back to documents that
someone in the department created.

The web clearance and complaint literature sits between the two: a multi-department sign-off system with
mail notification and status tracking, an earlier implementation of the same idea reporting 88.1 per cent usability
agreement among its users, and a complaint system whose lifecycle runs from pending to fulfilled [27], [28], [29], [30]. None of them carries a deadline, and none of them is read by a second
department.

Among comparable software, college ERP products are complete and expensive, and their workflow layer is usually
an attendance or leave module rather than departmental task assignment. The IEEE and IJERT analyses of college
ERP report the same pattern [31], [32]: these systems raise administrative efficiency and are rejected by small
institutions for cost, complexity and the effort of the roll-out. Open-source project tools, Kanban boards and
ticket systems have strong task features [33], [34], but no notion of an academic calendar, no way to join a department by
invite code, and no role structure that matches Principal, Head of Department, Faculty and Student
Representative.

[[TABLE Table 2.2 Feature comparison against the systems we compared with | Capability | Registers and chat | College ERP | Task board | HieraSync AI
Calendar as the primary surface | spreadsheet, no filters | leave and attendance | none | yes, own store with filters
Drag to reschedule, persisted | n/a | rarely | yes | yes, optimistic with rollback
Approval chain with comments | paper | partial | no | yes, with request-to-task conversion
Per-person workload in the view | no | reports only | no | yes, ranked in calendar and dashboards
A reason attached to every score | n/a | n/a | n/a | yes
Works with no cloud project and no key | yes | no | partly | yes
Export accepted by other calendar clients | manual | varies | no | yes, tested against RFC 5545 ]]

##2.4 REAL TIME SURVEY

The study behind §1.2 was documentary rather than a questionnaire. No survey form was designed and circulated for this project; a chapter resting on quick answers from colleagues doing us a favour would be worth less than the pages we read instead.

Three things showed up in the papers, and each of them became a requirement in §3.1. That single observation is the reason the desk's action queue in §3.7 is ordered by waiting time and by the reason attached to it, rather than by the order requests arrived.

The discussion with the Head of Department that followed settled the scope, and it was short. We were shown the pending tray and the announcement group and asked which of the two the department would give up last. The answer was the calendar: an activity visible to everyone, in date order, with one named person against it.

What the papers could not tell us is what any of it costs in hours. A register page does not record the message
that was written three times, and a sheet does not record the five minutes spent finding the row. Nothing in this report claims otherwise; §6.4 records that no measurement of saved time was attempted.

One count is missing from this section: how many activities a term holds, and how many requests were left
unsigned at its close. Both figures exist on paper and neither is published, so neither is quoted here; a
number made up for a sentence in Chapter 2 would travel into every chapter after it.
The register pages in Appendix VIII carry the counts as they stand, and the sentence in §1.2 about what breaks
each month is written from those pages rather than from an average.

##2.5 RESEARCH GAP

The gap this project fills is narrow and can be stated in one line: the scheduling literature owns the meeting
and the administration papers own the document, and neither treats the department's week as a queue with an
owner, a clock and an explanation attached to it.

Three specifics follow from the reading. What remains genuinely open, and is left as future work in §8.2, is the part we did not build: a model that proposes a week's schedule while a deterministic checker holds the veto.

[[PAGEBREAK]]

#CH3 METHODOLOGY / PROPOSED WORK

##3.1 PROPOSED WORK

The proposal was written as nine modules, each of which could be demonstrated on its own. This is the
structure the final code kept, and the module numbers below are the ones §5.2 returns to.

1. Accounts and roles: register, sign-in, current profile, employee management by the desk.
2. Department and membership: create a department, invite code, join request, approval by that desk.
3. Calendar of activities: create, edit, reschedule, filter, status changes, export.
4. Tasks: assignment, progress, subtasks, priority, the deadline risk score.
5. Task requests: raised by anyone, converted into a real task when the desk approves it.
6. Approvals desk: a queue with comments, decisions and timestamps.
7. Notifications and reminders: a personal feed, a department-wide channel, the scheduled sweep.
8. Goals, comments, attachments and files: the supporting records around a task.
9. Dashboards, analytics, search, settings, and the assistant screens that read from all of the above.

The rule that holds them together is that the record is the source of truth and the message is a side effect of it [35]. A reminder is a marker on the activity. An approval is a status change that also queues one message.

- Deterministic first. Anything that can be computed from stored fields is computed, and is testable.
- The server decides visibility. The client hides buttons, but never data.
- Degradation is visible. Sample data is labelled as such on the screen and in the readiness endpoint.
- One action, one message. Notification volume was treated as a cost.

##3.2 SYSTEM ARCHITECTURE

The system has four layers, and one optional external service beside them [36].

The browser runs a React client with sixteen routed screens. Below it sit three contexts holding the signed-in profile, the notification feed and the optimistic updates. One fetch wrapper adds the bearer token, reads the server's error text and turns a 401 into a global sign-out event.

The FastAPI layer holds eighteen route modules mounted under one prefix, exposing eighty-one operations over sixty-one paths, and the two service routes of the application itself - the pointer at the documentation and the readiness endpoint - make the eighty-three that `/openapi.json` reports.

The domain layer is where the arithmetic lives. Risk and ranking functions are shared between routes by direct
import; the notification helper, the date normaliser and the scheduler jobs sit beside them [37]. There is no
separate service layer, which is a reasonable shortcut at this size and a debt at a larger one.

Persistence is Firestore with sixteen top-level collections, fifteen of them stores and the sixteenth a
`test` record the connectivity probe writes. Every collection is a sibling of the others, so
there are no department sub-collections: keeping one department away from another is a filter in the query
rather than a path in the database.

[[FIGURE fig1-architecture.png | 3.1 | System architecture of HieraSync AI | 443]]

##3.3 ALGORITHM / PSEUDO CODE / PROCEDURE

Four algorithms carry the interesting behaviour. They are given here as they are written in the code.

Algorithm 1: deadline risk of a task

- If the status is Completed or Awaiting Approval, return a score of 0, the level LOW, and one factor line.
- Read the deadline. Accept an ISO date, a "DD Month YYYY" form, or one of five common typed forms. If nothing
  parses, treat the deadline as ten days away, so that a junk date degrades instead of failing.
- Add 90 when the date is in the past. Otherwise add 50 when two days or fewer remain, and 30 when five days
  or fewer remain.
- Add 25 when progress is below fifty per cent and three days or fewer remain. Add 15 when the priority is
  High. Add 20 when the assignee holds more than three active tasks.
- Clamp the total to the range 5 to 95, so that a task never reads as risk-free and never as perfect.
- Set the level: HIGH above 70, MEDIUM above 40, LOW otherwise. Return the score, the level, and the sentences
  that explain each addition.

The clamp is the part worth defending. Before it was added, an untouched task in a quiet week returned 0, and
a zero on a screen reads as a measurement of safety rather than the absence of evidence. The floor makes the
system say low risk instead of no risk.

Algorithm 2: today's priorities for a faculty member

- For each open task, score = 50 × days overdue + risk score + a priority multiplier of 30, 15 or 5, plus
  10 × (4 − days remaining) when the deadline is within three days.
- Sort descending, keep the top five, then number them so the ranks survive the truncation, and attach the
  reason strings collected from the same fields.

Algorithm 3: the desk's action queue

- Classify every open item into one of four kinds, each with its own score: an overdue assignment (100 plus
  days overdue), a high-risk task (80 plus a tenth of its risk score), a task waiting for approval (60), and a
  person holding more than four tasks (50 plus their load).
- Sort, keep the top ten, and show the kind as the label, so the desk sees the reason in the same column as the
  number.

Algorithm 4: scheduled reminders, and the idempotence marker

- Every morning at eight, and again every six hours, read the activities.
- For an activity dated between today and two days ahead, not completed and carrying no reminded_at field:
  resolve the responsible person to a user account by name, queue one notification, then write the timestamp
  onto the activity.
- For an activity dated before today with no overdue_notified_at field: queue an escalation with the priority
  raised, then write that marker.
- Because the marker lives on the activity and not in a job's memory, restarting the server, re-running the
  sweep or adding an activity mid-cycle cannot produce a second message for the same event.

Procedure for a decision on the approvals desk

- The desk opens its queue, sorted newest first and filterable by status.
- On approve or reject, the record is read, the status and the review timestamp are written, and the requester
  is looked up by name to receive one notification.
- If the requested decision is already the stored decision, the record is returned unchanged and no message is
  sent, so a double-click cannot double-notify.
- The requester may annotate their own pending record and may withdraw it while it is still pending; both
  actions are checked against the requester's name, and a stranger is refused.

<!--FILL:ch3-algs-->
The four are restated in Table 3.1 with the file that carries them, so that a sentence in this section can be traced to a file without searching.

[[TABLE Table 3.1 The four algorithms, where each one runs, and what it is called by | Algorithm | Where it is written | Who calls it | What it returns
Algorithm 1, task risk | backend/app/api/v1/tasks.py, calculate_task_risk | the task list route, the dashboard route, the assistant's today route | a score, a band and one sentence per contributing rule
Algorithm 2, the ranked list for one person | backend/app/api/v1/ai.py, today's ordering | the assistant's summary screen, on read | the five most pressing tasks, renumbered, each with its reason
Algorithm 3, the desk's action queue | backend/app/api/v1/ai.py, approval suggestions | the approvals screen, on read | the ten most urgent items, with the kind of item as the label
Algorithm 4, the reminder sweep | backend/app/scheduler/jobs.py | APScheduler at 08:00, then every six hours | notifications queued, and a marker stamped on the activity ]]

Figure 3.2 draws the first of them as the code reads, including the early return that gives a closed task a
score of zero and the clamp that was added after review.

[[FIGURE fc-risk.png | 3.2 | Flow chart of Algorithm 1 as it is written: the early return, the six additive rules, then the clamp | 470]]
[[TABLE Table 3.2 The six additive rules of Algorithm 1, exactly as coded | Order | Condition tested | Points | The sentence the rule writes
1 | the deadline date is earlier than today | +90 | overdue by n days
2 | two days or fewer remain | +50 | due in n days
3 | five days or fewer remain | +30 | due in n days
4 | progress below one half with three days or fewer | +25 | progress is only p per cent
5 | priority recorded as High | +15 | marked high priority
6 | the assignee holds more than three open tasks | +20 | faculty workload is high ]]

The bands follow the rules rather than the other way about: above 70 is HIGH, above 40 is MEDIUM, and anything else is LOW, with the score clamped to the range 5 to 95 before the band is chosen. The seven rows of Table 6.2 in §6.2 are the same function run on seven states.

##3.4 SYSTEM FLOWCHART

The activity path is the flow that touches every module: it writes a record, notifies a person, and hands the
record to the scheduler. Figure 5.4 is that flow as it is implemented, including the two places where the
system refuses the write rather than storing something wrong.

[[FIGURE flowchart.png | 3.3 | Flow chart of creating a department activity | 330]]

The use-case, data-flow and entity-relationship views are in §5.1, and the order in which the parts talk to
each other is in §5.1.3.

##3.5 ROLE AND PERMISSION RULE

Ten roles exist on the server: ADMIN, PRINCIPAL, HOD, TEACHER, FACULTY, TA, STUDENT, STUDENT_REP,
LAB_ASSISTANT and STAFF. The permission rule is an allow-list per route rather than a denial list [38], [39], [40]. Writes to
activities, tasks, goals and milestones name the roles that may make them, and the check is a dependency that
runs before the handler, so hiding a button in the client is a convenience and not the mechanism [41].

Reads are open to any active account, with three exceptions that are the substance of the design. The task list is narrowed to the caller unless the caller holds the desk role. Task requests are scoped to their requester for ordinary accounts.

The one exception to the allow-list is the cold start, and it exists because of a deadlock we hit in our own testing. An empty database has no active Head of Department, and only an active Head may approve anyone.

[[TABLE Table 3.3 The permission rule as the code applies it | Operation | Who may send it | What the handler
narrows to Read the calendar | any active account | the department of the caller, unless the caller holds a desk role
Write an activity | desk roles only | rejected before the record is touched
Read tasks | any active account | own rows, unless the caller holds a desk role
Raise a task request | any active account | the requester is taken from the token, never the body
Decide an approval | desk roles only | a pending row, and one notification
Read notifications | any active account | own rows plus the department channel
Read the employee list | desk roles only | the department of the caller ]]

##3.6 ACTIVITY AND DATE POLICY

An activity carries a title, a type, a date, a start time, an end time, a venue, an all-day flag, a responsible
person, a status, a priority, the creator and the creation timestamp. Two rules make that usable.

Dates are normalised on write by one helper that accepts an ISO string, the human "05 August 2026" form, and five typed patterns, and that falls back to today rather than raising. A timed activity whose end time is not after its start time is refused with a validation error that names the field.

Reads are filtered on the server by date range, type and person, and sorted in ISO order, so the client never
downloads a year to show a week.

The export is the part of this policy that is written against a document rather than against a product. Line folding follows RFC 5545 [42]: any line longer than seventy-five octets is broken with a carriage return, a line feed and a single space. The CSV writer quotes every cell and doubles embedded quotes [43], and its nine columns are the nine the screen shows.

##3.7 RISK AND PRIORITY COMPUTATION

Three screens rank things, and all three compute rather than generate. The fields it scores on are the ones the delay literature has measured on issue trackers and on project
checkpoints: priority, remaining time, progress, and how much the person already holds [44], [45], [46]. The task list carries the additive score
of Algorithm 1 with its reasons. The faculty dashboard returns today's list from Algorithm 2. The desk returns
the action queue from Algorithm 3 and, over the pending approvals, a weighted order of the stored priority plus
a waiting-time term, returning the top three with the sentence built from those two facts.

Two details are worth writing down because they changed how the numbers read. The workload figure used by the risk function is computed once per request over the whole set of non-closed tasks and then applied per person, so a hundred tasks cost one scan rather than a hundred.

##3.8 NOTIFICATION AND REMINDER POLICY

Every message is one document in a flat collection, addressed either to an account or to the shared department channel. Read state is stored on the document; the mark-all action updates every row the caller can see, including the shared ones, which is a consequence of the shared channel rather than an accident, and is noted in §6.4.

Volume was treated as a cost, following the notification field experiment in §2.1: one message per event, with
a deep link into the screen it refers to, instead of a message per edit. Before the deduplication and the
scheduler marker existed, an edited activity notified its owner again on every save, and that was the single
largest complaint during testing.

The scheduler is a two-line cron expression, an interval, and the four-line predicate in Algorithm 4. It starts
with the application, stops on shutdown, and can be run by hand as a script, which is how the escalation path
was tested without waiting for a date to pass.

<!--FILL:ch3-remind-->

##3.9 PRIVACY AND SECURITY

The position taken is small but explicit. Passwords are stored only as bcrypt hashes and are never returned by any route. Sign-in never consults the identity service, so the credential that is checked is the one in our own record.

Access is decided per request, and a token carries the account's e-mail address as its subject, which means a
renamed or re-mailed account invalidates its live tokens. Uploaded files are written under an uploads folder on
the API host with the name prefixed by a generated identifier so two uploads cannot collide, and the
file-list endpoint returns metadata rather than bytes.

Two limits are worth recording here. No database security rules ship with the repository, so the deployment assumes the API is the only client: a leaked key or a permissive rule would expose data regardless of the role checks in §3.5.

[[PAGEBREAK]]

#CH4 TOOLS / PLATFORM

##4.1 SOFTWARE REQUIREMENT

The software below is the complete set needed to run the project as built, and nothing in it is paid.

[[TABLE Table 4.1 Software required, with the reason for each item | Item | Version used | Why it is in the project
Operating system | Windows 10 or 11, or Ubuntu 22.04 | Both were used; nothing in the code is platform specific
Python | 3.11, with 3.10 to 3.12 supported | Server runtime; 3.13 was avoided because of a build dependency
Node.js | 20.19 or newer, 22 recommended | Client build and the client's test runner
FastAPI | latest at build time | Route definitions, validation, OpenAPI documentation
Pydantic with email-validator | 2.x | Request and response schemas, and the EmailStr type
uvicorn | 0.5x | Serves the application during development
firebase-admin | 7.x | Firestore and Firebase Authentication from the server
google-cloud-firestore | 2.30 | The client actually used for queries ]]

Two notes on those rows. Requirements are declared without pinned versions, so an install today can differ from the one used here; the exact resolution this report's numbers came from is recorded with the project, and the tests are written against behaviour rather than versions.

##4.2 HARDWARE REQUIREMENT

The project has no special hardware requirement, which was itself a design constraint.

- Development machine: any laptop with 8 GB of memory and a modern browser. Both the client and the server ran
  on a 1.6 GHz quad-core machine with 8 GB without being noticeable.
- Server: one process on any host with Python. A free cloud tier, a college laboratory machine and a student's
  laptop are equivalent at this load; the server keeps no state between restarts except uploaded files.
- Database: one Firestore database on the no-cost tier. At department size, roughly twenty accounts and a few
  hundred activities and tasks a year, usage stays inside the free allowance with a wide margin.
- Optional: a Gemini API key. Without one, five of the six assistant screens still work, so no account of any
  kind is needed to demonstrate the system.
- Client devices: a desktop or laptop browser. The layout is responsive down to a tablet, and the calendar grid
  is the one screen that wants width.

##4.3 JUSTIFICATION OF TOOLS

Each part of the stack was chosen for a stated reason, and each choice has a cost that belongs in the same paragraph.

React with TypeScript was chosen because sixteen screens share one grammar of state and props, and because the
type checker catches the shape errors that a coordination tool produces constantly: a missing deadline, a
status spelled two ways. The cost is that a client written this way can drift from the server unless both are
typed from the same assumptions, which is why the API layer is a folder of small typed modules rather than
fetch calls inside components.

FastAPI with Pydantic was chosen because the request body is validated before our code sees it, because the
dependency mechanism is the natural place for a role check, and because the generated interface description
became the authority for the operation count in §6.2 rather than a number we typed into a report. The cost is
that a framework this convenient hides its routing rules, and a trailing slash on a collection path cost us an
afternoon (§5.5).

Firestore was chosen because there was no server to administer, because a document maps to our records without an object-relational layer, and because the free tier is real at this size. The cost is quantified in §2.1: at a million documents a range scan measured 66.7 seconds against 0.9 seconds in MySQL.

FullCalendar was chosen rather than written because a month grid with drag handling is a day of work to prototype and a semester to finish, and because its own CSS variables let it wear the rest of the interface.

The alternative considered and rejected was a relational back end on a hosted instance. It would have made the
query shape cheaper and the schema safer, and it would have needed an administrator, a backup routine and a
monthly bill, which is the point at which a student project stops being a project and starts being an
obligation for the department.

<!--FILL:ch4-tables-->

The table is longer than the usual hardware-and-software list in a project report for a reason: an
unpinned requirements file means the resolution, not the declaration, is what was actually tested, so the
versions above are the ones the 91 cases passed against.

[[TABLE Table 4.2 The machine every number in §6 was measured on | Item | Value
Processor | Intel Xeon at 2.60 GHz, two cores visible to the container
Memory | 3.8 GB total
Operating system | Linux 6.1.158, x86_64, in a container
Runtime | Python 3.11.2, Node 22.22.3
Storage mode during measurement | the in-memory double, no cloud project, no network calls
How the server was reached | the test client, in the same process, so no network round trip is counted ]]

That last line governs how the timings in Chapter 6 must be read. A latency budget for a campus deployment has to add those back, and no number in this report pretends to have measured them.

##4.4 DEVELOPMENT METHODOLOGY

We worked in module slices. One slice was a collection shape, the routes that write it, the client module that calls those routes, and the screen that renders it; a slice was not finished until it could be demonstrated end to end on the running system.

Version control was the discipline: every change described in this report can be traced to a commit on the project branch, and the commit messages record the failing behaviour first, because that is what we found ourselves writing. Testing was added late and then kept. The first pass was manual, against a live project, and it produced the four defects in §5.5.

Documentation was generated rather than written by hand.

[[PAGEBREAK]]

#CH5 DESIGN AND IMPLEMENTATION

##5.1 SYSTEM DESIGN

###5.1.1 Use Case Diagram

Three actors matter: a faculty member, the desk (the Head of Department, or an administrator), and the principal's office, which in this deployment shares the desk's privileges for the governance screens. A student representative and a teaching assistant exist as roles but behave as faculty for reading and as students for having work assigned.

[[FIGURE use-case.png | 5.1 | Use cases and the role boundaries between them | 420]]

###5.1.2 DFD / ER / Class Diagram

The context diagram shows the department's people on one side, the system in the middle, and the cloud services
it depends on at the other edge. Every arrow that leaves a person is an ordinary HTTP request; the only thing
that leaves the boundary is the optional model call.

[[FIGURE dfd-level0.png | 5.2 | Context data flow diagram, level 0 | 380]]

At level 1 the six processes are the module groups of §3.1, and each reads and writes named stores. The approvals process feeds the notification store, and the scheduler is drawn as a process with no user in front of it, which is how it behaves.

[[FIGURE dfd-level1.png | 5.3 | Level 1 data flow diagram, six processes and ten stores | 443]]

The data model holds sixteen top-level collections, each a sibling of the others; fifteen are stores and the
sixteenth is the `test` collection the connectivity probe writes. The figure lists what each key
is, and marks the four references held by display name rather than by identifier, because those are the fragile
edges and §5.5 explains what they cost.

Read as an entity-relationship diagram, the same structure gives the cardinalities the code enforces by hand:
one account may hold many tasks, one task request converts into at most one task, one goal is split into
ordered milestones, one activity resolves to one responsible account or to the department channel.

[[FIGURE er-diagram.png | 5.4 | Entity-relationship view of the coordination records | 443]]

###5.1.3 Sequence Diagram

The sequence below is one ordinary minute of use: an account signs in, the desk creates an activity, the
activity notifies a person, and the scheduler later checks the same record. The dashed steps are the ones that
never reach a browser, which is the point of drawing them.

[[FIGURE sequence.png | 5.5 | Sequence: sign in, create an activity, notify, sweep | 420]]

<!--FILL:ch5-inventory-->
###5.1.4 Module, Collection and Screen Inventory

The design sections above describe behaviour; this subsection states what the behaviour is attached to, counted from the repository rather than from the design notes. Every number in the three tables below was
read off the tree and the generated interface description on 2026-11-29 by the script named in §6.2.

The last row needs a word, since `test` is not a store. It is the document the
connectivity probe writes so that the readiness endpoint can say something true about the credentials, and the
fifteen stores are the fifteen collections the client's wrapper knows about.

The guard column is worth reading with §3.5 in mind: the client's guard is what stops a screen being opened, and
the server's dependency is what stops a write. Three screens are reachable without an account at all, and the
rest assume a profile with a department on it, which is why an unapproved account lands on the join screen
rather than on an empty dashboard.

##5.2 IMPLEMENTATION OF SYSTEM

Implementation follows the nine modules of §3.1. Each subsection below says what was built, what the server
does with it, and where the figure that shows it belongs.

<!--FILL:ch5-plates-note-->
Every figure in this section is a flow chart or a diagram of something that is in the repository: a handler, a
dependency, a route, a writer. Nothing here is a picture of a screen, because a picture of a screen would show
one afternoon of one machine and would prove nothing about the code. Each drawing was laid out from the file
named under it, one shape per step, and each label uses the wording the source uses. The photographs that belong in Chapter 6 are the ones that cannot be drawn: the
paper the needs analysis was written from, and the export read back by another client.

###5.2.1 Accounts, roles and the department join

The register route normalises the e-mail address to lower case before storing it, hashes the password, and then branches. Against a real project it creates the account in the identity service and leaves the profile PENDING until the desk approves a join request.

The first department is claimed by whoever creates it, as §3.5 explains, and the screen hands back the
eight-character invite code. A second account enters that code on the join screen; the desk sees the request in
its pending queue, and approving it writes the department on the profile, activates the account and sends one
notification.

###5.2.2 Calendar of department activities

The calendar is the screen the department opens first, so it carries the most rules, all of them stated in §3.6. Reads are filtered on the server by range, type and person.

The export is a client-side writer, not a server call, and it is tested against the specification rather than
against one product: the folding, the escaping, the exclusive end date for all-day events, and the quoting rule
for CSV each have a case in §5.4.

###5.2.3 Tasks, the risk score and the board

Task records carry seventeen fields, including subtasks, an effort estimate, a reminder note, and a flag saying
the completed work must be approved before the task closes. The board shows the desk a table of all work with
the risk attached, and shows a faculty member their own list ranked by Algorithm 2. The arithmetic is in §3.7;
the part that belongs to the implementation is that the score is computed on read rather than stored, so a task
ages in the list without anything having to write to it.

###5.2.4 Requests, approvals, comments and attachments

Two queues with two different effects. A task request that is approved builds the final task payload from the request plus whatever the desk edits in the dialog, calls the same create-task code, and stores the returned identifier back on the request.

Comments and attachments hang off a task by its identifier. A comment that mentions someone queues a message for
them; when the desk comments on a task, the assignee is told unless they were mentioned already. Attachments are
documents holding the path of a file written under the uploads folder, with a generated prefix on the name.

###5.2.5 Notifications and the reminder scheduler

The feed is a page of documents addressed to the caller plus the department channel, filterable by type,
priority and read state, marked one at a time or all at once, and each row deep-links into the screen it refers
to. The scheduler is described in Algorithm 4; in the implementation it is one module that the application
starts and stops, plus a script for the manual run.

###5.2.6 The assistant screens and where the model may speak

Six routes live under the assistant prefix. Five of them read the database and compute: the dashboard summary
branches on role and returns either the desk's action queue or the person's ranked list; the approval suggestion
route weights the stored priority and adds a waiting-time term; the notification summary counts unread items and
pulls the urgent ones; the report route returns a fixed template with a fresh timestamp, which is why §6.4
lists it beside the computed figures and the placeholders.

One route calls a model. The weekly calendar insights are computed first, and when a key is configured the resulting sentences are handed to Gemini with the instruction to advise using only those facts [47], [48], under a twenty second timeout; any failure keeps the computed text, and the response carries a source field naming the path that produced it.

###5.2.7 Dashboards, analytics, search and settings

The dashboard counters are read from the collections, and each has a fallback for an empty database, which is what makes a fresh installation look inhabited. The faculty performance table computes, for each person, an on-time rate, a completion rate, the mean progress across open work and a workload balance score [49], [50], then combines them as 0.35, 0.30, 0.20 and 0.15 of those four.

Search streams users, tasks and activities and matches substrings; with no query it returns a fixed set of
suggestions, labelled in the code as a demo affordance. Settings holds four booleans under the account
identifier, created lazily on first read; the routes that send messages do not consult them yet, which is listed
as unfinished rather than described as a feature.

##5.3 SAMPLE CODE

Seven extracts are given here because they are the places where the design is actually decided, and because §3.3 is better read in the code than in this report. They are copied out of
the project files as they stand, without reformatting, and the file with its line range is written above each one.

[[SRCFILE backend/app/api/v1/tasks.py | calculate_task_risk | 26+6 | The risk model in full: the early return, the additive rules, then the clamp]]

<!--FILL:ch5-src-->

##5.4 TESTING

Two suites ship with the code, one command each, and neither needs a cloud account, an API key or a network.

[[TABLE Table 5.1 The automated checks that ship with the project | Asset | Cases | Asserts | What it establishes
tests/test_api_surface.py | 39 | 60 | readiness reporting, the endpoint count, paths that answer without a redirect, PUT bodies that survive, e-mail normalisation, the two distinct sign-in failures, the role gates, notification scoping, the duplicate guard, and the placeholder figures
tests/test_workflows.py | 43 | 138 | desk-only activity writes, date normalisation for four input forms, the inverted-range refusal, field clearing, the seeded sample records, the three filters, reminders reaching the right account, approval round trips and idempotence, request-to-task conversion, assignment-scoped task lists, and five cases on the risk model including its floor, its cap and the workload term
frontend/tests/calendar-utils.test.mjs | 9 | 46 | date parsing across formats, relative day wording, upcoming and overdue against status, double-booking detection, the exclusive all-day end date, escaping and folding in the export, and CSV quoting ]]

All ninety-one cases pass, with two hundred and forty-four assertions, in under seven seconds on a laptop, from
two commands: `python -m pytest -q` in the backend folder and `npm run test:utils` in the frontend folder.

The read-only sweep of the interface is a script in the repository as well, `backend/scripts/api_surface_sweep.py`. The split between those two numbers moves by a pair either way when the sample data is different, which is why the claim worth checking here is the absence of a 5xx rather than the count of successes.

The 91 collected cases rest on 76 named
functions: the difference is parametrisation, the two path groups in the surface file and the four-collection
loop in the workflow file each running once per path. The two counts differ for that reason alone, and `python -m pytest -q --collect-only` prints the collected list.

##5.5 ISSUES AND FIXES

Four defects made the system unusable at some point, and none of them was an algorithm. They are in the commit
history, each with a test now pinning it, and they are worth reading as a class.

- A project identifier was configured in two places, the credentials file and a settings default, and the stale
  value pointed the application at an empty database. Sign-in failed with a message about a missing user while
  the password was correct. The file now decides, and a mismatch is logged. The lesson is not to configure an
  identity twice.
- The cold-start deadlock in §3.5: an access model always needs a way to be started, and the empty database has
  to be tested before the seeded one.
- An e-mail stored exactly as typed, so a capital letter locked a person out and blamed the password. The fix
  normalises writes and makes every read path tolerant, because the login route alone would not have been
  enough: the token subject is the e-mail address.
- Collection routes declared with a trailing slash. The redirect that followed turned a PUT with a body into an
  empty retry, so a save looked like it had done nothing.

[[PAGEBREAK]]

#CH6 RESULTS AND DISCUSSION

##6.1 RESULTS OF THE IMPLEMENTATION

The system was built to the nine modules proposed in §3.1 and all nine run in the current version. The measure of
done was not a line count but whether a person outside the team could complete a real task without help, so the
result reported here is the set of screens that were exercised and the counts the server returns.

<!--FILL:ch6-ops-->
Table 6.1 is the whole documented surface, since a claim about breadth means nothing until it is written out. It is the interface description of the running application, transcribed on
2026-11-29; the same list is open to anyone who starts the server and asks for `GET /openapi.json`.

[[TABLE Table 6.1 The route modules under /api/v1, the paths each owns and the operations it answers, from the generated interface description
Module file | Paths | GET | POST | PUT | DELETE + PATCH
ai.py | 6 | 3 | 3 | 0 | 0
analytics.py | 1 | 1 | 0 | 0 | 0
approvals.py | 4 | 1 | 1 | 3 | 1
attachments.py | 3 | 2 | 1 | 0 | 1
auth.py | 6 | 3 | 4 | 1 | 0
comments.py | 2 | 1 | 1 | 0 | 1
departments.py | 3 | 1 | 1 | 1 | 0
events.py | 3 | 2 | 2 | 1 | 1
files.py | 3 | 2 | 1 | 0 | 0
goals.py | 4 | 2 | 2 | 0 | 2 + 2
join.py | 7 | 4 | 1 | 2 | 0
notifications.py | 6 | 2 | 1 | 3 | 1
reports.py | 4 | 4 | 0 | 0 | 0
requests.py | 3 | 1 | 2 | 1 | 0 + 1
search.py | 1 | 1 | 0 | 0 | 0
settings.py | 2 | 2 | 0 | 1 | 0
tasks.py | 2 | 2 | 1 | 1 | 1
test.py | 1 | 1 | 0 | 0 | 0
the eighteen modules | 61 | 35 | 21 | 14 | 8 + 3 ]]

Thirty-five of the operations are reads and 21 are writes, which is the shape a coordination
tool has when most of its work is showing somebody a filtered list and a small part of it is changing a record.
The asymmetry is also why the verification in this chapter is mostly about reads: a wrong read is a wrong
screen, and a wrong write is a wrong department.

[[FIGURE cf6-1-operations.png | 6.1 | The eighteen modules by operations exposed, drawn from the same count | 430]]

Three things belong in this chapter as evidence rather than as description, and they are in the order of how much they prove. The second is where the desk's own screen gets its numbers, drawn as a flow chart for the reason §5.2 gives: a picture of the page would be evidence about one afternoon, while the drawing is evidence about the code.

[[SCREENSHOT 6.2]] The register pages and the shared calendar sheet from §2.4, photographed as they were
handed over, one spread per shot. Caption: Figure 6.2 The department's papers before any of them were typed in.

##6.2 VERIFICATION RESULTS

Two numbers can be reproduced on any laptop without our machines: ninety-one automated cases and two hundred
and forty-four assertions, all passing offline, and thirty-five read
operations answered by `backend/scripts/api_surface_sweep.py` with no server error. The interface description generated from the routes is what the
eighty-three-operation count comes from, and the readiness endpoint states which storage is live, so both
claims are readable without the source.

What the tests pin down matters more than the count. They pin the clamp on the risk score, so the floor of 5 and the ceiling of 95 cannot quietly be removed by a future edit. They also pin the four placeholder figures named in §6.4, which is the odd one: the point is not that a placeholder is good, it is that promoting one to a measurement is now a change a test will notice.

<!--FILL:ch6-verif-->

How the numbers in this subsection were produced matters more than the numbers, so it is stated once, in full. The application was started in its in-memory mode on the machine in Table 4.2, one account was registered and signed in through the real routes, and every documented GET was then called once in the order the interface description lists it, with a real identifier substituted for each path parameter where the seeded data had one and a random one otherwise. Nothing in the run writes except the account it creates, so the whole thing takes a few seconds and can be repeated with `python scripts/api_surface_sweep.py` from the backend folder.

Two readings of that table are worth recording. The second is that the sizes are small enough that nothing here is limited by serialisation - the largest single response is the calendar's 3,417 bytes - so at department size the constraint is the number of queries a screen issues, not their width.

[[TABLE Table 6.2 The shipped risk function, run on seven states of one task | The state handed to it | Score | Band | The rule lines it returned
overdue, low progress | 90 | HIGH | Task is overdue by 4 days.
2 days left, stalled | 75 | HIGH | Only 1 days remaining.; Progress is only 30%.
2 days left, high priority | 95 | HIGH | Only 1 days remaining.; Progress is only 30%.; High priority task leaves less margin for error.; Faculty workload is high (5 active tasks).
5 days left, medium | 30 | LOW | 4 days remaining.
12 days left, on track | 5 | LOW | Sufficient time and normal workload.
no deadline at all | 5 | LOW | Sufficient time and normal workload.
completed | 0 | LOW | Task is already completed or awaiting approval. ]]

Those seven rows are the output of `calculate_task_risk` as it stands in the repository, on the day of the
measurement, which is why two of them are identical even though the states are not: the clamp at 95 flattens
the worst case, and the floor at 5 flattens the best. The floor is the price of never showing a zero, and it
shows twice in this table rather than being hidden in a single worked example.

###6.2.1 The same day, over the whole application

The sweep above reads. A coordination system is mostly writes, so the rest of the application was run against the live routes on the same day, on the same machine, by a script in the repository at `backend/scripts/e2e_run.py`. All 108 checks passed on the run reported here, and the script writes the per-check log beside it.

[[TABLE Table 6.3 The scripted run over the running application, area by area | Area | Checks | Passing | What the area was there to show
Authentication | 13 | 13 | four accounts made through the real route, a duplicate address refused, a forged token refused, a wrong password answered the same way as an unknown address
Onboarding | 9 | 9 | the invite code, the queue the desk sees, the approval that activates the profile and the one message that follows it
Access control | 5 | 5 | a faculty account refused on each of the four desk-only writes, and on the delete of an activity it did not create
Task lifecycle | 22 | 22 | the rail from Pending to Awaiting Approval, the rejection that keeps the comment, the resubmission that returns to the same place, and the score attached to every row on read
Requests | 7 | 7 | a request raised by anyone and converted into a real task by the desk, with the fields carried across
Approvals desk | 7 | 7 | the decision, the second decision that changes nothing, the annotation and the withdrawal
Calendar | 8 | 8 | a date typed as words, an inverted time range refused, reads open to everyone, writes to the desk, and the reminder that reaches the named person
Assistant and reports | 5 | 5 | the four computed screens and the one that may call a model, each answering with a key absent
Notifications and search | 5 | 5 | the personal feed, the shared channel, the mark-all that covers both, and the one search route over three collections
Goals, comments, files | 13 | 13 | the desk's goals with their milestones, the thread a stranger cannot post into, and an upload that stores and lists
Settings, employees, reports | 9 | 9 | the four flags of one account, the staff list, the counters and the export route
Assistant, no key | 5 | 5 | the six assistant routes run in the state a visiting department would find them in
the twelve areas, in the order the script runs them | 108 | 108 | one in-memory store, no key, no second machine ]]

Two observations from that run matter more than the count. The first is where the time goes: across
106 timed calls the median was 5.3 ms, and the whole of the tail sits on the four
authentication calls, which took a median of 274.8 ms because sign-in hashes a password with
bcrypt. Data-side calls - the reads, the writes, the scoring, the assistant - had a median of
5.3 ms and a slowest of 33.1 ms, and none of them touched a network. That is the
cost of the application code, which is the only cost this project can report; the database round trip is not in
it, and §6.4 says what that leaves out.

The second is the risk function walked over its input space rather than over chosen examples. The script called
the shipped `calculate_task_risk` on 828 combinations: thirteen deadline offsets from ten days past
to twelve days ahead, six progress values, three priorities and two workloads. Scores ran from 5 to
95 - the clamp held at both ends - and the bands came out 468 HIGH,
114 MEDIUM and 246 LOW. Read one offset at a time, a score
never rises as the deadline moves further away: 0 violations across every fixed
progress, priority and workload. A completed task dated ten days in the past returned
0, which is the early return rather than a small number, and that is the case the
floor at 5 must not reach.

The run turned up three things that were not in the description of the design, and they are recorded here rather than left out. None of the three changes what Chapter 5 claims. Items 4 and 6 of §8.2 are where they are taken up.

##6.3 COST AND DEPLOYMENT

The deployment is a plain one, and the cost follows from it. The client is a static build. The server is one Python process. The database is a Firestore instance on the no-cost tier, and at the size the department actually generates, a few hundred activities and tasks a year for about twenty accounts, the reads and writes stay inside the free allowance with room to spare.

Two costs do exist and should be named. The first is time: the reminder sweep keeps the collection read whole, so the monthly operation count grows with the size of the calendar rather than with the number of things that changed, and a department that logs everything would eventually pay for listings.

What the project does not need is also a result. No beacons, no mobile application, no paid model subscription,
no server to patch, and no key at all for a demonstration: with the storage double in memory the whole
application runs on a laptop with the network off, which the readiness endpoint states on its face.

<!--FILL:ch6-proc-->

Ten seconds for all three, run one after another, is the number to keep in mind while reading
Chapter 5's claims.

##6.4 DISCUSSION AND VALIDITY

Four figures shown in the interface are literals in the response builders: a productivity percentage on the dashboard, an efficiency percentage on the summary, the same productivity figure again under analytics, and a fixed greeting that does not know the time of day. They are useful in a demonstration and they are not measurements.

The open limits, with their cost. Some records point at people by display name rather than identifier, the responsible person on an activity and the requester on an approval among them; two accounts with the same name would misroute a message, and renaming an account orphans its history.

Two observations from the department's own use are worth recording because they were not predicted. The export
mattered more than the dashboards: three people said they trust only a schedule they can see in their own
calendar, and the file answers that.

The rule behind that table is easy to state. Where a measurement was cheap to make, we made it. Where it needed a term of cooperation from the department, the row was left empty instead of filled in.

[[PAGEBREAK]]

#CH7 ADVANTAGES AND APPLICATIONS

##7.1 ADVANTAGES

Compared with the practice it replaces, the system has seven advantages we can point at in running code rather
than claim.

- One record instead of three copies. An activity, a task and an approval are the same objects for everyone, so
  the question of which version is right does not arise.
- Work that carries its own state. A reminder is a marker on the record, a decision is a status with a
  timestamp, and a request that becomes a task keeps the link both ways.
- Priority that can be argued with. Every score arrives with the sentences that produced it and the rules are in
  §3.3, so a person who disagrees can point at a term.
- Access control where it counts. The role rules run before the handler, so the hidden button is a courtesy and
  not the mechanism.
- Nothing owed to a vendor. The stack is open source, the data layer has a free tier, and no licence is
  attached to a person.
- Demonstrable anywhere. With no cloud project, no key and no network the application still runs and says which
  storage it is on, which has already saved two reviews on a campus network that refused us.
- Interchange rather than lock-in. The calendar leaves the system in the formats other software accepts, tested
  against the rules in the specification.

There are disadvantages, and they belong in a report. The system is one department's shape of a workflow, so the next department will ask for fields that do not exist. The identity edges are by name where they should be by identifier.

<!--FILL:ch7-table-->

##7.2 APPLICATIONS

Within the department the screens already cover a term's work: assigning and tracking teaching, laboratory and
committee duties; scheduling reviews, workshops and audits; converting a request for work into an owned task;
collecting evidence against a goal; and answering the accreditation question of who was told what and when, from
the same records.

The same shape fits four adjacent problems, and each is a change of vocabulary rather than of architecture: a
placement cell coordinating recruiters, visits and student follow-up; a club or chapter taking an event through
proposal, approval, budget and report; a research group managing milestones, equipment bookings and submissions;
and any leave or purchase desk, where the approval queue is the whole application.

Two extensions would widen it. If the identity edges moved to identifiers and the department boundary became a database rule, several departments could be served from one deployment, which is the point at which the decisions recorded in §6.4 would have to be paid for first.

##7.3 CO–PO–PSO MAPPING

The department's mapping sheet belongs here, filled in by the team and confirmed by the guide before the report
is bound. The course outcomes below are drafted from what the project actually required; the strength of each
correlation is left blank rather than guessed, because a number in this table is an assertion about the
curriculum and not about our code.

[[TABLE Table 7.1 CO–PO–PSO mapping (to be confirmed with the guide) | CO | Statement | PO1 | PO2 | PO3 | PO4 | PO5 | PO6 | PO7 | PO8 | PO9 | PO10 | PSO1 | PSO2 | PSO3
CO1 | Model a department's coordination work as records with state, owners and history |  |  |  |  |  |  |  |  |  |  |  |  |
CO2 | Enforce role-based access on the server and keep the client in agreement with it |  |  |  |  |  |  |  |  |  |  |  |  |
CO3 | Design and test a date and calendar policy that survives two independent clients |  |  |  |  |  |  |  |  |  |  |  |  |
CO4 | Compute explainable priority and risk from stored data, and defend the choice |  |  |  |  |  |  |  |  |  |  |  |  |
CO5 | Use a language model at a stated boundary, with the system correct without it |  |  |  |  |  |  |  |  |  |  |  |  |
CO6 | Deliver the project with version control, generated documentation and an in-repo test suite |  |  |  |  |  |  |  |  |  |  |  |  | ]]

[[TODO]] Fill the correlation strength cells with the department's own scale (usually 1, 2 or 3) once the guide
has confirmed the course outcomes; delete or renumber any CO that does not match the syllabus. An empty table is
accepted in a draft; a table of invented numbers is not.

[[PAGEBREAK]]

#CH8 CONCLUSION AND FUTURE SCOPE

##8.1 CONCLUSION

We set out to replace a chat group, a spreadsheet and a tray of paper notes with one system that a small
department could run without money or an administrator, and that is what exists now: eighteen route modules,
eighty-three operations, sixteen collections, sixteen screens, a calendar that accepts what people type and
exports what other software expects, two approval queues that behave differently, and a reminder
engine that cannot repeat itself.

The design decision we would defend hardest is the one that made the project look modest: computing the intelligence instead of generating it. Ninety-one cases and two hundred and forty-four assertions ship with the code and run on any laptop without credentials, and nothing in Chapter 6 rests on anything else.

The second decision worth recording is the one about admitting what is not measured. This report says that four dashboard figures are placeholders, that the storage choice was not tested at scale, and that no study was run on whether the system saves a department time.

For us as a team, the most useful lesson was not React or Firestore. We read those as a class of defect now, and we write a test for each of them.

##8.2 FUTURE SCOPE

Ranked by what they cost against what they buy, the next eight changes are these.

1. Run the measurement this project did not attempt: a task-time comparison against the manual process for one
   named activity type, the System Usability Scale over fifteen to twenty respondents, and the agreement between
   the risk score and the desk's own ranking of the same queue. Until that exists, a sentence about hours saved
   belongs in a proposal and not in a report.
2. Move membership and ownership to identifiers, keep the name for display, and make the reminder resolver refuse
   to guess when a name matches more than one account.
3. Choose one vocabulary for status and priority, make the routes use the enumerations or delete them, and fix
   the seeded data so that an item awaiting approval reaches the desk's queue.
4. Replace the placeholder figures with measurements or remove them, make the report export produce a real
   file instead of a link to one, and have the attachment route return the bytes behind the record it names.
5. Honour the four notification preferences in the message helper, and give the shared department channel
   per-person read state.
6. Refuse privileged roles at self-registration, require a desk role to read the staff list instead of any valid
   token, stop creating accounts on a shared default password, and refuse to start with the built-in secret
   key outside demo mode.
7. Add pagination and the two composite indexes the queries want, and publish database security rules with the
   deployment so the API is not the only door.
8. Only then let a model propose rather than phrase: a draft week's schedule or a task breakdown, with the
   deterministic checker holding the veto and a person required to accept before anything is written. That is
   the direction the planning literature points at, and it needs the audit trail this project already has.

<!--FILL:ch8-table-->
[[TABLE Table 8.1 The eight changes of §8.2, what each one needs, and why it is not in this version | Change | What it needs | Why it is not here
Measure the time saved | a term of cooperation, and an agreed activity type to compare | a partial study is worse than none, and the semester ended
Names to identifiers | a migration of every record that points at a person | it changes the data shape, and the department's records are live
One vocabulary for status | a decision by the guide and the desk together | the enumerations exist in the model file and no route uses them
Real report files | storage that can hold a generated artefact | the demo double keeps bytes on disk, which is not a report service
Notification preferences | an outbox, or a mail credential | both cost money or a server, and neither is in scope for a department demo
Privilege rules at registration and on the staff list | a policy from the office on who may create a desk account | the mechanism is ready, the rule is not ours to invent
Pagination and indexes | a dataset big enough to feel it | at a few hundred documents the whole-collection read is not yet a problem worth a rewrite
A model that proposes | the audit trail, plus a checker with the veto | the trail is here; the checker would be a second project ]]

Each of those eight items is one sentence away from being written up as done. None of them is done, and the
reason for each can be checked in the repository.

[[PAGEBREAK]]
