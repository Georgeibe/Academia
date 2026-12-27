# Infinitives of the Hippias Major and the Alcibiades I, and what was left of the method (branch `syntax-infinitives-hippias-alcibiades`, 27 December 2026)

Ninth and tenth work. **All reading is AI review; no person has checked it.** Ten proper names got their capital after the printed page (section 1); nothing else in the Greek, the translations or the tables was changed.

## 1. What was left
### Can planted marks be told by technical traits?
Tried on a new sample, texts that had no part in the making of the generator (Oeconomicus, Cyropaedia, Parmenides, Apology of Xenophon, Memorabilia III–IV).

| | planted | found | by chance |
|---|---|---|---|
| two agents, sheets with every Greek word masked (length, place, punctuation, mark, governing word stay): 160 marks, 40 planted, 40 guesses each | 40 | 11 and 14 | 10 |
| model on the traits, aci, as many guesses as planted ones | 139 of 920 | 29 (21 %) | 15 % |
| the same, nci | 53 of 406 | 17 (32 %) | 13 % |

- So an agent without Greek does no better than chance, but a trained model still a little (AUC .64 and .68; the generator before had .73 and .64 on its own sample). It is not carried further.
- What was changed for it, once: each false mark is the twin of a true one, drawn at random, and differs from it in one trait at the most. The price: few controls. Wanted here 42 false and 14 with wrong words for each reader, found 10 and 3.
- The sample was read after the change of 27 December, before the check of the sheets (below) was added; the generator itself is the same.
### Governing words of 34 older infinitives
- Two readers apart name the same word at all but one (Charmides 164.5, open as before). 32 entered, each with a line in `infinitives_decisions.tsv`; Ion 530.1 χαίρειν has none in the text. At five the readers see a second possibility: An. 1.8.10, 2.6.22 twice, 7.5.9, Crito 44.2 (`open_readings.tsv`).
### The Greek of the sheets
- `tools/sheet_guard.py`: words, accents, capitals, numbers and the words round a section are compared with the site when a sheet is made; its hash is kept, and no answer to a changed sheet is read. The spoiled sheet of 26 December (λάβοι → μανία) is found, the other sheets of that day are true.
- It found at once that a word with the signs of the editor inside (Cyr. 4.2.24 ⟨κατα⟩καινόντων) stood twice in a sheet. Now all 12,156 sections of the site give true sheets.
### The 58 changes made on purpose on 26 December
20 were not noticed then: 13 in register, evidence and data, 7 in the program. Now 19 are. The one left has no effect: words written at an infinitive without a mark. The scripts stand in `tools/trials/`.
### Thirteen names with a small letter
Page images of Burnet and Marchant, looked at by the main AI. Capital in the print, corrected: Phaedo 63a, 73d, 73e, 86d, 89c Κέβητος, 113c Κωκυτός; Phaedrus 265b, Sophist 243a Ἀφροδίτης; Theaetetus 183e Μέλισσον; An. 5.6.37 Αἰήτου. Small letter in the print too, not touched: Phaedo 69d βάκχοι, Xen. Symp. 3.1 ἀφροδίτην, Ion 539a ἔρεβόσδε. Leaves: `print_checks.tsv`.

The sections with a corrected name were read again: 17 sections, every word card by two AI readers, by a third where they differed; the four translations of those sections by other AI readers. Entered: 7 missing marks in the Phaedo and the Theaetetus, 4 cards; Phaedo 86c in the literal Russian translation (καίπερ οὖσαν θειοτάτην): «хотя она и божественнейшая», before «хотя бы она и была божественнейшей». For An. 5.6.37 stage A02 of the Anabasis was run again: the Perseus file and the two OCR layers were fetched, the two readings with the Greek model of Tesseract made again; the hash was the recorded one, no new difference.

## 2. Hippias Major and Alcibiades I
Inventory: every infinitive form of our cards, compared with GLAUx, Morpheus and Lemming; none missed.

| | Hippias Major | Alcibiades I |
|---|---|---|
| infinitives | 324 | 444 |
| marks before → now | 125 → 163 | 183 → 217 |
| added | 42: aci 33, nci 7, article 1, ὥστε 1 | 36: aci 25, nci 8, ἄν 2, ὥστε 1 |
| taken out | 4: ὥστε 291.1 δοκεῖν (open), aci 291.1 φάναι (open), 303.2 twice (κωλύει) | 2: article 111.3 ἑλληνίζειν (open), aci 116.3 εἶναι |
| words of older marks corrected | 32 | 32 |
| now: aci / nci / article / ἄν / ὥστε / πρίν | 110 / 27 / 16 / 4 / 4 / 2 | 113 / 32 / 48 / 16 / 5 / 3 |
| no mark by the rule or open | 163 | 239 |
| functions | O 115, C 99, S 61, E 23, A 16, R 5, B 3, T 2 | O 145, C 136, S 81, A 48, E 24, R 5, T 3, B 2 |

**Open on purpose**, both readings in `tools/open_readings.tsv`. No mark: Hippias 291.1 δοκεῖν, φάναι; Alcibiades 111.3 ἑλληνίζειν, ἐπίστασθαι. The mark stays, or there is none in either case, and the subject, its extent, the governing word or the kind is open: Hippias 288.5 εἶναι, κρίνειν, 291.4, 294.1, 295.3, 296.4, 297.4, 297.5, 301.5 twice, 303.1, 304.1, 304.3; Alcibiades 115.3, 127.5.

## 3. Readings and controls
Two readers, 768 questions each in seven packages, same mark in 766; a third: 124 places and 12 planted, all 12 put right.

| | as answered | counted (without places open, in doubt, or where the key was wrong) |
|---|---|---|
| reader 1: hidden / wrong words / false / shown | 82 of 82 / 2 of 3 / 8 of 10 / 173 of 175 | 81 of 81 / 1 of 1 / 7 of 7 / 165 of 165 |
| reader 2 | 81 of 82 / 3 of 3 / 7 of 10 / 172 of 175 | 78 of 78 / 3 of 3 / 6 of 6 / 166 of 166 |

- **The false marks that a reader accepted were right**: Hippias 293.5 twice, Alcibiades 111.2, 125.5 had lacked a mark. The other reader, who saw the place without it, or the third says the same. Also the words shown as wrong at Alcibiades 115.1 were a true second subject.
- What rests on it is little: 13 false marks counted. Without a false or wrong mark were package 7 of reader 1 and 5 of reader 2.
- `controls.json` is made by the program of commit 6db620af with the data of that commit; later data give another key.

## 4. Audit
- Six AI auditors read all 768 lines: no wrong mark, none missing, no infinitive without a line; 33 findings. Entered: eleven sentence members, three marks with a second subject or predicate (290.4, 298.5, Alcibiades 123.2), two subject codes; twelve places in `open_readings.tsv`.
- Not followed: τὰ μέν, τὰ δέ filed as article (115.1, 115.5) and an articular infinitive with the member P (133.3), conventions of the site; 106.2 χαλεπὸν δοκεῖ, governing word δοκεῖ, and 282.2 εἰπεῖν, nci without words because its subject stands with the verb before: questions of convention, not of Greek.
- Last reading of every changed section: 182 questions, no objection.
- Review of the programs and the evidence: no error in the data; what it found in the new check of the sheets (numbers, left-out sections, neighbouring words) is put right, with tests.

## 5. Limits
- AI reading throughout, by models of one family.
- One infinitive has one subject in the register; Meno 95.2 as before.
- `old` (sheets for older marks that lack a reader) still plants the nearest object, not twins; it was not used here for reading.
- Older aci with no expressed subject by their look in texts not yet read: 341 (`aci_to_check.tsv`).

## 6. Evidence
`tools/stages/infinitives_hippias_alcibiades/` (tasks, answers, keys), `…_2/` (audit), `infinitives_7/` (governing words), `infinitives_8/` (masked sheets, guesses, model); hashes in `infinitives_books.tsv`; last readings in `tools/stages/evidence/*/cards_answers/`.
