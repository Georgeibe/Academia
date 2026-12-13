# acc_ext — Accusative of extent (time and space): review report

All 20 quotations were checked against GLAUx (all are exact). The 8 examples with anchors were also checked against the site texts (Anabasis, Cyropaedia, Apology): all match. Refs and anchors are correct. Every example shows the construction, and the rel labels fit.

## 1. Errors found and fixed
- **Ex. 4, Xen. Anab. 5.8.24, parts `διδέασι`** (en/ru/ka). Before: "of δέω ‘bind’". After: "of δίδημι, a rarer by-form of δέω ‘bind’". Reason: διδέασι is a form of δίδημι. The card already has lemma δίδημι, and the site's Anabasis text and lexicon also use δίδημι, so the analysis contradicted the card.
- **Ex. 4, tr.ka.** Before: "ღამით დააბით, დღისით კი გაუშვით" (imperative). After: "ღამით დააბამთ, დღისით კი გაუშვებთ" (future). Reason: the Greek has futures (δήσετε, ἀφήσετε), and en ("you will tie up") and ru ("будете … связывать") use the future.
- **Ex. 12, Pl. Phdr. 229c, parts `δύ’ ἢ τρία στάδια`** (en/ru/ka). Before: "about 400–600 m". After: "about 350–550 m". Reason: a stade is about 178–192 m, so 2–3 stades come to about 355–575 m.
- **Ex. 16, Lys. 24.6, parts `τρίτον ἔτος τουτί`.** Added: with the perfect πέπαυμαι, the phrase also tells how long the situation has lasted. Source: Smyth § 1585 classes this passage under (a) "how long a situation has lasted", while translating it "two years ago"; CGCG 30.15 gives the same passage. The handout's "two years ago" reading is kept, and both views are now shown.
- **Ex. 5, Hdt. 1.25.1, parts `βασιλεύσας`.** Added "(so-called complexive aorist, CGCG 33.30)". This keeps the aspect explanation in line with the rest of the site: the aorist presents the whole period as one whole.
- **Cards (acc_ext.fix.tsv):**
  - ex. 17 ὁμοίως: "adjective" → "adverb". Lemma ὅμοιος is kept, as on the site.
  - ex. 19 ἠδίκησο: "pluperfect middle" → "pluperfect middle/passive". The meaning is passive ("if you had been wronged").

Checked and found correct:
- Ex. 14 ἐπιούσης has lemma ἐπέρχομαι, which is the site convention for εἶμι-compounds (the site texts lemmatise ἐπιοῦσα and its other forms the same way).
- Ex. 3 ἐπορεύθησαν has lemma πορεύω (site convention).
- Ex. 8 πρῶτον has lemma πρότερος (also used in the site texts).
- Ex. 6 ἐχθές has lemma χθές.
- Ex. 14 ἐδῄουν has lemma δηϊόω, as in the lexicon.

## 2. Theory changes
- **"Types" note on ordinals** (en only; ru and ka already said «уже третий день» / „უკვე მესამე დღეა“). Before: "‘the day before yesterday’ or ‘for two days now’". After: "‘the day before yesterday’ or ‘(it is) the third day now’, i.e. since the day before yesterday". Source: Goodwin 1879 § 161 N. (p. 216) and Smyth § 1585.
- **All other statements were checked and kept.** Sources:
  - Smyth §§ 1580–1587: 1583 covers the "whole period", the rare accusative in place of the dative, and διά + gen.; 1586 covers πολύ/πολλῷ and τί/οὐδέν with comparatives.
  - Smyth §§ 1609, 1444, 1447, 1539–1540.
  - Goodwin 1879 §§ 160, 2 (p. 215), 161 (p. 216), 179, 1 (p. 227) and 189 with N. 1 (p. 235). § 189 N. 1 supports "ἐν νυκτί".
  - Yanzina, lesson 13 § 2 (p. 113), lesson 16 § 3 (p. 122), lesson 25 (pp. 180–181), lesson 27 § 4 (p. 205) and p. 241. All were checked in the text and the index.
  - Начальный курс II, lesson 58 (p. 211) and III (p. 58). The page numbers are printed at the foot of the page, and both were confirmed.
- **"See also" additions** (all read in the sources):
  - Goodwin 1879 § 159 N. 5 (p. 215: the way over which motion passes).
  - Kühner–Gerth I § 410, 5 a–b, pp. 312–315, with Anm. 15–17.
  - CGCG 30.15, 30.16, 30.18, 30.28 N. 1, 30.32, 30.46, 30.54, 30.56 and 33.30.
  - Штеле § 75 (accusativus spatii). The section number comes from the book's subject index.

## 3. ChatGPT remarks
None of the remarks apply to this handout.

## 4. Card fixes
2 new lines in /tmp/rv/acc_ext.fix.tsv. There was no earlier file.

## 5. Unresolved / disputed points
- Штеле: the scan's page numbering is unclear, so only the § number is cited.
- Ex. 7 (Anab. 1.7.8): the translations say "became much more eager" for ἦσαν. This is defensible after ἀκούσαντες and is consistent in all three languages, so it is left as it is.
- Ex. 12 Ἄγρας: the card gives lemma Ἄγρα (gen. sg. f., with ellipsis of ἱερόν). This is the usual explanation, but I did not verify it in LSJ.

## 6) Open points settled (13 Dec 2026)
- Штеле cited by § only — KEPT: § 75 checked in /tmp/books/shtele_1994.txt ("Аккузатив расстояния (accusativus spatii) … протяженность в пространстве или во времени"); a § reference is enough, and no unreliable scan page number is added.
- Ex. 7 ἦσαν rendered "became much more eager" — KEPT: lit (en/ru/ka) gives the literal "were much more eager"; tr is a free rendering after ἀκούσαντες, the same in all three languages, and the point of the example (πολύ + comparative) is unaffected.
- Ex. 12 Ἄγρας, lemma Ἄγρα (gen. sg. f., ellipsis) — FIXED: verified, lemma/parse correct — LSJ s.v. ἄγρα lists "Ἄγρα, ἡ, title of Artemis at Athens, Pl. Phdr. 229c" (this passage) and "Ἄγραι, αἱ, the precinct"; ἐν Ἄγρας = ἐν (ἱερῷ) Ἄγρας. The lexicon had no entry for Ἄγρα (card gloss "district"), so an LSJ-based gloss is proposed an LSJ-based gloss in acc_ext.gloss.tsv.
