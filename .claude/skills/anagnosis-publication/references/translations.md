# A05 — translations and speakers
Procedure: DEVELOPMENT.md, Plato paragraphs under "Folders" (extract_plato_tr.py, add_tr.py, speaker_check.py, tr_check.py).
- Historical translations (Fowler, Lamb, Karpov, Solovyov…): the words are never changed. Only the cut between sections moves, always logged in `tools/tr_section_moves.tsv`; approximate cuts made with AI are marked as approximate there.
- Items = output rows of `tools/speaker_check.py WORK --shift` and `--bounds`, plus sections the source has no mark for.
- `python3 tools/tr_check.py`: no missing section, no key outside the Greek, text sequence unchanged. After a deliberate, logged change (`tools/tr_typos.tsv`, a new translation): `tr_check.py --update` and commit the fingerprint with the change.
- Import rubbish (markup, CSS, footnote numbers) is removed in the extractor, not by hand in the data.
- The site's own experimental translations (ru2, ka) are checked against the Greek separately, in parts with a shared glossary (`tools/plato_tr_notes/`), and labelled experimental.
