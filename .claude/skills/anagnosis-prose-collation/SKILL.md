---
name: anagnosis-prose-collation
description: Use when judging whether the Greek text of a Xenophon or other non-Plato prose work on the Anagnosis site is right — reading the differences of stage A02 of a `prose` work, a doubtful word, a reader's correction, a scan of Marchant that differs from the site, or a proposal to change a word because Perseus, GLAUx or a scan has another one.
---

# Judging a difference in a prose text

**Site, GLAUx and Perseus share one typing of the printed book. Their agreement proves nothing; a scan proves something only if it is a
scan of the edition the site follows, and only as an image, never as OCR.**

How the stage is run, taken over, decided and recorded: `anagnosis-publication` and its `references/textual-criticism.md`. Which programs compare what:
`tools/stages/registry.json`, profile `prose`. This skill is about the judgement between a reported difference and a correction.

## Before looking at anything

- `tools/stages/completed.tsv` and `python3 tools/print_register.py TEXT [SECTION]`: what has been seen on the page is not looked at again.
- `python3 tools/sources.py status WORK`: a source that is not here makes the stage BLOCKED, not passed.

## Which edition is the scan?

Read the title page and its verso on the image (leaves 3–8). The years in the archive.org catalogue are wrong for several volumes of Marchant.
`print_scans` in `tools/stages/sources.json` names the scans already identified. The edition the site follows is the one in the `<sourceDesc>` of the Perseus
file; the link beside it can lead to another edition.

| what you see | verdict |
|---|---|
| scans of the right edition have the site's word | the site is right, whatever another edition has: `accepted`, both readings in the note |
| the apparatus, or the editor's list of addenda and corrigenda at the front (Marchant II, 2nd ed.: leaves n10-n11), names both readings | a variant (EDITORIAL.md §4, kind 4): `accepted` |
| every scan of the right edition has another word, no variant in the apparatus | error of transcription: `fixed`, line in `text_corrections.tsv`; then the card, member and marks of the word |
| only a scan of another edition can be seen | `unresolved`: get the right one |
| another stop, seen in every scan of the right edition | corrected as printed, kind `punctuation`; a stop differing between editions follows the right one |
| the editor's [ ] ⟨ ⟩ † | EDITORIAL.md §12, §12a: a rule, not a judgement |

Example. A reader sends the first edition of Marchant II: Apology 24 οὔτε γὰρ ἔγωγε, site οὐδὲ. It looks like an error of the shared typing. The second edition,
which the site follows, prints οὐδὲ: Marchant changed it himself. Nothing is corrected.
Counter-example. Memorabilia II 2.1: site, GLAUx and Perseus ἀχαρίστου καλοῦσιν, both scans of the second edition ἀχαρίστους, nothing in the apparatus: corrected.

## Reading the page

Reported places are cut out of the page by the stage's program (`sheet`, `show`). When a page carries many places, read it whole once, with the list beside it: that also
shows stops, daggers and spaces. Every reading that decides something gets its line in the register: scan, leaf, edition as printed on the title page.

Stops: `punct` compares them with the scans and with Perseus. The OCR reads a stop wrongly far more often than a word, so a reported stop is a place to look at, never
a correction.

## What the report must say
- **No reference from memory** (EDITORIAL.md §16): apparatus, page, paragraph, entry only as read now in the source; what could not be opened is named as not accessible.

Which witness each statement rests on; that accents and stops of the print were read by an AI once, if so; how many places were seen of how many reported. "Agrees with
Perseus" is not a check of the text.

A grammar or commentary is cited only after its page was opened for this very place: EDITORIAL.md §16a, `.claude/skills/anagnosis-publication/references/library.md`. An AI reading is never called a check by source.
