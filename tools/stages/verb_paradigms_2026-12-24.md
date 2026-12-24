# Verb paradigms: the family of ἀποκτείνω, and the forms of the texts against their tables (24 December 2026, branch `verb-paradigms-audit`)

All checks are by programs and one AI (Claude); no human check is claimed.

## The fault at An. 6.3.5 ἀποκτιννύασι
- **Source.** GLAUx counts the forms of the second present stem (ἀποκτείνυμι, ἀποκτίννυμι) under the lemma ἀποκτείνω. That is defensible: one verb, one dictionary entry.
- **Generator.** `build_all.py` makes one table for each lemma from the present in -ω. Forms of the second stem had no place in it. Where the corpus had such a form at least twice and it looked like the form made by rule, `choose()` took it instead: Pl. Grg. 468b ἀποκτείνυμεν (twice) stood in the place of ἀποκτείνομεν. It is a true form, in the wrong paradigm. It was the only cell of this kind (whole build compared before and after).
- **Heading.** ἀποκτέννω is the later form (LSJ: Polybius, Septuagint); no text of the site has it. The Attic by-forms were missing.
- **It was seen and lost.** `table_check.py` put both words on the sheets of the card readers ("form not in the table"). All four answers were right about the card ("present, by-form in -νυμι") and OK closed the question; nothing sent it on to the table. No check compared the forms of all texts with the tables on every run.

## What the dictionaries and grammars say
LSJ: ἀποκτείνυμι or ἀποκτίννυμι ("the former is the more correct spelling"), Lys. 12.7, Pl. Grg. 469a, X. An. 6.3.5, D. 20.158; also ἀποκτιννύω, X. HG 4.4.2, 5.2.43 (not in our texts). Smyth 733: (ἀπο)κτείνυμι, often written -κτίννυμι; endings 418 (δείκνυμι). Goodwin: κτίννυμι, κτιννύω in compounds, present and imperfect only.

## What was corrected
- Heading ἀποκτείνω, ἀποκτείνυμι, ἀποκτίννυμι (one entry kept).
- Present 1st plural ἀποκτείνομεν.
- By-form with a table of its own (`tools/verbs/byforms.tsv`): present, imperfect, subjunctive, optative, imperative, infinitive, both spellings; grey what the corpus does not have. It holds ἀποκτιννύασι (6.3.5) and ἀπεκτίννυσαν (6.5.28).
- Participles ἀποκτεινύς and ἀποκτιννύς beside ἀποκτείνων; perfect optative ἀπεκτόνοι (White 68.6; Smyth 695); aorist optative also -αιεν (Pl. Smp. 190c; Smyth 668).
- Generator: a form in -νυ- is no longer taken into the present of a verb in -ω (`other_present`).
- `js/app.js`: two spellings in one cell are shown apart (90 cells of the site showed a raw asterisk).
All finite forms of ἀποκτείνω in the texts now stand in their cells.

## Forms of the texts against the paradigms
`tools/verb_forms.py`, `tools/test_verb_forms.py` (in `check.sh`). 85,882 finite forms and infinitives; 82,823 in their cell; 176 duals not compared; **2,883 words = 1,675 forms of 898 verbs** (after the corrections below: 2,870, 1,672, 898) are not in their table. This is no count of errors: most tables are incomplete, not wrong. The list is `tools/verbs/form_known.tsv`; a new difference stops the check.

| class | forms | words | verbs | examples |
|---|---|---|---|---|
| no table: εἶμι and its compounds | 169 | 790 | 25 | ἰέναι, ἀπιέναι, ἴθι, ἴωμεν |
| no table: other verbs | 174 | 184 | 156 | κλώζει, ἀπέφαγον, προκύψῃ, πιᾶναι |
| optative with the other ending (-αις, -αι, -αιεν; -οίη/-οῖ; -είημεν/-εῖμεν) | 108 | 144 | 92 | ποιοῖ, ἐθελήσαις, ὠφελοῖ, ἀδικοῖ |
| second stem of λέγω (ἔλεξα, ἐλέχθην …) | 22 | 227 | 1 | ἔλεξεν, ἔλεξε, λέξον, λέξω |
| other form in the cell (second aorist or stem, dialect, wrong table, wrong card) | 337 | 516 | 204 | ἔμμεναι, ἔνεστιν, ᾄδειν, ἔνεστι |
| tense or mood missing: verbs in -μι | 127 | 140 | 69 | ῥώννυσιν, ὤνητο, ὑφείμην, ἐπίμπλασαν |
| tense or mood missing: other verbs | 501 | 590 | 365 | κατιδεῖν, προσέοικεν, εἰρήσθω, ὑπόκειται |
| single person missing: verbs in -μι | 72 | 88 | 45 | ἴσθι, ἀπῇ, ἴσθ, ἀποσβέσειας |
| single person missing: other verbs | 57 | 72 | 48 | ἐξῇ, κατήλθομεν, κατίδωμεν, ἔτλη |
| accent or breathing differs | 47 | 52 | 31 | προυκαλούμην, ἤθροιζεν, ἤθροιζε, σύμφης |
| form stands in another cell | 61 | 80 | 53 | ἐνεῖναι, συνέφασαν, ἔοικ, ἀνοίγει |

Suggested order: εἶμι and its compounds (one table, four fifths of the words without a table); λέγω with ἔλεξα; the optatives (one rule); verbs in -μι (the generator makes no present for them); then the rest, the places where the form differs before those where a cell is empty.

Beside these, 129 cells where the generator put a form of the corpus in place of its own (`pending/verb_cells_from_corpus.tsv`, decided since: `tools/verbs/cell_fixes.tsv`); 15 look like another verb, tense or voice (πλήσσω with forms of πλάττω, ἀποδείκνυμι with forms of ἀποδέχομαι, δύω with δύνησθε). Not touched.

## Corrected before publication (owner's instruction of 24 December, 15:07)
- **ἄλλος**: the generator (`tools/adj/gen.py`) took it for an adjective in -ος, -η, -ον. It is declined like αὐτός: ἄλλο, "never ἄλλον" (Smyth 335), and has no vocative in the masculine singular (Smyth 327). Written in `tools/adj/manual.py`; `tools/adj/build.py --only LEMMA` makes a table anew, `--check` (in `test_table_check.py`) proves that the tables written by hand are in the data. 607 words open this table. Its forms were grey, because GLAUx calls ἄλλος a pronoun; now they are marked as found.
- **Movable ν** (`table_check.movable`): only -σι of the 3rd person and the dative plural, -ε of the 3rd singular, ἐστί, ᾔει and -ει of the pluperfect (Smyth 134), by the cell the card names. The old rule took any final ν for movable and hid, besides ἄλλο: ἦν δ’ ἐγώ (ἠμί had ἦ for "said I" and "said he", 135 words), ἦ "I was", ἃν = ἃ ἄν (Cyr. 2.1.27), the accusatives Ἀντισθένην, Παλαμήδην, Γανυμήδην. Corrected with their sections of Smyth.

## Status on the cards
`provenance.py` did not know the ledger of `card_read.py`: it gave "checked by AI" only for a word's own line in `token_fixes.tsv` or a text of `review_log.tsv`. A card two readers had read and left as it was kept "automatic, not further checked". Now it takes the sections that `card_read.py` counts as confirmed from the kept answers for the cards as they are now: new status `r`, and `AR` (the words read), shown beside a hand annotation or a correction. The source (S) is untouched, "checked by a person" (h) still needs a line of `review_human.tsv`. `test_provenance.py` counts anew and fails if a word has the status without the proof, or a changed card keeps it.

## Planted errors of the second readers, counted anew
From the kept answers (`card_read.py planted`): 210 sheets, 1,078 planted errors.

| | found in full | in part | missed |
|---|---|---|---|
| all | 924 (85.7 %) | 117 (10.9 %) | 37 (3.4 %) |

The old rule reported 1,033 found (95.8 %): 109 of them were found in part. In 116 of the 117 the parse was restored and the sentence member named otherwise than in the key. 39 sheets have less than three quarters found in full; the rule of acceptance (more than a quarter missed: refused) is unchanged, no sheet falls under it. The eight sheets refused before are not in the evidence and not in these numbers.
