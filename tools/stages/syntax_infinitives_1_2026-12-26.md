# Syntax marks of the infinitives, Anabasis I–III (branch `syntax-infinitives-1`, night of 25–26 December 2026)

Task of the owner: find **missing** syntax marks (not read the existing ones again): accusative and nominative with infinitive, ἄν with infinitive, infinitives with impersonal verbs (δεῖ, χρή) and with verbs of perception, and the difference of complementary, subject and purpose infinitive. **All reading is AI review; no person has checked it.** Greek, cards, translations and tables were not changed, but for one sentence member (2.4.10 ἀλλήλων a → i).

## 1. Way
1. Inventory by program: all 953 infinitives of the three books with their marks (277 marks on 266 words) and what the tree of GLAUx says (governing word, accusatives below it). The trees of these books are automatic, so they made candidates only, never marks.
2. Rules from Smyth (1969–2024, text read in the Alpheios edition) and Goodwin (1879, §§134, 258–269, scan OCR): EDITORIAL.md §15, rule 14.
3. 715 infinitives read: 687 without any mark and 28 with a mark beside which a second could be missing (ἄν). Two readers apart, six packages each; they saw no candidate and no answer of the other.
4. 100 places where they differed in anything or one was not sure: a third reader.
5. Every mark that was put in read once more in its sentence by a further reader (106 questions, three of them about other things).
6. Register `tools/infinitives.tsv`: one line for each infinitive, with mark, function, subject, governing word and the answers of the readers. `tools/infinitives.py --check` fails if an infinitive has no line, or text and register differ.

## 2. Result
| construction | found | marked before | added | rejected | open |
|---|---|---|---|---|---|
| accusative with infinitive (aci) | 233 | 114 | **76** | 42 | 1 |
| nominative with infinitive (nci) | 156 | 60 | **18** | 76 | 2 |
| infinitive with ἄν (an_inf) | 118 | 22 | **1** | 95 | 0 |
| articular infinitive | 53 | 48 | **5** | 1 (old mark taken out) | 0 |
| ὥστε, ὡς with infinitive | 35 | 26 | **8** | 1 | 0 |
| πρίν with infinitive | 7 | 7 | 0 | 0 | 0 |

"Found" are the candidates: for aci the infinitives with an accusative subject in the tree or in the answer of a reader; for nci those under a verb of seeming, saying or thinking that are no aci; for ἄν those with an ἄν within twelve words before or eight after. "Rejected" = read and no such construction. The fourth open place (1.2.17 προβαλέσθαι) was no candidate of the program.
- **aci rejected**: in 39 of the 80 places where the tree has an "accusative subject" both readers say it is none: mostly the object of the infinitive (βουλόμενος Πισίδας ἐκβαλεῖν, δύνηται ἡμᾶς καταλαβεῖν).
- **nci rejected**: 42 of the 76 have the same subject as the governing verb, merely understood; 19 are impersonal (σκεπτέον, εἰκός, ὥρα δοκεῖ εἶναι).

| function | infinitives |
|---|---|
| complement or object of a verb of will, power, command | 335 |
| indirect discourse | 213 |
| subject of an impersonal verb or expression | 201 |
| articular / result / πρίν / absolute | 52 / 33 / 7 / 2 |
| with an adjective, adverb or noun | 41 |
| purpose | 5 (1.2.19 διαρπάσαι, 1.6.6 εἶναι, 2.1.6 φέρεσθαι, 2.2.4 ἀναπαύεσθαι, 2.3.22 ποιεῖν) |
| not asked (older aci, nci) | 64 |

- **Impersonal verbs**: 201 subject infinitives; 45 have an accusative subject (aci; 39 of these marks are new), 155 have none (person in the dative, understood, or people in general), 1 is open. With δεῖ and χρή alone: 48, of them aci 23, before this reading 3.
- **Perception**: with the infinitive only ἀκούω "hear say" (four, marked before), γιγνώσκω "judge" (1.3.12, new; 1.9.17 impersonal), ὑφίημι "admit" (3.5.5, new). The participle after these verbs is another mark (perc).
- **Subject the same and understood**: 293 (190 complements, 59 in indirect discourse, 24 with an adjective …). They get no mark; the register names them.

## 3. Controls
- Marks hidden from the readers (57 for each): 56 and 56 found again. The two others are no oversights but doubts of the old mark: 3.5.17 ἥξειν (τούτους is the object of διελθόντας) and 3.1.45 εἶναι; both have only a predicate word or participle in the accusative (§5).
- False marks (24 for each): 24 of 24 and 23 of 23 refused. The 24th of the second reader, 2.1.8 εὑρίσκεσθαι, proved to be no error: the program had planted a true aci, and the first reader and the third found it too.
- Third reader: six true marks shown as missing and six false ones shown as agreed: all twelve put right.
- The two readers agreed on the mark in 707 of 715 places.

## 4. Error found in an old mark
2.6.26 ἐξαπατᾶν had an art_inf: the article belongs to δύνασθαι (τῷ ἐξαπατᾶν δύνασθαι). Taken out.

## 5. Left open
- **No mark was put, the Greek allows two readings**: 1.2.17 προβαλέσθαι, 1.4.18 θεῖον εἶναι, 2.2.19 γενέσθαι (οἷον εἰκός), 2.6.24 εἰδέναι (μόνος).
- **Mark certain, its words not**: 3.1.37 εἶναι, προβουλεύειν, προπονεῖν (ὑμᾶς αὐτούς, or only αὐτούς, ὑμᾶς with ἀξιοῦν).
- **Governing word not certain, no mark concerned**: 2.2.3 ἰέναι, 3.1.37 ἀξιοῦν, 3.2.26 ἐπιδεῖξαι, 3.4.42 ἑλέσθαι, 3.5.17 πορεύεσθαι.
- **A decision for the owner**: 39 infinitives have no subject, but an accusative predicate or participle that shows it (Smyth 1980). They got no mark (code accp in the register); on the site about 375 older aci of all texts have only an adjective or participle for their words, some of them of this kind.
- **Functions are in the register only.** The Syntax mode has no colour for complementary, subject or purpose infinitive; new marks there would be a new notation, which was not asked.
- Seen by the way, not decided: 2.1.18 ὅπως … εἶεν, the governing word of the final clause (παραδοῦναι, or rather ὑπήγετο).
- Books IV–VII, the other texts, optatives: TODO 3, 27.

## 6. Evidence
`tools/stages/infinitives_1/`: the answers of all readers (r1, r2 = first and second reader, six packages each; third), the lists of the planted controls. `last_check_first_try/` holds the answers of the last check as it was first made.
The working machine was replaced during the night, before anything of this branch had been saved. The answer files were written again by the same readers from the record of what they had written, word for word; the scoring gave the same numbers as before. The last check of the new marks (step 5) was then made anew by three other readers on newly made sheets, since the first sheets were lost: again no mark refused.
