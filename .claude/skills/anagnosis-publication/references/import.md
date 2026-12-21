# A01 — import and alignment
Procedure and exact commands: DEVELOPMENT.md → "Folders" (per-author command lines) and "Adding a text".
- Plato: Greek from the MTP corpus (kept outside the repository, `private/`), cards from GLAUx, aligned word by word.
  Other authors: GLAUx text and cards (profile `prose`); study texts: the site's own tagging (profile `study`).
- `python3 tools/stages.py exec WORK A01` aligns the site's tokens with the GLAUx tokens of the work (file named in
  `tools/stages/sources.json` → `glaux.files`) and lists every place where they do not align one to one. GLAUx's
  artificial nodes for elided words are not words. Expected and acceptable: a crasis the site keeps as one token
  (its card says "crasis of …") — check the card of each, then `accepted`. Anything else is a lost, added or shifted word.
  Works in several files (Anabasis …) have no alignment adapter yet: the stage is BLOCKED for them.
- Proof of "no word lost": A04 (`stages.py run WORK A04`) and `tools/test_data.py`.
- New text in `js/app.js` TEXTS and in `tools/stages/works.tsv` as `managed`; sources and licence in DATA_SOURCES.md.
