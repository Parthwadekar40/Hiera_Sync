#!/usr/bin/env python
"""The flowchart set for the campus-format report.

    /home/user/tools/env/bin/python /home/user/tools/thesis/make_flowcharts.py

ANSI symbols, one drawing per decision the code really makes: an ellipse for the
terminator, a rectangle for a process, a diamond for a test with labelled
branches, a parallelogram for input or output, and a lidded box for a collection
read or written. Charts are laid out on a row grid - a test and the box it jumps
to share a row, so the drawing is page-shaped instead of a strip - and every label
is quoted or paraphrased from the source file named under it.
"""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Ellipse, FancyArrowPatch, Polygon, Rectangle

OUT = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/figures")
OUT.mkdir(parents=True, exist_ok=True)
INK = "#111111"
plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.bbox": "tight",
                     "savefig.pad_inches": 0.06, "figure.facecolor": "white"})

FS = 7.0                 # label size, in points, at the width the report places the file
LH = FS * 1.32           # line height
CHAR = FS * 0.53         # an average character width
H = {"box": 26.0, "dec": 46.0, "io": 28.0, "end": 24.0, "store": 33.0}
PITCH = 138.0            # column pitch
X0 = 24.0
VGAP = 10.0


def _budget(shape, w, i, n, h):
    """how many points of width line i of n may use, inside the shape's own outline"""
    y = (i - (n - 1) / 2.0) * LH
    if shape == "dec":
        return max(24.0, (w * max(1 - 2 * abs(y) / max(h, 1e-6), 0.30)) - 20)
    if shape == "end":
        f = 1 - (2 * y / max(h, 1e-6)) ** 2
        return max(24.0, (w - 12) * (f ** 0.5 if f > 0 else 0.3))
    if shape == "io":
        return w - 30
    if shape == "store":
        return w - 20
    return w - 14


def shape_h(shape, n):
    """the height a shape needs to hold n lines of text"""
    if shape == "dec":
        return max(H["dec"], (n + 1) * 1.40 * LH)
    if shape == "end":
        return max(H["end"], (n + 1) * 1.30 * LH)
    if shape == "store":
        return max(H["store"], n * LH + 26.0)
    return max(H[shape], n * LH + 16.0)


def wrap_at(txt, shape, w, n, h):
    """greedy wrap so that line i stays inside the outline of the shape at its height"""
    words = str(txt).replace("\n", " ").split()
    lines = []
    for i in range(n):
        per = max(4, int(_budget(shape, w, i, n, h) / CHAR))
        cur = ""
        while words and (not cur or len(cur) + 1 + len(words[0]) <= per):
            cur = f"{cur} {words.pop(0)}".strip()
        lines.append(cur)
    return lines, words


def fit(txt, shape, w):
    """the fewest lines the shape can hold the label in, and the box that holds them"""
    for n in range(1, 10):
        h = shape_h(shape, n)
        lines, rest = wrap_at(txt, shape, w, n, h)
        if not rest:
            while h > shape_h(shape, 1) and all(
                len(ln) * CHAR <= _budget(shape, w, i, n, h * 0.94) for i, ln in enumerate(lines)
            ):
                h *= 0.94                     # tighten until the outline starts to bite
            return [ln for ln in lines if ln], h
    return lines, h


class Chart:
    """nodes: key -> (shape, text, row, col); col defaults to the middle column"""

    def __init__(self, title, note="", cols=3, width=PITCH):
        self.title, self.note, self.cols, self.pw = title, note, cols, width
        self.nodes, self.edges, self.order = {}, [], []

    def n(self, key, shape, text, row, col=None):
        self.nodes[key] = (shape, text, row, (self.cols - 1) / 2 if col is None else col)
        self.order.append(key)

    def e(self, a, b, label="", via="down", back=False):
        self.edges.append((a, b, label, via, back))

    def layout(self):
        mid = (self.cols - 1) / 2
        box = {}
        for k, (shape, txt, r, c) in self.nodes.items():
            w = self.pw - (10 if c == mid else 18)
            lines, h = fit(txt, shape, w)
            box[k] = [X0 + c * self.pw + (self.pw - w) / 2, 0.0, w, h, shape, lines]
        rows = int(max(self.nodes[k][2] for k in self.nodes)) + 1
        rh = [max([box[k][3] for k in self.nodes if self.nodes[k][2] == r] + [H["box"]])
              for r in range(rows)]
        y = 42.0
        ys = []
        for h in rh:
            ys.append(y)
            y += h + VGAP
        for k in box:
            r = self.nodes[k][2]
            box[k][1] = ys[r] + (rh[r] - box[k][3]) / 2
        self.box = box
        self.w = X0 + self.cols * self.pw + 26
        self.h = ys[-1] + rh[-1] + (30 if self.note else 14)

    def render(self, name):
        self.layout()
        fig = plt.figure(figsize=(self.w / 72.0, self.h / 72.0))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, self.w)
        ax.set_ylim(self.h, 0)
        ax.axis("off")
        ax.text(self.w / 2, 16, wrap(self.title, int(self.w / 4.6)), ha="center", va="center",
                fontsize=10.0, fontweight="bold", linespacing=1.2)

        for k in self.order:
            x, y, w, h, shape, lines = self.box[k]
            lw = 0.85
            if shape == "dec":
                ax.add_patch(Polygon([(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h),
                                      (x, y + h / 2)], closed=True, lw=lw, edgecolor=INK,
                                     facecolor="white"))
            elif shape == "end":
                ax.add_patch(Ellipse((x + w / 2, y + h / 2), w, h, lw=lw, edgecolor=INK,
                                     facecolor="#EEEEEE"))
            elif shape == "io":
                sk = 11
                ax.add_patch(Polygon([(x + sk, y), (x + w, y), (x + w - sk, y + h), (x, y + h)],
                                     closed=True, lw=lw, edgecolor=INK, facecolor="white"))
            elif shape == "store":
                ax.add_patch(Rectangle((x, y + h * 0.11), w, h * 0.78, lw=0.0, facecolor="white"))
                ax.add_patch(Rectangle((x, y + h * 0.11), w, h * 0.78, lw=lw, edgecolor=INK,
                                       facecolor="none"))
                ax.add_patch(Ellipse((x + w / 2, y + h * 0.11), w, h * 0.22, lw=lw,
                                     edgecolor=INK, facecolor="white"))
                ax.add_patch(Arc((x + w / 2, y + h * 0.89), w, h * 0.22, theta1=0, theta2=180,
                                 lw=lw, edgecolor=INK))
            else:
                ax.add_patch(Rectangle((x, y), w, h, lw=lw, edgecolor=INK, facecolor="white"))
            top = y + h / 2 - (len(lines) - 1) * LH / 2 + (3.0 if shape == "store" else 0.0)
            for i, line in enumerate(lines):
                ax.text(x + w / 2, top + i * LH, line, ha="center", va="center", fontsize=FS,
                        zorder=5)

        for a, b, label, via, back in self.edges:
            pts, lab = self.route(a, b, via, back)
            for i in range(len(pts) - 2):
                ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]], lw=0.85,
                        color=INK, solid_capstyle="round")
            ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=8.0,
                                        lw=0.85, color=INK, shrinkA=0, shrinkB=1.2, zorder=4))
            if label:
                ax.text(lab[0], lab[1], label, ha="center", va="top", fontsize=6.3,
                        style="italic", zorder=6,
                        bbox=dict(fc="white", ec="none", pad=0.6))
        if self.note:
            ax.text(self.w / 2, self.h - 12, wrap(self.note, int(self.w / 3.9)), ha="center",
                    va="center", fontsize=7.2, style="italic", linespacing=1.3)
        fig.savefig(OUT / name, dpi=600)
        plt.close(fig)
        from PIL import Image
        im = Image.open(OUT / name)
        print(f"    {name:18} {im.size[0] / 600 * 72:5.0f} x {im.size[1] / 600 * 72:4.0f} pt")

    def route(self, a, b, via, back):
        ax0, ay0, aw0, ah0, _, _ = self.box[a]
        bx0, by0, bw0, bh0, _, _ = self.box[b]
        acx, bcx = ax0 + aw0 / 2, bx0 + bw0 / 2
        if back:                                   # return line, drawn outside the columns
            side = 1
            sx, sy = ax0 + aw0, ay0 + ah0 / 2
            ex, ey = bx0 + bw0 * side, by0 + bh0 / 2
            xr = self.w - 12
            if abs(ey - sy) < 6:
                return [(sx, sy), (ex, ey)], ((sx + ex) / 2, sy + 2.5)
            return ([(sx, sy), (xr, sy), (xr, ey), (ex, ey)],
                    ((sx + xr) / 2, sy + 2.5))
        if via in ("left", "right"):
            if via == "left":
                sx, ex = ax0, bx0 + bw0
            else:
                sx, ex = ax0 + aw0, bx0
            sy, ey = ay0 + ah0 / 2, by0 + bh0 / 2
            mx = sx + (ex - sx) * 0.55
            if abs(sy - ey) < 6:
                return [(sx, sy), (ex, ey)], (mx, sy + 2)
            return ([(sx, sy), (mx, sy), (mx, ey), (ex, ey)], (sx + (mx - sx) / 2, sy + 2))
        sx, sy = acx, ay0 + ah0
        ex, ey = bcx, by0
        if abs(sx - ex) < 4:
            return [(sx, sy), (ex, ey)], (sx + 8, sy + 2)
        midy = sy + (ey - sy) * 0.5
        return ([(sx, sy), (sx, midy), (ex, midy), (ex, ey)],
                (sx + (10 if ex > sx else -10), sy + 3))


def wrap(txt, per):
    out = []
    for para in str(txt).split("\n"):
        line = ""
        for w in para.split():
            if len(line) + len(w) + 1 > per and line:
                out.append(line)
                line = w
            else:
                line = f"{line} {w}".strip()
        out.append(line)
    return "\n".join(out)


# --------------------------------------------------------------------- charts
def signin():
    c = Chart("Sign-in: what the server checks, and what it answers",
              note="the two failures are deliberately different sentences, so a person knows whether to fix "
                   "the address or the password - app/api/v1/auth.py")
    c.n("start", "end", "the address and the password are posted", 0)
    c.n("norm", "box", "trim and lower-case the address", 1)
    c.n("found", "dec", "does a profile answer to that address, in any of the three lookups?", 2)
    c.n("no1", "io", "401  no account with this e-mail address", 2, 2)
    c.n("pass", "dec", "does the password match the bcrypt hash?", 3)
    c.n("no2", "io", "401  incorrect password", 3, 0)
    c.n("tok", "box", "issue the token: subject is the e-mail, role inside it", 4)
    c.n("state", "dec", "what does the profile say?", 5)
    c.n("pend", "io", "PENDING - the client opens /join-department", 5, 0)
    c.n("in", "io", "ACTIVE - the dashboard for that role", 5, 2)
    c.n("end", "end", "one token, one screen, no guessing at the reason", 6)
    for spec in [("start", "norm", "", "down"), ("norm", "found", "", "down"),
                       ("found", "no1", "no", "right"), ("found", "pass", "yes", "down"),
                       ("pass", "no2", "no", "left"), ("pass", "tok", "yes", "down"),
                       ("tok", "state", "", "down"), ("state", "pend", "pending", "left"),
                       ("state", "in", "active", "right"), ("pend", "end", "", "down"),
                       ("in", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-signin.png")


def join():
    c = Chart("Starting a department, and the first approval that makes it usable",
              note="an empty database has nobody who can approve anybody, so the first department may be "
                   "claimed by whoever creates it - app/api/v1/departments.py, join.py")
    c.n("start", "end", "an account wants a department to work in", 0)
    c.n("have", "dec", "does any department exist yet?", 1)
    c.n("make", "box", "create it: that account becomes the desk and ACTIVE", 1, 0)
    c.n("code", "io", "an eight-character invite code, shown once", 2, 0)
    c.n("submit", "io", "the code is entered on /join-department", 2, 2)
    c.n("row", "store", "join_requests: one row PENDING against the e-mail", 3)
    c.n("queue", "box", "the desk reads /join/pending, newest last", 4)
    c.n("dec", "dec", "approve or reject?", 5)
    c.n("rej", "box", "REJECTED, with the reason; the profile stays out", 5, 2)
    c.n("app", "box", "the department is written on the profile, the account is ACTIVE", 6)
    c.n("notify", "box", "one notification queued for that person", 7)
    c.n("end", "end", "the member signs in and sees the department's own screens", 8)
    for spec in [("start", "have", "", "down"), ("have", "make", "no", "left"),
                       ("have", "submit", "yes", "right"), ("make", "code", "", "down"),
                       ("code", "row", "", "down"), ("submit", "row", "", "down"),
                       ("row", "queue", "", "down"), ("queue", "dec", "", "down"),
                       ("dec", "rej", "reject", "right"), ("dec", "app", "approve", "down"),
                       ("app", "notify", "", "down"), ("notify", "end", "", "down"),
                       ("rej", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-join.png")


def activity():
    c = Chart("Writing an activity to the department calendar",
              note="one refusal is on purpose: a timed activity whose end is not after its start never reaches "
                   "the collection - app/api/v1/events.py")
    c.n("start", "end", "the desk opens the activity dialog", 0)
    c.n("fields", "io", "title, date, type, person, room, two times, status", 1)
    c.n("role", "dec", "is this role allowed to write the calendar?", 2)
    c.n("deny", "io", "403, before the record is touched", 2, 2)
    c.n("date", "box", "the date is normalised on the way in", 3)
    c.n("time", "dec", "timed, and is the end after the start?", 4)
    c.n("bad", "io", "422 naming the field that failed", 4, 0)
    c.n("store", "store", "events: one document, the room and person as text", 5)
    c.n("notify", "dec", "notify the person named?", 6)
    c.n("msg", "box", "one notification, body written by our code", 6, 0)
    c.n("log", "box", "an activity log line, then the client refetches", 7)
    c.n("end", "end", "the grid shows the day it belongs to", 8)
    for spec in [("start", "fields", "", "down"), ("fields", "role", "", "down"),
                       ("role", "deny", "no", "right"), ("role", "date", "yes", "down"),
                       ("date", "time", "", "down"), ("time", "bad", "no", "left"),
                       ("time", "store", "yes", "down"), ("store", "notify", "", "down"),
                       ("notify", "msg", "yes", "left"), ("notify", "log", "no", "down"),
                       ("msg", "log", "", "down"), ("log", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-activity.png")


def dates():
    c = Chart("The date normaliser both tiers call, in the order it tries",
              note="the fallback is the only dangerous branch, and it is why no cell of the calendar can "
                   "render as Invalid Date - app/utils/dates.py, frontend/src/utils/calendar.ts")
    c.n("start", "end", "a value arrives for a date field", 0)
    c.n("empty", "dec", "empty, or only spaces?", 1)
    c.n("unset", "box", "leave the field unset - not today", 1, 0)
    c.n("iso", "dec", "does it match YYYY-MM-DD?", 2)
    c.n("keep", "io", "use the string as it stands", 2, 2)
    c.n("hum", "dec", "does it read as a human date, e.g. 05 August 2026?", 3)
    c.n("pat", "dec", "does it match one of the five typed patterns?", 4)
    c.n("fix", "box", "the order day-first or month-first is fixed in code", 4, 2)
    c.n("today", "box", "use today, and log that the value was unparseable", 5, 0)
    c.n("out", "box", "convert to ISO", 5, 2)
    c.n("end", "end", "one stored shape, so a range filter can be used", 6)
    for spec in [("start", "empty", "", "down"), ("empty", "unset", "yes", "left"),
                       ("empty", "iso", "no", "down"), ("iso", "keep", "yes", "right"),
                       ("iso", "hum", "no", "down"), ("hum", "pat", "no", "down"),
                       ("hum", "out", "yes", "right"), ("pat", "today", "no", "left"),
                       ("pat", "fix", "yes", "right"), ("fix", "out", "", "down"),
                       ("out", "end", "", "down"), ("today", "end", "", "down"),
                       ("unset", "end", "", "down"), ("keep", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-dates.png")


def risk():
    c = Chart("Algorithm 1: the risk score of one task, computed on read",
              note="nothing here writes to the record, so an untouched task ages in the list without a single "
                   "update - app/api/v1/tasks.py, calculate_task_risk")
    c.n("start", "end", "a task is about to be listed", 0)
    c.n("closed", "dec", "status Completed or Awaiting Approval?", 1)
    c.n("zero", "box", "score 0, band LOW, one factor line, return", 1, 2)
    c.n("due", "dec", "does the deadline parse to a date?", 2)
    c.n("ten", "box", "no date: treat it as ten days out", 2, 0)
    c.n("past", "dec", "is the date earlier than today?", 3)
    c.n("p90", "box", "add 90, write the overdue sentence", 3, 2)
    c.n("near", "dec", "two days left or fewer? else five or fewer?", 4)
    c.n("p50", "box", "add 50, or 30, naming the days", 4, 0)
    c.n("prog", "dec", "under half done with three days or fewer?", 5)
    c.n("p25", "box", "add 25, quoting the progress", 5, 2)
    c.n("pri", "dec", "priority recorded as High, or the person holds more than three tasks?", 6)
    c.n("p15", "box", "add 15, and 20 for the workload", 6, 0)
    c.n("clamp", "box", "clamp the total into the range 5 to 95", 7)
    c.n("band", "box", "above 70 HIGH, above 40 MEDIUM, otherwise LOW", 8)
    c.n("end", "io", "the score, the band, and the sentences under the row", 9)
    for spec in [("start", "closed", "", "down"), ("closed", "zero", "yes", "right"),
                       ("closed", "due", "no", "down"), ("due", "ten", "no", "left"),
                       ("due", "past", "yes", "down"), ("ten", "past", "", "down"),
                       ("past", "p90", "yes", "right"), ("past", "near", "no", "down"),
                       ("p90", "near", "", "down"), ("near", "p50", "yes", "left"),
                       ("near", "prog", "no", "down"), ("p50", "prog", "", "down"),
                       ("prog", "p25", "yes", "right"), ("prog", "pri", "no", "down"),
                       ("p25", "pri", "", "down"), ("pri", "p15", "yes", "left"),
                       ("pri", "clamp", "no", "down"), ("p15", "clamp", "", "down"),
                       ("clamp", "band", "", "down"), ("band", "end", "", "down"),
                       ("zero", "end", "skips every rule", "right", True)]:
        c.e(*spec)
    c.render("fc-risk.png")


def taskflow():
    c = Chart("A task, from assignment to closure",
              note="the flag is what makes the two queues different: one asks for work, the other claims work "
                   "is finished - app/api/v1/tasks.py, requests.py")
    c.n("start", "end", "the desk creates a task, or approves a request into one", 0)
    c.n("fields", "io", "title, assignee, deadline, priority, effort, subtasks", 1)
    c.n("need", "dec", "must the completed work be approved?", 2)
    c.n("flag", "box", "set the approval flag on the record", 2, 0)
    c.n("store", "store", "tasks: one document, no score stored", 3)
    c.n("notify", "dec", "notify the assignee?", 4)
    c.n("msg", "box", "one message, and a line in the activity log", 4, 2)
    c.n("work", "io", "the assignee moves the progress slider or ticks a subtask", 5)
    c.n("read", "box", "every open of the list re-runs Algorithm 1", 6)
    c.n("full", "dec", "is progress at one hundred?", 7)
    c.n("pend", "box", "Awaiting Approval: out of their list, into the desk's", 7, 0)
    c.n("dec", "dec", "does the desk approve it?", 8)
    c.n("back", "box", "back to the assignee with the comment attached", 8, 2)
    c.n("comp", "box", "Completed: the score stops moving, the history stays", 9)
    c.n("end", "end", "either way the record keeps who did what, and when", 10)
    for spec in [("start", "fields", "", "down"), ("fields", "need", "", "down"),
                       ("need", "flag", "yes", "left"), ("need", "store", "no", "down"),
                       ("flag", "store", "", "down"), ("store", "notify", "", "down"),
                       ("notify", "msg", "yes", "right"), ("notify", "work", "no", "down"),
                       ("msg", "work", "", "down"), ("work", "read", "", "down"),
                       ("read", "full", "", "down"), ("full", "pend", "yes", "left"),
                       ("full", "work", "no, still open", "right", True),
                       ("pend", "dec", "", "down"), ("dec", "back", "no", "right"),
                       ("dec", "comp", "yes", "down"), ("back", "work", "", "left", True),
                       ("comp", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-task.png")


def request():
    c = Chart("A task request, and the task that comes out of it",
              note="a dialog left open cannot create a second task, because the conversion is guarded on the "
                   "record and not in the interface - app/api/v1/requests.py")
    c.n("start", "end", "any active account raises a request", 0)
    c.n("who", "box", "requester and name are taken from the token, never the body", 1)
    c.n("row", "store", "task_requests: one row PENDING", 2)
    c.n("queue", "io", "the desk sees it in its own queue, with the waiting time", 3)
    c.n("edit", "box", "the desk edits title, assignee, deadline and priority in the dialog", 4)
    c.n("dec", "dec", "approve?", 5)
    c.n("rej", "box", "REJECTED with a reason; no task is created", 5, 2)
    c.n("twice", "dec", "has this request already been converted?", 6)
    c.n("stop", "io", "400: it has been decided already", 6, 0)
    c.n("create", "box", "the same create-task code the board uses", 7)
    c.n("link", "store", "created_task_id on the request, request_id on the task", 8)
    c.n("notify", "box", "one message to the requester, and the reviewer's name and time", 9)
    c.n("end", "end", "two records, linked both ways, from one decision", 10)
    for spec in [("start", "who", "", "down"), ("who", "row", "", "down"),
                       ("row", "queue", "", "down"), ("queue", "edit", "", "down"),
                       ("edit", "dec", "", "down"), ("dec", "rej", "no", "right"),
                       ("dec", "twice", "yes", "down"), ("twice", "stop", "yes", "left"),
                       ("twice", "create", "no", "down"), ("create", "link", "", "down"),
                       ("link", "notify", "", "down"), ("notify", "end", "", "down"),
                       ("rej", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-request.png")


def approval():
    c = Chart("The approvals desk: one queue, two outcomes, no second message",
              note="the second identical decision is the case that matters: it changes nothing and sends "
                   "nothing - app/api/v1/approvals.py")
    c.n("start", "end", "a row is raised, annotated or withdrawn", 0)
    c.n("fields", "io", "title, requester, category, amount, date, status, comment", 1)
    c.n("order", "box", "the queue is ordered by need, and the reason is shown with it", 2)
    c.n("who", "dec", "is the caller allowed to decide?", 3)
    c.n("no", "io", "403: deciding is a desk action", 3, 2)
    c.n("pend", "dec", "is the row still PENDING?", 4)
    c.n("noop", "box", "return the row unchanged; queue nothing", 4, 0)
    c.n("set", "box", "APPROVED or REJECTED, with the comment and both timestamps", 5)
    c.n("find", "box", "resolve the requester: by e-mail first, then by display name", 6)
    c.n("push", "store", "notifications: one row, raised priority", 7)
    c.n("own", "dec", "is the owner withdrawing their own row?", 8)
    c.n("drop", "box", "DELETE is allowed while it is PENDING and by its owner", 8, 0)
    c.n("end", "end", "the queue loses the row; the history keeps it", 9)
    for spec in [("start", "fields", "", "down"), ("fields", "order", "", "down"),
                       ("order", "who", "", "down"), ("who", "no", "not a desk role", "right"),
                       ("who", "pend", "desk role", "down"), ("pend", "noop", "no", "left"),
                       ("pend", "set", "yes", "down"), ("set", "find", "", "down"),
                       ("find", "push", "", "down"), ("push", "own", "", "down"),
                       ("own", "drop", "yes", "left"), ("own", "end", "no", "down"),
                       ("drop", "end", "", "down"), ("noop", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-approval.png")


def notify():
    c = Chart("How one message reaches one person, and why it is not sent twice",
              note="the feed is the delivery: this project sends no e-mail, which is what keeps the deployment "
                   "free - app/api/v1/notifications.py, scheduler/jobs.py")
    c.n("start", "end", "something happened: an activity, a task, a decision, a join", 0)
    c.n("build", "box", "the caller writes the title and the body; no model is asked", 1)
    c.n("resolve", "box", "resolve the recipient, by e-mail then by name", 2)
    c.n("dupe", "dec", "same recipient and title, unread, in the last minutes?", 3)
    c.n("skip", "box", "drop it - the guard in trigger_notification", 3, 0)
    c.n("write", "store", "notifications: theirs, or the department channel", 4)
    c.n("bell", "io", "the client reads /notifications and the unread count", 5)
    c.n("open", "dec", "did the person open it?", 6)
    c.n("read", "box", "mark that row read, or mark all read", 6, 0)
    c.n("end", "end", "their rows belong to them; the channel row is shared", 7)
    c.e("start", "build"); c.e("build", "resolve"); c.e("resolve", "dupe")
    c.e("dupe", "skip", "yes", "left"); c.e("dupe", "write", "no")
    c.e("skip", "end", "nothing written", "left")
    c.e("write", "bell"); c.e("bell", "open"); c.e("open", "read", "yes", "left")
    c.e("open", "end", "not yet"); c.e("read", "end")
    c.render("fc-notify.png")


def remind():
    c = Chart("The reminder sweep, and the two markers that make it idempotent",
              note="deleting the marker is the only way to ask for the message again, so a restart or a "
                   "mid-cycle insert cannot double-send - app/scheduler/jobs.py")
    c.n("start", "end", "APScheduler fires at 08:00, then every six hours", 0)
    c.n("read", "store", "the events collection is read once", 1)
    c.n("win", "dec", "is the date between today and today plus two days?", 2)
    c.n("m1", "dec", "has remind_me_at been stamped?", 3)
    c.n("s1", "box", "queue the reminder at normal priority", 3, 0)
    c.n("t1", "box", "stamp the marker on the activity, not in a log", 4, 0)
    c.n("past", "dec", "is the date in the past and the activity not Completed?", 5)
    c.n("m2", "dec", "has overdue_notified_at been stamped?", 6)
    c.n("s2", "box", "queue the overdue message at raised priority", 6, 0)
    c.n("t2", "box", "stamp the second marker", 7, 0)
    c.n("skip", "box", "write nothing for this row", 7, 2)
    c.n("end", "io", "the run returns how many messages it queued", 8)
    for spec in [("start", "read", "", "down"), ("read", "win", "", "down"),
                       ("win", "m1", "yes", "down"), ("win", "past", "no", "right"),
                       ("m1", "s1", "no", "left"), ("m1", "past", "yes, already sent", "right"),
                       ("s1", "t1", "", "down"), ("t1", "past", "", "down"),
                       ("past", "m2", "yes", "down"), ("past", "end", "no", "right"),
                       ("m2", "s2", "no", "left"), ("m2", "skip", "yes", "right"),
                       ("s2", "t2", "", "down"), ("t2", "end", "", "down"),
                       ("skip", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-remind.png")


def export():
    c = Chart("Exporting the week the screen is showing",
              note="the writer is client-side and hand-written, so it can be tested against RFC 5545 instead of "
                   "against one product - frontend/src/utils/calendar.ts")
    c.n("start", "end", "the desk sets the filters and the month to export", 0)
    c.n("rows", "box", "the visible events only: what the grid holds, not the whole store", 1)
    c.n("date", "box", "every row's date is normalised before it is written", 2)
    c.n("which", "dec", "the .ics file or the .csv file?", 3)
    c.n("ics", "box", "one VEVENT per row: UID from the id, DTSTAMP now, summary, location", 4, 0)
    c.n("csv", "box", "nine columns and a header row, separators quoted", 4, 2)
    c.n("allday", "dec", "is the event all-day?", 5, 0)
    c.n("excl", "box", "DTSTART, and DTEND the next day: the range is exclusive", 6, 0)
    c.n("timed", "box", "DTSTART and DTEND from the two time fields", 6, 2)
    c.n("fold", "box", "fold every line past 75 octets, escape commas and semicolons", 7)
    c.n("save", "io", "downloadFile names the file after the ISO start of the range", 8)
    c.n("end", "end", "another client's import is the test, and it is in the suite", 9)
    for spec in [("start", "rows", "", "down"), ("rows", "date", "", "down"),
                       ("date", "which", "", "down"), ("which", "ics", "calendar", "left"),
                       ("which", "csv", "spreadsheet", "right"), ("ics", "allday", "", "down"),
                       ("allday", "excl", "yes", "left"), ("allday", "timed", "no", "right"),
                       ("excl", "fold", "", "down"), ("timed", "fold", "", "down"),
                       ("csv", "fold", "", "down"), ("fold", "save", "", "down"),
                       ("save", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-export.png")


def aiflow():
    c = Chart("An assistant screen: compute first, phrase second, fall back always",
              note="this is the whole of the AI in the project: one route, only words, optional, read by a "
                   "person before anyone else sees it - app/api/v1/ai.py")
    c.n("start", "end", "a summary, a today list, a queue or a digest is opened", 0)
    c.n("facts", "box", "read the records and compute: counts, risk, waiting time", 1)
    c.n("which", "dec", "which route is asking?", 2)
    c.n("plain", "box", "five of the six: build the sentences from the numbers and stop", 2, 0)
    c.n("key", "dec", "is a model key configured?", 3)
    c.n("comp", "box", "use the computed sentence, labelled as computed", 3, 2)
    c.n("call", "box", "one call, the facts in the prompt, a twenty second timeout", 4)
    c.n("ok", "dec", "a usable answer back in time?", 5)
    c.n("keep", "box", "keep the computed wording; the numbers never came from a model", 5, 0)
    c.n("use", "box", "the model's wording, and the source line names the model", 6)
    c.n("show", "io", "the screen shows the sentence and where it came from", 7)
    c.n("end", "end", "a demonstration with no key is still a correct demonstration", 8)
    for spec in [("start", "facts", "", "down"), ("facts", "which", "", "down"),
                       ("which", "plain", "no model asked", "left"), ("which", "key", "the summary", "down"),
                       ("key", "comp", "no key", "right"), ("key", "call", "key present", "down"),
                       ("call", "ok", "", "down"), ("ok", "keep", "no", "left"),
                       ("ok", "use", "yes", "down"), ("plain", "show", "", "down"),
                       ("comp", "show", "", "down"), ("use", "show", "", "down"),
                       ("keep", "show", "", "down"), ("show", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-ai.png")


def perms():
    c = Chart("What every protected request passes through, in order",
              note="hiding a button in the client is a convenience; this chain is the mechanism, and the tests "
                   "aim at it - app/auth/permissions.py, app/main.py")
    c.n("start", "io", "a request arrives with a bearer token", 0)
    c.n("dec", "box", "decode the token: the subject is the e-mail address", 1)
    c.n("prof", "store", "load the profile that answers to it", 2)
    c.n("ok", "dec", "profile found, and ACTIVE?", 3)
    c.n("refuse", "io", "401 or 403, before any handler runs", 3, 2)
    c.n("desk", "dec", "is this a write only the desk may do?", 4)
    c.n("allow", "box", "check_role against the allow-list on the route", 4, 0)
    c.n("scope", "box", "narrow the read: own rows, own department, or everything", 5)
    c.n("run", "box", "the handler runs, and queues any message itself", 6)
    c.n("err", "dec", "did the storage answer with an error?", 7)
    c.n("sent", "io", "503 with one readable sentence, not a stack trace", 7, 2)
    c.n("done", "end", "the response, and a log line naming the caller", 8)
    for spec in [("start", "dec", "", "down"), ("dec", "prof", "", "down"),
                       ("prof", "ok", "", "down"), ("ok", "refuse", "no", "right"),
                       ("ok", "desk", "yes", "down"), ("desk", "allow", "yes", "left"),
                       ("desk", "scope", "no", "down"), ("allow", "scope", "", "down"),
                       ("scope", "run", "", "down"), ("run", "err", "", "down"),
                       ("err", "sent", "yes", "right"), ("err", "done", "no", "down")]:
        c.e(*spec)
    c.render("fc-perms.png")


def verify():
    c = Chart("How every number in Chapter 6 was produced, and how to repeat it",
              note="no cloud project, no key, no second machine: the report asks to be checked against the "
                   "repository, not against our laptops")
    c.n("start", "end", "a reviewer with the repository and a laptop", 0)
    c.n("be", "box", "cd backend, then python -m pytest -q", 1)
    c.n("r1", "io", "both suites on the in-memory double: 82 cases, no network", 2)
    c.n("fe", "box", "cd frontend, then npm run test:utils", 3)
    c.n("r2", "io", "the nine calendar cases, including the export folding", 4)
    c.n("sweep", "box", "python scripts/api_surface_sweep.py", 5)
    c.n("r3", "io", "every documented read: timed, sized, a 5xx fails the run", 6)
    c.n("open", "box", "start the server, open /docs and /api/v1/health", 7)
    c.n("r4", "io", "the mode it is running in, and the 83 operations listed", 8)
    c.n("end", "end", "the four commands are the verification; nothing else is trusted", 9)
    for a, b in [("start", "be"), ("be", "r1"), ("r1", "fe"), ("fe", "r2"), ("r2", "sweep"),
                 ("sweep", "r3"), ("r3", "open"), ("open", "r4"), ("r4", "end")]:
        c.e(a, b)
    c.render("fc-verify.png")



def calendar():
    c = Chart("The calendar screen: one array of rows, and every figure on it",
              note="no number on this screen is typed in: each one is a count of a row that exists, taken in "
                   "frontend/src/pages/CalendarPage.tsx")
    c.n("start", "end", "the screen is opened on a month", 0)
    c.n("rows", "io", "the rows arrive from GET /events, in whichever date shape was stored", 1)
    c.n("norm", "box", "every date is normalised, then keyed to a day", 2)
    c.n("map", "store", "eventsByDay: one map from a day to the rows on it", 3)
    c.n("filt", "dec", "is a type, a person or a range filtered on?", 4)
    c.n("only", "box", "filteredEvents keeps the matching rows only", 4, 0)
    c.n("counts", "box", "eight counters come off the same array: total, in view, next seven, overdue, in review, completed, unassigned, recorded past", 5)
    c.n("day", "dec", "did a day get clicked?", 6)
    c.n("panel", "box", "its rows are sorted by start time, with 99:99 for an untimed one", 6, 2)
    c.n("load", "box", "workload: the five busiest names, each as a share of the largest", 7)
    c.n("insight", "io", "the insight sentence is built from those counts, not asked of a model", 8)
    c.n("end", "end", "an empty day says so, and nothing is invented to fill it", 9)
    for spec in [("start", "rows", "", "down"), ("rows", "norm", "", "down"),
                 ("norm", "map", "", "down"), ("map", "filt", "", "down"),
                 ("filt", "only", "yes", "left"), ("filt", "counts", "no", "down"),
                 ("only", "counts", "", "down"), ("counts", "day", "", "down"),
                 ("day", "panel", "yes", "right"), ("day", "load", "no", "down"),
                 ("panel", "load", "", "down"), ("load", "insight", "", "down"),
                 ("insight", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-calendar.png")


def mywork():
    c = Chart("A person's own list: what GET /tasks does with every row",
              note="the same route that scores a row may queue a message about it, which is why the duplicate "
                   "guard in Fig. 5.19 has to exist - app/api/v1/tasks.py, get_tasks")
    c.n("start", "end", "a faculty member opens their own task list", 0)
    c.n("call", "io", "GET /api/v1/tasks, with no filter needed for their own rows", 1)
    c.n("who", "dec", "is the caller on the faculty tier?", 2)
    c.n("skip", "box", "rows that are not theirs are dropped: by id, then by name", 2, 0)
    c.n("read", "store", "the tasks collection once, or the sample rows if it is empty", 3)
    c.n("load", "box", "workload_map counts the open tasks per assignee before the loop", 4)
    c.n("filt", "dec", "does the row pass the filters asked for?", 5)
    c.n("next", "box", "next row", 5, 2)
    c.n("score", "box", "calculate_task_risk scores the row with that workload count", 6)
    c.n("high", "dec", "is the score at least 80 while the task is open?", 7)
    c.n("risk", "box", "DEADLINE RISK is queued at raised priority", 7, 0)
    c.n("past", "dec", "is the deadline already past?", 8)
    c.n("od", "box", "TASK OVERDUE, with the days counted out", 8, 2)
    c.n("row", "io", "the row arrives with its score, its band and the reasons", 9)
    c.n("ui", "box", "the client counts four states, and draws a badge only above 60", 10)
    c.n("end", "end", "one read that informs the person, and never says it twice", 11)
    for spec in [("start", "call", "", "down"), ("call", "who", "", "down"),
                 ("who", "skip", "yes", "left"), ("who", "read", "no", "down"),
                 ("read", "load", "", "down"), ("load", "filt", "", "down"),
                 ("filt", "next", "no", "right"), ("filt", "score", "yes", "down"),
                 ("score", "high", "", "down"), ("high", "risk", "yes", "left"),
                 ("high", "past", "no", "down"), ("risk", "past", "", "down"),
                 ("past", "od", "yes", "right"), ("past", "row", "no", "down"),
                 ("od", "row", "", "down"), ("row", "ui", "", "down"),
                 ("ui", "end", "", "down"),
                 ("next", "load", "the query is not a scope", "right", True)]:
        c.e(*spec)
    c.render("fc-mywork.png")


def analytics():
    c = Chart("Faculty analytics: the four terms, and the column left empty",
              note="the weights are constants in the file, and the empty column is a comment in the same "
                   "function - app/api/v1/analytics.py")
    c.n("start", "end", "the desk opens faculty analytics", 0)
    c.n("read", "store", "the task rows and every FACULTY profile are read", 1)
    c.n("any", "dec", "did any profile come back?", 2)
    c.n("names", "box", "the names are taken off the task rows instead", 2, 0)
    c.n("tally", "box", "per person: completed, on time, late, pending, overdue, and the progress sum", 3)
    c.n("rates", "box", "three rates: on time of completed, completed of total, progress of the pending", 4)
    c.n("load", "dec", "how many open tasks does the person carry?", 5)
    c.n("bal", "box", "none gives 50, one to three gives 100, four or five gives 70, otherwise 100 minus ten each", 5, 2)
    c.n("score", "box", "0.35 on time, plus 0.30 completion, plus 0.20 progress, plus 0.15 balance", 6)
    c.n("why", "box", "the explanation lines are chosen by the same numbers, with a recommendation under 75 or over 90", 7)
    c.n("none", "box", "average_completion_time is returned empty: the record keeps no completion timestamps", 8)
    c.n("sort", "io", "the list is sorted by score, highest first", 9)
    c.n("end", "end", "the empty column is the honest one, and it is labelled as such", 10)
    for spec in [("start", "read", "", "down"), ("read", "any", "", "down"),
                 ("any", "names", "no", "left"), ("any", "tally", "yes", "down"),
                 ("names", "tally", "", "down"), ("tally", "rates", "", "down"),
                 ("rates", "load", "", "down"), ("load", "bal", "", "right"),
                 ("bal", "score", "", "down"), ("load", "score", "", "down"),
                 ("score", "why", "", "down"), ("why", "none", "", "down"),
                 ("none", "sort", "", "down"), ("sort", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-analytics.png")


def dashboard():
    c = Chart("The desk's dashboard: where each figure on the page comes from",
              note="the fallbacks are literals in the component and they are named in the table in Sec. 6.4, "
                   "so the reader knows which figures on this page are measurements - "
                   "frontend/src/pages/Dashboard.tsx")
    c.n("start", "end", "the desk signs in and the dashboard is mounted", 0)
    c.n("three", "box", "three calls go out together, and each is allowed to fail alone", 1)
    c.n("gather", "store", "the counts, the recent activity rows, the assistant's summary", 2)
    c.n("ok", "dec", "did that one answer?", 3)
    c.n("real", "box", "the number is read off the record: employees, pending tasks, approvals", 3, 0)
    c.n("lit", "box", "the literal written in the component stands in: 4, 2, 9 and 92%", 4, 2)
    c.n("empty", "dec", "is the activity list empty?", 5)
    c.n("sample", "box", "the four sample rows in the file are shown, and are labelled nowhere", 5, 0)
    c.n("cards", "io", "four cards, three links to the desks, one line of insight", 6)
    c.n("role", "dec", "does the caller hold a desk role?", 7)
    c.n("fac", "box", "the same page, narrowed to the rows they may read", 7, 0)
    c.n("end", "end", "one page, two very different sets of numbers behind it", 8)
    for spec in [("start", "three", "", "down"), ("three", "gather", "", "down"),
                 ("gather", "ok", "", "down"), ("ok", "real", "yes", "left"),
                 ("ok", "lit", "no", "right"), ("real", "empty", "", "down"),
                 ("lit", "empty", "", "down"), ("empty", "sample", "yes", "left"),
                 ("empty", "cards", "no", "down"), ("sample", "cards", "", "down"),
                 ("cards", "role", "", "down"), ("role", "fac", "faculty", "left"),
                 ("role", "end", "desk", "down"), ("fac", "end", "", "down")]:
        c.e(*spec)
    c.render("fc-dashboard.png")



def main():
    print("drawing flowcharts:")
    signin(); join(); activity(); dates(); risk(); taskflow(); request(); approval()
    notify(); remind(); export(); aiflow(); perms(); verify()
    calendar(); mywork(); analytics(); dashboard()


if __name__ == "__main__":
    main()
