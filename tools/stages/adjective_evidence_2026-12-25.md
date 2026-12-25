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
