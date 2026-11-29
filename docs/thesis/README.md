# Project report, college format

    HieraSync_Project_Report.docx  the report itself. Open it in Word; everything is editable text.
    prompt.txt                     every picture the report needs: what it shows, where it sits,
                                   how to draw it, and which scans to paste
    figures/                       the six analysis diagrams, 300 dpi PNG plus editable SVG
    report-src/                    the two source files and the formatter the .docx is built from

## Editing

Change the .docx directly if it is one line or one paragraph. Use `report-src/`
when something has to change in several places at once, because that is where
the single copy of each item lives:

    thesis_vars.py     cover names, roll numbers, guide, coordinator, HOD, principal,
                       session and course code, the vision/mission/PEO block, the
                       abstract, the acknowledgement, abbreviations, references,
                       the list-of-publication rows, the appendix slots, the user manual
    thesis_content.md  the eight chapters, in a five-markup subset:

        #CH1 TITLE              chapter, gets a divider page and a chapter opener
        ##1.1 TITLE             section heading, 14 bold, goes into the index
        ###5.1.1 TITLE          sub-heading, 12 bold
        ####text                inline bold head, not numbered
        [[FIGURE f.png | 5.2 | caption | 14.5]]     file, number, caption, width in cm
        [[TABLE Table - 2.1: title | A | B | C]]    then one row per line, split by |
        [[SRCFILE path | function | lines | note]]   pulls a real excerpt out of the repo
        [[TODO]] text           a yellow box for something only you can supply
        [[NOTE]] text           an instruction to the reader, shaded, not part of the text
        [[PAGEBREAK]]

Build it (python-docx is the only dependency; the sandbox has it at
`/home/user/tools/thesisenv`, elsewhere `pip install python-docx`):

    python docs/thesis/report-src/build_thesis.py

The figures it inserts are taken from `docs/thesis/figures/` and `docs/figures/`,
so drop a replacement PNG with the same name there and rebuild.

## Page numbers

The INDEX, the LIST OF FIGURES and the LIST OF TABLES carry Word `PAGEREF`
fields rather than typed digits, so the numbers fill themselves: open the file
and let Word update the fields when it offers to, or press Ctrl+A then F9 before
printing. The folio in the footer is a `PAGE` field with lower-roman front
matter, arabic from Chapter 1, and the cover unnumbered, which is what the
sample report does.

## What still needs a human

The last page of the .docx is a checklist of every yellow box: the college logo,
the signed certificate, the twelve module screenshots (their shots and settings
are listed in `prompt.txt`), the similarity report, and the certificates and
receipts in Appendix VII. Search the document for `[ ` to jump between them,
and delete the checklist page before binding.
