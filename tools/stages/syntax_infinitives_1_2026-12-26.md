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
- **A decision for the owner** (taken the same day, see §7): 39 infinitives have no subject, but an accusative predicate or participle that shows it (Smyth 1980). They got no mark (code accp in the register); on the site about 375 older aci of all texts have only an adjective or participle for their words, some of them of this kind.
- **Functions are in the register only.** The Syntax mode has no colour for complementary, subject or purpose infinitive; new marks there would be a new notation, which was not asked.
- Seen by the way, not decided: 2.1.18 ὅπως … εἶεν, the governing word of the final clause (παραδοῦναι, or rather ὑπήγετο).
- Books IV–VII, the other texts, optatives: TODO 3, 27.

## 6. Evidence
`tools/stages/infinitives_1/`: the answers of all readers (r1, r2 = first and second reader, six packages each; third), the lists of the planted controls. `last_check_first_try/` holds the answers of the last check as it was first made.
The working machine was replaced during the night, before anything of this branch had been saved. The answer files are **restored**: the same readers wrote them again from the record of their sessions. The scoring gave the same numbers as before, but no checksum of the lost first files exists, so it is not proved that the files are the same. `tools/stages/infinitives_books.tsv` marks each as restored and holds its hash from 26 December 2026 on. The last check of the new marks (step 5) was then made anew by three other readers on newly made sheets, since the first sheets were lost: again no mark refused.

## 7. After the independent audit and the decision of the owner (26 December 2026)
The numbers of §§2–5 are those of the first reading; this section says what changed after it.
- **aci with the subject left out** (EDITORIAL.md §15, rule 14). Read again from the Greek alone: the 39 infinitives without a mark, the 8 others with the code accp, 10 further ones that a program found (an agreeing accusative near an infinitive of another code), and 12 controls; two readers apart, a third for 12 places where they differed or were in doubt, with 6 controls. All AI. Of the 39: **36 marked** as aci with the subject left out, 2 open (2.3.3 ὁρᾶσθαι; 1.9.20 εἶναι, with κρίνειε or with ἱκανούς), 1 refused (3.4.49 πορεύεσθαι: λαβόντα agrees with the object of ἠνάγκασαν). Of the 8 others: 6 confirmed (two of them older aci, 3.1.45, 3.5.17; the others have ὥστε or an article for their mark), 2 corrected in the register (1.4.13, 1.4.14 δῆλον εἶναι: impersonal). Of the 10 further ones, coded as dative or context before: **7 marked** (1.2.1, 1.3.5 twice, 2.1.19, 3.1.5, 3.2.1, 3.2.36), 3 left. Controls: 11 of 12 answered as before by both; the twelfth, 3.2.26 ὁρᾶν, is really open. Answers: `tools/stages/infinitives_1_accp/`.
- So **43 aci more**; aci in books I–III now 233. The register has 151 new marks, 531 infinitives without a mark, 7 open.
- An independent review (AI) of all this found and we corrected: 3.1.45 εἶναι had the object σε among its words; the member of three agreeing words (1.10.14, 3.2.21 twice) was object, subject or attribute; 1.9.20 had been marked in spite of its second reading; the check did not look at the list for the page (CP), nor at lines where both readers agree and the register says something else.
- The page shows such an aci with "subject understood" and names the agreeing word, not a subject.
- **409 older aci** of all texts whose words hold no expressed subject (none at all, or only adjectives, participles, numerals, predicate nouns) are listed for a later check, not read: `tools/stages/aci_to_check.tsv`.
- **Audit 1**: the list of finished books stands apart from the register (`tools/stages/infinitives_books.tsv`); a book that vanishes is an error (negative tests). **Audit 2**: every reader column of the register is compared with the saved answers, both ways: no difference. **Audit 3**: §6. **Audit 5**: the four ambiguous places, and 1.9.15, 1.9.20, 2.3.3 and 3.2.26, are in `tools/open_readings.tsv`.
- **Audit 4**: μελλητέος (Cherny 114.10 νῦν οὐ μελλητέον ἀλλὰ δραστέον): the entry says "one must delay, hesitate" in the three languages, in the card, the lexicon and the sources of the meanings; the negation of the sentence is not in it. Nothing had to be changed; `tools/test_verbal_adjectives.py` now keeps it so.
