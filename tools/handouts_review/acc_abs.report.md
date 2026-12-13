# acc_abs — Accusative absolute: review report

Resumed review. The handout already contained earlier corrections; I re-checked everything from the start. All 20 quotations were checked against GLAUx and, for Xenophon and Plato's Apology, against the site's own texts in /home/claude/academia/data. They are verbatim (accents, breathings, elision and crasis are correct). The one mismatch the checker reported, Mem. 1.3.2 τἀγαθά, is only a GLAUx tokenisation artefact ("τα- τἀγαθὰ"). The site text matches the handout. All refs are correct. For Crito 46a, the sentence begins at 45d, but the quoted part is all in 46a.

## 1) Errors found and fixed
- Ex. 6 (Xen. Cyr. 5.1.13), lit.ru: «как воровать будучи не необходимым» (ungrammatical) → «как (при том, что) воровать не необходимо».
- Ex. 7 (Xen. Symp. 1.11), lit.ru: «как будто это предписанным им кем-то высшим» (ungrammatical) → «как будто это (было) предписано им кем-то более сильным». Added a note to the ἐπιτεταγμένον part (en/ru/ka). Smyth 2078 and Goodwin GG 1900 § 1570 quote this passage with the variant προστεταγμένον, and they treat it as a participle with its own subject (τοῦτο) after ὥσπερ. The site text reads ἐπιτεταγμένον, so g is unchanged.
- Ex. 12 (Pl. Symp. 189c), lit.ru: «нужно делать» did not render γίγνεσθαι → «при том что нужно, чтобы (это) происходило больше всего».
- Ex. 14 (Lys. 30.2): the parts role for τεττάρων μηνῶν was attr → adv. It is a genitive of time within which, as r already had it for μηνῶν.
- Ex. 16 (Dem. 35.52): r for Ἀθήνηθεν was iobj → adv (an adverb of place). The card lemma is fixed too (see 4).
- Ex. 18 (Isoc. 8.9): r for ῥηθέντων was ipred → adv. τῶν ῥηθέντων is a substantivised participle and the noun of the prepositional phrase ἐξ ἁπάντων …, so it is not the verbal core of a construction.
- Cards: see 4.

## 2) Theory changes
- "What it is":
  - "δεῖ → δέον (also χρεών)" → "… (also χρεών, contracted from χρεὼ ὄν)" in en/ru/ka. Smyth 2076 C lists χρεών as χρεώ + ὄν. Without the note, χρεών read as if it were a participle of δεῖ.
  - The reason for the accusative was "since there is no noun that could stand in the genitive". It now follows the sources: a genitive (δέοντος, ἐξόντος) would not show that the participle is impersonal, because the masculine and neuter genitives are identical; origin probably an internal accusative, developed partly through apposition. Sources: Smyth 2077; KG II § 487, 2 (pp. 87–88). Changed in en/ru/ka.
- "See also":
  - KG "§ 488, 3 c–d" → "§ 488, c–d". The OCR of § 488 shows no paragraph 3: c. "Accusativus absolutus" and d. "Accusativi absoluti" (pp. 95–96) are sub-items of the section. The claim itself is verified ("dem absoluten Genetiv im wesentlichen gleichsteht").
  - Added Smyth § 2728 (οὐ for a fact, μή for a condition) and CGCG 52.34 (context decides the reading; several nuances possible) and 56.17 (usually οὐ, μή with a conditional nuance). These support the existing sentences on the shade of meaning and on the negative.
- All other references were verified and kept:
  - Goodwin 1879 § 278, 2 with Note (p. 302) and § 277, Notes 2–3 (pp. 301–302)
  - Goodwin GG 1900 §§ 1569–1570 (p. 337)
  - Goodwin MT §§ 851–854 (pp. 338–340; § 852 cites Cyr. 5.1.13 = "v. 1, 13"; § 854 cites An. 4.1.13)
  - Smyth 2076–2078
  - KG II § 487 (pp. 87–89; with Hdt. 5.49, Th. 5.14, Lys. 30.2, Isoc. 12.67, Crito 46a)
  - Янзина урок 27 § 3, с. 204–205, and § 8.2, с. 255–256
  - Начальный курс II, урок 56, п. 3, с. 197, and III, с. 75 (Anab. 3.1.14)
  - CGCG 52.33 (p. 626)
- Claims in the intro checked against the sources:
  - the list of participles
  - "aorist rare except δόξαν, τυχόν" (Smyth 2076 N.)
  - logical subject usually an infinitive or a clause, rarely a neuter pronoun (KG § 487, 1–2; Smyth 2078 a)
  - first attested in Herodotus and Attic prose
  - the passages Xen. Hell. 1.1.36 (δόξαντος δὲ τούτου) and Isoc. 18.21 (ἑώρα μεταμέλον τῇ πόλει), both checked in GLAUx

## 3) ChatGPT remarks
- Xen. Anab. 3.1.14 ἐξόν = acc. sg. neut.: **accepted**. The card already had it from the earlier pass, and the analysis agrees (Smyth 2076; Goodwin 1569).
- Xen. Cyr. 5.1.13 ὄν, ἀναγκαῖον = acc. sg. neut.: **accepted**. Both cards and the parts were already corrected. τὸ was also corrected to acc. In an accusative absolute the neuter predicate goes with the accusative participle (Smyth 2076 C cites this very passage).
- Pl. Symp. 189c δέον = acc. sg. neut.: **accepted** (already on the card; 2nd δέον-example).
- Isoc. 8.9 δέον = acc. sg. neut.: **accepted** (already on the card).

## 4) Card fixes
3 new lines appended to acc_abs.fix.tsv. The existing 15 lines were checked and are all correct; none were removed.
- ex 9 οἷόν (in οἷόν τε ὄν 'possible'): relative pronoun → adjective: accusative singular neuter.
- ex 10 οἷον ('for instance'): relative pronoun → adverb.
- ex 16 Ἀθήνηθεν: lemma Ἀθῆναι → Ἀθήνηθεν (parse adverb).

## 5) Unresolved or disputed points
- In ex. 1, 2, 4, 11, 12, 15, 16 and 18 the infinitive that is the logical subject of ἐξόν/δέον/παρέχον etc. is tagged ipred (following the role rules). In ex. 6 the articular infinitive τὸ κλέπτειν is tagged isubj, because there ὄν is the verbal core. Both follow the analysis in the parts; I left them as they are.
- Ex. 7: the reading ἐπιτεταγμένον (site text and GLAUx) differs from the προστεταγμένον quoted by Smyth and Goodwin. The note added in the parts covers this.
- Ex. 10 ὑγιεῖς (r = attr) is a predicative adjective with ἀπῆλθον. "attr" (обособленное определение) is acceptable, so I left it.
- KG page numbers come from OCR running heads ("gg", "39" = 88, 89). The table of contents confirms § 487 begins on p. 87.

## 6) Open points settled (13 Dec 2026)
- Infinitive with ἐξόν/δέον etc. tagged ipred, articular τὸ κλέπτειν (ex. 6) isubj — KEPT: follows the role rules (bare infinitive = verbal core; in ex. 6 ὄν is the core and the articular infinitive is the accusative "subject" of the absolute); parts describe both.
- Ex. 7 ἐπιτεταγμένον vs Smyth/Goodwin προστεταγμένον — KEPT: site text and GLAUx read ἐπιτεταγμένον; the note in parts already records the grammars' reading.
- Ex. 10 ὑγιεῖς r = attr — KEPT: predicative adjective with a non-copula verb; no separate role code, attr (обособленное определение) is the site's usage for such words (μόνος, ὑγιεῖς).
- KG page numbers from OCR running heads — KEPT: checked kuehner_gerth_2.txt: § 487 starts under running head "gy" (= 87), next heads "gg" (88) and "39" (89); pp. 87–89 correct.
