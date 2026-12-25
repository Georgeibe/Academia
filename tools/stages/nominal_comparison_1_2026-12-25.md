# Comparatives and superlatives, first part (branch `nominal-comparison-1`, 25 December 2026)

Task of the owner, 25 December 2026: inventory of all comparatives and superlatives; tables and audit for about the first half of the lemmas, irregular ones first. All reading is by AI. Not touched: -τέος, syntax at large, study books, translations. Nothing of the Greek texts was changed.

## 1. Inventory
| | adjectives | adverbs | together |
|---|---|---|---|
| words | 5,394 (3,076 comparatives, 2,318 superlatives, crasis included) | 2,935 | 8,329 |
| lemmas | 475 | 149 | 515 |

The first list, 5,363, was the adjectives without crasis; 25 adjectives (and 2 adverbs) had no degree on the card before (§4), 6 words stand in crasis.

- **Formations**: 667 different comparatives and superlatives: 327 in -τερος, 298 in -τατος, 21 in -ων, 21 in -στος. 22 of them had a table before (as the table of κρατύς, ἐλαχύς, πρότερος …), 645 had none: the card of μείζων showed the table of μέγας, in which μείζων does not stand.
- **Models, by lemma**: irregular and suppletive 26; -αίτερος 7; -ίστερος 6; -ούστερος 3; other 6; -έστερος 91; -ύτερος 15; -ότερος 164; -ώτερος 157; adverbs only 40.
- **Without a table of the positive**: 23 lemmas, because the positive is a noun or an adverb or does not occur (πρέσβυς, πένης, κλέπτης, μάλα, ἐγγύς, πλησίον …).
- **Every word against the table generated for it** (all 667): all adjectives stand in the cell of their parse but two lawful ones, Gorg. 484b ὑπερτάτᾳ (Pindar) and Phdr. 240b ἡδίστοισιν. So the morphology of these cards has no mechanical error.

## 2. What was made
- 258 lemmas (`tools/degrees.tsv`): groups irregular to -ύτερος, all adverbs without an adjective, and the 64 most frequent of -ότερος. They hold 7,403 of the 8,329 words. 349 tables, 178 adverbs, 19 links.
- A table for each formation, not for each positive. ἀγαθός: ἀμείνων (abler, braver), βελτίων (morally better), κρείττων (stronger), λῴων (more desirable), with their own meanings in three languages (47 words; LSJ, Smyth 319 a).
- κρείττων, ἥττων, ἐλάττων, μείων, λῴων belong to other lemmas; under ἀγαθός, κακός, μικρός, ὀλίγος they are links that say so.
- πλέων has no short forms: πλείω, πλείους belong to πλείων (LSJ, Attic inscriptions).
- On the card: buttons for the positive, comparative and superlative over the table; the card opens the table of its own degree and marks its form there. Adverbs (μᾶλλον, ἥκιστα, πορρωτέρω) are listed and not declined.

Sources read: Smyth §§293, 313–324 (Alpheios and CCEL texts), LSJ under each irregular word.

## 3. Evidence of the forms
By the rules of EDITORIAL.md §16 and by degree. A new danger here: GLAUx calls nearly every adverb ἧττον, κάλλιον, κάλλιστα a neuter of the adjective; such neuters prove nothing.

| forms (cells of all genders) | |
|---|---|
| ancient text, checked parse | 1,229 |
| ancient text, automatic parse | 607 |
| study book only | 84 |
| dictionary only | 15 |
| model | 8,604 |

## 4. Corrected cards
- Degree missing: ὕστερος 15, ὕστατος 7, κύντερον (Phd. 94d), περαιτέρω and προσωτέρω (Rouse).
- Wrong lemma: κρατίστης (Cherny 74.4) → κρατύς, ἁπλουστέροις (Rouse 56.26) → ἁπλόος, φίλταθ’ twice (Rouse 82) → φίλος, with its degree.
- The 11 sections of the Anabasis, Cyropaedia and Apology touched by this were read again whole by a third reader; five small corrections of members and marks followed (Anab. 1.5.14, Apol. 18b, 24b, Cyr. 4.2.13).
Each is declared in `tools/stages/token_changes.tsv`.

## 5. Reading and controls
- All 349 tables by two readers apart, with 24 planted errors (accent, -α/-η, ο/ω, neuter): both found all 24. They agree with every other table; one asked about στενωτέρα (Cyr. 6.3.3), which is the reading of the text.
- Neuter or adverb: 174 places (114 suspected, 60 at random) by two readers apart. In 152 both agree with the card. In 18 (πλέον, μεῖον of measure) both prefer the adjective: a question of rule, not of the place (TODO 46). Lach. 181e βέλτιον, Prm. 140e πρεσβύτερον (case) and Cyr. 1.6.18 ἄριστα stay as they are, one reader against the other; Cyr. 4.2.36 πλέον, both for a nominative, belongs to the same question.
- A third agent checked links, meanings and sources against LSJ: 16 remarks, all looked at. One was an error of the coordinator: the neuter of μάσσων is μάσσον, as the site had it.
- `tools/test_degrees.py`: 88 cases, among them comparative against superlative, adverb against neuter, one word of a positive against another, elision. Browser test: the way ἄριστος → βελτίων → ἀγαθός → κρείττων, the marked form, μᾶλλον without a table.

## 6. Left
257 lemmas, regular, 926 words (TODO 34); three questions of rule for the owner (TODO 46); 607 forms on unread automatic parses (TODO 44).
