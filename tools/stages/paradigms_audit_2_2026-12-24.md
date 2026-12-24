# Paradigms, second audit (24 December 2026, branch `paradigms-audit-2`, not published)

All checks are by programs and AI (Claude); no human check is claimed. Sources: Smyth, LSJ; each decision has its source in its line.

## Tables of verbs
| what | result | where |
|---|---|---|
| 129 cells where the generator had put a form of the corpus in place of its own | 19 belonged to another verb, voice, tense or dialect: the form made by rule stands again; 62 show both legitimate forms; 35 were right; 11 are participles (6 rows mixed two spellings, now even); 2 of ἐνδέω, two verbs under one lemma | `cell_fixes.tsv`, `ptc_fix.tsv`, `hand_groups.tsv` |
| the cause | `build_all.py` no longer lets the number decide: it lists such cells, a person or an AI decides | `test_verb_forms.py` |
| εἶμι and 25 compounds | a table each, below the ἔρχομαι verb the card opens; never forms of εἰμί | `eimi.py` |
| λέγω | ἔλεξα, λέξω, ἐλέχθην, λεχθήσομαι, λέλεκται beside εἶπον, ἐρῶ; εἶπας, εἰπάτω, εἴπατε; εἰρήσεται moved to the passive. Not taken, for want of a source for Attic: εἶπαν, εἴπαιμεν | `hand_groups.tsv` |
| second endings of the optative | made by rule, shown only where the verb has them in this very cell | `variants.py` |
| 166 verbs in -μι | whole paradigms by model instead of guesses; wrong forms gone from 48 cells (ἄπεισι under ἄπειμι "be away", ἧκε as imperfect of ἵημι …) | `mi.py` |
| perfect middle of stems in ν and γχ | *σεσήμασται, *ἐλήλεκται were invented: σεσήμανται, ἐλήλεγκται (14 verbs) | `gen.py` |

In all, wrong forms are gone from 224 cells of finite forms (129 list: 19; -μι: 48; the rest: 157, nearly all grey). `*` still separates made from found.

Finite forms of the texts that are not in their table: 2,870 words before, **1,296** now (733 verbs): whole tense missing 660, other form 331, no table 184, empty cell 96, accent 25; 176 duals are not compared, 10 words are documented exceptions.

### The 49 words that stood in another cell of their table
Each was read in its sentence. **Card wrong 4:** Rouse 73.4 αἴσθηται (second aorist middle, not present), 74.4 ἄπεισιν (plural), 82.2 ἐσπείσαμεν (active), Yanzina 8.19 ἧκε (ἥκω, not ἵημι). **Table wrong or without the cell 32** (συνίσασι and συνέφασαν under the wrong tense, γαμεῖ, τελοῦσιν, ἐμβαλεῖν …). **Comparison wrong 3:** an elided form beside a cell written with movable ν (ἔοικ’). **Allowed variety 10**, each an exception for one parse with its source (εἰρήσεται, κεκράξεται, δέξεται in Pindar, διασκεδάννυται …). None is left, and `test_verb_forms.py` fails if one appears.

## Three faults of the check, all confirmed
1. Middle and passive stood for each other in every tense. Now only in the present, imperfect, perfect and pluperfect. 40 aorist and future middles came to light whose verbs have no such tense in the table (ἐτραπόμεθα, προσδεήσεται …).
2. An exception held for the letters of a form. Now for one parse.
3. Spellings were levelled everywhere: λύει passed for the subjunctive λύῃ, any -ειν for -η, any -κα- for -και-, and the accent was not looked at. Each rule is now tied to its cells and verbs. Cases for and against: `test_verb_forms.py` (95), `test_table_check.py` (85).

## Nouns, adjectives, pronouns
512 forms (874 words, 311 lemmas) are not in the cell of their card: other form 352 words, accent 284, other cell 94, empty table 72, contracted 72. 1,960 more are only spellings or signs (-περ, -ί, ττ, σμικρός, ὅ τι written apart, crasis). A list of suspects, not looked up: `pending/nominal_forms.tsv`.

## Control errors
In full 1, in part 0.5, missed 0; 75 % are needed from now on. The kept answers and their acceptance are unchanged; this is a count beside them.

| sheets | errors | as the key was: full / part / missed | score | key checked: errors, full / part / missed | score | sheets under 75 % |
|---|---|---|---|---|---|---|
| 210 accepted | 1,078 | 924 / 117 / 37 | 91.1 % | 1,070: 1,021 / 23 / 26 | 96.5 % | 12, with the key checked 2 |
| 11 refused | 53 | 30 / 5 / 18 | 61.3 % | 47: 37 / 0 / 10 | 78.7 % | 10, with the key checked 4 |

**The key was wrong in 128 places** (114 and 14), mostly the sentence member, taken from cards that were corrected later; in 14 of them the "error" was the right card. "Checked" means: against the card as it stands today, after the third readings. **96.5 % is no independent measure of the accuracy of the cards**: some of those corrections began with these very readers, and the errors were planted by us in a few kinds of fields. The score by the key as it was, 91.1 %, is the only one fixed beforehand; it too measures how well readers find planted errors, not how many errors are left. The earlier report spoke of eight refused sheets; eleven answers were found that the rule of their day refuses.

The 39 sheets with low detection in full were not read again. The places of both groups where reader and card still differ were: 11 differ only in o or d after a preposition of direction (no rule yet, row 35 of TODO.md); 44 were read by a fresh AI that did not know which card was ours: ours 22, ours the better of two 12, the other the better of two 6, the other 4. These four cards are corrected (Cyr. 5.5.26 ταῦτα, Phdr. 273.2 ἄλλο, Tht. 156.5 χρῆμα, 159.2 τοῦτ’). The six defensible ones stay.
