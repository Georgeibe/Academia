# Paradigms, fourth audit (24 December 2026, branch `paradigms-audit-4`, not published)

All checks are by programs and AI (Claude); no human check is claimed. Scope set by the owner: the 662 words of a tense, mood or voice the tables lacked, the future perfect,
the dual of the verbs, the 147 tables of attested cells, five places of the Greek of the study texts, the articles of the declension tables. Not touched: nouns en masse,
the cards of the study texts, the 1,660 places with εἰς, πρός, ἐπί, translations, Jowett and Dakyns, the historical present, new works.

## I. Publication of `paradigms-audit-3`
`main` had nothing beside it (merge-base = `main`), so the branch was taken over whole (fast-forward to 69f10c8a, the articles of the tables included).
`tools/publish.sh` was run on it: semdiff (30 changes meant, 0 unexplained), `key_check` and 27 checks passed; it stopped at the gate of the checks,
because four sources the checks require are not in this cloud workspace (Lemming database, Morpheus, GLAUx xml, the MTP text that only the owner has):
`tools and sources: partly run`, `verb tables against Lemming: not run`. A check that could not run proves nothing, so nothing was pushed (BLOCKED).
The branch is unchanged on GitHub; it is published by `tools/publish.sh` on a machine with these sources. `paradigms-audit-4` is built on it.

## II. Tenses, moods and voices the tables lacked
Before: 662 words (571 forms, 411 verbs) of a group (tense + mood + voice) the table did not have, 176 duals not compared. After: 5 words, all of them doubtful Greek (below).

| tense, mood, voice of the 662 words (largest groups) | words |
|---|---|
| aorist active indicative / infinitive / subjunctive / imperative / optative | 86 / 39 / 28 / 21 / 14 |
| present active indicative / infinitive; present middle/passive indicative | 43 / 30 / 19 |
| future middle / active indicative | 34 / 21 |
| perfect active indicative; perfect middle/passive imperative | 31 / 19 |
| aorist middle / passive indicative | 28 / 24 |
| future perfect (all voices and moods) | 21 |

Method: six sheets, every form read in its sentence by an AI philologist (Smyth, Kühner–Blass, LSJ, Veitch; the web lookups of LSJ were refused to the readers, so they judged from knowledge), with the site's own generator run on our form as a candidate, never taken unchecked.
Verdicts: table lacks the group 522; the paradigm is right without the form (Homeric, poetic, late, one book: `form_exceptions.tsv`, with source) 40 + 1; card wrong 3; Greek doubtful 6.
Groups were added only for the tense and voice our form proves, with the moods this verb has (no impersonal persons, no synthetic perfect subjunctive or optative without evidence, the future perfect without subjunctive and imperative).

- **Added:** 1,038 groups (`hand_groups.tsv`, each with the source of its principal part) and 110 dual groups. Kinds of the 4,893 added forms (`tools/verbs/added_forms.tsv`): found in our texts or in the corpus 802 (shown plain); named by a scholarly source 1 (ἔντραγε, Ar. Eq. 51); made by the model of the group 4,090 (grey). The readers named almost no references they could vouch for: the middle kind is nearly empty, and that is the honest figure.
- **Future perfect:** new tense `t` in the tables (indicative, optative, infinitive; groups tia, tim, toa, tom, tna, tnm), in `js/app.js` (block «Future perfect / Будущее совершенное / futurum exactum») and in the comparison (`table_check.py`: middle and passive one set, as in the perfect). 21 words of the texts now stand in such a block. Participles of the future perfect (6 groups) are stored but not shown yet.
- **Dual:** a group may now have its dual (key + `d`, 1st|2nd|3rd person) where a text of the site has it; endings Smyth 462–466; `table_check.py` and `verb_forms.py` compare it, `js/app.js` shows the rows «2 du., 3 du.». 176 duals read: 174 cards right, 1 corrected, 1 doubtful Greek; 173 now in their cell, 3 not compared (two verbs with a table of attested cells only; εἰλκυσάτην, below).
- **Cards corrected (6):** Cherny II 105.9 ἐδυνάσθην (imperfect, not aorist), Rouse 67.2 ἀπενίψαμεν (active), 78.3 ἑλκύσωσι (ἕλκω), White 69.7 ἀπέσπασμαι (middle/passive), Mem. 1.2.58 ἧσο (present imperative of ἧμαι), Yanzina 8.20 ὑπανεῖτε (aorist optative of ὑπανίημι). Each declared in `token_changes.tsv`.
- **147 tables of attested cells:** unchanged and still marked on the card as "not the whole paradigm"; no full table was made for them (left for a later session). Of 3,663 verb tables 3,516 are full paradigms (with grey forms of the model), 147 are tables of attested cells.

## III. Five places of the Greek of the study texts
- **New check for study texts** (`registry.json` profile `study`, `stages.py`): A01 compares the words with the base transcription (the text at the legacy cutoff), exactly, ι subscript included; A02 asks for every changed word a line of `text_corrections.tsv` (original, corrected, kind, edition) and a reading of the printed page in `print_checks.tsv` (edition, scan and leaf, who looked); the gate refuses a change without both (`chk_study_print`). No GLAUx or Perseus is needed and nothing is relaxed: before, the stage could not run at all. Tests: group S of `test_stages.py`.
- **Cherny II 120.1 ἀπῄει, III 16.1 ἐξῄτουν:** entered through it; A01 and A02 of Cherny PASS.
- **Kühner 45.13 τελέοις (τελοίης):** BLOCKED. The edition of 1839 was not found. The second edition (1843) and that of 1848 print «τελοῖς (τελοίης)», in parallel to the next sentence «εὐτυχοῖτε (εὐτυχοίητε)»; a second AI reader judges τελοῖς the likely reading. Nothing changed without the page of 1839.
- **Cherny III 22.1 ἐστήκει:** BLOCKED. The page is missing in the only scan found (archive.org Chernyi); the other scan of Cherny (chernyi1) is the grammar, without the fables.
- **Yanzina 8.20 ὑπανεῖτε:** the Greek stands: Yanzina prints it, and so does Hercher, Epistolographi Graeci (1873), Heraclitus ep. 5.3 (read in the OCR of archive.org epistolographoih00hercuoft, not on the page image). The card was wrong (aorist imperative); it is the aorist optative of wish of ὑπανίημι (cf. ἀφεῖτε, Smyth 777), as the second reader showed. Yanzina's own note (future of ὑφαίνω) does not fit the letters ὑπ-.
- **Further doubtful Greek found in this audit, not changed (page needed):** Kühner 61.7 εἰσεώθησαν (1848: εἰσεώσθησαν), 70.9 ἀμφιέννυντο (1848 the same, unaugmented), 54.9 ἐκφάνῃς (1848 the same: exception for this book), Cherny I 61.4 ὤμωξε ×2 (ᾤμωξε expected, ι subscript), I 59.1 εἰλκυσάτην (εἱλκ-), White 20.5 ἡγοράσαντο (the OCR of the 1896 edition has ἠγοράσαντο), Rouse 53.2 ὑποκεῖνται (ὑπόκεινται).

## IV. Articles of the declension tables
Checked in the browser (phone 430 px and desktop 1280 px) and by a test of `test_browser.py` on tables made for it: gender, number and case of nouns, ὁ/ἡ for nouns of two genders, «ὁ, ἡ» for adjectives of two endings, grave before the word (τὸν, τὴν, τὰς, τὼ), the dual τὼ, τοῖν, no article in an empty cell or with a pronoun. Corrected: the dual article of the participle tables was τώ (acute), now τὼ; ὦ is marked as the interjection before the vocative (italic, with its explanation as title), not as a form of the article. Not changed: nouns write ὁ/ἡ, adjectives «ὁ, ἡ» (two notations of the same thing).

## V. Independent reading
Readers who had not made the decisions (AI, Claude), each with a few planted errors they were not told of:
- the 1,036 new groups, all of them, in 10 sheets: 50 planted errors, 50 found; 3 real corrections (κατάβηθι group: καταβήτω, κατάβητε; παρενήνεξαι; ἐξᾶραν);
- the 110 dual groups: 6 planted, 6 found; 1 correction (κτείνω: Attic prose aorist ἐκτείνατον added), 1 disagreement kept (Smp. 189c εἰπέτην as 2nd dual: Smyth 464);
- the 54 decisions on exceptions, cards and doubtful Greek: 50 agreed, 3 corrected (Yanzina 8.20, ἧσο, the reading of Kühner 45.13), 1 question settled by the sentence (κάτοιδ’ ἔγωγε).
This is agreement among AI readers, not proof of the correctness of the corpus; no check by a person is claimed.

## Systemic errors found
- `table_check.py` treated the future perfect passive as a voice of its own: the tables could never hold it.
- The tables had no future perfect and no dual; `js/app.js` sent a future perfect card to the perfect.
- `apply_hand.py` did not read future perfect or dual cards as forms of the texts (they would all have been grey).
- Answers that wrote participle nominatives «m, f, n» with spaces made 116 tables differ from the generator (`test_ptc.py` caught it; repaired).
- `provenance.py` passes over a text whose GLAUx file is missing without saying so in its exit code: on a machine without GLAUx the status of a changed card stays old (caught by `test_provenance.py`).
- A study text could not change its Greek at all (A01/A02 needed GLAUx and Perseus).

## Tests
`test_stages.py` (274 cases, group S new), `test_browser.py` (articles, dual article), `test_verb_forms.py`, `verbs/test_gen.py`, `test_ptc.py`, `test_provenance.py`; whole `check.sh` on the final state: 27 passed, 0 failed; 2 could not run here (Lemming database, Morpheus, MTP text: not in this workspace), so the publication gate would refuse this state here as well. `semdiff` and `key_check` against `paradigms-audit-3`: 0 undeclared.
Stages: every automatic stage of the changed texts run again (81 runs, PASS); A12 of Cherny, Memorabilia, Rouse, White, Yanzina decided; **Memorabilia A06 STALE (BLOCKED here: Morpheus and the Lemming database are not in this workspace)** for the one changed card ἧσο.

**Later the same day:** controlled with the sources missing here, some statements above corrected: `paradigms_audit_4_control_2026-12-24.md`.
