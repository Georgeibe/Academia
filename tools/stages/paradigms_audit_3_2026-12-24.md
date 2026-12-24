# Paradigms, third audit (24 December 2026, branch `paradigms-audit-3`, not published)

All checks are by programs and AI (Claude); no human check is claimed. Scope: the words whose form was not in the cell their card names, classes other form (331), empty cell (95 forms, 96 words), accent (26, one of them settled before), no table (184). Not touched: 660 words of a whole missing tense, nouns, pronouns, the mass check of εἰς, πρός, ἐπί.

## Method
636 words in 8 packs; eight AI readers, each word in its sentence, with Smyth, Kühner-Gerth and LSJ; the coordinator went through all answers; a ninth AI that had not made the work read all added lines (24 remarks: 12 errors, all repaired; the doubts settled or in TODO.md); a tenth looked at the printed pages of 17 words. A form went into a table only with a source, never because it was found here.

## Where the error was
| | other form | empty cell | accent | no table | all |
|---|---|---|---|---|---|
| table wrong, incomplete or missing | 201 | 96 | 8 | 169 | 474 |
| the table is right without the form (dialect, quotation, rare form, manuscript spelling): exception with source | 101 | - | 9 | 9 | 119 |
| the comparison | 15 | - | - | - | 15 |
| lemma of the card | 5 | - | - | 3 | 8 |
| parse of the card | 2 | - | - | 1 | 3 |
| the Greek (or its print) | 7 | - | 8 | 2 | 17 |
| all | 331 | 96 | 25 | 184 | 636 |

- **Cards, 11:** Ap. 33e καταδεηθείη (καταδέομαι), X. Cyr. 1.1.1 τυραννεῖν (τυραννέω), 8.2.6 στρώννυσι (στόρνυμι), Mem. 1.2.58 κιχείη (aorist), White 31.3 ὥρμουν (ὁρμέω), 47.6 σκέπτεσθαι (σκέπτομαι), Rouse 56.19 ἐπεξεχώρει (ἐπεκχωρέω), 74.9 χάνῃ (χάσκω), 78.8 πενταλιθάζειν, 79.15 κεκλήσῃ (future perfect), Yanzina 8.9 μωμήσεται (middle).
- **Tables:** 175 whole rows (`hand_groups.tsv`) and about 175 single cells (`cell_fixes.tsv`). Wrong forms that had been made by rule are gone: ἐθάνεον, κλαήσομαι, ἐκλέφθην, ἐσφάχθην, κλινθῆναι, ὑπερορόψομαι, ἀφώρων, εἴχθαιρον, ἐκατάψων, διεκόνουν, διαπέρρεον, συγκάτειρξα, σύνηχα, δηϊῶ …
- **Cause found in the generator:** it split διαπορέω as δι-ἀπο-ρέω and ἀποκαθαίρω as ἀπο-κατ-αίρω. Repaired (`gen.py`); 8 more verbs corrected (ἀνα-, δια-, παρα-, προσκαθίζω, ἀπο-, ἐκκαθαίρω, συγκαθεύδω).
- **147 verbs without a paradigm** now show only the cells whose forms stand in our texts (`attested_tables.tsv`); the card says so. No form is made for them.
- **Comparison:** ε lost after a vowel (’θέλω), ι adscript (Ὤιμην), ττ together with elision, κάῃ beside καίῃ, σώζω beside σῴζω; ᾳ and ῳ are now told from α and ω.
- **Grey forms:** a form that a text has with movable ν, elided or before an enclitic was shown as "not found". Repaired in the rows and cells decided by hand.
- An exception made for a misprint now holds for that one book.

## The Greek
**Proved on the page, not entered:** Cherny II 120.1 ἀπῄει (ours ἀπήει), III 16.1 ἐξῄτουν (ours ἐξήτουν): the ι subscript was lost in our OCR (`print_checks.tsv`). A change of the Greek of a study text asks for stages A01 and A02, and these have no program for a book that is in neither GLAUx nor Perseus (FAIL, BLOCKED). The gate was not changed for it; the owner decides (row 36 of TODO.md).

Printed as we have it, so left, though not regular: Rouse 1909 ἀφίκεται 81.16, λοιδόρῃ 79.15, ποίου 70.1, πλανῆται 63.14, συνῄεσαν 74.6, διαίρειν 52.1, κατεκεῖτο 79.12, κατέψα 72.2; Kühner ἐπιλάθου 65.3, διεσπάρθη 63.16; Burnet σύμφης Sph. 236d, 237d; Cherny I 79.11 κρῖν.

**Open (BLOCKED for want of the page), nothing changed:**
- Kühner 45.13 «τελέοις (τελοίης) μοι τὴν εὐχήν»: the editions of 1843 and 1848 print τελοῖς; the edition of 1839, our source, was not found.
- Cherny III 22.1 ἐστήκει: ἑστήκει is expected; the page is missing in the only scan found.
- Yanzina 8.20 «μικρὰ τῆς κακίας ὑπανεῖτε, κἀγὼ τάχα μειδιάσω»: ὑπάνετε is expected (Smyth 777); the source of the phrase has to be compared.

## State
85,882 finite forms compared: 84,892 in their cell, 662 of a tense the table lacks, 5 open (the three under "Open" and the two of Cherny), 176 duals not compared, 147 words under exceptions with source. Regression tests: `test_verb_forms.py` (288 cases), `verbs/test_gen.py` (45).

## Other points of the task
- Accusative with εἰς, πρός, ἐπί: the owner's rule stands in EDITORIAL.md 15b; the 1,660 places were not touched.
- Control errors: both keys of 1,131 planted errors are kept in `evidence/control_keys_2026-12-24.tsv`. By the original key, fixed before the reading: **91.1 %** (accepted sheets), the independent figure. By the key revised since: 96.7 % (96.5 % before the cards of today); not independent, for part of the revision goes back to these readers. Neither is the accuracy of the corpus.
