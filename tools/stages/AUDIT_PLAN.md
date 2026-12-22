# Re-checking the texts published before the stage journal (plan, 2026-12-21)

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
| A02 textual comparison | unblocked 2026-12-22 | see "Unblocked" below |
| A04 sections | automatic | VI.3 order confirmed on Marchant's page images (`print_checks.tsv`) |
| A05 translations | unblocked 2026-12-22 | see "Unblocked" below |
| A06 morphology | ran | 2 940 differences (2 082 Morpheus, 858 Lemming) |
| A07 known error classes | automatic | — |
| A08 new lemmas | ran | 683 lemmas found in no other work (mostly names) |
| A09–A11 | automatic | — |
| A12 grammar detectors | ran | 114 suspects |

## Anabasis: steps

1. **A02** (tools ready): `stages.py exec anabasis A02 --full --book N`, then `print_compare.py sheet …` and read the strips.
   Every difference is settled on the page image; readings that matter are logged in `print_checks.tsv`. A reading that cannot be
   seen stays `unresolved`.
2. **A05** (tools ready): `stages.py exec anabasis A05 --full --book N`; read each reported cut beside the Greek.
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

## Unblocked on 2026-12-22 (branch xenophon-infrastructure)

**Perseus is not an independent witness of Xenophon.** Over the seven books it differs from the site in 2 word forms, 1 section
boundary and 58 bracketed passages (which GLAUx drops): site, GLAUx and Perseus share one typing of Marchant, errors included. So A02 of
the profile `prose` has two programs:
- `edition` = `burnet_compare.py` with the Perseus file (all Xenophon works are in `sources.json`): import errors, brackets, boundaries;
- `print` = `print_compare.py`: the OCR layers of two scans of the printed book. It is the independent witness; the page image decides.

| book | words | confirmed with accents | to look at | `edition` | cuts (A05) |
|---|---|---|---|---|---|
| I | 9 258 | 9 074 | 203 | 10 | 14 |
| II | 6 648 | 6 533 | 127 | 8 | 14 |
| III | 6 895 | 6 784 | 125 | 9 | 16 |
| IV | 8 070 | 7 927 | 160 | 11 | 13 |
| V | 8 050 | 7 861 | 201 | 10 | 20 |
| VI | 6 740 | 6 615 | 132 | 6 | 17 |
| VII | 10 934 | 10 714 | 240 | 7 | 28 |

Pilot: chapters I.1–3 (75 places of `print`) and all 14 cuts of book I were read; everything else in the table is a program run only.
In the pilot the site's words were right except [καὶ φύλακας] 1.2.12. Found outside the pilot chapters and seen on the page:
**1.9.29 φιλαίτερον** (site, GLAUx and Perseus: φίλτερον). To be looked at: 7.7.3 πολεμίους / OCR πολεμίοις. No text was changed.
Tried with errors put into book I: `print` reported 59 of 60 changed letters, 54 of 55 changed accents, 55 of 60 dropped and
60 of 60 added words. The cut check found 80–92 % of displaced clauses of 6–10 words, 92–100 % of longer ones and only
59–70 % of clauses of 3–5 words; all 14 of its reports in book I were false alarms. Neither program compares punctuation.

**Open, for the owner:** are the words Marchant brackets [ ] restored in Xenophon, as Burnet's are (EDITORIAL.md §12)? Until then
these items stay `unresolved` and A02 cannot become PASS.

Other works of Xenophon: `edition` and the cut check run on all; for `print` there is only one usable scan of the right edition
(Cyropaedia t. IV 1910; the rest t. II, 2nd ed. 1921), so it reports 5–10 % of the words instead of 2 %. A second scan would help.

## Found on the way, to be handled as regression tasks (REGRESSION mode), not inside one text

- Crasis without the crasis label on the card: about 120 cards outside ἅνθρωπος / ἅνθρωποι (κἀγώ, τἆλλα, ἁνήρ,
  ταὐτά, κἀκεῖνος, θάτερον, τοὔνομα …), mostly in the study texts. The list is produced by comparing each form with
  cards of the same form and lemma that have the label; forms like φίλος are false hits of that comparison.
- Two spellings of one label: "dual (dualis)" on 68 cards, "dual" elsewhere.
- `tools/burnet_compare.py`: speaker label offsets drift by 1–2 words near section boundaries.
- The lexicon example for καθάπτω begins with a closing quotation mark (sentence cut after `;`).
