# Infinitives of the Theaetetus (branch `night-reading-2026-12-30`, 31 December 2026)

Seventeenth work. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| | Theaetetus 142a–210d |
|---|---|
| infinitives | 1022 |
| added marks | 171 |
| marks that stood before | 366 (36 with other words or another governing word) |
| no mark, read as such | 466 |
| open, without a mark | 15, both readings in `tools/open_readings.tsv` |
| taken out | 4: 175c κτήσασθαι, ἀποφυγεῖν, 179a εἶναι, 183a λέγειν |

At 12 further places the mark is certain and only the governing word, the subject or a member is open; they stand in `tools/open_readings.tsv` too. The verse at 180e and the text of 156e are corrupt or doubtful: said there.

## 2. Readings and controls
Two readers apart, 9 packages each (`tools/stages/infinitives_theaetetus`): the same mark in 1014 of 1022. Third reading (two agents, one half each): 166 places and 12 planted answers, 12 of 12 put right.

| | reader 1 as answered | counted | reader 2 as answered | counted |
|---|---|---|---|---|
| true marks hidden, found again | 96 of 96 | 94 of 94 | 96 of 96 | 92 of 92 |
| wrong words | 3 of 3 | 3 of 3 | 2 of 3 | 2 of 3 |
| false marks refused | 5 of 7 | 5 of 7 | 5 of 7 | 5 of 7 |

Only 7 false marks and 3 marks with wrong words could be planted for each reader, and one false mark (162d εἶναι) was let pass by both: these two controls say little. Each reader is several agents.

## 3. Audit
Two independent auditors for every section (6 agents, `tools/stages/infinitives_theaetetus_2`), all 1022 lines read by both. No infinitive without a line, no mark of the wrong kind. Entered: the governing word of 17 infinitives that the readers had named only in the note, 180c ἐπισκοπεῖσθαι (aci in both readings, only its words are open), 13 sentence members, three codes, the governing word at 164d, 172a (twice), 199e open again as on 29 December. Not entered, with the reasons: `decided.tsv` there.

After the audit a control reader too asked for τὸ ὅτου in the words of the mark at 147c χαίρειν (a quoted word with the article, itself the subject): entered, and `tools/infinitives.py` admits a genitive that has the member S. This replaces the line on 147.3 in `decided.tsv`.

## Correction of the numbers (31 December 2026, later)
Counted again from the data and the register at commit c63362db with `tools/infinitives_sum.py` (`tools/stages/infinitives_totals_2026-12-31.md`). Marks that stood before and have other words or another governing word: 37; the number in section 1 came from the logs of the entering program. The table above is left as it was written.
