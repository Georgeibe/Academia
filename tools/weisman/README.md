# Weisman, Greek-Russian dictionary (1899) → data/weisman.json

Source: A. D. Weisman, *Греческо-русский словарь*, 5th ed., St Petersburg 1899 (public domain), scan of the reprint.
The scan has no text layer; it was recognised page by page with Tesseract 5 (`grc+rus` and `rus` models, 300 dpi).

Pipeline (scripts in this folder, run in this order; paths point to /tmp work folders):
1. `gset.py` – set of known Greek word forms (site lemmas and forms, LSJ, Cherny) used to tell real Greek from misread Russian.
2. OCR: every page twice, `tesseract -l grc+rus --psm 1 tsv` and `-l rus`; `merge.py` replaces words the Greek model
   misread as Greek with the Russian reading at the same position.
3. `parse.py` – splits columns into entries (hanging indent), joins hyphenated lines, modernises the spelling
   (ъ, ѣ, і, -аго) and fixes OCR errors with Hunspell (only one-letter corrections; names are never changed).
4. `build.py` – matches headwords to the site's lemmas (exactly, with OCR variants, or by edit distance between the
   two nearest matched neighbours in alphabetical order) and writes data/weisman.json.

The text is machine-recognised: misprints remain and are flagged as such on the site.
5. `apply_fixes.py` – hand corrections checked against the scan (`fixes.json`), applied to data/weisman.json.
6. `autofix.py data/weisman.json data/weisman.json` (before apply_fixes.py) – old-orthography misreadings (ѣ read as ф/Б/В/Ъ/ё, final ъ read as ь, Latin look-alikes); a word is changed only when the result is in the Hunspell dictionary.
7. Entries the OCR could not supply (about 3,000 site lemmas) were added to `fixes.json` from the typed text of the same dictionary in the BHTA Dictionary app's `weissman.db` (spelling modernised the same way).

## Krause, Homeric dictionary → data/krause.json
Pre-1918 Russian dictionary to Homer (public domain), typed text from the BHTA Dictionary app's `krause.db`; matched to site lemmas by exact headword (or same letters and case), tags stripped, spelling modernised as above. Shown in word cards and the lexicon below Weisman.
Illustrations referenced in Krause entries (`<img>Krause_N</img>`) are kept as `⟦Krause_N⟧` markers and served from `data/krause_img/` (images supplied by the BHTA author).
