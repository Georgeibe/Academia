# Infinitives of the Anabasis: the older marks, functions, words and members (branch `syntax-infinitives-final`, 26 December 2026)

Closes the work of `syntax_infinitives_1_2026-12-26.md` and `syntax_infinitives_2_2026-12-26.md`. **All reading is AI review; no person has checked it.** The Greek, translations and tables were not changed.

## 1. What was open
Of 2,313 infinitives 545 had a mark that stood before these branches. 111 of them had been read by two readers, 211 by one (as a control), 223 by none; for 143 no function was given. The confirmed decisions were not touched: a reader was asked only where a column was free.

## 2. Way
- `tools/infinitives_pack.py old`: 329 places for reader 1, 328 for reader 2, six packages. Among them controls (§4). Then a third reader for 52 places: a difference between the readers or from the data in mark, function, subject or words, or a doubt.
- Every change of a mark, a word or a member read once more in its sentence (§5).

## 3. Result
| | |
|---|---|
| older marks now read by two | **545 of 545** |
| confirmed | 538 |
| taken out | aci: 6.1.19 ὑποστῆναι (ἔπειθεν has the person as object), 6.1.32 ἄρχειν (depends on συνεθελῆσαι; αὐτόν is the subject of that verb), 7.6.12 ἐλθεῖν (object of πείσαιμι); nci: 7.2.17 ἰέναι (with καλά), 7.6.37 εἶναι, second (καιρός predicate, the subject is κατακαίνειν) |
| open now | 7.7.45 ἔχειν: με object of αἰτιᾶσθαι or subject; the older aci taken back |
| added | ἄν with γνῶναι, 6.1.31 |
| words of the mark corrected | 27 (20 aci, 7 nci): mostly the predicate was missing, or a word too many (καί, ἄκρατος, αὐτοῦ "there", τὸ στράτευμα of the governing infinitive) |
| functions of the 143 | O 100, C 37, S 4, E 2; none is left without function and subject |
| subject left out (accp) | 1 more, 2.4.26 εἶναι |

The 16 places of the Anabasis on the list `aci_to_check.tsv` are settled: 15 have an expressed subject (a substantivised adjective or participle, οὐδείς, ἕκαστος …), one a subject left out (7.6.16). 393 places of other texts stay on the list, not read.

**Open on purpose: 19 infinitives**, each with both readings in `tools/open_readings.tsv`; 1.6.2 (does ταῦτα belong to ἐδόκει or to ἀκούσαντι) is there too, though the mark is certain.

## 4. Controls
- True marks shown as missing, 65 for each reader: 64 found by each; the two others are 7.7.45 and 6.1.32, both really wrong or open.
- True aci with the words of an object, 12 for each: none accepted. False aci on settled places, 15 for each: none accepted. Settled places without a mark shown without one, 15 for each: none marked.
- Third reader: 6 true marks shown as missing, 6 false ones as agreed: all put right.
- Members: 24 true objects or other words among the questions; where both readers said something else than the card, it was no fault of the card: the participle after a verb of perceiving is `o` by the custom of the whole site (88 of 114 in the Anabasis), and four accusatives stand with a preposition (another task).

## 5. Words, forms and members of the marks
A program compared every mark with the forms and the sentence members (now a standing check, `fit` in `tools/infinitives.py`, with tests on spoiled data). Put right:
- **One form for the words**: article, ὥστε, πρίν alone; 27 marks named the subject too, 137 did not.
- **Members**, two readers apart each (63 and 33 questions, with 14 and 10 controls), some by the readers of the last check: 26 cards. 16 words called subject are objects, most of them the person with τάττω, πείθω, ἀναγκάζω, βιάζομαι, κωλύω, ἐπαίρω, ὑπάγομαι (1.5.7, 2.4.3, 3.1.25, 5.7.8, 5.8.8, 5.8.16, 6.1.19, 7.6.12 …); two nominatives of a personal construction were S and are s (3.1.11, 6.3.19); τόν (1.5.11), τοὺς ἄνω ὄντας (4.2.1), τοὺς φίλους γεγενημένους (7.7.16) stand as nouns; 2.5.15 σε is the object of πεῖσαι.
- 2.5.28 τὸν διαβάλλοντα is the subject of εἶναι, Μένωνα the predicate, αὐτόν the subject of the participles after εἰδώς. 2.3.11 αἰσχύνην is predicate for both readers, both with a doubt.
- The last check: 101 questions, all answered "right", and 13 remarks nobody had asked for; each decided by another reader: 7 entered (above), the member of participles left by the custom of the site, 7.6.37 καιρός left without nci by rule 14. By the way 7.6.22: the mark of the participle φυλαξαμένους loses its object πᾶσαν.

## 6. The mechanism for other works
- An item is named `TEXT.SECTION.WORD` (`crito.45.4.3`, `memorabilia-1.1.1.2`). The bare number of a book is accepted only in the two old folders of the Anabasis; a prefix that means two texts, or a bare number elsewhere, stops the program. Tests: three first books in one folder, Stephanus pages, a foreign text, a number as name.
- `infinitives_pack.py pack` takes any text of `tools/roles.py` TEXTS with its GLAUx file and book, and texts without a tree (Cherny). Tried on Crito, Memorabilia I, Anabasis I and Cherny II together: 1,267 infinitives, no id twice. No reading of other works was begun.
- `old`, `oldcheck`, `oldthird`, `oldtake` for older marks; further readings are joined to the register by `more` lines in `infinitives_books.tsv`.

## 7. Evidence
`tools/stages/infinitives_3/` (tasks, answers, keys, `members_check/`, `subjects_check/`), hashes in `tools/stages/infinitives_books.tsv`; the last check in `tools/stages/evidence/anabasis/cards_answers/`.
