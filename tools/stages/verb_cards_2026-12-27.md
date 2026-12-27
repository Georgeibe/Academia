# Verb cards: the marked cell, the table of εἶμι, ἐπί "against" (27 December 2026)

Branch `verb-cards`, from `echo-uses`. Found by the owner while reading An. 6.3.25. Every philological reading is **AI review**; no person has checked it. No Greek text, no paradigm table and no parse was changed.

## A. ἀπῆλθον: two cells underlined
**Cause.** The table marked every cell written like the word; the parse was used only for the voice. **Extent**, 85,882 finite forms and infinitives of all texts: 9,453 cards marked other cells beside the right one (ἦν, λέγω, ἔλεγον, δοκῶ), 128 only a wrong one (ἔοικε), 8,985 none, because of movable ν, elision or an enclitic (ἐστιν, εἶπε).
**Now** the parse chooses the cell (`verbMarks`, `js/ptc.js`): tense, mood, voice, person, number; of two forms in the cell the one of the text. 85,820 forms have exactly one cell, also where the verb has several tables or a cell several forms (no tie in the whole corpus; 19 forms stand in a by-form, all of ἀποκτείνυμι). In 458 the table does not have the form as the text writes it: 402 another spelling or form (ξυν-, θέλω, ἡττᾶσθαι; ἔμμεναι, κλινθῆναι), 56 another accent, breathing or ι subscript (ἤθροιζε beside ἥθροιζε, ἀφίῃ beside ἀφιῇ). There the line is broken, the form is not bold, and beside the cell stands "in the text: …". The first version showed the 56 like exact matches and gave the reason of the 402 only as a tooltip, which a finger never sees. No table and no text was changed for them. 51 have no such cell (known list and documented exceptions), 11 no table. `tools/test_verb_marks.py` compares all of them with a second count of the cells (`table_check.py`).

## B. ἀπῇσαν: the table of ἀπέρχομαι
**Cause.** One key served the dictionary entry and the paradigm. The form stood in the table of ἀπέρχομαι only as an appendix at the very end. **Now** a finite form or infinitive opens the table of its morphological lemma, ἄπειμι (εἶμι); the entry stays ἀπέρχομαι, and its table is one tap away, there and back. Participles stay with ἀπέρχομαι, where their tables are.
**Checked:** all 790 forms of εἶμι and its 21 compounds open their own table; 12,094 forms of εἰμί and its compounds theirs. 203 forms are written alike in both families; 163 εἶ, and 37 in the compounds (ἄπει, ἄπεισι, πάρειμι, σύνει …), which were read one by one by the main AI: the lemma is right in all 37. The tables were not rebuilt.

## C. ἥξειν ἐπὶ τοὺς πολεμίους
**Cause.** The card knew the verb and the preposition apart; nothing said what they mean together. The meaning of ἥκω stays "come". The construction is explained by the mechanism of the fixed expressions (`epi_hostile`).
**Reading.** Every ἐπί with accusative in Plato and Xenophon, 956, by two readers apart: the same on "against or not" in 951, 38 places to a third (difference, other words, or doubt), with 10 planted answers, 10 of 10 put right. Against somebody: 136, marked. Doubtful: 17, both readings in `tools/open_readings.tsv`, no mark (the opposites that "advance" in Phaedo 104–106, Caria in Cyr. 7.4, Cerberus An. 6.2.2 …). Nothing of the kind: 803, unchanged.
Sources: Smyth 1689.3 d (ἔπλεον ἐπὶ τοὺς Ἀθηναίους, Th. 2.90); Middle Liddell s.v. ἐπί, accusative, "in hostile sense, against"; Goodwin and White on An. 1.2.1, Boise on An. 5.1.8.
**Audit of the agreed places.** A sample of 213: 45 against somebody, 60 plain direction, 45 purpose, 30 without motion, and all 33 where the two readers agreed only that it is not against somebody. In it 20 claims were falsified (8 false attacks, 8 hidden ones, 4 wrong words). Two auditors for each half, apart: each found all of his falsified claims (7 of 7, 7 of 7, 13 of 13, 13 of 13), and no error in the 193 real ones; one of the two called Phd. 105a ἐφ’ ὅτι ἂν αὐτὸ ἴῃ doubtful, the other not: it stays unmarked.
**Limits.** The study texts were not read. Other prepositions (εἰς, πρός) were not in question. Readers of one kind of AI.

## Not begun
The infinitives of Plato's Symposium. Natural cut for two parts: 198a, after the speech of Agathon.

## After the publication of echo-uses (59dfce62)
`main` was merged into this branch. The only conflict was the publication stamp in one line of `js/app.js`; the branch differs from the new `main` in the same 119 files and lines as from the old one.

## Intake of the answers (independent audit of 27 December 2026)
The audit found that `epi_uses.py` let a second answer for a place replace the first, and took a missing certainty for "sure". Now `echo_uses.take` and `fault`, shared by the registers of ἔχω and ἐπί, refuse: a place answered twice, a certainty other than 0 or 1, an unknown code, a line without its five fields, a file whose last line is not END and the true number, a word that does not stand at its number or beyond the sentence shown (also of the reader who is not followed). Each case has a test that failed before the repair. The kept answers have none of these faults: both registers written anew are the same to the letter.
