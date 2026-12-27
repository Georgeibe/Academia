# Verb cards: the marked cell, the table of εἶμι, ἐπί "against" (27 December 2026)

Branch `verb-cards`, from `echo-uses`. Found by the owner while reading An. 6.3.25. Every philological reading is **AI review**; no person has checked it. No Greek text, no paradigm table and no parse was changed.

## A. ἀπῆλθον: two cells underlined
**Cause.** The table marked every cell written like the word; the parse was used only for the voice. **Extent**, 85,882 finite forms and infinitives of all texts: 9,453 cards marked other cells beside the right one (ἦν, λέγω, ἔλεγον, δοκῶ), 128 only a wrong one (ἔοικε), 8,985 none, because of movable ν, elision or an enclitic (ἐστιν, εἶπε).
**Now** the parse chooses the cell (`verbMarks`, `js/ptc.js`): tense, mood, voice, person, number; of two forms in the cell the one of the text. 85,820 forms have exactly one cell; 402 of them are written otherwise in the table (ξυν-, θέλω) and have a broken line; 51 have no such cell (known list and documented exceptions), 11 no table. `tools/test_verb_marks.py` compares all of them with a second count of the cells (`table_check.py`).

## B. ἀπῇσαν: the table of ἀπέρχομαι
**Cause.** One key served the dictionary entry and the paradigm. The form stood in the table of ἀπέρχομαι only as an appendix at the very end. **Now** a finite form or infinitive opens the table of its morphological lemma, ἄπειμι (εἶμι); the entry stays ἀπέρχομαι, and its table is one tap away, there and back. Participles stay with ἀπέρχομαι, where their tables are.
**Checked:** all 790 forms of εἶμι and its 21 compounds open their own table; 12,094 forms of εἰμί and its compounds theirs. 203 forms are written alike in both families; 163 εἶ, and 37 in the compounds (ἄπει, ἄπεισι, πάρειμι, σύνει …), which were read one by one by the main AI: the lemma is right in all 37. The tables were not rebuilt.

## C. ἥξειν ἐπὶ τοὺς πολεμίους
**Cause.** The card knew the verb and the preposition apart; nothing said what they mean together. The meaning of ἥκω stays "come". The construction is explained by the mechanism of the fixed expressions (`epi_hostile`).
**Reading.** Every ἐπί with accusative in Plato and Xenophon, 956, by two readers apart: the same on "against or not" in 951, 38 places to a third (difference, other words, or doubt), with 10 planted answers, 10 of 10 put right. Against somebody: 136, marked. Doubtful: 17, both readings in `tools/open_readings.tsv`, no mark (the opposites that "advance" in Phaedo 104–106, Caria in Cyr. 7.4, Cerberus An. 6.2.2 …). Nothing of the kind: 803, unchanged.
Sources: Smyth 1689.3 d (ἔπλεον ἐπὶ τοὺς Ἀθηναίους, Th. 2.90); Middle Liddell s.v. ἐπί, accusative, "in hostile sense, against"; Goodwin and White on An. 1.2.1, Boise on An. 5.1.8.
**Limits.** The study texts were not read. Other prepositions (εἰς, πρός) were not in question. Readers of one kind of AI. No independent audit of the 951 places on which both agreed.

## Not begun
The infinitives of Plato's Symposium. Natural cut for two parts: 198a, after the speech of Agathon.
