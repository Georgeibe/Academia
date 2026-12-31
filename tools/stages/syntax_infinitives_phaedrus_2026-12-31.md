# Infinitives of the Phaedrus (branch `night-reading-2026-12-30`, 31 December 2026)

Fifteenth work. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| | Phaedrus 227a–279c |
|---|---|
| infinitives | 693 |
| added marks | 105 |
| marks that stood before | 188 (14 with other words) |
| no mark, read as such | 387 |
| open, without a mark | 12, both readings in `tools/open_readings.tsv` |
| taken out | 272e διωκτέον εἶναι (the accusative is the agent of the verbal adjective) |

## 2. Readings and controls
Two readers apart, 6 packages each (`tools/stages/infinitives_phaedrus`): the same mark in 690 of 693. Third reader: 93 places and 12 planted answers, 12 of 12 put right.

| | reader 1 as answered | counted | reader 2 as answered | counted |
|---|---|---|---|---|
| true marks hidden, found again | 68 of 69 | 63 of 63 | 68 of 69 | 64 of 64 |
| wrong words | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| false marks refused | 4 of 7 | 4 of 5 | 3 of 7 | 3 of 6 |

The controls of the last two kinds are few: only 7 false marks and 2 marks with wrong words could be planted; three packages had none.

## 3. Audit
Two independent auditors for every section (6 agents, `tools/stages/infinitives_phaedrus_2`), all 693 lines read by both. No infinitive without a line, no mark certainly wrong. Entered: 12 sentence members, two cards, the governing word of 272e, two places changed from certain to open (241d, 247c), four more with a second reading noted (254c, 260d, 267a, 269a). A term after ἤ "than" is no word of the mark (228d, 232d, 234d, 242b). Not entered, with the reasons: `decided.tsv` there.

## Correction of the numbers (31 December 2026, later)
Counted again from the data and the register at commit c63362db with `tools/infinitives_sum.py` (`tools/stages/infinitives_totals_2026-12-31.md`). Marks that stood before and have other words or another governing word: 15; the number in section 1 came from the logs of the entering program. The table above is left as it was written.
