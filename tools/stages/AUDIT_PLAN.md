# Re-checking the texts published before the stage journal (plan, 2026-12-21)

**22 December 2026, evening: the order of the works stands in `TODO.md` (queue) and replaces the order given here; A05 of the Anabasis, the Crito and the Parmenides has been read in full (`translation_review_2026-12-22.md`). The numbers for A06, A08, A12 below stay valid.**
**23 December 2026: A06, A08 and A12 of the Anabasis are done for the whole text (branch `anabasis-morphology`; `morphology_review_2026-12-23.md`). The tables below show the state of 21 December.**


Rule: a legacy text gets no stage credit. It becomes `managed` only when every stage of its profile is PASS after
`stages.py exec WORK STAGE --full`, with every item decided. Until then it stays `legacy` and the site says nothing
new about its review status. One work at a time; nothing is marked in bulk.

## Order

1. **Anabasis** (7 books, 56 884 words) — first, book by book.
2. Xenophon, Apology (2 029 words) — small, same sources as the Anabasis; proves the Xenophon procedure end to end.
3. Plato, short dialogues with the sources already in place (as for the Crito): Ion, Euthyphro, Apology, Laches,
   Charmides, Hippias Major, Meno, Alcibiades I.
4. Plato, long dialogues: Symposium, Protagoras, Phaedrus, Phaedo, Sophist, Statesman, Theaetetus, Gorgias.
5. Xenophon: Oeconomicus, Symposium, Memorabilia, Cyropaedia (79 758 words, last).
6. Study texts (Yanzina, Kühner, White, Cherny, Rouse): profile `study`, no A03/A06; whole-text reading recorded in `tools/review_log.tsv`.

## Anabasis: what the programs found on 2026-12-21 (full runs; nothing reviewed yet)

| stage | state | size of the work |
|---|---|---|
| A01 alignment with GLAUx | ran, 56 884 / 56 884 words | 78 differences (mostly crases; τὰ / τυ in 6.2.4; stray tokens `g`) |
| A02 textual comparison | **PASS**, all seven books, 2026-12-22 | see "A02 and A05" below |
| A04 sections | automatic | VI.3 order confirmed on Marchant's page images (`print_checks.tsv`) |
| A05 translations | **PARTIAL**, 2026-12-22: cuts proved, sense read in 24 of 4,407 sections | see "A02 and A05" below |
| A06 morphology | ran | 2 940 differences (2 082 Morpheus, 858 Lemming) |
| A07 known error classes | automatic | — |
| A08 new lemmas | ran | 683 lemmas found in no other work (mostly names) |
| A09–A11 | automatic | — |
| A12 grammar detectors | ran | 114 suspects |

## Anabasis: steps

1. **A02** is done (full); **A05** lacks the reading for the sense (`tr_read.py coverage anabasis`). After a change of the text or a translation `exec` repeats only what changed.
2. Next: A06–A12 for the whole text (so far only the passages changed on 2026-12-22 were read).
3. **Book I as the pilot**: A01 → A12 for the whole work are run by the programs, but the items are read book by
   book (item ids carry the book). After book I: count how many of the A06 items fall into classes already settled in
   the Crito (split οὐδέ / μήτε, suppletive verbs and comparison, proper names unknown to Morpheus). A class may be
   decided with one `--match` **only after** its rows were read; the note names the class and says so.
4. Books II–VII in order. Real errors go to `token_fixes.tsv` / `lemma_fixes.tsv` / `role_fixes.tsv`, each fix
   followed by `exec` again (decisions for unchanged passages stay valid).
5. A08: 683 lemmas — headword, part of speech, three languages. Names first (mechanical: nominative, genitive,
   gender), common words read against the passage. Georgian meanings written by an AI stay marked as not checked by a speaker.
6. `record` each stage as `ai`; `human` only with the owner's own line in `human_signoff.tsv`.
7. Only when every stage is PASS: `anabasis|prose|managed|` in `works.tsv`, publication through `tools/publish.sh`.

## A02 and A05 of the Anabasis (22 December 2026, branch xenophon-infrastructure)

**Perseus is not an independent witness of Xenophon.** Site, GLAUx and Perseus share one typing of Marchant, errors included. A02 of the
profile `prose` has three programs:
- `edition` = `burnet_compare.py` with the Perseus file: import errors, brackets, section boundaries;
- `print` = `print_compare.py compare`: words, accents, brackets of the printed book. Four readings of the page: two archive.org scans, each with
  the archive's OCR and a second reading by Tesseract with its Ancient Greek model (`print_compare.py reread`; needs `pip install opencv-python-headless`);
- `punct` = `print_compare.py punct`: stops, commas, questions, parentheses, editor's signs left open, openings of speech.
The OCR only points; what decides is the page image. Nothing is corrected by program.

| book | words | places read (A02) | reported cuts read (A05) | English cuts moved |
|---|---|---|---|---|
| I | 9 322 | 144 | 25 | – |
| II | 6 744 | 113 | 29 | – |
| III | 6 938 | 110 | 26 | – |
| IV | 8 237 | 123 | 25 | 2 |
| V | 8 154 | 162 | 30 | 13 |
| VI | 6 781 | 136 | 20 | 10 |
| VII | 10 997 | 171 | 39 | 14 |

**Found on the page.** Errors of the digital text, corrected: 1.8.14 αὐτῷ **τῷ** στρατεύματι (word lost), 1.9.29 φιλαίτερον (φίλτερον), 7.6.20 ὅσῳ (ὅσω,),
3.4.16 one obelus (two). Marchant's [ ]: 57 passages (577 words, 10 whole sections) and [ἀνα]λεγόμενον restored, 19 ⟨ ⟩, 7.8.25–26.
Recorded, not changed (`print_checks.tsv`): three gaps he prints as dots (5.8.1, 6.6.28, 7.8.11: EDITORIAL.md §12, a gap is recorded only); misprints
of accents in the edition (3.2.22 ἄποροί ὦσι, 5.2.21 πλήθος, 7.7.54 ἀπιόντά γε). The punctuation of the site agrees with the print everywhere else.

**Who read.** Seven AI readers, one per book, read the strips; 56 wrong readings had been planted in the captions, all 56 were found. The main AI saw
every place where a reader reported a difference. A05: all 1 462 cuts of Brownson were read against the Greek (27 planted errors, all found; the 26 real ones of
a first reading of the reported cuts were all found again): 39 moved, words identical (`tr_moves.py`). For the Russian and the Georgian the reported cuts of all books
and every cut of book V were read (28 planted errors, all found): none is wrong. A person has not read them.

**Sensitivity** (artificial errors in four to five books): changed letters 300/300, accents 258/264, words left out 296/300 (first version 253/300), words added
299/300; the four words not reported stand where the program reports the line anyway. Marks: 754 of 756. Cuts: clauses of 3–5 words 92–95 % (before 59–70 %), 6–10 words
94–98 %, longer ones 97–100 %. The gain comes from a second look at the end of the sentence; **a whole short sentence on the wrong side is still missed at times**
(13 of the 39 real cases in the English were not reported): for an old translation read all cuts once, as was done here.

**Not possible here:** A06 needs the Lemming database (`lemmatizer.sqlite`), which this workspace does not have; Morpheus alone has no objection to the restored words
except proper names.

Other works of Xenophon: `edition` and the cut check run on all; for `print` there is one usable scan of the right edition (Cyropaedia t. IV 1910; the rest t. II,
2nd ed. 1921): use `reread` to get a second reading of it before A02.

## Found on the way, to be handled as regression tasks (REGRESSION mode), not inside one text

- Crasis without the crasis label on the card: about 120 cards outside ἅνθρωπος / ἅνθρωποι (κἀγώ, τἆλλα, ἁνήρ,
  ταὐτά, κἀκεῖνος, θάτερον, τοὔνομα …), mostly in the study texts. The list is produced by comparing each form with
  cards of the same form and lemma that have the label; forms like φίλος are false hits of that comparison.
- Two spellings of one label: "dual (dualis)" on 68 cards, "dual" elsewhere.
- `tools/burnet_compare.py`: speaker label offsets drift by 1–2 words near section boundaries.
- The lexicon example for καθάπτω begins with a closing quotation mark (sentence cut after `;`).
