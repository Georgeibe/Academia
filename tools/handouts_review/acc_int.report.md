# Review: acc_int — Internal accusative (accusativus internus)

I checked all 20 examples against GLAUx: verbatim text, refs, anchors, context sentences, and overlap with used_examples.tsv and the other new handouts (no overlap). I also checked the whole intro in en/ru/ka against Smyth, Goodwin 1879/1900, Kühner–Gerth I, CGCG, Янзина, Начальный курс III and Штеле, and checked the cards and roles. The handout is consistent with double_acc and acc_resp and with the new acc_ret.

## 1. Errors found and fixed (/tmp/nh/out/acc_int.json)

| Place | Before → after | Reason / source |
|---|---|---|
| intro 3 (Types table), en/ru/ka | τὴν κακίστην δουλείαν … δουλεύουσιν → τὴν κακίστην **ἄρα** δουλείαν … δουλεύουσιν | Xen. Mem. 4.5.5 (ex. 3) has ἄρα between the words. The table had dropped it without "…". |
| intro 3, en/ru/ka | καλλίστην μάχην νικήσαντες → καλλίστην **γὰρ** μάχην νικήσαντες | Isoc. 5.53 (ex. 9). The same silent omission. |
| intro 4, en/ru/ka | αὐτὸ τοῦτ’ ἀγανακτῶ (example 17) → ἀγανακτῶ καὶ αὐτὸ τοῦτ’ | The word order was inverted against Dem. 8.55. |
| intro 4, ka | „სწორედ ეს მაღელვებს“ → „სწორედ ეს აღმაშფოთებს“ | მაღელვებს means "worries/excites me". ἀγανακτῶ means "I am indignant". |
| intro 4, en/ru/ka | πόλεμος ἐπολεμεῖτο ‘war was waged’ (Xen. Hell. 4.8.1; Smyth §§ 1566, 1744) → ὁ … κατὰ γῆν πόλεμος οὕτως ἐπολεμεῖτο ‘the war on land was waged in this way’ (Xen. Hell. 4.8.1, quoted by Smyth § 1566 as πόλεμος ἐπολεμεῖτο; cf. § 1744) | GLAUx Hell. 4.8.1 reads ὁ μὲν δὴ κατὰ γῆν πόλεμος οὕτως ἐπολεμεῖτο, so Smyth's phrase is not contiguous in the text. § 1744 itself cites Pl. Menex. 243e, not Hellenica. |
| intro 4, en/ru/ka | τοῦτο οὐκ ἐψεύσθησαν → τοῦτο μὲν οὐκ ἐψεύσθησαν (Xen. Anab. 2.2.13; Smyth § 1574) | The text has μέν, and the reference was missing. |
| intro 4, en/ru/ka | ὅρκους ὀμνύναι … (Smyth §§ 1570, 1576) → also "ὅρκους ὀμνύναι: Kühner–Gerth I § 410, 2 b" | ὅρκους ὀμνύναι is in neither Smyth section. KG § 410, 2 b has "So: ὅρκους ὀμνύναι" (p. 305). |
| intro 6 (Comparison), en/ru/ka | (τοῦτο ἐψεύσθησαν, ὅσ’ ὑβρίσθην) → (τοῦτο μὲν οὐκ ἐψεύσθησαν Xen. Anab. 2.2.13, ὅσ’ αὐτὸς ὑβρίσθην Dem. 21.21) | **The negation had been dropped, which reverses the meaning** ("they were deceived in this"). Both phrases are now verbatim (they are acc_ret ex. 12 and 16). |
| intro 7, ka | πολλοὺς πολέμους πεπολεμήκατε → πολλοὺς ὑμεῖς πολέμους πεπολεμήκατε (მაგალითი 6) | ὑμεῖς had been dropped from Dem. 15.17. |
| ex. 17, ka tr / lit | მაღელვებს → აღმაშფოთებს; lit „ვღელავ სწორედ ამას“ → „აღშფოთებული ვარ სწორედ ამას“ | The same meaning error as in intro 4. |
| ex. 1, r | αὐτοὶ attr → subj | καὶ αὐτοί "you yourselves" now has the same role as καὶ αὐτοὶ … κάμοιεν in ex. 11. |

Verified with no change needed:
- All 20 Greek texts are verbatim. Ex. 8, 10, 14, 16 and 20 differ only by GLAUx " ·" → "·".
- Refs and anchors are right, and 7/20 examples are anchored.
- Every r array was checked word by word, and all ru/ka translations were read against the en.
- Context checks:
  - Mem. 4.5.5 is Socrates' inference, answered with ἔμοιγε δοκεῖ.
  - Anab. 3.1.27 has ἐν ταὐτῷ … ἦσθα before the extract.
  - Anab. 6.4.2: the subject of λέγονται is the Bithynian Thracians of the preceding sentence.
  - Isoc. 5.53 is about the Thebans (τὰ περὶ Θηβαίους).
  - Dem. 21.147 has Alcibiades as ἐκεῖνος.
  - In Euthphr. 2b the speaker is Euthyphro.
- Smyth quotes ex. 13, 16, 19 and 20 (§§ 1573, 1572). KG Anm. 5 cites Dem. 8.55. Yanzina quotes Phlb. 21a.

## 2. Intro changes
Only the fixes in the table above. I verified every citation:
- Smyth §§ 1551–1578 (texts read), 1600–1611, 1619–1632, 1744–1750, and 1063 ("too few").
- Goodwin 1879:
  - § 159 Remark and N. 1–5 (pp. 213–215)
  - § 160, 2 Note (p. 215)
  - § 164 (p. 217)
  - § 197 N. 2 and § 198 (pp. 244–245)
- Goodwin 1900:
  - §§ 1051–1057 (pp. 223–225)
  - § 1076 (Pl. Ap. 19b, Aesch. 3.181, ὅρκους T. 8.75)
  - § 1240 (p. 266)
- KG I:
  - § 410, 1–2 a–c (pp. 303–306)
  - § 410 Anm. 5–6 (pp. 309–311: Dem. 8.55, ταύτην τὴν χαρὰν χαίρω → τοῦτο χαίρω)
  - § 411, 2–3 (p. 319)
- CGCG 30.12 (incl. n. 1 = X. An. 5.8.12), 30.13 and 30.18 (n. 1: "actual adverbs in their own right").
- Янзина урок 17 § 3, pp. 127–128 («винительный внутреннего объекта или содержания»).
- Начальный курс III, p. 57 (ACCUSATIVUS ВНУТРЕННЕГО ОБЪЕКТА).
- Штеле § 74 d, f, pp. 76–77 («аккузатив внутреннего объекта (аккузатив содержания)»).
- The intro statement that the site handles ὁδὸν ἰέναι under acc_ext is true: acc_ext cites Goodwin § 159 N. 5.

## 3. Author's doubtful points — verdicts
- Neuter internal accusatives coded obj, purely adverbial ones (οὐδὲν βέλτιον) adv: **accept**. This follows ROLES2 ("inner/cognate accusative = obj") and the intro's stated border (Smyth § 1607 vs CGCG 30.18 n. 1).
- πρὸς δημοκρατίας / ὀλιγαρχίας iobj: **accept**. πρός + acc. here replaces the dative of the opponent of πολεμεῖν, so it is a required object (ROLES2). adv would also be defensible.
- Ex. 17 is long (28–30 tokens): **accept**. Both εἰ-clauses are needed to explain αὐτὸ τοῦτ’, and the long middle clause is already cut.
- Ex. 9 (24 words) and the cut openings of ex. 6 and 13 (GLAUx κα- κἀκεῖν’, τα- ταὐτῷ artefacts): **accept**.
- " ·" → "·": **accept** (existing practice).
- Phrases quoted only from grammars: **accept**, but two were corrected (see table).
  - Pl. Apol. 22e is verbatim in GLAUx (μήτε = GLAUx μή -τε).
  - Xen. Hell. 4.8.1 is now quoted from the text.
  - τοῦτο χαίρω is Smyth § 1610 / KG Anm. 6.
  - βιαίῳ θανάτῳ ἀποθνῄσκειν is Smyth § 1577.
- Two readings, all stated in en/ru/ka: **accept all four**.
  - Ex. 12 ἅπαντα: internal accusative or extent.
  - Ex. 15 ἡλίκον with ἐξελήλεγκται.
  - Ex. 17 αὐτὸ τοῦτ’: internal accusative (KG) or adverbial accusative of cause (Smyth § 1610).
  - Ex. 8 πολεμούντων is the imperative. This is the treaty formula, and its subjects are nominative.

## 4. Card fixes / glosses
- 5 card fixes (acc_int.fix.tsv):
  - κάλλιον, μεγαλοπρεπέστερον (ex. 7) and βέλτιον (ex. 9): adjective → adverb (comparative).
  - καλῶς (ex. 9): "adjective" → adverb.
  - ἐξελήλεγκται (ex. 15): perfect middle → perfect passive ("has been convicted").
- 3 glosses for empty proper names (acc_int.gloss.tsv): Νάξος, Χαβρίας, Πρώταρχος.

## 5. Points still open
- Goodwin 1900 § 1076 "p. 228": the OCR page number is missing. The page is inferred from the running heads (the even page headed [1073). It is plausible but not certain.
- Ex. 5: the analysis calls τί (with ποιήσειεν περὶ τοὺς ἀλλοτρίους) an "ordinary object" in contrast to the internal accusative. That is standard school usage, but Smyth §§ 1622/1629 would allow the thing accusative of "doing to someone" to count as internal. I left it.
- Nominative καὶ αὐτός/αὐτοί is coded inconsistently across the existing site (13 attr, 17 subj). Here both occurrences are now subj.
- The cards were not regenerated: mkcards.sh runs git in the repository, which is forbidden for the reviewer.
