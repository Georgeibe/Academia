# A05 — translations and speakers
Six questions, six different answers. Never report one for another ("no differences" of a program is not "read").

| question | how | what it proves |
|---|---|---|
| 1 complete? | `tr_check.py` (every section filled, no key outside the Greek) | program, all texts |
| 2 the translator's words, order, punctuation kept? | `tr_check.py` (fingerprint, rubbish of the import, a passage taken in twice), `tr_moves.py REF` (sha256 before and after; changed words only by `tr_typos.tsv`) | program, all texts. A NEW text: compare it once word by word with the page it came from, damaged places on the page image of the edition |
| 3 right speaker? | `speaker_check.py` | program; nothing for a narrated text |
| 4 cut at the right speech? | `speaker_align.py` | program; nothing for a narrated text, nothing about cuts inside a speech |
| 5 cut at the right word? | `tr_align.py --greek` lists suspects (with `--dialogue` for Plato, except the narrated dialogues); then **every cut is read**; proof: `tr_read.py`, scope `cut`; ledger line, built-in `cuts_read` | only the reading. The program had seen 40 % (`--dialogue`) to 65 % of the cuts that reading moved. **Nothing about the sense** |
| 6 does the section say what the Greek section says? | every section read beside the Greek: `tr_read.py`, scope `sense` | only the reading; by an AI = `ai`, by a person only over his own line |

**Reading the cuts (question 5, not 6; the only way for narrated texts: Apology, Charmides, Parmenides, most of Phaedo, Protagoras, Symposium).**
1. `tr_align.py --sheet WORK LANG > sheet.txt` for the historical translations (en, ru). ru2 and ka are written section by section.
2. Read every item: with which word of the translation does what follows ‖ begin? By the sense, never by counting words. Free word order: the place that leaves the fewest content words on the wrong side; among equals the clause border. Names of speakers go with their speech. One or two function words: KEEP. A cut stands between words, never inside a word joined by a dash.
3. With agents: one agent per text and language (about 200 items), a few places of known answer mixed in; a second agent then gets every proposed move with the old and the new place in random order, not knowing which is which. Where they differ, and where the word order is crossed, the main AI decides.
4. `tr_align.py --move decisions.tsv`, then `tr_moves.py REF`, `tr_check.py`, `speaker_align.py`; look at sections much shorter or longer than usual: a neighbouring cut may be wrong too (Phdr. 236c–d).
5. `tr_read.py record TEXT LANG LINES --by agent --scope cut` for every cut read. One line per language in `checks.tsv`: `WORK|section cuts en|agents-full|N|N|date|who`. The gate asks for it (built-in `cuts_read`) for every managed text; for a legacy text it asks for a decision on each changed section.

Procedure: DEVELOPMENT.md, Plato paragraphs under "Folders" (extract_plato_tr.py, add_tr.py, speaker_check.py, tr_check.py).
- Historical translations (Fowler, Lamb, Karpov, Solovyov…): the words are never changed. Only the cut between sections moves, always logged in `tools/tr_section_moves.tsv`; approximate cuts made with AI are marked as approximate there.
- `python3 tools/stages.py exec WORK A05` (after A02: it uses Burnet's speaker labels written there). Items = every section and translation whose speaker sequence differs from Burnet's. The speakers of the dialogue must be in the `ABBR` table of `tools/speaker_check.py` (names as the translations print them), otherwise every section is reported. Real shifts are repaired with `speaker_check.py --shift` / `--fixbounds` and logged.
- Xenophon (profile `prose`): no speaker names, so A05 runs `tr_align.py --greek`: do the words on both sides of every cut belong to the Greek section they stand in? It reports a displaced clause, not a misplaced conjunction; a whole short sentence on the wrong side can be missed: in an old translation read every cut once. Read each report beside the Greek; a real shift is moved and logged as below.
- `python3 tools/tr_check.py`: no missing section, no key outside the Greek, text sequence unchanged. After a deliberate, logged change (`tools/tr_typos.tsv`, a new translation): `tr_check.py --update` and commit the fingerprint with the change.
- Import rubbish (markup, CSS, footnote numbers) is removed in the extractor, not by hand in the data.
- The site's own experimental translations (ru2, ka) are checked against the Greek separately, in parts with a shared glossary (`tools/plato_tr_notes/`), and labelled experimental.
- A narrated dialogue without speaker names (Parmenides) gives `speaker_check.py` nothing to compare: "0 differences" is no proof that the cuts are right. Run `python3 tools/tr_align.py WORK` (old Russian against ru2, word by word), read every proposed cut, apply and log. Perseus may have put the narrator's name (`Ceph.`) into the English text: it is markup, not the translator's words.
- `python3 tools/speaker_check.py` stops with "NOT COVERED" when a speaker of Burnet's or his name in a translation is not in its table: complete the table, never read that as "no differences". It compares names per section and does not see a cut in the middle of a neighbouring speech: `python3 tools/speaker_align.py WORK SPEAKERS.json` aligns the speeches and does (diagnosis of 2026-12-22 for all of Plato: `tools/stages/diag_2026-12-22_plato_cuts.tsv`).
- `python3 tools/tr_moves.py REF`: the whole translation before and after is the same text (sha256) and every moved cut has its line in `tools/tr_section_moves.tsv`; a changed word needs its line in `tools/tr_typos.tsv`. `semdiff.py --strict` runs it at every publication.
- **How question 6 is answered** (way of reading, form of the answer, second reader, sample): skill `anagnosis-translation-review`; `tr_read.py pack` / `take`.
- **Reading (owner's rule, Dec 22, 2026).** At the first full check of a work every translation is read whole beside the Greek, section by section, for its sense; programs do not replace
  it. `tools/tr_read.py todo TEXT LANG` gives the sections still to read, `record` takes one line per section (ok / error + note), `status WORK` shows what is left. Later only the
  sections that changed, and their neighbours where a Greek sentence runs over the border, ask to be read again. In force for Plato, Xenophon and other prose (`tr_read` in `registry.json`). The works on the site before the rule are named in `registry.json`, `sense_reading`: their A05 is PARTIAL until
  the reading is complete, also when only their changes were reviewed; that does not stop a publication. What does stop it (`tr_read.py changes`,
  in the gate for every work): an error left open; proof whose text has changed; a new translation or work not read; words changed since the published state (`published_at`) in a section nobody
  read for its sense; a cut moved and not read (scope `cut`: moving words between sections is no change of words, `tr_moves.py` proves that). `tr_read.py coverage`: what is left. Earlier proof: `tr_read.py import`.
  First compare the translation in the data with its source file (`tools/rus*_*.json`, `kat_*.json`, `eng_*.json`): a difference no log explains is an error of the data.
