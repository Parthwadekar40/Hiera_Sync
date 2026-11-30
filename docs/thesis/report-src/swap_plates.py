#!/usr/bin/env python
"""Replace the drawn screen plates with flow charts of the code they describe.

    /home/user/tools/env/bin/python /home/user/tools/thesis/swap_plates.py

Each edit is anchored on the caption text rather than on a figure number, because
`renumber.py` moves the numbers afterwards. Two flow charts have no plate to
replace - the permissions chain and the export writer - so they are inserted next
to the source extract each one belongs with, under a number no prose reference
uses (5.91, 6.91), which the numbering pass then replaces with the real one.
"""
import pathlib
import re

MD = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md")
text = MD.read_text()
before = text

SWAPS = [
    # (old marker file, new marker file, new caption)
    ("cf3-3-risk.png", "fc-risk.png",
     "Flow chart of Algorithm 1 as it is written: the early return, the six additive rules, then the clamp"),
    ("cf3-6-dates.png", "fc-dates.png",
     "Flow chart of the one date normaliser both tiers call, in the order it tries"),
    ("cf3-8-reminders.png", "fc-remind.png",
     "Flow chart of the reminder sweep, and of the two markers that make re-running it harmless"),
    ("cf5-7-auth.png", "fc-signin.png",
     "Flow chart of sign-in: what the server checks, and which of the two failures it answers with"),
    ("cf5-8-department.png", "fc-join.png",
     "Flow chart of starting a department, and of the first approval that makes it usable"),
    ("cf5-10-modal.png", "fc-activity.png",
     "Flow chart of writing an activity to the department calendar, field by field"),
    ("cf5-11-calendar.png", "fc-calendar.png",
     "Flow chart of the calendar screen: one array of rows, and where every figure on it comes from"),
    ("cf5-13-board.png", "fc-task.png",
     "Flow chart of a task, from assignment to closure, with the two queues it passes through"),
    ("cf5-14-mytasks.png", "fc-mywork.png",
     "Flow chart of the listing route: what GET /tasks does with every row it hands back"),
    ("cf5-15-approvals.png", "fc-approval.png",
     "Flow chart of the approvals desk: one queue, two outcomes, and no second message"),
    ("cf5-16-request-task.png", "fc-request.png",
     "Flow chart of a task request, and of the task that comes out of approving it"),
    ("cf5-18-notifications.png", "fc-notify.png",
     "Flow chart of how one message reaches one person, and of why it is not sent twice"),
    ("cf5-19-summary.png", "fc-ai.png",
     "Flow chart of an assistant screen: compute first, phrase second, fall back always"),
    ("cf5-20-analytics.png", "fc-analytics.png",
     "Flow chart of faculty analytics: the four weighted terms, and the column left empty on purpose"),
    ("cf6-2-dashboard.png", "fc-dashboard.png",
     "Flow chart of the desk's dashboard, and of where each figure on the page comes from"),
    ("cf6-8-procedure.png", "fc-verify.png",
     "Flow chart of the verification a reviewer can repeat, in four steps"),
]

changed = []
for old, new, cap in SWAPS:
    pat = re.compile(r"^\[\[FIGURE " + re.escape(old) + r" \| (\d+\.\d+) \| .*?\| (\d+)\]\]\s*$", re.M)
    m = pat.search(text)
    if not m:
        print(f"  MISS {old}")
        continue
    width = "470"
    text = pat.sub(f"[[FIGURE {new} | {m.group(1)} | {cap} | {width}]]", text, count=1)
    changed.append(old)

# ---- the two flow charts that replace nothing, inserted beside their source extract
INS = [
    ("[[SRCFILE backend/app/auth/permissions.py",
     "[[FIGURE fc-perms.png | 5.91 | Flow chart of what every protected request passes through, in order "
     "| 470]]\n\n"),
    ("[[SRCFILE docs/thesis/export-sample.ics",
     "[[FIGURE fc-export.png | 6.91 | Flow chart of exporting the week the screen is showing | 470]]\n\n"),
]
for anchor, block in INS:
    i = text.find(anchor)
    if i < 0:
        print("  MISS anchor:", anchor)
        continue
    text = text[:i] + block + text[i:]
    changed.append(block.split()[1])

NOTE = """<!--FILL:ch5-plates-note-->
Every figure in this section is a flow chart or a diagram of something that is in the repository: a handler, a
dependency, a route, a writer. Nothing here is a picture of a screen, because a picture of a screen would show
one afternoon of one machine and would prove nothing about the code. Each drawing was laid out from the file
named under it, one shape per step, and each label is the wording the source uses, so a reader who opens that
file finds the same sequence. The photographs that belong in Chapter 6 are the ones that cannot be drawn: the
paper the needs analysis was written from, and the export read back by another client."""
text = re.sub(r"<!--FILL:ch5-plates-note-->.*?(?=\n\n###5\.2\.1)", NOTE + "\n\n", text, count=1, flags=re.S)

CH6 = """Three things belong in this chapter as evidence rather than as description, and they are in the order of
how much they prove. The first is the export: the listing below is the file the shipped client-side writer
produced from the eight activities the seeded calendar holds, printed exactly as it was written, with its line
count and its byte count in the caption; anyone can make the same file by opening the calendar and pressing
Export, and the flow chart after it is the writer that produced it, step by step. The second is where the
desk's own screen gets its numbers, drawn as a flow chart for the reason §5.2 gives: a picture of the page
would be evidence about one afternoon, while the drawing is evidence about the code. The third is the paper
the needs analysis was written from, and that box stays empty because a scan of the department's register is
the one thing in this report that we cannot supply ourselves."""
text = re.sub(r"Three things belong in this chapter as evidence.*?supply ourselves\.", CH6, text, count=1,
              flags=re.S)

assert text != before
MD.write_text(text)
print(f"swapped {len(changed)} figure slots")
print("markers now:", len(re.findall(r"^\[\[FIGURE", text, re.M)),
      "| cf5/cf6 screen plates left:", len(re.findall(r"cf5-\d+-[a-z]+\.png|cf6-2-dashboard", text)))
