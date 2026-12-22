# Audit: Theaetetus, Sophist, Statesman against a reference built on the MTP text (2026-12-22, Claude, AI)

Published data were not changed by this audit. For each dialogue a temporary reference was made by the procedure for new
dialogues (GLAUx export → `tools/mtp_base.py` → `constructions.py` → `apply_glosses.py` → `roles.py`, `provenance.py`,
`idioms.py`, with the same correction files) and compared word by word with the published text and with the text of the
branch in which Burnet's bracketed words are restored.

**Origin of the published texts (fact, not changed by the audit):** exported from GLAUx in December 2026, then compared with
MTP and Perseus and corrected. They stay `glaux|earlier` in `text_base.tsv`; the audit does not make them "built on MTP".

| | Theaetetus | Sophist | Statesman |
|---|---|---|---|
| sections (Stephanus): same set, same order, same borders | 343 of 343 | 262 of 262 | 272 of 272 |
| words published / reference | 22 726 / 22 752 | 16 102 / 16 142 | 17 074 / 17 098 |
| words only in the reference (all in Burnet's [ ], all in the register of 197 places) | 26 | 40 | 24 |
| words only in the published text | 0 | 0 | 0 |
| other spelling | 2 (172d ἧι, 186e ὧι) | 0 | 1 (276d ἧι) |
| accents, breathings | 0 | 0 | 0 |
| punctuation: place of a mark beside ⟩ or † | 0 | 7 | 0 |
| punctuation: order of ” and full stop, space beside †, verse-line marks of MTP | 27 | 22 | 0 |
| changes of speaker, MTP / Perseus (the Greek of the site names no speakers) | 1014 / 1012: Perseus lacks two at 210b | 1176 / 1176, all at the same word | 891 / 891, all at the same word (Burnet's label ΝΕ. ΣΩ. for the young Socrates counted once) |
| cards (lemma, analysis) that differ | 1 (162a φίλος) | 0 | 0 |
| sentence members, syntax marks, preposition marks, idioms that differ after the restoration | 0 | 0 | 0 |
| sections of Fowler's translation whose speakers do not match Burnet's section | 28 | 38 | 34 |
| sections of Karpov's translation, the same | 121 | 125 | 74 |
| experimental Russian and Georgian, the same (Tht.: mostly a name spoken in the text) | 6 and 3 | 0 | 0 |

**Result: the Greek texts are equivalent; no rebuild is needed.** All earlier corrections (token_fixes, role_fixes, text_corrections) hold in
the reference as well: with the bracketed words restored, 55 992 tokens agree one to one, with the exceptions listed.

## Corrections proposed by the audit
The owner allowed them on 2026-12-22. 1–3 are applied (276d seen on the page image, t. I n489; around † the order of the signs
follows the print, the space beside † stays as everywhere on the site); 5 is done in the branch `translation-alignment`.
1. Tht. 172d ἧι → ᾗ, 186e ὧι → ᾧ, Plt. 276d ἧι → ᾗ: Burnet prints the capitals Ἧι, Ὧι at the opening of a speech (page images t. I
   n316, n336 seen; 276d by the MTP text); in lower case the site writes iota subscript. Lines in `text_corrections.tsv`; cards stay.
2. Tht. 162a φίλος ἁνήρ: the card of φίλος says "crasis of ὁ + ἀνήρ"; the crasis belongs to ἁνήρ. One line in `token_fixes.tsv`:
   adjective, nominative singular masculine.
3. Sph. 223b (twice), 231d, 249a, 258c: the comma or full stop after ⟩, not before it; Sph. 226b †διακρίνειν.†, 249d ἄρα,† as printed
   (page images n385, n390, n398, n426, n427, n442 seen).
4. The order of ” and full stop, and the space beside †, are conventions of the site and the same in all dialogues: leave them.
5. **The cuts of the historical translations.** *Done 2026-12-22 on the branch `translation-alignment`: 465 cuts moved, see `completed.tsv`.* Nobody had compared them by speakers for these three dialogues (`speaker_check.py` did
   not know ΘΕΑΙ., ΘΕΟ., ΞΕ.). Karpov's text is cut a speech or more too early or too late in 320 of 877 sections, Fowler's in 100. The words
   are complete and in order; only the section marks are off, as they were in the Parmenides. List: `audit_2026-12-22_tr_cuts.tsv`.
   Proposed: the procedure of the Parmenides (`tools/tr_align.py`: the cut moves to the Greek section start, no word is changed,
   every move is read by the main AI and logged in `tools/tr_section_moves.tsv`), in a branch of its own.
