# Infinitives of Plato's Symposium (branch `night-reading-2026-12-30`, 31 December 2026)

Sixteenth work. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| | Symposium 172a–223d |
|---|---|
| infinitives | 897 |
| added marks | 183 |
| marks that stood before | 261 (32 with other words or another governing word) |
| no mark, read as such | 427 |
| open, without a mark | 25, both readings in `tools/open_readings.tsv` |
| taken out | 182d δοκεῖ εἶναι (impersonal); older marks at open places are named there |

The report runs on through the whole dialogue. The governing ἔφη is named where it stands at most 999 words back (`tools/far_governors.tsv`); in 212c–223b the infinitives of the report have none, with the reason in the note.
192c ὅτι βούλονται: ὅτι is the pronoun ὅ τι (card corrected).

## 2. Readings and controls
Two readers apart, 8 packages each (`tools/stages/infinitives_psymposium`): the same mark in 894 of 897. Third reader: 213 places and 12 planted answers, 12 of 12 put right.

| | reader 1 as answered | counted | reader 2 as answered | counted |
|---|---|---|---|---|
| true marks hidden, found again | 93 of 95 | 89 of 89 | 93 of 95 | 89 of 89 |
| wrong words | 1 of 1 | 1 of 1 | 1 of 1 | 1 of 1 |
| false marks refused | 8 of 9 | 8 of 9 | 7 of 9 | 7 of 9 |

Only 9 false marks and one mark with wrong words could be planted: these two controls say little.

## 3. Audit
Two independent auditors for every section (6 agents, `tools/stages/infinitives_psymposium_2`), all 897 lines read by both. No infinitive without a line, no mark certainly wrong. Entered: 13 sentence members, one card, the governing word of 175d ῥεῖν, six places changed from certain to open (177b, 186d, 190e, 199d, 214c, 215c). Not entered, with the reasons: `decided.tsv` there.

## Correction of the numbers (31 December 2026, later)
Counted again from the data and the register at commit c63362db with `tools/infinitives_sum.py` (`tools/stages/infinitives_totals_2026-12-31.md`). Marks that stood before and have other words or another governing word: 25; the number in section 1 came from the logs of the entering program. The table above is left as it was written.
