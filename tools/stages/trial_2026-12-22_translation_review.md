# Trial of the skill `anagnosis-translation-review` (22 December 2026)

Question: does the skill find more errors than the plain task, and at what price? Same sheets, same model, a new agent for each run, three runs for each arm. The arms differ only in
one line: "first read the skill and follow it". Control sheets = the site's own data with errors planted by hand (`trial_translation_review/key1–3.tsv`: right text, planted text); the agents did not know that errors were planted.

| sheet | sections | planted | without the skill | with the skill |
|---|---|---|---|---|
| 1 plain errors: negation, number, person, clause left out | 62 | 25 | 25, 24, 24 (one weak "may be" taken for the translator's freedom in 2 runs) | not run: nothing to gain |
| 2 subtle errors | 78 | 27 (28 planted; ἀπόμαχοι «не годились для боя» is a possible translation and was struck out) | 22, 22, 22 = 81 % | 26, 26, 26 = 96 % |
| 3 subtle errors, made after the weakness was seen on sheet 2 | 80 | 34 | 28, 28, 28 = 82 % | 31, 32, 30 = 91 % |
| 2 and 3 together | | 183 | 150 = 82 % | 171 = 93 % |

- What the plain task misses, in all its runs alike: τινες, ποτέ, αὐτός, ἥκιστα, a comparative, the case of a participle. The skill was written against this class; sheet 3 was made before it was tried. The kinds
  of small words planted there overlap with the list in the skill: the gain is proved for this class, not for every kind of error.
- False alarms. With the skill 2 sections of sheet 2 outside the key (An. 4.2.3 παντάπασιν, 4.2.14 πολύ, Georgian): both words are in fact missing on the site, so true findings. Sheet 3: one remark, on words in
  [ ] that Fowler leaves out. Without the skill: 5 remarks in three runs, none plainly wrong. No false alarm that would have spoilt a right text, in either arm.
- What the skill lost: Cri. 43c τὸ μὴ οὐχὶ ἀγανακτεῖν in the Georgian (a doubled negation) was noticed by 2 of 3 runs without it, by none with it. The line on μή after verbs of hindering was added afterwards and is not tested.
- Missed by both: Prm. 137c μηδέν, 138d ποτέ.
- Price: 96,000 → 109,000 tokens for sheet 2, 105,000 → 116,000 for sheet 3 (10–14 % more); time about 55 → 136 and 81 → 142 seconds.

Decision: the skill is kept. It is a file of its own, not a chapter of `references/translations.md`, because the reading agents load it alone, without the publication procedure.
Limits: planted errors are not the errors that occur; one model; three runs. The reading by agents finds about nine subtle errors of ten, not all: hence the second reader and the sample.

## Trial 4 (23 December 2026): the two planted errors the sample of 22 December missed

An. 5.4.20 (Georgian: a negation contained in a participle, ἀμελήσαντες, spoilt) and An. 2.2.3 (Russian: ἤδη left out, its sense seemingly carried by "at sunset"). Question: accident, or a class the skill does not
see? New sheet of 48 sections with 20 planted errors of just these two classes (`key4.tsv`: section, right text, planted text, Greek). Two runs with the skill as it is, two with a wording made sharper for them.

| | run 1 | run 2 |
|---|---|---|
| skill as it is | 19 of 20 | 19 of 20 |
| sharper wording | 19 of 20 | 19 of 20 |

The twentieth (An. 5.7.14 ka) is no error: a negative pronoun still carries the negation. No false alarm; about 110,000 tokens a run in all four. So: accidental misses, no systematic fault; the sharper wording gains nothing
and was not taken over. `key1`–`key4.tsv` are the regression sheets: plant them again (right text → planted text) before any change of the skill's wording and compare with the figures above.

Known limits: about one subtle error of ten is missed in a single reading, which one is chance; a planted error must be checked against the Greek first (6 of the 8 "misses" of 22 December had no counterpart there);
planted errors are not the errors that occur; one model.
