# Infinitives of the Memorabilia, Xenophon's Symposium, Oeconomicus, Parmenides (branch `night-reading-2026-12-30`, 31 December 2026)

Works twenty-one to twenty-four, each from its first section to its last. **All reading is AI review; no person has checked it.** The Greek was not changed.

## 1. Result
| text | infinitives | added | stood before | of these corrected | no mark | open | taken out |
|---|---|---|---|---|---|---|---|
| Memorabilia 1 | 511 | 41 | 230 | 21 | 236 | 4 | 0 |
| Memorabilia 2 | 561 | 56 | 209 | 22 | 290 | 3 | 3 |
| Memorabilia 3 | 495 | 46 | 209 | 14 | 235 | 5 | 0 |
| Memorabilia 4 | 573 | 74 | 215 | 13 | 276 | 6 | 2 |
| Symposium (Xenophon) | 393 | 36 | 161 | 8 | 193 | 1 | 2 |
| Oeconomicus | 1010 | 139 | 290 | 23 | 563 | 15 | 3 |
| Parmenides | 590 | 204 | 178 | 12 | 196 | 11 | 1 |
| all | 4133 | 596 | 1492 | 113 | 1989 | 45 | 11 |

Counted with `tools/infinitives_sum.py` against d1ce5812. "Corrected": other words or another governing word. "Open": both readings stand in `tools/open_readings.tsv`.

## 2. Readings and controls
Two readers apart, every infinitive, also the marked ones (`tools/stages/infinitives_memorabilia-1` … `-4`, `infinitives_symposium`, `infinitives_oeconomicus`, `infinitives_parmenides`): the same mark in 4108 of 4133. A third reader had the places where they differ or were not sure and 84 planted answers: 84 of 84 put right.

| as answered | reader 1 | reader 2 |
|---|---|---|
| true marks hidden, found again | 426 of 432 | 425 of 432 |
| false marks refused | 16 of 25 | 19 of 25 |
| marks with wrong words seen | 5 of 5 | 5 of 5 |

Of the false marks not refused, some were right marks by mistake of the key; `infinitives_pack.py check` names each. Each reader is several agents.

## 3. Audit and control reading
Two independent auditors for every section (`tools/stages/infinitives_<text>_2`): no missing mark; entered what both had or one proved from the rule, the rest with its reason in `decided.tsv` there. Then every changed section was read again by readers who had not seen it (R32a–h: 448 sections, 850 places, three marks not approved). Their notes, and those of R31, went to one more reader: `control_notes_4_decisions_2026-12-31.tsv`.

## 4. Decisions worth knowing
- Parmenides 133.1–136.4: φάναι and εἰπεῖν of the report stand more than 999 words behind ἔφη (130.1); their marks have no governing word.
- An adverb can be the subject of an aci (Prm. 143d δίς, τρίς). ὁστισοῦν is treated as ὅστις.
- Memorabilia 4.7.4: the statement ταῦτα ῥᾴδια εἶναι is not ordered by ἐκέλευε; no governing word.
- Memorabilia 4.5.7 ἀναγκάζοντες: printed so by Marchant (`print_checks.tsv`), the grammar wants ἀναγκάζοντος; the text stays (TODO.md, row 81).
