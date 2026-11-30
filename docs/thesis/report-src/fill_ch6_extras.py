#!/usr/bin/env python
"""Replace two of the three Chapter 6 photograph slots with things that exist.

Matched on content rather than on figure number, because the numbering pass moves them.
The .ics evidence became two verbatim listings of files the shipped writer produced in this
session (docs/thesis/export-sample.ics and .csv), and the dashboard became a drawn plate like
the other twelve. The scan of the department's register pages stays a box: it is the one piece
of evidence only the office can supply.
"""
import pathlib
import re

MD = pathlib.Path("/home/user/Hiera_Sync/docs/thesis/report-src/thesis_content2.md")
text = MD.read_text()

SHOT = re.compile(r"\[\[SCREENSHOT [\d.]+\]\][^\n]*(?:\n(?!\[\[|\n)[^\n]*)*\n*")


def slot_containing(needle):
    for mo in SHOT.finditer(text):
        if needle in mo.group(0):
            return mo
    return None


mo = slot_containing("exported .ics opened in")
if mo:
    block = ("[[SRCFILE docs/thesis/export-sample.ics | 1 | 22 | Twenty-two of the 86 lines the export "
             "produced, 2,770 bytes for eight activities: note the fold at 75 octets and the day after the "
             "event as DTEND]]\n\n"
             "[[SRCFILE docs/thesis/export-sample.csv | 1 | 12 | The same eight activities as CSV, in the "
             "nine columns the calendar screen offers, with the header row]]\n\n")
    text = text[:mo.start()] + block + text[mo.end():]
    print("export photograph slot replaced by two verbatim listings")

mo = slot_containing("dashboard after signing in as the desk")
if mo:
    text = text[:mo.start()] + ("[[FIGURE cf6-2-dashboard.png | 6.99 | The desk's dashboard as the component "
                                "lays it out, with the literal named in §6.4 standing in its own card | 430]]"
                                "\n\n") + text[mo.end():]
    print("dashboard slot replaced by a drawn plate")

LEAD = re.compile(r"Three pictures belong to this chapter.*?prompt\.txt\.", re.S)
new_lead = ("Three things belong in this chapter as evidence rather than as description, and they are in the "
            "order of\nhow much they prove. The first is the export: the listing below is the file the shipped "
            "client-side\nwriter produced from the eight activities the seeded calendar holds, printed exactly "
            "as it was written,\nwith its line count and its byte count in the caption; anyone can make the same "
            "file by opening the\ncalendar and pressing Export. The second is the desk's own screen, drawn as a "
            "plate for the reason §5.2\ngives: a plate is evidence about structure, not about a Tuesday "
            "afternoon. The third is the paper the\nneeds analysis was written from, and that box stays empty "
            "because a scan of the department's register is\nthe one thing in this report that we cannot supply "
            "ourselves.")
text, n_lead = LEAD.subn(new_lead, text, count=1)
print("lead paragraph reworded:", n_lead)
print("photo slots left:", len(re.findall(r"^\[\[SCREENSHOT", text, re.M)))

MD.write_text(text)
