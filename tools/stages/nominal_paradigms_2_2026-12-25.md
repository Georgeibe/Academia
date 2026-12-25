# Nominal paradigms, second stage: pronouns (25 December 2026, branch `nominal-paradigms-2`)

By programs and AI (Claude) only; no human check is claimed. Scope: pronouns only.

## I. Inventory first
The 17,773 “words without a table” of the first stage were mostly no lack of tables. 29 pronouns had one since December (`tools/pronouns.py`, 53,043 of 53,243 pronoun cards), but the comparison did not
read cards without a gender (ἐγώ, σύ, σφεῖς), of common gender (τις, τίς) or in the dual. What was really missing: ὁστισοῦν (183 cards), ὅσοσπερ, ὅστε, μιν, νιν, οὔτις, δεῖνα; every dual (166 cards);
the plain forms of οὐδείς and μηδείς (all grey, though they stand thousands of times); and the comparison itself. Tables that existed were kept and corrected, not made a second time: one source now, `tools/nominal_tables.tsv`; `tools/pronouns.py` is gone.

Now: **489 words without a table, none of them a pronoun** (300 adjectives, 98 nouns, 91 numerals). Every pronoun card stands in the cell of its parse, or is explained (-γε, -περ, deictic -ί, crasis, elision; epic and Ionic forms in `tools/nominal_variants.tsv`), but for one (Kühner 53.2 οἱ, BLOCKED since the first stage).

## II. The tables
55 lemmas: 36 pronouns (`data/prons.json`), 19 pronominal adjectives (`data/adjs.json`: οὐδείς, μηδείς, οὐδέτερος, μηδέτερος, ἄλλος, ἕτερος, ἑκάτερος, ἕκαστος, ὁπότερος, ποσός, ποιός, τόσος, τοῖος, τοσόσδε, τηλικόσδε, ἡλίκος, ποδαπός …). Ground of each line: Smyth 325–340, 349 b, opened; LSJ, opened.
- Only what exists: no nominative of the reflexives and of ἀλλήλων, no singular of ἀλλήλων, no dual of the reflexives and of the third person, no feminine and neuter plural of οὐδείς, no dative plural of δεῖνα, no vocative (but ὦ … ἄλλοι, in six places of the site). μιν and νιν have only their accusative.
- ἕ and σφεῖς are one pronoun and show one table. The plural of ἐμαυτοῦ, σεαυτοῦ is two words (ἡμῶν αὐτῶν). Enclitic forms stand beside the accented ones (ἐμοῦ/μου, τίνος/τοῦ against τινός/του, ἄττα against ἅττα).
- Dual: one form for the three genders in ὅδε, οὗτος, ἐκεῖνος, ὅς (Smyth 333, 333 f, 338); where our texts use the common form of two feminines (αὐτοῖν, ἀλλήλω, ἀλλήλοιν, ποίω) it stands beside the feminine one.
- Plain or grey by EDITORIAL.md §16: this very cell, in the cards of the site or in the Attic prose of GLAUx.

## III. The card
No article before a pronoun or a pronominal adjective. The card marks the one cell of its parse, not every cell with the same spelling (τούτου masculine and neuter), and of two forms in it the one of the text (σου, not σοῦ). The dual is a third table.

## IV. Cards corrected
Rouse 43.1 ἔμουγ’ ἕνεκα: genitive, not dative. Ap. 34c, Prm. 135a ὅτι μάλιστα: conjunction, as in the 112 other places. ἔγωγε, ἔμοιγε, σύγε (725 words) are recognised as ἐγώ, ἐμοί, σύ with -γε (Smyth 325 b).
Five words of the study texts corrected in the first stage were also put into `tools/parse`, where they had been forgotten.
`card_read.py` no longer asks a reader about a form that a rule or a decision already explains (`nominal_forms.settled`); three open questions were read by a third reader (main AI).

## V. Second readers
Two AI readers read all 55 tables, without knowing that 30 errors had been planted: **30 of 30 found** (16 + 14). Five doubts besides: the feminine dual of τοιόσδε, τοσόσδε, τηλικόσδε (now one form, Smyth 333 f), the reference for τηλικοῦτος, the wording for νιν: all followed.
Not checked by them: the places of the site cited for feminine duals (they had no texts; read by the main AI).
Tests: `tools/test_table_check.py` (what exists and what does not, duals, comparison), `tools/test_browser.py` (eight cards on a phone and a desktop: marked cell, no article, width).

## VI. Not done here
Possessive pronouns (ἐμός …) are adjectives and keep the article; their vocative cells (ἐμέ, σέ) come from the generator and are grey. Numerals, the 489 words without a table, the 5,363 degrees of comparison: not started.

## Two further checks before publication (25 December 2026, asked by the owner)

1. **Case names of the dual.** Of all pronouns and pronominal adjectives only ἀλλήλων has a dual and lacks a case in every number (no nominative): its row is now headed "Acc." alone; the heading is computed from the cells of the table, not written for this word.
   In the noun tables a model dual (grey) stood also beside nouns without a plural (Ἅιδης, δικαιότης, ἀνδρειότης, γῆ, νόος, ὤψ …) or without a singular (γερροφόροι, λωτοφάγοι, ἀμφιδρόμια …), and in cases that the table leaves empty (κηδεμών, τάπις, θέμις …). It is no longer shown there. A dual that is attested, or that stands in the text, is always shown. The data are unchanged: the rule is one of display (`paradigmHTML`).
2. **The one form of a cell with two.** `proForm` (js/app.js) marks in ἐμοί/μοι only ἐμοί for ἔμοιγε, ἐμοῦ for ἔμουγ’, με for μ’, ἐμοί for κἀμοί (crasis), ὅτου for ὅτουπερ, οἷστισι for οἷστισιν, ὅ τι for ὅ τι written in two words. Each rule is bound to its lemma; nothing cuts off letters in general.
   Where two forms are possible (σ’ = σέ or σε) or none is the form of the text (τοι, ἕθεν), the whole cell stays marked.

Tests: `tools/test_browser.py` (17 cards of pronouns, 5 headings of the dual, 16 cases of `proForm`, of them 6 where nothing may be chosen), seen to fail on the program before the change.
