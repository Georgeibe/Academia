# curandi — Clauses after verbs of effort and care (verba curandi) — 20 prose examples

Scratch: /tmp/nhw9 (cur_ex.py, cur_intro.py, build/check scripts). Every g was checked against the GLAUx sentence
(check.py: hyphen fragments such as "οὔ -τε", "το- τοὐναντίον" and "E" markers are normalised); no passage of
/tmp/nh/used_examples.tsv or of the other /tmp/nh/out/*.json (timendi included) is reused. Technical checks: JSON, 20
examples, len(r) == len(wordtoks(g)), parts in g, en/ru/ka filled, no links, mixed_script.py check = OK.

## Authors and counts
Xen. 6 (all on the site: Anab. 4.6.10, 1.4.16, 7.3.34; Cyr. 8.1.43, 2.1.29; Mem. 3.6.16), Pl. 5 (Apol. 38e–39a on the
site; Grg. 481a, 480a; Menex. 249e; Phd. 59e), Thuc. 4, Dem. 3, Lys. 1, Isoc. 1. Anchors: 7 of 20.
Types: 1 ὅπως + fut. after a primary tense (ex. 1–6); 2 fut. ind. after a past tense (7–9); 3 fut. optative (10);
4 subj./opt. as in purpose clauses, ὅπως ἄν (11–13); 5 verbs of caution (14–16); 6 independent ὅπως (17–18);
7 verbs of commanding (19–20).

## Sources actually read for the intro
- Smyth §§ 2203, 2207–2220 (read in full), § 2676 a–b.
- Goodwin, Greek Grammar 1900 §§ 1352–1354 (independent ὅπως), 1371–1377 (pp. 292–293; § 1372 quotes Isoc. 2.37,
  Xen. Cyr. 8.1.43, Thuc. 3.4).
- Goodwin, Moods and Tenses §§ 271–279 (independent ὅπως; § 274 Dem. xix. 94, § 278 Pl. Meno 77a), §§ 339–340
  (pp. 122–124: Crito 49c, Dem. 6.25, Cyr. 8.1.43, Thuc. 3.4, 1.57, 3.70, Dem. 19.250, Isoc. 2.37), §§ 348–351
  (pp. 125–127: ὅπως ἄν, Grg. 481a; Xenophon).
- Kühner–Gerth II § 552 (pp. 372–375; An. 3.1.18, An. 7.3.34 "εἴσεισι (= Fut.)", Mem. 1.2.37, Cyr. 8.1.43, Th. 3.4,
  Th. 1.57; Anm. 2 future optative / subjunctive after a historic tense; Anm. 3 original sense 'how').
- CGCG 44.1–44.8 (44.2 uses An. 4.6.10, Th. 3.4.6, Cyr. 8.1.43; 44.5 Isoc. 7.15 two readings), 38.34. Numbers only.
- Yanzina, lesson 28, § 2, pp. 217–218 (Russian term "придаточные изъяснительные после глаголов стремления и
  предостережения").
- Начальный курс III, p. 72 (coniunctivus in object clauses after verbs of striving and care, Xen. Mem. 2.2.6).
- Штеле § 118 b (p. 125). The § number is OCR-damaged ("[ΪΪ8") but confirmed by the cross-reference "ὡς, ὅπως ἄν, 118а" in the section on ἄν (p. 118) and by the index (Косвенный вопрос 116, Косвенная речь 115);
  page markers in the OCR stand at the top of the page. timendi cites § 118 c as pp. 124–125 — a reviewer may want to
  harmonise the page numbers.
- Consistency: purpose.json ("Effort and fearing" block: ὅπως + fut., ὅπως ἄν only with subj., independent ὅπως) and
  the new timendi.json (verbs of caution: Smyth §§ 2220, 2224 a; CGCG 44.6) — no contradiction; both are named in
  "Comparison". Greek in the intro: all from the examples, except Pl. Meno 77a, Pl. Euthd. 295b, Pl. Euthphr. 11b
  (verified in GLAUx) and Smyth's own model sentence ἐπιμελοῦμαι ὅπως ταῦτα ποιήσει (attributed to Smyth § 2211).

## Doubtful points / two readings (stated in the analyses)
- Ex. 1: ref given as "Pl. Apol. 38e–39a": the sentence starts at 38e (gx.ref), the ὅπως clause is 39a (Smyth cites
  39a). Anchor apology-38.
- Ex. 7 (Thuc. 3.4.6): GLAUx tags ἥξει as aorist subjunctive — it is the future indicative of ἥκω (Smyth § 2211,
  CGCG 44.2, Goodwin § 1372 all treat it so). αὐτοῖς: dative of interest with ἔπρασσον (chosen) or with ἥξει.
- Ex. 11: the treebank lemma for ἐπεμέλετο is ἐπιμελέομαι (form from ἐπιμέλομαι); card should stay ἐπιμελέομαι.
- Ex. 12: πρὸς Πελοποννησίους coded attr (with πόλεμος); adv (with γένηται) also possible.
- Ex. 13: g cut after ὁ ἐχθρός; the same sentence continues with ὅπως μὴ ἀποθανεῖται (future) — mentioned in parts.
- Ex. 14 (Mem. 3.6.16): GLAUx has the crasis fragment "το- τοὐναντίον"; g has τοὐναντίον only.
- Ex. 15: αὐτὸν = subject accusative of φυλάττειν (isubj), ἑαυτὸν = object.
- Ex. 17 (Dem. 19.92): Goodwin, Moods and Tenses § 274 cites the sentence as "Dem. xix. 94" (older section numbers).
- Ex. 18: κατερεῖς — GLAUx lemma κατερῶ (future used with κατεῖπον); the card lemma should be checked against the
  site lexicon (EDITORIAL § 2 puts εἶπον under λέγω; κατεῖπον/κατερῶ not decided by me).
- Ex. 19: εἴσεισι — GLAUx lemma εἰσέρχομαι; by EDITORIAL § 1 the card should show εἴσειμι (εἶμι) → main entry
  εἰσέρχομαι, parsed as present (future meaning explained in the analysis, K–G § 552).
- Ex. 20 (Phd. 59e): GLAUx (Burnet) reads τελευτᾷ; Smyth § 2218 quotes the passage with τελευτήσῃ — stated in parts.
  The quotation marks of the GLAUx text (" … ") were left out of g.
- Roles: ὡς + superlative coded conj (as in earlier handouts); μήποτε, μηκέτι adv; ἀνάγκη without copula pnom.
