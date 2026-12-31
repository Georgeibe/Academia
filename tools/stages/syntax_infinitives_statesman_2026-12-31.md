# Infinitives of the Statesman (branch `night-reading-2026-12-30`, 31 December 2026)

Nineteenth work. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| | Statesman 257a–311c |
|---|---|
| infinitives | 560 |
| added marks | 73 |
| marks that stood before | 202 (37 with other words or another governing word) |
| no mark, read as such | 269 |
| open, without a mark | 15, both readings in `tools/open_readings.tsv` |
| taken out | 1: 289a εἰρῆσθαι |

301e γίγνεσθαι keeps the mark nci with its open second reading: LSJ s.v. συμβαίνω III cites this place (page seen on 29 December 2026). At 10 further places what is shown is certain only in part; the second reading stands in `tools/open_readings.tsv`.

## 2. Readings and controls
Two readers apart, 5 packages each (`tools/stages/infinitives_statesman`): the same mark in 553 of 560. Third reading (two agents, one half each): 129 places and 12 planted answers, 12 of 12 put right. In four answers of reader 1 (298d–e) the number of the governing word lay outside the text of the sheet; the field was set to `-` for the program, the word stands in the note.

| | reader 1 as answered | counted | reader 2 as answered | counted |
|---|---|---|---|---|
| true marks hidden, found again | 53 of 53 | 46 of 46 | 51 of 53 | 47 of 47 |
| wrong words | 1 of 1 | 1 of 1 | 1 of 1 | 1 of 1 |
| false marks refused | 1 of 2 | 1 of 2 | 2 of 2 | 2 of 2 |

Only 2 false marks and one mark with wrong words could be planted for each reader, and five of the ten packages have none: these two controls say nothing. The drawing of the controls did not hide their technical traits wholly. Each reader is several agents.

## 3. Audit
Two independent auditors for every section (6 agents, `tools/stages/infinitives_statesman_2`), all 560 lines read by both. No infinitive without a line in the sections given. Entered: 16 sentence members, the words of two marks (275d, 301d), four governing words, two codes, 286e μεθιέναι open instead of taken out, nine second readings. Not entered, with the reasons: `decided.tsv` there.

## Correction of the numbers (31 December 2026, later)
Counted again from the data and the register at commit c63362db with `tools/infinitives_sum.py` (`tools/stages/infinitives_totals_2026-12-31.md`). Marks that stood before and have other words or another governing word: 37; the number in section 1 came from the logs of the entering program. The table above is left as it was written.
