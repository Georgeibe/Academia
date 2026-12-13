# Review: dat_comm (Dative of advantage and disadvantage), reviewed together with dat_eth

## 1. Errors found and fixed (in the JSON)
- Ex. 5 (Lys. 19.10), analysis of ὑμῖν. Before: "dative of advantage with the participle δαπανῶντος understood". After: "with the same participle δαπανῶντος (shared by both members of μέν … δέ)", in en, ru and ka. Reason: δαπανῶντος is written in the sentence and governs both halves; nothing is understood.
- Ex. 15 (Dem. 3.27), analysis of ἡμῖν. Added a note in en, ru and ka that this is not an ethic dative. Contrast Goodwin's ethic πῶς ἡμῖν ἔχεις; (Goodwin 1879 § 184, 3, N. 6): here the affairs really belong to the Athenians. This keeps the boundary with dat_eth explicit.
- Greek, refs and anchors of all 20 examples were checked against GLAUx: all verbatim. Ex. 3, 9 and 12 only look different because of dashes, quotation marks and GLAUx token splits; I checked these by hand. "Pl. Grg." and "Pl. Menex." follow the site convention. No passage appears in used_examples.tsv.

## 2. Intro changes
- Block 1: "in Russian school grammars дательный интереса" is not supported by the grammars read. In Начальный курс, Yanzina and Штеле, "интереса" appears only as a description ("в интересах которого"), never as a term. Rephrased in en, ru and ka: Yanzina's «дательный удобства/неудобства»; *дательный интереса* is the term in the broad sense. That is consistent with the site title and with dat_poss and dat_auct.
- Block 6 (ethic dative): "unstressed μοι, σοι, ἡμῖν, ὑμῖν" changed to "a first- or second-person pronoun, usually the enclitic μοι, σοι (also ἡμῖν, ὑμῖν; a third person is very rare)". Reason: ἡμῖν and ὑμῖν are not enclitics in Attic, and Smyth § 1486 a records a third person. This now matches dat_eth.
- Block 8: "§§ 1495–1497 (relation, reference)" was rendered in ru as «дательный отношения» and in ka as „მიმართება“. On the site those are the titles of the Dative of respect handout (dat_resp), so the reader is misled. Replaced in all three languages by "Smyth's dative of relation and of reference: the person for whom a statement holds; point of view".
- Checked and correct, no change needed:
  - Smyth §§ 1474, 1475, 1481 a/b, 1482, 1483, 1485, 1486, 1487, 1488–1489, 1495–1497, 1719.
  - Goodwin 1879 § 184, 3 N. 1, 4, 5; § 184, 5; § 185 (pp. 231–232).
  - Goodwin 1900 §§ 1165–1170 (D. 19.8, 18.205, T. 3.29); § 1584 (p. 340).
  - KG I § 423, 17 (Th. 2.103 with "es ging für den Krieg das dritte Jahr zu Ende", p. 420); § 423, 18 a–b.
  - CGCG 30.48 ("dative of interest" as the general heading), 30.49 (Thuc. 2.12.3), 30.52.
  - Yanzina урок 3, § 5, p. 60 (Isoc. 9.6).
  - Начальный курс III, Dativus 2 and 3, p. 62. "Dativus точки зрения" is the term used there (and by Yanzina).
  - Штеле §§ 77 and 78 b: paragraph numbers confirmed from the book's index (Датив: обзор 77; собственно датив 78). Page numbers are not cited.
  - Greek quoted in the intro, verified in GLAUx: Xen. Mem. 2.9.2; Pl. Apol. 39c (τιμωρίαν ὑμῖν ἥξειν, in the sentence before ex. 11); Xen. Anab. 3.2.19. Xen. Cyr. 8.4.24 is quoted from Smyth § 1482 and attributed to him.

## 3. Author's doubtful points: verdicts
- Ex. 12 (καιροὶ προεῖνται τῇ πόλει): keep. Goodwin 1879 § 184, 3 and 1900 § 1165 quote it as disadvantage. The agent alternative is stated, and the context (Demosthenes blames Aeschines) supports Goodwin.
- Ex. 8 (κατείληπται ἡμῖν): agreed. The enemy holds the hill (3.4.37–39), so this is not an agent.
- Ex. 16 (Isoc. 9.6): fine as it stands. Yanzina p. 60 and Начальный курс p. 62 both cite it as commodi (НК gives the reference as "9, 10"). The caveat in "Typical mistakes" is right.
- Ex. 19–20 (reckoning time): confirmed. Goodwin 1879 § 184, 3, N. 1 / 1900 § 1166 quote Thuc. 3.29; KG § 423, 17 quotes Th. 2.103. The sister title "Dative of time" (ru «Дательный времени», ka „დროის მიცემითი“) still needs to be aligned with the dat_temp file.
- Ex. 13: keeping εἰπέ μοι as a contrast is good, and consistent with dat_eth.
- Ex. 7: obj for the accusatives after ἐκέλευε follows the site convention. OK.
- Ex. 5: the hand-assigned roles are correct (τοῦ … δαπανῶντος is the genitive of the person with προκαταγιγνώσκω → iobj).
- Role iobj for the dative of interest is as ROLES2.md prescribes.

## 4. Card fixes and glosses
- dat_comm.fix.tsv: 8 fixes.
  - ex. 1 ἀντιπέρας: an adverb, not an adjective.
  - ex. 3 οὔτε: the lemma was τε.
  - ex. 5 προκαταγιγνώσκετε: imperative after μή.
  - ex. 9 τοῖς: masculine, not neuter.
  - ex. 12 προεῖνται: lemma προΐημι, perfect passive.
  - ex. 16 μόνον: an adjective agreeing with τοῦτο, as its role "attr" says.
  - ex. 17 Πλαταιῶν: lemma Πλαταιεύς (Πλαταιός does not exist).
  - ex. 17 βουλομένῳ: neuter, agreeing with πλήθει.
- dat_comm.gloss.tsv: 9 glosses (ἀνανδρία, πολέμαρχος, προκαταγιγνώσκω, Πλαταιεύς, Γῦλις, Θόας, Μένιππος, Ἀγαπαῖος, Ἔμβατον).

## 5. Points still open
- Ex. 10 (Thuc. 7.29.1, τῷ Δημοσθένει ὑστερήσαντας) is classed as "disadvantage". Smyth § 1481 lists it simply under advantage/disadvantage ("came too late (for, i.e.) to help Demosthenes"). Acceptable, but it is the least clear-cut of the disadvantage examples.
- The sister title for dat_temp still needs aligning (see 3).
- Re-run the brief checks after the build applies the fix and gloss files: JSON, 20 examples, r lengths, parts in g, no links, mixed_script all passed on the edited JSON.
