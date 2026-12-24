# Philological reading of Plato and Xenophon (23–24 December 2026, branch `philology-2026-12-24`)

All readers are AI agents (Claude); no human check is claimed. Numbers against main 7540c568.

## Cards: every word of 24 works read in its sentence
Method of the Anabasis (`tools/card_read.py`): two independent readers of every card, a third where they differ or ask or a program has a question, a last reader for what was not proposed by all; planted errors on the sheets of the second readers (a reader who misses more than a quarter is refused and the sheet read by another: eight sheets). Answers and sheets are kept (`evidence/WORK/cards_answers/`), decisions in `token_fixes.tsv`, `role_fixes.tsv`, `mark_fixes.tsv`, `prep_case_fixes.tsv`. State: `card_read.py coverage`.

| | words | cards changed | sentence members | marks removed / added | cases of prepositions |
|---|---|---|---|---|---|
| Xenophon (6 works) | 202,927 | 1,195 | 3,288 | 319 / 1,540 | 14 |
| Plato (18 dialogues) | 239,612 | 2,113 | 8,526 | 1,238 / 2,621 | 358 |

What was wrong most often: the member of an accusative subject or predicate of an infinitive (S, n), neuters taken for the wrong case, εἴ τε / οὔ τε printed apart carded as εἰ, οὐ, adverbs in -ῃ, ὁστισοῦν, missing marks of aci, nci, an_inf. Missing marks were reported where a reader was sure: **completeness of the marks is not proved** (TODO row 3).

## Syntax marks shifted in four dialogues (on the site since the gaps were filled)
In the Alcibiades I from 104a, the Meno from 95e, the Phaedrus from 239a, the Protagoras from 346c every mark stood 6, 11, 3 and 9 words too early: words missing in the source file had been inserted before `insert_tokens.py` moved the marks. 724 of 1,364 marks were wrong. Moved, and equal to an independent run of `constructions.py` on the present text. Test with self-test in `test_data.py`; class in `error_classes.tsv`.

## Translations: every translation of the site read beside the Greek for its sense
127 sheets, 8,263 sections; page of the edition seen for the likely copy errors (Karpov, Fowler, Miller, Yanchevetsky): 32 corrected after the print (`tr_typos.tsv`, `tr_scans.tsv`). Sample with planted errors: 34 of 40 found; 29 findings in 681 sections read as right before (about 4 %); the four sheets with most of them read again (19 small corrections in 268 sections, 7 %): older readings overlook small words. Questions whose expected answer (yes / no) was turned round: 366 of our own translations read by two readers, 18 corrected.
Anabasis ru, ka: every section border read. The 94 runs shared with Maksimova: 20 worded anew, the others follow from the Greek. `evidence_map.tsv`: every line proved.

## Greek text
Mem. 3.7.6 ἀγορῷ → ἀγορᾷ (print), Cyr. 3.3.29 ἡμέρα → ἡμέρᾳ (misprint of the edition). Seen on the page and kept: Alc. 125e τις (Burnet, two printings; the sense wants τίς), Cyr. 8.4.6 ἐδόμενον (Marchant's conjecture; the manuscripts have δεόμενον), Mem. 4.5.7, Cyr. 4.2.13.

## Programs
`apply_glosses.py` stopped on `data/sources.json` (a list): repaired. Neuter participle of impersonal verbs with the accent further back (μεταμέλον, μέλον) had no table: `ptc_att.py`, `js/app.js`. `card_read.py`: a planted error in two fields counts as found if one is restored.

## The Anabasis is `managed`
A01, A02, A05, A06, A08, A12 run over the whole text (`exec --full`); 154 items that the runs of changes had not asked about, or whose section had changed since, decided: 70 of A01 (69 crases GLAUx divides, one misprint of GLAUx), 4 of A02 (three gaps and a word divided at the line end, page images seen before), 66 cuts of A05 (each border read beside the Greek), 13 of A06, 1 of A12. No rule or test was loosened.

## Before publication
Every change against 7540c568 declared word by word: 40,477 lines of `token_changes.tsv`, each tied to the line that decided it (hand tables, or the shift of the marks, checked by program), 53 of `changes.tsv`. The check found and corrected: the member of ἀγορᾷ (Mem. 3.7.6), lost with the corrected spelling; two faulty lines of `tr_typos.tsv`. Words 510,055 before and after, none lost; two forms corrected (Mem. 3.7.6, Cyr. 3.3.29).
