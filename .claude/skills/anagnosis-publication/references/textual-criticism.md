# A02–A04 — text, critical signs, pagination
Procedure: DEVELOPMENT.md → "Adding a text" §5, "Modern Translation Project corpus", and the Plato paragraphs under "Folders"; rules: EDITORIAL.md §4.
## A02
1. `python3 tools/stages.py exec WORK A02` runs `mtp_corpus_compare.py` (source `mtp`) and `burnet_compare.py` (source `perseus_grc`; add the work's file to `sources.json`).
2. Items = every row that is a real difference (the class `case` — capitalised speech openings — is counted by the tool and is no item). The title of the dialogue in the Perseus file is reported as a word missing on the site: `accepted`.
3. Each item is read on the scan of Burnet's page: letters, accents, breathings, iota subscript, elision, crasis, word division, omissions, duplicates. Scans are opened only for these places; printed pages are not OCR'd wholesale.
4. Verdicts: `fixed` → line in `tools/text_corrections.tsv` (reference = `text|section|original`); `accepted` → why our reading stands (e.g. "print has it, p. 239a l. 4"); no scan or doubtful reading → `unresolved`.
5. After a changed form: its lemma, parse, meaning, syntax marks and provenance are checked again (`token_fixes.tsv`), then `apply_glosses.py`, `provenance.py`, `alt_forms.py`.
Impossible accents printed by Burnet stay as printed and are listed in DEVELOPMENT.md.
### Xenophon (profile `prose`)
The Perseus text shares its typing with GLAUx and the site: agreement with it proves nothing about the print. `exec WORK A02 --full [--book N]` therefore runs
`burnet_compare.py` (Perseus: import errors, bracketed words, section boundaries) and `print_compare.py` (OCR of the printed page, source `print_scans`; get it with
`print_compare.py fetch TEXT DIR`). Then look at the pages, not at the OCR: `print_compare.py sheet TEXT SCANS REPORT_PREFIX PNG_PREFIX [KINDS [CHAPTERS]]` cuts every
reported place out of the scan, 24 on a sheet; `show TEXT 1.4 SCANS OUT.png` gives a whole section. Of a divided word the strip shows only the part the OCR read
best: use `show`. `reread` makes a second reading of a scan with Tesseract's Ancient Greek model (needed for the readings `ID@grc` named in `sources.json`). "accents" are mostly the OCR's (ἦν read ἣν, iota subscript lost), but each is looked at. `join` = no scan has the two words side by side: a word lost between them, or their order. Punctuation has its own program (`punct`); an OCR difference is never corrected without the page. Marchant's [ ] and ⟨ ⟩: EDITORIAL.md §12a.
Whether a difference is an error of the site: skill `anagnosis-prose-collation` (editions, variants, shared typing).
## A03
`python3 tools/stages.py exec WORK A03` runs `mtp_critical_signs.py` (it keeps the lines of texts already in `tools/critical_signs.tsv`; for a true re-run remove this text's lines first). Items = the rows of this text. Check pairs, position, that the words are unchanged; every word Burnet brackets must be in the text in [ ] with a card of its own, every word he adds in ⟨ ⟩ at the right one of several identical places (EDITORIAL.md §12): look at each on the page image. For a managed text a line "not in our text" is an error (`test_decisions.py`). Cruxes are recorded only.
## A04
`python3 tools/stages.py run WORK A04`: pages in order and without gaps, sections in order, no duplicates, no empty section, words continuous. A missing letter section is not an error by itself. Merged sections are split with `tools/stephanus_split.py` at the word where Perseus starts the second. Documented exceptions: `section_order_allowed` in `tools/stages/registry.json`.
### Study texts (profile `study`: Cherny, Kühner, Rouse, White, Yanzina)
Their Greek is our own transcription of a printed book and is in neither GLAUx nor Perseus. A01 compares the words with the base transcription (the text at the legacy cutoff), exactly, accents and ι subscript included; A02 lists every changed word with its proof.
A change of the Greek needs two lines, both about this very word (`study_evidence` in `tools/stages.py`; the gate refuses a change that lacks either, `chk_study_print`):
1. `tools/text_corrections.tsv` (original, corrected, kind, edition, reason). The original stands word for word in the base transcription at this place, the corrected in the text now; the phrase occurs once in the section and changes nothing else.
2. `tools/stages/study_prints.tsv`: section, which occurrence of the old reading, old and new reading as whole words, the edition declared for the text (`tools/stages/study_editions.json`), one of its scans, page, leaf, `image` or `ocr`, the words read on the page (a run of the text at this place: the reading with a neighbour at least), who looked, date. The gate makes this check for every study text at each publication, whatever part of it changed. Only `image` proves; an `ocr` line is kept as a hint.
Whole words are compared exactly, never parts of words. A word put in or left out is named with the word before it. Without the page the place stays BLOCKED: nothing is corrected by guess, by another edition or by an OCR text.
