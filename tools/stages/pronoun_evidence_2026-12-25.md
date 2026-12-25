# What is found of each pronoun form (branch `nominal-evidence-pronouns`, 25 December 2026)

Task of the owner, 25 December 2026: the rules of evidence of the nouns and adjectives (EDITORIAL.md §16) for the 55 tables of pronouns. All reading is by AI. **No form was added, removed or changed** (asserted by program for all tables). Not touched: degrees of comparison, -τέος, unread automatic parses of nouns and adjectives.

## 1. The tables
36 stand in `data/prons.json`: this report. 19 more (οὐδείς, ἕτερος, ἄλλος, ἕκαστος, ὁπότερος …) stand in `data/adjs.json` (with the numerals δύο and ἄμφω) and got their evidence with the adjectives (`adjective_evidence_2026-12-25.md`). 32 of the 36 have other marks now.

## 2. What changed (forms; the dual by case)
| before → now | singular, plural | dual |
|---|---|---|
| found → checked in an ancient text | 507 | 50 |
| found → automatic parse only | 26 | 3 |
| found → study book only | 5 | 0 |
| found → model: nothing was found in this gender and case | 7 | 10 |
| found → the forms of the cell differ, each has its own sign | 18 cells | 4 |
| model → checked | 10 | 4 |
| model → automatic parse | 2 | 0 |
| model as before | 100 | 274 |

Found before, model now: ὅδε f. τώδε, τοιοῦτος m. acc. τοιούτω, τοσοῦτος m. acc. τοσούτω, ὅσος m. acc. ὅσω, τηλικοῦτος f. τηλικούτων, πότερος f. gen. ποτέρας, πόσος n. πόσοις, ὅστε m. ᾧτε, ὅς m. dat. οἷν, f. ὥ, ὅσπερ m. ὥπερ, οἷος n. acc. οἵω, ποῖος m. nom. acc. ποίω, and the feminine reflexives ἡμῶν αὐτῶν, ὑμῶν αὐτῶν, ὑμᾶς αὐτάς.

## 3. What is different in pronouns
Gender told, common or none; enclitic and stressed forms; two-word reflexives; ὅ τι; elision, crasis, -γε, -ί: EDITORIAL.md §16 and the head of `tools/pron_evidence.py`; 18 made-up cases in `tools/test_table_check.py`.

## 4. The reading
Two readers apart, 47 questions with 111 passages, among them 12 places where the corpus has another cell than the one asked. They agreed in all but one passage (Cyr. 7.5.78 ἡμῖν αὐτοῖς with a verbal adjective: left out). Then the 25 places of τούτοιν masculine and 30 more duals.
- Reflexives of two words: confirmed for ἡμῶν / ὑμῶν / σφῶν αὐτῶν, ἡμῖν / ὑμῖν / σφίσιν αὐτοῖς, ἡμᾶς / ὑμᾶς / σφᾶς αὐτούς and σφίσιν αὐταῖς, σφᾶς αὐτάς. Xen. Mem. 2.7.14 ὑμᾶς αὐτάς refused. ἐγὼ γάρ εἰμι ὁ καὶ ὑμᾶς αὐτὰς σῴζων: "it is I who save you yourselves too". The dog speaks (ἐγώ) and does the saving; ὑμᾶς αὐτάς, the sheep, is the object, so it does not refer back to the subject.
- ὥπερ (Isoc., two places) is ὥσπερ that lost its sigma in the source.
- **Dual in -οιν, σφῷν.** GLAUx calls nearly every one a dative. Of 25 places of τούτοιν masculine 22 were genitives; of 11 neuter ones 10. An automatic parse therefore proves neither case; the sentences read do (τούτοιν dat.: Dem. 27.4, Xen. Lac. 13.3, neuter Isoc. Ep. 9.19; σφῷν dat.: Euthd. 274a and others). Open: οἷν f. Laws 644c, σφῷν Laws 900c.
- Refused: ὅσῳπερ as masculine ([Dem.] 58.41, Laws 902e: neuter of measure).
- An independent reviewer (Claude, AI) then read at least one place behind every automatic parse that was left (45 forms): 7 were wrong and are refused in `tools/pron_evidence_fixes.tsv` (τοσούτω and ὅσω as duals are τοσούτῳ, ὅσῳ without the iota; ποτέρας, πόσοις, οἷστισι, ἐφ’ ᾧτε, τηλικούτων in another case or gender). For the other 38 he found no error; they keep the dotted line, because his places were not written down. They are 31 marks and 7 details (TODO 44).

## 5. Page
Each form of a pronoun cell has its own sign now; before, one sign stood for the whole cell (οὗτινος/ὅτου). A card τις or τίς of common gender marks its form in the column of masculine and feminine only; before, τι was marked with it (found by the reviewer).

## 6. Not done
- οὔτις (nom.) and ὅδε f. τῶνδε stand on sentences of the study book Rouse that may be quotations from tragedy. No edition was compared, so the mark stays "study book".
- Nouns and adjectives with a dual in -οιν that rests on an automatic parse (5 marks of adjectives): the same doubt applies, TODO 44.

## 7. Two remarks of the audit before publication
- A card of the site that was not read could prove a genitive or dative of the dual. Closed for cards as for GLAUx (study books too). The site has no such card: all its duals were read or annotated by hand. Marks changed: 0.
- ὅ τι was accepted wherever ὅ stood under the lemma ὅστις. Now ὅ and τι must stand side by side in one section, both of ὅστις, with one parse. All 311 places of the site do (256 + 17 in ancient texts, 38 in study books). Marks changed: 0.
- 17 regression cases in `tools/test_table_check.py`; 14 of them failed before the change.
