# Infinitives of the Cyropaedia, books 1–8 (branch `night-reading-2026-12-30`, 31 December 2026)

Twentieth work, 1.1.1–8.8.27, complete. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| book | infinitives | added | stood before | of these corrected | no mark | open without a mark | taken out |
|---|---|---|---|---|---|---|---|
| 1 | 717 | 45 | 299 | 23 | 364 | 8 | 1 |
| 2 | 382 | 45 | 145 | 11 | 186 | 4 | 2 |
| 3 | 379 | 37 | 144 | 17 | 191 | 6 | 1 |
| 4 | 394 | 62 | 115 | 10 | 212 | 4 | 1 |
| 5 | 506 | 58 | 179 | 25 | 262 | 4 | 3 |
| 6 | 311 | 29 | 84 | 18 | 187 | 8 | 3 |
| 7 | 394 | 31 | 154 | 12 | 196 | 11 | 2 |
| 8 | 635 | 70 | 259 | 15 | 287 | 13 | 6 |
| all | 3718 | 377 | 1379 | 131 | 1885 | 58 | 19 |

Counted from the data and `tools/infinitives.tsv` with `tools/infinitives_sum.py` against c63362db. "Corrected": other words or another governing word (some of them stand at an infinitive that got a second mark). Both readings of the open places stand in `tools/open_readings.tsv`, with some places whose mark is certain and only the words or the case are in doubt.

## 2. Readings and controls
Two readers apart, every infinitive, also the marked ones (`tools/stages/infinitives_cyropaedia-1` … `-8`): the same mark in 3682 of 3718. A third reader: 507 places and 96 planted answers, 96 of 96 put right.

| | reader 1 as answered | reader 2 as answered |
|---|---|---|
| true marks hidden, found again | 462 of 473 | 460 of 473 |
| false marks refused | 31 of 37 | 32 of 37 |

Marks with wrong words could be planted only in books 1, 3, 4, 8 (5 for each reader, all seen). Each reader is several agents.

## 3. Audit
Two independent auditors for every section (`tools/stages/infinitives_cyropaedia-N_2`), all lines read by both. No infinitive without a line in the sections given. Entered: what both have or what one proved from the rule: members, words of marks, governing words, eight second readings; the rest with its reason in `decided.tsv` there.

## 4. Decisions worth knowing
- Impersonal ἀνάγκην εἶναι (4.3.2) has no mark, as in the dialogues. The number or part after πλέον, μεῖον ἤ (2.1.6) is the predicate and belongs to the words.
- 1.3.11: the report of φασι (3.4) is broken off by finite verbs; the three marks have no governing word, with this reason.
- 4.2.13 ἡμᾶς and 8.4.6 ἐδόμενον were called text errors by readers: both are printed so by Marchant (page seen on 24 December 2026, `print_checks.tsv`), the second is his conjecture. The text stays; at 8.4.6 κοινωνεῖν depends on ἔργον ἔχειν.
- A pronoun ὁ, τόν, τούς standing alone (1.3.9, 7.5.31 …) keeps the member of the article: TODO.md, row 54.
