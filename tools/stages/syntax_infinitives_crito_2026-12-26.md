# Infinitives of the Crito (branch `syntax-infinitives-crito`, 26 December 2026)

The way worked out on the Anabasis, tried on a second work. **All reading is AI review; no person has checked it.** The Greek, the translations and the tables were not changed.

## 1. Result
| | |
|---|---|
| infinitives in the register | **214 of 214**, each read by two AI readers apart, 20 by a third |
| both readers gave the same mark, function, subject and certainty | 208 |
| older marks (aci, nci, art_inf, hoste_inf) | 63: 62 confirmed, 1 taken back and left open (45.5 διαπεφευγέναι) |
| marks added | 16: aci 9 (43.2, 45.4 two, 48.4, 49.3, 50.2 εἶναι, 51.2, 51.4 two), nci 2 (46.5, 53.3), art_inf 2 (49.4, 50.3), hoste_inf 2 (51.1), prin 1 (46.4) |
| subject left out, shown by an agreeing accusative | 8 of the 9 new aci; and 49.2 ἀνταδικεῖν, the one place of the Crito on `aci_to_check.tsv` (392 places of other texts stay) |
| no mark | 134 |
| open | 2 |
| function | C 65, S 65, O 48, A 18, E 11, R 5, T 1, B 1 |

Corrected in older marks: the words of 7 (44.2 two, 45.3 λυπεῖν, 45.5 πεπρᾶχθαι, 50.2 εἶναι, 53.2, 53.4), the governing word of 10, two of them wrong (43.4 τελευτᾶν: ἀνάγκη, not ἔσται; 50.2 ἀνατετράφθαι: οἷόν, not εἶναι), eight missing. One card: 49.2 ἀδικούμενον is the participle that shows the subject (P), not the subject.

**Open on purpose**, both readings in `tools/open_readings.tsv`: 45.5 διαπεφευγέναι and 46.1 δοκεῖν, «καὶ τὸ τελευταῖον δὴ τουτί … διαπεφευγέναι ἡμᾶς δοκεῖν»: is ἡμᾶς the object of διαπεφευγέναι or the subject of δοκεῖν? Two readers, the third, the reader of the last check and the reviewer all see two readings.
A note, not a mark, at 53.4: [ἂν] is bracketed in the edition; if it is kept, φανεῖσθαι has an_inf too.

## 2. Way and controls
- Two readers, 214 questions each, the older marks mixed in: 43 true marks hidden, 24 false marks shown, 10 true marks shown. Hidden marks found by each: 42; the 43rd is 45.5, now open. False marks accepted: none.
- Third reader: 18 places and 12 planted wrong answers; then 2 places (words of older marks) and 6 planted. All 18 put right.
- Every changed mark read once more in its sentence (47 questions, all confirmed); then an independent review of the branch, all 214 lines beside the Greek (§4).
- Limit: both readers got nearly the same false marks (23 of 24), so these controls test each reader, not whether both can fail together. The second round of the third reader had no control of the kind "no mark".

## 3. What the Crito showed about the method
- **Sentences run over the cut of a section** (Stephanus letters), which hardly happened in the Anabasis. The readers could not name such words: 13 infinitives. Now the sheet numbers the words before and after the section on (0, -1 …; beyond the last), and the tables write FORM@SECTION. A mark without its words, or an infinitive without its governing word, goes to the third reader.
- **A reader may miscount by one**: 46.4 προσέχειν, 51.1 (two), 53.4, each corrected with a note. Now a particle, conjunction or article is refused as governing word, a word too far away and a range of numbers too, and `governed` compares every governing word of the register with the answers and the data. In the seven books of the Anabasis it found one line of the register, 7.7.9 γενέσθαι (now ἔχοντα, as both readers have it; no mark of the site changes) and one difference that is explained by a note, 2.4.1.
- Both readers answer everything here, older marks included; so the second round asks only for the words, by program.

## 4. Independent review (AI), and what it changed
No wrong or missing mark, function or subject code among the 214. Corrected after it: the note at 53.4; three governing words beyond the cut (50.5, 51.3, 53.3); the negative of a participle is no word of the mark (51.5 stays τὸν πειθόμενον, as An. 2.6.26; now in the rule); a failing case in the tests' own invented answers; the checks of governing words, of distance and of number forms, and tests for the changes of the program that had gone unnoticed. `tools/test_infinitives.py`: 141 cases.

## 5. Evidence
`tools/stages/infinitives_crito/` and `infinitives_crito_2/` (task, answers, keys, decisions), hashes in `tools/stages/infinitives_books.tsv`; the last reading in `tools/stages/evidence/crito/cards_answers/`.
