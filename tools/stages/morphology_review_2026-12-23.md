# Anabasis I–VII: every word card read in its sentence (December 23, 2026)

By AI agents, never by a person. Record: `evidence/anabasis/cards.read.tsv`, decisions A06, A08, A12; corrections: `token_fixes.tsv`, `role_fixes.tsv`, `mark_fixes.tsv`, `gov.tsv`, `heading_fixes.tsv`, `table_fixes.tsv`, `verbs/hand_groups.tsv`.

| step | extent | result |
|---|---|---|
| first reading | 57,465 words, 1,469 sections, 26 sheets, open items of Morpheus, Lemming and the tables beside them | findings of each reader for the next step |
| second reading, independent, the same sheets | the same | the two agree in 80–90 % of their findings |
| third reader: where they differ | books I–VII | 1,565 cards corrected (parse, lemma or sentence member), 134 proposals refused, 33 not taken (convention) |
| dictionary: heading, part of speech, meanings in three languages, government | all 3,579 headwords of the Anabasis; a second agent on each proposal; 90 of 90 planted errors found | 504 meanings, 208 headings or parts of speech, 34 lines of government; 60 double headwords merged |
| tables | nouns and adjectives by rule and by agents, verbs by agents, forms of the text by `table_check.py` | 91 cells of nouns and adjectives, 132 verb groups, 178 hidden long vowels |
| syntax marks | found by the card readers; then every optative without a mark (220 of 761) by two agents (213 equal), every ὥστε by the main AI | 687 lines in `mark_fixes.tsv` |
| **sample** of the corrected state, three fresh agents | 159 sections, 6,007 words, 40 planted errors | planted: 36 of 40 found (missed: οἷς masculine or neuter, twice ὡς, μέντοι: particle or conjunction). Real errors left: 2 parses (0.03 % of the words), 11 members (0.2 %), about 20 marks, which led to the reading of all optatives |

What the numbers do not say: members and marks outside the optatives were not read a second time after the sample; a rate of about 0.2 % wrong members must be expected.

## In all other texts
Comparatives, ordinals and ταχύ in the neuter: 1,284 cards by two agents (1,261 equal, the rest by the main AI); neuters plural of the superlative by the main AI: 193 places. 798 are adverbs and were adjectives (six ἥκιστά among them, found by the main AI); 24 had another wrong case or gender.

## Is a skill of its own needed for morphology?
Comparative trial on two sheets of book I with 50 planted errors (key: `trial_cards/key1.json`), four agents:

| | found of 50 |
|---|---|
| plain task (`trial_cards/BRIEF.md`) | 49 and 46 |
| the same with a page of guidance (classes of errors, order of checking) | 49 and 49 |

The one place always missed (1.1.10 δεῖται) was a question of convention. The difference is within what two readers of the same kind differ by, so **no skill was made**; what was missing was a list of conventions, and that stands in the brief. The keys stay as control sheets: try again when a new kind of error is missed.

## The words beside the changes, in the other works (December 23, 2026, second part)
| step | read | result |
|---|---|---|
| unchanged words on which an analyser differs, inside changed passages | 514 words, 24 planted errors, three agents | 23 of 24 planted errors found; 30 corrections proposed, 28 confirmed by a second reader who did not know the proposal, 2 refused (Tht. 154.5, Sph. 263.3) |
| the same after the corrections of this day | 448 words, 24 planted errors, four agents, taken over by the main AI | 23 of 24 found (missed: a headword convention, ὅσπερ / ὅς); 43 words corrected, mostly the subject of an infinitive marked as the subject of the clause |
| the last ones, beside τε of οἷός τε and the corrections above | 79 words, the main AI | 11 corrected, among them ἦ "I was" three times under ἠμί "I say" (Tht. 142a, 155c), missed by every earlier reading of single words: a program looks for it now (`test_cards.py`) |
| **adverbial neuters again**: the sentence without its card, to agents who did not know what stands on the site | 873 changed forms and 222 left as adjectives | 859 + 202 as on the site; both readings possible in 27; wrong: 1 change (Mem. 3.1.9 πρῶτον is an adjective) and 6 of those left (Oec. 21.10 twice, Hp.Ma. 281.2, Phd. 85.4, 107.4, Cyr. 8.8.14 are adverbs); all corrected. Adjectives, substantivised neuters and real accusatives stay: 217 places in `adverbial_neuters.tsv`, each with its reason |
| uninflected words with a class of their own in one text | 47 texts by program, 232 that need the sentence by an agent and the main AI | 383 cards by the rule `word_class.tsv`, 77 by reading, 39 πλήν before no genitive, 151 τε of οἷός τε (particle everywhere now; four places where τε joins were read and stay) |
| gender of pronouns in the genitive and dative | 1,128 of the Anabasis, 45 planted errors, three agents | 45 of 45 found; 2 real errors (2.6.17 τούτων feminine, 6.6.38 οὐδενί neuter) |

## The four planted errors that the sample of the Anabasis missed
- ὡς (twice) and μέντοι: **a fault of the method.** The reader took another class of an uninflected word for a convention, and the sheet itself did not show the class of 30 frequent words. Mended: the sheet shows it when it is not the usual one; `word_class.tsv` and a test hold the words that have one class; the rest are named in `references/morphology.md`.
- οἷς masculine or neuter: **chance.** The test above, made for this only, found all 45.

## What is not proved
Members of the clause and syntax marks in the works other than the Anabasis were not read as a whole: what was read are the changed passages and the differences of the analysers. The rate of wrong members beside the changes was high (about 30 of 448 read), so the full reading of the other works (TODO.md, row 6) will find more. ὅπερ is filed under ὅς 413 times and under ὅσπερ 13 times (Anabasis): not unified, TODO.md.
