# Infinitives of the Apology, and the remarks left by the audits (branch `syntax-infinitives-apology`, 26 December 2026)

Fourth work after the Anabasis, the Crito and the Euthyphro. **All reading is AI review; no person has checked it.** The Greek, the translations, the cards and the tables were not changed.

## 1. The method before the reading
- **A lost governing word.** `governed()` let a mark aci or nci stand without any governing word. Now the word of the mark must be that of the register; none is allowed only where the register itself says "-", or a decision names both values. This brought up ten marks of the Anabasis whose governing word was missing or another: 3.1.9, 3.1.12, 3.1.14, 3.1.29, 3.4.11, 3.5.15, 5.6.27, 6.4.12, 7.2.22 ἀπολέσαι, 7.6.37 first εἶναι; all put right after the answers saved earlier.
- **Exceptions name one word.** FORM, FORM#n where the section repeats the form, FORM@SECTION beyond the cut. An exception for the words of a mark (`infinitives_words.tsv`) also records what the answers have and a reason: it does not cover other answers given later.
- **Controls in two counts**: as answered, and without the places that are open or doubtful, or whose older mark proved wrong itself (there the key was wrong, not the reader). They are named, so nothing disappears.
- **Search for what readers miss together** (`infinitives.py --suspects`): second coordinated subjects and predicates outside a mark, predicates in the wrong case. A list to look at, no corrections.

## 2. The three remarks on the Anabasis, and like cases
The search gave 60 suspects in the works read before; 13 of them, with 5 complete places put in between, went to two further AI readers apart. They agree in all 18. Corrected, nine marks:

| place | infinitive | what was missing |
|---|---|---|
| **An. 1.7.1** | ἡγεῖσθαι | Μένωνα τὸν Θετταλόν |
| **An. 6.2.10** | ἔχειν | ἄλλους |
| **An. 7.1.39** | first εἶναι | Ξενοφῶντα |
| An. 3.2.30 | γενέσθαι | τοὺς ἀρχομένους εὐτακτοτέρους (καὶ) πειθομένους |
| An. 3.5.12 | εἶναι | τὸ ἔργον ἀδύνατον |
| An. 4.6.16 | εἶναι | τοὺς κρατίστους |
| An. 6.5.21 | μάχεσθαι | ἀναρίστους |
| An. 7.7.18 | ἀπιέναι | ἡμᾶς |
| Crito 52.1 | ἐνέξεσθαι | the second σέ |

Crito 45.5 πεπρᾶχθαι (do ἡ εἴσοδος and ὁ ἀγών belong to it?): both readers in doubt, mark unchanged, both readings in `tools/open_readings.tsv`.
At 1.7.1 the task of the two readers had this very sentence as its example of a second subject (my oversight, found by the audit): their agreement proves little there. The Greek does: ἐκέλευε Κλέαρχον μὲν … ἡγεῖσθαι, Μένωνα δὲ τὸν Θετταλόν.

## 3. Result for the Apology
| | |
|---|---|
| infinitives in the register | **429 of 429**, every one read by two AI readers apart, 60 by a third |
| both readers gave the same mark | 429 |
| marks before → after | 151 → 185 |
| added | 44: aci 20, nci 17, art_inf 4, an_inf 2, hoste_inf 1 |
| taken away | 10: aci 9, nci 1 (at 31.2 twice for art_inf, at 23.1 γεγονέναι for the ὥστε that stands there already, 40.1 left open) |
| words of the mark corrected | 21; only the governing word: 32 |
| subject left out, shown by an agreeing accusative | 12 |
| no mark | 240, and 4 where the only mark was taken away |
| function | O 145, C 122, S 87, A 28, E 27, R 13, B 5, F 2 |
| governing word beyond the cut of the section | 28 |
| sentence members corrected | 14 (18.4 twice, 26.3 twice, 27.1, 29.1, 31.5 twice, 33.4 three times, 35.1, 35.3, 35.4) |

Added: aci 17.3, 18.4, 26.1 twice, 26.5, 27.2, 27.5, 28.2, 28.4, 29.1 twice, 32.3, 35.2, 35.3, 36.4, 36.5, 38.3, 39.1, 40.5, 41.2; nci 17.2, 19.5, 21.3 three times, 21.4, 22.1, 22.4, 22.5, 23.1 twice, 25.2, 27.1, 29.5, 30.1, 31.4, 41.5; article 28.2, 28.4, 31.2 twice; ὥστε 23.1; ἄν 34.4, 35.2.
Taken away: aci 22.5 ἀνερωτᾶν, 23.1 γεγονέναι, 31.2 ἠμεληκέναι, ἀνέχεσθαι, πράττειν, 31.5 γίγνεσθαι, 35.3 ἐπιορκεῖν, 35.4 ἡγεῖσθαι, 40.1 εἶναι; nci 22.1 εἰδέναι.

**Open on purpose**, both readings in `tools/open_readings.tsv`: no mark at 23.1 σοφὸς εἶναι, 24.4 εἶναι, 27.4 φάναι, 29.3 οἷόν τ’ εἶναι, 40.1 εἶναι; the mark is certain and only the subject open at 23.1 λέγεσθαι and 39.4 ὀνειδίζειν.

## 4. Controls
| | as answered | counted | left out |
|---|---|---|---|
| Apology, reader 1: hidden | 43 of 46 | 42 of 42 | 22.1, 23.1, 31.2 twice: the key was wrong |
| wrong words / false / shown | 8 of 8 / 24 of 24 / 69 of 70 | 8 of 8 / 24 of 24 / 68 of 68 | 31.5 the key was wrong, 39.4 in doubt |
| Apology, reader 2: hidden | 45 of 46 | 44 of 44 | 31.5, 39.4 |
| wrong words / false / shown | 8 of 8 / 24 of 24 / 66 of 70 | 8 of 8 / 24 of 24 / 66 of 66 | 22.1, 23.1, 31.2 twice |
| Crito, each reader: hidden / false / shown | 42 of 43 / 24 of 24 / 10 of 10 | 41 of 41 / 24 of 24 / 10 of 10 | 45.5 open, 53.4 in doubt |
| Euthyphro, reader 1: hidden / wrong / false / shown | 33 of 33 / 5 of 6 / 20 of 20 / 35 of 35 | 33 of 33 / 5 of 5 / 20 of 20 / 34 of 34 | 15.2, 8.4 open |
| Euthyphro, reader 2 | 33 of 33 / 6 of 6 / 20 of 20 / 34 of 35 | 32 of 32 / 6 of 6 / 17 of 17 / 34 of 34 | 8.4, 15.2 open, 9.4, 11.1 twice in doubt |

Where the older mark was wrong, the readers had refused it although the key called it right. Common to both readers of the Apology: 11 of 46 hidden, 2 of 8 wrong, 5 of 24 false; misled together: never. Planted wrong answers for the third reader: 24 of 24 put right.
Full marks do not measure what readers of one family miss together: see the next section.

## 5. What two agreeing readers had missed
- The search and the third reader: 26.4 second εἶναι, the second subject σελήνην with its predicate γῆν.
- The audit (two AI auditors, all 429 lines): no kind of mark wrong or missing; 26.3 ἑτέρους left out of the words; the governing words of 17.4 twice, 22.5, 26.4, 31.2, 36.3, 36.4, 38.4, 40.5; ten sentence members.
- The last reading of every changed section (138 questions, then those of the 14 sections still open in the three works): no mark wrong, one member, 35.3 ὑμᾶς.
- Not decided, no fault of the marks: 36.1 begins with a small letter, μέλητον; the print must be seen before the text is touched (TODO.md).

## 6. The audit of the programs, and what it changed
- `take` and `oldtake`: with two older marks on one word, a decision or an open question on one could take away the other, or leave the wrong one standing. Now a decision names all the marks, `open.tsv` the open one, otherwise nothing is made. No line of the site was affected (compared for the Apology).
- Controls with a wrong key counted against the reader: see section 1.
- The search did not see a second subject that also stands in the mark of an infinitive beside it, nor a pair without a comma. Measured now by taking 36 second subjects out of the marks one at a time: 33 found; not seen An. 5.3.13, 5.5.11, 6.6.20.
- Of fourteen changes made to the programs on purpose the tests noticed three. New tests catch these and four more (reach of the search, the value an exception records, the correction of a governing word); every one tried was caught. `tools/test_infinitives.py`: 201 cases.

## 7. Limits
- AI reading throughout, by models of one family; common mistakes can remain.
- The marks of ὥστε, πρίν, ἄν and the article are not compared for their governing word: eight of the Anabasis name another one than the register (TODO.md). At 46 places with such a mark the two readers name different governing words and nobody decided; the register keeps one.
- Older aci with no expressed subject by their look in texts not yet read: 387 (`aci_to_check.tsv`).
- The program now sends 60 places to the third reader; when the first round was made it sent 56. The other four were asked in the second round.

## 8. Evidence
`tools/stages/infinitives_apology/`, `infinitives_apology_2/`, `infinitives_5/` (tasks, answers, keys), hashes in `tools/stages/infinitives_books.tsv`; last readings in `tools/stages/evidence/apology/cards_answers/` and in those of the Anabasis and the Crito.
