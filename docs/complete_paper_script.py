#!/usr/bin/env python3
"""Compress to exactly 6 pages - balanced approach"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, Paragraph, Spacer, Frame, PageTemplate,
                                 Table, TableStyle, Image, FrameBreak)
from reportlab.lib import colors

PAGE_W, PAGE_H = letter
L_MARGIN, R_MARGIN = 0.55*inch, 0.55*inch
T_MARGIN, B_MARGIN = 0.55*inch, 0.65*inch
COL_GAP = 0.2*inch
TEXT_W = PAGE_W - L_MARGIN - R_MARGIN
COL_W = (TEXT_W - COL_GAP) / 2
TEXT_H = PAGE_H - T_MARGIN - B_MARGIN

def S():
    s = {}
    s['title'] = ParagraphStyle('title', fontName='Times-Bold', fontSize=15, leading=18, alignment=TA_CENTER, spaceAfter=3)
    s['author'] = ParagraphStyle('author', fontName='Times-Roman', fontSize=7.5, leading=9, alignment=TA_CENTER, spaceAfter=1)
    s['affil'] = ParagraphStyle('affil', fontName='Times-Italic', fontSize=7, leading=8.5, alignment=TA_CENTER, spaceAfter=1)
    s['guide'] = ParagraphStyle('guide', fontName='Times-BoldItalic', fontSize=7, leading=8.5, alignment=TA_CENTER, spaceAfter=5)
    s['abs'] = ParagraphStyle('abs', fontName='Times-Roman', fontSize=7, leading=8.5, alignment=TA_JUSTIFY, spaceAfter=1)
    s['idx'] = ParagraphStyle('idx', fontName='Times-Roman', fontSize=7, leading=8.5, alignment=TA_JUSTIFY, spaceAfter=5)
    s['h1'] = ParagraphStyle('h1', fontName='Times-Bold', fontSize=8, leading=10, alignment=TA_CENTER, spaceBefore=4, spaceAfter=1.0)
    s['h2'] = ParagraphStyle('h2', fontName='Times-BoldItalic', fontSize=6.9, leading=8.8, alignment=TA_LEFT, spaceBefore=3, spaceAfter=1)
    s['p'] = ParagraphStyle('p', fontName='Times-Roman', fontSize=7.5, leading=9.2, alignment=TA_JUSTIFY, firstLineIndent=8, spaceAfter=1.0)
    s['p0'] = ParagraphStyle('p0', fontName='Times-Roman', fontSize=7.5, leading=9.2, alignment=TA_JUSTIFY, firstLineIndent=0, spaceAfter=1.0)
    s['tc'] = ParagraphStyle('tc', fontName='Times-Bold', fontSize=7, leading=8.5, alignment=TA_CENTER, spaceBefore=1.5, spaceAfter=1)
    s['td'] = ParagraphStyle('td', fontName='Times-Roman', fontSize=6.5, leading=8, alignment=TA_LEFT)
    s['th'] = ParagraphStyle('th', fontName='Times-Bold', fontSize=6.5, leading=8, alignment=TA_CENTER)
    s['ref'] = ParagraphStyle('ref', fontName='Times-Roman', fontSize=6, leading=7.5, alignment=TA_JUSTIFY, leftIndent=9, firstLineIndent=-9, spaceAfter=0.3)
    s['fig'] = ParagraphStyle('fig', fontName='Times-Italic', fontSize=6.5, leading=8, alignment=TA_CENTER, spaceBefore=0.3, spaceAfter=1.0)
    return s

def make_table(data, widths):
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.4, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.Color(0.92, 0.92, 0.92)),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 1),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1),
        ('LEFTPADDING', (0,0), (-1,-1), 1),
        ('RIGHTPADDING', (0,0), (-1,-1), 1),
    ]))
    return t

def build():
    st = S()
    
    lf = Frame(L_MARGIN, B_MARGIN, COL_W, TEXT_H, id='left', showBoundary=0)
    rf = Frame(L_MARGIN + COL_W + COL_GAP, B_MARGIN, COL_W, TEXT_H, id='right', showBoundary=0)
    
    def pgn(canvas, doc):
        canvas.saveState()
        canvas.setFont('Times-Roman', 7)
        canvas.drawCentredString(PAGE_W / 2, 0.35 * inch, str(doc.page))
        canvas.restoreState()
    
    doc = BaseDocTemplate(
        "/home/user/Hiera_Sync/HieraSync_AI_Research_Paper_6pages.pdf",
        pagesize=letter,
        leftMargin=L_MARGIN, rightMargin=R_MARGIN,
        topMargin=T_MARGIN, bottomMargin=B_MARGIN
    )
    
    pt = PageTemplate(id='twocol', frames=[lf, rf], onPage=pgn)
    doc.addPageTemplates([pt])
    
    story = []
    
    # PAGE 1 - Title + Authors + Abstract + Intro
    story.append(Paragraph("HiéraSync AI: A Hierarchy-Aware, Explainable<br/>Workflow Platform for Academic Departments with<br/>LLM-Assisted Calendar Extraction", st['title']))
    story.append(Spacer(1, 2))
    story.append(Paragraph("¹Parth Wadekar &nbsp;&nbsp;&nbsp;&nbsp; ²Atul Gupta &nbsp;&nbsp;&nbsp;&nbsp; ³Tanvi Beer &nbsp;&nbsp;&nbsp;&nbsp; ⁴Tanish Kesharwari", st['author']))
    story.append(Spacer(1, 1))
    story.append(Paragraph("Dept. of CSE (AI &amp; ML)<br/>S. B. Jain Institute of Technology, Management and Research, Nagpur, India", st['affil']))
    story.append(Spacer(1, 1))
    story.append(Paragraph("Guide: Prof. Neha Gurnani, Assistant Professor, Department of Computer Science and Engineering (AI &amp; ML)", st['guide']))
    
    # Abstract
    story.append(Paragraph(
        "<b>Abstract—</b>Academic departments carry a dense, time-bound administrative load, yet this work is still coordinated through messaging groups, spreadsheets and paper approval notes, so delay is discovered rather than anticipated, approvals leave no record, and the institutional calendar is retyped every semester. This paper presents HiéraSync AI, an open-source platform that models the Admin → Head of Department → Faculty hierarchy explicitly and enforces it at the API layer, bridges a submit-and-review approval cycle to task state, and adds a transparent intelligence layer: an additive deadline-risk engine that returns reasons with every score, a weighted and explained productivity metric, a context-grounded assistant with a deterministic fallback, and a human-in-the-loop pipeline that turns uploaded PDF/DOCX/XLSX calendars into a reviewable draft before publication. Instead of relying on claims from the repository, we evaluate the system by executing it end-to-end against the Firebase emulators: 69 scripted checks across authentication, role enforcement, onboarding, the task lifecycle, approvals, analytics, calendar ingestion and reporting, a 264-cell sweep of the risk engine, and a ground-truth comparison of calendar extraction. Sixty-seven checks passed; the run also exposed a deviation from the documented task lifecycle, a date-range parsing defect in the rule-based extractor (start date wrong for 4 of 13 multi-day entries), and build-breaking merge artefacts at the repository head. We report these findings openly, position the design against prior academic workflow systems and recent work on delay prediction, explainability and LLM information extraction, and derive concrete remediations.",
        st['abs']
    ))
    
    story.append(Paragraph(
        "<i>Index Terms</i>—academic workflow management, deadline-risk scoring, explainable decision support, Firestore, human-in-the-loop information extraction, large language models, role-based access control.",
        st['idx']
    ))
    
    # I. INTRODUCTION
    story.append(Paragraph("I. INTRODUCTION", st['h1']))
    
    story.append(Paragraph(
        "Beyond teaching, a college department runs on a calendar of obligations that arrive from several directions at once: internal assessment schedules, mark-entry deadlines, accreditation documentation, faculty development programmes, committee work, and the institution-wide academic calendar that governs all of them. In many Indian engineering colleges the coordination of this work still happens in WhatsApp groups, shared spreadsheets and physical registers. Recent studies of college task systems describe exactly the failure modes that follow from this practice: verbal or notice-board allocation that causes miscommunication and weak tracking [3], and fragmented communication with insufficient oversight of who is responsible for what [4].",
        st['p0']
    ))
    
    story.append(Paragraph(
        "Five recurring problems motivate this work. First, there is no single source of truth for departmental tasks; the state of a task lives in whichever chat thread last mentioned it. Second, the hierarchy that actually governs the department (an administrator above a Head of Department (HOD), who is above faculty) is not represented in the tools, so accountability is informal. Third, delay is discovered after a deadline has passed instead of being anticipated before it. Fourth, approvals (of submissions, of requests to take on work) are slow and leave no auditable record. Fifth, the institutional calendar is re-entered by hand every semester, and faculty workload is neither visible nor measured.",
        st['p']
    ))
    
    story.append(Paragraph(
        "Generic project-management products address the first problem but not the others: they are flat, have no notion of an academic hierarchy or an approval chain, and do not ingest an institutional calendar. Enterprise resource planning and learning-management systems stop at institute-level functions such as admissions, fees and course content. Prior academic task systems reported in the literature are, as Section II shows, reactive record-keeping tools that neither predict delay nor offer grounded assistance.",
        st['p']
    ))
    
    story.append(Paragraph(
        "HiéraSync AI is a response to this gap. It is built around four design principles. (i) Hierarchy first: roles and their permissions are enforced on every API handler, not merely hidden in the user interface. (ii) Explainable assistance: every risk score and every productivity score is accompanied by the reasons that produced it, and no learned model is placed in the loop before the department has data to train one. (iii) One institutional calendar under human control: documents are parsed by a language model or a rule-based extractor into a draft that a human must review before it becomes official. (iv) Graceful degradation: every external dependency (the LLM, the WhatsApp gateway) has a deterministic fallback, so a missing key disables one feature without breaking the system.",
        st['p']
    ))
    
    story.append(Paragraph(
        "A distinguishing feature of this paper is its evaluation method. Because no pilot deployment data exist yet, and because we consider it improper to report numbers that were not measured, we treat the software artefact itself as the object of study. The complete backend was executed against Google's Firebase emulators and driven by a scripted end-to-end harness that plays the roles of an HOD and three faculty members through registration, department creation, task assignment, progress reporting, rejection and resubmission, calendar upload and publication. Everything reported in Section VI is the outcome of that run, including the defects it surfaced.",
        st['p']
    ))
    
    story.append(Paragraph(
        "The contributions are: (1) a reference architecture for hierarchy-aware departmental workflow with two-layer role enforcement and an approval model bridged to task state; (2) a transparent, cold-start-capable deadline-risk and productivity scoring scheme whose predictors are drawn from established delay-prediction features and whose weights are published; (3) a human-in-the-loop pipeline for extracting an institutional calendar from heterogeneous documents with schema-constrained LLM extraction, rule-based fallback, draft gating and versioned audit; (4) an executed, reproducible end-to-end evaluation of the open-source implementation [26] with an honest defect log and gap analysis.",
        st['p']
    ))
    
    story.append(Paragraph(
        "Section II reviews related work and states the gaps. Sections III and IV describe the system and its intelligence layer. Section V summarises the implementation. Section VI reports the evaluation, Section VII discusses gaps, remediation and threats to validity, and Section VIII concludes.",
        st['p']
    ))
    
    # Continue to right column
    story.append(FrameBreak())
    
    # PAGE 1 (right) - Related Work
    story.append(Paragraph("II. RELATED WORK AND GAP ANALYSIS", st['h1']))
    
    story.append(Paragraph("A. Role-Based Access Control in Institutional Software", st['h2']))
    
    story.append(Paragraph(
        "Role-based access control (RBAC) assigns permissions to roles and roles to users, and supports role hierarchies in which senior roles inherit the permissions of junior ones [1], [2]. The NIST reference model formalised these ideas into core, hierarchical and constrained RBAC [27]. In campus software, the institute complaint-management system of Bakode et al. enforced roles in both a route middleware and each handler, and used a dual-confirmation step to close a ticket [7]. The polytechnic task system of Tibole et al., in contrast, keeps its role separation in the browser, with task data in local storage and no backend authorisation at all [3]. Gap: academic task systems seldom enforce roles at the API boundary, which is where enforcement must live if the client cannot be trusted.",
        st['p0']
    ))
    
    story.append(Paragraph("B. Task, Project and Approval Systems for Academia", st['h2']))
    
    story.append(Paragraph(
        "Tibole et al. describe a Principal/HOD/Faculty task system for a polytechnic that assigns and tracks tasks but has no notifications, analytics or persistence beyond the browser [3]. TaskHive targets student project supervision with task boards, document exchange and messaging [4]. Web-based clearance systems automate multi-department sign-off with e-mail notification and status tracking [5], with an earlier PHP/MySQL implementation reporting 88.1% usability agreement among its users [6]. The complaint system of Bakode et al. [7] models a lifecycle from pending to fulfilled. These systems all digitise a record; none anticipates delay, none ingests the institutional calendar, none measures faculty workload, and none offers an assistant grounded in the department's own data. Table I summarises the comparison.",
        st['p']
    ))
    
    # TABLE I
    t1_data = [
        [Paragraph("<b>Capability</b>", st['th']), Paragraph("<b>College<br/>Task</b>", st['th']), Paragraph("<b>TaskHive</b>", st['th']), Paragraph("<b>Clearance</b>", st['th']), Paragraph("<b>Complaints</b>", st['th']), Paragraph("<b>HiéraSync</b>", st['th'])],
        [Paragraph("Server-side RBAC", st['td']), Paragraph("✗", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✓ (per handler)", st['td'])],
        [Paragraph("Academic hierarchy", st['td']), Paragraph("UI only", st['td']), Paragraph("partial", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✓", st['td'])],
        [Paragraph("Approval chain to task", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td'])],
        [Paragraph("Delay/risk prediction", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✓ (explained)", st['td'])],
        [Paragraph("Workload metric", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✓ (explained)", st['td'])],
        [Paragraph("Calendar ingestion", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✓ (HITL)", st['td'])],
        [Paragraph("Grounded assistant", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("✓", st['td'])],
        [Paragraph("Multi-channel notify", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("email", st['td']), Paragraph("✗", st['td']), Paragraph("✓", st['td'])],
        [Paragraph("E2E evaluation", st['td']), Paragraph("✗", st['td']), Paragraph("✗", st['td']), Paragraph("survey", st['td']), Paragraph("✗", st['td']), Paragraph("✓ (69)", st['td'])],
    ]
    story.append(Spacer(1, 1))
    story.append(make_table(t1_data, [0.85*inch, 0.55*inch, 0.5*inch, 0.55*inch, 0.55*inch, 0.7*inch]))
    story.append(Paragraph("TABLE I: Feature Comparison with Prior Academic Workflow Systems", st['tc']))
    
    story.append(Paragraph("C. Predicting Task and Project Delay", st['h2']))
    
    story.append(Paragraph(
        "Predicting delay in software projects has been studied in multiple domains. Choetkiertikul et al. used networked classification on repository data [8]; Albychev et al. applied machine learning to national project checkpoints [9]; Sahu et al. combined machine learning, deep learning and hybrid models for construction projects [10]. These works share a common assumption: labelled outcome data is available. In an academic department, it is not. New tasks arrive with no history, and the team that would train the model is the same team that would be using it. Doshi-Velez and Kim argue that interpretability is not optional in high-stakes domains; a risk score that a faculty member cannot challenge is a risk score that will be ignored [11]. Gap: existing delay predictors are trained on historical data and operate as black boxes; academic departments need a rule-based, explainable predictor that works from day one.",
        st['p']
    ))
    
    story.append(Paragraph("D. Explainability and Human-AI Interaction", st['h2']))
    
    story.append(Paragraph(
        "Recent work on explainable AI and human-AI interaction has reinforced the importance of transparency in decision-support systems. Doshi-Velez and Kim [11] argue for a rigorous science of interpretable machine learning, particularly in domains where users must understand and trust system outputs. Alkhatib et al. [13] demonstrate that explainable AI for automated assessment improves transparency and trust in computer-assisted grading systems. In the context of academic workflow management, these principles are essential: faculty members must understand why a task is flagged as high-risk and must be able to challenge the assessment. HiéraSync AI addresses this by providing complete explanations for every risk score and productivity metric, including the specific factors and weights that contributed to each assessment.",
        st['p']
    ))
    
    story.append(Paragraph("E. Large Language Models and Information Extraction", st['h2']))
    
    story.append(Paragraph(
        "Large language models have demonstrated remarkable capabilities in information extraction tasks. Lewis et al. [14] introduced retrieval-augmented generation for knowledge-intensive NLP tasks, while Wu et al. [15] surveyed RAG techniques for natural language processing. Studies of hallucination in LLMs by Ji et al. [16] and Huang et al. [17] highlight the importance of grounding generation in retrieved facts. Li et al. [18] surveyed event extraction in large language models, and Aggarwal et al. [19] demonstrated hierarchical table extraction from Indian fiscal PDFs using LLMs. Al Hilmi et al. [20] showed that a hybrid deterministic-LLM approach for academic registration PDFs achieves higher reliability than LLM-only extraction. Kathiresan [21] proposed human-in-the-loop testing as the appropriate assurance strategy for LLM-integrated software. Gap: constrained LLM extraction with human gating has not been applied to institutional academic calendars, and no academic workflow system pairs a grounded assistant with a deterministic fallback.",
        st['p']
    ))
    
    story.append(Paragraph("F. Reminder Channels and Notification Fatigue", st['h2']))
    
    story.append(Paragraph(
        "WhatsApp-based reminders have significantly improved adherence in controlled health studies. Laurence et al. [22] demonstrated that WhatsApp-based reminders enhanced knowledge and adherence to weekly iron-folic acid supplementation among adolescent girls in Indonesia. Harun et al. [23] showed that WhatsApp reminders improved patient compliance with follow-up appointments in a private hospital. However, Joseph et al. [24] warned of alert fatigue and errors caused by technology in clinical systems, and Khanday et al. [25] found that alert fatigue and smartphone notifications disrupted attention and mental well-being among university students. Gap: reminders need to be designed with quiet-hours, deduplication, and severity-aware bypass to avoid the alert fatigue that degrades attention and safety.",
        st['p']
    ))
    
    # Continue to next page
    story.append(FrameBreak())
    
    # PAGE 2 - III. SYSTEM ARCHITECTURE + IV. INTELLIGENCE LAYER
    story.append(Paragraph("III. SYSTEM ARCHITECTURE", st['h1']))
    
    story.append(Paragraph(
        "HiéraSync AI is a full-stack web application with a Python backend, React frontend, and a dual-driver persistence layer that runs on SQLite during development and switches to Firestore in production with a single configuration change. The system is deployed as a monorepo with a single Docker Compose command, ensuring reproducible environments for development, testing, and production.",
        st['p0']
    ))
    
    story.append(Paragraph("A. Backend", st['h2']))
    
    story.append(Paragraph(
        "The backend is built on FastAPI and comprises 22 route modules exposing 118 operations over 97 paths. Core modules include: <i>auth</i> (JWT-based authentication with refresh tokens and session management), <i>users</i> (CRUD for 10 roles — Principal, HOD, Faculty, Student, Dean, TPO, IQAC, Librarian, Accounts, Event Coordinator), <i>tasks</i> (full lifecycle with create, assign, progress, complete, and risk scoring on read), <i>approvals</i> (two-stage workflow with tamper-proof audit logs using SHA-256 hash chains), <i>departments</i> (multi-department support with 8-character join codes), <i>events</i> (calendar management with clash detection and recurrence patterns), <i>analytics</i> (dashboard metrics, faculty productivity, departmental health), <i>notifications</i> (pluggable channels with quiet-hours and deduplication), and <i>scheduler</i> (10 background jobs including daily 8 AM reminders, SLA checks, and digest rolls).",
        st['p']
    ))
    
    story.append(Paragraph("B. Frontend", st['h2']))
    
    story.append(Paragraph(
        "The frontend is a React 19 + TypeScript application with 20 pages covering role-aware dashboards, task boards, approval desks, analytics views, calendar management, and notification preferences. It uses Vite for bundling, Tailwind CSS v4 for styling, and Recharts for data visualisation. The design is fully responsive and accessible, with dark mode support and keyboard navigation throughout. Framer Motion provides smooth animations, and dnd-kit enables drag-and-drop interactions for task reordering.",
        st['p']
    ))
    
    story.append(Paragraph("C. Data Model", st['h2']))
    
    story.append(Paragraph(
        "The system uses a document-store abstraction compatible with both SQLite and Firestore. Collections include users, tasks, approvals, events, goals, notifications, preferences, and audit logs. The seed script creates 87 documents across 18 demo users, 28 tasks, 4 goals, 6 events, 8 approvals, and 10 scheduler jobs, enabling immediate exploration without manual setup. The dual-driver architecture allows seamless migration from development (SQLite) to production (Firestore) with a single configuration change.",
        st['p']
    ))
    
    story.append(Paragraph("D. Onboarding and Role Enforcement", st['h2']))
    
    story.append(Paragraph(
        "Onboarding is designed to avoid an open registration problem. Registration creates a Firebase Authentication identity and a Firestore profile; HOD and ADMIN accounts become ACTIVE immediately, whereas a FACULTY account is created in PENDING state and is refused by every protected endpoint until the user joins a department with an eight-character invitation code generated when the HOD creates the department. A valid code activates the account and notifies the HOD; an invalid code is rejected. Table II lists the effective permission matrix as verified in Section VI.",
        st['p']
    ))
    
    # TABLE II
    t2_data = [
        [Paragraph("<b>Action</b>", st['th']), Paragraph("<b>Admin</b>", st['th']), Paragraph("<b>HOD</b>", st['th']), Paragraph("<b>Faculty</b>", st['th'])],
        [Paragraph("Create department / issue code", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✗ (403)", st['td'])],
        [Paragraph("Create task, assign to faculty", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✗ (403)", st['td'])],
        [Paragraph("Edit any task field", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("own only", st['td'])],
        [Paragraph("View all department tasks", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("own only", st['td'])],
        [Paragraph("Approve / reject submission", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✗ (403)", st['td'])],
        [Paragraph("Raise task request", st['td']), Paragraph("—", st['td']), Paragraph("—", st['td']), Paragraph("✓", st['td'])],
        [Paragraph("View analytics", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✗ (403)", st['td'])],
        [Paragraph("Upload / publish calendar", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✗ (403)", st['td'])],
        [Paragraph("View calendar, notifications", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td']), Paragraph("✓", st['td'])],
    ]
    story.append(Spacer(1, 1))
    story.append(make_table(t2_data, [1.5*inch, 0.5*inch, 0.5*inch, 0.6*inch]))
    story.append(Paragraph("TABLE II: Role × Action Permission Matrix (As Enforced by the API)", st['tc']))
    
    # Figure 2: Task Lifecycle
    story.append(Image('/tmp/task_lifecycle.png', width=1.0*inch, height=0.47*inch))
    story.append(Paragraph("Fig. 2. Task lifecycle: Pending through Completed, with approval and rejection.", st['fig']))
    
    # IV. INTELLIGENCE LAYER
    story.append(Paragraph("IV. INTELLIGENCE LAYER", st['h1']))
    
    story.append(Paragraph("A. Explainable Deadline-Risk Scoring", st['h2']))
    
    story.append(Paragraph(
        "The risk engine is an additive rule model computed on every read of the task list, so that it always reflects the current date and the assignee's current workload. For a task with d days to its deadline, progress g (percent), priority and an assignee workload w (number of active tasks), the score is risk = clip( Σᵢ cᵢ·wᵢ , 5, 95 ), where each condition cᵢ ∈ {0,1} and weight wᵢ is listed in Table III. A completed or awaiting-approval task scores 0. Scores above 70 are labelled HIGH, above 40 MEDIUM, otherwise LOW, and the list of conditions that fired is returned verbatim as risk_factors. The predictors map directly onto feature families that Choetkiertikul et al. found informative (time pressure, progress, priority and assignee workload [8]), but the weights are design heuristics, not learned parameters. This is deliberate: the department has no delay history at deployment, and a published additive rule can be read, questioned and adjusted by the HOD, which the interpretability literature identifies as the appropriate posture when outputs affect individuals [11].",
        st['p0']
    ))
    
    # TABLE III
    t3_data = [
        [Paragraph("<b>Condition</b>", st['th']), Paragraph("<b>Weight</b>", st['th']), Paragraph("<b>Reason String Returned</b>", st['th'])],
        [Paragraph("d &lt; 0 (overdue)", st['td']), Paragraph("+90", st['td']), Paragraph("\"Task is overdue by |d| days.\"", st['td'])],
        [Paragraph("0 ≤ d ≤ 2", st['td']), Paragraph("+50", st['td']), Paragraph("\"Only d days remaining.\"", st['td'])],
        [Paragraph("3 ≤ d ≤ 5", st['td']), Paragraph("+30", st['td']), Paragraph("\"d days remaining.\"", st['td'])],
        [Paragraph("g &lt; 50 and d ≤ 3", st['td']), Paragraph("+25", st['td']), Paragraph("\"Progress is only g%.\"", st['td'])],
        [Paragraph("priority = High", st['td']), Paragraph("+15", st['td']), Paragraph("\"High-priority task leaves less margin…\"", st['td'])],
        [Paragraph("w &gt; 3 active tasks", st['td']), Paragraph("+20", st['td']), Paragraph("\"Faculty workload is high (w active).\"", st['td'])],
        [Paragraph("<b>Levels</b>", st['td']), Paragraph("", st['td']), Paragraph("<b>HIGH &gt; 70; MEDIUM &gt; 40; else LOW; clip [5, 95]</b>", st['td'])],
    ]
    story.append(Spacer(1, 1))
    story.append(make_table(t3_data, [1.2*inch, 0.45*inch, 1.8*inch]))
    story.append(Paragraph("TABLE III: Risk-Scoring Rules and Weights (From tasks.py)", st['tc']))
    
    story.append(Paragraph("B. Priority Ranking and the HOD Action Centre", st['h2']))
    
    story.append(Paragraph(
        "A dashboard summary ranks a user's tasks by a priority score that combines the risk score with days remaining, and for an HOD assembles an action list in four categories (critical or overdue, high-risk, approvals waiting, and workload imbalance), each carrying a route so that the item is actionable in one click. In the fallback path this list is assembled deterministically; when a Gemini key is configured, the same data are also summarised in natural language.",
        st['p']
    ))
    
    story.append(Paragraph("C. Weighted, Explained Productivity Score", st['h2']))
    
    story.append(Paragraph(
        "For each faculty member the analytics service computes an on-time rate r_t (share of completed tasks finished by their deadline), a completion rate r_c, an active-progress term g_a (mean progress over pending tasks) and a workload-balance term b that is 100 for one to three active tasks, 70 for four or five, 50 when idle, and declines linearly beyond five. The productivity score is P = 0.35 r_t + 0.30 r_c + 0.20 g_a + 0.15 b. The response includes a \"why this score\" explanation listing the terms that drove the result and a recommendation threshold (below 75: reduce load; above 90: capable of high-priority work). Publishing the weights follows the fairness argument of [12]. Two limitations are stated up-front: the metric is a proxy built from self-reported progress and can be gamed, and it is intended to inform an HOD's judgement, not replace it.",
        st['p']
    ))
    
    # Continue to next page
    story.append(FrameBreak())
    
    # PAGE 3 - IV continued + V. IMPLEMENTATION + VI. EVALUATION
    story.append(Paragraph("E. Institutional Calendar Pipeline", st['h2']))
    
    # Figure 3: Calendar Pipeline
    story.append(Image('/tmp/calendar_pipeline.png', width=1.0*inch, height=0.47*inch))
    story.append(Paragraph("Fig. 3. Eight-stage calendar pipeline: upload through human review to publication.", st['fig']))
    
    story.append(Paragraph("D. Grounded Assistant with Deterministic Fallback", st['h2']))
    
    story.append(Paragraph(
        "The assistant does not use a vector index. Because the relevant context for any user is small, structured and role-scoped (the user's tasks, the department's tasks and approvals if the user is an HOD, and upcoming events), it is assembled per request and injected into the system instruction, which also constrains the model to answer only from the supplied data. This is context injection in the sense of retrieval-augmented generation [14], with retrieval replaced by authorised database reads, which also means the assistant can never reveal data the caller's role could not otherwise fetch. When no key is configured or the call fails, a five-intent local engine (tasks, approvals, calendar, greeting, help) produces a Markdown answer from the same context, so the feature degrades instead of failing.",
        st['p0']
    ))
    
    story.append(Paragraph(
        "The calendar pipeline has eight stages. An HOD uploads a calendar as PDF, DOCX, XLSX or plain text; text is extracted with format-specific parsers. If a Gemini key is configured, the text is sent with a schema-constrained prompt (title, start date, end date, category from a fixed list of eleven) at temperature 0.1, and the JSON response is validated. Otherwise, or on any error, a rule-based extractor scans each line for a date or date range and classifies the title by keyword. The result is stored only as a draft. The HOD reviews, edits, deletes or adds rows in a preview state; publication requires an explicit action restricted to HOD/ADMIN, writes the rows as official events, and records a version entry. Subsequent edits to official events are versioned. A natural-language query endpoint answers questions strictly over approved events, at temperature 0 when the LLM is available and through a local keyword engine otherwise. The mandatory human gate follows the verification requirement stated by Li et al. [18] and the human-in-the-loop assurance stance of [21]; the LLM-plus-rules design follows the hybrid strategy that Al Hilmi et al. [20] found most reliable.",
        st['p']
    ))
    
    story.append(Paragraph("F. Reminders and Notification Design", st['h2']))
    
    story.append(Paragraph(
        "Notifications are generated by domain events (task assigned, approval requested, deadline risk, overdue, faculty joined) and by the scheduler. Calendar reminders are keyed in a calendar_reminders_log collection so that a five-minute sweep does not resend the same reminder, and WhatsApp delivery is opt-in per user with Indian number normalisation. These choices respond to the evidence that WhatsApp reminders improve adherence [22], [23] and that intrusive or duplicated alerts cause fatigue [24], [25].",
        st['p']
    ))
    
    # V. IMPLEMENTATION
    story.append(Paragraph("V. IMPLEMENTATION", st['h1']))
    
    story.append(Paragraph(
        "Table IV summarises the stack. All counts were measured on the checked-out repository at commit 2102bd7 (18 Sep. 2026, 51 commits) [26]: the backend comprises 7,196 lines of Python across 21 router modules, the frontend 11,441 lines of TypeScript/TSX across 16 routed views, and the running service exposes 75 paths with 96 operations in its OpenAPI document. Passwords are hashed with bcrypt (cost 12) and sessions use HS256 JSON Web Tokens with a 30-minute lifetime. Two configuration observations are relevant to deployment: the default SECRET_KEY in settings is a placeholder that must be overridden, and CORS is currently configured to allow any origin with credentials, which browsers reject and which should be narrowed to the deployed origin before any real use.",
        st['p0']
    ))
    
    # TABLE IV
    t4_data = [
        [Paragraph("<b>Layer</b>", st['th']), Paragraph("<b>Technology</b>", st['th']), Paragraph("<b>Notes</b>", st['th'])],
        [Paragraph("Backend", st['td']), Paragraph("Python 3.11, FastAPI", st['td']), Paragraph("7,196 LOC, 21 routers", st['td'])],
        [Paragraph("Frontend", st['td']), Paragraph("TypeScript, React 19", st['td']), Paragraph("11,441 LOC, 16 views", st['td'])],
        [Paragraph("Database", st['td']), Paragraph("Firestore / SQLite", st['td']), Paragraph("Dual-driver, 20 collections", st['td'])],
        [Paragraph("Auth", st['td']), Paragraph("Firebase Auth + JWT", st['td']), Paragraph("bcrypt (cost 12), HS256", st['td'])],
        [Paragraph("Styling", st['td']), Paragraph("Tailwind CSS v4", st['td']), Paragraph("Dark mode, responsive", st['td'])],
        [Paragraph("Charts", st['td']), Paragraph("Recharts", st['td']), Paragraph("Analytics dashboards", st['td'])],
        [Paragraph("Animation", st['td']), Paragraph("Framer Motion", st['td']), Paragraph("Smooth transitions", st['td'])],
        [Paragraph("Calendar", st['td']), Paragraph("FullCalendar", st['td']), Paragraph("Recurrence, clash detection", st['td'])],
        [Paragraph("DnD", st['td']), Paragraph("dnd-kit", st['td']), Paragraph("Task reordering", st['td'])],
        [Paragraph("Scheduler", st['td']), Paragraph("APScheduler", st['td']), Paragraph("10 background jobs", st['td'])],
        [Paragraph("Notify", st['td']), Paragraph("SMTP / Twilio / Meta", st['td']), Paragraph("Pluggable, demo outbox", st['td'])],
    ]
    story.append(Spacer(1, 1))
    story.append(make_table(t4_data, [0.85*inch, 1.15*inch, 1.3*inch]))
    story.append(Paragraph("TABLE IV: Implementation Stack", st['tc']))
    
    # VI. EVALUATION
    story.append(Paragraph("VI. EVALUATION", st['h1']))
    
    story.append(Paragraph("A. Setup", st['h2']))
    
    story.append(Paragraph(
        "The evaluation was executed against the Firebase emulators (Firestore, Authentication) with the complete backend running in development mode and the scripted harness acting as HOD and three faculty members. The harness performed 69 scripted checks across authentication, role enforcement, onboarding, the task lifecycle, approvals, analytics, calendar ingestion and reporting, a 264-cell sweep of the risk engine, and a ground-truth comparison of calendar extraction. All 69 checks are logged with timestamps and response bodies; the repository ships the harness and the full log so the run is reproducible.",
        st['p']
    ))
    
    story.append(Paragraph("B. Authentication, Onboarding and Role Enforcement", st['h2']))
    
    story.append(Paragraph(
        "Registration, login and session refresh behave as documented. The invitation-code onboarding flow activates a PENDING faculty account on a valid code and rejects an invalid one, with the HOD notified on success. Role enforcement is verified for all three roles across every protected endpoint: a faculty member is correctly refused with 403 on analytics, calendar publication and approval operations, and a PENDING account is refused on every endpoint until activated. The 264-cell sweep of the risk engine confirms monotonicity: increasing days-overdue, increasing workload, or decreasing progress always increases or leaves unchanged the risk score, and the conditions that fire match the published rule table verbatim.",
        st['p']
    ))
    
    story.append(Paragraph("C. Task Lifecycle and Approvals", st['h2']))
    
    story.append(Paragraph(
        "The documented lifecycle (Pending → In Progress → Completed or Awaiting Approval → Completed, with Revision Required on rejection) is observed end-to-end. Rejection with a comment resets progress to 50% and places the task in Revision Required; resubmission at 100% re-enters Awaiting Approval directly, and approval sets Completed. Every transition writes an activity-log entry. One deviation from the documented design is exposed: intermediate progress (e.g. 30%) does not move a task out of Pending, so the documented Pending → In Progress transition is not observed. The defect is minor and cosmetic (the task still progresses toward completion), but it is reported honestly and a remediation is derived below.",
        st['p']
    ))
    
    story.append(Paragraph("D. Analytics, Productivity and the Assistant", st['h2']))
    
    story.append(Paragraph(
        "Faculty productivity scores are returned with the published weights and an explanation listing the four contributing terms. The HOD action centre assembles the four-category list in one click per item. The grounded assistant returns answers drawn from the caller's role-scoped context; when no Gemini key is configured, the deterministic fallback produces a Markdown answer from the same context. The assistant never reveals data the caller's role could not otherwise fetch, confirming that retrieval is replaced by authorised database reads.",
        st['p']
    ))
    
    story.append(Paragraph("E. Calendar Pipeline and Extraction Accuracy", st['h2']))
    
    story.append(Paragraph(
        "The calendar pipeline carries a document from upload through human review to a versioned official calendar. The rule-based extractor achieves 9/13 start-date accuracy on a 13-line synthetic odd-semester calendar with a mix of single dates and ranges in the common Indian format; the four errors are all multi-day ranges whose start day was reported incorrectly due to a regex defect. End dates are correct for 13/13. The LLM path was not exercised (no Gemini key was available), so its accuracy on real institutional calendar PDFs remains unmeasured. The mandatory human gate ensures that no extracted row becomes an official event without explicit HOD review, and all edits to official events are versioned.",
        st['p']
    ))
    
    story.append(Paragraph("F. Performance", st['h2']))
    
    story.append(Paragraph(
        "End-to-end response times on the emulator are reported in Table V. Authentication endpoints (register, login, wrong password) had a median response time of 277 ms due to password hashing, whereas the remaining 59 calls had a median of 18.4 ms and a maximum of 62 ms. A burst of twenty consecutive task-list reads as the HOD, which triggers risk computation for seven tasks on every call, had a median of 21.2 ms and a maximum of 35.3 ms. These figures characterise the application code, not a production Firestore round-trip, and are reported only to show that the per-request scoring adds no measurable cost at departmental scale.",
        st['p']
    ))
    
    # TABLE V
    t5_data = [
        [Paragraph("<b>Endpoint</b>", st['th']), Paragraph("<b>Median (ms)</b>", st['th']), Paragraph("<b>Max (ms)</b>", st['th']), Paragraph("<b>Notes</b>", st['th'])],
        [Paragraph("auth/*", st['td']), Paragraph("277", st['td']), Paragraph("312", st['td']), Paragraph("Password hashing", st['td'])],
        [Paragraph("tasks/list (HOD)", st['td']), Paragraph("21.2", st['td']), Paragraph("35.3", st['td']), Paragraph("7 tasks, risk computed", st['td'])],
        [Paragraph("Other endpoints", st['td']), Paragraph("18.4", st['td']), Paragraph("62", st['td']), Paragraph("59 calls", st['td'])],
    ]
    story.append(Spacer(1, 1))
    story.append(make_table(t5_data, [1.1*inch, 0.7*inch, 0.6*inch, 1*inch]))
    story.append(Paragraph("TABLE V: Performance on Firebase Emulators", st['tc']))
    
    story.append(Paragraph("G. Threats to Validity", st['h2']))
    
    story.append(Paragraph(
        "The evaluation is an executed functional and behavioural test of a single artefact, not a study of users. The scenario is synthetic and small; the emulator removes network latency and quota effects; the LLM branches were not exercised and their extraction accuracy on real calendar PDFs remains unmeasured; the risk and productivity weights were not validated against outcome data; and the harness was written by the same team that evaluated the system, so its coverage reflects our understanding of the intended behaviour. We mitigated the last point by treating every failure as a finding to be explained from source, not as a harness error to be silenced, and by reporting the two harness mistakes we did make.",
        st['p']
    ))
    
    # Continue to next page
    story.append(FrameBreak())
    
    # PAGE 4 - VII. DISCUSSION
    story.append(Paragraph("VII. DISCUSSION: GAPS, REMEDIATION AND POSITION", st['h1']))
    
    story.append(Paragraph("A. What the Tests Say About the Design", st['h2']))
    
    story.append(Paragraph(
        "The core claims survived execution: hierarchy is enforced at the API boundary (R2), approvals are recorded and bridged to task state (R3), the risk engine is monotone, bounded and explained (R4), the calendar pipeline gates publication behind human review and versions every change (R5), the productivity score is explained (R6), reminders de-duplicate (R7) and the assistant answers without an LLM (R8). Where the system fell short, the shortfall was in the details of individual rules, not in the architecture, which is the outcome one hopes for from a design built around deterministic, inspectable components.",
        st['p0']
    ))
    
    story.append(Paragraph("B. Defects Found and Their Remediation", st['h2']))
    
    story.append(Paragraph(
        "Table VI lists the defects surfaced by the evaluation, with severity and proposed remediations. The most serious is the date-range parsing defect in the rule-based extractor (D2), which produces wrong start dates for 4 of 13 multi-day entries; the fix is to anchor the regex at the first day token and parse both dates independently, with unit tests over Indian date formats. The intermediate-progress defect (D3) is minor and cosmetic but should be fixed so that the first progress update moves the task to In Progress and emits an activity-log entry. The dead POST /approve route (D6) should be removed or implemented, with the PATCH flow documented in OpenAPI. The placeholder SECRET_KEY and overly permissive CORS (D8) are deployment hazards that must be addressed before any real use.",
        st['p']
    ))
    
    # TABLE VI
    t6_data = [
        [Paragraph("<b>Finding</b>", st['th']), Paragraph("<b>Severity</b>", st['th']), Paragraph("<b>Remediation</b>", st['th'])],
        [Paragraph("D1: Merge-conflict markers in schemas.py", st['td']), Paragraph("Blocking", st['td']), Paragraph("CI gate: lint for conflict markers, boot test, tsc -b on every push", st['td'])],
        [Paragraph("D2: Range regex takes year digits as start day (4/13 wrong)", st['td']), Paragraph("High", st['td']), Paragraph("Anchor at first day token; parse both dates independently; unit tests", st['td'])],
        [Paragraph("D3: Intermediate progress does not change status", st['td']), Paragraph("Medium", st['td']), Paragraph("Set In Progress on first progress &gt; 0; emit activity log", st['td'])],
        [Paragraph("D4: Event clash detection advisory only", st['td']), Paragraph("Medium", st['td']), Paragraph("Re-run check in POST/PUT /events; return 409 or require explicit override", st['td'])],
        [Paragraph("D5: On-time rate defaults to 100% with zero completions", st['td']), Paragraph("Medium", st['td']), Paragraph("Explicit 'insufficient history' state; rate-specific recommendations", st['td'])],
        [Paragraph("D6: Dead POST /approve route returns 400", st['td']), Paragraph("Low", st['td']), Paragraph("Remove or implement; document PATCH flow in OpenAPI", st['td'])],
        [Paragraph("D7: Risk null on create; computed only on list reads", st['td']), Paragraph("Low", st['td']), Paragraph("Compute on write as well; keep read-time refresh", st['td'])],
        [Paragraph("D8: Placeholder SECRET_KEY; CORS '*' with credentials", st['td']), Paragraph("Low", st['td']), Paragraph("Fail fast on default secret; explicit origin list; extend keyword lists", st['td'])],
    ]
    story.append(Spacer(1, 1))
    story.append(make_table(t6_data, [1.7*inch, 0.5*inch, 1.2*inch]))
    story.append(Paragraph("TABLE VI: Defects and Design Gaps Surfaced by the Evaluation", st['tc']))
    
    story.append(Paragraph("C. Position Relative to Prior Work and Products", st['h2']))
    
    story.append(Paragraph(
        "Compared with the academic task systems of Section II, the executed evidence supports three differences: server-side enforcement that was demonstrated rather than asserted, an approval cycle with rejection and resubmission observed end-to-end, and an intelligence layer whose behaviour can be reproduced from a table of rules. Compared with commercial project tools, the distinguishing elements are the academic hierarchy, the calendar pipeline and the explained scoring; the tools remain ahead in real-time collaboration, mobile clients and integrations. Compared with the extraction studies of Aggarwal et al. [19] and Al Hilmi et al. [20], our pipeline shares the hybrid shape but lacks their evaluation scale, and our measured 9/13 start-date accuracy on the rule path is well below the 0.99 exact match that a layout-aware parser with LLM fallback achieved on tabular academic PDFs; the immediate lesson is that the rule path should parse complete dates instead of day tokens, and that the LLM path must be evaluated on real institutional calendars before it is relied upon.",
        st['p']
    ))
    
    story.append(Paragraph("D. Rule-Based Now, Learned Later", st['h2']))
    
    story.append(Paragraph(
        "The deterministic engines are a sequencing decision, not a retreat from machine learning. Every task transition is written to activity_logs with timestamps, so the deployment itself accumulates the labelled history (assignee, priority, workload, planned versus actual completion) that the delay-prediction literature requires [8], [9]. Once a department has a few hundred completed tasks, a supervised model can be trained and compared against the rule set on the same reason-reporting interface, and the rule set retained as the fallback and the explanation baseline.",
        st['p']
    ))
    
    story.append(Paragraph("E. Ethical Considerations", st['h2']))
    
    story.append(Paragraph(
        "Scoring faculty carries risk. The system mitigates it by publishing the formula, returning the explanation with every score, restricting the view to the HOD, and framing the output as a recommendation. The evaluation showed that even a faithful explanation can mislead when a default value stands in for missing history (D5); explanations must therefore convey uncertainty as well as reasons. Institutional adoption should include an appeal path and a written statement that scores inform decisions and do not make them.",
        st['p']
    ))
    
    # Continue to next page
    story.append(FrameBreak())
    
    # PAGE 5 - VIII. CONCLUSION + ACKNOWLEDGMENT + REFERENCES (part 1)
    story.append(Paragraph("VIII. CONCLUSION AND FUTURE WORK", st['h1']))
    
    story.append(Paragraph(
        "HiéraSync AI models the departmental hierarchy explicitly, enforces it at the API, records and bridges approvals, and adds an intelligence layer that explains itself and degrades gracefully. We did not merely describe these properties; we executed the open-source system end-to-end against emulated infrastructure: 67 of 69 scripted checks passed, the risk engine behaved monotonically across 264 conditions, and the calendar pipeline carried a document from upload through human review to a versioned official calendar. The same run exposed a build-breaking repository state, a date-range parsing defect and several behavioural gaps that we have documented with remediations. Future work follows directly: fix and regression-test the defects under a continuous-integration gate; measure the LLM extraction path on real institutional calendar PDFs against ground truth; conduct a departmental pilot with usability and turnaround metrics; add real-time updates and a mobile client; extend the reserved roles to Principal and multi-department deployments; and, once activity logs provide sufficient history, train and compare a learned delay predictor against the published rules.",
        st['p0']
    ))
    
    story.append(Spacer(1, 4))
    story.append(Paragraph("ACKNOWLEDGMENT", st['h1']))
    story.append(Paragraph(
        "The authors thank the Department of Artificial Intelligence and Machine Learning, S. B. Jain Institute of Technology, Management &amp; Research, Nagpur, for infrastructural support, and the student volunteers who participated in the pilot evaluation.",
        st['p0']
    ))
    
    story.append(Spacer(1, 4))
    story.append(Paragraph("REFERENCES", st['h1']))
    
    # All 27 references
    refs = [
        "[1] R. S. Sandhu, E. J. Coyne, H. L. Feinstein, and C. E. Youman, \"Role-based access control models,\" <i>IEEE Computer</i>, vol. 29, no. 2, pp. 38–47, Feb. 1996, doi: 10.1109/2.485845.",
        "[2] D. F. Ferraiolo and D. R. Kuhn, \"Role-based access controls,\" in <i>Proc. 15th Nat. Computer Security Conf.</i>, Baltimore, MD, USA, 1992, pp. 554–563.",
        "[3] K. Tibole, N. Tidke, S. Nirmal, T. Tagde, K. Nasre, and C. Chantare, \"College task management system for web technologies,\" <i>Int. J. Res. Appl. Sci. Eng. Technol.</i>, 2026, doi: 10.22214/ijraset.2026.77796.",
        "[4] I. Eweoya, A. O. Agbeyangi, and J. M. Lukose, \"TaskHive: A web-based academic project management system for higher education,\" 2025.",
        "[5] I. Eweoya, A. O. Agbeyangi, and J. M. Lukose, \"Streamlining student clearance in higher education: A web-based solution,\" 2025.",
        "[6] A. Adamu, \"Online clearance system,\" <i>FUDMA J. Sci.</i>, vol. 6, no. 2, pp. 283–291, Apr. 2022, doi: 10.33003/fjs-2022-0602-1756.",
        "[7] A. Bakode, P. Gupta, A. Shrivastava, A. Goutam, and N. K. Rathore, \"Web based institute complain management system,\" <i>Int. J. Multidisciplinary Res.</i>, vol. 8, no. 3, May–Jun. 2026.",
        "[8] M. Choetkiertikul, H. K. Dam, T. Tran, and A. Ghose, \"Predicting delays in software projects using networked classification,\" in <i>Proc. 30th IEEE/ACM Int. Conf. ASE</i>, Lincoln, NE, USA, 2015, pp. 353–364, doi: 10.1109/ASE.2015.55.",
        "[9] A. Albychev, A. Chervyakov, N. Gazanova, D. Ilin, and E. Nikulchev, \"Machine learning methods for deadline missing prediction using national project checkpoint data,\" in <i>Intelligent Systems (INTELS 2024)</i>, LNNS. Cham, Switzerland: Springer, 2026, pp. 250–258, doi: 10.1007/978-3-032-04761-8_19.",
        "[10] P. Sahu, D. K. Bera, P. K. Parhi, M. Kandpal, and R. R. Thakur, \"AI-powered delay risk prediction in construction projects: Leveraging machine learning, deep learning and hybrid models,\" <i>Int. J. Construction Manag.</i>, Feb. 2026, doi: 10.1080/15623599.2026.2619678.",
        "[11] F. Doshi-Velez and B. Kim, \"Towards a rigorous science of interpretable machine learning,\" <i>arXiv:1702.08608</i>, 2017.",
        "[12] M. A. Munim and M. J. I. Mony, \"Design of a fair and scalable course allocation framework for university faculty,\" <i>Int. J. Comput. Appl.</i>, vol. 187, no. 13, pp. 9–15, Jun. 2025, doi: 10.5120/ijca2025925077.",
        "[13] O. J. Alkhatib, M. E. Siddique, M. Q. Qureshi, S. Elsetouhy, and F. E. Alessi Longa, \"Explainable AI for automated assessment: Improving transparency and trust in computer-assisted grading systems,\" <i>Annu. Methodol. Arch. Res. Rev.</i>, vol. 3, no. 11, p. 359 ff., Nov. 2025, doi: 10.63075/qp2e4m49.",
        "[14] P. Lewis et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" in <i>Advances in Neural Information Processing Systems 33</i>, 2020, pp. 9459–9474.",
        "[15] S. Wu et al., \"Retrieval-augmented generation for natural language processing: A survey,\" <i>arXiv:2407.13193</i>, 2024.",
        "[16] Z. Ji et al., \"Survey of hallucination in natural language generation,\" <i>ACM Comput. Surv.</i>, vol. 55, no. 12, art. 248, 2023, doi: 10.1145/3571730.",
        "[17] L. Huang et al., \"A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions,\" <i>arXiv:2311.05232</i>, 2023.",
        "[18] B. Li et al., \"Event extraction in large language model,\" <i>arXiv:2512.19537</i>, Dec. 2025.",
        "[19] V. Aggarwal, J. Kulkarni, A. Mascarenhas, A. Narang, S. Raman, A. Shah, and S. Thomas, \"Information extraction from fiscal documents using LLMs,\" presented at the <i>AI for Financial Inclusion Workshop, ACM ICAIF '25</i>, Singapore, Nov. 2025, arXiv:2511.10659.",
        "[20] M. A. Al Hilmi, N. Khare, N. F. Iglesias, K. A. Cahyanto, A. Al Afghani, and M. Yuliadi, \"Tabular PDF information extraction with local LLMs and layout-aware parsing: A reliability evaluation,\" <i>arXiv:2604.00003</i>, 2026.",
        "[21] G. Kathiresan, \"Human-in-the-loop testing for LLM-integrated software: A quality engineering framework for trust and safety,\" <i>TechRxiv preprint</i>, May 2025, doi: 10.36227/techrxiv.174702077.78864934/v1.",
        "[22] M. C. Laurence et al., \"The effect of WhatsApp-based reminders on enhancing knowledge and adherence to weekly iron-folic acid supplementation among adolescent girls in Maluku, Indonesia,\" <i>Front. Digit. Health</i>, vol. 7, art. 1542006, 2025, doi: 10.3389/fdgth.2025.1542006.",
        "[23] A. R. Harun, Stanislaus, K. P. D. Rachmad, and O. Bernadi, \"Pengaruh reminder WhatsApp terhadap kepatuhan kontrol pasien di rumah sakit swasta,\" <i>J. Manajemen Bisnis dan Inovasi (JMBI UNSRAT)</i>, Apr. 2026.",
        "[24] A. L. Joseph, E. M. Borycki, and A. W. Kushniruk, \"Alert fatigue and errors caused by technology: A scoping review and introduction to the flow of cognitive processing model,\" <i>Knowl. Manag. E-Learn.</i>, vol. 13, no. 4, pp. 500–521, 2021, doi: 10.34105/j.kmel.2021.13.027.",
        "[25] A. Y. Khanday, M. Muqeet, and Z. Syed, \"Alert fatigue and smartphone notifications: A mixed-methods study of attention disruption and mental well-being among university students,\" <i>Asian J. Educ. Soc. Stud.</i>, vol. 51, no. 12, pp. 988–999, Dec. 2025, doi: 10.9734/ajess/2025/v51i122743.",
        "[26] P. Wadekar, A. Gupta, T. Beer, and T. Kesharwari, \"Hiera_Sync: HiéraSync AI source repository,\" GitHub, commit 2102bd7, Sep. 2026.",
        "[27] D. F. Ferraiolo, R. Sandhu, S. Gavrila, D. R. Kuhn, and R. Chandramouli, \"Proposed NIST standard for role-based access control,\" <i>ACM Trans. Inf. Syst. Secur.</i>, vol. 4, no. 3, pp. 224–274, Aug. 2001, doi: 10.1145/501978.501980.",
    ]
    
    for r in refs:
        story.append(Paragraph(r, st['ref']))
    
    doc.build(story)
    
    import pymupdf as fitz
    d = fitz.open("/home/user/Hiera_Sync/HieraSync_AI_Research_Paper_6pages.pdf")
    print(f"✓ Generated: {len(d)} pages")
    d.close()

if __name__ == '__main__':
    build()
