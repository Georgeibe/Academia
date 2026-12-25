# Comparatives and superlatives, first part (branch `nominal-comparison-1`, 25 December 2026)

Task of the owner, 25 December 2026: inventory of all comparatives and superlatives; tables and audit for about the first half of the lemmas, irregular ones first. All reading is by AI. Not touched: -τέος, syntax at large, study books, translations. Nothing of the Greek texts was changed.

## 1. Inventory
| | adjectives | adverbs | together |
|---|---|---|---|
| words | 5,394 (3,076 comparatives, 2,318 superlatives, crasis included) | 2,942 (1,777 and 1,165) | 8,336 |
| lemmas | 475 | 151 | 517 |

The first list, 5,363, was the adjectives without crasis; 26 adjectives and 8 adverbs had no degree on the card before (§4), 6 words stand in crasis.

- **Formations**: 669 different comparatives and superlatives: 327 in -τερος, 298 in -τατος, 21 in -ων, 21 in -στος. 22 of them had a table before (as the table of κρατύς, ἐλαχύς, πρότερος …), 647 had none: the card of μείζων showed the table of μέγας, in which μείζων does not stand.
- **Models, by lemma**: irregular and suppletive 26; -αίτερος 7; -ίστερος 6; -ούστερος 3; other 6; -έστερος 91; -ύτερος 15; -ότερος 164; -ώτερος 157; adverbs only 42.
- **Without a table of the positive**: 23 lemmas, because the positive is a noun or an adverb or does not occur (πρέσβυς, πένης, κλέπτης, μάλα, ἐγγύς, πλησίον …).
- **Every word against the table generated for it** (all of them): all adjectives stand in the cell of their parse but two lawful ones, Gorg. 484b ὑπερτάτᾳ (Pindar) and Phdr. 240b ἡδίστοισιν. So the morphology of these cards has no mechanical error.

## 2. What was made
- 258 lemmas (`tools/degrees.tsv`): groups irregular to -ύτερος, all adverbs without an adjective, and the 64 most frequent of -ότερος. They hold 7,408 of the 8,336 words. 350 tables, 178 adverbs, 19 links.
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
| study book only | 83 |
| dictionary only | 16 |
| model | 8,634 |

## 4. Corrected cards
- Degree missing: ὕστερος 15, ὕστατος 7, κύντερον (Phd. 94d), περαιτέρω and προσωτέρω (Rouse).
- Wrong lemma: κρατίστης (Cherny 74.4) → κρατύς, ἁπλουστέροις (Rouse 56.26) → ἁπλόος, φίλταθ’ twice (Rouse 82) → φίλος, with its degree.
- Found by the review (§5): ἐπιμελέστερον (Rouse 84.2) is an adverb, λῷον (Rouse 59.8) accusative, φέριστε (Phdr. 238d) a superlative; πλειστάκις twice, πλεονάκις three times, ἐλαττονάκις once without degree.
- Every published section of the corpus with a changed card was read again whole by a third reader. Small corrections followed: marks in Anab. 1.5.14, Cyr. 4.2.13, Prm. 147d; members in Apol. 18b and 24b, Grg. 488a, Tht. 148a; Phd. 85d τούτου is masculine (λόγος).
Each is declared in `tools/stages/token_changes.tsv`.

## 5. Reading and controls
- The first 349 tables by two readers apart, with 24 planted errors (accent, -α/-η, ο/ω, neuter): both found all 24. They agree with every other table; one asked about στενωτέρα (Cyr. 6.3.3), which is the reading of the text.
- Neuter or adverb: 174 places (114 suspected, 60 at random) by two readers apart. In 152 both agree with the card. In 18 (πλέον, μεῖον of measure) both prefer the adjective: a question of rule, not of the place (TODO 46). Lach. 181e βέλτιον, Prm. 140e πρεσβύτερον (case) and Cyr. 1.6.18 ἄριστα stay as they are, one reader against the other; Cyr. 4.2.36 πλέον, both for a nominative, belongs to the same question.
- A third agent checked links, meanings and sources against LSJ: 16 remarks, all looked at. One was an error of the coordinator: the neuter of μάσσων is μάσσον, as the site had it.
- `tools/test_degrees.py`: 89 cases, among them comparative against superlative, adverb against neuter, one word of a positive against another, elision. Browser test: the way ἄριστος → βελτίων → ἀγαθός → κρείττων, the marked form, μᾶλλον without a table.

- **Independent review of the branch**: ten remarks, nine led to corrections: a card of πρῶτος without degree opened πρότερος; elided and enclitic forms opened another word of the same positive, or were not marked; φέρτατος could not be reached; πλειστάκις and λωΐων had a false "positive"; the noun entries (πρέσβυς) did not show their degrees; positive adverbs lost their mark; three groups of cards (§4). The errors of display have cases in the browser test. One remark was left: the note on πρᾶος.

## 6. Left
259 lemmas, 928 words (TODO 34); three questions of rule for the owner (TODO 46); 607 forms on unread automatic parses (TODO 44).
