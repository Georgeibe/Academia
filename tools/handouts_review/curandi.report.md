# Review: curandi — Clauses after verbs of effort and care (verba curandi)

What I checked:
- All 20 examples against GLAUx: verbatim text, ref, anchor and context. Ex. 1, 10, 14 and 20 differ only by GLAUx artefacts ("οὔ -τε", "μή -τε", "το- τοὐναντίον", the quotation marks in Phd. 59e).
- Every r array and every ru/ka translation.
- The intro against:
  - Smyth §§ 2203, 2207–2220 (read in full), 2676 a–b
  - Goodwin MT §§ 271–279, 339–340, 348–351
  - Goodwin 1900 §§ 1352–1354 and 1372–1377 (contents p. 292)
  - CGCG 44
  - Штеле § 118 b (p. 125)
- The intro Greek in GLAUx: Pl. Meno 77a, Pl. Euthd. 295b, Pl. Euthphr. 11b, Dem. 19.92 (= Goodwin's "xix. 94").
- Overlaps with used_examples.tsv are by section only: Anab. 1.4.16, Dem. 9.61 and Phd. 59e. In each case the sentence differs from the one already used.
- The handout is consistent with purpose and timendi (verbs of caution: Smyth §§ 2220, 2224 a; CGCG 44.6).

## 1. Errors found and fixed (/tmp/nh/out/curandi.json)

| Place | Before → after | Reason / source |
|---|---|---|
| intro 4, en/ru/ka | "Only Xenophon also has ὡς, ὡς ἄν and ὅπως ἄν with the optative" → "Among Attic writers only Xenophon also has …", and a note that Smyth § 2216 also records Herodotus' ὅκως ἄν after past tenses | Smyth § 2216: "Hdt. has ὅκως ἄν after secondary tenses". "Only Xenophon" was over-general. |
| intro 1, ru | «Обычное наклонение в нём — будущее время изъявительного» → «Обычная форма глагола в нём — будущее изъявительного» | The old phrase called a tense an "наклонение". |
| ex. 9, ka tr | რომ ქალაქი აეღოთ → რომ ქალაქი აღებულიყო | The Greek is passive (ἡ πόλις ληφθήσεται): Philip's partisans worked for the city's capture. They were not going to take it themselves. |

## 2. Intro changes
Only the fixes above. Everything else was verified and is correct:
- Smyth 2209 (ὡς in Hdt./Xen.; scarcely ever ἵνα), 2203 (future in purpose clauses "in Xenophon and Andocides"), 2210 b, 2211, 2212 a ("especially in Xenophon"), 2213, 2214 (Xenophon prefers subjunctive/optative), 2215, 2218 (Phd. 59e with τελευτήσῃ), 2220, and 2676 a–b.
- Goodwin MT:
  - § 340 ("future optative … theoretically the regular form … rarely used")
  - § 274 and footnote: 41 Aristophanes, 13 Plato, 7 Xenophon, 9 Demosthenes
  - § 275 (1st/3rd persons occur)
  - § 278 ("So Men. 77 A")
- Goodwin 1900 §§ 1352–1354, 1372–1376.

## 3. Author's doubtful points — verdicts
- Ex. 1 ref "Pl. Apol. 38e–39a": **accept**. The sentence starts at 38e and the ὅπως clause is at 39a (Smyth § 2207 cites 39a).
- Ex. 7 ἥξει: future indicative, not aorist subjunctive. **Accept.** I added a card fix.
- Ex. 7 αὐτοῖς with ἔπρασσον (alternative: ἥξει): **accept**; both readings are stated.
- Ex. 11 ἐπεμέλετο under the lemma ἐπιμελέομαι: **accept** (the card already shows ἐπιμελέομαι).
- Ex. 12 πρὸς Πελοποννησίους coded attr: **accept**; adv is defensible.
- Ex. 13: cut after ὁ ἐχθρός, with the future ἀποθανεῖται mentioned in the parts. **Accept.**
- Ex. 17: Dem. 19.92 = Goodwin's xix. 94. **Accept.**
- Ex. 18 κατερεῖς: the site lexicon has καταγορεύω (headword "καταγορεύω, κατερῶ, κατεῖπον"). **Card lemma set to καταγορεύω.**
- Ex. 19 εἴσεισι = εἴσειμι (εἶμι), parsed as present: the card already does this. **Accept.**
- Ex. 20 τελευτᾷ (Burnet) vs Smyth's τελευτήσῃ: **accept**; it is stated in the parts.
- Roles: ὡς + superlative conj; μήποτε and μηκέτι adv; ἀνάγκη pnom. **Accept**, consistent with the built handouts. timendi ex. 12 οὐκέτι was aligned to adv.
- Штеле § 118 b p. 125: **accept**. In the OCR, § 118 begins on p. 124 (general part with Φοβοῦμαι, μὴ θύσῃ), and b and c are on p. 125. So timendi's "§ 118 c (pp. 124–125)" is also defensible, and no change was needed.

## 4. Card fixes / glosses
- 9 card fixes (curandi.fix.tsv):
  - οὔτε/οὔτ’ ×4 (ex. 1) and μήτε ×2 (ex. 10): lemma τε (from the GLAUx split) → οὔτε / μήτε. Both are headwords in the site lexicon.
  - ταλαιπώρως: adjective → adverb.
  - ἥξει: aorist subjunctive → future active indicative.
  - κατερεῖς: lemma κατερῶ → καταγορεύω.
- 3 glosses (curandi.gloss.tsv): Κεγχρειαί, ἀφορμάω, μηχανητέον.

## 5. Points still open
- Purpose handout: its "ὅπως ἄν goes only with the subjunctive" ignores Xenophon's ὅπως ἄν + potential optative (Smyth § 2216). curandi now states this precisely, and the two texts do not contradict each other on the future. Leave purpose as is, or add "(in Xenophon also the optative)".
- Ex. 16 ἀπαράσκευοι is coded adv (a predicative adjective of manner). This is defensible, but there is no fixed site rule for it.
- The cards were not regenerated: mkcards.sh runs git, which is forbidden here.
