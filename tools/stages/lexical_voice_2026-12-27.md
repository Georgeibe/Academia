# διαλέγω and διαλέγομαι; one part of speech for a headword; the register of 90 places (27 December 2026, branch lexical-voice-audit-1)

All readings are AI review. No person has checked them; the Georgian above all waits for a native speaker.

## 1. διαλέγω / διαλέγομαι
Every form filed under διαλέγω in the texts, 248, read in its sentence by two readers apart (`tools/stages/voice_uses/`; strict intake). They agree on the word in all 248:

| word | places |
|---|---|
| διαλέγομαι "converse, discuss" (dialectic as a method among them) | 245 |
| διαλέγω "sort": Oec. 8.9 διαλέγειν, Mem. 4.5.11 and 4.5.12 διαλέγοντας | 3 |

No form is a true passive and none is a middle with the sense "sort", so the voice of the parse decides; the program stops if a later text has a place where it does not. The readers had no planted errors among their items, and their brief named διελέχθην as an example of a passive form with the meaning "conversed". They differ only on whether a place means dialectic or ordinary talk (Prt. 336c); that does not touch the word.
- Card, page vocabulary, table and lexicon show the word that is used; the lemma of the texts, the parse and the dictionaries are unchanged, and each word leads to the other. An aorist in -θην is said to be passive in form only.
- Principal parts: διαλέξομαι, rarely διαλεχθήσομαι, διελέχθην, διείλεγμαι (Weisman s.v.; the corpus). The table had two forms of other verbs: διείπομεν (διεῖπον; both cards of the texts, Phdr. 253c, Plt. 275a, were right already) and διῄρηντο (διαιρέω). Both are out; the missing persons are made by the model and stay grey.

## 2. Other verbs
`tools/stages/pending/voice_candidates.tsv`: 311 verbs looked at by one reader, 163 candidates (42 split, 95 nearly always middle, 26 mixed), 19 of the first priority. Nothing changed. In φέρω, ἔχω, λαμβάνω, φυλάσσω, τίθημι, ἀνατίθημι, ὑπερβάλλω, ὑποτίθημι the short meaning does not give the middle at all.

## 3. Part of speech
Cause: a lemma took the part of speech of its first word in a text, so an adjective met first in -ως was an "adverb". Corrected in the source for 105 lemmas (`tools/lemma_attr_fixes.json`), χαρίεις and ἀνδρικός among them; a test looks at all texts. Thirteen words with two real uses are open (TODO.md, row 52). The same fault had hidden 66 adverbs from the lexicon (συντόμως, δυσχερῶς, εὐμενῶς …): they are headwords now, meanings by one AI, 62 of them checked by a second (12 corrections for 6), the last four (προσποιήτως, ὑπερηδέως, ὁμόνως, φροντιστικῶς) taken from the glosses the cards had.

## 4. The sample checks of 90 places
`tools/stages/pending/sample_checks_90.tsv`: 189 findings, 165 open, 1 partly, 1 fixed (Grg. 521b, by the uses of ἔχω), 15 accepted, 7 withdrawn. Nothing was corrected. The old spelling of the translators stays (EDITORIAL.md 17, which stands in branch mtp-addendum-01). Queue: TODO.md, row 49.

## 5. Review
A separate AI reviewer read code, data and report. Corrected after it, with tests: ἀτεχνῶς had lost its examples; a text fetched by the page of a participle was opened without the two words; the head of the participle set «converse» beside διαλέγω; four adjectives had escaped the search (προσποίητος, ὑπέρηδυς, ὁμόνους, φροντιστικός); number and "same word" on the card now count the word, not the lemma. Left: ναί is an interjection, νή and μά particles (no rule yet).
