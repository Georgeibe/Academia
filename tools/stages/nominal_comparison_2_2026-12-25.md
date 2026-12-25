# Comparatives and superlatives, second part (branch `nominal-comparison-2`, 25 December 2026)

Task of the owner: the other 259 lemmas (928 words) with the generators, tables and rules of evidence of the first part (`nominal_comparison_1_2026-12-25.md`). All reading by AI. The Greek of the texts was not changed. The 258 lemmas of the first part were not read again.

## 1. Result
- All 517 lemmas with their 8,967 comparatives and superlatives now have their degrees on the card. 316 tables are new, 666 in all; every word stands in the cell of its parse but for the two lawful ones of `tools/degree_known.tsv`.
- A table exists only for a formation that stands in the texts of the site: a word that has only a comparative there gets no superlative made for it (test in `tools/test_degrees.py`; the two exceptions are φέρτατος and ὑπέρτατος, both real words of LSJ).
- **Without a positive**: κατώτατος (from κάτω, to which it is linked now), φέριστος (linked with φέρτερος, φέρτατος), ἐλαττονάκις (adverb). No positive was made up. ἑταιρότατος has a noun for its positive.
- **Irregular among them**: ἐπιχαριτώτερος, εὐχαριτώτατος (stem χαριτ-), πιότατος (πίων), σαώτερος (σάος), τελεώτερος (τέλεος), ἀξιοχρεώτατος, εὐχροώτερος. Spelling of the texts kept: περιττότερος, θαρραλεώτερος, ἁνυτικώτατος (rough breathing, Oec. 20.22), κενώτερος (κενότερος is a variant).

## 2. ο or ω
The rule of Smyth 314 is now a test over every formation of both parts. Where the letters hide the quantity (α, ι, υ before one consonant) 16 lemmas have a long vowel, named one by one (ἀνιαρός, μανός, ἐπικίνδυνος, ῥᾴθυμος …); the eight formations outside the rule are named with their reason (στενότερος, τελεώτερος …). No wrong one was found.

## 3. Reading and controls
- Two readers apart read all 316 tables, every cell (three packages each, other planted errors for each reader). **48 planted errors, all 48 found**: accent (dative, genitive plural, nominative plural feminine), -α / -η of the feminine, neuter plural, ο / ω of a whole table, a wrong lemma. In the true tables neither found an error.
- Adverb or neuter adjective: 223 places by both. In 214 both agree with the card, in 2 one of them. In 7 both read otherwise: three were corrected (Cherny 116.2, Cyr. 5.5.9, Rouse 83.4: case of the predicate); at Sph. 267d a third reader kept the card (κἂν εἰ τολμηρότερον εἰρῆσθαι, adjective); Prm. 140e, 141a and Phd. 87b stay open by nature (`tools/open_readings.tsv`).
- Cherny 38.3 κἀδικώτατος is named as crasis (καὶ ἀδικώτατος).
- Headword lines put right after LSJ: ἄθλιος, νόμιμος, χαῦνος, λάβρος ("also ος, ον" was run together), εὔχροος, κωλυτικός, εὔϊππος, αἰσχυντηρός, φέριστος.
- `tools/test_degrees.py`: 160 cases. Browser: the table that the card opens is compared with that of `degree_tables.py` for each of the 2,044 different cards; besides, single cases for a noun as positive, no positive, crasis, feminine.

## 4. Evidence (both parts, `degree_tables.py --stats`)
| | cells | variants in the cells | different spellings of one table |
|---|---|---|---|
| ancient text, checked parse | 1,838 | 1,883 | 1,578 |
| ancient text, automatic parse | 909 | 918 | 719 |
| study book only | 101 | 104 | 91 |
| dictionary only | 18 | 18 | 17 |
| model | 17,264 | 17,427 | 8,499 |
| together | 20,130 | 20,350 | 10,904 |

`tools/deg_att.json.gz` was made anew for all 517 lemmas; the entries of the first part are the same.

## 5. Left
The forms on unread automatic parses (TODO 44). Not begun, as ordered: -τέος, syntax at large.
