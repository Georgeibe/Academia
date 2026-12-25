# Verbal adjectives in -τέος (branch `verbal-adjectives-audit`, 25 December 2026)

Task of the owner: raise the inventory of the adjectives in -τέος again (before: 148 tables, 118 words only in the neuter singular) and decide verb by verb which of them has a personal construction. **All reading is AI review; no person has checked it.** The Greek of the texts was not changed.

## 1. Result
- 177 words, 515 cards (489 words of Plato and Xenophon). τεός (possessive) had been counted by mistake; ten words stood under a headword in -τέον, one of them twice (ἐπιτρεπτέον beside ἐπιτρεπτέος): now one headword -τέος on every card (eight entries in -τέον without any card stay in the lexicon file, unseen by the reader).
- `tools/verbal_adjectives.tsv`: one line a word with its verb, the government of the verb, the construction and the ground (LSJ and our texts):

| construction | words | table |
|---|---|---|
| personal, a form is found (φευκτέος, ποιητέα …) | 66 | three genders |
| personal possible: the verb takes an object in the accusative, no personal form is found | 73 | three genders; the page says that they are a model |
| none: the verb has no object in the accusative in any voice | 18 | neuter only (-τέον, -τέα where a text has it) |
| open: the accusative belongs only to another sense or voice of the verb, or is rare, cognate or of the way | 20 | neuter only; the page says that the question is open |

- Tables: 127 with the same forms as before, 41 changed, 9 under a new headword. Marks of evidence over all cells: a 211, u 53, d 47, s 3, g 3,936.
- **That a form is missing from our texts is no reason for "defective"**: 73 words keep their whole table for that reason, against the 118 that had been listed as suspects.

## 2. Grounds
Read directly: Smyth 2149–2152 (Alpheios) with 358 and 425 c; Goodwin, *Moods and Tenses* 920–923; the grammar at dcc.dickinson.edu (§§352–354, 596); LSJ under the verbs (digital text). What they say, in short: the personal construction (φευκτέος ὁ κίνδυνος) is passive and belongs to verbs with an object in the accusative; the impersonal one (-τέον, -τέα ἐστί) is active in sense, is open to every verb and keeps the case of the verb; agent in the dative, with the impersonal also in the accusative. The rule for this site: EDITORIAL.md §15, rule 13.

## 3. Reading and controls
- 489 places by two readers apart (three packages each, 48 planted errors, **all 48 found**): both impersonal 349, both "either is possible" 92, both personal 34, other 14 (judged one by one; what stays in doubt is in `tools/open_readings.tsv`).
- 178 words by two readers (construction and meanings in three languages; 10 planted wrong meanings for each, all 20 found): both found 63, both possible 76, both none 27, both in doubt 8, differing 4. The register follows LSJ and the texts, not the vote.
- A third reader read the eleven sections whose cards were changed (7 members and one participle beside them; three of the seven entered, the four at Smp. 8.39 left as three readers had decided on 24 December).

## 4. Errors found and put right
- Three cards from accusative to nominative (An. 1.3.11 σκεπτέον, Mem. 2.6.1 ἀφεκτέον, Prt. 338e ποιητέον: impersonal beside δοκεῖ … εἶναι).
- Five members (Ap. 21e ἰτέον, Tht. 167d ἀνεκτέον, φευκτέον, διωκτέον, Mem. 2.6.1 ζητητέον) and a participle (X. Ap. 27 δακρύοντας).
- Invented masculines and feminines taken away from the words without a personal construction; full tables given back where the verb takes the accusative.
- Meanings of 37 words by LSJ in English, Russian and Georgian (among them "to be …" of words that are only impersonal); 72 headword lines.
- `tools/adj_lemmas.tsv` was partly not in Unicode form NFC: GLAUx did not find such words. Normalised; 60 words had not been looked for at all.
- On the page more than one cell was marked (nominative, accusative and vocative of the neuter are alike): now only the cell of the parse. A note under the table names the verb, the construction and the case of the object.

## 5. Tests
`tools/test_verbal_adjectives.py` (positive and negative cases of every rule, and the real data), five cases in `tools/test_browser.py`.

## 6. Limits
- 20 words open (`tools/open_readings.tsv`); four places where personal and impersonal cannot be told apart.
- 92 places "either is possible": a neuter subject beside -τέον leaves the choice free; the card says neuter, which is right in both.
- Member n or p without ἐστί: older cards have both; not made uniform (rule for new readings in EDITORIAL.md).
- The model cells of the 73 words are models. Forms on automatic parses (mark u): TODO 44.

## 7. Independent review (an AI agent that had not taken part, 25 December 2026)
24 remarks, each checked against LSJ and the texts by the coordinator before anything was changed.
- **Decisions changed**: ἀποστατέος, ἀνδριστέος, ἀφεκτέος from "none" to open, ἀπολειπτέος, ἀπορρητέος, ἀπαλλακτέος from "possible" to open (one rule for the sense and the voice of the verb, now in the head of the register); προσεκτέος from possible to found (LSJ, Vettius Valens); εὐλαβητέος, συγγνωστέος from found to possible.
- **Evidence refused**: Th. 1.118.2 ἐπιχειρητέα and X. Hier. 2.10 φυλακτέον are impersonal, though GLAUx has them as feminine and masculine; Pl. R. 387c ἀφαιρετέα is a neuter plural. All other places of GLAUx for the masculine and feminine of these words were read once more: right.
- **Meanings**: "to be …" added to 14 words with a personal construction; ἐπιστατητέος (+ gen.), ἀπολειπτέος ("stay behind"), ἐατέος, ἐξελεγκτέος put right.
- **Note on the page**: the one who must also in the accusative; Georgian and Russian terms.
- **Tests**: the browser test compared only the first marked cell and would not have seen the old fault; "found" passed with any mention of LSJ. Both are strict now. A card without a parse, a form in -τέον under its verb and a plural -τέα without evidence are errors.
- Not followed: nothing was refused; two remarks (unused lexicon entries, behaviour when the data file does not load) left as they are, without effect on the reader.

## 8. Conditions of the owner before the publication (night of 25 December 2026)
- **Nominative beside δοκεῖ … εἶναι** (An. 1.3.11 σκεπτέον μοι δοκεῖ εἶναι, Mem. 2.6.1 ἀφεκτέον δοκεῖ σοι εἶναι, Prt. 338e ἐδόκει πᾶσιν οὕτω ποιητέον εἶναι). Smyth 2152: "The impersonal verbal stands in the neuter nominative"; 1983: δοκῶ is regularly personal; 1973: with the same subject the predicate stays in the nominative; 1975: the accusative belongs to an infinitive with a subject of its own. There is no such accusative in the three places. Parallels in GLAUx (183 works searched for -τέος within seven words of a finite form of δοκέω with εἶναι): where the ending shows gender and case the word is nominative: Th. 5.15.1 ποιητέα … ἡ ξύμβασις, Th. 1.118.2 καθαιρετέα ἡ ἰσχύς, [Pl.] Amat. κινητέος … ὁ φιλογυμναστής; so also Phd. 104 προσαγορευτέα εἶναι (ἡ τριάς) on the site. (Th. 6.25.2 μεταπεμπτέας εἶναι depends on a verb of saying and is accusative.) Of the -τέον of this kind GLAUx tags 18 as nominative and 5 as accusative, two of these in sentences annotated by hand. **Against**: δοκεῖ "it seems good" can also be taken as impersonal with the infinitive as its subject (Smyth 933 a, 1985), and then the case of a predicate without a subject cannot be shown. The form -τέον is the same in both cases, so the nominative here is a reasoned convention and not a proof. The other places of the site with δοκεῖ, ἔδοξε, ἔοικε, κινδυνεύει … -τέον εἶναι (An. 3.3.8, 4.1.2, 4.5.1, 5.3.1; Gorg. 499e; Meno 86e, 87d; Smp. 217c …) had the nominative already.
- **ἥττοσι**: the entry in `tools/adj_evidence_read.tsv` (0059-031 77c) is right: Plato, **Timaeus** 77c οἱ κρείττους τοῖς ἥττοσιν ἡμῖν τροφήν, dative plural masculine (ἡμῖν), the comparative of the group ἥσσων, with movable ν. Only the message to the owner had called the place Gorg. 77c; no file had. ὑστάτου: 0059-005 422c is the Cratylus.
- **The 26 cards of the study books** (Cherny 13, Rouse 8, White 4, Yanzina 1) read in their sentences by two AI readers apart, with four planted errors for each, all eight found. Headwords and parses of all 26 are right. Both readers, each alone, took offence at Cherny II 114.10 Νῦν οὐ μελητέον, ἀλλὰ δραστέον: the printed page (p. 145, image looked at) has **οὐ μελ-λητέον** over the end of the line, "one must not delay but act". The site had lost a λ; text, headword (μελλητέος, from μέλλω, LSJ μελλητέον) and meanings are corrected, μελητέος is no word of the site any more. In the sentence before it ἄν ποτε has its acute again, as printed. Two places are open to both constructions without effect on the card (Cherny 78.10 πρακτέον … οὐδέν; White 73.9 πάντα ποιητέα).

