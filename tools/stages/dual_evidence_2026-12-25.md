# The dual of nouns and adjectives: evidence only from places that were read (branch `nominal-evidence-dual`, 25 December 2026)

Task of the owner, 25 December 2026: close the question of the dual from TODO 44. All reading is by AI. **No word form was changed**; one card of a study book was corrected (§4).

## 1. What was wrong
The dual has two forms for five cases. The automatic parse of GLAUx chooses among the cases, and often wrongly. Every dual of a noun, adjective or numeral of GLAUx (without δύο and ἄμφω: cards of the site prove their cases, and their unread parses no longer count) that has a form of our tables was read, 219 places, without showing its tag to the reader:

| tag of GLAUx | right | another case | not a dual | open |
|---|---|---|---|---|
| genitive | 80 | 27 | 0 | 2 |
| dative | 7 | 5 | 0 | 1 |
| nominative | 33 | 3 | 2 | 2 |
| accusative | 45 | 6 | 5 | 1 |

So the first question was only half of it: nominative and accusative have the same fault. "Not a dual": a dative singular that lost its iota in the source: Isoc. διανοία, ὁμονοία, ὠφελία, Lys. χρόνω, ἔργω (all for -ᾳ, -ῳ). Hand annotations are wrong too: δυοῖν μηνοῖν, Dem. 50.10 and Xen. Hell. 1.1.24, is a genitive of measure (μηνοῖν refused as a dative; δύο has other proof), and δυοῖν in Hell. 1.5.19 περιτυχὼν δυοῖν τριήροιν is a dative.

## 2. The rule now
- No automatic parse of a dual counts in any case, and no unread card of the site; an older confirmation of the form does not help it. A sentence annotated by hand counts unless it was read and refused (`noun_evidence.py`, `adj_evidence.py`, `pron_evidence.py`).
- A place that was read counts for the case and gender that its sentence shows, whatever the parse says: `tools/dual_read.tsv`, 229 lines, each with place, tag, ground and reader. Lines without a cell (open, not a dual) prove nothing.
- The evidence for one case is none for the other: θεός dat. rests on Xen. Lac. 13.3, not on the genitives.
- Nothing was changed in the tables to suit a tag.

## 3. What changed
Marks of 66 words: 55 nouns, 10 adjectives, σύ.

| before → now | nouns | adjectives | σύ |
|---|---|---|---|
| automatic → read and confirmed | 39 | 7 | 3 |
| automatic → model (nothing left) | 14 | 10 | 0 |
| model → read and confirmed | 16 | 7 | 0 |
| checked → model (μηνοῖν dat., παγκρατιαστά nom.) | 2 | 0 | 0 |
| study book → ancient text (ὀβολοῖν dat.) | 1 | 0 | 0 |

No dual rests on an automatic parse any more. Examples: πολίταιν, πύκταιν, ψυχαῖν, σκελοῖν, ἀνδροῖν are datives where the parse has genitives; οἰκίαιν (Laws 775e) is a genitive where it has a dative.

## 4. The cards of the site
All 154 genitives and datives of nouns, adjectives and numerals were read as well (134 blind by the readers, 20 of ἄμφω and δύο in cells with a proof already, by the coordinator), and 40 of the 164 other duals (without δύο) drawn at random. One card was wrong: Rouse 102.6 περὶ σκελοῖν δὲ κνημίς is a dative (armour round a part of the body; two readers), corrected. The site allows one place where the sentence leaves both cases: Prot. 337a ἀμφοῖν τοῖν διαλεγομένοιν (with ἀκροατάς or κοινούς), and in Tht. 203c ἐπὶ δυοῖν one reader preferred the genitive, the other left it open. Neither card was changed; no mark rests on them alone.

## 5. The reading
Five readers, each a fifth, without the tags. A second reader, apart, got every place that disagreed with its tag, every place on which a mark now depends, and the 10 duals of σύ: 172 (155 of GLAUx, 7 cards of the site, 10 of σύ, which the reviewer read as the other reader). These two never named two different cases. In three places one named a case and the other left it open: Dem. 56.44 ἀγκύραιν (ἐπί with ὁρμεῖν), Lys. 212d φίλω, Tht. 203c δυοῖν (a card of the site, §4); the first two do not count. Open and not counted: Thuc. 4.8.6 νεοῖν, Xen. Hell. 6.4.17 ὑπολοίποιν, Dem. 56.44 ἀγκύραιν, Lys. 212d φίλω, and Euthd. 271c τὼ παγκρατιαστὰ ἀδελφώ: accusative by sense, but an earlier reader took it as the subject of ἐγενέσθην, and that is not excluded.

An independent reviewer (Claude, AI) then read every place on which a changed mark rests and decided no other case. He found: the older confirmations of παγκρατιαστά and φίλω that let a parse through; ἑτέρω, Rep. 614d κατὰ δὲ τὼ ἑτέρω, tagged as a pronoun and therefore missed (neuter accusative, now counted); missing checks of the journal. All corrected, with tests.

## 6. TODO 45, closed
A fourth reader got the five places with the question "does the syntax require the adjective, the noun, or allow both". The answers stay open. The task is closed, the ambiguity is not: every such place stands in the permanent journal `tools/open_readings.tsv` with both arguments, and the row is taken out of TODO:
- Dem. 24.75 ἄνανδροι καὶ δοῦλοι: a predicate among adjectives; style favours the adjective, the noun is as grammatical. Open.
- Laws 665c ἐλεύθερον καὶ δοῦλον: beside ἄνδρα καὶ παῖδα both an attribute and an apposition. Open.
- Laws 875d νοῦν οὐδενὸς ὑπήκοον οὐδὲ δοῦλον: ὑπήκοον speaks for the adjective, ἄρχοντα for the noun. Open.
- Tim. 21e θεὸς ἀρχηγός τις: feminine by Νηίθ / Ἀθηνᾶ; attribute, predicate or apposition. Open.
- Rep. 411b σκληροῦ: the adjective is certain; the gender is not shown by the form (neuter of τι θυμοειδές is preferable, σίδηρον is only the comparison). Counted without a gender.
These places prove nothing for the noun nor for the adjective; no mark changes.

## 7. Last remarks of the audit before publication
- **A reading against a hand annotation.** The counts of GLAUx were kept by form and tag, so a refusal struck the whole form. Now the reading decides word by word: `tools/dual_att.json.gz` (`noun_attest.py --duals`) lists the 780 duals of GLAUx with their word ids, 55 of them annotated by hand. A hand annotation whose word has a line in `dual_read.tsv` is taken from the count, that one alone; the other words of the same form and tag stay. The older journals (`noun_`, `adj_`, `pron_evidence_read.tsv`, `_fixes.tsv`) no longer decide about duals; every word they name has its line in `dual_read.tsv` (275 lines, 46 new). Marks changed: 0.
- **The journal is checked against the source**: each line names the word id; form, place, tag and lemma must be those of this very word, and no word is read twice (`noun_evidence.dual_bad`). All 229 older lines were found in the source; 14 of them speak of two equal forms in one section and are told apart now.
- In the course of it a wrong reference in this report was corrected: `0059-020 212d` is the Lysis, not the Symposium; and Tht. 203b is 203c.
