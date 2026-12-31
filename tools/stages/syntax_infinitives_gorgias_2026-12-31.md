# Infinitives of the Gorgias (branch `night-reading-2026-12-30`, 31 December 2026)

Fourteenth work. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| | Gorgias 447a–527e |
|---|---|
| infinitives | 1272 |
| added marks | 164 |
| marks that stood before | 511 (48 with other words or another governing word) |
| no mark, read as such | 571 |
| open, without a mark | 23, both readings in `tools/open_readings.tsv` |
| taken out | 470b εἶναι, 505c εἶναι (the subject is an infinitive), 515b δημοσιεύειν (πρίν belongs to ἐπιχειρεῖν) |

451e καλὸν γενέσθαι: the article belongs to δεύτερον; the mark of the articular infinitive is replaced by accusative with infinitive, subject understood.
462c ὅτι φημὶ αὐτὴν εἶναι: ὅτι is the pronoun ὅ τι (card corrected).

## 2. Readings and controls
Two readers apart, 12 packages each (`tools/stages/infinitives_gorgias`): the same mark in 1265 of 1272. Third reader: 190 places and 12 planted answers, 12 of 12 put right.

| | reader 1 as answered | counted | reader 2 as answered | counted |
|---|---|---|---|---|
| true marks hidden, found again | 142 of 143 | 140 of 141 | 141 of 143 | 133 of 134 |
| wrong words | 5 of 5 | 5 of 5 | 4 of 5 | 4 of 5 |
| false marks refused | 14 of 19 | 13 of 17 | 12 of 19 | 10 of 14 |

Not held: the marks at 470b and 505c counted as true proved wrong and are out now; the planted false marks that both accepted went to the third reader. Five packages had no planted false mark.

## 3. Audit
Two independent auditors for every section (6 agents, `tools/stages/infinitives_gorgias_2`), all 1272 lines read by both. No infinitive without a line, no mark certainly wrong. Entered: words of five marks (488b, 499e, 500e, 510b, 523e), 21 sentence members, five places changed from certain to open (470a, 480c, 488e, 489a, 489b), six more with a second reading noted. Not entered, with the reasons: `decided.tsv` there.

## Correction of the numbers (31 December 2026, later)
Counted again from the data and the register at commit c63362db with `tools/infinitives_sum.py` (`tools/stages/infinitives_totals_2026-12-31.md`). Marks that stood before and have other words or another governing word: 53; the number in section 1 came from the logs of the entering program. The table above is left as it was written.
