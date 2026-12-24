# Paradigms, fourth audit: control (24 December 2026, branch `paradigms-audit-4`)

By programs and AI (Claude) only; no human check is claimed. Made on a machine that has Lemming, Morpheus, GLAUx, Gorman, the Perseus texts and the MTP Greek
(the audit itself had none of them: `paradigms_audit_4_2026-12-24.md`). The added forms were not all read again: they were compared by program, and the groups where the analysers disagree were read.

## I. Publication of the third audit
69f10c8a published as 6acac419 with `tools/publish.sh`: 29 of 29 checks, gate ok. GitHub Actions `gate` and `pages build and deployment`: success. 774 of 774 files of the live site equal to the commit.
Morpheus and the Lemming database: whole content as recorded in `sources.json`.

## II. The added forms
`tools/stages/evidence/added_forms_check_2026-12-24.tsv` has one line for each cell (lemma, group, person, form, kind, both analysers, where the form was found, a form of the same stem in our texts).

| 4,873 cells after the corrections | |
|---|---|
| in a text of the site in this very cell | 631 |
| in the Attic prose of GLAUx in this very cell (tense, mood, voice, person, number) | 104 |
| named by a scholarly source (ἔντραγε) | 1 |
| **made by the model, shown grey** | **4,137** |

Of the 4,137, weak support, which proves nothing for the cell: 33 stand in GLAUx in another cell of the same verb (2nd for 3rd person of a dual, 2nd singular -ει read as 3rd singular active), 45 in GLAUx outside the Attic list (mostly Herodotus) or in another cell,
1,301 only as a spelling (another cell or word of our texts, or Perseus and First1K without a check of the analysis); 2,758 were found nowhere. Known to both Morpheus and Lemming, to one, to neither: counts in the evidence file; an analyser makes forms by rule and attests none.

**The criterion was made strict after the first count of the same day** (631, 130, 42, 4,069): a form was plain when its spelling stood anywhere in our texts, or in GLAUx with the same verb, tense and mood. κατακρύψαι (infinitive or optative), ἕπεσθον, ἐρῶν showed that this proves nothing.
Now `found_in` of `tools/verbs/apply_hand.py` asks for the cell itself, for every hand-made group and single cell, the older ones too: 120 forms turned grey, among them 41 of the 42 homographs and 33 of the 130 from GLAUx; ἐπισκήψεται was found in its cell (elided, ἐπισκήψετ’); seven forms, six of them of δέω² "bind", turned plain, because GLAUx has them under δέω.
`added_forms.tsv` has one line for each cell now, with the person.
- **Stem.** Verb + tense stem + voice make 525 systems; each of the 525 has a form that stands in a text of the site. No group rests on a stem that is only supposed.
- **Neither analyser (255 of the model forms of the first count).** All read. They are conventions of the headword (καταγορεύω, συναγορεύω with the aorist εἶπον; θνῄσκω, παρακάθημαι), regular forms the programs do not make (future perfect, periphrastic 3rd plural, duals), and the errors below. The absence of a form in an analyser was never taken as proof of an error.

### Errors found and corrected
| verb | was | now | ground |
|---|---|---|---|
| κεράννυμι, perfect middle 3rd pl. | κεκραμένοι εἰσί | κέκρανται | vowel stem, simple ending |
| κλαίω, perfect middle 3rd pl. | κεκλαυμένοι εἰσί | κέκλαυνται (beside κεκλαυσμένοι εἰσί) | the same |
| ἔοικα, dual | ἐοίκατον, ἔοικτον | ἐοίκατον | ἔοικτον in no text, no grammar used here |
| μιμνῄσκω, πιπράσκω | reduplicated optative, infinitive, participle under the future | under the future perfect | the indicative was there already |
| participle of the future perfect of αἱρέω, βουλεύω, διαπράσσω, καλέω, ὑπολείπω, ἵστημι | stored | dropped | found in no text searched; Smyth 582 |

### Participles of the future perfect
Eight groups were stored, not six. Shown now, in «Participia» and with their declension: θνῄσκω τεθνήξων (Ar. Ach. 325), δέω² δεδησόμενος (Luc. Tox. 35), and from the older tables μιμνῄσκω μεμνησόμενος (X. Oec. 8.10).
The other six are not confirmed and were taken out. κράζω κεκράξομαι stays under the future: it is the verb's ordinary future (`form_exceptions.tsv`).
The optatives and infinitives of the future perfect without a text stay grey, after Smyth 383.

### References
The audit had named LSJ, Smyth and Veitch from memory. They were looked up now: LSJ in the digital text of Perseus, Smyth in the digital text we have.
- Smyth, 109 references: 59 right, 14 partly, 36 wrong section; all put right in `hand_groups.tsv` and `added_forms.tsv`.
- LSJ: 11 references named an entry that LSJ has under another headword or not at all (προσάρχω): put right. In 69 the form quoted is not in the entry: now said in the line («the entry does not quote …: made by rule»). 203 have the quoted form. 169 name only the entry.
- **Not accessible:** Veitch (one reference, removed). Kühner 1839, the missing page of Cherny III 22.1: as before, BLOCKED.

## III. Proof of a change in a study text (`study_evidence`)
Before: the new reading was looked for as a part of the line, the old one was not looked at, the place of the word was not used. Now a change needs both, for this very word:
- a line of `text_corrections.tsv` whose original stands word for word at this place of the base and which changes these words and no others;
- a line of the new `study_prints.tsv`: section, which occurrence, old and new reading, the edition declared in `study_editions.json`, its scan, page, leaf, **image** or **ocr** (ocr proves nothing), the words read there, which must be the text at this place, who, date.
The place comes from the comparison itself. The gate now makes this check for every study text at each publication, whatever part of it changed. Another version of any function of the check makes the stage stale.
A second AI reader attacked the first version and found holes that were closed: a change of the word list alone passed the gate; a proof of one place could serve another when the words around were changed too; any Greek word was accepted as the context of the page; an inserted word could never be proved.
Left as it is: a rewritten visible text with an unchanged word list is caught by `text_tokens.py`, which does not look at capitals, grave or acute.
Tests: group S of `test_stages.py`, 55 cases (wrong old reading, part of a word, another place, another edition, no page, OCR only, and others). Cherny II 120.1 and III 16.1 pass; the two old lines of `print_checks.tsv` were kept.

## IV. `provenance.py`
A text whose GLAUx or Gorman file is missing, empty or cut off is BLOCKED: every one is named, exit code 3, nothing is written for any text. Before, it was passed over and kept old statuses. Tests in `test_provenance.py`.

## V. Checks
On commit 7786b026 (the whole branch; after it only this sentence was changed): `tools/check.sh` 29 of 29 passed, none left out; stage gate ok with the report of that very run; `semdiff` and `key_check` against `main` (the published third audit): 0 undeclared.
Memorabilia A06 run again with Morpheus and Lemming over 36,147 words: PASS; Mem. 1.2.58 ἧσο (Il. 2.200) decided: Morpheus has the same person and mood of ἧμαι and names the tense perfect, which is the convention for this verb's stem; the card (present imperative) stays.
The owner allowed the publication on 24 December 2026 after the strict criterion for the added forms and the rule on sources (EDITORIAL.md §16); the checks of that state are those of `tools/publish.sh`.
