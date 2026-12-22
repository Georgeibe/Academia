# A01 — import and alignment
Procedure and exact commands: DEVELOPMENT.md → "Folders" (per-author command lines) and "Adding a text".
- Plato: the Greek TEXT is the MTP text (kept outside the repository), the tokens and first cards are GLAUx's. The step that
  puts one under the other is `python3 tools/mtp_base.py MTP_JSON data/WORK.json [--dashes SECTION:WORD]`, right after
  `export_site.py` and before `constructions.py`. Comparing the finished GLAUx text with the MTP text is not a substitute.
  LOST lines = a word of GLAUx the MTP text does not have: stop and look at the page. Every NEW token (Burnet's [ ] words)
  needs its own line in `token_fixes.tsv` (lemma + full parse); the page image of each goes to `print_checks.tsv`.
  Other authors: GLAUx text and cards (profile `prose`); study texts: the site's own tagging (profile `study`).
- First line of an import: `WORK|mtp|new rule|…` in `tools/stages/text_base.tsv`. Last step of every build:
  `python3 tools/base_check.py WORK` (character by character against MTP, and the receipt) and
  `python3 tools/semdiff.py main --work WORK --strict` (nothing else on the site changed).
- `python3 tools/stages.py exec WORK A01` aligns the site's tokens with the GLAUx tokens of the work (file named in
  `tools/stages/sources.json` → `glaux.files`) and lists every place where they do not align one to one. GLAUx's
  artificial nodes for elided words are not words. Expected and acceptable: a crasis the site keeps as one token
  (its card says "crasis of …") — check the card of each, then `accepted`. Anything else is a lost, added or shifted word.
  Works in several files (Anabasis …) have no alignment adapter yet: the stage is BLOCKED for them.
- Proof of "no word lost": A04 (`stages.py run WORK A04`) and `tools/test_data.py`.
- New text in `js/app.js` TEXTS and in `tools/stages/works.tsv` as `managed`; sources and licence in DATA_SOURCES.md.
