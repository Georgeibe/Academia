# A01 — import and alignment
Procedure and exact commands: DEVELOPMENT.md → "Folders" (per-author command lines) and "Adding a text".
- Plato: Greek from the MTP corpus (kept outside the repository, `private/`), cards from GLAUx, aligned word by word.
  Other authors: GLAUx text and cards (profile `prose`); study texts: the site's own tagging (profile `study`).
- Items of the stage = every place where the two token streams do not align one to one (split/joined words, elision,
  crasis, speaker labels glued to words, missing or extra words). Save the alignment report as
  `tools/stages/evidence/WORK/A01.items.tsv` (first column a stable id such as `17.3:ἐστιν#2`). No mismatch: the file
  with its header line only.
- Proof of "no word lost": A04 (`stages.py run WORK A04`) and `tools/test_data.py`.
- New text in `js/app.js` TEXTS and in `tools/stages/works.tsv` as `managed`; sources and licence in DATA_SOURCES.md.
