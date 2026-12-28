---
name: anagnosis-translation-review
description: Use when a translation on the Anagnosis site has to be read beside the Greek for its sense (stage A05, scope sense), when packages of sections are given to agents for that reading, or when a correction of a translation needs a second reader.
---

# Reading a translation beside the Greek

A reader who asks "does this sound like the Greek?" finds lost negations, wrong numbers, swapped persons. He passes over the small words: the translation without them reads smoothly and says nearly the same. So every section is read twice, and the second reading goes from the Greek to the translation, word by word.

## Each section
1. **The sentence.** Who does what to whom; negations (μή, μὴ οὐ after hindering, denying, freeing, fearing is no second negation: "not freed from grieving"); numbers and names; time, condition, command; who speaks; every clause of the Greek present, nothing added. A sentence that runs over the border of a section is judged with its neighbour.
2. **The small words.** Go through the Greek from left to right, stop at each word of these kinds, and point to the word of the translation that answers it:
   - how many, which: τις, τινες, ἔνιοι, πᾶς, ἕκαστος, ὀλίγοι, πολλοί, πλεῖστοι, μόνος, ἄλλος, αὐτός
   - how much: μᾶλλον, ἧττον, μάλιστα, ἥκιστα, comparatives and superlatives, σχεδόν, πάνυ, σφόδρα, ὅσον, πλείους ἤ, κατὰ δύναμιν
   - when: ἤδη, ἔτι, οὔπω, ποτέ, ἀεί, πάλαι, αὖθις, εὐθύς
   - how sure: ἄν, ἴσως, που, δοκεῖ, φαίνεται, κινδυνεύει, ὡς with a participle, εἴ πως, δεῖ, χρή, ἔξεστι
   - to whom a word belongs: case, number and gender of each participle, αὐτοῦ / ἑαυτοῦ / ἐκείνου / οὗτος
   - what joins the clauses: γάρ, οὖν, ὥστε, ἵνα, ἐπεί, καί / ἤ
   No answer in the translation, or one of another strength = a finding. Not a finding: γε, δή, μέν, τε and the like, which Russian, Georgian and English give by word order; a word whose sense another word of the sentence carries.
3. **Verdict.**

## The line for each section
`text|language|section<TAB>verdict<TAB>small words<TAB>finding<TAB>old words<TAB>new words` (the last two only for an `error` that can be corrected: the old words copied exactly, standing once in the section; the smallest change)
- *small words* is always filled: each one found in step 2 with its answer, `τινες=некоторые; ἤδη=—` (`none` if the section has none).
- *verdict*: `ok`; `error` = our own translation says something else than the Greek, or the digital copy of a historical one differs from what its translator can have written; `translator` = a historical translator's own freedom, omission or addition: his words stay (only a proved error may be corrected, by the owner's decision under EDITORIAL §17; an interpretation is never rewritten). The *finding* then begins with its kind: `kind: omission` (words left out), `kind: addition`, `kind: altered` (another word, perhaps a misprint of the copy), `kind: understanding`. The first three need the page of the edition seen: `kind: omission; page: SCAN nLEAF; Greek words …`, SCAN as written in `tools/stages/tr_scans.tsv` in a line that names this text and language. A living translator's own file takes the place of the print: `page: translator's own file § 21c`; a slip in it is `kind: altered` and a question to him, never a correction of ours. The page was not seen: verdict `error`, finding `page to be seen`; never write a page nobody looked at.
- Not a verdict of its own, `ok` with a note in *finding*: a misprint, a stop or a capital that leaves the sense whole (`misprint: old → new`); που, γάρ, οὖν, δή without an answer where the connection is plain (`small: που`).
- *finding* (error, translator): the Greek words, what is wrong, the proposed text, for our own translations only. Two readings of the Greek possible = `ok`, with the other one named.

## Rules for the reader
- **No reference from memory** (EDITORIAL.md §16): a grammar paragraph, LSJ entry or parallel place is cited only when it was opened; otherwise write that it is your own judgement.
Read only the sheet; no program decides; nothing is changed in the repository. Write the answer in portions of about 30 lines. The same number of lines as `###` in the sheet, in its order, and at the end one line `CODE<TAB>code` with the code that stands at the end of the sheet; CONTEXT is read, not judged. Report the counts of the verdicts and what is doubtful.

## Around the reading (main AI)
| step | how |
|---|---|
| sheets | `python3 tools/tr_read.py pack DIR TEXT LANG …`: only sections without valid proof, 80 to a sheet; `--only changed`: only what stops a publication (after corrections); one agent per sheet, four to six at once |
| taking over | `python3 tools/tr_read.py take SHEET ANSWER --by agent`: refused if a section or its small words are missing, or if the text or the neighbour across an open sentence is no longer what the sheet showed (make a new sheet), or a `translator` has no kind or page. A finding becomes an open error, it blocks publication until it is settled. Commit and push after each sheet: that is the point to continue from |
| second reader | `tr_review.py found`, `pairs`, `result`: every finding, by another agent, who gets the Greek, the old and the proposed text in random order as [1] and [2] without the reason: which says what the Greek says, or both, or neither? Where the two differ, the main AI decides beside the Greek |
| sample | `tr_review.py sample`, `score`: of the `ok` of the whole work, all languages together, 5 % and at least 15, read again by a fresh agent with the same instructions among sections with planted errors. One real error in it: the sheet it came from is read again whole |
| correction | `python3 tools/tr_fix.py LIST.tsv`: `data/`, the source file and the log `tools/tr_typos.tsv` at once; `tr_review.py settle` (what it prints as NOT recorded is read again; a section whose noted finding holds more than the correction is recorded only if it is named in `--settled 'TEXT\|LANG\|SECTION …'`, after the rest of the note was looked at); then `tr_check.py --update`, `tr_moves.py REF`; then read again as corrected (`record`). A historical one: a loss of the digital copy, seen on the page of its edition (scans: `tools/stages/tr_scans.tsv`; the reason begins `print:`), or a proved error of the first edition that the owner decides to correct under EDITORIAL §17 (reason `EDITORIAL §17:`, note in `tools/tr_notes.tsv`, line in `tools/tr_editions.tsv`); otherwise verdict `translator`: an agent proposes, it does not correct a historical translator |

Proved on control sheets with planted errors (22 Dec 2026, `tools/stages/trial_2026-12-22_translation_review.md`): without this skill 82 % of the subtle errors found, with it 93 %.

A dictionary, grammar or commentary is cited only after its page was opened for this very place: EDITORIAL.md §16a, `.claude/skills/anagnosis-publication/references/library.md`. An AI reading is never called a check by source.
