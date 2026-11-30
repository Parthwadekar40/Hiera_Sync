"""Everything the builder needs that is not chapter prose.

Edit the values here and re-run build_thesis.py; the change reaches the cover,
the certificate, the declaration, the abstract, the acknowledgement, the list
of publications, the abbreviations, the references and the appendix pages at
once. Do not edit those pages in Word and expect them to survive a rebuild.

Names, roll numbers and the course code are the four things to check against
the department's own list before the report is printed.
"""

STUDENTS = ['Mr. Atul Gupta  (CM23019)',
 'Ms. Tanvi Beer  (CM23020)',
 'Mr. Tanish Kesharwani  (CM23021)',
 'Mr. Parth Wadekar  (CM23040)']

V = {   'project_title': 'HieraSync AI: Smart Academic Workflow and Event Management System',
    'tagline': 'A role-aware departmental workspace for activities, tasks, approvals, notifications, analytics '
               'and assistant features',
    'students_list': [   'Mr. Atul Gupta  (CM23019)',
                         'Ms. Tanvi Beer  (CM23020)',
                         'Mr. Tanish Kesharwani  (CM23021)',
                         'Mr. Parth Wadekar  (CM23040)'],
    'students_inline': 'Mr. Atul Gupta (CM23019), Ms. Tanvi Beer (CM23020), Mr. Tanish Kesharwani (CM23021) '
                       'and Mr. Parth Wadekar (CM23040)',
    'students_first_names': ['Atul Gupta', 'Tanvi Beer', 'Tanish Kesharwani', 'Parth Wadekar'],
    'group_no': '11',
    'batch': '2023-2027',
    'guide': 'Mrs. Neha Gurnani',
    'coordinator': 'Ms. Sweta Bokade',
    'hod': 'Dr. Animesh Tayal',
    'principal': 'Dr. S. L. Badjate',
    'course': '“PROJECT–I (PROJCM701)”',
    'semester': 'VII Semester',
    'session': 'SESSION 2026-2027',
    'session_line': 'SESSION 2026-2027',
    'year_line': '2026-2027',
    'year': '2026',
    'date_line': '______ / ______ / ________',
    'date_dots': '      /      / 2026',
    'students_and': 'Mr. Atul Gupta, Ms. Tanvi Beer, Mr. Tanish Kesharwani and Mr. Parth Wadekar',
    'students_signed': ['Mr. Atul Gupta', 'Ms. Tanvi Beer', 'Mr. Tanish Kesharwani', 'Mr. Parth Wadekar'],
    'department_line': 'DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (AI & ML)',
    'institute_short': 'S. B. Jain Institute of Technology, Management & Research, Nagpur',
    'logo_px': 'a square PNG of the institute emblem, about 500x500 px, from the letterhead',
    'fulfilment': 'Submitted in partial fulfillment of\n'
                  '“PROJECT–I (PROJCM701)” Course Work of\n'
                  'VII Semester of Bachelor of Technology\n'
                  'in Computer Science and Engineering (Artificial Intelligence and Machine Learning)',
    'certificate_extra': [],
    'institute_vision': 'Emerge as a leading Institute for developing competent and creative Professionals.',
    'institute_mission': [   'Providing Quality Infrastructure and experienced faculty for academic '
                             'excellence.',
                             'Inculcating skills, knowledge and opportunities for competency and creativity.',
                             'Aligning with Industries for knowledge sharing, research and development.'],
    'department_vision': 'Become an excellent center for Emerging Technologies in Computer Science to create '
                         'competent professionals.',
    'department_mission': [   'Impart quality education in order to enhance employability and ensure quality '
                              'teaching-learning process for developing competent professionals with ethics.',
                              'Develop advanced technical and professional skills to capture entrepreneurship '
                              'opportunities in new era of technologies.',
                              'Establish the linkages with industries and academia to understand and fulfil '
                              'the needs of rapidly changing industries and for betterment of society.'],
    'peos': [   'PEO 1: Have an ability to adapt to a rapidly changing environment by having learned and '
                'applied cutting-edge skills in emerging technologies.',
                'PEO 2: Build a strong foundation in the field of artificial intelligence and machine learning '
                'to contribute significantly in the area of innovations and research.',
                'PEO 3: Have strong work ethics, professional attitude, team spirit, leadership, and '
                'enterprising skills to serve industry and society.'],
    'acknowledgement': [   'We would like to express a deep sense of gratitude to our project guide, Mrs. Neha '
                           'Gurnani, and to our project coordinator, Ms. Sweta Bokade, Department of Computer '
                           'Science and Engineering (Artificial Intelligence and Machine Learning), for being '
                           'the steady part of this project. Their reviews of our weekly logs kept the scope '
                           'honest: whenever a feature looked clever but was not something the department '
                           'needed, they asked us to remove it, and the report is shorter and clearer for '
                           'that.',
                           'We would like to thank Dr. Animesh Tayal, Head of the Department of Computer '
                           'Science and Engineering (Artificial Intelligence and Machine Learning), for the '
                           "guidance, support and permission that allowed us to take the department's own "
                           'workflow as the problem statement instead of inventing one.',
                           'We would like to extend our thanks to Dr. S. L. Badjate, Principal of S. B. Jain '
                           'Institute of Technology, Management & Research, for the encouragement and for the '
                           'laboratory time in which the system was installed and demonstrated to the '
                           'reviewers.',
                           'We are grateful to the Management of the institute for the infrastructure that a '
                           'project of this kind quietly depends on: a room with a working network, machines '
                           'that could be left running, and a library that gave us access to the papers listed '
                           'in the references.',
                           'We also record the help extended by the faculty members and the non-teaching staff '
                           'of the department, who spent their own time entering real activities into the '
                           'calendar during the testing weeks and pointed out the shortcomings that a student '
                           'team would never have found on its own.',
                           'Last but not the least, we thank our families, friends and teammates, whose '
                           'patience during the last two months of this work is the reason it was finished.'],
    'abstract': [   'A university department runs a surprising amount of its administrative work on chat and '
                    'paper. Activities are announced in a group message, approvals move on printed notes that '
                    'wait on a desk, and the workload of a semester lives in a spreadsheet that only one '
                    'person understands. This project replaces those three channels with one web application, '
                    'scoped to a single department rather than to a whole college so that it can be run at '
                    'almost no cost.',
                    'The system has a React client and a FastAPI server over Cloud Firestore. Eighteen route '
                    'modules expose eighty-three operations on sixteen collections. Ten roles decide what '
                    'every request may do, and the checks are made on the server rather than only in the '
                    'interface. The calendar is the centre of the design: an activity carries a type, a '
                    'responsible person, a venue, a four-stage status and a priority; dates typed in human '
                    'form are normalised to ISO on the client and on the server; and the view can be exported '
                    "as .ics or CSV for the faculty member's own calendar. Tasks, task requests, approvals, "
                    'comments, attachments, goals with milestones, notifications and personal settings sit '
                    'around it.',
                    'The intelligent part is arithmetic before it is a model. A deadline-risk score, a ranked '
                    'list for a faculty member, an action queue for the desk and an ordering of the pending '
                    'approvals are computed from the documents already stored, and each one returns the '
                    'reasons behind its number. A large language model is used in one place, to rephrase a '
                    'weekly calendar summary, and it is called only when an API key has been configured; '
                    'without a key the same page still answers. Reminders come from a scheduler that runs each '
                    'morning and every six hours, and it writes a marker on the activity document so that no '
                    'activity is written about twice.',
                    'Two decisions made the project easy to demonstrate and easy to check. An in-memory '
                    'database double with the same query surface as Firestore lets the whole application run '
                    'without a cloud project, and a readiness endpoint states which storage is live. '
                    'Verification ships with the code: eighty-two backend cases and nine client-side cases, '
                    'two hundred and forty-four assertions, all passing on a laptop with no network, together '
                    'with a sweep of every read endpoint that produces no server error. Measured behaviour is '
                    'reported where it was measured; the four dashboard figures that are placeholders are '
                    'named as placeholders in the report instead of being presented as results.'],
    'keywords': 'role based access control, academic workflow automation, document database, heuristic risk '
                'scoring, calendar interoperability, iCalendar, FastAPI, React, Cloud Firestore, large '
                'language model boundary',
    'appendix_titles': [   ('APPENDIX I', 'PLAGIARISM REPORT'),
                           ('APPENDIX II', 'PUBLISHED PAPER'),
                           ('APPENDIX III', 'PUBLICATION / CONFERENCE CERTIFICATE'),
                           ('APPENDIX IV', 'CERTIFICATES OF COMPETITION / COPYRIGHT'),
                           ('APPENDIX V', 'PPT HANDOUTS'),
                           ('APPENDIX VI', 'USER MANUAL')],
    'appendix_notes': {   'APPENDIX I': [   "Attach the report the institute's checker produced, with the "
                                            'percentage on the first page.'],
                          'APPENDIX II': [   'Attach the manuscript and the mail that says where it went and '
                                             'when.'],
                          'APPENDIX III': ['Attach the certificate as issued, front side, nothing cropped.'],
                          'APPENDIX IV': [   'The register pages and the shared calendar sheet belong here '
                                             'too, photographed as they were handed over, together with the '
                                             'receipts for anything paid for the project.'],
                          'APPENDIX V': [   'Print the handout six slides to a page, the way the department '
                                            'asks for it.'],
                          'APPENDIX VI': []},
    'appendix_slots': {   'APPENDIX I': [   'The similarity report: first page with the percentage, then the '
                                            'matching-source pages'],
                          'APPENDIX II': [   'The paper as submitted: first page with the venue header, then '
                                             'the acceptance mail'],
                          'APPENDIX III': ['The publication or conference certificate'],
                          'APPENDIX IV': [   'Competition and copyright certificates, the review marking '
                                             'sheets and the receipts, one document per page'],
                          'APPENDIX V': ['The handout pages, six slides to a page, every page of it'],
                          'APPENDIX VI': []},
    'publications': [   [   '1',
                            'HieraSync AI: Smart Academic Workflow and Event Management System (extended '
                            'manuscript of this report)',
                            'No venue confirmed; target is an open-access conference on educational technology',
                            '—',
                            'In preparation, Appx. II'],
                        [   '2',
                            'Smart India Hackathon, institution round',
                            'Unstop / institute innovation cell',
                            '—',
                            'Attach the entry mail, Appx. IV']],
    'manual_appendix': 'APPENDIX VI',
    'user_manual': [   (   '1. Overview',
                           [   (   'p',
                                   'HieraSync AI is a web application that helps a department plan its '
                                   'activities, assign the work those activities need, move the approvals that '
                                   'hang over both, and see the state of it all on one screen.')]),
                       (   '2. Aim',
                           [   (   'p',
                                   'To design, build and verify a role-aware departmental coordination system '
                                   'with a calendar at its centre, and to keep every computed figure on its '
                                   'screens re-derivable from the records behind it.')]),
                       (   '3. Objectives',
                           [   (   'b',
                                   [   "To model the department's work as records with state: activities, "
                                       'tasks, task requests, approvals, notifications, comments, attachments '
                                       'and goals.',
                                       'To enforce the access rules on the server for the ten roles, and to '
                                       'keep the client in agreement.',
                                       'To build a calendar that accepts dates typed in human form, filters '
                                       'them on the server and exports a file another calendar program opens.',
                                       'To implement a risk and priority layer whose reasons travel with the '
                                       'score.',
                                       'To verify all of it with tests that run on any laptop, with no cloud '
                                       'account and no key.'])]),
                       (   '4. The screens and what they are for',
                           [   (   'p',
                                   'Register with a name, an institute e-mail address, a password and a '
                                   'role.')]),
                       (   '5. Software Requirements',
                           [   (   'b',
                                   [   'Operating System - Windows 10 or 11, or any Linux that runs Python '
                                       '3.11.',
                                       'Implementation tool - Visual Studio Code.',
                                       'Language - Python 3.11 for the server, TypeScript for the client.',
                                       'Framework - FastAPI on the server, React 19 with Vite on the client.',
                                       'Database - Cloud Firestore, with the in-memory double for a machine '
                                       'with no cloud project.',
                                       'Designing tool - draw.io for every diagram in this report.'])]),
                       (   '6. Hardware Requirements',
                           [   (   'b',
                                   [   'Processor: Intel Core i5 and above (2.5+ GHz).',
                                       'Hard disk: minimum 256 GB.',
                                       'RAM: minimum 8 GB.',
                                       'Display: 1366 x 768 or wider, since the calendar grid wants the '
                                       'width.'])]),
                       (   '7. Flowchart',
                           [   (   'p',
                                   'The flow charts in §3.4 of the report and the diagram in §5.1.1 are these '
                                   'same drawings, with the branch words on the arrows.')]),
                       (   '8. Steps to Run the Project',
                           [   (   'p',
                                   'Two checks are worth running before a review: GET /health, which states '
                                   'which storage is live, and the test suites, backend pytest and the '
                                   'client’s node test, which need no credentials and no network.')]),
                       (   '9. Output / Graph / Observations',
                           [   (   'p',
                                   'A first run should show: the calendar populated with sample activities on '
                                   'an empty database, a risk score with its reason sentences on every open '
                                   'task, one notification per activity.')]),
                       (   '10. Project Outcome',
                           [   (   'b',
                                   [   'CO 1:- Apply: identify and propose solutions to complex engineering '
                                       'problems of industry and society.',
                                       'CO 2:-Evaluate: critically evaluate alternate assumptions, approaches, '
                                       'procedures and trade-offs.',
                                       'CO 3:-Apply: apply engineering knowledge for the design and '
                                       'development of systems in an ethical and eco-friendly manner, as a '
                                       'member or leader of a team.',
                                       'CO 4:-Analyze: analyse the system and communicate the inferences in '
                                       'written and oral form.',
                                       'CO 5:-Create: innovate, design and develop systems that address real '
                                       'problems, and keep learning after the project ends.'])]),
                       (   '11. PO and PSO Mapping',
                           [   (   'p',
                                   'The mapping of those outcomes to the programme outcomes and the programme '
                                   'specific outcomes is Table 8.1 of the report, to be completed with the '
                                   'guide before binding.')]),
                       (   '12. Future Scope',
                           [   (   'p',
                                   'Four things are ready to be built on top of what is here: identifiers '
                                   'instead of display names at the identity edges, more than one department '
                                   'per deployment, a checker that vetoes a score, and the attendance sheet as '
                                   'a record of its own.')]),
                       (   '13. Limitations',
                           [   (   'p',
                                   "The system is one department's shape of a workflow. There is no mobile "
                                   'application, no offline editing, no timetable constraint solver, and no '
                                   'attestation of an uploaded file.')]),
                       (   '14. Achievement Details',
                           [   (   'b',
                                   [   'Best paper award details - none to report for this semester.',
                                       'Competition winner or runner-up details - the institute round entry, '
                                       'certificate in Appendix IV.',
                                       'Consultancy details - none.'])]),
                       (   '15. Privacy note for users',
                           [   (   'p',
                                   'What is stored about a person is their name, their institute e-mail '
                                   'address, their role, their department and the work they own.')])],
    'abbreviations': [   ['API', 'Application Programming Interface'],
                         ['API key', 'The credential that lets a program call a paid service'],
                         ['bcrypt', 'The password hashing function used for stored credentials'],
                         ['CSV', 'Comma Separated Values'],
                         ['CRUD', 'Create, Read, Update and Delete'],
                         ['DBMS', 'Database Management System'],
                         ['DFD', 'Data Flow Diagram'],
                         ['DTE', 'Directorate of Technical Education, Maharashtra'],
                         ['ERP', 'Enterprise Resource Planning (software)'],
                         ['FastAPI', 'The Python web framework used for the server'],
                         ['Firestore', 'Cloud Firestore, the document database used here'],
                         ['HOD', 'Head of Department'],
                         ['HTML', 'HyperText Markup Language'],
                         ['iCal / RFC 5545', 'The calendar file format used by the export'],
                         ['ISO 8601', 'The date notation YYYY-MM-DD'],
                         ['JSON', 'JavaScript Object Notation']],
    'references': {   'Papers': [   'Academic Affairs Management System (AAMS) for Educational Institutions '
                                    'Using MERN Stack, International Journal of Creative Research Thoughts, '
                                    'vol. 13, no. 10, Dec. 2025.',
                                    'V. Velasquez-Angamarca and D. Arce-Cuesta, A Formal Document Approval '
                                    'Workflow for Business Process in Higher Education Institutions, in '
                                    'Lecture Notes in Networks and Systems, vol. 1747, Springer, 2026, doi: '
                                    '10.1007/978-3-032-12879-9_8.',
                                    'O. Wijerathne, A. Nimasha and D. Fernando, ScheduleMe: Multi-Agent '
                                    'Calendar Assistant, in PACLIC 2025, arXiv:2509.25693.',
                                    'S. Ohly and L. Bastin, Effects of Task Interruptions Caused by '
                                    'Notifications from Communication Applications on Strain and Performance, '
                                    'Journal of Occupational Health, vol. 65, no. 1, art. e12408, 2023, doi: '
                                    '10.1002/1348-9585.12408.',
                                    'C. Laurence et al., The Effect of WhatsApp-Based Reminders on Enhancing '
                                    'Knowledge and Adherence to Weekly Iron-Folic Acid Supplementation Among '
                                    'Adolescent Girls in Maluku, Indonesia, Frontiers in Digital Health, vol. '
                                    '7, art. 1542006, 2025, doi: 10.3389/fdgth.2025.1542006.',
                                    'A. L. Joseph, E. M. Borycki and A. W. Kushniruk, Alert Fatigue and Errors '
                                    'Caused by Technology: A Scoping Review and Introduction to the Flow of '
                                    'Cognitive Processing Model, Knowledge Management and E-Learning, vol. 13, '
                                    'no. 4, pp. 500-521, 2021, doi: 10.34105/j.kmel.2021.13.027.',
                                    'F. Doshi-Velez and B. Kim, Towards a Rigorous Science of Interpretable '
                                    'Machine Learning, arXiv:1702.08608, 2017.',
                                    'Z. Ji, N. Lee, F. Frieske et al., Survey of Hallucination in Natural '
                                    'Language Generation, ACM Computing Surveys, vol. 55, no. 12, art. 248, '
                                    '2023, doi: 10.1145/3571730.',
                                    'A. Adamu, Online Clearance System, FUDMA Journal of Sciences, vol. 6, no. '
                                    '2, pp. 283-291, Apr. 2022, doi: 10.33003/fjs-2022-0602-1756.',
                                    'A. Kulkarni and N. Deshpande, “Workflow Automation in Academic '
                                    'Administration: A Case Study of Document Movement in Universities”, '
                                    'International Journal of Creative Research Thoughts, 13(6), 2025.',
                                    'Y. Irawan, F. B. Suryani, S. Wanabuliandari and S. A. Muzid, System '
                                    'Usability Scale Model in Evaluating Internal Quality Audit Systems for '
                                    'Accreditation Process Optimization, Journal of Artificial Intelligence '
                                    'and Cybernetics, vol. 9, no. 2, pp. 511-516, 2025, doi: '
                                    '10.30871/jaic.v9i2.9210.'],
                      'Websites': [   'Firebase, Cloud Firestore documentation, '
                                      'https://firebase.google.com/docs/firestore, accessed 2026.',
                                      'FastAPI documentation, https://fastapi.tiangolo.com/, accessed 2026.',
                                      'React documentation, https://react.dev/, accessed 2026.',
                                      'P. Wadekar, A. Gupta, T. Beer and T. Kesharwani, Hiera_Sync: HieraSync '
                                      'AI source repository with the tests, the measurement scripts and this '
                                      'report, GitHub, https://github.com/Parthwadekar40/Hiera_Sync, 2026.'],
                      'Books/Articles': [   'M. Fowler, “Patterns of Enterprise Application Architecture”, '
                                            'Addison-Wesley, 2002.',
                                            'L. Bass, P. Clements and R. Kazman, “Software Architecture in '
                                            'Practice”, 4th ed., Addison-Wesley, 2021.']}}
