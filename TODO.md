# Work agreed or proposed, not started

One list for all sessions. Nothing here is begun without the owner's word ("check the next work" is that word for the queue below). "Done" says what must not be repeated (evidence: `tools/stages/completed.tsv`).

| # | work | done already | left |
|---|---|---|---|
| 1 | Second look at the translations read before December 24: small words, polarity of questions | every translation of the site read beside the Greek for its sense (`tools/stages/philology_2026-12-24.md`); a sample found 4–7 % small slips in older readings; four sheets and all 366 questions of our own ru, ka read again | the other sheets of December 22, a second reader; Jowett and Dakyns when the owner wants them (branch `translations-jowett-dakyns`) |
| 2 | The other section cuts of Plato, English and Russian, inside the speeches | 2,898 cuts read, those at speeches compared by program; Apology, Charmides, Crito, Parmenides, Theaetetus, Sophist, Statesman complete | about 3,200 cuts of the other 11 dialogues |
| 3 | Syntax marks: completeness (optatives, ὥστε, aci, nci, an_inf without a mark) | every mark there was read, wrong ones out, about 4,000 added (`tools/stages/philology_2026-12-24.md`); Anabasis: all optatives | a list by program of the infinitives and optatives without a mark, two readers |
| 4 | Likely misprints of the old translations (Karpov and others) | about 60 noted in `tools/stages/tr_oddities_2026-12-22.tsv`; Karpov compared with Wikisource word by word, 14 dialogues, nothing missing | each on the page image of the edition; Wikisource itself against the print |
| 5 | Import of new works | - | nothing chosen |
| 6 | Cards of the textbooks (Rouse, White, Cherny, Kühner, Yanzina) read in their sentence | Plato and Xenophon complete: 442,539 words, all sections confirmed (`tools/stages/philology_2026-12-24.md`, `card_read.py coverage`) | 67,516 words, same method |
| 11 | [ ] in our Russian and Georgian translations mean two things: the editor's deletion and a word added by the translator («[враги]», «[строя]») | noticed in An. 3.3.5, 3.3.7, 4.2.19 | a rule for EDITORIAL.md, then one form for the added words |
| 9 | Small: Prt. 356.5 «εἴη ;τί» has its space on the wrong side of the question mark | found by program | Burnet's page, then one line |
| 16 | English translations of W. R. M. Lamb, E. C. Marchant, O. J. Todd (protected in many countries to the end of 2031, 2030, 2027) | withdrawn on December 23, 2026 by the owner's decision: `tools/tr_withdrawn.tsv`; page Sources and licences (`#sources`). Older commits of the public repository still hold them | free replacements (Jowett, Dakyns) are prepared apart; the cuts of the withdrawn texts and the readings made of them stay in the registers for the day they may come back |
| 22 | Georgian Apology (L. Berdzenishvili): 32 places that look like slips | `tools/stages/pending/apology_ka_questions.tsv`: his file and the site are equal, nothing changed | the translator's answer through the owner; then `tr_fix.py` |
| 27 | Marks aci, nci, perc in the Anabasis stand for a part of the constructions only: the readers of 268 sections added about 50. Conditions with an optative inside reported speech have two codes: An. 7.2.25 εἰ ἄγοιμι obl_opt, 7.6.12 εἰ πείσαιμι ei_opt | `tools/mark_fixes.tsv` | decide whether every accusative with infinitive is marked; with δεῖ the site has none |
| 28 | An. 1.3.20 «ἦν δὲ φύγῃ»: so printed (Marchant, leaf n32), the sense wants ἢν | recorded in `print_checks.tsv`, card ἐάν | both copies at archive.org have ἦν: another printing or the apparatus of another edition |
| 29 | Miller's own brackets in Cyr. 5.4.44-45, 6.1.51: the site has his words without them | seen on the page | a form for them, as for our own [ ] (row 11) |
| 30 | Six small points of the review of the tools of December 23, 2026 (nothing wrong is let through by them) | the one important finding (`card_read.py replay --record` took a sheet without seal or code) is repaired, with a test | `publish.sh --with DIR` where every file of DIR is deleted: refuse; `tr_review.py settle`: check all groups before the first is written; `tr_read.py take`: a space after the code; `card_read.py take`: a clearer message to a reader who takes his own sheet twice; `tr_review.py score`: skip the line CODE; tests for five lines without one (code missing beside a valid seal, both refusals of `settle`, short rows of the closed list, empty `exits`) |
| 18 | Headword of ὅπερ: ὅς (413) or ὅσπερ (13, Anabasis) | counted | one form, a rule in EDITORIAL.md |
| 31 | Bare answer Ἀληθῆ, Ἀληθέστατα ("true"): nominative on the cards | rule 4 of EDITORIAL.md 15 gives the accusative (ἀληθῆ λέγεις) with a verb of saying | decide the class for the answer without a verb |
| 32 | **Neuter of ἄλλος is ἄλλον in data/adjs.json, must be ἄλλο** (found on December 24, on the site) | 597 words open this table | one cell group; then the other pronominal adjectives; `table_check.py` takes a final ν for movable after any vowel and hid it: correct that too (new questions for the card readers appear then) |
| 33 | Finite forms of the texts that are not in their paradigm: 1,675 forms, 2,883 words, 898 verbs | grouped, `tools/verbs/form_known.tsv`, `tools/stages/verb_paradigms_2026-12-24.md`; ἀποκτείνω done | in the order given there: εἶμι and compounds, λέγω (ἔλεξα), optatives, verbs in -μι, the rest |
| 34 | Cells where the generator put another form of the corpus: 129, of them 15 that look like another verb or tense | listed, `tools/stages/pending/verb_cells_from_corpus.tsv` | look up the 15 first (πλήσσω, ἀποδείκνυμι, δύω …) |
| 35 | Planted errors found in part: 39 sheets of second readers have less than three quarters found in full | counted (`card_read.py planted`); almost always the parse was right and the member named otherwise | the owner decides whether "in part" should count against the acceptance of a sheet |

## Queue of the full check ("the next work": the first that is not finished; what is proved: `tr_read.py coverage`, `stages.py status`)

| order | work | state |
|---|---|---|
| 1 | Crito | translations and every card read; Russian text replaced by the print of 1903 and read again (23 December 2026); nothing open |
| 2 | Parmenides | translations and every card read |
| 3 | Anabasis I–VII | `managed` since December 24: every stage done in full (`stages.py status anabasis`), translations, borders and every card read (AI). Left: missing syntax marks (rows 3, 27) |
| 4 | the smaller works of Xenophon: Apology, Symposium, Oeconomicus, Memorabilia, Cyropaedia | signs and words of Marchant's print entered; translations and every card read (branch `philology-2026-12-24`); published December 24 |
| 5 | the other dialogues of Plato in the order of the site | translations and every card read (same branch). Left: section cuts and misprints (rows 2, 4) |

1–4 in this order by the owner's instruction of 22 December 2026; 5 is a proposal.
