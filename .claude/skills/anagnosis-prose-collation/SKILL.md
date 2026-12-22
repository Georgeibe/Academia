---
name: anagnosis-prose-collation
description: Use when checking the Greek text of a Xenophon or other non-Plato prose work on the Anagnosis site against its edition — stage A02 of a `prose` work, "is the Greek text right", a doubtful reading, a difference between Perseus or GLAUx and the print, a proposal to correct a word, or before the Anabasis, Cyropaedia, Memorabilia or a small Xenophon text is audited.
---

# Collating a prose text with its printed edition

**Principle: the site's text comes from Perseus (through GLAUx), so agreement with Perseus proves nothing about its errors.
The independent witness is the print, in the edition Perseus followed.** Programs find the places; the page image decides them.

Plato has its own procedure (`anagnosis-publication`, `references/textual-criticism.md`). The stage journal, verdicts and log
files are explained in `anagnosis-publication`; this skill covers only what is different for prose.

## Steps

```
python3 tools/sources.py status WORK                      # what is missing here
python3 tools/sources.py fetch perseus_prose WORK ; python3 tools/sources.py fetch scan_prose WORK
python3 tools/stages.py exec WORK A02 --full              # runs both programs, writes the item list
cut -f1,5 tools/stages/evidence/WORK/A02.items.tsv | sed -n '2,40p'       # read in slices
python3 tools/print_page.py SCAN LEAF --crop X,Y,W,H      # SCAN, leaf and crop stand in the item; open the picture
```
Only looking, no journal: `python3 tools/print_compare.py FILE /tmp/gt/scans/FOLDER`, `python3 tools/prose_compare.py FILE PERSEUS.xml`
(FILE = data file, `memorabilia-2`).

| item | what it is | what to do |
|---|---|---|
| `perseus:…:word/missing/extra/accent` | altered on the way from Perseus to the site | is there a line in `text_corrections.tsv`? If not, look at the page |
| `perseus:…:sign` | the editor's [ ], ⟨ ⟩, † not shown on the site | list for the owner: EDITORIAL.md §12 decides only for Burnet's Plato. Not an error of the text |
| `print:…:reading/missing/extra/order/division` | no scan has the site's words there | look at the page, every one |
| `print:…:noise` | the OCR has no known Greek word | look too, faster: several to a page; a rare word of the print lands here |
| `print:…:unread` | the OCR lacks the section | read the whole section on the image |

**How much of the print to read** depends on the number of leaves the work fills (the items name first and last leaf):
- up to 10 leaves: read every page whole against the site. It costs no more than the crops and also shows accents, commas and brackets.
- more than 10 leaves: look at the items only, all items of a page together (the page once, without `--crop`). The rest has been matched word by
  word (236 of 240 planted errors were listed; about 20 places per 1000 words with three scans, 80 with one).

## Before a word is corrected

A reading of the print that differs from the site is a **proposal** until all three are answered:

1. **Which edition is this scan?** Read its title page and verso (leaves 5–8), not the catalogue year of archive.org, which is wrong for
   most of these scans; the ones already identified stand in `tools/sources.py` (`SCANS`). Then look at the place in **every** scan of the
   volume (the leaf number differs). The site follows the edition Perseus names in its `<sourceDesc>`: for Marchant II the *editio altera*.
   Editions differ → the reading of that edition stays: verdict `accepted`, both readings in the note.
2. **Is it in the apparatus?** Then it is a variant (EDITORIAL.md §4, kind 4), not an error: `accepted`.
3. **Does every available scan have it, against the site?** Then it is an error of transcription: a line in `text_corrections.tsv`, the card
   checked, verdict `fixed`. Only one scan available → say so in the note; the place is `unresolved` if it is a scan of another edition than the one Perseus names.

Example, Apology 24: the first edition (1901) has οὔτε γὰρ ἔγωγε, the site, GLAUx and Perseus οὐδὲ γὰρ ἔγωγε. It looks like an error of
transcription they share — but the second edition prints οὐδὲ. The site is right; the "correction" would have undone Marchant's own.

Every place seen gets its line in `tools/stages/print_checks.tsv` with scan id, leaf **and edition as printed on the title page**.

## What stays unchecked

No program here sees accents, breathings, iota subscript or punctuation **of the print**: `prose_compare.py` checks them against Perseus only.
On more than 10 leaves they are therefore unchecked. Write this in the report and in `checks.tsv` (`program` for the comparison; `sample`, never `main-full`, for the places seen on the image).

A02 is PASS only through `record`. "Agrees with Perseus" is not a result to report as a check of the text.
