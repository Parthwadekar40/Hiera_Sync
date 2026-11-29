"""Everything the builder needs that is not chapter prose.

Edit the values here and re-run build_thesis.py; the change reaches the cover,
the certificate, the declaration, the abstract, the acknowledgement, the list
of publications, the abbreviations, the references and the appendix pages at
once. Do not edit those pages in Word and expect them to survive a rebuild.

Names, roll numbers and the course code are the four things to check against
the department's own list before the report is printed.
"""

STUDENTS = [
    "Mr. Atul Gupta  (CM23019)",
    "Ms. Tanvi Beer  (CM23020)",
    "Mr. Tanish Kesharwani  (CM23021)",
    "Mr. Parth Wadekar  (CM23040)",
]

V = {
    # ---------------------------------------------------------------- identity
    "project_title": "HieraSync AI: Smart Academic Workflow and Event Management System",
    "tagline": "A role-aware departmental workspace for activities, tasks, approvals, notifications, "
               "analytics and assistant features",
    "students_list": STUDENTS,
    "students_inline": "Mr. Atul Gupta (CM23019), Ms. Tanvi Beer (CM23020), Mr. Tanish Kesharwani "
                       "(CM23021) and Mr. Parth Wadekar (CM23040)",
    "students_first_names": ["Atul Gupta", "Tanvi Beer", "Tanish Kesharwani", "Parth Wadekar"],
    "group_no": "11",
    "batch": "2023-2027",
    "guide": "Mrs. Neha Gurnani",
    "coordinator": "Ms. Sweta Bokade",
    "hod": "Dr. Animesh Tayal",
    "principal": "Dr. S. L. Badjate",
    "course": "“PROJECT–I (PROJCM701)”",
    "semester": "VII Semester",
    "session": "SESSION 2026-2027",
    # the line under the institute block on the CERTIFICATE page
    "session_line": "SESSION 2026-2027",
    # the year range under the institute block on the cover
    "year_line": "2026-2027",
    "year": "2026",
    "date_line": "______ / ______ / ________",
    # "Date:   <dots>" on the declaration page; the dots line up with the gaps
    # the approved sample leaves between the two slashes
    "date_dots": "      /      / 2026",
    # names exactly as the certificate sentence reads them, no roll numbers
    "students_and": "Mr. Atul Gupta, Ms. Tanvi Beer, Mr. Tanish Kesharwani and Mr. Parth Wadekar",
    # one line per signature on the declaration page
    "students_signed": ["Mr. Atul Gupta", "Ms. Tanvi Beer", "Mr. Tanish Kesharwani", "Mr. Parth Wadekar"],
    "department_line": "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (AI & ML)",
    "institute_short": "S. B. Jain Institute of Technology, Management & Research, Nagpur",
    "logo_px": "a square PNG of the institute emblem, about 500x500 px, from the letterhead",
    "fulfilment": "Submitted in partial fulfillment of\n“PROJECT–I (PROJCM701)” Course Work of\n"
                  "VII Semester of Bachelor of Technology\nin Computer Science and Engineering "
                  "(Artificial Intelligence and Machine Learning)",
    # one line per extra clause the department wants on the certificate, if any
    "certificate_extra": [],

    # ---- statements copied as they stand on the institute website ----------
    "institute_vision": "Emerge as a leading Institute for developing competent and creative Professionals.",
    "institute_mission": [
        "Providing Quality Infrastructure and experienced faculty for academic excellence.",
        "Inculcating skills, knowledge and opportunities for competency and creativity.",
        "Aligning with Industries for knowledge sharing, research and development.",
    ],
    "department_vision": "Become an excellent center for Emerging Technologies in Computer Science to "
                         "create competent professionals.",
    "department_mission": [
        "Impart quality education in order to enhance employability and ensure quality teaching-learning "
        "process for developing competent professionals with ethics.",
        "Develop advanced technical and professional skills to capture entrepreneurship opportunities in "
        "new era of technologies.",
        "Establish the linkages with industries and academia to understand and fulfil the needs of rapidly "
        "changing industries and for betterment of society.",
    ],
    "peos": [
        "PEO 1: Have an ability to adapt to a rapidly changing environment by having learned and applied "
        "cutting-edge skills in emerging technologies.",
        "PEO 2: Build a strong foundation in the field of artificial intelligence and machine learning to "
        "contribute significantly in the area of innovations and research.",
        "PEO 3: Have strong work ethics, professional attitude, team spirit, leadership, and enterprising "
        "skills to serve industry and society.",
    ],

    # ------------------------------------------------------------ front matter
    "acknowledgement": [
        "We would like to express a deep sense of gratitude to our project guide, Mrs. Neha Gurnani, and to "
        "our project coordinator, Ms. Sweta Bokade, Department of Computer Science and Engineering "
        "(Artificial Intelligence and Machine Learning), for being the steady part of this project. Their "
        "reviews of our weekly logs kept the scope honest: whenever a feature looked clever but was not "
        "something the department needed, they asked us to remove it, and the report is shorter and clearer "
        "for that.",
        "We would like to thank Dr. Animesh Tayal, Head of the Department of Computer Science and Engineering "
        "(Artificial Intelligence and Machine Learning), for the guidance, support and permission that "
        "allowed us to take the department's own workflow as the problem statement instead of inventing one.",
        "We would like to extend our thanks to Dr. S. L. Badjate, Principal of S. B. Jain Institute of "
        "Technology, Management & Research, for the encouragement and for the laboratory time in which the "
        "system was installed and demonstrated to the reviewers.",
        "We are grateful to the Management of the institute for the infrastructure that a project of this "
        "kind quietly depends on: a room with a working network, machines that could be left running, and a "
        "library that gave us access to the papers listed in the references.",
        "We also record the help extended by the faculty members and the non-teaching staff of the "
        "department, who spent their own time entering real activities into the calendar during the testing "
        "weeks and pointed out the shortcomings that a student team would never have found on its own.",
        "Last but not the least, we thank our families, friends and teammates, whose patience during the "
        "last two months of this work is the reason it was finished.",
    ],

    "abstract": [
        "A university department runs a surprising amount of its administrative work on chat and paper. "
        "Activities are announced in a group message, approvals move on printed notes that wait on a desk, "
        "and the workload of a semester lives in a spreadsheet that only one person understands. This "
        "project replaces those three channels with one web application, scoped to a single department rather "
        "than to a whole college so that it can be run at almost no cost.",
        "The system has a React client and a FastAPI server over Cloud Firestore. Eighteen route modules "
        "expose eighty-three operations on sixteen collections. Ten roles decide what every request may do, "
        "and the checks are made on the server rather than only in the interface. The calendar is the centre "
        "of the design: an activity carries a type, a responsible person, a venue, a four-stage status and a "
        "priority; dates typed in human form are normalised to ISO on the client and on the server; and the "
        "view can be exported as .ics or CSV for the faculty member's own calendar. Tasks, task requests, "
        "approvals, comments, attachments, goals with milestones, notifications and personal settings sit "
        "around it.",
        "The intelligent part is arithmetic before it is a model. A deadline-risk score, a ranked list for a "
        "faculty member, an action queue for the desk and an ordering of the pending approvals are computed "
        "from the documents already stored, and each one returns the reasons behind its number. A large "
        "language model is used in one place, to rephrase a weekly calendar summary, and it is called only "
        "when an API key has been configured; without a key the same page still answers. Reminders come from "
        "a scheduler that runs each morning and every six hours, and it writes a marker on the activity "
        "document so that no activity is written about twice.",
        "Two decisions made the project easy to demonstrate and easy to check. An in-memory database double "
        "with the same query surface as Firestore lets the whole application run without a cloud project, and "
        "a readiness endpoint states which storage is live. Verification ships with the code: eighty-two "
        "backend cases and nine client-side cases, two hundred and forty-four assertions, all passing on a "
        "laptop with no network, together with a sweep of every read endpoint that produces no server error. "
        "Measured behaviour is reported where it was measured; the four dashboard figures that are "
        "placeholders are named as placeholders in the report instead of being presented as results.",
    ],
    "keywords": "role based access control, academic workflow automation, document database, heuristic risk "
                "scoring, calendar interoperability, iCalendar, FastAPI, React, Cloud Firestore, large "
                "language model boundary",

    # ------------------------------------------------------------ appendices
    "appendix_titles": [
        ("APPENDIX I", "PLAGIARISM REPORT"),
        ("APPENDIX II", "PUBLISHED / SUBMITTED PAPER"),
        ("APPENDIX III", "PUBLICATION AND CONFERENCE CERTIFICATES"),
        ("APPENDIX IV", "CERTIFICATES OF COMPETITION / COPYRIGHT"),
        ("APPENDIX V", "PPT HANDOUTS"),
        ("APPENDIX VI", "USER MANUAL"),
        ("APPENDIX VII", "CERTIFICATES AND RECEIPTS"),
        ("APPENDIX VIII", "NEEDS-ANALYSIS RECORD FROM THE DEPARTMENT"),
    ],
    "appendix_notes": {
        "APPENDIX I": [
            "The report was checked for similarity before submission. The similarity statement and the pages "
            "marked as matching are attached here in full, exactly as issued, without editing and without "
            "removing the pages that look bad.",
        ],
        "APPENDIX II": [
            "An extended version of this work was prepared for submission. The manuscript, the covering "
            "letter and any acceptance mail are attached in that order. Nothing is claimed here before the "
            "proof exists: if the paper has not been accepted by the date of submission, delete this "
            "appendix and the matching line in the index.",
        ],
        "APPENDIX III": [
            "Copies of the publication and conference certificates connected with this project are attached "
            "in the order listed on the list-of-publication page, one document per side.",
        ],
        "APPENDIX IV": [
            "Certificates of competition participation, and the copyright or patent acknowledgement if one "
            "exists, are pasted here. Every item must match one row of the list in the front matter.",
        ],
        "APPENDIX V": [
            "The review presentation is attached as handouts, six slides to a page, in the order in which it "
            "was presented. Use the file that was actually submitted to the department, not a later edit of "
            "it, because the reviewers mark against the handout they were given.",
        ],
        "APPENDIX VI": [
            "This manual is written as a numbered task list rather than as a tour of the interface. Every "
            "step below was performed on the running system, and where a step reads better as a path than as a "
            "page, the figure in Chapter 5 or Chapter 6 that draws that path is named beside it: a drawing of "
            "the code says the same thing on the day it is read, and a photograph of one afternoon does not.",
        ],
        "APPENDIX VII": [
            "This appendix collects the administrative papers the department asks to see with the report. "
            "Each entry below is one side: paste the scan at the top and write one line under it saying what "
            "it is, who issued it and its date. If a paper does not exist for the team, delete that side "
            "instead of leaving it blank, and remove the matching entry from the list.",
        ],
        "APPENDIX VIII": [
            "The pages §2.4 is based on are reproduced here as the department gave them to us, with the "
            "names of people who are not part of the project blanked out. Nothing in this appendix was "
            "prepared for the report: it is the register, the sheet and the note form as they already were, "
            "which is what makes §2.4 checkable. The one exception is the last sheet, the notes from the "
            "discussion with the Head of Department, written afterwards by us and shown to him for correction.",
        ],
    },
    "appendix_slots": {
        "APPENDIX I": ["Similarity report, first page with the percentage", "Matching-source pages, all of them"],
        "APPENDIX II": ["Manuscript, first page with the venue header", "Covering letter or acceptance mail"],
        "APPENDIX III": ["Publication or conference certificate"],
        "APPENDIX IV": ["Competition or hackathon certificate", "Copyright or patent acknowledgement, if any"],
        "APPENDIX V": ["Handout page 1 (six slides)", "Remaining handout pages"],
        "APPENDIX VII": [
            "Project registration or allotment letter, signed by the guide",
            "Internal review marking sheets (Review-I and Review-II), as issued by the department",
            "No-dues and library clearance certificates",
            "Semester fee receipt of the current semester",
            "Bonafide certificate of the institute",
            "Receipts of anything paid for the project: cloud plan beyond the free tier, printing, "
            "competition entry fee, hardware. Attach the invoice and the payment proof together, one pair "
            "per side.",
            "Participation certificates of industrial visits, workshops or seminars cited anywhere in the "
            "report",
            "Any letter from an organisation permitting the use of its real workflow or data",
        ],
        "APPENDIX VIII": [
            "Register pages for the two terms studied, all of them, in the order of the dates",
            "The shared calendar sheet, printed with the column widths as they were",
            "One blank copy of the room or leave note form, and one filled in",
            "Our notes of the discussion with the Head of Department, dated, with his initials",
        ],
    },

    # the list on the LIST OF PUBLICATION / PARTICIPATION / COPYRIGHT page:
    # Sr. No. | Title | Event / Journal / Diary No. | Date | Remark.
    # Only rows with a paper behind them may survive into the printed copy.
    "publications": [
        ["1", "HieraSync AI: Smart Academic Workflow and Event Management System "
              "(extended manuscript of this report)",
         "No venue confirmed; target is an open-access conference on educational technology",
         "\u2014", "In preparation, Appx. II"],
        ["2", "Smart India Hackathon, institution round",
         "Unstop / institute innovation cell", "\u2014", "Attach the entry mail, Appx. IV"],
    ],

    # which appendix holds the user manual, so the builder writes it as a manual
    "manual_appendix": "APPENDIX VI",

    # --------------------------------------------------------------------------
    # The user manual, in the order the approved sample uses: numbered topics, a
    # paragraph or a bullet list under each, and a screenshot box where the screen
    # has to be shown. Each entry is (heading, [(kind, payload), ...]) where kind
    # is "p" paragraph, "b" bullets, "s" sub-heading, and "x" the see-the-main-report
    # line that points at the figure in Chapter 5 or Chapter 6 instead of a screenshot.
    # "t" (an empty box for a pasted screenshot) is still supported by the builder but
    # is used nowhere: a manual that asks the reader for a picture is not a manual.
    # --------------------------------------------------------------------------
    "user_manual": [
        ("1. Overview", [
            ("p", "HieraSync AI is a web application that helps a department plan its activities, assign the "
                  "work those activities need, move the approvals that hang over both, and see the state of "
                  "it all on one screen. It runs in a browser on a laptop or a phone, and nothing has to be "
                  "installed. The pages a person sees depend on the role on their account, and the server "
                  "applies the same rule again before it answers."),
            ("p", "For a demonstration the internal address is enough; for use the department should be given "
                  "the hosted HTTPS URL."),
            ("x", "The path a sign-in takes, and the two different failures it can answer with, are drawn in "
                   "Figure 5.8 and described in \u00a75.2.1. This manual gives no photograph of a page: a drawing "
                   "of the code says the same thing and stays true on the day of the viva."),
        ]),
        ("2. Aim", [
            ("p", "To give one department a single place where an activity, a task or a request is a record "
                  "with an owner, a status and a history, and where every number on the screen can be "
                  "re-derived from those records."),
        ]),
        ("3. Objectives", [
            ("b", ["Plan activities on a calendar that accepts a date typed in human form and exports the "
                   "week in a format other calendar software accepts.",
                   "See whether a task is at risk, with the reason for the score next to the number.",
                   "See where an approval has reached, who is holding it, and how long it has been there.",
                   "Keep the department informed without burying anyone in messages."]),
        ]),
        ("4. The screens", [
            ("s", "4.1 Sign in and register"),
            ("p", "Register with a name, an institute e-mail address, a password and a role. The account is "
                  "written into the department database and stays PENDING until a department approves it, "
                  "which is why only the join screen answers for a new account. A wrong password and an "
                  "unknown address give two different messages on purpose."),
            ("s", "4.2 Department and invite code"),
            ("p", "The first department is claimed by whoever creates it; the screen returns an eight-character "
                  "invite code and that account becomes the desk. Anyone else enters the code, waits for the "
                  "desk, and gets one notification when the request is decided."),
            ("s", "4.3 Calendar of activities"),
            ("p", "Month, week and day views. Click a day to plan, drag an activity to move it, filter by type "
                  "and by person, and change the status along planned, ongoing, completed, archived. An "
                  "activity saved with an empty calendar gets eight sample rows so the screen can be shown to "
                  "a reviewer; those rows are real documents and can be edited or deleted."),
            ("s", "4.4 Tasks and the board"),
            ("p", "The desk sees every open task with a risk score, a level and the sentences that produced "
                  "it. A faculty member sees their own list, ranked. Progress moves with the slider and the "
                  "subtask boxes; a task that needs approval before it closes stays open until the desk accepts "
                  "it."),
            ("s", "4.5 Requests and approvals"),
            ("p", "Anyone may raise a task request. The desk opens it with the proposed task fields already "
                  "filled in; approving it creates the real task and links the two records both ways. The "
                  "approvals desk holds the other kind of row, a leave or purchase note, with a comment and a "
                  "timestamp on each decision."),
            ("s", "4.6 Notifications and reminders"),
            ("p", "The bell and the notifications page show the caller\u2019s own messages plus the "
                  "department-wide ones. Filter by type, priority and read state, mark one or all as read, and "
                  "open a row straight into the screen it refers to. The scheduled sweep runs each morning and "
                  "every six hours and writes a marker on the activity, so it cannot notify twice."),
            ("s", "4.7 Goals, comments and files"),
            ("p", "A goal is split into ordered milestones with their own deadlines. Comments hang off a task "
                  "and a mention in one queues a message for the person named. Attachments are stored on the "
                  "API host and listed with their name, size and uploader."),
            ("s", "4.8 Analytics"),
            ("p", "The desk table computes, for each faculty member, an on-time rate, a completion rate, the "
                  "mean progress across open work and a workload balance score, combined as 0.35, 0.30, 0.20 "
                  "and 0.15. The column for average completion time is empty because completion is not "
                  "timestamped; that is on purpose."),
            ("s", "4.9 Assistant"),
            ("p", "Six screens: a week summary, a today list, the desk\u2019s action queue, an approval "
                  "suggestion, a notification summary and an open question box. Five of them read the database "
                  "and compute. The one that can call a language model does so only for the wording of a "
                  "summary, and still answers without a key."),
        ]),
        ("5. Software required", [
            ("b", ["Python 3.11 with pip; Node.js 20.19 or newer.",
                   "A browser, with location and camera permission only if a future feature needs them.",
                   "Firebase project with a Firestore database, for the hosted mode only.",
                   "A Google Gemini API key, for the summary rewrite only; the project runs without one."]),
        ]),
        ("6. Hardware required", [
            ("b", ["Any laptop with 8 GB of memory for development and demonstration.",
                   "No beacons, no sensors, no server of our own, no mobile application to install.",
                   "The hosted deployment fits a free cloud tier at department size."]),
        ]),
        ("7. Flowchart", [
            ("x", "See Figure 3.4 of the main report."),
        ]),
        ("8. Steps to run the project", [
            ("b", ["git clone the project and open the backend folder.",
                   "python -m venv .venv, activate it, then pip install -r requirements.txt.",
                   "cp .env.example .env and fill in the values; leave FIRESTORE_PROJECT_ID empty for demo "
                   "mode, which uses the in-memory storage and needs no cloud account at all.",
                   "uvicorn app.main:app --reload --port 8000 from the backend folder.",
                   "npm install and npm run dev from the frontend folder; the Vite dev server proxies /api to "
                   "port 8000, so the browser stays on one origin.",
                   "For the built client: npm run build, then start the server without --reload; it mounts "
                   "the dist folder itself when one exists.",
                   "Open http://localhost:5173 (or the server\u2019s address) and register the first "
                   "account, which becomes the desk."]),
            ("p", "Two checks are worth running before a review: GET /health, which states which "
                  "storage is live, and the test suites, backend pytest and the client\u2019s node "
                  "test, which need no credentials and no network."),
        ]),
        ("9. Output and observations", [
            ("p", "A first run should show: the calendar populated with sample activities on an empty database, "
                  "a risk score with its reason sentences on every open task, one notification per activity "
                  "created, the exported file opening in a calendar client we do not control, and the "
                  "readiness endpoint naming the storage in use."),
            ("x", "How the calendar screen arrives at every figure on it is Figure 5.12; what the readiness "
                   "endpoint answers is the listing in \u00a76.2. Both can be produced from the repository in a "
                   "minute, which is why neither is shown here as a picture of a laptop."),
        ]),
        ("10. Project outcome", [
            ("b", ["CO1 Apply: model a department\u2019s coordination work as records with state, owners and "
                   "history.",
                   "CO2 Apply: enforce role-based access on the server and keep the client in agreement.",
                   "CO3 Design: build and test a date and calendar policy that survives two independent "
                   "clients.",
                   "CO4 Analyze: compute explainable priority and risk, and defend the choice against a model "
                   "that decides.",
                   "CO5 Create: use a language model at a stated boundary with the system correct without it.",
                   "CO6 Communicate: deliver the project with version control, generated documentation and an "
                   "in-repo test suite."]),
        ]),
        ("11. PO and PSO mapping", [
            ("x", "See Table 7.1 of the main report."),
        ]),
        ("12. Future scope", [
            ("b", ["A measured comparison against the manual process, and a System Usability Scale study.",
                   "Membership and ownership by identifier instead of display name.",
                   "Pagination and the two composite indexes the queries want.",
                   "A model that proposes a schedule while the deterministic checker holds the veto."]),
        ]),
        ("13. Limitations", [
            ("b", ["One department\u2019s shape of a workflow; the next one will ask for fields that do not "
                   "exist.",
                   "No database security rules ship with the repository, so the API is the only door.",
                   "Reads stream whole collections and filter in Python: fine at twenty accounts, the first "
                   "thing to change at two thousand.",
                   "Four figures on the dashboards are placeholders and are labelled as such."]),
        ]),
        ("14. Achievement details", [
            ("b", ["Repository with 83 documented operations, 91 automated cases and 244 assertions, all "
                   "passing offline.",
                   "The extended manuscript at docs/RESEARCH_PAPER.md, not yet submitted to a venue.",
                   "Fill competition, copyright and certificate rows here as the papers arrive."]),
        ]),
        ("15. How to plan an activity", [
            ("p", "Open the calendar, click the day, and fill the title, the type, the responsible person, the "
                  "venue and the status. A timed activity must end after it starts; the form says so and "
                  "refuses the save otherwise. The date may be typed as 05 August 2026 or picked from the "
                  "field, and either way it is stored as YYYY-MM-DD."),
        ]),
        ("16. How the desk assigns work", [
            ("p", "Create a task on the board with an assignee, a deadline and a priority, or approve a task "
                  "request and let the system build the task from it. The assignee receives one notification. "
                  "Approving a request twice is refused, so a dialog left open cannot create a duplicate."),
        ]),
        ("17. Troubleshooting", [
            ("b", ["Sign-in says the address is not registered: try the address in lower case, since profiles "
                   "written before the normalisation exist with capitals.",
                   "The calendar is empty on a fresh project: create the department once, and the sample "
                   "activities are written on the first read.",
                   "A save appears to do nothing: check the network tab for a redirect, and confirm the "
                   "request is going to the bare collection path.",
                   "Nothing is scheduled: the sweep prints a line when the job is registered, and "
                   "scripts/reminder_sweep.py runs it by hand.",
                   "The summary screen reads simulated: that is the no-key path, and it is the correct answer "
                   "when GEMINI_API_KEY is not set."]),
        ]),
        ("18. Privacy note for users", [
            ("p", "What is stored about a person is their name, their institute e-mail address, their role, "
                  "their department and the work they own. Passwords are stored only as bcrypt hashes and are "
                  "never returned by any route. No location, no device identifier, no third-party analytics "
                  "call. Nothing about a person leaves the system by e-mail, because the mail helper in the "
                  "repository is never called."),
        ]),
    ],

    # --------------------------------------------------------- abbreviations
    "abbreviations": [
        ["API", "Application Programming Interface"],
        ["API key", "The credential that lets a program call a paid service"],
        ["bcrypt", "The password hashing function used for stored credentials"],
        ["CSV", "Comma Separated Values"],
        ["CRUD", "Create, Read, Update and Delete"],
        ["DBMS", "Database Management System"],
        ["DFD", "Data Flow Diagram"],
        ["DTE", "Directorate of Technical Education, Maharashtra"],
        ["ERP", "Enterprise Resource Planning (software)"],
        ["FastAPI", "The Python web framework used for the server"],
        ["Firestore", "Cloud Firestore, the document database used here"],
        ["HOD", "Head of Department"],
        ["HTML", "HyperText Markup Language"],
        ["iCal / RFC 5545", "The calendar file format used by the export"],
        ["ISO 8601", "The date notation YYYY-MM-DD"],
        ["JSON", "JavaScript Object Notation"],
        ["JWT", "JSON Web Token"],
        ["LLM", "Large Language Model"],
        ["NAAC", "National Assessment and Accreditation Council"],
        ["OpenAPI", "The machine-readable description of a REST interface"],
        ["PEO", "Program Educational Objective"],
        ["Pydantic", "The Python validation library used for request bodies"],
        ["RBAC", "Role Based Access Control"],
        ["REST", "Representational State Transfer"],
        ["RFC", "Request For Comments, the IETF document series"],
        ["RTMNU", "Dr. Babasaheb Ambedkar Technological University, Lonere"],
        ["SPA", "Single Page Application"],
        ["SUS", "System Usability Scale"],
        ["TA", "Teaching Assistant"],
        ["UI", "User Interface"],
    ],

    # ----------------------------------------------------------- references
    "references": {
        "Papers": [
            "Academic Affairs Management System (AAMS) for Educational Institutions Using MERN Stack, International Journal of Creative Research Thoughts, vol. 13, no. 10, Dec. 2025.",
            "V. Velasquez-Angamarca and D. Arce-Cuesta, A Formal Document Approval Workflow for Business Process in Higher Education Institutions, in Lecture Notes in Networks and Systems, vol. 1747, Springer, 2026, doi: 10.1007/978-3-032-12879-9_8.",
            "M. R. V. Juatchon and J. Z. Nacino, Optimizing Budget Request Flow Through WU-P Automate: Developing an Efficient Tracking and Approval System, International Journal of Advances in Engineering, Management and Science, vol. 11, no. 2, 2025.",
            "O. Wijerathne, A. Nimasha and D. Fernando, ScheduleMe: Multi-Agent Calendar Assistant, in PACLIC 2025, arXiv:2509.25693.",
            "J. Song, Z. Ashktorab and T. W. Malone, Togedule: Scheduling Meetings with Large Language Models and Adaptive Representations of Group Availability, Proceedings of the ACM on Human-Computer Interaction, vol. 9, no. CSCW2, 2025, doi: 10.1145/3757513.",
            "M. Emu, T. Ahmed and S. Choudhury, Automated Scheduling for Thematic Coherence in Conferences, in ACM AIware 2024, doi: 10.1145/3664646.3665085.",
            "V. Pallagani, B. C. Muppasani, K. Roy et al., On the Prospects of Incorporating Large Language Models in Automated Planning and Scheduling, in ICAPS 2024, arXiv:2401.02500.",
            "S. Ohly and L. Bastin, Effects of Task Interruptions Caused by Notifications from Communication Applications on Strain and Performance, Journal of Occupational Health, vol. 65, no. 1, art. e12408, 2023, doi: 10.1002/1348-9585.12408.",
            "C. Laurence et al., The Effect of WhatsApp-Based Reminders on Enhancing Knowledge and Adherence to Weekly Iron-Folic Acid Supplementation Among Adolescent Girls in Maluku, Indonesia, Frontiers in Digital Health, vol. 7, art. 1542006, 2025, doi: 10.3389/fdgth.2025.1542006.",
            "A. R. Harun, Stanislaus, K. P. D. Rachmad and O. Bernadi, Pengaruh Reminder WhatsApp terhadap Kepatuhan Kontrol Pasien di Rumah Sakit Swasta, Jurnal Manajemen Bisnis dan Inovasi, Apr. 2026.",
            "A. L. Joseph, E. M. Borycki and A. W. Kushniruk, Alert Fatigue and Errors Caused by Technology: A Scoping Review and Introduction to the Flow of Cognitive Processing Model, Knowledge Management and E-Learning, vol. 13, no. 4, pp. 500-521, 2021, doi: 10.34105/j.kmel.2021.13.027.",
            "A. Y. Khanday, M. Muqeet and Z. Syed, Alert Fatigue and Smartphone Notifications: A Mixed-Methods Study of Attention Disruption and Mental Well-Being Among University Students, Asian Journal of Education and Social Studies, vol. 51, no. 12, pp. 988-999, Dec. 2025, doi: 10.9734/ajess/2025/v51i122743.",
            "F. Doshi-Velez and B. Kim, Towards a Rigorous Science of Interpretable Machine Learning, arXiv:1702.08608, 2017.",
            "S. Kabir, M. S. Hossain and K. Andersson, “A Review of Explainable Artificial Intelligence from the Perspectives of Challenges and Opportunities”, Algorithms, 18(9):556, 2025.",
            "O. J. Alkhatib, M. E. Siddique, M. Q. Qureshi, S. Elsetouhy and F. E. Alessi Longa, Explainable AI for Automated Assessment: Improving Transparency and Trust in Computer-Assisted Grading Systems, Annual Methodological Archive Research Review, vol. 3, no. 11, 2025, doi: 10.63075/qp2e4m49.",
            "M. A. Munim and M. J. I. Mony, Design of a Fair and Scalable Course Allocation Framework for University Faculty, International Journal of Computer Applications, vol. 187, no. 13, pp. 9-15, Jun. 2025, doi: 10.5120/ijca2025925077.",
            "Google Research, Firestore: The NoSQL Serverless Database for the Application Developer, industry paper, ACM SIGMOD, 2023.",
            "Evaluation of NoSQL in the Energy Marketplace with GraphQL Optimization: A Comparative Study, arXiv:2403.04935, 2024.",
            "A. J. Lopez-Galisteo, Optimizing University Administrative Services with Generative AI: Evidence from Email Inquiry Reduction and Assistant Performance, Information, vol. 17, no. 6, art. 587, 2026, doi: 10.3390/info17060587.",
            "O. H. Albalawi, Smart Innovation Hub: An AI-Enabled Information System for Challenge-Based Innovation and Capstone Project Matching in Higher Education, Information, vol. 17, no. 6, art. 588, 2026, doi: 10.3390/info17060588.",
            "System Usability Scale in Information System Application Development: A Systematic Mapping Study, International Journal of Advances in Technology and Interdisciplinary Sciences, vol. 2, no. 2, 2025, doi: 10.57152/ijatis.v2i2.2275.",
            "Y. Irawan, F. B. Suryani, S. Wanabuliandari and S. A. Muzid, System Usability Scale Model in Evaluating Internal Quality Audit Systems for Accreditation Process Optimization, Journal of Artificial Intelligence and Cybernetics, vol. 9, no. 2, pp. 511-516, 2025, doi: 10.30871/jaic.v9i2.9210.",
            "Institutional Approaches to Generative AI Management in Higher Education: A Systematic Review, Frontiers in Education, 2026, doi: 10.3389/feduc.2026.1814426.",
            "Z. Ji, N. Lee, F. Frieske et al., Survey of Hallucination in Natural Language Generation, ACM Computing Surveys, vol. 55, no. 12, art. 248, 2023, doi: 10.1145/3571730.",
            "L. Huang, W. Yu, W. Ma et al., A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions, arXiv:2311.05232, 2023.",
            "K. Shelke, Y. Khan and A. S. Kapse, Student Management System: A Web-Based Solution for Academic Administration, 2025.",
            "I. Eweoya, A. O. Agbeyangi and J. M. Lukose, Streamlining Student Clearance in Higher Education: A Web-Based Solution, 2025.",
            "A. Adamu, Online Clearance System, FUDMA Journal of Sciences, vol. 6, no. 2, pp. 283-291, Apr. 2022, doi: 10.33003/fjs-2022-0602-1756.",
            "A. Bakode, P. Gupta, A. Shrivastava, A. Goutam and N. K. Rathore, Web Based Institute Complain Management System, International Journal of Multidisciplinary Research, vol. 8, no. 3, 2026.",
            "A. Kulkarni and N. Deshpande, “Workflow Automation in Academic Administration: A Case Study of Document Movement in Universities”, International Journal of Creative Research Thoughts, 13(6), 2025.",
            "Design and Development of College ERP Using Agile and Real-Time Data Analytics, in Proc. IEEE International Conference on ICT in Business, Industry & Government (ICBIC), 2024.",
            "A. Pardeshi, P. Bari and L. Patil, Smart Campus Management System Using Modern Web and Networking Technologies, International Journal of Engineering Research and Technology, vol. 15, no. 2, 2026, doi: 10.5281/zenodo.18815064.",
            "K. Tibole, N. Tidke, S. Nirmal, T. Tagde, K. Nasre and C. Chantare, College Task Management System for Web Technologies, International Journal of Research in Applied Science and Engineering Technology, 2026, doi: 10.22214/ijraset.2026.77796.",
            "I. Eweoya, A. O. Agbeyangi and J. M. Lukose, TaskHive: A Web-Based Academic Project Management System for Higher Education, 2025.",
            "M. Fowler, “Patterns of Enterprise Application Architecture”, Addison-Wesley, 2002.",
            "L. Bass, P. Clements and R. Kazman, “Software Architecture in Practice”, 4th ed., Addison-Wesley, 2021.",
            "S. Krug, “Don't Make Me Think, Revisited: A Common Sense Approach to Web Usability”, 3rd ed., New Riders, 2014.",
            "R. S. Sandhu, E. J. Coyne, H. L. Feinstein and C. E. Youman, Role-Based Access Control Models, IEEE Computer, vol. 29, no. 2, pp. 38-47, Feb. 1996, doi: 10.1109/2.485845.",
            "D. Ferraiolo and D. Kuhn, Role-Based Access Controls, in Proc. 15th National Computer Security Conference, Baltimore, MD, USA, 1992, pp. 554-563.",
            "D. Ferraiolo, R. Sandhu, S. Gavrila, D. R. Kuhn and R. Chandramouli, Proposed NIST Standard for Role-Based Access Control, ACM Transactions on Information and System Security, vol. 4, no. 3, pp. 224-274, Aug. 2001, doi: 10.1145/501978.501980.",
            "Securing Academic Social Platforms: Implementing Role-Based Access Control (RBAC) in University-Based Digital Systems, International Journal for Research in Trends and Innovations, vol. 10, no. 5, May 2025.",
            "Internet Calendaring and Scheduling Core Object Specification (iCalendar), RFC 5545, IETF, 2009.",
            "Common Format and MIME Type for Comma-Separated Values (CSV) Files, RFC 4180, IETF, 2005.",
            "M. Choetkiertikul, H. K. Dam, T. Tran and A. Ghose, Predicting Delays in Software Projects Using Networked Classification, in Proc. 30th IEEE/ACM International Conference on Automated Software Engineering, Lincoln, NE, USA, 2015, pp. 353-364, doi: 10.1109/ASE.2015.55.",
            "A. Albychev, A. Chervyakov, N. Gazanova, D. Ilin and E. Nikulchev, Machine Learning Methods for Deadline Missing Prediction Using National Project Checkpoint Data, in Intelligent Systems, Springer, 2026, pp. 250-258, doi: 10.1007/978-3-032-04761-8_19.",
            "P. Sahu, D. K. Bera, P. K. Parhi, M. Kandpal and R. R. Thakur, AI-Powered Delay Risk Prediction in Construction Projects: Leveraging Machine Learning, Deep Learning and Hybrid Models, International Journal of Construction Management, 2026, doi: 10.1080/15623599.2026.2619678.",
            "P. Lewis, E. Perez, A. Piktus et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, in Advances in Neural Information Processing Systems 33, 2020, pp. 9459-9474.",
            "S. Wu, Q. Liu, J. Liu et al., Retrieval-Augmented Generation for Natural Language Processing: A Survey, arXiv:2407.13193, 2024.",
            "R. Guerreiro, G. Santos, A. S. Santos and A. P. Tereso, Allocation Model for Workload Balance: A Case Study, in Networks and Information Systems, Springer, 2025, doi: 10.1007/978-3-031-78934-2_10.",
            "S. Naik and S. Gururaja, Machine Learning-Based Prediction System for Optimized Faculty Exam Duty Allocation, International Journal of Engineering Research and Technology, vol. 14, no. 1, 2026.",
        ],
        "Websites": [
            "S. B. Jain Institute of Technology, Management & Research, Department of Computer Science and Engineering (AI & ML): https://www.sbjit.edu.in/",
            "Firebase, Cloud Firestore documentation, https://firebase.google.com/docs/firestore, accessed 2026.",
            "FastAPI documentation, https://fastapi.tiangolo.com/, accessed 2026.",
            "React documentation, https://react.dev/, accessed 2026.",
            "Vite build tool documentation, https://vite.dev/, accessed 2026.",
            "FullCalendar documentation, https://fullcalendar.io/docs, accessed 2026.",
            "Google Gemini API documentation, https://ai.google.dev/gemini-api/docs, accessed 2026.",
            "Advanced Python Scheduler documentation, https://apscheduler.readthedocs.io/, accessed 2026.",
            "P. Wadekar, A. Gupta, T. Beer and T. Kesharwani, Hiera_Sync: HieraSync AI source repository with the tests, the measurement scripts and this report, GitHub, https://github.com/Parthwadekar40/Hiera_Sync, 2026.",
            "G. Team 10, HieraSync AI: Smart Academic Workflow and Event Management System, review presentation and poster, Department of Computer Science and Engineering (AI and ML), S. B. Jain Institute of Technology, Management and Research, Nagpur, 2026.",
        ],
    },
}
