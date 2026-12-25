# Verbal adjectives in -τέος (branch `verbal-adjectives-audit`, 25 December 2026)

Task of the owner: raise the inventory of the adjectives in -τέος again (before: 148 tables, 118 words only in the neuter singular) and decide verb by verb which of them has a personal construction. **All reading is AI review; no person has checked it.** The Greek of the texts was not changed.

## 1. Result
- 177 words, 516 cards (489 words of Plato and Xenophon). τεός (possessive) had been counted by mistake; ten words stood under a headword in -τέον, one of them twice (ἐπιτρεπτέον beside ἐπιτρεπτέος): now one headword -τέος for all.
- `tools/verbal_adjectives.tsv`: one line a word with its verb, the government of the verb, the construction and the ground (LSJ and our texts):

| construction | words | table |
|---|---|---|
| personal, a form is found (φευκτέος, ποιητέα …) | 67 | three genders |
| personal possible: the verb takes an object in the accusative, no personal form is found | 75 | three genders; the page says that they are a model |
| none: the verb has no object in the accusative | 21 | neuter only (-τέον, -τέα where a text has it) |
| open: the sources do not decide | 14 | neuter only; the page says that the question is open |

- Tables: 128 with the same forms as before, 40 changed, 9 under a new headword. Marks of evidence over all cells: a 213, u 54, d 43, s 3, g 4,021.
- **That a form is missing from our texts is no reason for "defective"**: 75 words keep their whole table for that reason, against the 118 that had been listed as suspects.

## 2. Grounds
Read directly: Smyth 2149–2152 (Alpheios) with 358 and 425 c; Goodwin, *Moods and Tenses* 920–923; the grammar at dcc.dickinson.edu (§§352–354, 596); LSJ under the verbs (digital text). What they say, in short: the personal construction (φευκτέος ὁ κίνδυνος) is passive and belongs to verbs with an object in the accusative; the impersonal one (-τέον, -τέα ἐστί) is active in sense, is open to every verb and keeps the case of the verb; agent in the dative, with the impersonal also in the accusative. The rule for this site: EDITORIAL.md §15, rule 13.

## 3. Reading and controls
- 489 places by two readers apart (three packages each, 48 planted errors, **all 48 found**): both impersonal 349, both "either is possible" 92, both personal 34, other 14 (judged one by one; what stays in doubt is in `tools/open_readings.tsv`).
- 178 words by two readers (construction and meanings in three languages; 10 planted wrong meanings for each, all 20 found): both found 63, both possible 76, both none 27, both in doubt 8, differing 4. The register follows LSJ and the texts, not the vote.
- A third reader read the eleven sections whose cards were changed (7 members and one participle beside them; three of the seven entered, the four at Smp. 8.39 left as three readers had decided on 24 December).

## 4. Errors found and put right
- Three cards from accusative to nominative (An. 1.3.11 σκεπτέον, Mem. 2.6.1 ἀφεκτέον, Prt. 338e ποιητέον: impersonal beside δοκεῖ … εἶναι).
- Five members (Ap. 21e ἰτέον, Tht. 167d ἀνεκτέον, φευκτέον, διωκτέον, Mem. 2.6.1 ζητητέον) and a participle (X. Ap. 27 δακρύοντας).
- Invented masculines and feminines taken away from the words without a personal construction; full tables given back where the verb takes the accusative.
- Meanings of 27 words by LSJ in English, Russian and Georgian (among them "to be …" of words that are only impersonal); headword lines of all 177.
- `tools/adj_lemmas.tsv` was partly not in Unicode form NFC: GLAUx did not find such words. Normalised; 60 words had not been looked for at all.
- On the page more than one cell was marked (nominative, accusative and vocative of the neuter are alike): now only the cell of the parse. A note under the table names the verb, the construction and the case of the object.

## 5. Tests
`tools/test_verbal_adjectives.py` (positive and negative cases of every rule, and the real data), five cases in `tools/test_browser.py`.

## 6. Limits
- 14 words open (`tools/open_readings.tsv`); four places where personal and impersonal cannot be told apart.
- 92 places "either is possible": a neuter subject beside -τέον leaves the choice free; the card says neuter, which is right in both.
- Member n or p without ἐστί: older cards have both; not made uniform (rule for new readings in EDITORIAL.md).
- The model cells of the 75 words are models. Forms on automatic parses (mark u): TODO 44.
