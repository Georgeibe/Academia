# gen_causae — independent verification of Duet's review

Method: Duet's edits were rebuilt as a field-level diff, by reverse-applying /tmp/rv/duet_diff.patch to /tmp/ho/out/gen_causae.json. Every changed field was checked. All 20 quotations were re-run against GLAUx and all are verbatim. Every § that Duet cited or added was opened in the local sources.

## 1. Duet's edits that were wrong
- None of Duet's content edits to the JSON is wrong. Nothing was reverted.
- One wrong claim in Duet's report, not in the data. It says Янзина (pp. 240, 224, 247, 128) and Начальный курс III (pp. 60–61) were "not re-verified (source not available)". Both books are in /tmp/books (yanzina.txt, nachalny_kurs_3.txt). I checked them:
  - Янзина: genitivus causae and exclamationis, p. 240; genitivus criminis, урок 29, p. 224; ἕνεκα, p. 247; dativus causae, p. 128. Page markers and the book's own index (lines 14592–14611) agree.
  - НК III: Genetivus 13/16 on p. 60 and 20 on p. 61.
  - НК II: κατακρίνω, p. 146.
  - All of these references are correct.

## 2. Duet's edits confirmed (with source)
- Ex. 11, ref 35c → 35c–d. In GLAUx, ἀσεβείας φεύγοντα has div_stephanus_section 35d; Smyth § 1378 cites "P. A. 35d". Also confirmed: με r obj → isubj (subject of πράττειν with δεῖν).
- Part-role colours: ex. 1 (adv → iobj), ex. 6 (attr → iobj), ex. 9 (attr → iobj), ex. 13 (attr → adv). Each now matches the r role of the phrase head.
- Ex. 2, τοῦτον = "the taxiarch who drilled his company". Checked in the GLAUx context: ἄλλον δέ ποτε ἰδὼν ταξίαρχον … Cyr. 2.3.21.
- Ex. 4, "even" removed from ru/ka. It is not in οὐ πειρῶνται.
- Ex. 5:
  - The ingressive aorist note is correct. Smyth § 1924 (read) is exactly the ingressive aorist.
  - ka: კიროსს შეებრალა … თქვა → კიროსმა … შეიბრალა … თქვა. This is a real fix: a dative subject cannot be coordinated with the ergative verb თქვა.
- Ex. 9, ka conditional forms; ex. 10, μή note; ex. 12, ka note; ex. 14, ka tr. All correct.
- Intro additions:
  - Smyth § 1405 a: "partly a true genitive, partly ablatival". Read.
  - Smyth § 1332: ἀδικημάτων ὀργή, L. 12.20, objective genitive. Read; GLAUx Lys. 12.20 has μεγάλων ἀδικημάτων ὀργὴν.
  - χαλεπῶς φέρειν αὐτῶν: Smyth § 1405 (T. 2.62). In GLAUx it is Thuc. 2.62.3.
  - Штеле § 83 d–e: d = accusing, e = φθονεῖν τινί τινος «завидовать кому в чем», θαυμάζειν, μακαρίζειν. Both are under «II. Генетив отделительный». The index has φθονέω 83e.
  - φθονέω τινί τινος: 'envy for' or 'grudge'. Goodwin § 173, 1 (τούτου σοι οὐ φθονήσω, 'grudge') and Штеле § 83 e ('envy') support both.
- Smyth § refs added in "See also", each read: 1375–1379, 1385, 1388–1389, 1405–1409, 1435, 1700.
- ChatGPT remark, Lys. 10.31 κακηγορίας = gen. sg. f.: **accepted**. Genitive of the charge, Smyth § 1375. Smyth quotes the parallel L. 11.12; GLAUx has the identical clause in Lys. 10.31.
- Duet's card lines: ex. 6 οὐδέν (adverbial accusative), ex. 14 πλήν, ex. 15 κακηγορίας. All correct.

## 3. Added by me
Card fixes, appended to /tmp/rv/gen_causae.fix.tsv:
- ex. 6 (Isoc. 16.11, οὐδὲν διέφερε τῶν ἄλλων 'he was no different from other men'): τῶν was "genitive plural neuter" and is now "genitive plural masculine"; ἄλλων likewise neuter → masculine. The phrase refers to persons.
- ex. 18 (Dem. 35.48, ἀλλ’ οὐκ ἐσμὲν γυμνασίαρχοι, οὐδὲ … γραφόμεθα): οὐδὲ was "adverb" and is now "conjunction". It means 'nor' and links the two clauses; the English translation also has "nor".

## 4. Doubtful points (not changed)
- ex. 12 ἐπεξίτω: the card lemma is ἐπεξέρχομαι, but strictly the form is the imperative of ἐπέξειμι. Left unchanged because the site lexicon has no ἐπέξειμι. Same view as Duet.
- ex. 17 κέχρηται: the lemma is χράω, but it should be χράομαι. Left unchanged for the same reason.
- Glosses noted by Duet (φεύγω 'flee', διώκω 'pursue', φθονέω 'envy') are lexicon issues and outside the card fixes.
