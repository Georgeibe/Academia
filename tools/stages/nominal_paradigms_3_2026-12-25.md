# Nominal paradigms, third stage: the words that had no table (branch `nominal-paradigms-3`, 25 December 2026)

Task of the owner, 25 December 2026. Not started, by his word: comparatives and superlatives (5,363 words), the syntax. All reading here is by AI.

## 1. The count
On `main` of 25 December 2026 (77f5e3a9): **489 words of 238 entries** (a lemma as adjective and as noun counted twice): adjectives 300 words of 158 lemmas, nouns 98 of 77, numerals 91 of 3.
Now: **0** words of the texts are without a table or a note. The seven open suspects of the first stage are unchanged (page of the edition not seen).

| class | words | entries | what was done |
|---|---|---|---|
| 1. the paradigm was missing | 234 | 152 | whole table written |
| 2. a table existed, the program or the card did not reach it | 67 | 35 | adjectives whose table had no dual (φίλω, ἐναντίοιν, μεγάλω …): dual added, 58 words of 33 lemmas; τρεῖς, τέτταρες without a gender in the card: 9 words, gender given |
| 3. mistake of a lemma or a card | 9 | 6 | ἔρημος, πρέσβυς, ἰστέον, μᾶλλον (for μαλλός): 4 words; Ἀράσπας and Δατάμας, each one man under two lemmas: 5 words here and 23 more in X. Cyr. 6 and 8 |
| 4. indeclinable | 8 | 6 | names of letters: a note instead of a table (ἄλφα, λάμβδα, μῦ, πῖ, φῖ, οὖ; with them ῥῶ, ταῦ and Θεύθ, which had cells) |
| 5. defective | 168 | 36 | only the cells that exist: δύο and ἄμφω (dual only, 133 words), verbal adjectives in -τέον in impersonal use (24), one gender only (Κολχίς, ἄλοχος, μυλίας …, 10), ἐπανάγκης (neuter only, 1) |
| 6. rare, dialect or disputed | 3 | 3 | the Attic table, the form of the text named in `tools/nominal_variants.tsv`: πολυμαθίη, χερνήτεω, λαγνός |

Each word is counted once, by the main cause. Forms of other classes that differ from their table are in `nominal_variants.tsv` too: ὠμηστῇσι, δυεῖν (Kühner 35.6), τεσσαρῶν (so printed twice in Yanzina).

## 2. The tables
259 lines in `tools/nominal_tables.tsv`: 179 adjectives and numerals, 80 nouns. Every line holds the whole table with its ground (LSJ, Weisman or Smyth opened for this line, EDITORIAL.md §16). A cell for which neither a form in our texts nor a certain model is known stays empty: genitive of foreign names in -ας, vocative of many adjectives of one ending, the oblique cases of ἴδρις.
Plain or grey by the very cell (tools/nominal_tables.py).

## 3. Numerals
εἷς, δύο, τρεῖς, τέσσαρες, the hundreds, χίλιοι and μύριοι and their compounds were decided anew: their cells were grey though they stand in the texts, and the hundreds had a vocative. δύο stood in plural cells; it is a dual (Smyth 349). 5–199 stay indeclinable (Smyth 350), ordinals are adjectives of three endings.
311 cards called δύο "numeral (indeclinable)". Two AI readers read each in its sentence, apart from each other (`duo_cases_2026-12-25.tsv`): the same answer in 308, 3 decided by the coordinator; in a fourth place (Pl. Sph. 244b) both readers took λέγοιτ’ for λέγοιτε, and the nominative was kept with the other cards of the sentence. 300 cards now say nominative or accusative dual; 11 keep the old words: δύο undeclined beside a genitive (9) or dative (1), and Pl. Prm. 149a, where the case cannot be told.

The changed cards of Plato and Xenophon (252 questions, Ἀράσπας and τρεῖς among them) were then read by a third pair of AI readers: no case, gender or lemma was found wrong. They asked about the sentence member in 12 places; 6 were corrected (`tools/role_fixes.tsv`), the others are in TODO 43. On the way: Pl. Phdr. 265a εἴδη is accusative (τὴν μὲν … τὴν δέ).

## 4. Second reading
Four AI readers, none of them the author, read all the tables; 39 forms had been spoiled on purpose. All 39 cells were reported. One of these "errors" was the right form and the table the wrong one: **φιλόφρον, not φίλοφρον** (LSJ περίφρον, τὸ μεγαλόφρον; Smyth 261 Εὐθύφρον); corrected in φιλόφρων, μεγαλόφρων, ὑπέρφρων. Also from the readers: Ἀράσπου, Ἀράσπᾳ stand in X. Cyr. 6; μελάγχρως has an entry in LSJ (s.v. μελάγχροος), its cases added; μωνύχων, μώνυξι in the neuter; both forms in the dual of ἄμικτος and ὠφέλιμος.

## 5. Outside this task, registered in TODO.md
- **Plain and grey in the older tables (row 40).** The strict rule (plain only if the form is attested in this very cell) holds for the 554 lines of `nominal_tables.tsv` and not for the rest. Measured against GLAUx (Attic prose) and our cards: of the cells shown plain, 4,459 of adjectives (1,569 lemmas) and 2,191 of nouns (1,633 lemmas) are not attested in that cell, only their spelling elsewhere: ἱμάτια as a vocative, κάθαρμα nominative, ἀζήμιος feminine, πωλική vocative, μακαρίοις neuter. And 1,032 + 5,128 cells are grey though attested: ὄκνους, συνθήκης, ὀδόντες, πρεσβευτῶν, λαμπραί.
- **Verbal adjectives in -τέος (row 41).** 148 older tables give three genders and ten cells; 118 of these words stand in our texts only in the neuter singular, and those of verbs that take no accusative have no personal construction at all (Smyth 2151–2152): βιωτέος, φιλοψυχητέος.

## 6. After an external audit of ca5de26f (25 December 2026)
The audit found, and it was reproduced: in 96 adjectives of two endings the masculine and the feminine of one spelling have different marks (210 cells: 180 found as masculine only, 30 as feminine only), and the common column m./f. showed the mark of the masculine. The dual had the same fault twice: 7 cells of the common column, and one mark for two cases.
- The data keep every gender apart, as before; the dual now has a mark for each case (the evidence of a nominative is none for the accusative).
- The common column stays; a small m., f. or case name after the form says where it was found, with a sentence under the table. Nothing found: grey; everything found: plain.
- Pronouns: τίς, τις, οὔτις have one column for m. and f.; the sources of the parses do not tell the genders apart there, and the table says so. Pronouns with three columns and those without gender are not concerned.
- Cases that look alike (nominative and vocative, nominative and accusative of the neuter) have cells of their own, each with its own mark.
- Found on the way: the card of φιλόφρων had no table at all, because the entry, shared with φιλοφρόνως, is called an adverb. The table now follows the parse of the word: 207 cards (116 had no table, 91 the table of the noun for an adjective or the reverse).
