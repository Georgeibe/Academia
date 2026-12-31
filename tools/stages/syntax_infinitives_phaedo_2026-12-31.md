# Infinitives of the Phaedo (branch `night-reading-2026-12-30`, 31 December 2026)

Thirteenth work. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| | Phaedo 57a–118a |
|---|---|
| infinitives | 1099 |
| added marks | 268: aci, nci, article, ἄν |
| marks that stood before | 348 (38 with other words or another governing word) |
| no mark, read as such | 460 |
| open, without a mark | 22, both readings in `tools/open_readings.tsv` |
| taken out | 108e διηγήσασθαι … δοκεῖ εἶναι: nci (the subject is an infinitive); older marks at open places are named there |

The governing words of the long reports (ἡγησάμην 97d, πέπεισμαι 109a, λέγεται 110b) are named although they stand far back: `tools/far_governors.tsv`.

## 2. Readings and controls
Two readers apart, 10 packages each (`tools/stages/infinitives_phaedo`): the same mark in 1089 of 1099. Third reader: 199 places and 12 planted answers, 12 of 12 put right. True marks hidden from the readers and found again: 102 of 102 and 105 of 105 counted.

## 3. Audit
Two independent auditors for every section (6 agents, `tools/stages/infinitives_phaedo_2`), 1099 of 1099 lines read by both. No infinitive without a line. Entered: words of six marks (71c, 82a, 93b, 93c, 97d, 115c), the governing word of 97d, two codes, 28 sentence members, six places changed from certain to open (64c, 69a, 102c, 103b, 104d, 117b). Not entered, with the reasons: `decided.tsv` there.

## 4. Waiting
ὁ, ἡ, τό with μέν, δέ standing for a noun keep the article until the class is changed in all texts (TODO.md, row 54): in this dialogue the auditors name 71d, 93b–c, 108a, 109d, 110c.

## Correction of the numbers (31 December 2026, later)
Counted again from the data and the register at commit c63362db with `tools/infinitives_sum.py` (`tools/stages/infinitives_totals_2026-12-31.md`). Added 269, open 21, not 268 and 22: 84d λεχθῆναι was open without a mark when this report was written; a control reader then showed that ἄν belongs to the infinitive in both readings, so it has the mark of ἄν now and only nci stays open. Marks that stood before and have other words or another governing word: 37; the number in section 1 came from the logs of the entering program. The table above is left as it was written.
