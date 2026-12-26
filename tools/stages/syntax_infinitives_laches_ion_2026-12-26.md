# Infinitives of the Laches and the Ion, and the rest of the method (branch `syntax-infinitives-laches-ion`, 26 December 2026)

Fifth and sixth work after the Anabasis, the Crito, the Euthyphro and the Apology. **All reading is AI review; no person has checked it.** The Greek, the translations and the tables were not changed.

## 1. What was left of the method
### Governing words, for every kind of infinitive
- `governed()` and `differ()` compared the governing word only for aci and nci. For the article, ὥστε, πρίν, ἄν and infinitives without a mark the register took one of two answers in silence. Now every difference is an error until a third reader or a line in `infinitives_decisions.tsv` with both words and the one taken settles it; `differ()` and `olddiffer()` send it to the third reader.
- The rule for the governing word is written down for every kind (EDITORIAL.md §15, rule 14) and stands in the task of the readers. With it the two readers of the Laches and the Ion named different words at 5 of 516 places, before it at 53 of 3,145.
- A mark with article, ὥστε, πρίν or ἄν may leave its governing word out, as the site has always done (165 of 173 did); one that it names must be that of the register.
- **The 53 places** (46 with a mark of that kind, 7 without a mark) **and the 8 of the Anabasis** (one is in both groups) = 60 places went to a third reader, with 10 settled places among them shown with false answers: all 10 put right. The governing word of the register changed at 31 places: 30 where two readers differed, and An. 6.6.38 ἐνέτυχον, which neither had named.
- **The eight**: An. 2.5.2 the register was wrong (παῦσαι, as the mark had it), 6.6.38 the register was empty; 3.4.19, 4.2.27, 4.5.19, 6.1.18, 7.1.30, 7.7.9 the mark was wrong and is corrected, as also 2.5.15 (δεινός, after οὕτως) and 3.3.7 (βραχύτερα).
- Doubt remains, both words in the note of the register and in `tools/open_readings.tsv`: An. 2.4.26 twice, 2.5.5, 4.5.15, 5.6.30, 6.3.16 twice, 6.5.18, 7.7.35. An auditor would take ἦσαν at 4.2.27; three readers have ἐλαφροί, "so nimble that".
- Found on the way: the subject code of An. 4.4.6 ἀδικεῖν (αὐτός alone is no predicate) and 5.6.27 καταμένειν (the understood object of πείθειν).

### The search for second subjects
- Causes of the three misses: An. 5.3.13, the subject is carried on into the next sentence, and only marks of one sentence were compared; 5.5.11 and 6.6.20, an apposition and a repeated pronoun without any conjunction, which nothing looked for. Now marks that share a word are compared across the sentence, and an accusative filed as subject that stands in no mark is named.
- Measured again on the same 36 second subjects taken out one at a time: 36 found (before 33).
- The task of `infinitives_6` was the general one, with the rules for the governing word. The new question brought up 35 accusatives in the works done; two AI readers apart judged each: subject of a participle 14, of an infinitive that is only understood 12; one repeats a subject (An. 6.6.22), one is either (Ap. 18.2), four are open already (An. 7.2.10, Crito 46.1, Euthyphro 8.4, Ap. 40.1). At An. 4.3.28 (τοὺς ἀκοντιστάς, τοὺς τοξότας) both would have the words in the mark; they are parts of an unexpressed subject, which the third reader had left out with this reason; the mark is unchanged, both views in `tools/open_readings.tsv`. One member corrected: Crito 54.4 ὅσα, adverbial.

### Is an infinitive missing from the register?
- `tools/infinitives_missed.py`: GLAUx for the word, Morpheus and Lemming for the form, against 87,400 cards of the twelve texts. Candidates only; it changes nothing.
- Five strong candidates, none an infinitive: Πέρσην twice, Ἀράξην, περιῆν (Doric forms in the analysers), and An. 7.3.18 καλέσαι, where GLAUx has an infinitive: it is the optative after ὁπότε. 32 more could be one by form (κλῖναι, σκέψαι, παῦσαι, χρῆν …), 536 only in Doric; the 32 were looked through, none is one. Three infinitives that a witness refuses are right (An. 3.4.42, 6.6.36, Ap. 33.2).
- Limit: 1,202 words have no partner in GLAUx and rest on the two analysers of forms.

### Corrected in the older report
- Ap. 26.4: the second subject σελήνην … γῆν belongs to εἶναι, not to νομίζειν.

## 2. Result
| | Laches | Ion |
|---|---|---|
| infinitives in the register | **399 of 399** | **117 of 117** |
| read by a third | 60 | 17 |
| marks before → after | 137 → 178 | 28 → 36 |
| added | 43: aci 32, nci 10, ὥστε 1 | 9: aci 7, nci 2 |
| taken away and left open | 2 (185.3, 199.1) | 1 (539.4) |
| words of an older mark corrected | 20 | 7 |
| only the governing word | 1 | 1 (536.4 εὖ) |
| subject left out, shown by an agreeing accusative | 7 | 3 |
| no mark | 218 | 78 |
| open, no mark | 8 | 3 |
| governing word beyond the cut of the section | 26 | 6 |
| members corrected | 11 | 1 |
| function | O 139, C 104, S 104, E 26, A 17, R 5, F 2, T 1, B 1 | O 35, S 31, C 21, E 18, B 5, A 3, R 2, F 2 |

Added, Laches: aci 178.2, 180.2, 181.3 twice, 181.4 three times, 182.2 twice, 186.2 three times, 186.4 twice, 187.2, 187.5, 188.5 four times, 189.3, 189.5, 190.1, 191.3 six times, 192.1, 194.2, 198.2; nci 180.2, 181.3, 184.2, 186.3, 186.5, 188.5, 195.3, 196.2, 198.4, 199.2; ὥστε 194.2. Ion: aci 530.1, 530.3 twice, 535.5, 540.1, 540.4, 542.2; nci 537.2, 541.2.
Most of the corrected older words are second subjects or predicates, or articles, that had been left out: 197.3 Λάμαχον, ἄλλους συχνούς; 198.3 the second member; Ion 537.4, 537.5, 541.1, 541.3, 542.1.
Cards: 181.3 τὸ μάθημα … ἐπιτήδειον … τὸ (μαθεῖν) nominative, not accusative: subject of the personal δοκεῖ carried on (four AI readers).

**Open on purpose**, both readings in `tools/open_readings.tsv`: Laches 181.5 ἴσχειν, 185.3 ὑπαλείφεσθαι, 186.2 second ἔχειν, 188.4 ζῆν (bracketed words), 189.5 ἐξετάζειν, 196.4 second εἶναι, 199.1 ἄρχειν, 201.3 εἶναι; Ion 530.2 κεκοσμῆσθαι, 531.1 εἶναι, 539.4 προσήκειν. The mark is certain and only the subject open: Laches 182.2 ἀμύνασθαι, 188.5 second δοκεῖν, 192.1 εἶναι.

## 3. Readings and controls
- Two readers, 516 questions each, in five packages; same mark in 508. A third: 76 places and 12 planted. Then nine places read again by another (section 4).

| | as answered | counted | left out |
|---|---|---|---|
| reader 1: hidden / wrong words / false / shown | 56 of 58 / 9 of 10 / 27 of 27 / 77 of 77 | 56 of 56 / 9 of 9 / 26 of 26 / 76 of 76 | open or in doubt: Ion 539.4; Laches 179.5, 185.3, 195.3, 199.1 |
| reader 2 | 57 of 58 / 10 of 10 / 26 of 27 / 76 of 77 | 57 of 57 / 10 of 10 / 24 of 24 / 74 of 74 | Ion 533.4, 539.4; Laches 179.5, 181.3, 181.5, 185.3, 199.1 |

Common to both 12 of 58, 2 of 10 and 6 of 27; misled at a common place: none. Planted for the third reader: false marks 6 of 6 put right, missing marks 5 of 6. The sixth, 187.3 γιγνώσκειν, was my fault: section 4.

## 4. A fault of mine in the task of the third reader
In my words to him, beside the saved task, stood: "An intensive αὐτός/αὐτόν that only agrees with an understood subject is no predicate and by itself no mark." That is true of the nominative only; the site has the accusative as expressed subject (Ap. 33.4 νυνὶ αὐτοὺς … κατηγορεῖν). He refused, against both readers, the older marks 179.5 twice and 181.3, and missed the planted 187.3. The control brought it to light. Another reader, without that sentence and without the answers, read these places and four others: all aci, as the first two readers had it. His answers hold; those of the third reader stay in the folder as they were. The rule for αὐτόν is now written down.

## 5. Audit
- Three AI auditors read all 516 lines: no wrong or missing mark, no wrong governing word, function or subject. Entered: 186.5 ὁ Σωκράτης as subject also of γεγονέναι, and six members (188.2, 189.1, 192.4, 194.3, 198.4, Ion 542.2).
- A fourth judged the 70 decisions on governing words: 63 stand, none certainly wrong; section 1 has the doubts.
- The last reading of every changed section: 121 questions, one objection (188.5 με, now an open reading).
- The review of the programs and the evidence (AI; 16 changes made on purpose, 7 passed the tests; no error in the present data). Put right, with tests:
  - `oldtake` wrote the first reader's governing word over one that a decision had settled;
  - an answer left in doubt by the last reader now needs a line in `tools/open_readings.tsv`, also when only the subject or the governing word is in doubt: the program names it. 16 older and new places of the Anabasis had none; with 4.3.28, 4.5.15, 7.7.35 they are entered now;
  - two answers that differ in anything without a third are an error for every kind of difference;
  - `infinitives_missed.py` hid Attic infinitives in -ᾶν, -ῆν among the Doric forms (four more candidates by it, ξυνῆν and χρῆν three times, none an infinitive);
  - a test took the Ion out of the list of finished works without putting it back.
- **The false marks for the two readers gave themselves away**: all 27 stood without a governing word, which among the true marks only 12 and 14 of 104 did. So "27 of 27" and "26 of 27" prove less than they seem, here and in the earlier works, whose sheets were made the same way. From now on a false mark names a governing word like a true one.

## 6. Limits
- AI reading throughout, by models of one family.
- Not decided: two aci of the Anabasis without a governing word in the register (1.3.19, 5.7.19); Ap. 36.1 μέλητον with a small letter (TODO.md).
- Older aci with no expressed subject by their look in texts not yet read: 385 (`aci_to_check.tsv`).

## 7. Evidence
`tools/stages/infinitives_laches_ion/`, `infinitives_laches_ion_2/`, `infinitives_6/` (tasks, answers, keys; in the last, `a` and `b` are the two readers of the subjects, not compared by a program), hashes in `infinitives_books.tsv`; last readings in `tools/stages/evidence/*/cards_answers/`.
