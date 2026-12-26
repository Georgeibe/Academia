# Infinitives of the Charmides and the Meno, and false marks that do not show (branch `syntax-infinitives-charmides-meno`, 26 December 2026)

Seventh and eighth work. **All reading is AI review; no person has checked it.** The Greek was changed at one place, Ap. 36.1, after the printed page; translations and tables were not changed.

## 1. What was left of the method
### False marks
- Before: a false mark was any accusative with a governing word near it. Now it is an error that lies near: the object of the infinitive, the person that is the object of πείθω, κωλύω, the subject that stands one level higher; for nci the mere same subject, or impersonal δοκεῖ. The governing word comes from the GLAUx tree. Every trait that can be seen without understanding the sentence (shape, side and distance of the words, a stop between, kind, form, frequency and place of the governing word, what stands between, kind of infinitive) is spread as among the true marks. **Where a place offers no plausible one, another is taken; where there are none, there are fewer controls.** `infinitives_pack.py tells DIR` measures it; tests cover it.
- Agents who were told to find the planted marks: first version 32 of 40 (share of planted ones among all marks: about a quarter), second 39 of 40, third 18 of 40 (share 22 %), last one 15 of 19 (share 40 %, small sheet). The traits they name go over into grammar ("a noun that looks like the object"): an agent that knows Greek cannot leave that out. After the last trial the governing word beyond a full stop was barred and its form added to the traits; that was not tried again by an agent.
- What is left: single traits differ by up to .23 in share (false aci stand less often with εἶναι); pairs of traits are not balanced.
- **The sheets of the Charmides and the Meno were made with the first version** (commit 397985ad). Its false nci all had a verb of will or an unusual governing word, which no true one has: they show nothing about the reading of nci. Therefore a second set, section 3.
### Accepted controls
- A false mark that both readers accept is no agreement: it goes to the third reader, and only he, a reader who saw the place without it, or a reasoned decision can make it a true one. Before, the register could have excused the readers by their own answers. It did not happen here.
### Statuses
- "added" needs its line in `mark_fixes.tsv`, "taken out" its line or a reason, a place that `open_readings.tsv` leaves without a mark must be open in the register. Until now a place could be closed in silence.
### Governing words beyond the cut
- An. 1.3.19 βουλεύεσθαι (with ἀξιοῦν, ἀπαγγεῖλαι): δοκεῖ of 1.3.18. An. 5.7.19 τυχεῖν: ἔφασαν of 5.7.18. Both readers had named the word in their notes; the sheet had no number for it. In the same way 3.2.31 ψηφίσασθαι (δεῖ, 2.30), 4.3.13 ἥκειν (ἔφασαν, 3.12), 7.6.25 εἶναι (ἀνάγκη, 6.24).
- With τοιοῦτος + noun … ὥστε the noun is the governing word (EDITORIAL.md §15, rule 14).
### Ap. 36.1
- Burnet, Platonis opera I (archive.org, platonisopera01platuoft, leaf n68), 36a7: «Μέλητον μὲν οὖν, ὡς ἐμοὶ δοκῶ», capital letter; page image read by the main AI and looked at by the reviewer. Corrected, with a line in `text_corrections.tsv` and `print_checks.tsv`. Thirteen other proper names with a small letter: TODO.md, the print has to be seen first.

## 2. Charmides and Meno
Inventory: every infinitive form of our cards, compared with GLAUx, Morpheus and Lemming; none missed.

| | Charmides | Meno |
|---|---|---|
| infinitives | 389 | 418 |
| marks before → now | 172 → 221 | 163 → 218 |
| added | 58: aci 39, nci 15, article 4 | 59: aci 41, nci 18 |
| taken out | 9: aci 155.2, 157.2, 157.3, 162.2, 163.3, 164.1 twice, 172.4; nci 169.3 | 4: aci 81.4, 89.3, 95.2 (nci instead); nci 87.4 (open) |
| words of older marks corrected | 30 | 42 |
| now: aci / nci / article / ἄν / ὥστε / πρίν | 103 / 56 / 53 / 5 / 2 / 2 | 126 / 61 / 19 / 7 / 3 / 2 |
| no mark by the rule or open | 172 | 206 |
| functions | O 155, C 87, S 70, A 53, E 15, F 4, R 3, T 2 | O 186, C 117, S 69, E 19, A 19, R 4, T 2, F 1, B 1 |

**Open on purpose**, both readings in `tools/open_readings.tsv`. No mark: Charmides 168.5 κινεῖν, κάειν; Meno 71.5 ποιεῖν, εὐλαβεῖσθαι, 75.5 πεπεράνθαι, τετελευτηκέναι, 80.1 second ναρκᾶν, 84.3 λέγειν (ἄν), 87.1 ἐλλείπειν, 87.4 first εἶναι, 89.4 λέγεσθαι, 90.5 second εἶναι. Mark certain, or none in either case, with an open subject, predicate or governing word: Charmides 155.4, 163.2, 164.4, 165.4, 173.3, 175.2, 176.2; Meno 77.5, 78.3, 84.2, 89.1, 95.2.

## 3. Readings and controls
Two readers, 807 questions each in eight packages, same mark in 803; a third: 177 places and 12 planted, all 12 put right.

| | as answered | counted (without places open, in doubt, or where the key was wrong) |
|---|---|---|
| reader 1: hidden / wrong words / false / shown | 89 of 93 / 9 of 10 / 46 of 46 / 180 of 185 | 88 of 88 / 9 of 9 / 41 of 41 / 170 of 170 |
| reader 2 | 89 of 93 / 6 of 10 / 45 of 46 / 181 of 185 | 86 of 86 / 6 of 7 / 38 of 38 / 174 of 174 |

- Which places are left out, and why: `infinitives_pack.py check`; nearly all are older marks that were wrong themselves (κωλύει, πείσει + accusative). Not held and still counted: reader 2, one mark with wrong words; the third reader put it right.
- Common to both and missed by both: Charmides 162.2 εἰδέναι, 172.4 εἶναι, Meno 95.2 εἶναι; in all three the older mark was wrong.
- **Second set** (last but one version of the generator; `infinitives_charmides_meno_3/`): 83 infinitives in 18 sections, 15 false marks and 4 with wrong words among 48 shown. Two new readers, apart: 19 of 19 and 19 of 19. Their marks are those of the register in 82 and 80 of 83; the others are places that the register has open.

## 4. Audit
- Six AI auditors read all 807 lines: no mark certainly wrong, none missing, no infinitive without a line. 39 findings. Entered: seven persons with κωλύω, πείθω, διδάσκω filed as subject; eleven other members; five governing words (noun + ἐστί); four marks with incomplete or superfluous words.
- 22 disputed places went to two more readers, apart, both readings side by side without a hint which stands on the site: same answer at 18. The other four stay open, and so do three where the answer is against both first readers (Charmides 173.3, Meno 84.2) or the register has no form for it (Meno 95.2). Meno 84.3 λέγειν lost the ἄν mark it had got in this round.
- Not followed: τὰς μέν, τὰ δέ filed as article (76.3, 76.4, 168.5): convention of the site. "Fault in the Greek text", Meno 91.3: my fault, I had replaced λάβοι by μανία in the auditor's sheet by a careless command; the data have λάβοι.
- Last reading of every changed section: 250 questions, two objections, both entered (174.1 ἐπιστημονέστερον adverb, Meno 81.4 αὐτὸν object); a third (77.2) withdrawn by the reader when the rule was explained.
- Review of programs and evidence, 58 changes made on purpose, 20 not noticed by the checks; section 1 has what came of it.

## 5. Limits
- AI reading throughout, by models of one family.
- About 30 older infinitives with article or ὥστε have no governing word in the register, because the rule came after their reading and both readers left it out.
- One infinitive has one subject in the register: Meno 95.2 has the nci of the first member only.
- Older aci with no expressed subject by their look in texts not yet read: 368 (`aci_to_check.tsv`).

## 6. Evidence
`tools/stages/infinitives_charmides_meno/` (tasks, answers, keys, planted marks in words), `…_2/` (audit, disputed places), `…_3/` (second set), hashes in `infinitives_books.tsv`; last readings in `tools/stages/evidence/*/cards_answers/`.
