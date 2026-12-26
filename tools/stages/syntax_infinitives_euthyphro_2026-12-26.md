# Infinitives of the Euthyphro, and a better method (branch `syntax-infinitives-euthyphro`, 26 December 2026)

Third work after the Anabasis and the Crito. **All reading is AI review; no person has checked it.** The Greek, the translations and the tables were not changed.

## 1. The method before the reading
- **Controls mostly different.** On the Crito 23 of 24 false marks were the same for both readers. `controls()` in `tools/infinitives_pack.py` now draws them apart: about a quarter is common, to compare the two, the rest belongs to one reader only. A small pool gives fewer controls, never more common ones. A new kind: a true aci shown with the words of an object. `check` says whether both were misled at the same common place.
- **Every infinitive to both readers.** `pack()` puts each infinitive, with an older mark or without, once into the sheets of each reader, whatever the size of the work, and stops if one is missing; `take` makes nothing while one lacks an answer. Before, older marks beyond the quota of the controls stayed out in large works.
- **Decisions, not notes.** A difference of the register from the answers, in the governing word or in the code, or a mark that names another governing word, needs a line in `tools/stages/infinitives_decisions.tsv` with the two values and the reason. It holds for exactly these two; an unused line is an error; a free note excuses nothing.
- Also: a governing number that falls on a particle, conjunction or article is not taken over; older marks are compared in all their words in the first round.
- **Saved results of the Anabasis and the Crito under the new checks** (nothing read again as a whole): 7 governing words and 22 codes had rested on a free note; each has its decision now, none of them changed. Four marks withdrawn in the Anabasis (2.6.26, 6.2.13, 6.6.30, 7.1.20) lacked one or both readers; these five answers were given now, with four false marks among them, none accepted: all confirm the withdrawal (`tools/stages/infinitives_4/`).

## 2. Result for the Euthyphro
| | |
|---|---|
| infinitives in the register | **189 of 189**, every one read by two AI readers apart, 27 by a third |
| both readers gave the same mark, function, subject and certainty | 180 |
| older marks | 86: 84 confirmed as marks, 2 taken back and left open (8.4, 15.2) |
| marks added | 13: aci 7 (3.5, 4.5 εἶναι, 5.1, 6.5 second εἶναι, 7.2, 10.5 third φιλεῖσθαι, 11.5), nci 5 (2.4, 3.1, 5.3 ὁρᾶν, 11.2, 12.2 second εἶναι), art_inf 1 (11.3 third μένειν) |
| subject left out, shown by an agreeing accusative | 5: 2.3 ἐγνωκέναι and 14.5 (older marks), 3.5, 5.1, 6.5 |
| no mark | 88 |
| open | 4 |
| function | O 76, C 48, S 38, A 19, E 4, B 2, T 2 |
| ὥστε, ὡς = ὥστε, ἄν with an infinitive | none in the text; πρίν 2, both marked before |

Corrected in older marks: the words of 12 aci and nci and of 3 marks with article or πρίν; the governing word of 20 (mostly missing before).
Fifteen infinitives have their governing word beyond the cut of a section (FORM@SECTION), some also words of the mark (4.5, 5.2, 11.2).
Cards: 10.5 ὅσιον and 11.1 θεοφιλές in διὰ τὸ ὅσιον εἶναι ἐφιλεῖτο are nominative, not accusative (Smyth 1973; found by the audit, confirmed by a further reader); 11.1 τοῦτο (πέπονθε τοῦτο τὸ ὅσιον) is accusative, the object, not the subject (found by that reader; it agrees with the notes of three readers of the infinitives, no separate reading was made of it). Members: 7.2 ἡμᾶς S, 14.5 διδόντα P, 15.2 ἐμέ o, Δαίδαλον a.

**Open on purpose**, both readings in `tools/open_readings.tsv`: 7.1 εἰρῆσθαι, 8.4 second ἀδικεῖν, 12.2 first εἶναι, 15.2 ποιεῖν. At 8.4 (οἱ μέν φασιν ἀλλήλους ἀδικεῖν) every AI reader prefers aci, two of them were sure; three were in doubt, so it stays open.

## 3. What was read, and the controls
- Two readers, 189 questions each, in two packages; a third: 25 places and 12 planted wrong answers, then 2 places and 12 planted. All 24 put right. One planted place was 8.4, an open one, which should not have been a control; now open and doubtful places are excluded.
- Controls of each reader: 33 true marks hidden, 6 true aci with wrong words, 20 false marks; common to both 7, 1 and 4 of these, all others different. Hidden marks found again: 33 and 33. False marks accepted: none. Wrong words accepted: none (15.2 was refused as a mark by both and is open). Misled at a common place: none.
- Every changed mark, member and card read once more in its sentence: 65 questions, 63 confirmed, one mark corrected (9.5, both questions about it): the second subject τὸ ἐναντίον with its predicate, which both readers had left out. Then 4 questions on what the audit had changed, all confirmed.
- An independent audit (AI) of all 189 lines and of the programs.

## 4. The audit, and what it changed
- **A hole**: `problems` compared function and subject with the answers, not the mark. A mark that both readers gave could vanish from data and register together. Now the whole code is compared. 40 older lines of the Anabasis differ in the mark: 36 are the subjects left out, marked under the rule approved after the first reading, 4 rest on reasons that stood in a free note; all have their decision now, no mark changed.
- 9.5 (above), the two nominatives of 10.5 and 11.1.
- Texts without sentence members had no false marks among the questions; the number of controls did not grow with the work (Cyropaedia: packages without any). Both put right; `pack` says when a kind or a package has none.
- `take` says when a line of open.tsv or decide.tsv belongs to an older mark and takes effect in `oldtake`.
- Ten of twelve changes of the program had gone unnoticed by the tests; these ten and four new ones are each caught now. `tools/test_infinitives.py`: 166 cases.

## 5. Limits
- All is AI reading, by models of one family: a mistake they share can stay unseen. Two such cases were found by the later readers here (9.5; the case in 10.5 and 11.1).
- κινδυνεύω with infinitive has no mark. This is a convention of the whole site, now written down (EDITORIAL.md, rule 14); both readers at 2.3 and one at 11.1 and 11.4 would have called it a personal construction.
- A second coordinated subject belongs to the words of a mark: written down now. In the Anabasis the audit saw three places without it (1.7.1, 6.2.10, 7.1.39); not touched, see TODO.md.
- Older aci with no expressed subject by their look: 390 places of other texts stay on `aci_to_check.tsv`.

## 6. Evidence
`tools/stages/infinitives_euthyphro/`, `infinitives_euthyphro_2/`, `infinitives_4/` (task, answers, keys, decisions), hashes in `tools/stages/infinitives_books.tsv`; the last readings in `tools/stages/evidence/euthyphro/cards_answers/`.
