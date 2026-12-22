# Work agreed or proposed, not started

One list for all sessions. Nothing here is begun without the owner's word ("check the next work" is that word for the queue below). "Done" says what must not be repeated (evidence: `tools/stages/completed.tsv`).

| # | work | done already | left |
|---|---|---|---|
| 1 | Reading the translations beside the Greek for their sense (A05, `tr_read.py`; way: skill `anagnosis-translation-review`; order: the queue below) | Crito, Parmenides, Anabasis I-VII: every translation, every section, first reading by agents, corrections and a sample of 5 % by other agents (`tools/stages/translation_review_2026-12-22.md`) | all other works: `python3 tools/tr_read.py coverage` |
| 2 | The other section cuts of Plato, English and Russian, inside the speeches | 2,898 cuts read, those at speeches compared by program; Apology, Charmides, Crito, Parmenides, Theaetetus, Sophist, Statesman complete | about 3,200 cuts of the other 11 dialogues |
| 3 | ἧττον, χεῖρον, βέλτιον: adverb or adjective, each in its context (a separate task) | counted: ἧττον 111 cards as adjective, nearly all adverbs in use; χεῖρον about 8 of 29; βέλτιον a good dozen of 95; also μεῖον X. Ap. 24, 26 (`recheck_2026-12-22_xenophon.md`) | every card judged in its sentence, by the rule of EDITORIAL.md |
| 4 | Likely misprints of the old translations (Karpov and others) | about 60 noted in `tools/stages/tr_oddities_2026-12-22.tsv`; Karpov compared with Wikisource word by word, 14 dialogues, nothing missing | each on the page image of the edition; Wikisource itself against the print |
| 5 | Import of new works | - | nothing chosen |
| 6 | Anabasis: A06, A08, A12 for the whole text (now: the changed passages) | plan with numbers: `tools/stages/AUDIT_PLAN.md` | about 2,900 differences of the analysers, 683 lemmas |
| 7 | Marchant's signs in the smaller works of Xenophon | seen: X. Ap. 21 ⟨ὅτι⟩, 26 [γάρ]; Mem. 2.1.23 [ἐπὶ], 2.9.4 ⟨ἂν⟩ | X. Ap., Smp., Oec., Mem., Cyr. compared with the print (A02) |
| 8 | Russian and Georgian translations of the Anabasis: cuts (scope `cut`) | the sense of every section was read on Dec 22, clause by clause: a displaced clause would have been seen there; the scope `cut` is not recorded and is asked for only where a cut that had proof changes | only if the owner wants the separate proof |
| 10 | **Owner's decision:** which text is the Russian *Apology*? (The Crito was settled on 23 December 2026: replaced by the print of 1903.) | the site calls it M. S. Solovyov; it was taken from plato.today, the reprint of «Мысль», 1990 (`tools/extract_solovyov.py`). It differs in wording from the Apology printed in 1903, e.g. 33e «самого Феодота уже нет в живых», print «что касается Ѳеодота, то онъ скончался». Rights of the revised text not clear | the same way as the Crito: Творения Платона II, 1903, the same scan (archive.org 2-1903), two transcriptions, `tools/tr_replaced.tsv`; then reading beside the Greek. Nothing is changed before the owner decides |
| 11 | [ ] in our Russian and Georgian translations mean two things: the editor's deletion and a word added by the translator («[враги]», «[строя]») | noticed in An. 3.3.5, 3.3.7, 4.2.19 | a rule for EDITORIAL.md, then one form for the added words |
| 9 | Small: Prt. 356.5 «εἴη ;τί» has its space on the wrong side of the question mark | found by program | Burnet's page, then one line |

## Queue of the full check ("the next work": the first that is not finished; what is proved: `tr_read.py coverage`, `stages.py status`)

| order | work | state |
|---|---|---|
| 1 | Crito | translations read; Russian text replaced by the print of 1903 and read again (23 December 2026); nothing open |
| 2 | Parmenides | translations read (branch `translation-review`) |
| 3 | Anabasis I–VII | translations read (branch `translation-review`); left: A06, A08, A12 for the whole text (row 6) |
| 4 | the smaller works of Xenophon: Apology, Symposium, Oeconomicus, Memorabilia, Cyropaedia | Apology, Symposium, Oeconomicus, Memorabilia: translations read (branch `xenophon-small-translations`, 23 December 2026, not published); left there: the signs of the print (row 7; seen on the page: Oec. 17.14 [τὴν τροφὴν], leaf n225, Symp. 8.35 [πόλει], leaf n277 of archive.org xenophontisopera02xeno; the Perseus file has 15 such places in the Oeconomicus, 7 in the Symposium), then a look at the translations of those places. Memorabilia: translations read (same branch); Marchant's addenda (leaf n9) correct his own text in 1.6.14 (lege ὠφέλιμοι), 1.4.11, 1.5.1: a rule is needed whether the site follows the addenda. Cyropaedia: nothing yet |
| 5 | the other dialogues of Plato in the order of the site | remaining cuts and misprints (rows 2, 4) together with the reading |

1–4 in this order by the owner's instruction of 22 December 2026; 5 is a proposal.
