# What is found of each adjective form (branch `nominal-evidence-adjectives`, 25 December 2026)

Task of the owner, 25 December 2026: the strict evidence of the nouns (EDITORIAL.md §16) for the adjectives. Not touched: missing degrees of comparison, an audit of the tables in -τέος, syntax, study books, pronouns. All reading is by AI. **No form was added, removed or changed** (asserted by program for all 2,694 tables; `tools/semdiff.py`: 0 altered).

## 1. The count, made again
The marks before were a (found) and g (model). They came from a rule that let the same letters in another gender count.

| cells, singular and plural | before → now | |
|---|---|---|
| shown as found without evidence in this cell | 4,741 | 4,385 now model, 356 only in a dictionary |
| grey though found in this cell | 1,296 | 685 checked, 343 automatic parse, 233 study book, 35 in part |
| found, now only with an automatic parse | 3,905 | |
| found, now only in a study book | 210 | |

Dual: 7 marks were without evidence. The earlier estimate (4,459 and 1,032) was made by a rougher program that knew neither homonyms nor nouns of the same form. Marks changed in 2,557 of 2,694 adjectives.

| state of the forms now | singular and plural | dual |
|---|---|---|
| ancient text, parse checked | 8,392 | 53 |
| ancient text, automatic parse | 4,399 | 17 |
| study book only | 458 | 4 |
| dictionary only | 2,289 | 0 |
| model | 63,128 | 736 |

Checked: 7,348 by a card of an ancient work of the site, 741 by a sentence of GLAUx annotated by hand, 356 by reading. In 2,528 of the 12,682 cells that adjectives of two endings show in one column, the masculine and the feminine have different states.

## 2. The rule (`tools/adj_evidence.py`)
Letters, accents, movable ν, capitals, cards, quotations: the functions of `tools/noun_evidence.py`, now used by both. For adjectives besides:
- gender: masculine and feminine each for itself; a source without a gender proves none (7 cells, shown «род?»).
- degree: the table's own (`adj_degree.tsv`: πρότερος, ἐλάττων …); a comparative proves no positive.
- used as a noun: still the adjective, unless the site has a noun of its own.
- another name in GLAUx (`adj_lemmas.tsv`, 159): the same word only; διπλάσιος / διπλασίων, ἄπειρος / ἀπείρων and others are left out by name.
- homonyms in LSJ (79) and forms that a noun of the site has in the same cell: only after reading.
- dictionary: only headwords looked up by program in LSJ, for the masculine nominative, and for the feminine where the entry gives one form for both. Endings given in short (ή, όν) are no written forms.
- crasis, elision, dialect forms, adverbs: no evidence.

## 3. What was read
| round | readers | claims | made wrong on purpose |
|---|---|---|---|
| homonyms, words used as nouns, a sample of 60 automatic parses | 6, one each | 408 | 42: 39 refused; ποτοῦ (Dem. 25.61) and ἀμελεῖς (Laws 901d) accepted, for ποτοῦ all readers said that the tag was wrong; 1 undecided |
| the 88 disputed ones again, with more places, and 45 others | 2 new, one each | 133 | 20: 19 refused, the 20th was ποτοῦ again |
| forms that a noun of the site has too, and left-over homonyms | 2, both everything | 75 | 14: all refused by both |

Second round: 237 of 246 places judged the same by both readers; of the nine others seven were τὸ ποτόν "drink", settled by the rule (the site has the noun ποτόν). Third round: 245 of 250. Confirmed 361 forms (`adj_evidence_read.tsv`), refused 61 (`adj_evidence_fixes.tsv`): ἄπειρος "unlimited" for "inexperienced", Βυζάντιον and Δήλιον the places, μουσική the art, θεαταί the spectators, διπλῇ the adverb.
The sample of automatic parses: 3 wrong of 60. So the state "automatic parse" is not to be taken for a checked one.

## 4. Earlier evidence
Every old corpus mark of `nominal_tables.tsv` that is no longer upheld was looked at: the form stands in the text in another gender, by the corrected card of the site (διδακτοῦ, πτηνῷ, ἀκολάστω), or it is the noun (ἐπίκουρος, δημιουργός). An independent reviewer found no token of the form in that cell for 4,377 of 4,713 cells that lost the mark; the rest are refused, homonyms, nouns, or only in works of the site, where the corrected card decides.

## 5. Study books
35 more words stand in identified ancient places (Aesop, Herodotus, Athenaeus, Menander's Sentences, Anab. 1.7.10 …; `noun_quotations.tsv`).

## 6. Review
An independent reviewer (AI) read the program and the data. Its chief finding was right and changed the rule: GLAUx often puts a noun under the adjective of the same letters, so Βυζάντιον and ἱερῷ passed for adjectives (section 2, last but three; third round of reading). Also mended: ἄνῳ (Cra. 414a, the adverb), about 200 feminines given by LSJ but missed, dictionary rows for forms that are found.

## 7. Tests
`tools/test_table_check.py`: 29 made-up worlds for the rules, marks spoiled on purpose, tables of evidence; `tools/test_browser.py`: every adjective and pronoun table of the page against the data, class and sign of every form, phone and desktop. The whole chain was run again; `adj_evidence.py --check` found no mark moved.

## 8. Limits
- 4,416 forms rest on unread automatic parses (TODO 44); TODO 45 names the forms not read to the end.
- For the nouns the reverse case (GLAUx puts an adjective under a noun) was covered only by the reading of 25 December 2026, not by a rule.
- The 118 tables in -τέος got their marks by the same rule; their forms were not judged.

## 9. Corrections before publication (external audit of d5d75def, 25 December 2026)
The figures above are those of d5d75def.

**Other analyses on the word card** (`tools/alt_forms.py`). Right: the program asked whether any form of a cell was found and passed the answer to all of them. 233 cells held a found form beside a model or dictionary form (240 such forms). σῷ "nom. pl. of σῶς" (Ap. 28c) and ἐλευθερίαν "of ἐλευθέριος" (Anab. 1.7.3) came from there. Now every form has its own mark. The word's own paradigm is shown in full, as before.
- Nouns: single forms were right; for the two genders a source without a gender was taken for both (12 forms: παῖς, βοῦς, ὗς, μόσχος). Now neither is proved by it; the analysis stands as "common".
- Verbs: `*` stands before each form and was read so; checked with a test. Pronouns and participles have no analyses from tables, only from cards.
- One word under two entries of the site (ἄριστος and ἀγαθός superlative, κρείττων and κρατύς, ἁπλοῦς and ἁπλόος) was shown as a homonym of itself; the new marks had made this common. Now it is not shown. A numeral beside an adjective (μύριοι, μυρίος) stays two words.
- Changed cards: 37 by the first correction alone (9 word forms, 21 texts); 834 with the third against d5d75def; against the published state 6ec24f26 296 cards (80 word forms).

**Degree.** Right: `not d or lem in degree()` only asked whether the lemma is in the list. Now the tag must be the degree of the table (`degree_ok`). No tag means the positive; under the very lemma of a comparative or superlative table it means that nobody wrote the degree down. Three wrong or missing tags of GLAUx are named one by one with their ground in `adj_degree_tags.tsv`: πρῶτος under πρότερος tagged comparative (171 words), ὕστατος under ὕστερος without a tag, κράτιστος once without a tag. Changed marks: none. Without the named exceptions only ὕστατος would change.

**The open places of TODO 45.** A third reader got them without any hint, among other places; 175 more passages of δοῦλος were read by two.
- Tim. 21e ἀρχηγός: feminine, for θεός is the goddess Neith / Athena; the tag "masculine" is wrong. Predicate noun or adjective stays open. So it proves nothing for the masculine and is not counted for the feminine.
- Rep. 411b σκληροῦ: word, case and number are sure in all five readings; neuter (of τι θυμοειδές) is likelier, masculine (of σίδηρος, inside the comparison) is possible. Counted without a gender: «род?».
- Ὀλύνθιοι ἱππεῖς (Hell. 5.2.42, 5.3.3, 5.3.4) is the adjective: confirmed. ἀπείρου, Βυζαντίου, ἱερῷ (neuter), δίων, ποιώ (masculine): read to the end, refused.
- δοῦλος masculine: 172 of the 175 are the noun; in Dem. 24.75, Laws 665c and 875d the adjective is preferred, the noun possible: left open. The accusative plural stays confirmed by Dem. 59.9, the one place that GLAUx tags as an adjective and that two readers had read so.
Marks changed by this: Ὀλύνθιος nom. pl. masc. model → checked; σκληρός gen. sg. found without a gender.
