"""Everything the builder needs that is not chapter prose.

Edit the values here and re-run build_thesis.py; the change reaches the cover,
the certificate, the declaration, the abstract, the acknowledgement, the list
of publications, the abbreviations, the references and the appendix pages at
once. Do not edit those pages in Word and expect them to survive a rebuild.

Names, roll numbers and the course code are the four things to check against
the department's own list before the report is printed.
"""

STUDENTS = [
    "ATUL GUPTA  (CM23019)",
    "TANVI BEER  (CM23020)",
    "TANISH KESHARWANI  (CM23021)",
    "PARTH WADEKAR  (CM23040)",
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
    "year": "2026",
    "date_line": "______ / ______ / ________",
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
            "This manual is written as a short task list rather than as a tour of the interface. Each task "
            "below was performed on the running system while the screenshots were taken.",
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

    # rows on the list-of-publication page: what exists, not what is planned
    "publications": [
        ["1", "Extended version of this report, target: an open-access conference on educational technology",
         "Paper", "In preparation", "Appx. II"],
        ["2", "Smart India Hackathon, institution round", "Participation", "Attach proof", "Appx. IV"],
    ],

    "user_manual": [
        ("Task 1. Create an account",
         "Open the register page and give a name, an email address, a password and the role. The account is "
         "written into the department database and, in the hosted version, into the identity service as well. "
         "Until a department approves it the account is PENDING and only the department screen answers. "
         "A wrong password and an unknown address give two different messages on purpose, so that a person "
         "can tell which one to fix."),
        ("Task 2. Start a department",
         "The first department is claimed by whoever creates it: the screen returns an eight-character "
         "invite code and the account becomes the head of that department. This exception exists so that a "
         "fresh installation is not locked out of itself."),
        ("Task 3. Ask to join a department",
         "Enter the invite code on the join screen. The desk sees the request in its pending queue and either "
         "approves it, which writes the department name on the profile and activates the account, or rejects "
         "it. Both decisions send one notification."),
        ("Task 4. Plan an activity",
         "From the calendar, pick a date, set the type, the responsible faculty member, the venue, whether it "
         "runs all day, and the status. A timed activity must end after it starts; the form says so and "
         "refuses the save otherwise."),
        ("Task 5. Move an activity",
         "Drag the activity onto another day, or open it and edit the date. The write is applied on screen "
         "first and rolled back with a message if the server refuses it, so the calendar never shows something "
         "that was not saved."),
        ("Task 6. Take the calendar out",
         "Use the export button for the range on screen. The .ics file opens in Google Calendar, Outlook or "
         "Apple Calendar; the CSV holds the same nine columns for a report."),
        ("Task 7. Assign work",
         "The desk creates a task with an assignee, a deadline, a priority, an effort estimate and subtasks. "
         "The assignee receives a notification and the action is recorded in the audit log."),
        ("Task 8. Work on a task",
         "A faculty member sees their own tasks only, each carrying a risk score, a level and the sentences "
         "that produced it. Progress is moved with the slider and the subtask boxes; a completed task that "
         "needs approval stays open until the desk accepts it."),
        ("Task 9. Ask for work to be done",
         "Anyone may raise a task request. The desk opens it with the proposed task fields already filled in; "
         "approving it creates the real task and links the two records in both directions."),
        ("Task 10. Decide an approval",
         "The desk approves or rejects a request with a comment. The requester is notified and can see the "
         "decision, the timestamp and the comment on their own row."),
        ("Task 11. Read the notifications",
         "The bell and the notifications page show your own messages and the department-wide ones. They can "
         "be filtered by type, priority and read state, marked one at a time or all at once, and opened "
         "straight into the screen they refer to."),
        ("Task 12. Look at the numbers",
         "The desk opens the analytics screen for the per-faculty table: on-time rate, completion rate, "
         "current progress, workload balance and the combined figure, each with the arithmetic that reached "
         "it. The column for average completion time is empty because completion is not timestamped."),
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
            "López-Galisteo, A. J., “Optimizing University Administrative Services with Generative AI”, "
            "Information, 17(6):587, 2026.",
            "Albalawi, O. H., “Smart Innovation Hub: An AI-Enabled Information System for Higher Education”, "
            "Information, 17(6):588, 2026.",
            "Song, J., Ashktorab, Z., Malone, T. W., “Togedule: Scheduling Meetings with Large Language "
            "Models and Adaptive Representations of Group Availability”, Proceedings of the ACM on "
            "Human-Computer Interaction, 9(4:CSCW2), 2025. https://doi.org/10.1145/3757513",
            "Pampattiwar, K., Adiyodi, A., Agrahara, M., Gamnani, P., “ScheduleMe: A Multi-Agent System for "
            "Calendar Management”, PACLIC 2025. https://aclanthology.org/2025.paclic-1.27/",
            "Emu, M., Ahmed, T., Choudhury, S., “Automated Scheduling for Thematic Coherence in "
            "Conferences”, AIware 2024. https://doi.org/10.1145/3664646.3665085",
            "Pallagani, V., et al., “On the Prospects of Incorporating Large Language Models in Automated "
            "Planning and Scheduling”, ICAPS 2024 Extension. https://arxiv.org/abs/2401.02500",
            "Velásquez-Angamarca, V., et al., “A Formal Document Approval Workflow for Business Process in "
            "Higher Education Institutions”, Lecture Notes in Networks and Systems, Springer, 2026. "
            "https://doi.org/10.1007/978-3-032-12879-9_8",
            "Naik, S., Gururaja, S., “Machine Learning-Based Prediction System for Optimized Faculty Exam "
            "Duty Allocation”, International Journal of Engineering Research & Technology, 14(01), 2026.",
            "Guerreiro, R., Santos, G., Santos, A. S., Tereso, A. P., “Allocation Model for Workload "
            "Balance: A Case Study”, in Networks and Information Systems, Springer, 2025. "
            "https://doi.org/10.1007/978-3-031-78934-2_10",
            "Ohly, S., Bastin, L., “Effects of task interruptions caused by notifications on performance "
            "and strain”, Journal of Occupational Health, 65(1):e12408, 2023. "
            "https://doi.org/10.1002/1348-9585.12408",
            "“Institutional approaches to generative AI management in higher education: a systematic "
            "review”, Frontiers in Education, 2026. https://doi.org/10.3389/feduc.2026.1814426",
            "“System Usability Scale in Information System Application Development: A Systematic Mapping "
            "Study”, International Journal of Advances in Technology and Interdisciplinary Sciences, 2(2), "
            "2025. https://doi.org/10.57152/ijatis.v2i2.2275",
            "Irawan, Y., Suryani, F. B., Wanabuliandari, S., Muzid, S. A., “SUS Model in Evaluating "
            "Internal Quality Audit Systems at Higher Education”, JAIC, 9(2):511–516, 2025. "
            "https://doi.org/10.30871/jaic.v9i2.9210",
            "“Evaluation of NoSQL in the Energy Marketplace with GraphQL Optimization: A Comparative "
            "Study”, 2024. https://arxiv.org/abs/2403.04935",
            "“Securing Academic Social Platforms: Implementing Role-Based Access Control (RBAC) in "
            "University-Based Digital Systems”, International Journal for Research in Trends and "
            "Innovations, 10(5), 2025.",
            "“Academic Affairs Management System for Educational Institutions Using MERN Stack (AAMS)”, "
            "International Journal of Creative Research Thoughts, 13(10), 2025.",
            "“Design and Development of College ERP Using Agile and Real-Time Data Analytics”, IEEE "
            "International Conference on ICT in Business Industry & Government (ICTBIG), 2024.",
            "Juatchon, M. R. V., Nacino, J. Z., “Optimizing Budget Request Flow Through WU-P Automate”, "
            "International Journal of Advances in Engineering, Management and Science, 11(2), 2025.",
            "Kulkarni, A., Deshpande, N., “Workflow Automation in Academic Administration: A Case "
            "Study of Document Movement in Universities”, International Journal of Engineering Trends and "
            "Technology, 71(9), 2023.",
            "Google Cloud, “Firestore: The NoSQL Serverless Database for Mobile, Desktop and Web "
            "Applications”, product paper, 2024.",
        ],
        "Websites": [
            "S. B. Jain Institute of Technology, Management & Research, Department of Computer Science and "
            "Engineering (AI & ML): https://www.sbjit.edu.in/",
            "Firebase, Cloud Firestore documentation: https://firebase.google.com/docs/firestore",
            "FastAPI documentation: https://fastapi.tiangolo.com/",
            "React documentation: https://react.dev/",
            "Vite, build tool documentation: https://vite.dev/",
            "FullCalendar documentation: https://fullcalendar.io/docs",
            "RFC 5545, Internet Calendaring and Scheduling Core Object Specification: "
            "https://www.rfc-editor.org/rfc/rfc5545",
            "RFC 4180, Common Format and MIME Type for CSV: https://www.rfc-editor.org/rfc/rfc4180",
            "Google Gemini API documentation: https://ai.google.dev/gemini-api/docs",
            "APScheduler documentation: https://apscheduler.readthedocs.io/",
            "BCP 47, Tags for Identifying Languages: https://www.rfc-editor.org/info/bcp47",
        ],
        "Books/Articles": [
            "Martin Fowler, “Patterns of Enterprise Application Architecture”, Addison-Wesley, 2002.",
            "Eric Evans, “Domain-Driven Design: Tackling Complexity in the Heart of Software”, "
            "Addison-Wesley, 2003.",
            "Steve Krug, “Don't Make Me Think, Revisited: A Common Sense Approach to Web Usability”, "
            "3rd ed., New Riders, 2014.",
            "Donald Norman, “The Design of Everyday Things”, Revised ed., Basic Books, 2013.",
            "Len Bass, Paul Clements, Rick Kazman, “Software Architecture in Practice”, 4th ed., "
            "Addison-Wesley, 2021.",
        ],
    },
}
