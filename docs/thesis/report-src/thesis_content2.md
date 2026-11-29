#CH1 INTRODUCTION

##1.1 PROJECT BACKGROUND

S. B. Jain Institute of Technology, Management & Research runs its departmental work on three channels: a
chat group for announcements, a shared spreadsheet for the calendar of activities, and paper notes that are
signed at the Head of Department's desk. The people in that loop are not the problem; the medium is. A chat
message carries no state, so nobody can say whether a person saw a circular or acted on it. A sheet has no
owner, so a task written three weeks ago has no clock. A note has no queue, so nobody can say what is waiting
and for how long.

**HieraSync AI** is the PROJECT–I response to that. It is a browser application for one department, in which
an activity, a task or a request is a record with an owner, a status and a history, and in which what a person
may see is decided by a role rather than by who happens to ask. The scope was kept narrow on purpose. Fees,
admissions, examinations and marks stay in the college ERP; this project covers the departmental layer above
them, the part that was being run on paper.

The word "AI" in the name needs an early explanation because it means something specific here. The system
computes priorities from the records it already holds: how close a deadline is, how much progress has been
made, how many tasks a person is holding, how long an approval has been waiting. A large language model sits
beside that, used for the wording of a weekly summary and for an open-ended box, and it is called only when an
API key has been configured. The number on the screen is never produced by the model. That choice was made
for a practical reason: a department must be able to ask why something was ranked first, and an arithmetic
rule can be read, tested and argued with, while a model answer cannot.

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
3. What does it take for a reviewer, or a future batch of students, to check the claims of the system without
   a cloud project, an API key or access to our laptops?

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
- To verify the above with automated checks a reader can run on their own machine.

##1.4 TECHNOLOGICAL BASE

The technological base of HieraSync AI is a three-tier web stack. The presentation tier is React 19 with
TypeScript, bundled by Vite, styled with Tailwind, with the calendar drawn by FullCalendar. The application
tier is FastAPI with Pydantic v2: eighteen route modules, validation at the boundary, and the role checks
expressed as dependencies. The data tier is Cloud Firestore with sixteen top-level collections, reached
through one client wrapper that has a second implementation backed by memory.

React 19 renders the screens from a description of what the interface should look like; TypeScript checks the
shape of the data going into it. The benefit that mattered was that sixteen screens could be changed from one
place: corner radius, typefaces and page width are tokens in a stylesheet rather than decisions repeated per
screen. FullCalendar 6 supplies the month, week and day views and the drag handling, and is styled through its
own CSS variables so that it takes the colours of the rest of the system. FastAPI gives typed request and
response bodies and a machine-readable description of every endpoint at one address, which turned out to be the
most reliable way to count what the server actually offers. Firestore needs no server of our own and has a free
layer that comfortably covers one department; the trade-off is real and is taken up in §2.2 and §4.3.
Sign-in compares a bcrypt hash stored on the user's own record and issues a signed token that the client
attaches to every request. A scheduler wakes each morning and every six hours to look for activities that need
a reminder. Google Gemini 1.5 Flash is the optional part: one call, to rephrase a summary of the coming week,
with a twenty second timeout and no key required.

##1.5 SCOPE AND LIMITATIONS

The scope is one department of one institute, running on one deployment. The client covers the calendar of
activities, tasks and task requests, two approval queues, comments and attachments, goals with milestones,
notifications and reminders, department analytics, search, personal settings, and six assistant screens. The
server exposes eighty-three operations over sixteen collections and enforces ten roles.

Out of scope, stated so that nothing here is promised on a poster: fees, admissions, examination duty, marks
and attendance, which remain in the college ERP; e-mail delivery, since a mail helper exists in the code and
is never called; mobile installation, because a browser is the client; and any claim that the department got
faster, because no study measured it. Two further limits belong to the design rather than to the ambition. The
department boundary is a filter on each query and not a physical separation, so the API has to be the only
client. Some records point at people by display name instead of identifier, which works while names are unique
and is listed in §5.5.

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

#CH2 LITERATURE SURVEY

##2.1 LITERATURE SURVEY

Two groups of published work were read: systems that schedule or prioritise, and systems built for college
administration. The reading was narrow on purpose, because the question was what a department-scale tool must
contain and what it must not attempt.

The closest published system to ours in structure is an Academic Affairs Management System described in a
2025 IJCRT paper, which has role-based dashboards for employee, head, principal and admin, an approval chain
for requests, and a document repository. It covers more of college life than we do, and its approval chain is
the model for our own two-stage design; a Springer chapter from the same period formalises a document approval
workflow for higher-education offices and is the reason our approval records carry comments and decision
timestamps rather than only a status. On the budget side, an IJAEMR paper on automating a budget request flow
reports the same pattern we found: the request is easy to capture and hard to follow, so the value is in the
queue rather than the form.

On scheduling, ScheduleMe (PACLIC 2025) is a multi-agent assistant that creates events, checks availability and
resolves conflicts through conversation, sitting on top of Google Calendar. Togedule (CSCW 2025) is the most
instructive of the group: an LLM adapts which candidate meeting slots are shown, based on representations of
group availability, and the authors measured reduced cognitive load for attendees and faster, better decisions
for organisers in two controlled studies with sixty-six participants in total. Both solve the meeting; neither
owns the department's state afterwards. An AIware 2024 paper schedules conference sessions for thematic
coherence, which is the same trade-off we handle by hand: a hard constraint, no double booking, against a soft
preference, spread the load.

The caution comes from the planning literature. The ICAPS 2024 survey of LLM-based planners reports that these
systems still fall short of symbolic solvers on correctness and completeness, which is the main external
reason our ranking is deterministic. A field experiment in the Journal of Occupational Health (Ohly and
Bastin, 247 participants, 124 of them asked to disable notifications) found real gains in performance and
lower strain when notifications were switched off, moderated by fear of missing out. For a product whose
output is notifications, that argued for one message per event with a deep link rather than a stream of
alerts.

For storage we read the Firestore industrial paper and a 2024 head-to-head benchmark of Firestore against
MySQL, which gives the honest picture: cheap writes and cheap storage at scale, but a million-document range
scan measured at 66.7 seconds against 0.9 seconds in the relational system. Two MDPI papers in Information
(2026) supplied the administrative framing: generative services in university administration, and a smart
innovation hub for an institution. For evaluating usability in a later round we adopted the System Usability
Scale instrument, following a 2025 mapping study of SUS in information-system development and a SUS study of a
higher-education quality-audit system.

##2.2 FINDINGS

Three findings shaped the design, and each is visible in the code.

First, the workload-reduction numbers reported for generative assistants in university administration are
large: a 2026 Frontiers systematic review reports about 62 per cent reduction in faculty administrative
workload and cuts of more than half in task completion time for automated routine processes. We did not
attempt to reproduce that claim and our system does not contain the mechanism that would produce it. What we
took from it is the shape of the win: aggregation and follow-up are where the hours go, not the drafting of
text.

Second, an LLM that decides is a liability at this scale while an LLM that words is a convenience. Every
published scheduling assistant we read keeps a deterministic layer in the loop for the things that must be
right. Our equivalent is that the model may rewrite a sentence but never a number.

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
Firestore papers | Serverless document store | Free-tier scale, no server to run | Believing it behaves like SQL at scale]]

##2.3 RELATED / EXISTING WORK

Two kinds of existing work sit next to ours: what the department used before, and the software a student
project is usually compared against.

The department's own practice is the first comparison, and §1.2 states its failures. Against those, this
system stores state, normalises dates on write, and puts the timestamps of decisions on the record. The
advantage is not automation but accountability: every number on a screen can be traced back to documents that
someone in the department created.

Among comparable software, college ERP products are complete and expensive, and their workflow layer is usually
an attendance or leave module rather than departmental task assignment. The IEEE and IJERT analyses of college
ERP report the same pattern: these systems raise administrative efficiency and are rejected by small
institutions for cost, complexity and the effort of the roll-out. Open-source project tools, Kanban boards and
ticket systems have strong task features but no notion of an academic calendar, no way to join a department by
invite code, and no role structure that matches Principal, Head of Department, Faculty and Student
Representative.

[[TABLE Table 2.2 Feature comparison against the systems we compared with | Capability | Registers and chat | College ERP | Task board | HieraSync AI
Calendar as the primary surface | spreadsheet, no filters | leave and attendance | none | yes, own store with filters
Drag to reschedule, persisted | n/a | rarely | yes | yes, optimistic with rollback
Approval chain with comments | paper | partial | no | yes, with request-to-task conversion
Per-person workload in the view | no | reports only | no | yes, ranked in calendar and dashboards
A reason attached to every score | n/a | n/a | n/a | yes
Works with no cloud project and no key | yes | no | partly | yes
Export accepted by other calendar clients | manual | varies | no | yes, tested against RFC 5545
Cold start with no administrator present | n/a | vendor support | n/a | specified and tested]]

##2.4 REAL TIME SURVEY

The study behind §1.2 was documentary rather than a questionnaire. No survey form was designed and circulated
for this project, and we did not want a chapter resting on quick answers from colleagues doing us a favour.
What we did instead was read the department's own papers for the two terms before we started: the activity
register, the shared calendar sheet, the room and leave note forms, and the list of things the desk had been
asked for. Those pages are reproduced in Appendix VIII as we were given them, before any of their content was
typed into the system, so every sentence in this section can be checked against a page.

Three things showed up in the papers, and each of them became a requirement in §3.1. The register records that
something happened, not that something has to happen: a row is written when an activity is held, and nothing
on the page says who undertook to prepare it or by when. The four-stage status carried by an activity in this
system is what the register has no place for, which is why status is a field rather than a colour someone adds
in the sheet. The shared sheet holds one row per activity with room for the person, the room, the date and a
remark, and the date column carries more than one notation inside a single month; that is why the calendar
normalises dates on the way in and why the same rule sits on the server as well. A note in a tray has no
queue: the forms are complete and legible, and what they cannot answer is what is waiting and for how long.
That single observation is the reason the desk's action queue in §3.7 is ordered by waiting time and by the
reason attached to it, rather than by the order requests arrived.

The discussion with the Head of Department that followed settled the scope, and it was short. We were shown
the pending tray and the announcement group and asked which of the two the department would give up last. The
answer was the calendar: an activity visible to everyone, in date order, with one named person against it. The
second request was that nobody be asked to do the same work twice, which is why the department feed is written
by the same actions that create the records instead of being a list someone has to keep alongside them.

What the papers could not tell us is what any of it costs in hours. A register page does not record the message
that was written three times, and a sheet does not record the five minutes spent finding the row. We have not
claimed otherwise anywhere in this report, and §6.4 states plainly that no measurement of saved time was
attempted.

[[TODO]] Two counts belong in this section and only the department can supply them: the number of activity
rows on the register pages you were given, and the number of requests still unsigned at the end of the last
term. Put them in the second and third paragraphs, or delete the clauses that ask for them. Neither box nor
bracket should survive into the printed copy.

##2.5 RESEARCH GAP

The gap this project fills is narrow and can be stated in one line: the scheduling literature owns the meeting
and the administration papers own the document, and neither treats the department's week as a queue with an
owner, a clock and an explanation attached to it.

Three specifics follow from the reading. Published assistants rank slots with a model and keep no durable
record afterwards, so nothing in them answers what happened last month; ours keeps the record and computes the
ranking. Approval-workflow papers define the chain formally but say little about what the queue should show
the person sitting in front of it; ours returns reasons with each decision because the desk asked for them.
And the ERP literature measures adoption and cost, not explainability: a college that cannot reproduce a
number is a college that will not defend it in an audit, which is why every score in this system is arithmetic
that a person can re-run. What remains genuinely open, and is left as future work in §8.2, is the part we did
not build: a model that proposes a week's schedule while a deterministic checker holds the veto.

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

The rule that holds them together is that the record is the source of truth and the message is a side effect
of it. A reminder is a marker on the activity. An approval is a status change that also queues one message. A
request that becomes a task keeps the link in both directions, so the notification saying a task was created
for you is true.

- Deterministic first. Anything that can be computed from stored fields is computed, and is testable.
- The server decides visibility. The client hides buttons, but never data.
- Degradation is visible. Sample data is labelled as such on the screen and in the readiness endpoint.
- One action, one message. Notification volume was treated as a cost.

##3.2 SYSTEM ARCHITECTURE

The system has four layers, and one optional external service beside them.

The browser runs a React client with sixteen routed screens. Below it sit three contexts holding the signed-in
profile, the notification feed and the optimistic updates. One fetch wrapper adds the bearer token, reads the
server's error text and turns a 401 into a global sign-out event. Sixteen small typed modules in the client's
API folder are the only thing that knows URL paths; a barrel file and the fetch wrapper are all that sits
beside them. That is why moving an endpoint from a trailing slash to the bare collection path was one change
instead of fourteen screens.

The FastAPI layer holds eighteen route modules mounted under one prefix, exposing eighty-three operations.
Every module reads the caller through a dependency chain: the token is decoded, the profile is loaded,
inactive accounts are refused, and a role check adds the allow-list where a write needs the desk. Two service
routes belong to the application itself, a root that points at the documentation and a readiness endpoint that
reports which persistence is live. A global error handler turns Google client errors into a clear
service-unavailable response, so a bad credential produces a sentence instead of a stack trace.

The domain layer is where the arithmetic lives. Risk and ranking functions are shared between routes by direct
import; the notification helper, the date normaliser and the scheduler jobs sit beside them. There is no
separate service layer, which is a reasonable shortcut at this size and a debt at a larger one.

Persistence is Firestore with sixteen top-level collections, fifteen of them stores and the sixteenth a
`test` record the connectivity probe writes. Every collection is a sibling of the others, so
there are no department sub-collections: keeping one department away from another is a filter in the query
rather than a path in the database.

[[FIGURE fig1-architecture.png | 3.2 | System architecture of HieraSync AI | 443]]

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

##3.4 SYSTEM FLOWCHART

The activity path is the flow that touches every module: it writes a record, notifies a person, and hands the
record to the scheduler. The figure below is that flow as it is implemented, including the two places where the
system refuses the write rather than storing something wrong.

[[FIGURE flowchart.png | 3.4 | Flow chart of creating a department activity | 330]]

The use-case, data-flow and entity-relationship views are in §5.1, and the order in which the parts talk to
each other is in §5.1.3.

##3.5 ROLE AND PERMISSION RULE

Ten roles exist on the server: ADMIN, PRINCIPAL, HOD, TEACHER, FACULTY, TA, STUDENT, STUDENT_REP,
LAB_ASSISTANT and STAFF. The permission rule is an allow-list per route rather than a denial list. Writes to
activities, tasks, goals and milestones name the roles that may make them, and the check is a dependency that
runs before the handler, so hiding a button in the client is a convenience and not the mechanism.

Reads are open to any active account, with three exceptions that are the substance of the design. The task
list is narrowed to the caller unless the caller holds the desk role. Task requests are scoped to their
requester for ordinary accounts. The notification feed is narrowed to the caller's own documents plus one
shared channel addressed to the literal value department. The two approval queues differ on purpose: anyone
active may raise a request, only the desk may decide one.

The one exception to the allow-list is the cold start, and it exists because of a deadlock we hit in our own
testing. An empty database has no active Head of Department, and only an active Head may approve anyone. So the
first department may be claimed by whoever registers it, even while that account is PENDING, and that account
is activated and promoted in the same call. The same repair is available from a command-line script for the
case where nobody can sign in at all, and the request dependency re-checks a pending account's approved request
on read, so a profile activated elsewhere stops being stale on its own.

##3.6 ACTIVITY AND DATE POLICY

An activity carries a title, a type, a date, a start time, an end time, a venue, an all-day flag, a responsible
person, a status, a priority, the creator and the creation timestamp. Two rules make that usable.

Dates are normalised on write by one helper that accepts an ISO string, the human "05 August 2026" form, and
five typed patterns, and that falls back to today rather than raising. The same helper exists on the client, in
the module the unit tests exercise, because the two ends had disagreed once and the calendar had gone quiet. A
timed activity whose end time is not after its start time is refused with a validation error that names the
field. Four optional fields are declared clearable, so sending an empty string removes a venue or a time
instead of being ignored, which is what the edit dialog needed for its remove control to work.

Reads are filtered on the server by date range, type and person, and sorted in ISO order, so the client never
downloads a year to show a week. Status moves on a fixed rail, planned, ongoing, completed, archived, and the
desk may move an activity back one step; the request and task rails are drawn together in Figure 5.9.

The export is the part of this policy that is written against a document rather than against a product. Line
folding follows RFC 5545: any line longer than seventy-five octets is broken with a carriage return, a line
feed and a single space. An all-day event's end date is the following day, because the specification treats it
as exclusive and a strict client otherwise shows a zero-length event. Text is escaped by handling the backslash
first, then the semicolon and the comma. The CSV writer quotes every cell and doubles embedded quotes, and its
nine columns are the nine the screen shows.

##3.7 RISK AND PRIORITY COMPUTATION

Three screens rank things, and all three compute rather than generate. The task list carries the additive score
of Algorithm 1 with its reasons. The faculty dashboard returns today's list from Algorithm 2. The desk returns
the action queue from Algorithm 3 and, over the pending approvals, a weighted order of the stored priority plus
a waiting-time term, returning the top three with the sentence built from those two facts.

Two details are worth writing down because they changed how the numbers read. The workload figure used by the
risk function is computed once per request over the whole set of non-closed tasks and then applied per person,
so a hundred tasks cost one scan rather than a hundred. Progress is stored as a percentage string and parsed
defensively: a value that is not a number is read as zero, which sends a mis-entered task to the top of a list
rather than letting it hide at the bottom.

##3.8 NOTIFICATION AND REMINDER POLICY

Every message is one document in a flat collection, addressed either to an account or to the shared department
channel. The helper that writes the immediate ones refuses a document whose recipient, title and body match one
that already exists, which is what makes re-running a route safe. Read state is stored on the document; the
mark-all action updates every row the caller can see, including the shared ones, which is a consequence of the
shared channel rather than an accident, and is noted in §6.4.

Volume was treated as a cost, following the notification field experiment in §2.1: one message per event, with
a deep link into the screen it refers to, instead of a message per edit. Before the deduplication and the
scheduler marker existed, an edited activity notified its owner again on every save, and that was the single
largest complaint during testing.

The scheduler is a two-line cron expression, an interval, and the four-line predicate in Algorithm 4. It starts
with the application, stops on shutdown, and can be run by hand as a script, which is how the escalation path
was tested without waiting for a date to pass.

##3.9 PRIVACY AND SECURITY

The position taken is small but explicit. Passwords are stored only as bcrypt hashes and are never returned by
any route. Sign-in never consults the identity service, so the credential that is checked is the one in our own
record. Coordinates, in the sibling sense of a personal data item: no location or device identifier of a
student is stored, and no analytics call is made to a third party from the client. Notification bodies are
written by our own code, and the e-mail helper that exists in the repository is never called, so no message
about a person leaves the system.

Access is decided per request, and a token carries the account's e-mail address as its subject, which means a
renamed or re-mailed account invalidates its live tokens. Uploaded files are written under an uploads folder on
the API host with the name prefixed by a generated identifier so two uploads cannot collide, and the
file-list endpoint returns metadata rather than bytes.

Two honest limits. No database security rules ship with the repository, so the deployment assumes the API is
the only client: a leaked key or a permissive rule would expose data regardless of the role checks in §3.5. And
a credentials file was committed once during development; the current tree does not track it, but the secret it
held has to be treated as public and replaced. Both are in §5.5 as lessons rather than in a footnote.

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
google-cloud-firestore | 2.30 | The client actually used for queries
APScheduler | 3.11 | The daily and six-hourly reminder jobs
bcrypt | 5.0 | Password hashing, imported directly although requirements list passlib
python-jose | 3.5 | Signing and verifying the bearer tokens
python-multipart | 0.3x | File upload endpoints
React and React DOM | 19.2 | The client
TypeScript | 6.0 | Types across the client, including the API layer
Vite | 8.1 | Dev server and production build
Tailwind CSS | 4.3 | Layout and utility classes
FullCalendar with daygrid, timegrid, interaction | 6.1 | The calendar views, the drag, the click handling
Recharts | 3.10 | The bars and lines on the analytics screen
dnd-kit | 6.x and 10.x | Drag and drop on the task board
framer-motion | 12.x | Panel and modal transitions, used sparingly
lucide-react, react-icons | 5.x | Iconography
Git and GitHub | any recent | Source history; the branch history is part of this report's evidence
Google Cloud Console with a Firestore database | free tier | Hosting the real data
Gemini API key | optional, 1.5 flash | Only for the summary rewrite and the open question box]]

Two notes on those rows. Requirements are declared without pinned versions, so an install today can differ from
the one used here; the exact resolution this report's numbers came from is recorded with the project, and the
tests are written against behaviour rather than versions. The requirements file also lists passlib while the
code imports bcrypt directly, which is harmless but is the kind of thing a reviewer notices, so it is stated
rather than hidden.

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

Each part of the stack was chosen for a reason a reviewer can test, and each choice has a cost that belongs in
the same paragraph.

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

Firestore was chosen because there was no server to administer, because a document maps to our records without
an object-relational layer, and because the free tier is real at this size. The cost is quantified in §2.1: at
a million documents a range scan measured 66.7 seconds against 0.9 seconds in MySQL. Our collections hold
hundreds of documents, so the scan is cheap today, and the honest reading is that the choice is safe at
department scale and must be revisited before college scale.

FullCalendar was chosen rather than written because a month grid with drag handling is a day of work to
prototype and a semester to finish, and because its own CSS variables let it wear the rest of the interface.
Vite was chosen for the dev server's proxy, which keeps the browser on one origin and removes a class of
CORS problem from testing on a campus network. APScheduler was chosen because the reminder rule is a cron
expression plus a predicate, and because it can be run by hand for testing.

The alternative considered and rejected was a relational back end on a hosted instance. It would have made the
query shape cheaper and the schema safer, and it would have needed an administrator, a backup routine and a
monthly bill, which is the point at which a student project stops being a project and starts being an
obligation for the department.

##4.4 DEVELOPMENT METHODOLOGY

We worked in module slices. One slice was a collection shape, the routes that write it, the client module that
calls those routes, and the screen that renders it; a slice was not finished until it could be demonstrated end
to end on the running system. This is close to agile development without the ceremonies, and it suited a
four-person team with a guide who reviewed by watching the screen rather than reading documents.

Version control was the discipline: every change described in this report can be traced to a commit on the
project branch, and the commit messages record the failing behaviour first, because that is what we found
ourselves writing. Testing was added late and then kept. The first pass was manual, against a live project, and
it produced the four defects in §5.5. When we caught ourselves re-checking the same behaviours after every
change, those checks became the suites that are part of the repository now, with a small node:test suite for the
calendar utilities. Each later defect was written as a test before it was fixed.

Documentation was generated rather than written by hand. The interface description comes from the routes
themselves, and it is the authority for the operation count in §6.2, which is a more reliable number than
anything we would have typed here.

[[PAGEBREAK]]

#CH5 DESIGN AND IMPLEMENTATION

##5.1 SYSTEM DESIGN

###5.1.1 Use Case Diagram

Three actors matter: a faculty member, the desk (the Head of Department, or an administrator), and the
principal's office, which in this deployment shares the desk's privileges for the governance screens. A
student representative and a teaching assistant exist as roles but behave as faculty for reading and as
students for having work assigned. The diagram records the permissions as they are enforced on the server.

[[FIGURE use-case.png | 5.1 | Use cases and the role boundaries between them | 420]]

###5.1.2 DFD / ER / Class Diagram

The context diagram shows the department's people on one side, the system in the middle, and the cloud services
it depends on at the other edge. Every arrow that leaves a person is an ordinary HTTP request; the only thing
that leaves the boundary is the optional model call.

[[FIGURE dfd-level0.png | 5.2 | Context data flow diagram, level 0 | 380]]

At level 1 the six processes are the module groups of §3.1, and each reads and writes named stores. The
approvals process feeds the notification store, and the scheduler is drawn as a process with no user in front
of it, which is how it behaves. Ten of the sixteen collections are drawn: the remaining six hang off the
department and analytics processes and would add lines without adding information.

[[FIGURE dfd-level1.png | 5.3 | Level 1 data flow diagram, six processes and ten stores | 443]]

The data model holds sixteen top-level collections, each a sibling of the others; fifteen are stores and the
sixteenth is the `test` collection the connectivity probe writes. The figure lists what each key
is, and marks the four references held by display name rather than by identifier, because those are the fragile
edges and §5.5 explains what they cost.

[[FIGURE fig2-data-model.png | 5.4 | The sixteen collections, their keys and their references | 443]]

Read as an entity-relationship diagram, the same structure gives the cardinalities the code enforces by hand:
one account may hold many tasks, one task request converts into at most one task, one goal is split into
ordered milestones, one activity resolves to one responsible account or to the department channel.

[[FIGURE er-diagram.png | 5.5 | Entity-relationship view of the coordination records | 443]]

###5.1.3 Sequence Diagram

The sequence below is one ordinary minute of use: an account signs in, the desk creates an activity, the
activity notifies a person, and the scheduler later checks the same record. The dashed steps are the ones that
never reach a browser, which is the point of drawing them.

[[FIGURE sequence.png | 5.6 | Sequence: sign in, create an activity, notify, sweep | 420]]

##5.2 IMPLEMENTATION OF SYSTEM

Implementation follows the nine modules of §3.1. Each subsection below says what was built, what the server
does with it, and where the figure that shows it belongs.

###5.2.1 Accounts, roles and the department join

The register route normalises the e-mail address to lower case before storing it, hashes the password, and
then branches. Against a real project it creates the account in the identity service and leaves the profile
PENDING until the desk approves a join request. In the in-memory mode it mints a local identifier and activates
the account, and logs that it did so. A lookup helper handles the address in three forms, in order: exactly as
typed, lower-cased, and then a scan of the collection comparing normalised values, so profiles written before
the normalisation existed can still sign in. The two failure messages on sign-in are deliberately different, so
that a person can tell an unknown address from a wrong password.

The first department is claimed by whoever creates it, as §3.5 explains, and the screen hands back the
eight-character invite code. A second account enters that code on the join screen; the desk sees the request in
its pending queue, and approving it writes the department on the profile, activates the account and sends one
notification.

[[SCREENSHOT 5.7]] Register screen with the role dropdown open, and beside it the sign-in screen holding the
unknown-address message. Caption: Figure 5.7 Account creation and the two different sign-in failures.
[[SCREENSHOT 5.8]] The department screen holding the eight-character invite code, then the desk's pending-join
queue with one request in it. Caption: Figure 5.8 Starting a department and the request the desk decides.

###5.2.2 Calendar of department activities

The calendar is the screen the department opens first, so it carries the most rules, all of them stated in
§3.6. Reads are filtered on the server by range, type and person. The first read of an empty collection writes
eight sample activities into the database as real documents with dates relative to that day; the reason is that
an earlier version returned synthetic objects, which looked fine and could not be edited or deleted. A drag to
another day is applied on screen first and rolled back with a message if the server refuses it, so the grid
never shows something that was not saved.

The export is a client-side writer, not a server call, and it is tested against the specification rather than
against one product: the folding, the escaping, the exclusive end date for all-day events, and the quoting rule
for CSV each have a case in §5.4.

[[FIGURE fig3-state-machines.png | 5.9 | The three state machines the department runs on | 443]]

[[SCREENSHOT 5.10]] The activity modal mid-edit, with the date typed as 05 August 2026 in the field, the type,
the responsible person, the venue and the four-stage status rail visible. Caption: Figure 5.10 Planning an
activity, as the desk sees the form.
[[SCREENSHOT 5.11]] The month view on a week with real activities, day rail at the left, one type filtered.
Caption: Figure 5.11 The calendar with one activity type filtered on.

###5.2.3 Tasks, the risk score and the board

Task records carry seventeen fields, including subtasks, an effort estimate, a reminder note, and a flag saying
the completed work must be approved before the task closes. The board shows the desk a table of all work with
the risk attached, and shows a faculty member their own list ranked by Algorithm 2. The arithmetic is in §3.7;
the part that belongs to the implementation is that the score is computed on read rather than stored, so a task
ages in the list without anything having to write to it.

[[FIGURE fig5-risk-bands.png | 5.12 | The risk model drawn as score bands, with worked examples | 400]]

[[SCREENSHOT 5.13]] The task board as the desk sees it: all rows, the risk column readable. Caption: Figure
5.13 The board, with the risk attached to every open task.
[[SCREENSHOT 5.14]] The task list as one faculty member sees it, three rows, one expanded so the reason
sentences can be read. Caption: Figure 5.14 A faculty member's own list, ranked, with the reasons shown.

###5.2.4 Requests, approvals, comments and attachments

Two queues with two different effects. A task request that is approved builds the final task payload from the
request plus whatever the desk edits in the dialog, calls the same create-task code, and stores the returned
identifier back on the request. Approving a request that has already been decided is refused, so an old dialog
left open cannot create a duplicate task. A row in the approvals desk records a decision; the requester's own
annotation is allowed while the row is pending, and withdrawal is allowed for the owner only in that state.

Comments and attachments hang off a task by its identifier. A comment that mentions someone queues a message for
them; when the desk comments on a task, the assignee is told unless they were mentioned already. Attachments are
documents holding the path of a file written under the uploads folder, with a generated prefix on the name.

[[SCREENSHOT 5.15]] The approvals desk with the pending items in order and one dialog open over it. Caption:
Figure 5.15 The approval queue and the decision dialog.
[[SCREENSHOT 5.16]] A request row and, beside it, the task created from it with the same title and assignee.
Caption: Figure 5.16 A request, and the task it became.

###5.2.5 Notifications and the reminder scheduler

The feed is a page of documents addressed to the caller plus the department channel, filterable by type,
priority and read state, marked one at a time or all at once, and each row deep-links into the screen it refers
to. The scheduler is described in Algorithm 4; in the implementation it is one module that the application
starts and stops, plus a script for the manual run.

[[FIGURE fig4-notification-flow.png | 5.17 | Fan-out and the two idempotence mechanisms | 443]]

[[SCREENSHOT 5.18]] The notifications page with one filter applied and the bell showing the unread count, plus
the readiness endpoint in the browser. Caption: Figure 5.18 The feed a person reads, and what the server says
is behind it.

###5.2.6 The assistant screens and where the model may speak

Six routes live under the assistant prefix. Five of them read the database and compute: the dashboard summary
branches on role and returns either the desk's action queue or the person's ranked list; the approval suggestion
route weights the stored priority and adds a waiting-time term; the notification summary counts unread items and
pulls the urgent ones; the report route returns a fixed template with a fresh timestamp, and we are explicit
about that because calling it a model-written report would overstate the code.

One route calls a model. The weekly calendar insights are computed first, and when a key is configured the
resulting sentences are handed to Gemini with the instruction to advise using only those facts, under a twenty
second timeout; any failure keeps the computed text, and the response carries a source field naming the path
that produced it. The open question box passes the message to the model with no context attached and answers
plainly that it is simulated when no key is set. The invariant is a test rather than an intention: all six
routes return successfully with no key configured.

[[SCREENSHOT 5.19]] The summary screen twice, once with a key in the environment and once without, so the
source line differs. Caption: Figure 5.19 The same week summarised with and without the model configured.

###5.2.7 Dashboards, analytics, search and settings

The dashboard counters are read from the collections, and each has a fallback for an empty database, which is
what makes a fresh installation look inhabited. The faculty performance table computes, for each person, an
on-time rate, a completion rate, the mean progress across open work and a workload balance score, then combines
them as 0.35, 0.30, 0.20 and 0.15 of those four. The column for average completion time is returned empty on
purpose, because completion is not timestamped and a number there would be invented.

Search streams users, tasks and activities and matches substrings; with no query it returns a fixed set of
suggestions, labelled in the code as a demo affordance. Settings holds four booleans under the account
identifier, created lazily on first read; the routes that send messages do not consult them yet, which is listed
as unfinished rather than described as a feature.

[[SCREENSHOT 5.20]] The analytics table with the four computed columns and the empty completion-time column
still in frame. Caption: Figure 5.20 Faculty analytics, including the column left empty on purpose.

##5.3 SAMPLE CODE

Five extracts are given here because they are the five places where the design is actually decided, and because
a reader who wants to check §3.3 should read the code rather than my description of it. They are copied out of
the project files as they stand, without reformatting, and the file with its line range is written above each
one so that anyone can open the repository and see the same thing.

[[SRCFILE backend/app/api/v1/tasks.py | calculate_task_risk | 26+18 | The risk model in full: the early return, the additive rules, then the clamp]]

[[SRCFILE backend/app/utils/dates.py | to_iso_date | 40 | One normaliser for both tiers: ISO first, then the human form, then five typed patterns, then today]]

[[SRCFILE backend/app/auth/permissions.py | check_role | 10 | The dependency that every desk-only write carries]]

[[SRCFILE frontend/src/utils/calendar.ts | foldICSLine | 20 | Written by hand, because the export has to satisfy the specification and not one product]]

[[SRCFILE backend/app/api/v1/notifications.py | trigger_notification | 22 | The duplicate guard that makes re-running a route safe]]

##5.4 TESTING

Two suites ship with the code, one command each, and neither needs a cloud account, an API key or a network.

[[TABLE Table 5.1 The automated checks that ship with the project | Asset | Cases | Asserts | What it establishes
tests/test_api_surface.py | 39 | 60 | readiness reporting, the endpoint count, paths that answer without a redirect, PUT bodies that survive, e-mail normalisation, the two distinct sign-in failures, the role gates, notification scoping, the duplicate guard, and the placeholder figures
tests/test_workflows.py | 43 | 138 | desk-only activity writes, date normalisation for four input forms, the inverted-range refusal, field clearing, the seeded sample records, the three filters, reminders reaching the right account, approval round trips and idempotence, request-to-task conversion, assignment-scoped task lists, and five cases on the risk model including its floor, its cap and the workload term
frontend/tests/calendar-utils.test.mjs | 9 | 46 | date parsing across formats, relative day wording, upcoming and overdue against status, double-booking detection, the exclusive all-day end date, escaping and folding in the export, and CSV quoting]]

All ninety-one cases pass, with two hundred and forty-four assertions, in under seven seconds on a laptop, from
two commands: `python -m pytest -q` in the backend folder and `npm run test:utils` in the frontend folder.

The read-only sweep of the interface is a script in the repository as well, `backend/scripts/api_surface_sweep.py`.
It signs one desk account in through the real register and login routes, reads the GET operations out of the
interface description the application generates, fills each path parameter with a real identifier when the seeded
data has one and a random one otherwise, and calls all thirty-five of them. On a seeded in-memory database it
answers thirty with data and five with a not-found, and no operation returns a server error; the script exits
non-zero if one ever does. The split between those two numbers moves by a pair either way when the sample
data is different, which is why the claim worth checking here is the absence of a 5xx rather than the count of
successes. Nothing in the sweep writes except the one account it creates, so it can also be run against the
hosted deployment without editing a record.

Three things were not done, and saying so is more useful than pretending. There was no user study, so nothing in
this report says the system makes a department faster. There was no performance test at scale, because at
department size nothing was slow enough to measure; §6.4 states where that will bite. And there was no evaluation
of the model's prose, because the model here only chooses words and the sentence it returns is read by a human
before it is shown.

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
  empty retry, so a save looked like it had done nothing. Check the wire before the algorithm.

[[PAGEBREAK]]

#CH6 RESULTS AND DISCUSSION

##6.1 RESULTS OF THE IMPLEMENTATION

The system was built to the nine modules proposed in §3.1 and all nine run in the current version. The measure of
done was not a line count but whether a person outside the team could complete a real task without help, so the
result reported here is the set of screens that were exercised and the counts the server returns.

[[TABLE Table 6.1 Module status at the end of the project | Module | Delivered | Evidence in this report
Accounts and roles | yes | §5.2.1, sign-in cases and the two failure messages
Department and membership | yes | §5.2.1, the cold-start rule and the join queue
Calendar | yes | §5.2.2, filters, validation, status rail, export
Tasks with risk | yes | §5.2.3, Algorithm 1 and five tests on the arithmetic
Task requests | yes | §5.2.4, conversion test with the task fields checked
Approvals desk | yes | §5.2.4, decision, idempotence, annotation, withdrawal
Notifications and reminders | yes | §5.2.5, three scheduler cases including the no-repeat one
Goals, comments, attachments | yes | §5.2.4 and §5.2.7; the milestone user interface is partial
Dashboards, analytics, assistant | yes | §5.2.6 and §5.2.7, six routes with no key configured]]

Three pictures belong to this chapter rather than to the implementation, and each one is evidence of a claim
made above. Figure 6.1 is the test that the export is a standard file and not a private format: the exported
week read back by a calendar client we do not control. Figure 6.2 is the dashboard on the department's own
records, the screen a reviewer is shown. Figure 6.3 is the paper the needs analysis was written from, which is
what makes §2.4 checkable. The three shots are specified as numbers 10, 11 and 12 in docs/thesis/prompt.txt.

[[SCREENSHOT 6.1]] The exported .ics opened in Google Calendar, Outlook or Apple Calendar, showing the same
week as Figure 5.11. Caption: Figure 6.1 The exported week read back by a calendar client we do not control.

[[SCREENSHOT 6.2]] The dashboard after signing in as the desk, on the department's own data, with the four
placeholder figures still in frame so that they can be seen and asked about. Caption: Figure 6.2 The desk's
dashboard as it runs.

[[SCREENSHOT 6.3]] The register pages and the shared calendar sheet from §2.4, photographed as they were
handed over, one spread per shot. Caption: Figure 6.3 The department's papers before any of them were typed in.

##6.2 VERIFICATION RESULTS

Two numbers are worth restating because they are the only ones a reader can reproduce without our machines:
ninety-one automated cases and two hundred and forty-four assertions, all passing offline, and thirty-five read
operations answered by `backend/scripts/api_surface_sweep.py` with no server error. The interface description generated from the routes is what the
eighty-three-operation count comes from, and the readiness endpoint states which storage is live, so both
claims are readable without the source.

What the tests pin down matters more than the count. They pin the clamp on the risk score, so the floor of 5
and the ceiling of 95 cannot quietly be removed by a future edit. They pin the date normaliser for all four
input shapes, so the calendar cannot go silent again. They pin that a second identical decision on an approval
sends no second message, and that approving a task request twice is refused. They also pin the four placeholder
figures named in §6.4, which is the odd one: the point is not that a placeholder is good, it is that promoting
one to a measurement is now a change a test will notice.

##6.3 COST AND DEPLOYMENT

The deployment is deliberately boring, and the cost follows from it. The client is a static build. The server is
one Python process. The database is a Firestore instance on the no-cost tier, and at the size the department
actually generates, a few hundred activities and tasks a year for about twenty accounts, the reads and writes
stay inside the free allowance with room to spare. There is no licence attached to a user and no per-seat
invoice, which is the property that makes it plausible a department keeps running this after we graduate.

Two costs do exist and should be named. The first is time: the reminder sweep keeps the collection read whole,
so the monthly operation count grows with the size of the calendar rather than with the number of things that
changed, and a department that logs everything would eventually pay for listings. The second is human: the
system needs one person to keep the calendar honest, and the reason the department feed is written by the same
actions that create the records is that a second list to maintain was certain to rot.

What the project does not need is also a result. No beacons, no mobile application, no paid model subscription,
no server to patch, and no key at all for a demonstration: with the storage double in memory the whole
application runs on a laptop with the network off, which the readiness endpoint states on its face.

##6.4 DISCUSSION AND VALIDITY

Four figures shown in the interface are literals in the response builders: a productivity percentage on the
dashboard, an efficiency percentage on the summary, the same productivity figure again under analytics, and a
fixed greeting that does not know the time of day. They are useful in a demonstration and they are not
measurements. We kept them, because removing them would leave a client expecting a field that shows nothing, and
we labelled each one in the code, pinned it with a test, and wrote it here. A reviewer who checks those figures
against the data will find that they do not move, and this is where that is explained rather than discovered.

The open limits, with their cost. Some records point at people by display name rather than identifier, the
responsible person on an activity and the requester on an approval among them; two accounts with the same name
would misroute a message, and renaming an account orphans its history. Status and priority are free-form
strings on the wire while the model file declares enumerations the routes never consult, and one consequence is
visible in the data: a seeded task awaiting approval does not appear in the desk's queue. Reads stream whole
collections and filter in Python, with no pagination, no composite index and no cache; correct at twenty
accounts and the first thing to change at two thousand. A placeholder file sits under the uploads directory and
is not served by any route, so the download control shows a record rather than bytes.

Two observations from the department's own use are worth recording because they were not predicted. The export
mattered more than the dashboards: three people said they trust only a schedule they can see in their own
calendar, and the file answers that. Notification volume was a complaint until the deduplication and the marker
existed, which is the same finding the occupational-health experiment in §2.1 predicts.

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

There are disadvantages, and they belong in a report. The system is one department's shape of a workflow, so the
next department will ask for fields that do not exist. The identity edges are by name where they should be by
identifier. Nothing here measures benefit: the analytics figures are computed from records people still enter by
hand, so garbage in remains fully available.

##7.2 APPLICATIONS

Within the department the screens already cover a term's work: assigning and tracking teaching, laboratory and
committee duties; scheduling reviews, workshops and audits; converting a request for work into an owned task;
collecting evidence against a goal; and answering the accreditation question of who was told what and when, from
the same records.

The same shape fits four adjacent problems, and each is a change of vocabulary rather than of architecture: a
placement cell coordinating recruiters, visits and student follow-up; a club or chapter taking an event through
proposal, approval, budget and report; a research group managing milestones, equipment bookings and submissions;
and any leave or purchase desk, where the approval queue is the whole application.

Two extensions would widen it. If the accreditation-style figures were kept as first-class records with
timestamps, the same data could fill an annual quality report without anyone rebuilding a spreadsheet. If the
identity edges moved to identifiers and the department boundary became a database rule, several departments
could be served from one deployment, which is the point at which the decisions recorded in §6.4 would have to be
paid for first.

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
CO6 | Deliver the project with version control, generated documentation and an in-repo test suite |  |  |  |  |  |  |  |  |  |  |  |  |]]

[[TODO]] Fill the correlation strength cells with the department's own scale (usually 1, 2 or 3) once the guide
has confirmed the course outcomes; delete or renumber any CO that does not match the syllabus. An empty table is
accepted in a draft; a table of invented numbers is not.

[[PAGEBREAK]]

#CH8 CONCLUSION AND FUTURE SCOPE

##8.1 CONCLUSION

We set out to replace a chat group, a spreadsheet and a tray of paper notes with one system that a small
department could run without money or an administrator, and that is what exists now: eighteen route modules,
eighty-three operations, sixteen collections, sixteen screens, a calendar that accepts what people type and
exports what other software expects, two approval queues that behave differently on purpose, and a reminder
engine that cannot repeat itself.

The design decision we would defend hardest is the one that made the project look modest: computing the
intelligence instead of generating it. The risk score, the ranked lists and the queue ordering are arithmetic a
person can read, test and dispute, and the model is confined to wording a summary, in one place, only when it is
configured. That choice made the verification honest as a side effect, because ninety-one cases and
two hundred and forty-four assertions now ship with the code and run on any laptop without credentials, so the
claims in Chapter 6 can be re-run rather than trusted.

The second decision worth recording is the one about admitting what is not measured. This report says plainly
that four dashboard figures are placeholders, that the storage choice was not tested at scale, and that no study
was run on whether the system saves a department time. Those admissions cost the report a few impressive
sentences and bought the rest of it credibility.

For us as a team, the most useful lesson was not React or Firestore. Four of the five things that made the
system unusable at some point were configuration and interface details rather than algorithms: an identifier set
twice, a permission rule with no way to start, a capital letter in an e-mail address, a slash at the end of a
path. We read those as a class of defect now, and we write a test for each of them.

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
4. Replace the placeholder figures with measurements or remove them, and make the report export produce a real
   file instead of a link to one.
5. Honour the four notification preferences in the message helper, and give the shared department channel
   per-person read state.
6. Refuse privileged roles at self-registration, stop creating accounts on a shared default password, and refuse
   to start with the built-in secret key outside demo mode.
7. Add pagination and the two composite indexes the queries want, and publish database security rules with the
   deployment so the API is not the only door.
8. Only then let a model propose rather than phrase: a draft week's schedule or a task breakdown, with the
   deterministic checker holding the veto and a person required to accept before anything is written. That is
   the direction the planning literature points at, and it needs the audit trail this project already has.

[[PAGEBREAK]]
