# Ἀνάγνωσις: Ancient Greek, word by word

A small static website for reading Ancient Greek texts. Tap any word to see its dictionary form, meaning (English or Russian) and full parsing. Verbs are coloured by tense, and a translation can be shown under each section.

Texts:
- Plato, *Apology of Socrates* (Stephanus pages 17–42), with English and Russian translations.
- Plato, *Euthyphro* (2–16), *Crito* (43–54) and *Phaedo* (57–118), with English and Russian translations.
- Plato, *Alcibiades I* (103–135, id `alcibiades`) and *Hippias Major* (281–304, id `hippiasmajor`): GLAUx `0059-013.xml`, `0059-025.xml` (automatic), the same pipeline; English W. R. M. Lamb / H. N. Fowler (Perseus eng2, CC BY-SA; in Hippias Major Perseus prints 302e twice for 302d, 302e — `extract_plato_tr.py` corrects a repeated mark when the one before is missing), Russian Karpov (1863; no separate 118b, 122e in Alcibiades, 298c in Hippias). Text ids must be letters only (the router reads `#id-page-section`). GLAUx speaker marks (`SPEAKER=…`) are dropped by `apply_glosses.py`.
- Xenophon, *Anabasis*, Books I–VII, with English translation.
- Xenophon, *Cyropaedia*, *Memorabilia*, *Apology of Socrates*, *Symposium* and *Oeconomicus*, with English, Russian and Georgian translations.

## Publish on GitHub Pages
1. Create a new repository on GitHub and upload everything in this folder (keep the folder structure).
2. In the repository, go to **Settings → Pages**. Under "Build and deployment", choose **Deploy from a branch**, then branch `main` and folder `/ (root)`. Save.
3. After a minute the site is live at `https://<your-username>.github.io/<repository-name>/`.

The site is plain HTML, CSS and JavaScript with no build step. To try it on your own computer, run `python3 -m http.server` in this folder and open http://localhost:8000. Opening `index.html` directly from disk won't work, because browsers block loading the data file that way.

## Editorial rules
Lemmatization (morphological lemma vs. main dictionary entry: εἶμι / ἔρχομαι, εἶπον / λέγω, ἱερός / ἱερόν / ἱερά), corrections of the Greek text and their record: see [EDITORIAL.md](EDITORIAL.md).

## Tests (run before every publish)
`tools/check.sh` runs all regression tests; `tools/publish.sh "message"` runs them and publishes only if they pass. Exit 0 = everything ran and passed, 1 = a failure, 3 = something could not run (`python3 tools/sources.py env` lists what the checks need, `tools/sources.py fetch` gets what is public, `tools/requirements.txt` has the Python packages): incomplete is not a pass and is not published. On GitHub the summary page of the run lists every check with its result (`tools/check_summary.py`).
- `tools/key_check.py REF` — every word of the published texts keeps its form, card, member, marks, status and single decisions; a change is allowed only by its own line in `tools/stages/token_changes.tsv` (word, field, old value, new value). `tools/print_register.py --check` — one register of page images.
- `tools/test_data.py` — structure of every text: word → lemma/parse indices, sections cover the text, lemma counts, meanings in all three languages, construction and idiom marks, `data/lexicon.json` up to date, files named in `index.html` and `sw.js` exist.
- `tools/test_corpus.py` — known error patterns in the word cards (οὐδέ/οὔτε filed under δέ/τε, πρῶτος under πρότερος, ἦν δ’ ἐγώ under εἰμί, deponent aorists in -θη- parsed as middle; article vs. next word in case or gender, ὁ ἐμός filed under ἐγώ, -ως adverbs parsed as adjectives). Places a reader has checked and found correct are listed in `tools/test_corpus_reviewed.tsv`; any new place fails the test until it is fixed (in `tools/token_fixes.tsv`) or reviewed.
- `tools/test_ptc.py` — participles: the generator against the reference paradigms of the grammars, control sequences, every stored participle, corpus coverage (see “Participle declensions”).
- `tools/test_handouts.py` — the syntax handouts (see below).
- `tools/test_browser.py` — opens every text and handout in Chrome at phone and desktop size: words and cards, syntax mode, deep links, handout search and diagrams, no JavaScript errors. Needs Python Playwright; skipped if it is missing (`tools/check.sh --no-browser` skips it on purpose).

## Folders
- `index.html`, `css/`, `js/`: the website.
- `data/apology.json`, `data/anabasis-1.json`: each text with every word's parsing, the dictionary (English and Russian meanings) and the translations. Multi-book texts have one file per book.
- `tools/`: scripts that produce the data.
  - `build.py` converts a GLAUx text to a word database.
  - `export_site.py` turns that database into the website JSON.
  - `merge_gorman.py` replaces GLAUx's automatic parsing with Vanessa Gorman's hand-checked treebank where one exists (used for Anabasis I and III; the other books use GLAUx's automatic parsing).
  - `extract_perseus_sections.py` extracts a Perseus translation divided by book/chapter/section (Brownson's Anabasis).
  - `extract_fowler.py` extracts the English translation of the Apology, and `extract_solovyov.py` the Russian one (from a PDF of the plato.today page), both split by Stephanus section.
  - `glosses.tsv` and `glosses_ru.tsv` are the hand-written English and Russian meanings. Edit them to fix a meaning.
  - `apology.db` is the converted Apology. To fix a Russian meaning, edit `glosses_ru.tsv` and run:
    `python3 tools/export_site.py tools/apology.db tools/glosses_ru.tsv tools/eng_fowler_apology.json tools/rus_solovyov_apology.json data/apology.json apology stephanus tools/kat_berdzenishvili_apology.json`
    For Anabasis book N (1–7): `python3 tools/export_site.py tools/anabasisN.db tools/glosses_ru.tsv tools/eng_brownson_anabasisN.json - data/anabasis-N.json anabasis section` (for books with a file `tools/rus_anabasisN.json`, use it instead of `-`; it is an experimental translation made for this site)
    For Cyropaedia book N (1–8): `python3 tools/export_site.py tools/cyropaediaN.db tools/glosses_ru.tsv tools/eng_miller_cyropaediaN.json - data/cyropaedia-N.json cyropaedia section`, then `tools/constructions.py` on that book's GLAUx XML (GLAUx file `0032-007.xml`, split by `div_book`) and `python3 tools/apply_glosses.py`. The English translation is Walter Miller's (1914) from Perseus; the parsing is GLAUx's automatic one.
    For Memorabilia book N (1–4): GLAUx file `0032-002.xml` (annotated by hand in GLAUx), split by `div_book`; `build.py` → `export_site.py tools/memorabiliaN.db tools/glosses_ru.tsv tools/eng_marchant_memorabiliaN.json - data/memorabilia-N.json memorabilia section` → `constructions.py` → `apply_glosses.py`. English: E. C. Marchant (1923), Perseus `tlg0032.tlg002.perseus-eng2.xml`, CC BY-SA. Meanings of the ~700 words new in this text are in the gloss fix files.
    For Xenophon's Apology, Symposium and Oeconomicus (`xapology`, `symposium`, `oeconomicus`): GLAUx files `0032-005.xml`, `0032-004.xml`, `0032-003.xml` with `div_section` prefixed by `1.` (book 1) — for the Apology also chapter `1.` — → `build.py` → `export_site.py tools/<text>.db tools/glosses_ru.tsv tools/eng_<translator>_<text>.json tools/rus_<text>.json data/<text>.json <text> section tools/kat_<text>.json` → `constructions.py` → `apply_glosses.py`. English: O. J. Todd (Apology, Symposium) and E. C. Marchant (Oeconomicus), 1923, Perseus `tlg0032.tlg00{5,4,3}.perseus-eng2.xml`, CC BY-SA, re-split where a sentence fell into the wrong section. Russian and Georgian: experimental translations made for this site from the Greek. In Oec. 20.26 the text's νὴ Σί’ is corrected to νὴ Δί’.
    For Plato's Euthyphro, Crito and Phaedo (`euthyphro`, `crito`, `phaedo`): GLAUx `0059-001.xml`, `0059-003.xml` (hand-annotated) and `0059-004.xml` (automatic) → `build.py` (needs `GNTSP_DB`) → `export_site.py … <text> stephanus` → `constructions.py` → `apply_glosses.py` → `build_lexicon.py`. The Stephanus sections are checked against the Perseus Greek text (`tlg0059.tlg00N.perseus-grc*.xml`): every section is present, in order; where GLAUx merged two sections, `tools/stephanus_split.py` splits them at the word where Perseus starts the second (Euthyphro 12b). Translations, split by exact Stephanus section with `tools/extract_plato_tr.py` (modes `perseus`, `karpov`, `lines`) and set with `tools/add_tr.py`: English H. N. Fowler (Loeb 1914–1966), Perseus `perseus-eng2.xml`, CC BY-SA; Russian V. N. Karpov (1863, Euthyphro and Phaedo) and M. S. Solovyov (Crito), public domain, from ru.wikisource.org. Karpov's Phaedo has no marks for 86d, 86e, 105c, 117d (and Hippias Major 298c, Alcibiades 122e): those sections were split off the preceding one at the sentence nearest the Greek boundary (approximate, logged in `tools/tr_section_moves.tsv`). `tools/tr_check.py` (in check.sh) fails on a missing section and on any change of a translation's text sequence (fingerprints in `tools/tr_sequence.tsv`; `--update` after a deliberate, logged change such as `tools/tr_typos.tsv`). Word cards were checked by section against Smyth/LSJ (`token_fixes.tsv`); Morpheus (`tools/morph_check.py`) was used for the cross-check of lemmas. New lemmas: glosses in the three fix files and `lemma_new.json`, declension tables added to `data/nouns.json`/`data/adjs.json` (hand corrections in `noun_manual_new.py`), verb tables from `tools/verbs/build_all.py` for verbs not yet in `data/verbs`.

    For Laches, Charmides, Ion, Protagoras, Meno, Gorgias (`laches` … `gorgias`; GLAUx 0059-019, -018, -027, -022, -024, -023, automatic): the GLAUx text is compared word by word with Burnet (Perseus `perseus-grc2`) by `tools/burnet_compare.py TEXT XML OUT` (omissions, duplicates, speaker names glued to words, punctuation, Stephanus boundaries; the remaining differences are Perseus typos). Speaker attribution of the translations is checked against Burnet's labels with `tools/speaker_check.py` (`--shift`: whole speeches moved across a section boundary; `--bounds`/`--fixbounds`: boundaries a whole speech away from the Greek; doubtful cuts reviewed by AI, approximate moves marked); every move is logged in `tools/tr_section_moves.tsv`. The translators' words are never changed. Lemming/Morpheus check of every word card: `tools/eval/lemming_six.py` → `tools/eval/lemming_six_flag.py` (keeps only differences that are not site conventions and not individual decisions).

    Phaedrus and Symposium (`phaedrus`, `psymposium` — `symposium` is Xenophon's; GLAUx 0059-012, 0059-011, automatic): same procedure as the six dialogues above. English: Fowler (Phaedrus), Lamb (Symposium; 181b split off by hand). Karpov's Wikisource anchors 330b–e of the Phaedrus are typos for 230b–e (`extract_plato_tr.py` FIX); his Symposium has no marks for 173d, 173e, 189b, 206e, 207d, 208d, 222c (split off at the nearest sentence, `tools/tr_section_moves.tsv`). Greek text: φθονερὸν δὴ ἀνάγκη restored at Phdr. 239a from Burnet's printed text (missing from GLAUx and the Perseus digitisation); Phdr. 270a keeps Burnet's διανοίας with a textual note on the card (`tools/text_notes.tsv` → data TN: variant readings and syntactic remarks such as nominativus pro vocativo, Smp. 172a); ;τί at Smp. 202d, 218c separated (`text_corrections.tsv`); Burnet's gaps in verse quotations are `Gv` cards. Georgian and modern Russian translations: experimental, by AI from the Greek in three parts per dialogue with a shared glossary (`tools/plato_tr_notes/notes_{phaedrus,psymposium}_{ka,ru2}_[abc].md`).

## Adding a text
1. Run `tools/build.py` on a GLAUx XML file.
2. Write `glosses_ru.tsv` entries for any new words.
3. Run `tools/export_site.py` to make `data/<text>.json`.
4. Add the text to the `TEXTS` list at the top of `js/app.js`.
5. Plato: the Greek text of a new dialogue is taken from the Modern Translation Project corpus (permission to publish it: Dec 15, 2026); the tokens and their cards come from GLAUx, aligned to that text. It is always compared with the sources used before — GLAUx and Perseus/Burnet (`tools/eval/mtp_corpus_compare.py`, `tools/burnet_compare.py`) — and every divergence is read on the scan of Burnet's page before the text is fixed (the print decides; MTP errors are reported to the project). The texts already published are not replaced by the MTP text: they change only where a difference is confirmed on the scan. Every difference is read on the printed Burnet page before anything changes; the existing cards stay, and a changed form gets its lemma, parse, translation, syntax and provenance checked (`text_corrections.tsv` + `token_fixes.tsv`). The corpus is never replaced wholesale.
   Commands for a new dialogue (first used for the Parmenides, Dec 22): `build.py` → `export_site.py … TEXT stephanus` → **`tools/mtp_base.py MTP_JSON data/TEXT.json [--dashes 137c:Πῶς]`** → cards of the inserted words in `token_fixes.tsv` → `constructions.py` → `apply_glosses.py` → `roles.py`, `provenance.py`, `alt_forms.py`, `ptc_occ.py`, `build_lexicon.py`. `mtp_base.py` replaces the reading text of every section by the MTP text, gives every word GLAUx lacks a token of its own (NEW), takes over the MTP spelling (FORM) and stops with exit 1 if GLAUx has a word the MTP text does not have (LOST). Proof: after it `mtp_corpus_compare.py` finds no difference. (Theaetetus, Sophist and Statesman were built on the GLAUx text and only compared with the MTP text; the first build of the Parmenides on Dec 21 repeated that and was replaced.)

   Guards since Dec 22: `tools/stages/text_base.tsv` + `tools/base_check.py` (what the text was really built on; receipt of `mtp_base.py`; built into A01), `tools/semdiff.py REF --strict` + `tools/stages/changes.tsv` (no undeclared change in the other texts; run by `publish.sh`), `tools/checks.py` + `tools/stages/checks.tsv` (who checked what: agents, main AI, sample, program, person). Tests: `tools/test_integrity.py`.

### Xenophon against the printed Marchant
`tools/burnet_compare.py` also reads Perseus files divided into book / chapter / section; `tools/print_compare.py` compares a text with the OCR layers of archive.org scans of the printed edition and cuts the places to be looked at out of the page images; `tools/tr_align.py --greek` checks the section cuts of translations without speaker names; `print_compare.py punct` compares the punctuation, `print_compare.py reread` makes a second OCR of the page images (opencv, tesseract, model `grc`). Whole sections can be added to a text (`new section before X:` in `text_corrections.tsv`); syntax marks of inserted words stand in `tools/syntax_marks.tsv`. They are the programs of A02 and A05 for the profile `prose` (`tools/stages/registry.json`); sources in `tools/stages/sources.json`, results and limits in `tools/stages/AUDIT_PLAN.md`, tests in `tools/test_xenophon.py`.

### Modern Translation Project corpus (internal check only)
The project sent its corrected Greek texts of Plato (JSON) and a breathing check of its own texts. Terms: the Greek text he established may be used and published (Dec 15, 2026); the source files themselves are **not** put in this repository (keep them outside it, e.g. in `private/`, which git ignores), our GPL-3.0 does not extend to them, their modern translations and Sanskrit materials are never used (nor notes and audio); the source archives are not published whole without separate agreement. Printed originals are not OCR'd again: scans are consulted only where a divergence is found. Credit: `DATA_SOURCES.md`, README and the legend of each Plato text (`MTP_TEXTS` in `js/app.js`).
- `python3 tools/eval/mtp_corpus_compare.py plato-greek.json OUT_DIR [TEXT…]` → `OUT_DIR/diffs.tsv`, `summary.json`: Unicode-aware (NFC, one apostrophe) comparison of every published Plato text; classes omission, addition, letters, accent, breathing, iota_subscript, diaeresis, case (counted only: Burnet capitalises speech openings), split_join, elision, punctuation, speaker, boundary, variant, critical signs, mtp_stray. A new MTP version: run it again and look only at rows not yet in `text_corrections.tsv`.
- Every row that is a real difference is checked on the scan of Burnet's page (AI reading of the image, uncertainty marked). Dec 15: 2 printed lines missing from GLAUx and Perseus restored (Alc. I 104a, Prt. 346c), 15 diacritic/letter corrections; MTP agreed with the print in all of them except Prt. 313e (Phdr. 249c: the print has the enclitic ἐστιν, as MTP; our first reading ἔστιν was wrong and is undone). Left as they are: Prt. 348e ἀποκρυπτόμενων and Grg. 522d αὕτη γάρ τῆς (accents impossible in Greek: misprints in Burnet, reproduced by MTP); speaker labels printed at the end of a section whose speech runs into the next (Ion 537c, 538a; Meno 77e, 82c; Grg. 454c–d, 478b): our sections follow the speech.
- `python3 tools/eval/mtp_critical_signs.py plato-greek.json` → `tools/critical_signs.tsv`: Burnet's ⟦deleted⟧ and ⟨added⟩ words aligned with our text. `apply_glosses.py` shows deleted words that are in our text as [ ], added ones as ⟨ ⟩ (section text only; the word cards stay; idempotent, tested in `test_decisions.py`). Since Dec 22 a deleted word absent from our text is restored in [ ] (EDITORIAL.md §12): `tools/mtp_base.py` does it for a new dialogue, `tools/eval/missing_signs.py` lists what the published ones lack (nothing since the 197 places of `tools/stages/restored_signs.tsv` were restored).
- **Inserting words into a published text**: a line of `text_corrections.tsv` ending in `after FORM#n: words` (or `at the start: words`); `apply_glosses.py` calls `tools/insert_tokens.py`, which moves everything tied to word numbers (sections, C, I, PC, R, S, Q, AC, TN). Then: a card for every new word in `token_fixes.tsv`, a member in `role_fixes.tsv` (reason "word in Burnet's [ ] restored …": `roles.py` and `provenance.py` pass over these words when they align with GLAUx), new numbers for keys like `ὅτι#1` whose word has moved, and the proof: `python3 tools/key_check.py REF` (run by `publish.sh`).
- "after τοῦ#2" in the status names the 2nd of several identical places (the sign of Prm. 162a had been set at the 1st). Cruxes (†) are recorded, not displayed yet.

## Sources and licences
- Greek text, lemmas and parsing: [GLAUx](https://github.com/alekkeersmaekers/glaux) (A. Keersmaekers, KU Leuven), CC BY-SA 4.0. It is based on the [Perseus Digital Library](http://www.perseus.tufts.edu/). For the Apology, the annotation comes from Vanessa Gorman's hand-made treebank.
- Anabasis: Greek text from Perseus; parsing from GLAUx, corrected with [Vanessa Gorman's treebank](https://github.com/vgorman1/Greek-Dependency-Trees). English translation: C. L. Brownson (1921–1922), Perseus, CC BY-SA.
- English translation of the Apology: H. N. Fowler, *Plato in Twelve Volumes* (1914), from [Perseus](https://github.com/PerseusDL/canonical-greekLit), CC BY-SA.
- Russian translation: M. S. Solovyov, *Творения Платона*, vol. II (Moscow: K. T. Soldatenkov, 1903), pp. 291–323, public domain; typed from the page images (`tools/solovyov1903_apology.txt`), set by `tools/extract_solovyov1903.py apology --data`. The sections begin where the Greek of Burnet begins, placed by reading. Until December 23, 2026 the site had the text of the reprint of «Мысль» (1990, via plato.today, `tools/extract_solovyov.py`), a revision with other wording.
- Georgian translation: Levan Berdzenishvili, used with the translator's written permission (26 November 2026). This translation is **not** covered by the site's open licences; please ask the translator before reusing it. The notes and part headings are not included.
- English meanings: partly from the dictionary of the [Greek Study App](https://github.com/claypotfrog/GNTSP) by Jeff Jansen (GPL-3.0), partly written for this site.
- Russian meanings: written for this site.
- Code and data of this site: GPL-3.0 (see `LICENSE`). CC BY-SA 4.0 material can be included in GPL-3.0 works.

Corrections and suggestions are welcome as issues or pull requests.

---

# Ἀνάγνωσις: древнегреческий, слово за словом

Небольшой статический сайт для чтения древнегреческих текстов. Нажмите на любое слово, чтобы увидеть его словарную форму, значение (по-английски или по-русски) и полный разбор. Глаголы окрашены по времени, под каждым разделом можно показать перевод.


Публикация на GitHub Pages:
1. Загрузите эту папку в новый репозиторий.
2. Откройте **Settings → Pages**, выберите ветку `main` и папку `/ (root)`.
3. Через минуту сайт будет доступен по адресу `https://<имя>.github.io/<репозиторий>/`.

Чтобы исправить русское значение слова, отредактируйте `tools/glosses_ru.tsv` и выполните:
`python3 tools/export_site.py tools/apology.db tools/glosses_ru.tsv tools/eng_fowler_apology.json tools/rus_solovyov_apology.json data/apology.json`

## Noun declensions

`data/nouns.json` gives every noun its declension, gender and a full paradigm. It is built by `tools/noun_attest.py` (attested forms from GLAUx Attic prose: Xenophon, Plato, Thucydides, Lysias, Demosthenes, Isocrates) and `tools/noun_build.py` / `tools/noun_gen.py` (rule-based generation with accent placement). Attested forms take priority. Cells that are not attested are generated and shown in grey as reconstructed.

## Syntactic constructions

`tools/constructions.py treebank.xml data/<text>.json [book]` detects constructions in the dependency trees (Gorman/GLAUx) and writes `C` into the site data file. Run it after `export_site.py`, since the export overwrites the data file. Detected: accusative/nominative + infinitive, genitive/accusative absolute, supplementary participles (τυγχάνω, λανθάνω, φθάνω, διατελέω), participles after verbs of perception, future participle of purpose, articular infinitive, πρίν/ὥστε + infinitive, ὥστε + indicative, potential optative, contrary-to-fact, ἄν with infinitive/participle, oblique, iterative and final optatives, εἰ + optative, wishes with εἴθε. The rules were checked by sampling: for every construction, random detections were judged by hand against Smyth/Goodwin in three rounds, and the rules tightened after each round (τυγχάνω + genitive = 'obtain', genitive governed by ἀκούω etc. or by a preposition, same-subject verbs without an accusative subject, unreal conditions only with εἰ + past indicative, final ὡς only with μή/ἄν, iterative optative only after a past indicative outside indirect speech, …). In sentences that GLAUx parsed automatically, accusative + infinitive is accepted only under a known verb of saying, thinking, wishing or ordering or an impersonal. Measured precision in the last round: 85–100 % depending on the construction. The **Syntax** button in the reader (`S.syn`) underlines these constructions in the running text (blue: infinitive, green: participle, orange: moods and clauses; the head word is shaded) and the word card links each construction to its handout.

`tools/mark_fixes.py` (after `apply_glosses.py` and `roles.py`) applies the corrections of these marks made by reading, `tools/mark_fixes.tsv` (add or drop a mark of one word, with the reason; `--check` in `test_cards.py`). `add` never replaces: a drop line for the old mark goes with it; `also` puts a second mark of the same code on a word. In all hand tables a form that stands more than once in its section needs `#n` (`tools/token_select.py`); one wrong line and nothing is written.

`tools/hortative.py` (after `constructions.py`) adds the Syntax-mode mark `hort_q` for hortative questions with τί οὐ (‘why don’t you…?’ — a suggestion; the aorist indicative there is not past) from the hand-checked list `tools/hortative.tsv`, after A. A. Nijk, CQ 71 (2021) 520–537; questions about a missed past chance are not marked. Translations of these places were checked (`tools/tr_typos.tsv`).

`tools/roles.py [text …]` writes the sentence members for the reader's **Sentence members** button (`S.rl`, `rlMark` in js/app.js): `R` = one code per token (s subject, p finite verb, n predicate noun, o direct object, i indirect object, a attribute, d adverbial, S subject of an infinitive/participle, P infinitive/participle, c conjunction/preposition/particle, t article, - none), mapped from the GLAUx relation and part of speech, aligned to the tokens like `constructions.py`; `Rsrc` says whether the text's trees are manual, automatic or mixed (the legend notes automatic parsing). Rerun it after any change of the token list (`test_data.py` fails when the length of `R` differs from `W`).

## Experimental Georgian translation (Anabasis)

`tools/kat_anabasisN.json` holds an experimental Georgian translation by section, made for this site directly from the Greek. It is injected into `data/anabasis-N.json` as `tr.ka` (or pass it as the 8th argument of `export_site.py`). All seven books are done.

Georgian word meanings and Georgian grammatical labels: `tools/gloss_ka.json` holds a Georgian gloss for every lemma (verbs are given as verbal nouns, as in Georgian dictionaries); `tools/gloss_ru_fixes.json` lists Russian glosses corrected during the review (the same corrections are in `glosses_ru.tsv`). `tools/gloss_en_fixes.json` holds English glosses written for this site for words first met in the Cyropaedia (they replace the automatic LSJ extracts). `export_site.py` does not know about them, so after any re-export run `python3 tools/apply_glosses.py`: it adds the Georgian gloss as the 7th field of each lemma entry and a Georgian label as the 3rd field of each parse entry in `data/*.json`.

## Verb government
`tools/gov.tsv` lists what case or construction each verb takes, one line per construction:
`lemma|code|ru|en|ka[|form]`. Codes: g d a (gen./dat./acc.), aa (two acc.), ag ad ai di gi dg dp gp ap (combinations; i = infinitive, p = participle), i, p.
The optional last field is a special form (e.g. πείθομαι, δεῖ). Words in `_..._` are shown in italics.
Rebuild with `python3 tools/gov_build.py` → `data/gov.json` (shown in the word card under the meaning).

Code `0` = verb used without object ("без доп."); the 1460 simple lines (+ acc. / no object) were classified by hand, with prepositions and examples taken from the treebank.

## Participle meanings

`tools/ptc.tsv` (`lemma|key|ru|en|ka`, key = `pres-act`, `aor-mid`, `perf-mid`, `fut-pass`…) holds a
hand-checked meaning of each participle (lemma + tense/voice) found in the texts.
`python3 tools/ptc_build.py` writes `data/ptc.json`; the word card shows it as “как причастие / as participle / მიმღეობად”.

## Participle declensions
- `js/ptc.js` — the generator (models after Smyth §§300–310); used by the site (`PTCD`) and by the tools through
  `tools/ptc_node.js` (stdin/stdout JSON).
- `tools/verbs/ptc_att.py` — applies `tools/verbs/ptc_fix.tsv` (corrections and variants of the stored nominatives),
  derives the participles the tables lack (`tools/ptc_derive.js`), and writes per participle key into `data/verbs`:
  `<key>~` (hex mask per variant of the 36 attested cells: m, f, n × sg N G D A V, pl N G D A V, du NAV GD) and
  `<key>!` (notes). Needs the GLAUx attestation `/tmp/vb/att.json` (tools/verbs/attest.py). Report: `ptc_report.json`.
- `tools/ptc_occ.py` — the site's participle tokens per cell → `data/ptco/<n>.json` (same hash as `data/verbs`;
  fetched only when a participle table is opened); coverage report `tools/verbs/ptc_site_report.json`.
- Order after a change of texts or verbs: `python3 tools/verbs/ptc_att.py && python3 tools/ptc_occ.py`.
- Corpus attestation: `tools/verbs/att.json.gz` (GLAUx Attic prose, counted per lemma, tag and form), rebuilt with
  `python3 tools/verbs/attest.py <GLAUx xml dir>` from a clone of https://github.com/alekkeersmaekers/glaux; the tools
  use `/tmp/vb/att.json` instead if it exists. `tools/test_ptc.py` says which file it checked, or that it skipped.
- Verb tables after a change of `tools/verbs/gen.py`: build with the old and the new generator
  (`build_all.py base.json`, `build_all.py new.json`) and merge with `tools/verbs/merge.py base.json new.json --hand <data/verbs before
  the participle steps> --write`: groups changed by hand in data/verbs are kept and listed; then rerun the participle steps.
- Tests: `tools/test_ptc.py` (reference paradigms, control sequences, dictionary base, corpus coverage ≥ 99 %);
  browser checks in `tools/test_browser.py`.

## Study materials: E. Cherny, Book of Exercises in Greek Etymology
The "Study materials" tab holds Greek-only texts without translation. The first is E. Cherny's *Книга упражнений в греческой этимологии* (text of the 6th edition, 19th century, public domain): the Greek exercises of parts I and II and the Aesop fables (`data/cherny-1..3.json`). The Russian exercises, the dictionaries and the 1998 editor's preface are not included.
Pipeline (`tools/cherny/`, paths inside point to `/tmp/ch` and the GLAUx corpus in `/tmp/gt/glaux`):
`chdict_build.py` makes `data/chdict.json` from Cherny's Greek-Russian dictionary (`cdict.json`, modern spelling); the word card shows it as "Черный: …" for every text.
`extract.py` cuts the Greek out of the PDF text (`text.json` is the result) → `lex.py` builds a form→(lemma, tag) lexicon from the GLAUx corpus → `tag.py` tags every word (lexicon with bigram context, then analogy against Cherny's own Greek-Russian dictionary `dict.py`, then the hand-made `man.tsv`) → GLAUx-style XML → `rebuild.sh` (`build.py` + `export_site.py` + `apply_glosses.py`) → `addtitles.py` (exercise and fable titles). The parsing is automatic and context-free, so a few ambiguous forms may be parsed wrongly. New meanings went into `glosses_ru.tsv`, `gloss_ka.json` and `gloss_en_fixes.json`; names were transliterated by `names.py`.

### R. Kühner, A New Greek Delectus
The second study book is R. Kühner's *A New Greek Delectus* (translated by A. Allen, London 1839, public domain): the Greek "Translate into English" sentences of all 74 exercises, 1116 sentences (`data/kuehner.json`). The English sentences, vocabularies and footnotes are not included. Files are in `tools/kuehner/`.
The scan was read by Tesseract (polytonic model) combined with the Google text layer (`hyb.py`, `post.py`), then every exercise was proofread by hand against the page images; the corrections are in `corr.py` and `apply.py` writes `final.json`. Book misprints were corrected silently (e.g. πυρευθῆναι → πορευθῆναι). Tagging uses the same method as Cherny (`tag_ku.py`, hand-made forms in `man.tsv`); `rebuild.sh` builds the data file, `titles.py` holds the Russian exercise titles, `gl.tsv` the new meanings (EN/RU/KA).


### J. W. White, First Greek Book
The third study book is John Williams White's *First Greek Book* (Boston 1896, public domain): the Greek exercises and the Anabasis reading lessons of lessons 3–80, 1067 sentences (`data/white.json`; one page per lesson, numbered as in the book). English exercises, grammar, vocabularies and notes are not included. Files are in `tools/white/`.
Pages were read by Tesseract (`ext2.py` cuts the numbered exercise sections, `norm.py` fixes long-vowel marks against the lexicon), then every section was proofread by hand against the page images (`corr.py`; `apply.py` writes `final.json`). Tagging as for Kühner (`tag_wh.py`, plus `man.tsv`); `rebuild.sh` builds the data and adds the Russian lesson titles (`titles.json`); new meanings are in `gl.tsv`.

### Noun paradigms for Cherny / Kühner / White
`data/nouns.json` now also covers nouns from the newer study texts. Built with
`tools/noun_build_new.py` (headword genitive/article taken from the dictionary entry
when missing), with manual overrides in `tools/noun_manual_new.py`; existing entries are kept.

### Cherny: translation from Russian into Greek
Under each lesson of Part I the site shows the book's Russian exercise with a composer (`js/compose.js`):
type the start of a word (Latin or Greek, no accents) and pick a form from all forms known to the site (`data/forms.txt`).
Words are checked against the vocabulary of this and earlier lessons (Cherny's "Слова к части первой" + lemmas of the Greek exercises).
Greek keys (not in the book) are hand-made for all 80 lessons: `tools/cherny/ru_keys/*.txt` (`[word]` = optional word),
analysed by `tools/cherny/ru_keys_build.py` (forms of the site's texts + guessers for regular nouns/adjectives/verbs + `tools/cherny/ru_lex.tsv`) into `tools/cherny/ru_keys.json`.
Rebuild: `python3 tools/cherny/ru_extract.py; python3 tools/cherny/ru_vocab.py; python3 tools/cherny/ru_footnotes.py; python3 tools/cherny/compose_build.py; python3 tools/cherny/ru_keys_build.py; python3 tools/cherny/compose_build.py` (needs /tmp/cherny.txt).

### LSJ in the word card
`data/lsj.json` is built by `tools/lsj_build.py` from the Perseus Digital Library digitisation of Liddell–Scott–Jones, *A Greek-English Lexicon* (CC BY-SA, http://www.perseus.tufts.edu/, source repository https://github.com/PerseusDL/lexica). For every lemma on the site it keeps the English renderings that open each sense (`<tr>`), with the sense numbers and (mid.)/(pass.) marks; citations and examples are left out. The card shows it as "LSJ: …" (three lines, tap to expand). Licence of the derived file: CC BY-SA.

### Fixed expressions (idioms)
`tools/idioms.py` holds a hand-made list of fixed expressions (εἰς χεῖρας ἰέναι, εὖ πράττειν, περὶ πολλοῦ ποιεῖσθαι, ὡς + superlative, οὐ μόνον … ἀλλὰ καί, τῇ ὑστεραίᾳ …) with RU/EN/KA meanings, finds them in every text by lemma and word form within a sentence, and writes `data/idioms.json` and key `I` (`[[token indices], id]`) into each `data/<text>.json`. Run it after rebuilding any text. Clicking a word of an expression shows its meaning in the card and highlights all its words.

### Lemma corrections
`tools/lemma_fixes.tsv` (form | GLAUx lemma | correct lemma; `*` = all forms) and `tools/lemma_new.json` (head/pos/glosses for lemmas new to the site) are applied by `apply_glosses.py`. The list was made by running every word form of the site through Morpheus (Perseus, https://github.com/perseids-tools/morpheus) and reviewing the forms whose GLAUx lemma Morpheus does not know for that form.

### Commentary: Goodwin & White
English notes from W. W. Goodwin and J. W. White, *The First Four Books of Xenophon's Anabasis*, revised edition (Ginn, 1894; public domain), from the archive.org scan `firstfourbooksof0000unse`. `tools/gw/split.py` cuts the OCR text into chapters and sections (`tools/gw/raw/`); the notes are then cleaned by hand into `tools/gw/notes/<book>.<chapter>.json` (Greek corrected against the text, references to the authors' grammars, introduction and dictionary removed, study questions dropped) and merged by `tools/gw/build.py` into `data/notes/anabasis-<book>.json`. Shown under each section as a "Notes" button.

### Commentary: Boise (Books V–VII)
Goodwin & White stop at Book IV. For Books V–VII the notes come from J. R. Boise, *Xenophon's Anabasis, with explanatory notes* (Appleton, 1860; public domain), archive.org scan `xenophonsanab00xeno`. `tools/boise/split.py` cuts the OCR text into `tools/boise/raw/`; `tools/boise/raw.py B C` prints a chapter with grammar references stripped; cleaned notes live in `tools/boise/notes/<book>.<chapter>.json` (each chapter opens with Boise's summary) and are merged by the same `tools/gw/build.py`. The source line under the Notes button switches by book.


### Token-level corrections
`tools/token_fixes.tsv` fixes the lemma or parse of single words the tagger got wrong (e.g. Kühner's -ῃ forms that are 2nd sg. middle/passive indicative, ἐχρίοντο from χρίω). `apply_glosses.py` also makes an ambiguous article (τῶν, τοῦ, τῷ, τοῖς) take the gender of the noun right after it when no other noun of the article's gender follows, and applies text-specific glosses from `tools/gloss_by_text.json` (Κῦρος = Cyrus the Great in the Cyropaedia).

## Syntax handouts

`data/handouts/<id>.json` (index: `data/handouts/index.json`), shown at `#syntax` in the study shelf: 47 handouts (the 46 reviewed ones plus τί οὐ + aorist/present, hortative questions, Dec 16), 20 real examples each (940 examples, 12,583 Greek words). Each handout has a short theory in English, Russian and Georgian with a "See also" block of references, a diagram for the hardest constructions (acc./nom. with infinitive, genitive/accusative absolute, relative attraction; `tools/handouts_schemas.py`), and examples from Xenophon, Plato, Lysias, Thucydides, Demosthenes, Isocrates and Herodotus taken verbatim from the GLAUx treebank (`tools/handouts_gx.py` searches it), with analysis, literal and literary translations. Works of disputed authorship are cited in brackets ([Isoc.] 1, [Dem.] 7, 17, 50, 60, [Lys.] 6, 20).

- Sources: `tools/handouts_src/<id>.json`. Build: `python3 tools/handouts_build.py tools/handouts_src && python3 tools/handouts_tokens.py && python3 tools/test_handouts.py`.
- `handouts_build.py` writes the index (category, search keywords), links mentions of other handouts and adds the "Related handouts" list, deep-links examples from site texts to their section (`#anabasis-6-6-1`, `#apology-21-b`), and inserts the diagrams.
- `handouts_tokens.py` gives every Greek word a word card: words from site texts use the site's own tokens, the rest are aligned with GLAUx. Manual corrections: `tools/handouts_token_fixes.tsv` (`id|example|word[#occurrence]|lemma|parse`, a later line wins); glosses for lemmas missing from the site lexicon: `tools/handouts_glosses.json`; handout-specific gloss corrections: `tools/handouts_gloss_overrides.json`.
- Every word has a sentence-member role (`r`: subject, predicate, predicate noun, direct/indirect object, attribute, adverbial, subject and verbal core of an infinitive/participle construction, function words, article), shown as colours that can be switched off; the roles were assigned from the GLAUx dependency relations and checked by hand (`tools/handouts_roles.md`).
- An example can name other handouts it also illustrates (`also`).
- Review (Dec 2026): every handout was checked end to end — quotations and references against GLAUx and the site texts, morphology and syntax in context, translations in all three languages, theory and every cited section against Smyth, Goodwin (*Greek Grammar*, *Moods and Tenses*), Kühner–Gerth, the *Cambridge Grammar of Classical Greek*, Yanzina, Stehle and *Начальный курс*. Reports per handout: `tools/handouts_review/`. `tools/test_handouts.py` checks completeness of the three languages, card indices and forms, roles, internal links and anchors, and JSON integrity.
- The site works offline (`sw.js`): the handouts are cached at once, texts and dictionaries after their first opening.

## Provenance, alternatives, external checks (Dec 2026)
- `tools/provenance.py` (after `apply_glosses.py`): `S` = source of each card (a Perseus AGDT, p Pedalion, g Gorman, x GLAUx automatic, e the site's own tagging of the study texts; upper case = the card differs from the source in lemma, homonym, part of speech, morphology, voice or degree — `diff_kind`; labelling conventions in `POS_SAME` do not count). Anabasis I and III are compared with Gorman's original trees. `Q` = review status, only from procedures actually carried out: m hand-annotated treebank sentence, i the token's own fix in `tools/token_fixes.tsv` or a whole-text review recorded in `tools/review_log.tsv`, h `tools/review_human.tsv`, a automatic (also cards changed only by site-wide rules), d disputed. `AC` = readings in context from `tools/alt_context.tsv` (en, ru, ka).
- `tools/alt_forms.py` (after `provenance.py`): other analyses of the same form (`AF`, `AP`, `PG`) from checked cards of all texts and the site's own tables; no outside tool output. The card folds them under the parse: in context · same paradigm · other words · breathing only.
- Verb tables: `tools/verbs/test_gen.py` (generator cases) and `tools/verbs/hand_groups.tsv` (hand groups for decided errors; `apply_hand.py` after every build/merge, `--check` in check.sh). `tools/eval/verbs_vs_lemming.py` sorts every difference from Lemming (decisions in `verbs_decisions.tsv`) and fails if known errors remain (`verbs_baseline.json`, now 0); without the Lemming database it reports SKIPPED. Licences: DATA_SOURCES.md.

### Pronoun tables
`tools/pronouns.py` → `data/prons.json`: hand-written Attic paradigms of 29 pronouns (αὐτός, οὗτος, ἐκεῖνος, ὅδε, ὅς, ὅστις, τίς, τις, reflexives, ἀλλήλων, ἐγώ, σύ, οἷος, ὅσος, πότερος…), same format as `adjs.json` plus a kind flag (0 three genders, 1 m./f. + n., 2 no gender); a cell is grey when the form does not occur in the site's texts. Shown on the word card and in the lexicon for any lemma whose part of speech is a pronoun, without articles. Kept apart from `adjs.json` so that `alt_forms.py` does not read them as adjective parses. Rerun after adding texts.

### Illuminated margins
`js/margins.js` (the "living margins" v2 package, adapted), `css/margins.css`, `img/margins/` (vine-left, vine-right, bird, wing; transparent PNG). `placeMargins()` in `js/app.js` mounts it on the reading column `#text`: both vines get the same tile height, are repeated (alternately mirrored, 1.4 % overlap) down the whole text and fade out at its end, so they scroll with the Greek; an upright bird sits on every other tile and flutters its separate wing while the mouse is over it. The rails sit only in the free side margins (hidden when a margin is too narrow: about 1100 px and below, phones), take no space and catch no clicks except the birds themselves. `margins.js` puts its overlay back when `renderText()` rewrites `#text`; a new reading page gets a fresh instance (the old one is destroyed). Reader settings (⚙): "Ornament in the margins" (`S.ornOff`) and "Moving birds" (`S.ornStill`); `prefers-reduced-motion` stops all movement; dark theme lowers the opacity. Images load only when shown and are kept offline by the service worker once loaded. Layout test: the package's `test-layout.cjs` (geometry of `layoutMetrics`).

### Phrases for the lessons of E. V. Yanzina's textbook
`data/yanzina.json` (study text `yanzina`, one page per lesson, phrase numbers as in the book). E. V. Yanzina's *Учебник древнегреческого языка*, Part II (Moscow University), is used **only as an index**: for each lesson the phrases from ancient authors and their references. The Greek is taken from open editions — GLAUx files (Perseus / First1K, CC BY-SA; fetched to `/tmp/yz/gx`) and First1K Alciphron (Schepers 1905); proverbs also from Leutsch–Schneidewin, *Corpus paroemiographorum Graecorum* II (1851, scan in the owner's library) — not from the book. Checked there without success so far: Meineke FCG II.1 (the volume at hand is Old Comedy, not the monostichs of vol. IV) and Nauck TGF (OCR of the scan unusable for search). Where the book shortened or rewrote a sentence ("ср."), the original wording is given and the source line says so; rewritten phrases whose original could not be checked are left out; phrases found only in the book (Menander's *Sententiae* in Jäkel's numbering, Aesopic and other proverbs, Euripides fr. 1173, Pittacus 5.8) are kept but marked ⚠ "не сверено". Source of truth: `tools/yanzina/phrases.json` ([no., Greek, reference, checked, note] per lesson). Tagging: `tag_yz.py` (the White tagger) + hand corrections `man.tsv`, all cards read by an AI reviewer (`review_log.tsv`); `mkxml.py` → `build.py` → `export_site.py` → `apply_glosses.py` → `finish.py` (lesson titles and key `SRC`, the source line shown under every phrase). Rebuild: `bash tools/yanzina/rebuild.sh`, then the usual lexicon/roles/provenance/alt_forms/idioms/participle scripts. Lessons done: 2–10 (from lesson 6 the check also used the Eulogikon corpus of public-domain texts).

## Conjugation of λύω (#luo)

Study page built from data/paradigm_luo.json (written by hand, standard Attic paradigm as in the grammars (Smyth, Greek Grammar)), rendered by paradigm() in js/app.js. Layout follows the user's handwritten paradigm sheet: tenses as column groups (present, future, aorist, perfect, future perfect), inside each the voices in the order active, middle, passive; moods as rows; secondary indicative row holds imperfect, aorist and pluperfect. Periphrastic forms are grey italic.

## Stage journal and publication gate (Dec 21, 2026)

`tools/stages.py` keeps, for each text, a journal of the preparation stages A01–A12 (`tools/stages/registry.json`; journals in `tools/stages/journal/`, evidence in `tools/stages/evidence/`; external sources and their pinned versions in `tools/stages/sources.json`) and `tools/publish.sh` refuses to push when it fails.
- A reviewed stage is PASS only after `stages.py exec` has run the stage's programs over the whole text (receipt with program hash, command, source hashes, exit code, report hash, checked/expected counts) and every reported difference has one decision bound to the present state of its passage (`decide`, `record`). `fixed` must name an existing line of a correction file. Automatic stages take their status from exit codes.
- A stage goes stale when the part of the data it describes changes (fingerprints per section: greek, sections, tr, cards, lemmas, prov), when its programs or its definition change, when this text's lines in its rule files change, or when a pinned external source changes. Nothing else touches it. This holds for changed legacy texts too: the review of their changes is bound to the programs and rules it was made with (until Dec 21 they were exempt).
- Texts on the site before this date are `legacy` (`tools/stages/works.tsv`): no stage is credited to them, but their content is compared with the cutoff commit, and every later change needs the stages that cover it, for the changed sections only.
- "Checked by a person" needs that person's line in `tools/stages/human_signoff.tsv` with the version code of `stages.py token`.
- `tools/publish.sh`: version bump, commit and rebase first; then check.sh and the gate on exactly the commit that is pushed; repeated if the remote moves or a file changes meanwhile.
- Since Dec 23, 2026 (audit of the gate): a decision holds only for the passage AND the report it was made about (6th column of `decisions.tsv`, added to older ones at the next `exec`); imported modules of the programs count like the programs; sources are hashed whole (`tools/safe_store.py`, remembered under path, size, dates, inode; `stages.py rehash` reads them again at every publication); pins made with the old partial hash keep their name and say so (`versions` in `sources.json`); `tools/check.sh` writes a report that the gate compares with the required tests, the files that exist (`test_*.py`) and the commit. Journal, decisions, sources and the Lemming cache are written under a lock and replaced in one step.
- Added later on Dec 21: stages A10 (syntax marks, sentence members, preposition marks, idioms, other analyses), A11 (government, paradigms) and A12 (`tools/detect_grammar.py`: suspects for the mood after ἐάν/ὅταν/ἐπειδάν, imperfect = aorist forms, vocative, case against sentence member, neuter plural subject; it never corrects). Works in several files are handled file by file in every stage. In legacy mode the comparison programs run too; `record` refuses reports that are missing, changed or from another run. Readings seen on page images are logged in `tools/stages/print_checks.tsv`.
- `tools/alt_forms.py` chose between two labels of one analysis by the order of a Python set, so every rebuild changed `AF`/`AP` in most texts at random; the order is fixed now (`tools/test_alt_forms.py`: 8 hash seeds). `tools/roles.py` applies hand corrections from `tools/role_fixes.tsv`. Single tool fixes are guarded by `tools/test_fixes.py`.
- The Crito is the first `managed` text: A01–A12 PASS, every check recorded as AI. Direct `git push` to `main` is not stopped by the gate (GitHub Pages serves the branch as it is); a server-side check is described in `tools/stages/github-actions-gate.yml.example` and is not active.
- Tests: `tools/test_stages.py` (in check.sh; made-up text in a temporary repository). The defects of the first version are reproduced by `tools/stages/repro_fbbd1b6.py`. Known error classes, their detectors and limits: `tools/stages/error_classes.tsv`. Working instructions: `.claude/skills/anagnosis-publication/`.
- For the stage journal three tools now report how much they compared (`mtp_corpus_compare.py`: `_checked` in summary.json; `mtp_critical_signs.py`: `CHECKED` lines, and brackets already shown in our text are ignored on a re-run; `speaker_check.py`: sections × translations, Crito added to the speaker table); `lemming_six.py`/`lemming_six_flag.py` take other texts through `LEMSIX_TEXTS`. `apply_glosses.py` skips every JSON in data/ that is not a text (it crashed half-way on `data/paradigm_luo.json`, leaving cards half-processed).
