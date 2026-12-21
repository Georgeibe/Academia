# A05 — translations and speakers
Procedure: DEVELOPMENT.md, Plato paragraphs under "Folders" (extract_plato_tr.py, add_tr.py, speaker_check.py, tr_check.py).
- Historical translations (Fowler, Lamb, Karpov, Solovyov…): the words are never changed. Only the cut between sections moves, always logged in `tools/tr_section_moves.tsv`; approximate cuts made with AI are marked as approximate there.
- `python3 tools/stages.py exec WORK A05` (after A02: it uses Burnet's speaker labels written there). Items = every section and translation whose speaker sequence differs from Burnet's. The speakers of the dialogue must be in the `ABBR` table of `tools/speaker_check.py` (names as the translations print them), otherwise every section is reported. Real shifts are repaired with `speaker_check.py --shift` / `--fixbounds` and logged.
- `python3 tools/tr_check.py`: no missing section, no key outside the Greek, text sequence unchanged. After a deliberate, logged change (`tools/tr_typos.tsv`, a new translation): `tr_check.py --update` and commit the fingerprint with the change.
- Import rubbish (markup, CSS, footnote numbers) is removed in the extractor, not by hand in the data.
- The site's own experimental translations (ru2, ka) are checked against the Greek separately, in parts with a shared glossary (`tools/plato_tr_notes/`), and labelled experimental.
