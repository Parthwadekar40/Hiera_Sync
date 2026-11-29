#!/usr/bin/env python
"""Draw every figure the campus-format report needs, from measured data.

    /home/user/tools/env/bin/python /home/user/tools/thesis/make_campus_figures.py

Two kinds of output:

  * diagrams and charts, whose numbers come from `measurements.json` (written by
    measure_report_facts.py, which drives the running application), and
  * screen plates, which are drawings of the interface as the components in
    frontend/src actually lay it out - a plate is labelled as a screen
    structure, never as a photograph of the screen.

Everything is set in the report's own scale: one figure unit is one point, so a
10 pt label here prints at 10 pt at the width the report places the file at.
Black ink on white, one grey for what the system refuses, no colour, 600 dpi,
tight bounding box.
"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/figures")
OUT.mkdir(parents=True, exist_ok=True)
MEAS = json.loads((HERE / "measurements.json").read_text())

GREY = "#F3F4F6"
LINE = 0.9
plt.rcParams.update({
    "font.family": "DejaVu Sans", "svg.fonttype": "none",
    "savefig.bbox": "tight", "savefig.pad_inches": 0.06, "figure.facecolor": "white",
})

SCREENS = ["/", "/login", "/register", "/dashboard", "/ai", "/employees", "/tasks", "/calendar",
           "/goals", "/task-requests", "/approvals", "/reports", "/settings", "/notifications",
           "/join-department", "/create-department"]


# --------------------------------------------------------------------- plumbing
def canvas(w, h):
    fig = plt.figure(figsize=(w / 72.0, h / 72.0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)          # top-down, so a layout reads like the screen
    ax.axis("off")
    for s in ax.spines.values():
        s.set_visible(False)
    return fig, ax


def wrap(text, width_pt, size):
    """Wrap a label so it can never widen the saved image beyond the canvas."""
    import textwrap
    per = max(int(width_pt / (size * 0.52)), 8)
    out = []
    for para in str(text).split("\n"):
        out.extend(textwrap.wrap(para, per, break_long_words=False) or [""])
    return "\n".join(out)


def box(ax, x, y, w, h, text="", size=9.5, bold=False, fill=None, dashed=False, align="center"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2",
                                linewidth=LINE, edgecolor="black",
                                facecolor=fill or "white",
                                linestyle=(0, (3, 2)) if dashed else "-"))
    if text:
        text = wrap(text, w - (12 if align == "center" else 14), size)
        if align == "center":
            ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
                    fontweight="bold" if bold else "normal", linespacing=1.3)
        else:
            ax.text(x + 5, y + h / 2, text, ha="left", va="center", fontsize=size,
                    fontweight="bold" if bold else "normal", linespacing=1.3)


def rows(ax, x, y, w, items, h=15, size=8.6, gap=2.5, fills=None):
    for i, it in enumerate(items):
        yy = y + i * (h + gap)
        ax.add_patch(Rectangle((x, yy), w, h, linewidth=LINE, edgecolor="black",
                               facecolor=(fills[i] if fills else "white")))
        ax.text(x + 5, yy + h / 2, wrap(it, w - 12, size), ha="left", va="center", fontsize=size,
                linespacing=1.2)
    return y + len(items) * (h + gap)


def arrow(ax, x1, y1, x2, y2, text="", dashed=False, size=8.2, label_dy=-3.5):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=LINE, color="black",
                                linestyle=(0, (3, 2)) if dashed else "-",
                                shrinkA=1, shrinkB=1))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + label_dy, text, ha="center", va="bottom",
                fontsize=size)


def foot(ax, x, y, text, width=420, size=8.0, italic=True, ha="center"):
    """A note inside a figure, wrapped so it cannot widen the saved image."""
    import textwrap
    per = max(int(width / (size * 0.50)), 20)
    lines = []
    for para in text.split("\n"):
        lines.extend(textwrap.wrap(para, per) or [""])
    for i, ln in enumerate(lines):
        ax.text(x, y + i * (size + 2.2), ln, ha=ha, va="center", fontsize=size,
                style="italic" if italic else "normal")
    return y + len(lines) * (size + 2.2)


def title(ax, y, text, size=11):
    ax.text(ax.get_xlim()[1] / 2, y, wrap(text, ax.get_xlim()[1] - 16, size), ha="center",
            va="center", fontsize=size, fontweight="bold", linespacing=1.25)


def save(fig, name):
    fig.savefig(OUT / name, dpi=600)
    plt.close(fig)
    print("   ", name)


def bar(name, labels, values, xlabel, note, w=440, h=200, colour_by=None, fmt="{:g}"):
    labels = [str(l) if len(str(l)) <= 30 else str(l)[:29] + "\u2026" for l in labels]
    lsize = 8.6 if max(len(str(l)) for l in labels) <= 22 else 7.2
    fig, ax = plt.subplots(figsize=(w / 72.0, h / 72.0))
    ypos = range(len(labels))[::-1]
    for y, lab, val in zip(ypos, labels, values):
        col = colour_by(lab, val) if colour_by else "white"
        ax.barh(y, val, height=0.62, color=col, edgecolor="black", linewidth=LINE)
        ax.text(val + max(values) * 0.012, y, fmt.format(val), va="center", fontsize=8.4)
    ax.set_yticks(list(ypos))
    ax.set_yticklabels(labels, fontsize=lsize)
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_xlim(0, max(values) * 1.16)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", labelsize=8.4)
    import textwrap as _tw
    note = "\n".join(_tw.wrap(note, max(int(w / (9.4 * 0.5)), 40), break_long_words=False))
    ax.set_title(note, fontsize=9.4, pad=6, linespacing=1.25)
    fig.tight_layout()
    save(fig, name)


# ------------------------------------------------------------------ ch3 / ch4
def date_policy():
    fig, ax = canvas(440, 196)
    title(ax, 12, "One normaliser, four input shapes, two tiers")
    inputs = ['"2026-08-05"', '"05 August 2026"', '"5 Aug 2026"', '"05/08/2026"', "empty or junk"]
    box(ax, 8, 34, 118, 118, "", fill=None)
    ax.text(67, 44, "typed or stored", ha="center", fontsize=8.6, style="italic")
    for i, t in enumerate(inputs):
        box(ax, 16, 54 + i * 19, 102, 15, t, size=8.4)
    box(ax, 168, 72, 106, 42, "to_iso_date()\nresolution order\nISO, human, five\npatterns, fallback", size=8.4, bold=False)
    arrow(ax, 126, 100, 166, 94)
    box(ax, 310, 60, 60, 30, "ISO date\nstored", size=8.6)
    arrow(ax, 276, 86, 308, 78)
    box(ax, 310, 104, 60, 30, "today\n(junk only)", size=8.6, fill=GREY)
    arrow(ax, 276, 100, 308, 116)
    box(ax, 404, 60, 30, 74, "", fill=None)
    ax.text(419, 97, "client\n+ server\nsame rule", ha="center", va="center", fontsize=7.8)
    foot(ax, 220, 172, "the write path is what makes the calendar filterable; the read path never "
                       "sees a human date", 424)
    save(fig, "cf3-6-dates.png")


def risk_pipeline():
    fig, ax = canvas(440, 188)
    title(ax, 12, "Algorithm 1 as it is written: tests, additions, then the clamp")
    box(ax, 10, 34, 118, 40, "status Completed or\nAwaiting Approval?", size=8.6)
    box(ax, 10, 92, 118, 34, "0, LOW, one factor line\n(returns here)", size=8.4, fill=GREY)
    arrow(ax, 69, 74, 69, 90, "yes", size=8.0)
    box(ax, 150, 34, 130, 40, "deadline parsed?\nno: treat as 10 days", size=8.6)
    arrow(ax, 128, 54, 148, 54, "no", size=8.0)
    adds = ["past: +90", "<=2 days: +50", "<=5 days: +30", "<50% and <=3: +25", "High: +15",
            "load>3: +20"]
    box(ax, 150, 84, 130, 66, "additive rules\n" + "\n".join(adds), size=8.2)
    arrow(ax, 215, 76, 215, 82)
    box(ax, 302, 84, 60, 30, "clamp\n5 to 95", size=8.6, bold=True)
    arrow(ax, 282, 100, 300, 100)
    box(ax, 376, 76, 56, 46, ">70 HIGH\n>40 MED\nelse LOW", size=8.2)
    arrow(ax, 364, 100, 374, 100)
    foot(ax, 220, 158, "the clamp is the part that was changed after review: 0 read as safety, "
                       "5 reads as low risk", 424)
    save(fig, "cf3-3-risk.png")


def permission_rule():
    fig, ax = canvas(440, 176)
    title(ax, 12, "Where a request is decided, and what a role can see")
    steps = ["bearer token", "decode + load profile", "inactive? refuse", "role allow-list\n(desktop writes)",
             "handler + scope"]
    x = 10
    for i, s in enumerate(steps):
        w = 84
        box(ax, x, 34, w, 38, s, size=8.2)
        if i < len(steps) - 1:
            arrow(ax, x + w, 53, x + w + 6, 53)
        x += w + 8
    ax.text(220, 84, "then the read is narrowed before the query, not after", ha="center",
            fontsize=8.4, style="italic")
    rows(ax, 40, 96, 360, [
        "tasks          any active account  ->  own assignment unless the desk role",
        "task requests  any active account  ->  own rows only",
        "notifications  any active account  ->  own rows + channel \"department\"",
        "approvals      raise: anyone  |  decide: desk roles only",
    ], h=15, size=8.2, fills=[GREY, None, None, None])
    foot(ax, 220, 158, "hiding a button in the client is a convenience; the dependency above "
                       "is the mechanism", 424)
    save(fig, "cf3-5-roles.png")


def ranking_pipelines():
    fig, ax = canvas(440, 176)
    title(ax, 12, "Three screens rank things, and all three compute")
    lanes = [
        ("task list", "Algorithm 1 per row", "score + level + factors", "sorted by the caller's need"),
        ("today, for a person", "50 x days overdue + risk + 30/15/5 + 10 x (4 - days)",
         "top five, renumbered", "reasons attached to each row"),
        ("action queue, for the desk", "overdue 100+n | risk 80+score/10 | approval 60 | load 50+n",
         "top ten, kind as label", "the kind column is the reason"),
    ]
    y = 30
    for name, rule, cut, extra in lanes:
        box(ax, 10, y, 96, 36, name, size=8.6, bold=True)
        box(ax, 112, y, 176, 36, rule, size=8.0)
        box(ax, 294, y, 60, 36, cut, size=8.0)
        box(ax, 360, y, 72, 36, extra, size=7.8, fill=GREY)
        arrow(ax, 106, y + 18, 110, y + 18)
        arrow(ax, 288, y + 18, 292, y + 18)
        arrow(ax, 354, y + 18, 358, y + 18)
        y += 44
    foot(ax, 220, 160, "no lane calls a model; the model writes sentences in one route only (SS5.2.6)",
         424)
    save(fig, "cf3-7-ranking.png")


def reminder_cycle():
    fig, ax = canvas(420, 176)
    title(ax, 12, "The sweep, and the two markers that make it idempotent")
    box(ax, 10, 32, 86, 34, "APScheduler\ncron 08:00 + 6 h", size=8.4)
    box(ax, 112, 32, 74, 34, "read events", size=8.4)
    arrow(ax, 98, 49, 110, 49)
    box(ax, 202, 24, 108, 26, "today .. +2 d, not\ndone, no reminded_at", size=8.0)
    box(ax, 202, 56, 108, 26, "date < today, no\noverdue_notified_at", size=8.0)
    arrow(ax, 188, 44, 200, 37)
    arrow(ax, 188, 56, 200, 68)
    box(ax, 324, 24, 44, 26, "notify\nnormal", size=8.0)
    box(ax, 324, 56, 44, 26, "notify\nraised", size=8.0)
    arrow(ax, 312, 37, 322, 37)
    arrow(ax, 312, 69, 322, 69)
    box(ax, 324, 90, 44, 26, "stamp the\nevent doc", size=8.0, fill=GREY)
    arrow(ax, 346, 82, 346, 88)
    foot(ax, 210, 106, "the marker lives on the record, so a restart, a re-run or a mid-cycle insert "
                       "cannot produce a second message for one event - and deleting the marker is the "
                       "only way to ask for one again", 404)
    save(fig, "cf3-8-reminders.png")


def privacy_boundaries():
    fig, ax = canvas(420, 190)
    title(ax, 12, "What leaves the deployment, and what never does")
    box(ax, 12, 30, 180, 130, "", fill=None)
    ax.text(102, 40, "inside the system", ha="center", fontsize=8.6, style="italic")
    rows(ax, 22, 50, 160, ["profile: name, institute email,", "role, department, active flag",
                           "password: bcrypt hash only", "records: activity, task, approval,",
                           "comment, attachment, goal", "uploads: one folder on the API host"],
         h=15, size=8.0)
    box(ax, 228, 30, 180, 60, "out, on purpose\n\nauth token to the client\n.ics / .csv the user exports\n"
                               "one optional model call\n(only when a key is set)", size=8.2)
    box(ax, 228, 100, 180, 60, "never\n\nemail to a person (helper unused)\nlocation or device id (not stored)\n"
                                "third-party analytics (none)\nmarks, fees, attendance (ERP's)", size=8.2,
        fill=GREY)
    arrow(ax, 194, 60, 226, 58)
    arrow(ax, 194, 130, 226, 130, "no path", size=7.6)
    foot(ax, 210, 172, "the department boundary is a query filter, and no database rules ship: the "
                       "API is the only client", 404)
    save(fig, "cf3-9-boundaries.png")


def stack_bands():
    fig, ax = canvas(440, 200)
    title(ax, 12, "The stack the report was built and verified with")
    bands = [
        ("presentation", "React 19.2 + TypeScript 6.0 + Vite 8.1 + Tailwind 4.3 + FullCalendar 6.1"),
        ("application", "FastAPI (Pydantic v2) - 18 route modules, 81 operations under /api/v1"),
        ("domain", "risk and ranking, date normaliser, notification helper, APScheduler jobs"),
        ("persistence", "Cloud Firestore, 16 top-level collections, one client wrapper"),
        ("optional", "Gemini 1.5 flash - prose only, 20 s timeout, absent by default"),
    ]
    y = 28
    for name, body in bands:
        box(ax, 10, y, 92, 26, name, size=8.8, bold=True)
        box(ax, 110, y, 322, 26, body, size=8.4, align="left")
        y += 32
    foot(ax, 220, y + 2, "the version numbers are the resolution the suites were run against; "
                         "requirements.txt is unpinned", 424)
    save(fig, "cf4-3-stack.png")


# ------------------------------------------------------------------------- ch5
def module_map():
    ops = MEAS["operations_per_module"]
    paths = {k: len(set(pp.split(" ", 1)[1] for pp in v)) for k, v in MEAS["module_paths"].items()}
    rows = []
    for tag, n in sorted(ops.items(), key=lambda kv: (-kv[1], kv[0])):
        f = "requests" if tag == "task-requests" else tag
        rows.append((f"{f}.py", n, paths.get(tag, 0)))
    w1, w2, w3 = 170, 130, 120
    h = 34 + 16 * (len(rows) + 1) + 46
    fig, ax = canvas(440, h)
    title(ax, 12, f"The {len(rows)} route modules under /api/v1, by operations exposed")
    for x0, w0, lab in ((10, w1, "file in backend/app/api/v1"), (186, w2, "operations"),
                        (320, w3, "distinct paths")):
        box(ax, x0, 26, w0, 15, lab, size=8.0, bold=True, fill=GREY)
    y = 42
    for f, n, pn in rows:
        for x0, w0, txt in ((10, w1, f), (186, w2, f"{n}"), (320, w3, f"{pn}")):
            ax.add_patch(Rectangle((x0, y), w0, 14, linewidth=LINE, edgecolor="black", facecolor="white"))
            ax.text(x0 + 5, y + 7, txt, fontsize=7.8, va="center")
        y += 16
    ax.add_patch(Rectangle((10, y), w1 + w2 + w3, 15, linewidth=LINE, edgecolor="black", facecolor=GREY))
    ax.text(15, y + 7.5, f"{len(rows)} modules", fontsize=7.8, va="center", fontweight="bold")
    ax.text(191, y + 7.5, f"{sum(ops.values())} operations over {sum(paths.values())} paths",
            fontsize=7.8, va="center", fontweight="bold")
    ax.text(325, y + 7.5, f"+ / and /health = {MEAS['all_operations']}", fontsize=7.0, va="center")
    foot(ax, 230, y + 26, "the counts come from the interface description the application generates, so this "
                          "table and the API page agree by construction; a module here is a file, not a layer",
         424, 7.6)
    save(fig, "cf5-2-modules.png")


def defects_figure():
    fig, ax = canvas(440, 210)
    title(ax, 12, "The four defects that made the system unusable, and what each one taught")
    items = [
        ("project id set twice", "sign-in said no such user,\npassword was correct",
         "the file decides; a mismatch is logged", "never configure an identity twice"),
        ("cold-start deadlock", "nobody could approve anyone\non an empty database",
         "first department may be claimed;\ngrant_access.py repairs it", "test the empty database first"),
        ("casing of the email", "a capital letter locked a\nperson out",
         "normalise on write, tolerate\non every read path", "the login route alone is not enough"),
        ("trailing slash on a collection", "a PUT looked like a no-op\n(307 dropped the body)",
         "canonical bare paths answer\ndirectly", "check the wire, not the algorithm"),
    ]
    y = 26
    for sym, seen, fix, lesson in items:
        box(ax, 8, y, 88, 38, sym, size=7.6, bold=True, align="left")
        box(ax, 102, y, 104, 38, seen, size=7.2)
        box(ax, 212, y, 116, 38, fix, size=7.2)
        box(ax, 334, y, 98, 38, lesson, size=7.2, fill=GREY)
        y += 44
    foot(ax, 220, y + 2, "each one is pinned by a case in tests/, so the fix cannot quietly be undone",
         424)
    save(fig, "cf5-5-defects.png")


def suite_figure(suites):
    labels = [s["asset"].split("/")[-1].replace(".py", "").replace(".test.mjs", "") for s in suites]
    pairs = [(l, s["cases"], s["asserts"]) for l, s in zip(labels, suites)]
    fig, ax = canvas(420, 160)
    title(ax, 10, "What ships as evidence")
    y = 30
    maxv = max(max(p[1], p[2]) for p in pairs)
    for lab, cases, asserts in pairs:
        ax.text(6, y + 8, lab, fontsize=8.4, ha="left", va="center")
        for x0, val, text, fill in ((96, cases, f"{cases} cases", None), (232, asserts, f"{asserts} asserts", GREY)):
            w = int(90 * val / maxv)
            ax.add_patch(Rectangle((x0, y), max(w, 6), 14, linewidth=LINE, edgecolor="black",
                                   facecolor=fill or "white"))
            ax.text(x0 + max(w, 6) + 4, y + 7, text, fontsize=7.8, va="center")
        y += 26
    tot_cases = sum(p[1] for p in pairs)
    tot_asserts = sum(p[2] for p in pairs)
    secs = round(sum(s["seconds"] for s in suites), 1)
    foot(ax, 6, y + 4, f"total {tot_cases} cases, {tot_asserts} assertions, about {secs} s end to "
                       f"end, no credentials and no network", 404, 8.2, ha="left")
    save(fig, "cf5-4-suites.png")


# --------------------------------------------------------------- screen plates
def plate(name, heading, url, active, right, blocks, w=430, h=250, foot_=None):
    """Drawn to order: the canvas grows if the blocks need more room."""
    """A drawing of a screen: chrome, sidebar, and the parts the component renders."""
    fig, ax = canvas(w, h)
    ax.add_patch(Rectangle((0, 0), w, 18, linewidth=LINE, edgecolor="black", facecolor=GREY))
    ax.text(6, 9, url, fontsize=8.0, va="center")
    ax.text(w - 6, 9, "HieraSync AI", fontsize=8.0, va="center", ha="right", fontweight="bold")
    ax.add_patch(Rectangle((0, 18), 96, h - 18, linewidth=LINE, edgecolor="black", facecolor="white"))
    for i, scr in enumerate(SCREENS):
        yy = 26 + i * 13.2
        if yy > h - 8:
            break
        if scr == active:
            ax.add_patch(Rectangle((3, yy - 4.6), 90, 11.5, linewidth=0, facecolor=GREY))
        ax.text(7, yy, scr, fontsize=6.6, va="center",
                fontweight="bold" if scr == active else "normal")
    ax.text(110, 30, wrap(heading, w - 122, 10.0), fontsize=10.0, fontweight="bold", va="center",
            linespacing=1.2)
    if right:
        ax.text(w - 8, 32, right, fontsize=7.8, va="center", ha="right", style="italic")
    y = 46
    for block in blocks:
        kind, payload = block[0], block[1]
        tall = block[2] if len(block) > 2 else 16
        if kind == "row":
            box(ax, 110, y, w - 118, tall, payload[0], size=7.6, align="left")
            y += tall + 6
        elif kind == "grid":
            n = len(payload)
            cw = (w - 118 - 6 * (n - 1)) / n
            for i, t in enumerate(payload):
                box(ax, 110 + i * (cw + 6), y, cw, 30, t, size=7.4)
            y += 36
        elif kind == "table":
            heads, body = payload
            cw = (w - 118) / len(heads)
            for i, hh in enumerate(heads):
                box(ax, 110 + i * cw, y, cw, 14, hh, size=7.0, bold=True, fill=GREY)
            y += 16
            for r in body:
                lines = max(str(c).count("\n") for c in r) + 1
                rh = 13 + 8.0 * (lines - 1)
                for i, cell in enumerate(r):
                    box(ax, 110 + i * cw, y, cw, rh, cell, size=6.8)
                y += rh + 2.5
            y += 3
        elif kind == "note":
            box(ax, 110, y, w - 118, 30, payload, size=7.2, fill=GREY)
            y += 32
        elif kind == "gap":
            y += payload
    if foot_:
        foot(ax, (110 + w) / 2, h - 10, foot_, w - 128, 7.4)
    save(fig, name)


def plates():
    plate("cf5-7-auth.png", "Create an account, and the two failures", "localhost:5173/register",
          "/register", "one plate for two screens",
          [("grid", ["name", "institute email\n(lowercased on write)", "password",
                     "role: one of 10"]),
           ("row", ["POST /auth/register -> profile written PENDING (hosted) or active (demo)"], 20),
           ("grid", ["unknown address:\n\"no account with this email\"",
                     "wrong password:\n\"incorrect password\""]),
           ("note", "a pending account is answered by /join only - which is why the plate shows the "
                    "department screen as its next step")],
          foot_="as implemented in frontend/src/pages/Auth/Register.tsx and Login.tsx")

    plate("cf5-8-department.png", "A department, its code, and the request the desk decides",
          "localhost:5173/create-department", "/create-department", "cold start",
          [("grid", ["name", "8-character code\nreturned once", "first account becomes\nthe desk + active"]),
           ("row", ["a second account enters the code on /join-department"], 16),
           ("table", (["requester", "role", "status", "asked"],
                      [["Ms Teacher Tester", "FACULTY", "PENDING", "just now"]])),
           ("note", "approve writes the department on the profile, activates the account, and queues one "
                    "notification")],
          foot_="GET /departments/me and /join/pending are the two reads behind this plate")

    plate("cf5-10-modal.png", "Planning an activity", "localhost:5173/calendar", "/calendar",
          "desk role",
          [("table", (["field", "value in the form", "stored as"],
                      [["title", "Guest lecture: retrieval", "text"],
                       ["date", "05 August 2026", "2026-08-05"],
                       ["start / end", "11:00 / 12:30", "end must be later"],
                       ["type, venue", "Lecture, Seminar Hall", "clearable with \"\""],
                       ["person", "Dr. Animesh Tayal", "display name (SS5.5)"],
                       ["status", "Planned", "4-stage rail"]])),
           ("note", "one refusal is on purpose: a timed activity whose end is not after its start is a 422 "
                    "that names the field")],
          foot_="as implemented in CalendarPage.tsx and the activity dialog it opens")

    plate("cf5-11-calendar.png", "The month a department runs on", "localhost:5173/calendar", "/calendar",
          "filtered: type = Lecture",
          [("row", ["day rail at the left | chips carry the responsible person and the room"], 16),
           ("grid", ["Planned 6", "Ongoing 3", "Completed 12", "Archived 4"]),
           ("table", (["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
                      [["", "Review\nHOD", "Lecture\nA-204", "", "Lab run\nTA-1", ""],
                       ["", "", "Guest lecture\nSem Hall", "Internal\nreview", "", ""]])),
           ("note", "a drag to another day is applied on screen first and rolled back with a message if the "
                    "server refuses")],
          foot_="FullCalendar month view; the three filters are server-side query parameters")

    plate("cf5-13-board.png", "The board as the desk sees it", "localhost:5173/tasks", "/tasks",
          "all open work",
          [("table", (["task", "assignee", "due", "prog", "risk"],
                      [["Collect review forms", "Mr. A. Gupta", "-2 d", "20%", "90 HIGH"],
                       ["Room booking audit", "Ms T. Beer", "1 d", "30%", "95 HIGH"],
                       ["NVCC lab register", "Mr. T. Kesharwani", "4 d", "60%", "30 LOW"],
                       ["Alumni seminar log", "Mr. P. Wadekar", "11 d", "70%", "5 LOW"]])),
           ("note", "risk is computed on read, never stored: an untouched task ages without a write")],
          foot_="GET /tasks with no desk role returns only the caller's rows")

    plate("cf5-14-mytasks.png", "One person's list, ranked", "localhost:5173/tasks", "/tasks",
          "faculty view",
          [("table", (["#", "task", "why", "score"],
                      [["1", "Room booking audit", "due in 1 d; 30% done; load 5", "95"],
                       ["2", "Collect review forms", "overdue 2 d; High", "90"],
                       ["3", "NVCC lab register", "4 d left; 60%", "30"]])),
           ("row", ["expanded row: \"Progress is only 30%.\" / \"Faculty workload is high (5 active tasks).\""],
            22),
           ("note", "the number a person can argue with is the point: each factor line is printed under the row")],
          foot_="Algorithm 2 in SS3.3 produces exactly this order")

    plate("cf5-15-approvals.png", "The desk's queue and the decision", "localhost:5173/approvals",
          "/approvals", "ordered by need",
          [("table", (["item", "requester", "waiting", "priority", "why now"],
                      [["Lab consumables", "Mr. Kesharwani", "9 d", "Medium", "waiting time"],
                       ["Guest hall booking", "Ms Beer", "2 d", "High", "priority + wait"]])),
           ("grid", ["approve", "reject", "comment", "withdraw (owner, pending only)"]),
           ("note", "a second identical decision returns the record unchanged and queues no message")],
          foot_="GET /approvals?status=PENDING, plus the weighted top three from the AI route")

    plate("cf5-16-request-task.png", "A request, and the task it became", "localhost:5173/task-requests",
          "/task-requests", "one write, two records",
          [("grid", ["request row\ntitle, requester, need\nstatus APPROVED",
                     "created task\nsame title and assignee\ncreated_task_id set",
                     "the link goes both ways\nrequest_id on the task"]),
           ("row", ["approving builds the task payload from the request plus whatever the desk edits, then "
                    "calls the same create path"], 22),
           ("note", "retrying the approval is a 400, so a dialog left open cannot create a second task")],
          foot_="PATCH /task-requests/{id} then POST /tasks - one request in, one record out")

    plate("cf5-18-notifications.png", "The feed a person reads", "localhost:5173/notifications",
          "/notifications", "bell: 4 unread",
          [("table", (["when", "type", "message", "read"],
                      [["08:00", "reminder", "Guest lecture is in 2 days", "no"],
                       ["yesterday", "approval", "Your request was approved", "yes"]])),
           ("row", ["filters: type | priority | unread     actions: mark one, mark all, open the screen"], 18),
           ("grid", ["GET /health", "\"status\": \"ok\"", "\"database\": \"memory\""]),
           ("note", "the right-hand block is the readiness answer the same page is built on")],
          foot_="own rows + the department channel; bodies are written by our code, never by a model")

    plate("cf5-19-summary.png", "The same week, with and without the model", "localhost:5173/ai", "/ai",
          "source line differs",
          [("grid", ["no key configured\n\n\"3 activities, 2 tasks due, 1 approval\nwaiting.\" "
                     "source: computed",
                     "key configured\n\nsame facts, reworded by the model\nsource: gemini-1.5-flash"]),
           ("note", "the numbers above the sentence come from the database in both cases; the model only ever "
                    "touches the wording"),
           ("row", ["five of the six assistant routes never call it: summary, today, queue, suggestion, "
                    "notification digest"], 20)],
          foot_="one call, 20 s timeout, and the computed text is kept if it fails")

    plate("cf5-20-analytics.png", "Faculty analytics, including the empty column", "localhost:5173/reports",
          "/reports", "desk role",
          [("table", (["person", "on time", "done", "progress", "balance", "score", "avg close"],
                      [["Mr. A. Gupta", "82%", "75%", "54%", "0.6", "70.9", ""],
                       ["Ms. T. Beer", "64%", "50%", "61%", "0.8", "60.6", ""]])),
           ("note", "the last column is empty because completion is not timestamped - a number there would "
                    "be invented, so there is none"),
           ("row", ["score = 0.35 on-time + 0.30 completion + 0.20 progress + 0.15 balance"], 16)],
          foot_="GET /analytics/faculty-performance")


# ------------------------------------------------------------------------- ch6
def read_shape():
    ops = dict(MEAS["operations_per_module"])
    labels = sorted(ops, key=lambda k: -ops[k])
    bar("cf6-1-operations.png", labels[::-1], [ops[k] for k in labels[::-1]],
        "documented operations under /api/v1",
        f"{MEAS['total_operations']} operations over {MEAS['documented_paths']} paths under /api/v1, counted "
        f"from the generated interface description")


def sweep_chart():
    tally = {int(k): v for k, v in MEAS["sweep"]["tally"].items()}
    labels = ["200 answered", "404 no such id", "4xx other", "5xx"]
    vals = [tally.get(200, 0), tally.get(404, 0),
            sum(v for k, v in tally.items() if 400 <= k < 500 and k != 404),
            sum(v for k, v in tally.items() if k >= 500)]
    bar("cf6-2-sweep.png", labels[::-1], vals[::-1], "operations",
        f"all {MEAS['sweep']['count']} documented GETs, in-memory double, one desk account",
        colour_by=lambda lab, v: GREY if lab.startswith("5xx") else ("white" if v else "#DDDDDD"))


def latency_chart():
    rows = sorted(MEAS["sweep"]["rows"], key=lambda r: r["ms"])
    keep = rows[::max(1, len(rows) // 18)]
    labels = [r["path"].replace("/api/v1/", "") for r in keep]
    vals = [r["ms"] for r in keep]
    bar("cf6-3-latency.png", labels[::-1], vals[::-1], "wall-clock ms per call",
        f"median {MEAS['sweep']['median_ms']} ms, slowest {MEAS['sweep']['max_ms']} ms "
        f"(TestClient, no network)", fmt="{:.1f}")


def payload_chart():
    rows = sorted(MEAS["sweep"]["rows"], key=lambda r: -r["bytes"])[:14]
    labels = [r["path"].replace("/api/v1/", "") for r in rows]
    vals = [r["bytes"] for r in rows]
    bar("cf6-5-payload.png", labels[::-1], vals[::-1], "bytes returned",
        f"one desk account on seeded sample data; {MEAS['sweep']['total_bytes']:,} bytes for all "
        f"{MEAS['sweep']['count']} reads")


def risk_chart():
    data = MEAS["risk"]
    labels = [d["label"] for d in data]
    vals = [d["score"] for d in data]

    def colour(lab, v):
        return GREY if v > 70 else ("white" if v <= 40 else "#DDDDDD")

    bar("cf6-4-risk.png", labels[::-1], vals[::-1], "risk score, floor 5 / cap 95",
        "the shipped calculate_task_risk(), scored today - grey is HIGH, none of these are 0 except a "
        "closed task", colour_by=colour)


def health_figure():
    """What the one unversioned route answers, printed as it came back."""
    h = MEAS.get("health", {})
    body = h.get("body", {})
    fig, ax = canvas(340, 190)
    ax.text(8, 12, "GET /health", fontsize=8.4, fontweight="bold", va="center")
    ax.add_patch(rect(8, 22, 324, 118, lw=0.8))
    lines = ["{"]
    for k, v in body.items():
        sv = "null" if v is None else ('"%s"' % v)
        lines.append(f'    "{k}": {sv},')
    lines[-1] = lines[-1].rstrip(",")
    lines.append("}")
    ax.text(18, 36, "\n".join(lines), fontsize=8.0, va="top", linespacing=1.55, family="DejaVu Sans")
    ax.text(170, 158, "no key, no project, no cloud call: the mode it is running in is what the "
                      "application reports,\nso a reader is never left guessing whether the numbers "
                      "came from a demonstration. Measured " + str(h.get("measured_on", "")) + ".",
            fontsize=7.2, ha="center", va="center", style="italic", linespacing=1.5)
    save(fig, "cf6-6-health.png")


def needs_figure():
    fig, ax = canvas(420, 176)
    title(ax, 12, "What the department's papers could and could not answer")
    rowsdata = [("a row is written when an activity is held", "no place for \"who owes this, by when\"",
                 "status is a field on the record"),
                ("one sheet, one row per activity", "the date column carries two notations",
                 "dates normalised on write, both tiers"),
                ("a note in a tray", "cannot say what is waiting, or how long",
                 "queue ordered by waiting time, with the reason"),
                ("nothing on any page", "hours lost are not recorded", "no hours-saved claim anywhere (SS6.4)")]
    y = 30
    for seen, missing, became in rowsdata:
        box(ax, 10, y, 132, 28, seen, size=7.6)
        box(ax, 150, y, 132, 28, missing, size=7.6, fill=GREY)
        box(ax, 290, y, 120, 28, became, size=7.6)
        arrow(ax, 143, y + 14, 148, y + 14)
        arrow(ax, 283, y + 14, 288, y + 14)
        y += 34
    foot(ax, 210, y + 2, "read off the register pages, the shared sheet and the note forms reproduced "
                         "in Appendix VIII", 404)
    save(fig, "cf6-7-needs.png")


def procedure_figure():
    fig, ax = canvas(420, 150)
    title(ax, 12, "The verification a reviewer can repeat, in four steps")
    steps = [("1", "cd backend\npython -m pytest -q", "82 cases"),
             ("2", "cd frontend\nnpm run test:utils", "9 cases"),
             ("3", "python scripts/\napi_surface_sweep.py", "35 reads, no 5xx"),
             ("4", "open /health\nand /docs", "mode + 83 operations")]
    x = 12
    for n, cmd, res in steps:
        box(ax, x, 34, 22, 44, n, size=9.5, bold=True)
        box(ax, x + 26, 34, 74, 44, cmd, size=7.4)
        box(ax, x + 26, 84, 74, 18, res, size=7.2, fill=GREY)
        x += 104
    foot(ax, 210, 116, "nothing here needs a cloud project, an API key, a second machine, or our "
                       "laptops", 404, 8.2)
    save(fig, "cf6-8-procedure.png")


def letterhead():
    fig, ax = canvas(485, 92)
    ax.plot([6, 479], [10, 10], color="black", lw=1.6)
    ax.plot([6, 479], [84, 84], color="black", lw=0.7)
    ax.text(242, 30, "S. B. JAIN INSTITUTE OF TECHNOLOGY, MANAGEMENT & RESEARCH, NAGPUR",
            ha="center", fontsize=11.5, fontweight="bold")
    ax.text(242, 48, "(An Autonomous Institute, Affiliated to RTMNU, Nagpur)", ha="center", fontsize=9,
            style="italic")
    ax.text(242, 66, "Department of Computer Science and Engineering (Artificial Intelligence and Machine "
                     "Learning)", ha="center", fontsize=8.6)
    save(fig, "cf-letterhead.png")



def dashboard_plate():
    plate("cf6-2-dashboard.png", "The desk's own page, on the department's records",
          "localhost:5173/dashboard", "/dashboard", "DEPARTMENT STATUS",
          [("row", ["one card per question the desk asks on Monday morning, each of them a link"], 16),
           ("grid", ["Total Faculty\n/ Staff", "Pending\nTasks", "Pending\nApprovals",
                     "AI Automation\nScore"]),
           ("row", ["View Faculty Directory   |   View Pending Tasks   |   View Pending Approvals   |   "
                    "View Performance Reports"], 16),
           ("note", "the three left-hand figures are counts the server computes from the records; the fourth "
                    "is one of the four literals named in SS6.4, and it is the only number on this plate that "
                    "does not move"),
           ("gap", 4),
           ("row", ["an account with nothing pending sees zeros here, which is the point of the screen"], 16)],
          foot_="as implemented in frontend/src/pages/Dashboard.tsx; the values are deliberately not filled in")



def main():
    print("drawing:")
    date_policy()
    risk_pipeline()
    permission_rule()
    ranking_pipelines()
    reminder_cycle()
    privacy_boundaries()
    stack_bands()
    module_map()
    suite_figure(MEAS["suites"])
    defects_figure()
    plates()
    read_shape()
    sweep_chart()
    latency_chart()
    risk_chart()
    payload_chart()
    health_figure()
    needs_figure()
    procedure_figure()
    dashboard_plate()
    letterhead()


if __name__ == "__main__":
    main()
