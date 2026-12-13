# Review: gen_crim — Genitive of the charge (genetivus criminis)

Reviewer checked all 20 examples against GLAUx (verbatim, ref, anchor, context sentences), the whole intro (en/ru/ka) against Smyth, Goodwin 1879/1900, Kühner–Gerth, CGCG, Штеле, Янзина and Начальный курс III, the cards and the roles.

## 1. Errors found and fixed (in /tmp/nh/out/gen_crim.json)

| Ex. / place | Before → after | Reason / source |
|---|---|---|
| ex. 8 (Dem. 24.131), tr ka | „განა … არ წუხან …“ → „რადგან … არ წუხან …“ | „განა … არ“ makes a rhetorical question ("don't they complain?" = they do), the opposite of οὐδὲ γὰρ … ἀγανακτοῦσιν "for not even … do they complain". |
| ex. 8, tr en | "in that building" → "in this building" | ἐν τῷ οἰκήματι τούτῳ (ru already «в этом здании»). |
| ex. 9 (Dem. 38.20), tr en | "would gladly have paid" → "would have paid" | "gladly" isn't in the Greek (οὐκ ἂν ἔδωκεν). ru/ka didn't add it. |
| intro 4 "Exceptions", en/ru/ka | θανάτου κρίνουσι → θανάτου δὲ οὗτοι κρίνουσι | Smyth § 1379 shortens the quotation. GLAUx Xen. Cyr. 1.2.14 reads καὶ θανάτου δὲ οὗτοι κρίνουσι, and the intro gives the Xenophon reference, so it now quotes Xenophon's words. |
| intro 5 "Mistakes", ka | ἁλίσκομαι glossed „მსჯავრის დადებას (ვინმესთვის)“ (active, "to sentence someone") → „მსჯავრდადებულად ყოფნას, მხილებულად ყოფნას“ | ἁλίσκομαι is passive in meaning, "be convicted" (Smyth § 1378). |
| intro 5 "Mistakes", en/ru/ka | "(both in ex. 5)" → "(δικάζω and δικάζομαι both occur in ex. 5)" | This was ambiguous: γράφομαι isn't in ex. 5. Only δικάζουσι / δικάζονται are. |
| intro 1, en/ka | "in Russian school grammar «родительный обвинения»" → "in Russian «родительный обвинения»" | None of the Russian books read uses this term (Янзина: «родительный преступления»; Начальный курс: genetivus criminis). The ru text already avoided the claim. The term matches the existing gen_pretii handout. |

Verified and correct (no change): all 20 Greek texts are verbatim (ex. 8, 14 differ from GLAUx only by οὐ -δὲ → οὐδὲ, as in earlier handouts), and all refs and anchors are right. "Pl. Leg." / "Pl. Symp." follow the abbreviation style of used_examples.tsv. No passage is in used_examples.tsv. All r arrays have the right length, and every role was checked word by word. Context checks:
- Anab. 6.6.15: the full sentence has καταδικάζω ἐμαυτοῦ … τῆς ἐσχάτης δίκης ἄξιος εἶναι. LSJ s.v. ἀπολύω cites exactly this passage for "acquit of the charge".
- Anab. 7.1.8: τινὲς ἤδη σὲ αἰτιῶνται.
- Isoc. 18.52: ἐκ δὲ τραύματος φάσκοντες ….
- Many examples are confirmed as genitive of the charge by Kühner–Gerth I § 418, 8 itself: Pl. Leg. 877b, Xen. Cyr. 1.2.7, Mem. 1.2.49, Thuc. 1.95, Lys. 14.5, Dem. 18.196.
- Smyth § 1425 cites Lys. 14.5, and § 1378 cites Apol. 39b.

Intro quotations checked in GLAUx: Lys. 10.31, Dem. 24.103, Dem. 21.32, Pl. Apol. 35d (GLAUx labels it 35c; the site's Apology text and gen_causae put the phrase at 35c–d), Lys. 4.4, Lys. 10.11, Lys. 14.6, Lys. 21.21, Dem. 21.5, Xen. Cyr. 5.4.32, 3.1.39, Mem. 3.3.2, Apol. 39b (ὠφληκότες μοχθηρίαν καὶ ἀδικίαν, same sentence as ex. 20).

## 2. Intro changes
Only the three intro fixes listed above. I verified every citation:
- Smyth §§ 1375–1379, 1385, 1405, 1425: content as claimed.
- Goodwin 1879 § 173, 2 (pp. 224–225) and § 180.
- Goodwin 1900 § 1085, 6 (γραφὴ ἀσεβείας, p. 230), §§ 1121–1125 (pp. 238–239), § 1140 (ἔνοχος δειλίας, αἴτιος, p. 242), § 1145 (ὑπεύθυνος, p. 243).
- Kühner–Gerth § 418, 8 and Anm. 10 ("verschiedene Arten des Genetivs zusammengeflossen"; adnominal origin; ablatival view of the verbs of punishing).
- CGCG 30.22 (accusing and convicting verbs; κατα-/ἀπο-compounds).
- Штеле § 83 (the book index has "отделительный 83"): d = verbs of accusing, and ἀπολύειν τῆς αἰτίας is under a.
- Янзина урок 29 § 4, p. 224.
- Начальный курс III, 16) GENETIVUS CRIMINIS with the note on κατά, pp. 60–61.

The intro agrees with gen_causae and gen_pretii: Goodwin calls it causal, Smyth gives it its own heading, and the penalty genitive is a genitive of value. All sister handouts are named by their exact titles.

## 3. Author's doubtful points — verdicts
- Ex. 3 κακηγορίας: **gen. sg. is right** (δικάζεσθαί τινί τινος, Smyth § 1376). The GLAUx acc. pl. is a tagger error. Card fixed.
- Ex. 4 ἑλόντι role ipred: **accept**. It is a circumstantial participle with an implied dative subject (KG prints "(ἔξεστι) παρανοίας ἑλόντι"). iobj is defensible but not needed.
- Ex. 6 τῆς αἰτίας (charge or separation): **accept both as stated**. LSJ gives "acquit of the charge" for this very passage, and Штеле § 83 a gives it as separative.
- Ex. 9 χρημάτων (with ἐπιτροπῆς or a second gen. with φεύγων): **accept**. The primary reading (depends on ἐπιτροπῆς) is the natural one, and the alternative is stated.
- Ex. 12 τιμωρέομαι (crime or cause): **accept**. Smyth § 1376 lists it with the crime, and § 1405 lists "take vengeance on" among the verbs of emotion.
- Ex. 16 τοῖς ἄλλοις (with ὁ αὐτός, or the person one answers to): **accept**. The alternative is real: Smyth § 1425 has τούτων ὑπεύθυνος ὑμῖν "responsible to you for this" (D. 8.69).
- Ex. 20 (penalty, related type): **accept**. Smyth § 1378 quotes this very phrase, and § 1379 calls the penalty a genitive of value.
- Ex. 5 ἀχαριστίας attr (apposition): **accept** (ROLES2: apposition = attr).
- ἐμὲ ὁ Μέλητος ἀσεβείας ἐγράψατο is attributed to Smyth's form of Euthphr. 5c, and ἄν τις ἁλῷ κλοπῆς follows the GLAUx Dem. 24.103 text: **accept**.

## 4. Card fixes / glosses
- 4 card fixes (gen_crim.fix.tsv):
  - ex. 3 κακηγορίας → gen. sg. f.
  - ex. 8 ἁλισκόμενοι → pres. middle/passive (not "middle") participle.
  - ex. 11 ἀπολύεται → present passive ("he is acquitted").
  - ex. 20 ἄπειμι → lemma ἄπειμι (εἶμι), "go away", per EDITORIAL § 1. The card showed "be absent".
- 16 glosses (gen_crim.gloss.tsv):
  - 10 empty glosses filled: ἐπώνυμος, Εὐκτήμων, Παιανιεύς, λιποτάξιον, Λυσίθεος, ψευδομαρτυρία, ἐπιτροπή, ὑπόδικος, ὑπεύθυνος, Παλλάδιον.
  - 6 glosses that lacked the legal sense used here (from LSJ): ξενία "status of an alien", εὐθύνω "call to account", λαγχάνω "δίκην λ. τινί bring a suit", ἀπολύω "acquit", αἱρέω "convict", αἴτιος "guilty of".

## 5. Still open
- Ex. 8 and 14: the GLAUx "οὐ -δὲ" is written οὐδὲ (existing practice).
- Ex. 7: the omitted ὅτι-clause has the GLAUx typo ἐξῆθε (for ἐξῆλθε). It isn't shown, so nothing to correct here.
- "Pl. Apol. 35d" for ἀσεβείας φεύγοντα follows Smyth and the site's own section division. GLAUx labels the sentence 35c.
