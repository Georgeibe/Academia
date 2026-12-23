# Work agreed or proposed, not started

One list for all sessions. Nothing here is begun without the owner's word ("check the next work" is that word for the queue below). "Done" says what must not be repeated (evidence: `tools/stages/completed.tsv`).

| # | work | done already | left |
|---|---|---|---|
| 1 | Reading the translations beside the Greek for their sense (A05, `tr_read.py`; way: skill `anagnosis-translation-review`; order: the queue below) | Crito, Parmenides, Anabasis I-VII: every translation, every section, first reading by agents, corrections and a sample of 5 % by other agents (`tools/stages/translation_review_2026-12-22.md`) | all other works: `python3 tools/tr_read.py coverage` |
| 2 | The other section cuts of Plato, English and Russian, inside the speeches | 2,898 cuts read, those at speeches compared by program; Apology, Charmides, Crito, Parmenides, Theaetetus, Sophist, Statesman complete | about 3,200 cuts of the other 11 dialogues |
| 3 | Syntax marks of the treebank texts except the Anabasis: optatives and ὥστε without a mark | Anabasis: 220 of 761 optatives had none, all read (`tools/mark_fixes.tsv`; `tools/stages/morphology_review_2026-12-23.md`). The adverbs ἧττον, χεῖρον, βέλτιον, πρῶτον, κάλλιστα … are done in all texts (branch `anabasis-morphology`) | list them for the other texts, two readers |
| 4 | Likely misprints of the old translations (Karpov and others) | about 60 noted in `tools/stages/tr_oddities_2026-12-22.tsv`; Karpov compared with Wikisource word by word, 14 dialogues, nothing missing | each on the page image of the edition; Wikisource itself against the print |
| 5 | Import of new works | - | nothing chosen |
| 6 | Every card read in its sentence (`card_read.py`): the other works | Anabasis I–VII complete (A06, A08, A12 full; branch `anabasis-morphology`, not published) | the works in the order of the queue; ids of A05 contain the program's number "gain" and make earlier decisions void when it changes: better without it |
| 8 | Russian and Georgian translations of the Anabasis: cuts (scope `cut`) | the sense of every section was read on Dec 22, clause by clause: a displaced clause would have been seen there; the scope `cut` is recorded for 266 (ru) and 248 (ka) only and is asked for only where a cut that had proof changes | only if the owner wants the separate proof. **The Anabasis as `managed`** waits for this row: `exec --full` was tried on 23 December 2026; not proved are 2,410 cuts (ru 1,196, ka 1,214; scope `cut`), and undecided 70 words of A01 (69: GLAUx counts the parts of a crasis or a sign apart), 4 of A02, 65 cuts of A05, 13 of A06, 1 of A12. Those of A02, A06, A12 and 7 of A05 had a decision for the changed passage, which does not count in the full mode; the rest is from before the baseline. Until then it stays `legacy` |
| 11 | [ ] in our Russian and Georgian translations mean two things: the editor's deletion and a word added by the translator («[враги]», «[строя]») | noticed in An. 3.3.5, 3.3.7, 4.2.19 | a rule for EDITORIAL.md, then one form for the added words |
| 9 | Small: Prt. 356.5 «εἴη ;τί» has its space on the wrong side of the question mark | found by program | Burnet's page, then one line |
| 16 | English translations of W. R. M. Lamb, E. C. Marchant, O. J. Todd (protected in many countries to the end of 2031, 2030, 2027) | withdrawn on December 23, 2026 by the owner's decision: `tools/tr_withdrawn.tsv`; page Sources and licences (`#sources`). Older commits of the public repository still hold them | free replacements (Jowett, Dakyns) are prepared apart; the cuts of the withdrawn texts and the readings made of them stay in the registers for the day they may come back |
| 22 | Georgian Apology (L. Berdzenishvili): 32 places that look like slips | `tools/stages/pending/apology_ka_questions.tsv`: his file and the site are equal, nothing changed | the translator's answer through the owner; then `tr_fix.py` |
| 23 | Two classes for one expression: ἰδίᾳ / δημοσίᾳ / κοινῇ / πεζῇ, τὸ πρῶτον / τὸ πρότερον, (ἀλη)θέστατα, ὀρθότατα λέγεις, τοσοῦτον μόνον, σαφέστερον, προῖκα … (25 expressions) | counted: `tools/stages/pending/conventions_2026-12-23.tsv` | owner or main AI: one rule for each in EDITORIAL.md, then all places at once |
| 24 | Russian Anabasis (ours) and M. I. Maksimova (1951): 94 runs of 8 to 11 equal words | the 10 runs of 12 words and more judged by the Greek: 3 passages worded anew, the others follow from the Greek | read the 94; where our wording came from cannot be proved |
| 25 | Russian Cyropaedia (Yanchevetsky): sections nobody has read for the sense | the 732 sections whose words changed on December 23 read beside the Greek; his other sections are his print, never read by us beside the Greek (`tr_read.py coverage cyropaedia`) | the rest, in the queue |
| 26 | Older readings that rest on one sentence of a report and not on a list (2,051 lines) | `tools/stages/evidence_map.tsv` quotes the sentence for each (one AI) | a second look at the map |
| 27 | Marks aci, nci, perc in the Anabasis stand for a part of the constructions only: the readers of 268 sections added about 50. Conditions with an optative inside reported speech have two codes: An. 7.2.25 εἰ ἄγοιμι obl_opt, 7.6.12 εἰ πείσαιμι ei_opt | `tools/mark_fixes.tsv` | decide whether every accusative with infinitive is marked; with δεῖ the site has none |
| 28 | An. 1.3.20 «ἦν δὲ φύγῃ»: so printed (Marchant, leaf n32), the sense wants ἢν | recorded in `print_checks.tsv`, card ἐάν | both copies at archive.org have ἦν: another printing or the apparatus of another edition |
| 29 | Miller's own brackets in Cyr. 5.4.44-45, 6.1.51: the site has his words without them | seen on the page | a form for them, as for our own [ ] (row 11) |
| 18 | Headword of ὅπερ: ὅς (413) or ὅσπερ (13, Anabasis) | counted | one form, a rule in EDITORIAL.md |

## Queue of the full check ("the next work": the first that is not finished; what is proved: `tr_read.py coverage`, `stages.py status`)

| order | work | state |
|---|---|---|
| 1 | Crito | translations read; Russian text replaced by the print of 1903 and read again (23 December 2026); nothing open |
| 2 | Parmenides | translations read (branch `translation-review`) |
| 3 | Anabasis I–VII | translations read; every card read by two readers and a third where they differed, all 1,469 sections confirmed (`card_read.py coverage anabasis`); waits for the owner's word to publish |
| 4 | the smaller works of Xenophon: Apology, Symposium, Oeconomicus, Memorabilia, Cyropaedia | signs and words of Marchant's print entered; translations of Apology, Symposium, Oeconomicus, Memorabilia read; cards of the Apology read by three readers; Cyropaedia: the changed sections of ru, en, ka. Left: the cards of the other four (row 6), the rest of the Cyropaedia (row 25) |
| 5 | the other dialogues of Plato in the order of the site | remaining cuts and misprints (rows 2, 4) together with the reading |

1–4 in this order by the owner's instruction of 22 December 2026; 5 is a proposal.
