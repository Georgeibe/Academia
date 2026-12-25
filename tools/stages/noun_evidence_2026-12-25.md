# What is found of each noun form (branch `nominal-evidence-nouns`, 25 December 2026)

Task of the owner, 25 December 2026: the strict rule of EDITORIAL.md §16 for all older noun tables (TODO 40, nouns). Nothing else: no adjectives, verbals in -τέος, degrees, syntax. All reading here is by AI.

## 1. The count, made again
Data: `data/nouns.json` of ca5de26f, the state to be published (the later commit of the branch nominal-paradigms-3 changes only the marks of the dual). With the program of the earlier report the same numbers came out: 2,191 cells plain without evidence in their case, 5,128 grey though attested.
That program was rough: it counted GLAUx also for the works of the site, where the corrected cards know better; it did not look at the gender, at homonyms, at the dual, or at several forms in one cell. By the new rule:

| cell | plain → grey | plain → partly | grey → plain | grey → partly | dictionary mark withdrawn |
|---|---|---|---|---|---|
| singular and plural | 2,316 (1,704 nouns) | 231 (111) | 4,989 (2,079) | 23 (16) | 5 |
| dual, case by case | 165 | 9 | 16 | 4 | |

Marks changed in 2,973 of 4,667 nouns. Now 15,997 cells are plain, 267 partly, 36,037 grey (11,918 of them duals), 11 from a dictionary.
**No form was changed**, added or removed: `tools/semdiff.py` counts changed marks apart from changed forms and shows 0 of the latter. A right form that no text has stays, grey.

## 2. The rule (`tools/noun_evidence.py`)
A form is plain if this noun has this form in this cell on a card of the site, or in the Attic prose of GLAUx outside the works of the site (158 files; `tools/noun_attest.py` → `tools/noun_att.json.gz`, so that nothing outside the repository is needed to check).
- number, case, gender, letters, accent and breathing must agree. Made equal: grave and acute; the second accent before an enclitic; the capital at the beginning of a sentence; movable ν of the dative plural. Not made equal: elided forms, crasis, another spelling.
- nominative and vocative, nominative and accusative of neuters, every case of the dual: each needs its own evidence.
- several forms in one cell: each has its own mark (θάλαττα/θάλασσα); nouns of two genders: found as ὁ or as ἡ is said apart (ὄνος m.). The card shows it with grey letters or a small m., f.
- a plural of another gender: σῖτα, δεσμά, στάδιοι (Smyth 281).
- homonyms parted on the site (Κόρινθος, Κόρινθος²): GLAUx counts only if the gender decides. Other names of the same word in GLAUx (Ὀρόντης for Ὀρόντας, νεοσσός for νεοττός): `tools/noun_lemmas.tsv`.
- names: a namesake (another Leon, another Heraclea) is the same name and counts; another word does not.

## 3. What was read
The automatic tags can be trusted where a form fits only one cell of only one word. The others were read in their sentences: forms that also stand in another cell of the same table, or in another table, or whose word has a homonym in LSJ.
- first round, 8 readers: 760 such forms and a control sample of 135 others; second round, 2 readers: the remaining 146 with three and more places, and 23 whose letters another word has. With them 70 places with a claim that the program held to be wrong.
- of these 70 the readers refused 69; in the one they accepted (Isoc. 9.43 δυναστείας) they were right and the tag of GLAUx wrong.
- refused: 72 forms (`tools/noun_evidence_fixes.tsv`, each with place and reason): nominative for accusative in neuters (δεῖγμα, τεμένη), genitive singular for accusative plural (κακηγορίας), another word (φάσις from φαίνω, Διονύσια for Διονύσιος, κόρος "boy", Θεοδότης for Θεοδότη).
- the control sample: 0 wrong of 45 nominatives that could be vocatives; 1 of 60 forms held to be certain (Θεοδότης), after which all forms were searched for another word of the same letters and 23 more read.
Not read again: the cards of the site (two readers, 24 December 2026) and 823 forms from sentences annotated by hand.

## 4. So that no old mark comes back
`tools/nominal_tables.py` takes the marks of nouns from `noun_evidence.py`; `tools/test_table_check.py` (part of `tools/check.sh`) fails when any mark differs from what the evidence gives, and has 20 made-up worlds (wrong case, gender, word, accent, elision, homonym, two forms, two genders) and marks spoiled on purpose. The whole chain of programs was run after the change: no mark moved. `tools/test_browser.py` compares the page with the data for all nouns.

## 5. Open
- 1,394 forms are found on the site only in the study books (Rouse 780, Cherny 304, Kühner 149 …). Their Greek is partly made by the authors of the books. By the rule in force a card of the site is evidence; whether such a sentence should count is for the owner to decide (TODO 44).
- Five nominatives had the mark "from a dictionary" although no dictionary at hand has the word (Μάσκας, Δάνα, Χρυσόπολις, Δέλτα, Σάβαρις): now grey.
- Adjectives (TODO 40) are not begun.
