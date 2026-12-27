# Infinitives of the Protagoras and of Xenophon's Apology (branch `syntax-infinitives-protagoras`, 27 December 2026)

Eleventh and twelfth work. **All reading is AI review; no person has checked it.** The Greek, the translations and the tables were not changed.

## 1. Method and pages
- `tools/sheet_guard.py`: until now the first letter of a numbered word was not compared and anything could stand before it (φανία or ἀμανία passed for μανία). Now every letter counts. Free are only: ⟨ ⟩ [ ] † inside a word, [παρ]έχοιμι for ἔχοιμι (with its breathing), a closing quotation mark, the shortened name of a speaker, the gap […].
- An id must be of the text **and section** of its heading, its number a word of that section (1 to the last); a word without its number among numbered ones is an error.
- 16 new cases failed on the old program and pass now (`tools/test_sheet_guard.py`, 77 cases). All 12,156 sections of the site give true sheets.
- The same test stopped with an error on GitHub Actions after the publication of 27 December (037d1001): it asked for GLAUx, which GitHub does not have. The site was not touched by it; the test now needs no tree.
- Vase paintings (`vase/*.html`): the languages stand as on the main pages, English, Russian, Georgian, and the page is English before the program runs. The language chosen on the site is kept. `tools/test_vase.py` compares the order.
- The generator of planted marks was left as it is.

## 2. Result
| | Protagoras | Xenophon, Apology |
|---|---|---|
| infinitives | 764 | 128 |
| marks before → now | 326 → 432 | 45 → 82 |
| added | 112: aci 84, nci 15, article 11, ἄν 1, ὥστε 1 | 38: aci 27, article 7, nci 4 |
| taken out | 6: aci 5, article 1 | 1: nci |
| older marks with other words or another governing word | 79 | 14 |
| open, without a mark | 8 | 2 |

Taken out: Prot. 316c συνεῖναι, 326b οἰκειοῦσθαι (object of πείθω, ἀναγκάζω); 335b, 338e εἶναι (the subject is an infinitive); 336b διαλέγεσθαι (τοῦ belongs to οἷός τ’ εἶναι); 340e εἶναι (open); Ap. 3 ἀπολογεῖσθαι (object of μελετῶν).

## 3. Readings and controls
Two readers apart, 8 packages each: the same mark in 888 of 892. Third reader: 151 places and 12 planted, 12 of 12 put right.

| | reader 1 as answered | counted | reader 2 as answered | counted |
|---|---|---|---|---|
| true marks hidden, found again | 100 of 102 | 100 of 100 | 100 of 102 | 99 of 99 |
| wrong words | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 |
| false marks refused | 9 of 11 | 7 of 7 | 8 of 11 | 8 of 8 |

Counted leaves out places where the key was wrong or the place is in doubt. Of the marks planted as false and accepted, all proved right and stand now: Prot. 323b φάναι, 352d second πράττειν, Ap. 29 εἰδέναι, 32 τετυχηκέναι. The controls are few (wanted 48 false, found 11), and two packages of reader 2 had none.

## 4. Audit
Two independent auditors for every section (8 agents, 89 findings, many of them the same). No wrong mark and no missing infinitive. Entered: words of four marks (Prot. 316d ξένον ἄνδρα, 323a τις, 333a ἀνόμοια αὐτὰ αἱ δυνάμεις, 358b δυνατά), governing words, one function, about 35 sentence members. Not entered: τὸν δέ as subject (by convention the article), articular infinitives as subject (always P).
Afterwards every section with a change was read once more by a deciding reader of the cards (six sheets, then the older refused proposals): 311 questions and 13, three corrections. All 299 sections of the two works are confirmed.

## 5. Open
Without a mark: Prot. 313a πράττειν, 316c διαλέγεσθαι, 321b εἶναι, 332e/333a first εἶναι, 340e εἶναι, 346b ἐπικρύπτεσθαι, 356d μεταλαμβάνειν and μεταμέλειν; Ap. 15 προσειπεῖν, 23 εἶναι. With a mark, but another point open: Prot. 328b, 333b μόνον, 338e ἕνα, 340c; Ap. 15 ὑπερφέρειν. No mark in either case: Prot. 339e, 362a. Both readings of each: `tools/open_readings.tsv`.
Left as a question of the rule: whether τοὺς μέν … τοὺς δέ that divide the subject (Prot. 316d) and a contrasted second predicate without its infinitive (323b) belong to the words of a mark.

## 6. Limits
- In long reports of Xenophon (ἔφη in Ap. 2 and 10) the governing word lies more than 99 words back: 13 marks or infinitives have none; the note names it.
- Readers and auditors are all of one kind of AI: that they agree is no proof by a person.

## 7. Evidence
`tools/stages/infinitives_protagoras_xapology/` (tasks, answers, keys), `…_2/` (audits, decisions of the coordinator); hashes in `infinitives_books.tsv`; last readings in `tools/stages/evidence/{protagoras,xapology}/cards_answers/`.
