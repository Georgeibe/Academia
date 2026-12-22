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
| A02 textual comparison | **BLOCKED** | no independent text is configured for Xenophon (`perseus_grc` has only Plato) and the comparison program reads Burnet's Plato |
| A04 sections | automatic | VI.3 order confirmed on Marchant's page images (`print_checks.tsv`) |
| A05 translations | **BLOCKED** | depends on A02 |
| A06 morphology | ran | 2 940 differences (2 082 Morpheus, 858 Lemming) |
| A07 known error classes | automatic | — |
| A08 new lemmas | ran | 683 lemmas found in no other work (mostly names) |
| A09–A11 | automatic | — |
| A12 grammar detectors | ran | 114 suspects |

## Anabasis: steps

1. **Unblock A02** (done Dec 22, 2026, branch `skills-audit`: `prose_compare.py`, `print_compare.py`, skill `anagnosis-prose-collation`;
   the comparison with Perseus alone would have proved nothing: the site's text comes from it). The plan was: add the Perseus text of the Anabasis (canonical-greekLit, tlg0032.tlg006, CC BY-SA: used for
   comparison only, never copied) to `sources.json`; make the comparison program work for a text that is not Plato
   (reference by book.chapter.section; no Stephanus pages; no speaker labels). Tests with a made-up text. The print
   is Marchant's OCT (archive.org `xenophontisopera03xeno`): every difference is settled on the page image and logged
   in `print_checks.tsv`. A reading that cannot be seen stays `unresolved`.
2. **A05** (proposal in the same branch: `tr_anchor.py` for suspects + a full reading recorded in `checks.tsv`; the owner decides). Decide what replaces the speaker check for a narrative text (section cuts of each translation against
   the Greek sections); the profile `prose` must say so in `registry.json` — not an exception typed in for one text.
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

## Found on the way, to be handled as regression tasks (REGRESSION mode), not inside one text

- Crasis without the crasis label on the card: about 120 cards outside ἅνθρωπος / ἅνθρωποι (κἀγώ, τἆλλα, ἁνήρ,
  ταὐτά, κἀκεῖνος, θάτερον, τοὔνομα …), mostly in the study texts. The list is produced by comparing each form with
  cards of the same form and lemma that have the label; forms like φίλος are false hits of that comparison.
- Two spellings of one label: "dual (dualis)" on 68 cards, "dual" elsewhere.
- `tools/burnet_compare.py`: speaker label offsets drift by 1–2 words near section boundaries.
- The lexicon example for καθάπτω begins with a closing quotation mark (sentence cut after `;`).
