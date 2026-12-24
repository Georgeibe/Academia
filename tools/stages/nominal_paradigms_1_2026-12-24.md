# Nominal paradigms, first stage (24 December 2026, branch `nominal-paradigms-1`)

By programs and AI (Claude) only; no human check is claimed. Scope: only the list `tools/stages/pending/nominal_forms.tsv`.
Not started here: the 17,773 words without a table, the 5,363 comparatives and superlatives.

## I. The list
The list of the verb audit had 512 forms, 874 words, 311 lemmas. Made again on the published state (51610f32), after the cards
corrected by the fourth verb audit: 504 forms, 864 words, 311 lemmas. Now: **8 forms, 8 words, 7 lemmas**, all with the reason why they are open.

| where the fault was | forms | words |
|---|---|---|
| the table of the word (wrong, empty, or mixed of two words) | 312 | 629 |
| none: a legitimate variant (Homer, Ionic, Doric, poets, crasis, particle, accent of the edition), `tools/nominal_variants.tsv` (171 lines, some of words found outside the list) | 167 | 204 |
| lemma of the card | 10 | 16 |
| parse of the card | 2 | 2 |
| Greek of a study text, against its printed page | 5 | 5 |
| open | 8 | 8 |
| | 504 | 864 |

A form that only differs from the table is no error of the site: of 504, a third are right as they stand.

## II. Causes that repeat, corrected at their source
- `tools/adj/gen.py`: the vocative of contracted adjectives is like the nominative (ἁπλοῦς, Smyth 290); -ιής and -υής have both -ῆ and -ᾶ, -εής only -ᾶ (Smyth 292 d).
- `tools/dual_gen.py`: the dual has the accent of the nominative plural (δρύε, ἀκτῖνε), contracted first declension -ᾶ (συκᾶ, Smyth 227), ὀστώ (Smyth 235).
- `tools/noun_gen.py`: α pure after ϊ (γελωτοποιΐας); stems in κτ have -ξι (γάλαξι).
- Tables without a generator behind them (made by hand or by an earlier program that is gone): contracted adjectives shown open
  (ἁπλόον for ἁπλοῦν); empty tables (συκῆ, names of peoples); a two-ending feminine missing; two words in one table (θάλασσα, μέλισσα, ἐλαία, ὗς, νειός);
  a false diphthong (αὔπνου for ἀύπνου, αἴδιος); lost stem (οἰκήτωρ); Ἐμπεδοκλῆς declined like Σωκράτης; a maker's note left inside a cell (ἄθροισμα).
  These were replaced whole, each with its ground: `tools/nominal_tables.tsv` (122 nouns, 88 adjectives), entered and checked by `tools/nominal_tables.py`.

The rule for plain and grey forms is that of EDITORIAL.md §16: plain only when the form stands in this very cell in a card of the site or in the Attic prose of GLAUx.

## III. Cards and Greek
18 cards (`tools/token_fixes.tsv`; reasons: `tools/stages/token_changes.tsv`): χρόνιος, πλέων accusative, πενταθλητής, Σαβακῶς, Γόριλλας (the giant), ὄρνιθα masculine,
ἀλλήλοις neuter (Sph. 250a), ὀνείρατος of ὄνειρος (Plt. 278e), ὁστισοῦν (An. 7.6.27, Cyr. 8.2.3, Mem. 4.1.1), μύριοι numeral.
Five places of the study texts read on the printed page (`tools/text_corrections.tsv`): Rouse 65.1 οἶας, 67.1 αἶγες, 79.15 ἐλατῆρι; Cherny I 40.7 πρᾷος, 45.6 αὑτῷ.

## IV. Second readers
Two AI readers (nouns; adjectives) read all 210 tables without knowing that 28 errors had been planted in them: **28 of 28 found**.
Beside these they made 48 objections (28 on the nouns, 20 on the adjectives). Followed, among others: the same second form up to seven times in a cell (βαλλάντιον, ζῷον, ξενοδοχία, ἁλιεύς,
a fault of the way the tables were made; now a test); τορῦναι, Λιξῖτα, ἀχοῖν, Ναΐ, βραχῖον; περίπλεως of two endings; the commoner feminine first
(βίαιος, πάτριος, χρήσιμος, ἑκούσιος); ἐρῆμος and γελοῖος only with the accent that the texts of the site have; three wrong references (Tht. 194c, Cyr. 8.3.7, Smyth 285, 20).
Not followed: νηί, ὑί without diaeresis (both spellings are in the texts); the dual γᾶ (regular by Smyth 227, shown grey); the headwords Ναίς and κάσας (keys of the lexicon, not cells);
ἅσμενος added only after ἄσμενος; πρᾴου beside πράου and σῴα beside σώα (a decided question of spelling, not of the paradigm); ἁθρόος as a feminine (one place).

The five changed sections of Plato and Xenophon were read once more on sheets of a third reader (main AI): all five cards stand.
Tests: `tools/test_table_check.py` (whole tables, duals, no form twice in a cell, -κτ + σι, contraction, the examples named by the owner); display looked at in a browser at 430 px.

## V. Open
- Kühner 9.7 λαγῶς, 26.8 πρᾳέσι, 26.13 πρᾳέσιν, 53.2 οἱ: the printings of 1843 and 1848 (images seen) differ from ours, which follows 1839; that printing was not found: BLOCKED.
- Kühner 74.13 προσθετάς: accent not decided.
- Cherny I 62.13 νῖνον: the page is missing in the scan. Rouse 35.1 Πλαταίαις, Pl. Tht. 178c θερμή: the printed page not seen.

## VI. Point of continuation
Next, on the owner's word: the 17,773 words without a table (personal, interrogative and indefinite pronouns make most of them), then the 5,363 degrees of comparison.
Order of the programs: `tools/table_fix.py`, `tools/nominal_tables.py`, then `tools/nominal_forms.py`, which writes the list.
