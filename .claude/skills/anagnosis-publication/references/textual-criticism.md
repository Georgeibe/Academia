# A02–A04 — text, critical signs, pagination
Procedure: DEVELOPMENT.md → "Adding a text" §5, "Modern Translation Project corpus", and the Plato paragraphs under "Folders"; rules: EDITORIAL.md §4.
## A02
1. `python3 tools/eval/mtp_corpus_compare.py plato-greek.json OUT WORK` → `OUT/diffs.tsv`; `python3 tools/burnet_compare.py WORK XML OUT`.
2. Items = every row that is a real difference (classes counted only, such as capitalised speech openings, are listed by the tool and need no row). Copy id + class to `A02.items.tsv`.
3. Each item is read on the scan of Burnet's page: letters, accents, breathings, iota subscript, elision, crasis, word division, omissions, duplicates. Scans are opened only for these places; printed pages are not OCR'd wholesale.
4. Verdicts: `fixed` → line in `tools/text_corrections.tsv` (reference = `text|section|original`); `accepted` → why our reading stands (e.g. "print has it, p. 239a l. 4"); no scan or doubtful reading → `unresolved`.
5. After a changed form: its lemma, parse, meaning, syntax marks and provenance are checked again (`token_fixes.tsv`), then `apply_glosses.py`, `provenance.py`, `alt_forms.py`.
Impossible accents printed by Burnet stay as printed and are listed in DEVELOPMENT.md.
## A03
`python3 tools/eval/mtp_critical_signs.py plato-greek.json` → `tools/critical_signs.tsv`. Items = the rows of this text. Check pairs, position, that the words are unchanged; deleted words absent from our text stay absent; cruxes are recorded only.
## A04
`python3 tools/stages.py run WORK A04`: pages in order and without gaps, sections in order, no duplicates, no empty section, words continuous. A missing letter section is not an error by itself. Merged sections are split with `tools/stephanus_split.py` at the word where Perseus starts the second. Documented exceptions: `section_order_allowed` in `tools/stages/registry.json`.
