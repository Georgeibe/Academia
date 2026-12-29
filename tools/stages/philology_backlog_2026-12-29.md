# Philological backlog, 29 December 2026 (branch philology-backlog-1)

Everything here was read and decided by AI; no person has checked it. The owner's task: finish the syntax notes that had gathered, judge the alternatives of the card editors, make the dictionary fuller.

1. **Syntax** (`syntax_backlog_2026-12-29.tsv`, each place with both readers' answers and the reason): 103 genitive participles near a verb of hearing or perceiving (49 marks added, 53 no, 1 open; 4 more marks for joined participles); 16 marks with half of ὅ τι; 31 ὥστε clauses under εἰμί (26 corrected, 5 kept); 24 προτρέπω (5 words, 3 marks); 33 οὐδέν τι (12 places); 24 ὥστε clauses under a verb (14 corrected). Two readers apart for every place.
2. **Alternatives** (`alternatives_2026-12-29.tsv`): all 440. A first reader saw both analyses in random order; 334 places went to a second, equally blind. 292 corrected, 6 corrected otherwise, 68 admissible beside the card, 38 refused, 33 refused because one rule for the whole word is needed (TODO.md, row 58), 3 open.
3. **Control**: every changed section was read again in full by readers who had not judged it; they found 89 words and marks beside the changed ones that no longer agreed (articles, joined predicates, marks) and corrected them; a further reader read those sections again. εἴ τε printed apart: 84 places brought under the rule of EDITORIAL.md 15a.
4. **Dictionary** (`tools/lexicon_extra.tsv`, `tools/lexicon_words.tsv`): 104 everyday words tried in Greek, Russian, English, Georgian; 5 entries added, 6 entries found now by an everyday synonym, the English search put right.
5. **Open**: stage A06 (morphology) of 21 works. The 237 differences between the programs and the cards of the changed sections were read one by one (`morph_read_2026-12-29.tsv`: 234 right, 3 with a gender the sentence does not decide), but the decisions are not entered in the journal: that, and the acceptance of the present Morpheus version for six works, waits for the owner's word.

## Second part, 29 December 2026: audit of A06, marks of the infinitives, the base of Lemming

All reading by AI (Claude; the audit of the 237 lines by ChatGPT); no person has checked it. Decisions of the owner are named as his.

1. **Stage A06** passes for all works. 237 decisions with their own reasons (`morph_read_2026-12-29.tsv`, audit `a06_audit_2026-12-29.tsv`). Morpheus 6d7057ed1d8f and Lemming f6e8355b6363 accepted for Crito, Protagoras, Gorgias, Symposium, Statesman, Memorabilia on the owner's word (`sources.json`). Against their last valid run (25 December) the six have 154 new differences, none of them from the bases: 38 at a word whose card had been corrected since, 116 in a section with another corrected card. They were read one by one (`morph_read2_2026-12-29.tsv`) or carried over where word, card and difference are the same.
2. **Marks**: 215 art_inf, hoste_inf, prin cut to their key word (`infinitive_marks_2026-12-29.tsv`); 41 joined infinitives found beside them and 138 from a list of 781 marked (`infinitives_joined_2026-12-29.tsv`). Governing words of 18 of them corrected, a few more in the control readings.
3. **Twelve sections** that had lost their confirmation read again (`coverage_sections_2026-12-29.tsv`).
4. **Cards**: Alc. 122c reflexive; Mem. 4.2.20 πότερον the pronoun (owner; reader N13 agrees: 4.2.19 asks the same with πότερος), the particle beside it; Cyr. 8.1.42, X. Smp. 4.43 with the masculine as the other reading; οὔ θ’ under οὔτε (11); ἀφθόνως under ἄφθονος; single corrections of the control readers N1-N13.
5. **Alternatives**: the register is right (298 corrected, 68 kept, 38 refused, 33 put off, 3 open).
6. **Proposal, not entered**: `proposal_word_classes_2026-12-29.md`. perc: the search of 28 December went up to 18 words; δῆλος, φανερός εἰμι are not collected.
