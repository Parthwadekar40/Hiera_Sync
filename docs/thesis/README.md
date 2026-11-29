# Project report, in the college's approved format

    HieraSync_Project_Report.docx  the report itself, 78-odd pages, Letter size.
                                   Open it in Word; everything is editable text.
    prompt.txt                     every picture the report still needs: the 14
                                   screenshots to take, the 11 diagrams that are
                                   already in, the scans for the appendices, and
                                   the house rules for redrawing a diagram
    figures/                         the six analysis diagrams, 300 dpi PNG plus
                                     editable SVG, and (when you add it) the
                                     college logo
    report-src/                      the two source files and the formatter the
                                     .docx is built from

The format is copied page by page from the report the guide approved for another
team in this department, measured off its PDF: US Letter 8.5 x 11 in, margins
64 / 59 / 57.6 / 57.6 pt with the footer at 34 pt, Times New Roman 11 pt at 1.5
spacing justified with a 1.17 cm first-line indent, one continuous upper-roman
folio from the cover, `CHAPTER NO. n` divider page before each chapter opener,
section heads 12 bold with the number in Arial and a tab, sub-heads 11 bold
italic, figure captions 10 pt italic centred under the picture, table titles
10 pt bold over a dotted 9 pt table 451 pt wide, code indented 2.3 cm in the body
face, and a front matter of certificate page, institute vision page,
declaration, acknowledgement, abstract, INDEX, LIST OF FIGURES, LIST OF TABLES,
ABBREVIATION with the list of publications under it.

## Nothing here is invented

Every figure that could not be produced from the repository or from a real
document is left as an empty dashed box with its caption in place, and the last
page is a checklist of those boxes. The eleven diagrams that are inserted are
drawn from the code. There is no survey in this report and no hours-saved
number, because neither was measured; §2.4 is a documentary study of the
department's own papers, and the pages are reproduced in Appendix VIII.

## Editing

Change the .docx directly if it is one line or one paragraph. Use `report-src/`
when something has to change in several places at once, because that is where
the single copy of each item lives:

    thesis_vars.py       cover names, roll numbers, guide, coordinator, HOD,
                         principal, session and course code, the vision /
                         mission / PEO page, abstract, acknowledgement,
                         declaration wording, abbreviations, references, the
                         list-of-publication rows, the appendix slots and
                         their instruction lines, the user manual
    thesis_content2.md   the eight chapters, in a five-markup subset:

        #CH1 TITLE              chapter: divider page, then the chapter opener
        ##1.1 TITLE             section head, printed 12 bold in caps
        ###5.1.1 Title          sub-head, printed 11 bold italic as written
        ####text                inline bold head, not numbered, not in the index
        [[FIGURE f.png | 3.2 | caption | 443]]   file, number, caption, width in pt
        [[SCREENSHOT 5.10]] what to shoot. Caption: Figure 5.10 the caption.
        [[TABLE Table 4.1 title | A | B | C]]    then one row per line, split by |
        [[SRCFILE path | function | lines | note]]  a real excerpt from the repo
        [[TODO]] text           a yellow box for something only you can supply
        [[PAGEBREAK]]

Build it (python-docx is the only dependency; the sandbox has it at
`/home/user/tools/thesisenv`, elsewhere `pip install python-docx`):

    python docs/thesis/report-src/build_campus.py

The builder prints what it did — `index rows`, `figures`, `tables listed`, `code`
— so read that line after a change: if `code 0` or `figures 0` appears, a markup
line stopped matching and the section silently went missing. Set `THESIS_OUT` to
write somewhere other than `docs/thesis/`, and `THESIS_CONTENT` to build a
different content file. Figures are searched for in `docs/thesis/figures/` and
then `docs/figures/`, so a replacement PNG with the same name is picked up by a
rebuild.

## Page numbers

The INDEX, the LIST OF FIGURES and the LIST OF TABLES carry Word `PAGEREF`
fields rather than typed digits, so the numbers fill themselves: open the file
and let Word update the fields when it offers to, or press Ctrl+A then F9 before
printing.

The folio is a plain `PAGE` field and the format lives on the section, which is
what keeps the two consistent: front matter runs I, II, III … and the body
restarts at 1, 2, 3 in arabic, so an index row and the number printed at the
foot of that page always say the same thing. The approved sample numbers every
page in roman, cover included, and then lists its body pages in arabic — its own
index does not match its own footers. If the guide wants the single continuous
roman sequence instead, build once with the alternative:

    THESIS_FOLIO=roman python docs/thesis/report-src/build_campus.py

That collapses the document back to one section. Everything else, including the
`CHAPTER NO. n` divider pages, is identical either way, so re-building this way
after the figures have been pasted costs nothing.


## What still needs a human

The last page of the .docx is a checklist of every dashed box: the college logo
on the cover, the institute letterhead on page II, the signed and stamped
certificate, the fourteen screenshots listed in `prompt.txt`, the similarity
report, the paper and the certificates and receipts in Appendices VII and VIII.
Search the document for `[ ` to jump between them, and delete the checklist page
before binding. Two counts only the department can supply are asked for inside
§2.4; put them in and delete the box, or delete the two clauses.
