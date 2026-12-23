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
| 7 | Marchant's signs in the smaller works of Xenophon | seen: X. Ap. 21 ⟨ὅτι⟩, 26 [γάρ]; Mem. 2.1.23 [ἐπὶ], 2.9.4 ⟨ἂν⟩ | X. Ap., Smp., Oec., Mem., Cyr. compared with the print (A02) |
| 8 | Russian and Georgian translations of the Anabasis: cuts (scope `cut`) | the sense of every section was read on Dec 22, clause by clause: a displaced clause would have been seen there; the scope `cut` is not recorded and is asked for only where a cut that had proof changes | only if the owner wants the separate proof |
| 11 | [ ] in our Russian and Georgian translations mean two things: the editor's deletion and a word added by the translator («[враги]», «[строя]») | noticed in An. 3.3.5, 3.3.7, 4.2.19 | a rule for EDITORIAL.md, then one form for the added words |
| 9 | Small: Prt. 356.5 «εἴη ;τί» has its space on the wrong side of the question mark | found by program | Burnet's page, then one line |
| 14 | **Russian Cyropaedia** (Yanchevetsky 1878): on December 4, 2026 the site changed his words in 1,046 places of 585 sections and still says "transcribed from the scan" | found and checked by two agents, 25 of 25 places seen on the page (`tools/stages/translation_sources_2026-12-23.tsv`) | owner decides: his text back, compared with the scan (the first transcription has faults too), or the credit "after Yanchevetsky, revised for this site" |
| 15 | English Cyropaedia (Miller) 47 places in 39 sections, Memorabilia (Marchant) 8 in 7: words changed under the name of the translator; Cyr. 2.3.21 lacks 29 words of the print | list made and checked | put the words of the print back, after the page |
| 16 | Rights where a text is protected 70 years after the death: Lamb (to the end of 2031), Marchant (2030), Todd (2027); in the USA free | table of all 93 translations | owner decides; the permission for the Georgian Apology (L. Berdzenishvili) is not in the repository: its scope to be noted |
| 17 | Russian Anabasis (our own): 8 runs of 12–18 words equal to M. I. Maksimova (1951) | found by program | word them anew |
| 18 | Headword of ὅπερ: ὅς (413) or ὅσπερ (13, Anabasis) | counted | one form, a rule in EDITORIAL.md |
| 19 | `lemming_six.py` writes one cache for all works: two at the same time spoil it | `stages_exec.sh` runs them one at a time | write it atomically |
| 20 | Branch `plato-translations`: our Georgian and Russian translations of 16 dialogues read whole beside the Greek (all but Crito and Parmenides, which were read before), over 400 corrections, each confirmed by a second reader; findings in the Georgian Apology of L. Berdzenishvili (`tools/stages/pending/apology_ka_findings.tsv`), nothing changed there | first and second reading | join it after this branch; the English translations and Karpov beside the Greek |
| 21 | Branch `xenophon-print`: signs of Marchant in the five smaller works, passages for the text (Oec. 9.15, Cyr. 3.1.42, 5.5.6, Smp. 4.26, 2.5, Cyr. 4.4.2, 8.2.22), cards of the Apology of Xenophon by three readers | results in `tools/stages/pending/` | enter them, then the stages |

## Queue of the full check ("the next work": the first that is not finished; what is proved: `tr_read.py coverage`, `stages.py status`)

| order | work | state |
|---|---|---|
| 1 | Crito | translations read; Russian text replaced by the print of 1903 and read again (23 December 2026); nothing open |
| 2 | Parmenides | translations read (branch `translation-review`) |
| 3 | Anabasis I–VII | translations read; every card read, A06, A08, A12 full (branch `integration-2026-12-23`, waits for the owner's word to publish) |
| 4 | the smaller works of Xenophon: Apology, Symposium, Oeconomicus, Memorabilia, Cyropaedia | Apology, Symposium, Oeconomicus, Memorabilia: translations read (branch `xenophon-small-translations`, 23 December 2026, not published); left there: the signs of the print (row 7; seen on the page: Oec. 17.14 [τὴν τροφὴν], leaf n225, Symp. 8.35 [πόλει], leaf n277 of archive.org xenophontisopera02xeno; the Perseus file has 15 such places in the Oeconomicus, 7 in the Symposium), then a look at the translations of those places. Memorabilia: translations read (same branch); Marchant's addenda (leaf n9) correct his own text in 1.6.14 (lege ὠφέλιμοι), 1.4.11, 1.5.1: a rule is needed whether the site follows the addenda. Cyropaedia: nothing yet |
| 5 | the other dialogues of Plato in the order of the site | remaining cuts and misprints (rows 2, 4) together with the reading |

1–4 in this order by the owner's instruction of 22 December 2026; 5 is a proposal.
