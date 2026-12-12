# gen_sep — independent verification of Duet's review

Method: Duet's edits were rebuilt as a field-level diff from the reverse-applied patch. Every changed field was checked. All 20 quotations were re-run against GLAUx and all are verbatim. Every cited § was opened.

## 1. Duet's work that was wrong or needed correction
- **Intro, "What it is":** Duet replaced ἀπόλυσις κακῶν, which comes from Yanzina p. 96 and is cited there from Plut. Arat. 54.3 (late Greek), with "ἀπαλλαγὴ τῶν κακῶν (Isoc. 8.132)". The replacement is sound, but in Isoc. 8.132 the words are not contiguous: τίς οὖν ἀπαλλαγὴ γένοιτ’ ἂν τῶν κακῶν τῶν παρόντων; (checked in GLAUx). Presented as a quotation, the reference is inexact.
  - Fixed: "(Isoc. 8.132)" → "(cf. Isoc. 8.132)" / «(ср. Isoc. 8.132)» / „(შდრ. Isoc. 8.132)“.
- **Card fix inconsistency:** Duet changed ex. 5 ἀλλοτρίων to neuter (correct: 'others' property') but left the article τῶν as "genitive plural masculine".
  - Fixed: gen_sep|5|τῶν||definite article: genitive plural neuter.
- **Report, wrong claim 1:** "Goodwin heads the section ‘Genitive as Ablative’ was false". It was not false. Goodwin's 1879 table of contents (goodwin_1879_ocr.txt line 617) reads "§ 174, Genitive as Ablative. — Genitive of Separation". The new wording is also correct, so no data change: the Remark before § 167 (line ~9190) says the genitive "has also uses which originally belonged to the ablative; for example, with verbs of separation".
- **Report, wrong claim 2:** "Янзина / НК III not available". Both are in /tmp/books, and I verified them:
  - Янзина: урок 9 genitivus separationis, p. 96 (its definition includes «нет чего?»); урок 16, place whence, p. 122; урок 29, copiae/inopiae, p. 224; ἕνεκα, p. 247.
  - НК III: Genetivus 6, p. 59; Genetivus 12, p. 60.

## 2. Duet's edits confirmed
- Ex. 1, τούτους: "the garrisons and their commanders" is right. GLAUx context: φρουροὶ καὶ φρούραρχοι, Cyr. 8.6.3. The new tr "faithfully kept to their orders" is fine.
- Ex. 2, lit ru/ka: the old «от икоты перестал» was not idiomatic Russian.
- Ex. 6 and ex. 9 part roles: correct (adv for the accusative of extent; iobj for ταύτης τῆς ἐπιμελείας).
- Ex. 10, "(the present King)": correct. In Isoc. 5.101 οὗτος = the present King, who failed against Egypt; it contrasts with βασιλεὺς αὐτός in the preceding sentence.
- Ex. 14 ka, ex. 16 lit, ex. 18 ka (plural agreement, aorist მომეჩვენნენ): correct.
- Intro additions, each read in smyth.txt:
  - § 1391 comes under the heading "THE ABLATIVAL GENITIVE WITH VERBS".
  - § 1392–1395: § 1393 'when the local idea is prominent'; § 1395 poetic place whence.
  - § 1396: 'may be classed with the genitive of separation'; it cites X. A. 2.2.11, which is example 16.
  - §§ 1397–1400.
  - § 1401 comes under the heading "GENITIVE OF DISTINCTION AND OF COMPARISON".
  - §§ 1427–1428 (ἄπαις ἀρρένων παίδων); § 1443.
- Goodwin § 174 "separated or distinguished": read.
- Штеле § 83: «II. Генетив отделительный»; διαφέρειν τινός stands under c, the comparison sub-type. Read.
- ChatGPT remark, Hdt. 5.55.1 ἐλευθέρας = acc. pl. f.: **accepted**. It is predicative with γενομένας and agrees with τὰς Ἀθήνας; τυράννων is the genitive of separation.
- Duet's card lines: ἄλλως adverb; ἀλλοτρίων neuter; ἀσφαλέστερον comparative adverb; ἀπελαυνόμενος passive; ἤιε lemma εἶμι; ἐλευθέρας acc. pl. f. All correct.

## 3. Added by me
- gen_sep|11|οὐδὲ|οὐδέ|conjunction. In Apol. 41d it continues the preceding οὐδὲ ἀμελεῖται … ('Nor has what has happened to me…', as the tr has it), so it is connective. The card said "adverb".
- The intro "cf." change above.

## 4. Doubtful points (not changed)
- Ex. 15 (Dem. 1.20) οὐδὲν ἔστι γενέσθαι: the card has οὐδὲν as acc. (isubj), and a nominative reading is also possible. The neuter form is the same, so nothing was changed.
- Duet's list of unresolved items (ex. 3 αὐτῶν, ex. 14 ὑμᾶς, ex. 18 δοκοῦντες, ex. 19 γενομένας attr/ipred): I agree they are genuinely two-way and correctly left.
