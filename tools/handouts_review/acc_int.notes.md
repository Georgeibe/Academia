# acc_int — Internal accusative (accusativus internus) — notes

## Sources actually read for the intro
- Smyth (/tmp/books/smyth.txt): §§ 1551–1556 (1554 internal vs external object); §§ 1563–1577 (cognate accusative; 1565 with adjectives incl. Pl. Apol. 22e; 1566/1568 passive incl. X. H. 4.8.1; 1570 attribute; 1572 noun omitted, X. A. 5.8.12, "too few" → § 1063; 1573 neuter adj./pron. incl. τί … χρῆσθαι X. A. 1.3.18, δεινὰ ὑβρίζειν X. A. 6.4.2; 1574 passive τοῦτο οὐκ ἐψεύσθησαν; 1576 legal phrases; 1577 dative); § 1578; §§ 1600–1605 (1605 respect partly from internal acc.); §§ 1606–1611 (1607, 1610 τί/τοῦτο, X. A. 3.2.20); §§ 1619–1622, 1629; §§ 1744, 1749.
- Goodwin GG 1879 OCR (goodwin_1879_ocr.txt): § 159 + Notes 1–5 (pp. 213–215), § 160, 2 Note (p. 215), § 164 (p. 217), § 198 (pp. 244–245). Goodwin 1900 (goodwin_gg_1900.txt): §§ 1051–1057 (pp. 223–225, from TOC), § 1076 (p. 228), § 1240 (p. 266).
- Kühner–Gerth I (kuehner_gerth_1.txt, OCR): § 410, 1–2 a–c (pp. 303–306); § 410 Anm. 5–6 (pp. 309–311; Anm. 5 cites Dem. 8,55 ἀγανακτῶ αὐτὸ τοῦτο; Anm. 6 τοῦτο χαίρω, τί); § 411, 2–3 (pp. 319–320).
- CGCG (numbers only): 30.12 (+ n. 1), 30.13, 30.14, 30.18.
- Янзина: урок 17, § 3, с. 127–128 (accusativus obiecti interni; Plat. Phil. 21a ἥδομαι τὰς μεγίστας ἡδονάς).
- Начальный курс III, с. 57 (accusativus внутреннего объекта).
- Штеле § 74 d (с. 76), f (с. 76–77).
- Existing handouts read for consistency: double_acc, acc_resp (and acc_ext keywords: ὁδὸν ἰέναι is treated there).

## Doubtful points / decisions
- Roles: neuter internal accusatives (μέγα, πολλά, δεινά, τί with χρῆσθαι, αὐτὸ τοῦτ’, ὀλίγας) are coded `obj` (ROLES2: inner/cognate accusative = obj). Purely adverbial ones (οὐδὲν βέλτιον, ταχύτερα) stay `adv`. The intro says the border is fluid (Smyth 1607 vs CGCG 30.18).
- πρὸς δημοκρατίας / πρὸς ὀλιγαρχίας (Dem. 15.17) coded `iobj` (opponent of πολεμεῖν); `adv` also defensible.
- Ex. 17 Dem. 8.55: 28 words (above the ≤25 preference); αὐτὸ τοῦτ’ could also be called an adverbial accusative of cause (stated in the analysis).
- Ex. 9 Isoc. 5.53: 24 words.
- Ex. 6 Dem. 15.17 and ex. 13 Xen. Anab. 3.1.27 start with a cut "…" to avoid GLAUx tokenisation artefacts (κα- κἀκεῖν’, τα- ταὐτῷ).
- Thuc. 8.18.2 / Xen. Anab. 1.3.18: GLAUx text has " ·"; written "·" without space (as in earlier handouts).
- Quoted only from grammars (not from GLAUx): Pl. Apol. 22e (Smyth 1565), Xen. Hell. 4.8.1 (Smyth 1566), βιαίῳ θανάτῳ ἀποθνῄσκειν (Smyth 1577), τοῦτο χαίρω (Smyth/KG illustration). Xen. Anab. 3.2.20 τοῦτο ἄχθεσθε checked in GLAUx.

## Examples admitting two readings (stated in all three languages)
- Ex. 12 Pl. Phlb. 21a τὸν βίον ἅπαντα: internal acc. of related meaning, or acc. of extent ("all life long").
- Ex. 15 Dem. 21.147 ἡλίκον: internal acc. understood with ἐξελήλεγκται (sc. ὑβρίσας).
- Ex. 17 Dem. 8.55 αὐτὸ τοῦτ’: internal acc. (KG) or adverbial acc. of cause (Smyth 1610).
- Ex. 8 Thuc. 8.18.2 πολεμούντων: imperative vs gen. pl. participle (morphological; context decides imperative).

## Authors
Pl. 5 (Apol. 19c anchored), Xen. 6 (all anchored), Dem. 4, Isoc. 3, Lys. 1, Thuc. 1. Anchored 7/20.
