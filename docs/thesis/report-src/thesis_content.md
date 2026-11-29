#CH1 INTRODUCTION

##1.1 PROJECT BACKGROUND

Every department of an engineering college carries a second workload alongside teaching. Rooms have to be
booked for reviews, observers have to be appointed, lab inventory has to be checked before an audit, a
workshop has to be announced and someone has to confirm that it will happen. In the department for which this
project was built, that second workload ran on three channels: a WhatsApp group for announcements, an Excel
sheet for the calendar, and paper notes that were signed at the Head of Department's desk. Nothing was wrong
with the people in that loop. The medium was the problem. A chat message has no state, so nobody could say
whether a person had seen a circular or acted on it. A sheet has no owner, so a task written three weeks ago
had no clock. A paper note has no queue, so nobody could say what was waiting and for how long.

HieraSync AI was built to replace those three channels with one system for one department. It is a web
application in which an activity, a task or a request is a record with an owner, a status and a history, and
in which the person looking at the screen is decided by a role rather than by who happens to ask. The scope
was kept deliberately narrow. We did not try to build a college-wide ERP. Fees, admissions, examinations and
marks stay in the college ERP; this project covers the departmental layer above them, the part that was being
run on paper.

The word "AI" in the project name needs an early explanation, because it means something specific here. The
system computes priorities from the records it already holds: how close a deadline is, how much progress has
been made, how many tasks a person is holding, how long an approval has been waiting. A language model sits
beside that, used for the wording of a weekly summary and for an open-ended chat box, and it is called only
when an API key has been configured. The number on the screen is never produced by the model. This choice
was made for a practical reason: a department must be able to ask why something was ranked first, and an
arithmetic rule can be read, tested and argued with, while a model answer cannot.

[[FIGURE fig1-architecture.png | 1.1 | HieraSync AI at a glance: four layers and one optional external service | 14.5]]

##1.2 PROBLEM STATEMENT

The problem we set out to solve can be written in one sentence. A department has no single place in which
administrative work is assigned, tracked, approved and measured, so the same information is repeated across
chat, a spreadsheet and paper, and each copy disagrees with the others. We broke that into five failures that
we could see happening every month, and each of them became a requirement.

- Announcements disappear. A circular posted in a group has no per-person state, so "did you see it" and "did
  you do it" are one unanswered question.
- Deadlines have no urgency. A task on paper is as urgent as a task due tomorrow, so everything looked equal
  and nothing looked important.
- Approvals are invisible once submitted. The requester cannot see where the note is, and the desk cannot see
  what has been waiting longest.
- Dates do not agree with each other. "05 August 2026" and "2026-08-05" in the same column cannot be sorted or
  filtered. This one bit us in our own code during development: an activity saved in the human form silently
  disappeared from the calendar grid.
- Workload is not visible. When the desk wants to know who is carrying the most, somebody rebuilds a
  spreadsheet, and by the time it is ready the numbers have moved.

The aim was therefore not to add another register, but to make the state of the work the thing that is stored.

##1.3 PURPOSE OF STUDY

The purpose of the study was to find out how much of a department's coordination work can be moved into a
small, cheap, self-checking system without asking anyone to learn a new way of working. Three questions guided
the design.

1. Can a document database hold a department's workflow with enough discipline to be trustworthy, without
   building an enterprise system around it?
2. How much of the "intelligent" behaviour of such a system can be produced by plain rules, and what is left
   over for a model?
3. What does it take for a reviewer, or a future batch of students, to check the claims of the system without
   having a cloud project, an API key or access to our laptops?

The third question changed the project more than the first two. It is the reason the application has a second
database implementation that runs entirely in memory, a health endpoint that states which one is live, and a
test suite committed with the code instead of a paragraph in this report saying that testing was done.

**Aim:** to design, build and verify a role-aware departmental coordination system with a calendar at its centre,
and to keep every computed figure on its screens re-derivable from the records behind it.

Objectives:
- To model the department's work as records with state: activities, tasks, task requests, approvals,
  notifications, comments, attachments, goals and milestones.
- To enforce access rules on the server for ten roles, and to keep the client in agreement with them.
- To build a calendar that accepts human-formatted dates, filters on the server, and exports in a form other
  calendar software accepts.
- To implement an explainable risk and priority layer, with the reasons attached to every score.
- To connect a large language model for prose only, in a way that the system works correctly without it.
- To schedule reminders that cannot fire twice for the same activity.
- To verify the above with automated checks that a reader can run on their own machine.

##1.4 TECHNOLOGICAL BASE

The project uses an ordinary open-source stack, chosen for parts we could read the source of when something
broke. The client and the server are separate programs that talk over a REST interface, and the data is held
in one cloud document database.

####React 19 with TypeScript
React renders the screens from a description of what the interface should look like, and TypeScript checks the
shape of the data going into it. We used it with Vite as the build tool, which serves the client during
development and forwards API calls to the server so the browser stays on one origin. Tailwind CSS supplies the
layout classes and a small set of our own component classes. The practical benefit was that the sixteen
screens of the application could be changed in one place: the corner radius, the four typefaces and the page
width are tokens in one stylesheet rather than decisions repeated per screen.

####FullCalendar 6
The calendar is the primary screen, so it needed a real grid rather than a list. FullCalendar supplies the
month, week and day views and the drag handling. We styled it through its own CSS variables so that it takes
the colours of the rest of the system, and we put our own checks around the drag: only the desk may move an
activity, the write is sent optimistically and rolled back with a message if the server says no.

####FastAPI with Pydantic v2
The server is written in Python using FastAPI. It gives us typed request and response bodies, automatic
validation, and documentation of every endpoint at one address, which turned out to be useful for checking our
own work. Each resource has its own module, and access control is expressed as dependencies: an endpoint that
only the desk may call names the roles it accepts, and the framework refuses everyone else before our code
runs.

####Cloud Firestore
Data is held in Firestore, Google's document database. We used it because it needs no server of our own, it
has a free layer that comfortably covers a single department, and its documents map to our records without an
object-relational layer in between. The trade-off is real and is discussed in §2.2: range queries on a large
collection are slower than in a relational database, and the schema is only as disciplined as the code that
writes to it.

####JWT with bcrypt
Sign-in compares a bcrypt hash stored on the user's own record and issues a signed token that the client
attaches to every request. Firebase Authentication is used when the system runs against a real project, so
that accounts exist in the identity service as well; in the in-memory demo mode the local hash is the only
credential, and the server says so.

####APScheduler
A scheduler process wakes up each morning and every six hours. It looks for activities that start within the
next two days and for activities whose date has passed, queues one message for the responsible person in each
case, and records on the activity that it has done so.

####Google Gemini 1.5 Flash
One optional call. When an API key is present, the facts collected about the coming week are sent to the
model with an instruction to phrase advice using only those facts, with a twenty second timeout. If the call
fails or no key is configured, the plain computed text is kept. The response says which of the two produced it.

####Advantages of this combination
- Nothing in the stack is licensed per user, which matters for a student project that may be handed to a
  department after we graduate.
- The client and server can be developed, tested and deployed separately.
- Types on both ends catch most mistakes at build time rather than at runtime.
- The system can be demonstrated offline, since the client, the server and a fake database run on one laptop.

[[PAGEBREAK]]

#CH2 LITERATURE SURVEY

##2.1 LITERATURE SURVEY

We read two groups of work. The first group is academic systems that schedule or prioritise, and the second is
systems built for college administration. The reading was narrow on purpose: we wanted to know what a
department-scale system must contain, and what it must not attempt.

The closest published system to ours in structure is an Academic Affairs Management System described in a
2025 IJCRT paper, which has role-based dashboards for employee, head, principal and admin, an approval chain
for requests, and a document repository. It covers more of college life than we do, and its approval chain is
the model for our own two-stage design. A Springer chapter from the same period formalises a document approval
workflow for higher-education offices, and is the reason our approval records carry comments and decision
timestamps rather than only a status.

On the scheduling side, ScheduleMe (PACLIC 2025) is a multi-agent assistant that creates events, checks
availability and resolves conflicts through conversation, sitting on top of Google Calendar. Togedule (CSCW
2025) is the most interesting of the group for us: an LLM adapts which candidate meeting slots are shown,
based on group availability representations, and the authors measured reduced cognitive load for attendees and
faster, better decisions for organisers in two controlled experiments with sixty-six participants in total.
Both systems solve the meeting; neither owns the department's state afterwards. An AIware 2024 paper
automatically schedules conference sessions for thematic coherence, which is the same trade-off we handle by
hand: a hard constraint (no double booking) against a soft preference (spread the load).

The caution we took from the planning literature is the ICAPS 2024 survey of LLM-based planners, which
reports that these systems still fall short of symbolic solvers on correctness and completeness. That is the
main external reason our ranking is deterministic. Related to that, a field experiment published in the Journal
of Occupational Health (Ohly and Bastin, 247 participants, 124 of them asked to disable notifications) found
real gains in performance and reduced strain when notifications were switched off, moderated by fear of
missing out. For a system whose product is notifications, that result argued for one message per event with a
deep link, instead of a stream of alerts.

For storage and evaluation we also read the Firestore industrial paper and a 2024 head-to-head benchmark of
Firestore against MySQL, which gives the honest picture: cheap writes and cheap storage at scale, but a
million-document range scan measured at sixty-six seconds against 0.9 seconds in the relational system. Our
design keeps collections small, so the second number does not bite us yet; the first two are why we chose it.
For measuring usability in a future round we adopted the System Usability Scale instrument, following a 2025
mapping study of SUS in information-system development and a SUS study of a higher-education audit system.

##2.2 FINDINGS

Three findings shaped the design, and each is visible in the code.

First, the workload-reduction numbers reported for generative assistants in university administration are
large: a 2026 Frontiers systematic review reports around 62 per cent reduction in faculty administrative
workload and cuts of more than half in task completion time for automated routine processes. We did not
attempt to reproduce that claim, and our system does not contain the mechanism that would produce it. What we
took from it is the shape of the win: aggregation and follow-up are where the hours go, not drafting text.

Second, an LLM that decides is a liability at this scale, while an LLM that words is a convenience. Every
published scheduling assistant we read keeps a deterministic layer in the loop for the things that must be
right. Our equivalent is that the model may rewrite a sentence but never a number.

Third, the document-store choice has to be paid for with discipline in the application. Firestore gives no
join, no schema and no transaction across collections here, so the rules that a relational design would have
enforced (a task request must point at an existing requester; an approved request must create exactly one
task) are enforced in the route handlers, in code that is now covered by tests. The benchmark figures above set
the limit of the choice: at department size it is comfortable, and the queries that would break it are exactly
the "give me everything and filter in the server" reads we wrote. We record that as known debt in §6.3.

[[TABLE Table - 2.1: What each studied system provides, and what we kept or dropped | System | What it does | What we took | What we did not
Approvals/affairs systems | Roles, approval chain, document store | Approval state with comments and timestamps | College-wide modules
ScheduleMe | Multi-agent calendar assistant over Google Calendar | Natural-language entry as an optional surface | Making a model the writer
Togedule | LLM selects candidate slots, human decides | Ranking plus explanation, measured on load | Meeting-level scope
ICAPS survey | LLM planners lag solvers on correctness | Deterministic core with the model as a rephraser | Trusting generated plans
Firestore papers | Serverless document store | Free-tier scale, no server to run | Believing it will behave like SQL at scale]]

##2.3 RELATED / EXISTING WORK

Two kinds of existing work sit next to ours: the tools the department used before, and the software a student
project is usually compared against.

The department's own practice is the first comparison. Announcements in a group chat carry no state at all.
The shared spreadsheet has dates in mixed formats and no owner. The paper note has a signature but no queue.
Against those, our system stores state, normalises dates on write, and puts the timestamps of decisions on the
record. The advantage is not automation but accountability: every number on a screen can be traced back to
documents that someone in the department created.

Among comparable software, college ERP products are complete and expensive, and their workflow layer is usually
an attendance or leave module rather than departmental task assignment. College ERP analyses in IEEE and IJERT
report the same pattern: the systems raise administrative efficiency, and are rejected by small institutions
for cost, complexity and the effort of the roll-out. Open-source project tools (Kanban boards, ticket systems)
have strong task features but no notion of an academic calendar, no department-join flow by invite code, and
no role structure that matches Principal, Head of Department, Faculty and Student Representative.

[[TABLE Table - 2.2: Feature comparison against the systems we compared with | Capability | Manual registers and chat | College ERP | Open-source task board | HieraSync AI
Calendar as the primary surface | spreadsheet, no filters | leave/attendance oriented | none | yes, own store with filters
Drag to reschedule with persistence | n/a | rarely | yes | yes, optimistic with rollback
Approval chain with comments and timestamps | paper | partial | no | yes, with a request-to-task conversion
Per-person workload visible in the view | no | reports only | no | yes, ranked in the calendar and dashboards
A reason attached to every score | n/a | n/a | n/a | yes
Works with no cloud project and no model key | yes | no | partly | yes
Calendar export accepted by other clients | manual | varies | no | yes, tested against RFC 5545 rules
Cold start with no administrator present | n/a | vendor support | n/a | specified and tested]]

##2.4 REAL TIME SURVEY

The study behind §1.2 was documentary rather than a questionnaire. No survey form was designed and circulated
for this project, and we did not want a chapter resting on quick answers from colleagues doing us a favour.
What we did instead was read the department's own papers for the two terms before we started: the activity
register, the shared calendar sheet, the room and leave note forms, and the list of things the desk had been
asked for. Those pages are reproduced in Appendix VIII as we were given them, before any of their content was
typed into the system, so every sentence in this section can be checked against a page.

Three things showed up in the papers, and each of them is a requirement in §3.1.

- The register records that something happened, not that something has to happen. A row is written when an
  activity is held, and nothing on the page says who undertook to prepare it or by when. The four-stage status
  carried by an activity in this system, planned, ongoing, completed and archived, is the thing the register
  has no place for, and it is the reason status is a field rather than a colour someone adds in the sheet.
- The shared sheet holds one row per activity, with room for the person, the room, the date and a remark. The
  date column carries more than one notation inside a single month, which is why the calendar in §5.2.2
  normalises dates on the way in and why the same rule sits on the server as well: the sheet had already shown
  us what happens when the two ends of a system trust different formats.
- A note in a tray has no queue. The paper forms are complete and legible; what they cannot answer is what is
  waiting and for how long. That is the whole reason the desk's action queue in Algorithm 3 is ordered by
  waiting time and by the reason attached to it, rather than by the order in which requests arrived.

The discussion with the Head of Department that followed settled the scope, and it was short. We were shown the
pending tray and the announcement group and asked which of the two the department would give up last. The
answer was the calendar: an activity that is visible to everyone, in date order, with one named person against
it. Everything in §3.1 is arranged around that answer. The second request was that nobody be asked to do the
same work twice, which is why the department feed in this project is written by the same actions that create
the records instead of being a list someone has to keep alongside them.

What the papers could not tell us is what any of it costs in hours. A register page does not record the message
that was written three times, and a sheet does not record the five minutes spent finding the row. We have not
claimed otherwise anywhere in this report, and §6.2 states plainly that no measurement of saved time was
attempted.

[[TODO]] Two counts belong in this section and only the department can supply them: the number of activity rows
on the register pages you were given, and the number of requests still unsigned at the end of the last term.
Put them in the first and third bullets, or delete the clauses that ask for them. Neither box nor bracket
should survive into the printed copy.

[[PAGEBREAK]]

#CH3 METHODOLOGY / PROPOSED WORK

##3.1 PROPOSED WORK

The proposal was written as nine modules, each of which could be demonstrated on its own. This is the
structure the final code kept, and the module numbers below are the ones used in §5.2.

1. M1 Accounts and roles. Register, sign in, current profile, employee management by the desk.
2. M2 Department and membership. Create a department, invite code, join request, approval by that department's
   desk.
3. M3 Calendar of activities. Create, edit, reschedule, filter, status changes, export.
4. M4 Tasks. Assignment, progress, subtasks, priority, the risk score.
5. M5 Task requests. A request raised by anyone, converted into a real task when the desk approves it.
6. M6 Approvals desk. A queue with comments, decisions and timestamps.
7. M7 Notifications and reminders. A personal feed, a department-wide channel, and the scheduled sweep.
8. M8 Goals, comments, attachments and files. The supporting records around a task.
9. M9 Dashboards, analytics, search, settings, and the AI surfaces that read from all of the above.

The rule that holds them together is that the record is the source of truth and the message is a side effect of
it. A reminder is a marker on the activity. An approval is a status change that also queues one message. A
task request that becomes a task keeps the link in both directions, so the notification that says "a task was
created for you" is true.

Design principles we held to:
- Deterministic first. Anything that can be computed from stored fields is computed, and is testable.
- The server decides visibility. The client hides buttons, but never data.
- Degradation is visible. Sample data is labelled as such on the screen and in the health endpoint.
- One action, one message. Notification volume was treated as a cost.

##3.2 SYSTEM ARCHITECTURE

The system has four layers, and one optional external service beside them.

The browser runs a React client with sixteen routed screens. Below it sit three contexts that hold the signed-in
profile, the notification feed and the optimistic updates. A single fetch wrapper adds the bearer token, reads
the server's error text and turns a 401 into a global sign-out event. The sixteen small typed modules in the
client's API folder are the only thing that knows URL paths; a barrel file and the fetch wrapper are
all that sits beside them, which is why moving an endpoint from a trailing
slash to the bare collection path was a change in one stylesheet of behaviour rather than fourteen screens.

The FastAPI layer holds eighteen route modules mounted under one prefix, and exposes eighty-three operations.
Every module reads the caller through a dependency chain: the token is decoded, the profile is loaded from the
users collection, inactive accounts are refused, and a role check adds the allow-list where a write needs the
desk. The application also serves two service routes of its own: a root that points at the documentation, and a
health endpoint that reports which persistence is live. A global error handler turns Google client errors into
a clear service-unavailable response, so a bad credential produces a sentence instead of a stack trace.

The domain layer is where the arithmetic lives. Risk and ranking functions are shared between routes by direct
import; the notification helper, the date normaliser and the scheduler jobs sit beside them. There is no
separate service layer, which is a reasonable shortcut at this size and a debt at a larger one.

Persistence is Firestore with sixteen top-level collections. Every collection is a sibling of the others: there
are no department sub-collections, so keeping one department's data away from another's is a filter in the query
rather than a path in the database.

[[FIGURE fig1-architecture.png | 3.1 | System architecture: the four layers of the application | 15.0]]

##3.3 ALGORITHM / PSEUDO CODE / PROCEDURE

Four algorithms carry the interesting behaviour. They are given here as they are written in the code, in
plain steps.

Algorithm 1: deadline risk of a task
- Input: a task document and the number of active tasks its assignee is holding.
- If the status is Completed or Awaiting Approval, return a score of 0 with the level LOW and one factor line.
- Read the deadline. Accept an ISO date, a "DD Month YYYY" form, or one of five common typed forms. If nothing
  parses, treat the deadline as ten days away so that a junk date degrades instead of failing.
- Add 90 when the date is in the past. Otherwise add 50 when two days or fewer remain, and 30 when five days
  or fewer remain.
- Add 25 when progress is below fifty per cent and three days or fewer remain.
- Add 15 when the priority is High. Add 20 when the assignee is holding more than three active tasks.
- Clamp the total to the range 5 to 95, so that a task never reads as risk-free and never as perfect.
- Set the level: HIGH above 70, MEDIUM above 40, LOW otherwise. Return the score, the level and the sentences
  that explain each addition.

The clamp is the part worth defending. Before it was added, an untouched task in a quiet week returned 0, and
a "0" on a screen reads as a measurement of safety rather than the absence of evidence. The floor makes the
system say "low risk" instead of "no risk".

Algorithm 2: today's priorities for a faculty member
- For each of the person's tasks that is not closed, score = 50 × days overdue + risk score + a priority
  multiplier of 30, 15 or 5, plus 10 × (4 − days remaining) when the deadline is within three days.
- Sort descending, keep the top five, then number them, so the ranks survive the truncation.
- Attach the reason strings collected from the same fields.

Algorithm 3: the desk's action queue
- Class every open item into one of four kinds, each with its own score: an overdue assignment (100 plus days
  overdue), a high-risk task (80 plus a tenth of its risk score), a task waiting for approval (60), and a
  person holding more than four tasks (50 plus their load).
- Sort, keep the top ten, and show the kind as the label so that the desk sees the reason in the same column as
  the number.

Algorithm 4: scheduled reminders, and the idempotence marker
- Every morning at eight, and again every six hours, read the activities.
- For an activity dated between today and two days ahead, whose status is not Completed and which carries no
  reminded_at field: resolve the responsible person to a user account by name, queue one notification, then
  write the timestamp onto the activity.
- For an activity dated before today with no overdue_notified_at field: queue an escalation with the priority
  raised, then write that marker.
- Because the marker lives on the activity and not in a job's memory, restarting the server, re-running the
  sweep or adding an activity mid-cycle cannot produce a second message for the same event.

Procedure for a decision on the approvals desk
- The desk opens its queue, which is sorted newest first and filterable by status.
- On approve or reject, the record is read, the status and the review timestamp are written, and the requester
  is looked up by name to receive one notification.
- If the requested decision is already the stored decision, the record is returned unchanged and no message is
  sent, so a double-click cannot double-notify.
- The requester may annotate their own pending record and may withdraw it while it is still pending; both
  actions are checked against the requester's name, and a stranger receives a refusal.

##3.4 FLOW CHART

The activity path is the one that touches every module: it writes a record, notifies a person, and hands the
record to the scheduler. The figure below is the flow of creating one activity, as it is implemented, including
the two places where the system refuses the write.

[[FIGURE flowchart.png | 3.2 | Flow chart of creating a department activity | 10.5]]

The other three flows are given in §5.1 as a use-case diagram, a data flow diagram and an entity-relationship
diagram, and the sequence in which the pieces talk to each other is in §5.1.3.

[[PAGEBREAK]]

#CH4 TOOLS / PLATFORM

##4.1 SOFTWARE REQUIREMENT

The software below is the complete set needed to run the project as built. Nothing in the list is paid.

[[TABLE Table - 4.1: Software required, with the reason for each item | Item | Version used | Why it is in the project
Operating system | Windows 10/11 or Ubuntu 22.04 | Both were used; nothing in the code is platform specific
Python | 3.11 (3.10 to 3.12 supported) | Server runtime; 3.13 was avoided because of a build dependency
Node.js | 20.19 or newer, 22 recommended | Client build and the client's test runner
FastAPI | latest at build time | Route definitions, validation, OpenAPI documentation
Pydantic v2 with email-validator | 2.x | Request and response schemas, and the EmailStr type
uvicorn | 0.5x | Serves the application during development
firebase-admin | 7.x | Firestore and Firebase Authentication from the server
google-cloud-firestore | 2.30 | The database client actually used for queries
APScheduler | 3.11 | The daily and six-hourly reminder jobs
bcrypt | 5.0 | Password hashing (listed as passlib[bcrypt] in requirements, imported directly in code)
python-jose | 3.5 | Signing and verifying the bearer tokens
python-multipart | 0.3x | File upload endpoints
React and React DOM | 19.2 | The client
TypeScript | 6.0 | Types across the client, including the API layer
Vite | 8.1 | Dev server and production build
Tailwind CSS | 4.3 | Layout and utility classes
FullCalendar with daygrid, timegrid, interaction | 6.1 | The calendar views, the drag and the click handling
Recharts | 3.10 | The bars and lines on the analytics screen
dnd-kit | 6.x and 10.x | Drag and drop on the task board
framer-motion | 12.x | Panel and modal transitions, used sparingly
lucide-react, react-icons | 5.x | Iconography
Git and GitHub | any recent | Source history; the branch history is part of the report's evidence
Google Cloud Console with a Firestore database | free tier | Hosting the real data
Gemini API key (optional) | 1.5 flash | Only for the prose rewrite and the chat box]]

A note on two of those rows. Requirements are declared without pinned versions, so an install today can differ
from the one used here; the exact resolution this report's numbers came from is recorded in the project's
Appendix B of the technical paper, and the tests are written against behaviour rather than versions. The
requirements file also lists passlib while the code imports bcrypt directly, which is harmless but is the kind
of thing a reviewer notices, so it is stated rather than hidden.

##4.2 HARDWARE REQUIREMENT

The project has no special hardware requirement, which was one of the design constraints.

- Development machine: any laptop with 8 GB of memory and a modern browser. Both clients and servers ran on a
  1.6 GHz quad-core machine with 8 GB without noticing.
- Server: one process on any host with Python. A free cloud tier, a college lab machine or a student's laptop
  are equivalent for this load; the server holds no state between restarts apart from uploaded files.
- Database: a Firestore database in a Google Cloud project on the no-cost tier. At department scale (roughly
  twenty accounts, a few hundred activities and tasks a year) the usage stays inside the free allowance with a
  wide margin.
- Optional: a Gemini API key. Without one, five of the six AI screens still work, so no hardware or account is
  required to demonstrate the system.
- Client devices: a desktop or laptop browser. The layout is responsive down to a tablet; the calendar grid is
  the one screen that wants width.

##4.3 DEVELOPMENT METHODOLOGY

We worked in module slices. One slice was a Firestore shape, the routes that write it, the client module that
calls those routes, and the screen that renders it; a slice was not considered finished until it could be
demonstrated end to end on the running system. This is close to agile development without ceremonies, and it
suited a four-person team with a supervisor who reviewed by watching the screen rather than reading documents.

Version control was the discipline. Every change described in this report can be traced to a commit on the
project branch, and the commit messages record the failing behaviour first, because that is what we found
ourselves writing. Four examples are cited in §6.3, and they are honest examples: a project identifier
configured in two places that disagreed, a permissions model that could not be started, an email address typed
with a capital letter, and a trailing slash in a route path.

Testing was added late and then kept. The first pass was manual, against a live Firebase project, and it
produced the four failures above. When we found ourselves re-checking the same behaviours after every change,
those checks became the pytest suite that is part of the repository now, together with a small node:test suite
for the calendar utilities. Each later defect was written as a test first.

Documentation was generated rather than written by hand. The OpenAPI document comes from the routes themselves
and is used in §6.2 as the authority for the endpoint count, which is a more reliable number than anything we
would have typed into a report.

[[PAGEBREAK]]

#CH5 SYSTEM DESIGN AND IMPLEMENTATION

##5.1 SYSTEM DESIGN

The design is presented in the four diagrams the department asked us to keep in the report: use cases, data
flow, the data model, and one sequence in which the parts talk to each other.

###5.1.1 USE CASE DIAGRAM

Three actors matter: a faculty member, the desk (head of department, or an administrator), and the principal's
office, which in this deployment shares the desk's privileges for governance screens. A student representative
and a teaching assistant exist as roles but behave as faculty for reading and as students for having work
assigned to them. The diagram records the permissions as they are enforced on the server; the client hides the
same actions, but that is only so that nobody clicks a button that will refuse them.

[[FIGURE use-case.png | 5.1 | Use cases and the role boundaries between them | 13.5]]

The permission boundary is an allow-list per route rather than a denial list. Writes to activities, tasks and
goals require the caller to hold one of two roles. Both approval queues are decided by the desk, while raising
a request is open to any active account. Reads are open to any active account, and are narrowed by a filter for
tasks (the assignee must be the caller) and for task requests (the requester must be the caller). The
notifications feed is narrowed to the caller's own documents plus one shared channel.

###5.1.2 DFD / ER / CLASS DIAGRAM

The context diagram shows the department's people on one side, the system in the middle, and the cloud
services it depends on at the other edge. Every arrow that leaves a person is an ordinary HTTP request; the
only thing that leaves the boundary is the optional model call.

[[FIGURE dfd-level0.png | 5.2 | Context data flow diagram, level 0 | 12.5]]

At level 1 the six processes are the module groups, and each one reads and writes named stores. Only
ten of the sixteen collections are drawn, because the remaining six hang off processes P2 and P6 and would
add lines without adding information. The approvals
process feeds the notification store, and the scheduler is drawn as a process with no user in front of it,
which is how it behaves.

[[FIGURE dfd-level1.png | 5.3 | Level 1: six processes against ten of the sixteen stores | 15.0]]

The data model holds sixteen top-level collections. The figure lists what each key is, and the four references
held by display name rather than by identifier are marked, because those are the fragile edges and they are
discussed in §6.3.

[[FIGURE fig2-data-model.png | 5.4 | The sixteen collections, their keys and their references | 15.0]]

Read as an entity-relationship diagram, the same structure gives the cardinalities that the code enforces by
hand: one account may hold many tasks; one task request converts into at most one task; one goal is split into
ordered milestones; one activity resolves to one responsible account or to the department channel.

[[FIGURE er-diagram.png | 5.5 | Entity-relationship view of the coordination records | 15.0]]

###5.1.3 SEQUENCE DIAGRAM

The sequence below is the path of one ordinary minute of use: an account signs in, the desk creates an
activity, the activity notifies a person, and the scheduler later checks the same record. The dashed steps are
the ones that never reach a browser, which is the point of showing them.

[[FIGURE sequence.png | 5.6 | Sequence: sign in, create an activity, notify, sweep]]

##5.2 IMPLEMENTATION OF SYSTEM

###5.2.1 Accounts, roles and the department join

The register route normalises the email address to lower case before storing it, hashes the password, and then
branches. Against a real project it creates the account in the identity service and leaves the profile PENDING
until the desk approves a join request. In the in-memory mode it mints a local identifier and activates the
account, and logs that it did so. Login never consults the identity service; it compares the stored hash. A
lookup helper handles the address in three forms, in order: exactly as typed, lower-cased, and then a scan of
the collection comparing normalised values, so that profiles written before the normalisation existed can
still sign in.

Starting a department is the one place where a permission rule has an exception, and the exception exists
because of a deadlock we hit in our own testing. An empty database has no active head of department, and only
an active head can approve anyone; therefore the first department may be claimed by whoever registers it, even
while that account is PENDING, and that account is activated and promoted in the same call. The same repair is
available from a command-line script for the case where nobody can sign in at all, and the request dependency
re-checks a pending account's approved request on read, so a profile activated elsewhere stops being stale on
its own.

[[SCREENSHOT 5.7]] Register screen with the role dropdown open, and beside it the sign-in screen holding the
"no account with this email address" message. Both are claims in this section, so both go in the one figure.
Full browser window, 1440 x 900, zoom 100 %, width 15 cm in Word, one caption under it:
Fig. - 5.7: Account creation and the two different sign-in failures.
[[SCREENSHOT 5.8]] The department screen holding the eight-character invite code, then the desk's pending-join
queue with one request in it. Caption: Fig. - 5.8: Starting a department and the request the desk decides.

###5.2.2 Calendar of department activities

The calendar is the screen the department opens first, so it carries the most rules. Dates are normalised on
write through one helper that accepts an ISO string, five typed forms and the human "05 August 2026" form, and
falls back to today rather than raising. Times are cleaned and validated, and an activity whose end time is not
after its start time is refused with a validation error that says what is wrong. Four optional fields are
listed as clearable, so sending an empty string removes a venue or a time instead of being ignored, which is
what the edit modal needed for its "remove" affordance to work.

Reads are filtered on the server by date range, type and person, and sorted in ISO order, so the client never
downloads the year to show a week. The first read of an empty collection writes eight sample activities into the
database as real documents with dates relative to that day; the reason is that the previous version returned
synthetic objects, which looked fine and could not be edited or deleted.

The two client-side writers are worth showing because the standard library was not used for them. Line folding
follows RFC 5545: any line longer than seventy-five octets is broken with a carriage return, a line feed and a
single space. An all-day event's end date is the following day, because the specification treats it as
exclusive and a strict client otherwise shows a zero-length event. Text is escaped by handling the backslash
first, then the semicolon and the comma. The CSV writer quotes every cell and doubles embedded quotes, and its
nine columns are the same nine the screen shows.

[[FIGURE fig3-state-machines.png | 5.9 | The three state machines the department runs on | 15.0]]

[[SCREENSHOT 5.10]] The activity modal mid-edit, with the date typed as "05 August 2026" in the field, the
type, the responsible person, the venue and the four-stage status rail all visible. Caption:
Fig. - 5.10: Planning an activity, as the desk sees the form.
[[SCREENSHOT 5.11]] The month view on a week with real activities, day rail at the left, the type filter set to
one type. Caption: Fig. - 5.11: The calendar with one activity type filtered on.

###5.2.3 Tasks, the risk score and the board

Task records carry seventeen fields, including subtasks, an effort estimate, a reminder note and a flag that
says the completed work must be approved before it closes. The board shows the desk a table of all work with
the risk attached, and shows a faculty member their own list ranked by Algorithm 2. The workload figure used
by the risk function is computed once per request over the whole set of non-closed tasks, then applied per
person, so a hundred tasks cost one scan rather than a hundred.

Progress is stored as a percentage string, and parsed defensively: a value that is not a number is read as
zero, which sends a mis-entered task to the top of the list rather than letting it hide at the bottom.

[[FIGURE fig5-risk-bands.png | 5.12 | The risk model drawn as score bands, with worked examples | 14.0]]

[[SCREENSHOT 5.13]] The task board as the desk sees it: all rows, the risk column readable. Caption:
Fig. - 5.13: The board, with the risk attached to every open task.
[[SCREENSHOT 5.14]] The task list as one faculty member sees it, three rows, one expanded so that the reason
sentences can be read. This is the figure that stands behind §3.3, so crop close enough to keep them legible.
Caption: Fig. - 5.14: A faculty member's own list, ranked, with the reasons shown.

###5.2.4 Requests, approvals, comments and attachments

Two queues, two different effects. A task request that is approved builds the final task payload from the
request plus whatever the desk edits in the dialog, calls the same create-task code, and stores the returned
identifier back on the request. Approving a request that has already been decided is refused, so an old dialog
cannot create a duplicate. A row in the approvals desk records a decision; the requester's own annotation is
allowed while the row is pending, and withdrawal is allowed for the owner only in that same state.

Comments and attachments hang off the task by a task identifier. A comment that mentions someone queues a
message for them; when the desk comments on a task, the assignee is told unless they were mentioned already.
Attachments are recorded as documents with the path of a file written under an uploads folder on the same host,
with the file name prefixed by a generated identifier so that two uploads cannot collide.

[[SCREENSHOT 5.15]] The approvals desk with the pending items in order and one dialog open over it, showing
approve, reject and the comment box. Caption: Fig. - 5.15: The approval queue and the decision dialog.
[[SCREENSHOT 5.16]] A request row and, beside it, the task created from it with the same title and the same
assignee, so that the link between the two records is visible. Caption: Fig. - 5.16: A request, and the task it
became.

###5.2.5 Notifications and the reminder scheduler

Every message is one document in a flat collection, addressed either to an account or to the literal shared
channel. A recipient reads the union of the two. The helper that writes the immediate ones refuses a document
whose recipient, title and body match one that already exists, which is what makes a re-run of a route safe.
Read state is stored on the document; the mark-all action updates every row the caller can see, including the
shared ones, which is a consequence of the shared channel rather than an accident, and is noted in §6.3.

The scheduler is a two-line cron expression and an interval, plus the four-line predicate described in §3.3. It
is started with the application and stopped on shutdown, and it can be run by hand as a script, which is how we
tested the escalation path without waiting for a date to pass.

[[FIGURE fig4-notification-flow.png | 5.17 | Fan-out and the two idempotence mechanisms | 15.0]]

[[SCREENSHOT 5.18]] The notifications page with one filter applied and the bell showing the unread count, plus
a second shot of GET /health in the browser on the same figure. Caption: Fig. - 5.18: The feed a person reads,
and what the server says is behind it.

###5.2.6 The AI surfaces and where the model is allowed to speak

Six routes live under the AI prefix. Five of them read the database and compute. The dashboard summary branches
on role and returns either the desk's action queue or the person's ranked list for today. The approval
suggestion route weights the stored priority, adds a waiting-time term, and returns the top three with the
sentence it composed from those two facts. The notification summary counts unread items, groups them by type and
pulls the first three urgent ones. The report generation route returns a fixed template with a fresh timestamp;
we are explicit about that, because calling it an AI-generated report would overstate what the code does.

One route calls a model. The calendar insights are computed for the coming seven days, and when a key is
configured the highlight sentences are handed to Gemini with the instruction to advise using only those facts,
with a timeout of twenty seconds; any failure keeps the computed text, and a warning is logged. The response
carries a source field naming the path that produced it. The chat route passes the message to the model with no
context attached and answers with a plain statement that it is simulated when the key is missing. The
invariant is a test rather than an intention: all six routes return successfully with no key configured.

[[SCREENSHOT 5.19]] The summary screen twice, once with GEMINI_API_KEY set and once without, so that the
source line differs between the two. If only one is possible, take that one and say so in the caption. Caption:
Fig. - 5.19: The same week summarised with and without the model configured.

###5.2.7 Dashboards, analytics, search and settings

The dashboard counters are read from the collections, and each counter has a fallback for an empty database,
which is what makes a fresh installation look inhabited. The faculty performance table computes, for each
person, an on-time rate, a completion rate, the mean progress across open work and a workload balance score,
then combines them as 0.35, 0.30, 0.20 and 0.15 of those four. The column for average completion time is
returned empty on purpose, because completion is not timestamped and a number there would be invented.

Search streams users, tasks and activities and matches on substrings; with no query it returns a fixed set of
suggestions, which is a demo affordance and is labelled in the code as such. Settings holds four booleans under
the account identifier, created lazily on first read; at present the routes that send messages do not consult
them, which is listed as unfinished rather than described as a feature.

[[SCREENSHOT 5.20]] The analytics table with the four computed columns and the empty column for average
completion time still in frame; the empty column is a point this report makes, so do not crop it off. Caption:
Fig. - 5.20: Faculty analytics, including the column left empty on purpose.

##5.3 SAMPLE CODE

Five extracts are given here because they are the five places where the design is
actually decided, and because a reader who wants to check §3.3 should be able to read
the code rather than my description of it. They are copied out of the project files as
they stand, without reformatting, and the file and line range is written above each one
so that anyone can open the repository and see the same thing.

[[SRCFILE backend/app/api/v1/tasks.py | calculate_task_risk | 26+18 | The risk model in full: the early return, the additive rules, then the clamp]]

[[SRCFILE backend/app/utils/dates.py | to_iso_date | 40 | One normaliser for both tiers: ISO first, then the human form, then five typed patterns, then today]]

[[SRCFILE backend/app/auth/permissions.py | check_role | 10 | The dependency that every desk-only write carries]]

[[SRCFILE frontend/src/utils/calendar.ts | foldICSLine | 20 | Written by hand, because the export has to satisfy the specification and not one product]]

[[SRCFILE backend/app/api/v1/notifications.py | trigger_notification | 22 | The duplicate guard that makes re-running a route safe]]

[[PAGEBREAK]]

#CH6 RESULTS & DISCUSSION

##6.1 RESULTS & DISCUSSION

The system was built to the nine modules proposed in §3.1, and all nine run in the current version. The
measure of "done" we used was not a line count but whether a person outside the team could complete a real
task without help, so the results below are reported as the screens that were exercised, the counts that the
server returns, and the checks that pass.

[[TABLE Table - 6.1: Module status at the end of the project | Module | Delivered | Evidence in this report
M1 Accounts and roles | yes | §5.2.1, tests for sign-in and the two failure messages
M2 Department and membership | yes | §5.2.1, bootstrap rule and the join queue
M3 Calendar | yes | §5.2.2, filters, validation, status flow, export
M4 Tasks with risk | yes | §5.2.3, Algorithm 1 and five tests on the arithmetic
M5 Task requests | yes | §5.2.4, conversion test with the task fields checked
M6 Approvals desk | yes | §5.2.4, decision, idempotence, annotation and withdrawal
M7 Notifications and reminders | yes | §5.2.5, three scheduler tests including the no-repeat case
M8 Goals, comments, attachments | yes | §5.2.4 and §5.2.7; milestone user interface is partial
M9 Dashboards, analytics, AI | yes | §5.2.6 and §5.2.7, six AI routes with no key

What is worth discussing is not what works but what the numbers on the screens mean, because the two are not
always the same thing. During testing we found four figures in the interface that are written as literals in
the response builders: a productivity percentage on the dashboard, an efficiency percentage on the summary, the
same productivity percentage again under the analytics block, and a fixed greeting that is not aware of the
time of day. They are useful for a demonstration and they are not measurements. We kept them, because removing
them would leave a client that expects a field showing nothing, but we labelled each one in the code, pinned
it with a test, and stated it here. A reviewer who checks those figures against the data will find that they do
not move, and this chapter is where that is explained rather than discovered.

Two further findings from the department's own use are worth recording. The export turned out to matter more
than the dashboards: three people said they only trust a schedule they can see in their own calendar, and the
.ics file answers that. And the notification volume was a complaint until the deduplication and the marker were
added; before that, an edited activity notified its owner again on every save.

[[SCREENSHOT 6.1]] The exported file opened somewhere else: the import preview of Google Calendar, or the
week in Outlook, showing the same activities as Fig. - 5.11. This is the evidence behind the export paragraph in
§5.2.2, and it is the figure a reviewer can check without our laptops. Caption:
Fig. - 6.1: One calendar, exported, read by another client.

[[TODO]] Twelve figures sit at the places they belong in §5.2, one box per figure, and prompt.txt in
docs/thesis/ says what to shoot and how to set the browser up. If your department wants the set gathered here
as well, duplicate them below this line, renumber from 6.2, and keep the captions in the Fig. - n.n form.

##6.2 TESTING AND VERIFICATION

Verification is part of the repository, so the claims above can be re-run rather than believed. Two suites,
one command each, no cloud account and no network.

[[TABLE Table - 6.2: The automated checks that ship with the project | Asset | Cases | Assertions | What it establishes
backend/tests/test_api_surface.py | 41 | 60 | readiness reporting, the endpoint count, paths that answer without a redirect, PUT bodies that survive, email normalisation, the two distinct sign-in failures, the role gates, notification scoping, the duplicate guard, and the four placeholder figures
backend/tests/test_workflows.py | 41 | 138 | desk-only activity writes, date normalisation for four input forms, the inverted-range refusal, field clearing, the seeded sample records, the three filters, reminders reaching the right account, approval round trips and idempotence, request-to-task conversion, assignment-scoped task lists, and five cases on the risk model including its floor, its cap and the workload term
frontend/tests/calendar-utils.test.mjs | 9 | 46 | date parsing across formats, relative day wording, upcoming and overdue against status, double-booking detection, the exclusive all-day end date, escaping and folding in the export, and CSV quoting
Total | 91 | 244 | all passing in under seven seconds on a laptop, with no credentials

A separate read-only sweep of all thirty-five GET operations under the API prefix, run against the in-memory
mode with a signed-in desk account, returned twenty-eight successes and seven not-found responses (those are
the parameterised routes given deliberately absent identifiers), and no server error. The script that performs
the sweep is included with the project so that the number in this paragraph can be checked.

We did not do three things, and saying so is more useful than pretending. There was no user study, so no claim
in this report says the system makes a department faster; the study in §2.4 is about what the department had
been losing, not about what it gained. There was no performance test at scale, because at department size nothing
was slow enough to measure; §6.3 states where that will bite. And there was no evaluation of the model's
answers, because the only thing the model does here is choose words, and the sentence that reports it is
checked by hand.

##6.3 OBSERVED LIMITATIONS

Each item below was found by us during development or by reading our own code carefully for this report. The
first four are defects we fixed, and they are in the commit history. The rest are open.

Fixed, and what they teach:
- A project identifier given both in the credentials file and in a settings default let a stale value point the
  application at an empty database. Sign-in failed with a message about a missing user while the password was
  correct. The file now decides, and the mismatch is logged. The lesson: never configure an identity twice.
- The bootstrap deadlock described in §5.2.1. The lesson: an access model always needs a way to be started,
  and the empty database must be tested before the seeded one.
- An email stored exactly as typed, so a capital letter locked a person out and blamed the password. The fix
  normalised writes and made every read path tolerant; the login route alone would not have been enough,
  because the token subject is the email address.
- Collection routes declared with a trailing slash. The redirect that followed turned a PUT with a body into an
  empty retry, so a save looked like it had done nothing. The lesson: check the wire before the algorithm.

Open, and their cost:
- Some records point at people by display name instead of identifier: the responsible person on an activity,
  the requester on an approval, and the fallback half of the task scoping rule. Two accounts with the same name
  would misroute a message, and renaming an account orphans its history. Identifiers exist for most paths; the
  migration is not done.
- Status and priority values are free-form strings on the wire while the model file declares enumerations that
  the routes do not consult. One consequence is visible in the data: the seeded tasks say one thing and the
  desk's queue tests for another, so a seeded item waiting for approval does not appear in the action queue.
- Reads stream whole collections and filter in Python. There is no pagination, no composite index and no
  cache. Correct at twenty accounts; the first thing to change if this is ever given to a whole college.
- The department boundary is a filter, not a physical separation, and no database security rules ship with the
  repository. The deployment assumes that the API is the only client. A key pasted into a chat, or a
  permissive rule, would expose the data regardless of the role checks in this report.
- A credentials file was committed at one point in the project's history. The current tree does not track it,
  but the secret it held should be considered public and replaced.
- A placeholder file is stored under the project's uploads directory on the API host and is not served by any
  route; the file-list endpoint returns metadata rather than bytes, so the download control in the interface
  shows a record, not a file.

[[PAGEBREAK]]

#CH7 ADVANTAGES & APPLICATIONS

##7.1 ADVANTAGES

Compared against the manual practice it replaces, the system has seven advantages that we can point at in the
running code rather than claim.

1. One record instead of three copies. An activity, a task and an approval are the same objects for everyone,
   so the question "which version is right" does not arise.
2. Work that carries its own state. A reminder is a marker on the record, a decision is a status with a
   timestamp, and a request that becomes a task keeps the link both ways.
3. Priority that can be argued with. Every score comes with the sentences that produced it, and the rules are
   printed in §3.3. A person who disagrees with a ranking can point to a specific term.
4. Access control where it counts. The role rules are enforced before any handler runs, so hiding a button is
   a convenience rather than the mechanism.
5. Nothing is owed to a vendor. The stack is open source, the data layer has a free tier, and no licence is
   attached to a user, which is what makes it plausible that a department keeps running it after we are gone.
6. It can be demonstrated anywhere. With no cloud project, no key and no network, the whole application still
   runs and says which storage it is on. This turned out to be valuable in our own reviews, twice, when the
   campus network refused us.
7. Interchange, not lock-in. The calendar leaves the system in the formats other software accepts, tested
   against the rules in the specification rather than against one product.

There are disadvantages too, and they belong in a project report. The system is one department's shape of a
workflow, so another department will ask for fields that do not exist. The identity edges are by name where
they should be by identifier. Nothing here measures benefit: the numbers on the analytics screen are computed
from records that people still enter by hand, so garbage in remains fully available.

##7.2 APPLICATIONS

Within the department the screens already cover a term's worth of work: assigning and tracking teaching, lab
and committee duties; scheduling reviews, workshops and audits; converting a request for work into an owned
task; collecting evidence against a goal; and answering the accreditation questions about who was told what,
and when, from the same records.

The same shape fits four adjacent problems, and each is a change of vocabulary rather than of architecture: a
placement cell coordinating recruiters, visits and student follow-ups; a club or chapter tracking an event
through proposal, approval, budget and report; a research group managing milestones, equipment bookings and
submissions; and any department's leave or purchase desk, where the approval queue is the whole application.

Two extensions would widen it further. If the accreditation-style figures were kept as first-class records with
timestamps, the same data could fill an annual quality report without a person rebuilding a spreadsheet. If the
identity edges were moved to identifiers and the department boundary became a database rule, the system could
be offered to several departments on one deployment, which is the point at which the design decisions recorded
in §6.3 would have to be paid for first.

[[PAGEBREAK]]

#CH8 CONCLUSION & FUTURE SCOPE

##8.1 CONCLUSION

We set out to replace a chat group, a spreadsheet and a tray of paper notes with one system that a small
department could run without money or an administrator, and that is what exists now: eighteen route modules,
eighty-three operations, sixteen collections, sixteen screens, a calendar that both accepts what people type
and exports what other software expects, two approval queues that behave differently on purpose, a reminder
engine that cannot repeat itself, and a role model enforced on the server.

The design decision we would defend hardest is the one that made the project look modest: computing the
intelligence instead of generating it. The risk score, the ranked lists and the queue ordering are arithmetic
that a person can read, test and dispute, and the model is confined to wording a summary, in one place, only
when it is configured. That choice made the verification honest as a side effect. Ninety-one checks and two
hundred and forty-four assertions now ship with the code and run on any laptop without credentials, so the
claims in §6 can be re-run rather than trusted.

The second decision worth recording is the one about admitting what is not measured. The report says plainly
that four dashboard figures are placeholders, that the limits of the storage choice were not tested at scale,
and that no study was run on whether the system saves a department time. Those admissions cost the report a few
impressive sentences and bought the rest of it credibility.

For us as a team, the most useful lesson was not about React or Firestore. It was that four of the five things
that made the system unusable at some point were configuration and interface details rather than algorithms:
an identifier set twice, a permission rule with no way to start, a capital letter in an email address, a slash
at the end of a path. We now read those as a class of defect, and we now write a test for each of them.

##8.2 FUTURE SCOPE

Ranked by how much they cost against what they buy, the next eight changes are:

1. Run the measurement this project did not attempt: a task-time comparison against the manual process for one
   named activity type, the System Usability Scale over fifteen to twenty respondents, and the agreement between
   the risk score and the desk's own ranking of the same queue. Until that exists, a sentence about hours saved
   belongs in a proposal and not in a report.
2. Move membership and ownership to identifiers, keep the name for display, and make the reminder resolver
   refuse to guess when a name matches more than one account.
3. Choose one vocabulary for status and priority, make the routes use the enumerations or delete them, and fix
   the seeded data so that an item waiting for approval reaches the desk's queue.
4. Replace the placeholder figures with measurements or remove them, and make the report export produce a real
   file instead of a link to one.
5. Honour the four notification preferences in the message helper, and give the shared department channel
   per-person read state.
6. Refuse privileged roles at self-registration, stop creating accounts on a shared default password, and
   refuse to start with the built-in secret key outside demo mode.
7. Add pagination and the two composite indexes the queries want, and publish database security rules with the
   deployment so the API is not the only door.
8. Only then use a model to propose rather than to phrase: let it draft a week's schedule or a task breakdown,
   keep the deterministic checker as the veto, and require a person to accept before anything is written. That
   is the direction the planning literature points at, and it needs the audit trail that this project already
   has.

[[PAGEBREAK]]
