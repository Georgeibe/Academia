# Syntax marks of the infinitives, Anabasis IV–VII (branch `syntax-infinitives-2`, 26 December 2026)

Task of the owner: the audit of books I–III (`syntax_infinitives_1_2026-12-26.md`) for books IV–VII, with the same register, rules, generators and controls; books I–III not read again. **All reading is AI review; no person has checked it.** The Greek, translations and tables were not changed.

## 1. Way
1. Inventory by program (`tools/infinitives_pack.py pack`): all 1,360 infinitives, 306 marks before. The automatic trees of GLAUx make candidates for the statistics only; no reader saw them.
2. 1,106 infinitives read (1,063 without a mark, 43 with a mark beside which a second could be missing) by two readers apart, nine packages each, with the rules of EDITORIAL.md §15, rule 14, the subject left out included (one case of the rule was missing in their task, see §4). Same mark in 1,090 of 1,106.
3. 88 places (a difference in mark, words, function or subject, a doubt, or an old mark refused): a third reader.
4. Marks and register lines made by program (`take`); the few decisions of the coordinator stand in `infinitives_2/decide.tsv` and `open.tsv`.
5. Every new mark read once more in its sentence by a further reader (268 questions), and the corrections of that reading by another.

## 2. Result
| construction | found | marked before | added | rejected | open |
|---|---|---|---|---|---|
| accusative with infinitive (aci) | 394 | 135 | **200** (73 with the subject left out) | 51 | 8 |
| nominative with infinitive (nci) | 216 | 62 | **30** | 123 | 1 |
| infinitive with ἄν (an_inf) | 189 | 24 | **18** | 147 | 0 |
| articular infinitive | 48 | 38 | **10** | 0 | 0 |
| ὥστε, ὡς with infinitive | 36 | 27 | **8** | 1 | 0 |
| πρίν with infinitive | 23 | 20 | **3** | 0 | 0 |

269 marks added on 266 infinitives, **4 old marks taken out** (they are counted under "marked before"): 4.6.13 προσβάλλειν (depends on προσποιούμενοι), 6.6.30 ἀφεῖναι (on δεῖσθαι), 7.1.20 σχεῖν (on ἱκανοί), each nci; 6.2.13 πορεύεσθαι, aci (πείθω has the person as its object).

| book | infinitives | aci added | nci | ἄν | articular | ὥστε | πρίν |
|---|---|---|---|---|---|---|---|
| IV | 281 | 43 | 8 | 1 | 2 | 4 | 0 |
| V | 362 | 43 | 6 | 6 | 5 | 4 | 0 |
| VI | 276 | 58 | 9 | 4 | 0 | 0 | 2 |
| VII | 441 | 56 | 7 | 7 | 3 | 0 | 1 |

Functions: complement or object of a verb 484, subject of an impersonal 312, indirect discourse 301, with an adjective, adverb or noun 49, articular 48, result 42, πρίν 23, purpose 20, absolute or command in an inscription 2 (5.3.13), not asked 79 (older aci, nci).

## 3. Controls
- Marks hidden from the readers (56 for each): 54 and 55 found again. The three others are the old marks 6.6.30, 7.1.20 and 6.2.13: a third reader refused them too, they are out.
- True marks shown (24 for each): none refused. False marks shown (24 for each): none accepted. (In three of these places a reader gave the same code on other words: the infinitive has a true aci, only the planted words were wrong.)
- Third reader: 6 true marks shown as missing, 6 false ones shown as agreed: all 12 put right.
- Last check: 32 marks on sheets of their own, 16 of them wrong: all 32 answered rightly.

## 4. What the last check changed
- 7.4.15 ἀποθνῄσκειν: Ξενοφῶντα is the object of καλοῦντες; ἐξιόντα shows the subject. 4.8.28 ἄγειν: the participles show the riders; αὐτούς (the horses) is out of the mark and is object on its card.
- 4.5.20 σκέψασθαι and 5.3.1 ἐπιμελεῖσθαι: mark taken back, open (accusative shared by a participle and the main verb).
- A mere αὐτός or σφεῖς in the nominative is no nci, as in books I–III: 4.2.1, 5.7.11, 5.7.18 (the readers would have marked them; decision of the coordinator for one rule in all books).
- Card: 7.1.28 ὄντων, second, masculine, not neuter (two readers). Members: 6.2.13 αὐτόν object, 7.6.16 ἔχοντα participle.

## 4a. What the independent review changed
A further agent (AI) read all lines and recounted the numbers. Its findings, all checked and put right:
- 5.2.9, 6.1.26, 6.4.7, 7.7.28 εἶναι: nci, since the subject is an infinitive with the article (as 2.5.15). The task given to the readers had left this case out, so their agreement was no proof. Read once more by another reader: right.
- 4.5.21 ἀναγκάζειν: ἀναστήσαντας shows the subject, τοὺς νεωτάτους is the object of πέμψας.
- 7.3.30 εἶναι, second: mark taken back (βουλομένους φίλους εἶναι: accusative by agreement only). 6.5.11 ἐφέπεσθαι: open.
- Two governing words in the register (5.6.27, 6.6.35); wording and quotations in `open_readings.tsv`; the generator now stops if an answer is missing.

## 5. Left open
- Two readings possible, no mark (`tools/open_readings.tsv`): 4.1.13 πορίζεσθαι, φέρεσθαι; 4.5.20; 4.6.10 εἶναι; 5.3.1; 5.8.22 ὑβρίζειν; 6.5.11 ἐφέπεσθαι; 6.6.2 εἶναι (δημόσιον); 7.2.10 γενέσθαι. 7.7.30 παραγενέσθαι has the mark for ἄν; whether aci or result stays open.
- Seen by the way, another category, not touched (TODO 27): 7.1.40 ὡς οὐχ ἡγησόμενον lacks fut_ptc (two readers). Doubted by one reader, not decided: 6.1.32 ἄρχειν, an older aci (it depends on συνεθελῆσαι).
- On the cards of 17 accusatives that are words of an aci (books I–VII, most of them beside κελεύω or a participle: 1.2.15 Ἕλληνας, 4.1.22 ἡμᾶς, 6.5.17 τούτους …) the sentence member is still "object", from the automatic tree. Not touched here.
- 6.4.7 the older gen_abs of βουλομένων names no subject (τινῶν): another category.
- 254 infinitives with an older mark (of 297) were not read again, but for those among the controls.

## 6. Evidence
`tools/stages/infinitives_2/`: answers of the readers as written, their tasks, keys of the controls; hashes in `tools/stages/infinitives_books.tsv`. The last check: `tools/stages/evidence/anabasis/cards_answers/` (reader-inf2-…), its control sheets `infinitives_2/last_check_controls/`.
- Morpheus and the Lemming database had to be built and fetched again on the new working machine (other hashes). For stage A06, stale because of the card 7.1.28, these builds were pinned for the Anabasis; over all 57,465 words they give the same 3,024 items as the builds of 24 December, none more and none less.

## 7. Before publication: remarks of the independent audit (26 December 2026)
The numbers of §2 are those before this section.
- **17 accusatives of an aci whose card said "object"** (§5): each read in its sentence by two readers apart, with nine true non-subjects between them (all nine kept apart; three of these are not even objects: a participle, two accusatives with a preposition). 14 are subjects of the infinitive by the rule of the site (also after κελεύω, ἐῶ, ποιῶ): member S, read once more by a third reader. 3.2.20 οὓς … ἄνδρας is the object of λαβόντες as well and 6.5.17 τούτους the object of οἶδα (prolepsis): the cards stay, **the two aci are taken back and open**, as 4.5.20 and 5.3.1. So: aci added in books IV–VII 199, in I–III (published) 42; open 9 and 8.
- 7.1.40 ὡς οὐχ ἡγησόμενον has its fut_ptc; the genitive absolute of 6.4.7 its subject τινῶν.
- `tools/test_infinitives.py`: all seven books are demanded (`COMPLETE` in `tools/infinitives.py`), and a book gone from the register and from the list at once is an error, tested for each of the seven. New check: every open infinitive of the register stands in `tools/open_readings.tsv` (18 of 18); all 30 older open readings are still there.
- Evidence: `infinitives_2/members_check/`.
