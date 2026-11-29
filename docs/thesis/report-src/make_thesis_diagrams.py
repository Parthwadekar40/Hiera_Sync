"""Diagrams for the project report (thesis) — DFD, use case, sequence, ER, flowchart.

Style: black-and-white friendly, textbook look, no colour, so they can be redrawn
or pasted straight into the report. Output: docs/thesis/figures/*.png + .svg

Run: /home/user/tools/thesisenv/bin/python /home/user/tools/thesis/make_thesis_diagrams.py
"""

import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/figures")
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"svg.fonttype": "none", "font.family": "DejaVu Sans",
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.08})
INK = "#111111"


def canvas(w, h):
    # Both axes run 0..100 in equal units, so every coordinate below is a simple
    # percentage of the drawing box; the tight bbox crops the side whitespace that
    # a wide figsize leaves behind.
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def rect(ax, x, y, w, h, text, size=7.0, bold=False, rounded=0.8, fill="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.35,rounding_size={rounded}",
                                linewidth=0.9, edgecolor=INK, facecolor=fill))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color=INK, fontweight="bold" if bold else "normal", linespacing=1.4)
    return (x, y, w, h)


def ellipse(ax, x, y, w, h, text, size=7.0):
    ax.add_patch(Ellipse((x + w / 2, y + h / 2), w, h, linewidth=0.9, edgecolor=INK, facecolor="white"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, linespacing=1.4)
    return (x, y, w, h)


def cyl(ax, x, y, w, h, text, size=6.6):
    """Firestore store cylinder."""
    ax.add_patch(Rectangle((x, y + h * 0.16), w, h * 0.68, linewidth=0.9, edgecolor=INK, facecolor="white"))
    ax.add_patch(Ellipse((x + w / 2, y + h * 0.84), w, h * 0.32, linewidth=0.9, edgecolor=INK, facecolor="white"))
    ax.add_patch(Ellipse((x + w / 2, y + h * 0.16), w, h * 0.32, linewidth=0.9, edgecolor=INK, facecolor="white"))
    ax.text(x + w / 2, y + h * 0.46, text, ha="center", va="center", fontsize=size, linespacing=1.35)
    return (x, y, w, h)


def actor(ax, x, y, text, size=6.6):
    ax.add_patch(Circle((x, y + 11.4), 1.7, fill=False, linewidth=0.9, edgecolor=INK))
    ax.plot([x, x], [y + 9.7, y + 5.6], color=INK, lw=0.9)
    ax.plot([x - 2.4, x + 2.4], [y + 8.1, y + 8.1], color=INK, lw=0.9)
    ax.plot([x, x - 2.1], [y + 5.6, y + 2.6], color=INK, lw=0.9)
    ax.plot([x, x + 2.1], [y + 5.6, y + 2.6], color=INK, lw=0.9)
    ax.text(x, y + 0.4, text, ha="center", va="top", fontsize=size, linespacing=1.3)


def arr(ax, a, b, label="", rad=0.0, size=6.2, dashed=False, dy=1.4):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, linewidth=0.9,
                                 color=INK, linestyle=(0, (3, 2)) if dashed else "solid",
                                 connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, label, ha="center", va="bottom",
                fontsize=size, color=INK, style="italic")


def R(b): return (b[0] + b[2], b[1] + b[3] / 2)
def L(b): return (b[0], b[1] + b[3] / 2)
def T(b): return (b[0] + b[2] / 2, b[1] + b[3])
def B(b): return (b[0] + b[2] / 2, b[1])


# ------------------------------------------------------------------ DFD level 0
fig, ax = canvas(7.2, 4.2)
sysb = rect(ax, 38, 38, 24, 24, "HieraSync AI\n\nSystem\n(0)", size=7.2, rounded=2.5)
ents = [("Faculty / TA", 74), ("HOD (desk)", 52), ("Principal / Admin", 30)]
for name, y in ents:
    e = rect(ax, 2, y - 5, 22, 10, name, size=7.0)
    arr(ax, R(e), (38, y + 1.5), "", size=6)
    ax.text(30, y + 2.6, {"Faculty / TA": "tasks, requests,\nprogress updates",
                          "HOD (desk)": "assignments,\ndecisions",
                          "Principal / Admin": "governance,\nfinal sign-off"}[name],
            fontsize=6.0, ha="center", va="bottom", style="italic")
    arr(ax, (38, y - 2.5), L(e), "", size=6)
    ax.text(30, y - 12.5, {"Faculty / TA": "reminders, notifications",
                           "HOD (desk)": "queue, analytics",
                           "Principal / Admin": "reports"}[name],
            fontsize=5.8, ha="center", va="top", style="italic")
cloud = rect(ax, 76, 42, 22, 16, "Firebase\nFirestore\n+ Auth", size=6.8)
arr(ax, R(sysb), L(cloud), "documents,\ntokens", size=6.2)
fig.savefig(OUT / "dfd-level0.svg"); fig.savefig(OUT / "dfd-level0.png", dpi=600); plt.close(fig)

# ------------------------------------------------------------------ DFD level 1
fig, ax = canvas(7.6, 4.4)
procs = [
    ("P1\nUsers & Auth\n(login, JWT,\nrole check)", 4, 66),
    ("P2\nDepartments &\njoin approval\n(code, status)", 4, 40),
    ("P3\nTasks & events\n(create, update,\nrisk score)", 4, 14),
    ("P4\nApprovals &\ntask requests\n(decisions)", 34, 66),
    ("P5\nNotifications &\nscheduler\n(reminders)", 34, 40),
    ("P6\nAnalytics, reports,\nAI summaries,\nsearch", 34, 14),
]
stores = [
    ("D1  users", 70, 70), ("D2  departments", 70, 58), ("D3  events", 70, 46),
    ("D4  tasks", 70, 34), ("D5  task_requests", 70, 22), ("D6  approvals", 70, 10),
    ("D7  notifications", 84, 46), ("D8  activity_logs", 84, 34),
    ("D9  department_goals", 84, 22), ("D10 task_comments", 84, 10),
]
P = {}
for text, x, y in procs:
    P[text.split("\n")[0]] = ellipse(ax, x, y, 24, 18, text, size=6.4)
D = {}
for text, x, y in stores:
    D[text.split()[0]] = rect(ax, x, y, 25, 8, text, size=6.2)
ext_f = rect(ax, 4, 88, 24, 8, "Faculty / TA", size=6.6)
ext_h = rect(ax, 34, 88, 24, 8, "HOD / Principal", size=6.6)
arr(ax, B(ext_f), T(P["P1"]), "", size=5.5)
arr(ax, B(ext_h), T(P["P4"]), "", size=5.5)
for a, b in [("P1", "D1"), ("P2", "D2"), ("P3", "D3"), ("P3", "D4"), ("P4", "D5"),
             ("P4", "D6"), ("P5", "D7"), ("P6", "D8"), ("P6", "D9"), ("P6", "D10")]:
    arr(ax, R(P[a]) if a in ("P1", "P2", "P3") else (P[a][0] + P[a][2], P[a][1] + P[a][3] / 2),
        L(D[b]), "", size=5.5)
arr(ax, R(P["P1"]), L(P["P4"]), "token ok", size=5.6)
arr(ax, B(P["P4"]), T(P["P5"]), "decision\nnotifies", size=5.6)
arr(ax, R(P["P3"]), (D["D7"][0], D["D7"][1] + D["D7"][3]), "assignment", rad=-0.2, size=5.6)
arr(ax, (P["P5"][0], P["P5"][1]), (ext_f[0] + ext_f[2] / 2, ext_f[1]), "reminder", rad=0.3, size=5.6)
fig.savefig(OUT / "dfd-level1.svg"); fig.savefig(OUT / "dfd-level1.png", dpi=600); plt.close(fig)

# ------------------------------------------------------------------ use case
fig, ax = canvas(7.0, 5.2)
ax.add_patch(Rectangle((27, 2), 48, 97, fill=False, linewidth=1.0, edgecolor=INK))
ax.text(51, 99.5, "HieraSync AI", ha="center", fontsize=7.2, fontweight="bold", va="bottom")
UC = [
    ("Sign in / register", 92.0),
    ("Create department", 85.6),
    ("Request to join a department", 79.2),
    ("Plan / reschedule activity", 72.8),
    ("Set activity status", 66.4),
    ("Assign and track tasks", 60.0),
    ("Update progress on a task", 53.6),
    ("Raise a task request", 47.2),
    ("Approve request → create task", 40.8),
    ("Decide an approval", 34.4),
    ("Read and clear notifications", 28.0),
    ("View faculty analytics", 21.6),
    ("Ask for an AI summary", 15.2),
    ("Export calendar (.ics/.csv)", 8.8),
]
U = {}
for name, y in UC:
    U[name] = ellipse(ax, 30, y - 2.6, 42, 5.4, name, size=5.9)
def connects(actor, box, items):
    for nm in items:
        ax.plot([actor[0], L(U[nm])[0]], [actor[1], L(U[nm])[1]], color=INK, lw=0.65)
a1 = (13, 34); a2 = (13, 74); a3 = (88, 60)
for (x, y), label in ((a1, "Faculty / TA"), (a2, "HOD"), (a3, "Principal / Admin")):
    ax.add_patch(Circle((x, y + 9), 1.6, fill=False, linewidth=0.9, edgecolor=INK))
    ax.plot([x, x], [y + 7.4, y + 3.6], color=INK, lw=0.9)
    ax.plot([x - 2.3, x + 2.3], [y + 5.6, y + 5.6], color=INK, lw=0.9)
    ax.plot([x, x - 2.0], [y + 3.6, y + 1.0], color=INK, lw=0.9)
    ax.plot([x, x + 2.0], [y + 3.6, y + 1.0], color=INK, lw=0.9)
    ax.text(x, y - 1.6, label, ha="center", va="top", fontsize=6.4)
connects(a1, None, ["Sign in / register", "Request to join a department", "Set activity status",
                    "Update progress on a task", "Raise a task request", "Read and clear notifications",
                    "Ask for an AI summary", "Export calendar (.ics/.csv)"])
connects(a2, None, ["Sign in / register", "Plan / reschedule activity", "Assign and track tasks",
                    "Decide an approval", "Approve request → create task", "View faculty analytics",
                    "Create department"])
connects(a3, None, ["Sign in / register", "Create department", "View faculty analytics",
                    "Decide an approval"])
fig.savefig(OUT / "use-case.svg"); fig.savefig(OUT / "use-case.png", dpi=600); plt.close(fig)
# ------------------------------------------------------------------ sequence
fig, ax = canvas(7.6, 4.2)
lanes = ["Login form", "auth router", "users store", "events router", "notifications", "scheduler"]
xs = [6 + i * 17.6 for i in range(6)]
for name, x in zip(lanes, xs):
    rect(ax, x - 6.5, 88, 13, 7, name, size=6.3, bold=True)
    ax.plot([x, x], [88, 8], color=INK, lw=0.7)
    ax.plot([x - 1.6, x + 1.6], [88, 88], color=INK, lw=0.7)
seq = [
    (0, 1, "POST /auth/login (email, password)", 80),
    (1, 2, "find_user_by_email (case-insensitive)", 72),
    (2, 1, "profile + bcrypt hash", 64),
    (1, 0, "JWT (sub = email) → header", 56),
    (0, 3, "POST /events (activity, notify_assignee)", 48),
    (3, 2, "check_role([ADMIN, HOD])", 40),
    (3, 4, "trigger_notification(assignee)", 32),
    (5, 4, "sweep: today ≤ date ≤ today+2, no marker", 24),
    (5, 3, "update {reminded_at}", 16),
    (4, 0, "bell shows new item", 9),
]
for a, b, label, y in seq:
    back = b < a
    x1, x2 = xs[a], xs[b]
    arr(ax, (x1, y), (x2, y), label, size=5.8, dy=1.2, dashed=("sweep" in label or "bell" in label))
fig.savefig(OUT / "sequence.svg"); fig.savefig(OUT / "sequence.png", dpi=600); plt.close(fig)

# ------------------------------------------------------------------ ER diagram
fig, ax = canvas(7.4, 4.6)
ent = [
    ("DEPARTMENTS", 4, 76, "code (PK)\nname\nhod_id (FK)"),
    ("USERS", 37, 76, "id (PK)\nname · email\nrole · designation\nstatus"),
    ("JOIN_REQUESTS", 70, 76, "id (PK)\nfaculty_id (FK)\ndepartment_id (FK)\nstatus"),
    ("EVENTS", 4, 52, "id (PK)\ntitle · date · type\nperson · location\nstatus · priority"),
    ("TASKS", 37, 52, "id (PK)\ntitle · deadline\nassigned_id (FK)\nprogress · priority"),
    ("TASK_REQUESTS", 70, 52, "id (PK)\nrequester_id (FK)\nstatus\ncreated_task_id (FK)"),
    ("APPROVALS", 4, 28, "id (PK)\ntitle · priority\nrequested · assigned\nstatus"),
    ("NOTIFICATIONS", 37, 28, "id (PK)\nuser_id (FK)\ntitle · type\npriority · is_read"),
    ("COMMENTS / ATTACHMENTS", 70, 28, "id (PK)\ntask_id (FK)\nauthor_id (FK)\nmentions[]"),
    ("GOALS", 4, 6, "id (PK)\ntitle · owner_id\nstart / target date"),
    ("MILESTONES", 37, 6, "id (PK)\ngoal_id (FK)\norder · status\ndue_date"),
    ("ACTIVITY_LOGS", 70, 6, "id (PK)\nuser_id (FK)\naction · category\ntimestamp"),
]
E = {}
for name, x, y, attrs in ent:
    rect(ax, x, y, 26, 19, f"{name}\n———\n{attrs}", size=5.9, rounded=0.2)
    E[name] = (x, y, 26, 19)
links = [
    ("DEPARTMENTS", "USERS", "1", "N", "manages / belongs to"),
    ("USERS", "JOIN_REQUESTS", "1", "N", "raises"),
    ("DEPARTMENTS", "JOIN_REQUESTS", "1", "N", "into"),
    ("USERS", "TASKS", "1", "N", "assigned to"),
    ("USERS", "TASK_REQUESTS", "1", "N", "requests"),
    ("TASK_REQUESTS", "TASKS", "0..1", "0..1", "converted into"),
    ("USERS", "APPROVALS", "1", "N", "requested / decided"),
    ("USERS", "NOTIFICATIONS", "1", "N", "receives"),
    ("TASKS", "COMMENTS / ATTACHMENTS", "1", "N", "discussed in"),
    ("GOALS", "MILESTONES", "1", "N", "split into"),
    ("TASKS", "GOALS", "0..1", "0..N", "advances"),
    ("USERS", "ACTIVITY_LOGS", "1", "N", "audited in"),
]
for a, b, ca, cb, lab in links:
    (xa, ya, wa, ha), (xb, yb, wb, hb) = E[a], E[b]
    p1 = (xa + wa / 2, ya) if yb < ya else (xa + wa / 2, ya + ha)
    p2 = (xb + wb / 2, yb + hb) if yb < ya else (xb + wb / 2, yb)
    if abs(xa - xb) > 20:
        p1 = (xa + wa, ya + ha / 2); p2 = (xb, yb + hb / 2)
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=INK, lw=0.75)
    ax.text(p1[0] + 0.8, p1[1] - 2.4 if yb < ya else p1[1] + 1.0, ca, fontsize=5.6, color=INK)
    ax.text(p2[0] + 0.8, p2[1] + 1.0 if yb < ya else p2[1] - 2.4, cb, fontsize=5.6, color=INK)
    ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.8, lab, fontsize=5.3,
            color=INK, style="italic", ha="center")
fig.savefig(OUT / "er-diagram.svg"); fig.savefig(OUT / "er-diagram.png", dpi=600); plt.close(fig)

# ------------------------------------------------------------------ activity flowchart
fig, ax = canvas(6.0, 5.0)
H = 100
start = ellipse(ax, 32, H - 12, 36, 9, "HOD opens Calendar\nand clicks a date", size=6.4)
d1 = rect(ax, 30, H - 30, 40, 11, "Role is ADMIN or HOD?", size=6.6, rounded=6)
d2 = rect(ax, 30, H - 48, 40, 11, "start_time < end_time?", size=6.6, rounded=6)
p1 = rect(ax, 30, H - 64, 40, 11, "events/{id}.set(…)\ndate stored as ISO", size=6.4)
p2 = rect(ax, 30, H - 80, 40, 11, "notify_assignee?\n→ users.where(name==person)", size=6.4)
d3 = rect(ax, 30, H - 95, 40, 9, "trigger_notification\n(dedupe on title+message)", size=6.4)
e1 = rect(ax, 78, H - 30, 19, 11, "toast: only the\ndesk may create", size=6.0, fill="#F3F4F6")
e2 = rect(ax, 78, H - 48, 19, 11, "422: end time\nmust be later", size=6.0, fill="#F3F4F6")
end = ellipse(ax, 32, 4, 36, 9, "row visible to the\ndepartment (GET /events)", size=6.4)
arr(ax, B(start), T(d1), "")
arr(ax, R(d1), L(e1), "no", size=6)
arr(ax, B(d1), T(d2), "yes", size=6)
arr(ax, R(d2), L(e2), "no", size=6)
arr(ax, B(d2), T(p1), "yes", size=6)
arr(ax, B(p1), T(p2), "", size=6)
arr(ax, B(p2), T(d3), "", size=6)
arr(ax, B(d3), T(end), "", size=6)
fig.savefig(OUT / "flowchart.svg"); fig.savefig(OUT / "flowchart.png", dpi=600); plt.close(fig)

print("wrote:")
for f in sorted(OUT.glob("*.png")):
    print("   ", f.name, f"{f.stat().st_size:,} bytes")
