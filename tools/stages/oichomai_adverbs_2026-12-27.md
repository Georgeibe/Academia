# οἴχομαι with a participle; adverbs in the lexicon (27 December 2026)

All readings here are AI review. No person has checked them; the Georgian meanings above all wait for one.

## 1. οἴχομαι + participle
Every form of οἴχομαι and its compounds in Plato and Xenophon, 110, read by two readers apart from the Greek (`tools/stages/oichomai_uses/`). Same code in 108. Fourteen places (another code, other participles, or a doubt) went to a third reader among 20 items, six of them planted with a known answer: 6 of 6 right.

| code | places |
|---|---|
| K, the participle carries the main idea (οἴχεσθαι ἀποδράντας, An. 6.3.26) | 48 sure, 3 open |
| P, the participle is a circumstance (ταῦτα ἀκούσας ᾤχετο) | 25 sure, 1 open |
| N, no participle | 33 |

The open four have no mark and stand in `tools/open_readings.tsv` (Phd. 91c, An. 7.3.47, Cyr. 5.5.4, 7.3.8). The mark is the existing idiom `oichetai_ptc` (`tools/idioms.py`), now placed from `tools/oichomai_uses.tsv` instead of a pattern: 19 marks new, 9 wrong ones out (future participle of purpose, πρεσβεύων). The study texts keep the pattern.
In An. 6.3.26 only ἀποδράντας belongs to the construction; πυθομένους and φοβηθέντας are circumstances.

## 2. ἀποδιδράσκω in An. 6.3.26: "secretly"
Well founded. Xenophon himself sets ἀποδεδράκασιν (nobody knows where they are) against ἀποπεφεύγασιν in An. 1.4.8; Goodwin and White on that place: escape by stealth, as of a runaway slave (`data/notes`); Weisman s.v. The card gloss is unchanged. Observation, not changed: the Georgian translation of 6.3.26 says only that they fled.

## 3. Adverbs in the lexicon
Cause: the card of ἀνδρείως (La. 194a) belongs to ἀνδρεῖος, so the lexicon knew only "мужественный". 281 adverbs in this position (`tools/adverbs.tsv`) now have their own headword and meanings in English, Russian and Georgian: written by one AI, checked by a second (16 corrections). The adjective and the adverb link to each other. No card, lemma or parse of a text was touched.

## Proof
`tools/test_read_uses.py` (35 cases), `tools/test_adverbs.py` (11), `ONLY_LEX=1 python3 tools/test_browser.py` (Greek, Russian, English and Georgian search).

## Review
A separate AI reviewer compared the lexicon and the search before and after: 11,555 old headwords, none lost or altered; all 28 changed marks agree with the Greek; 40 random adverbs right. Corrected after the review, each with a test that failed first: μεῖζον, πλεῖστα open the adjective first; ἀτεχνῶς comes before ἀτέχνως; «храбро» leads to ἀνδρεῖος as well; ἀτεχνῶς shows its examples. Left: the number of an adjective includes its adverb's words (DEVELOPMENT.md); TODO row 52.

## Intake of the answers
`tools/read_uses.py` takes the answers through the same strict intake as `echo_uses.py` (`take`, `fault`; report `verb_cards_2026-12-27.md`, last section): a doubled, incomplete or impossible answer is refused, for ἐπί and for οἴχομαι; 24 cases with a spoilt copy of the files. Both registers written anew are the same to the letter.
