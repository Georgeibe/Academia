# pot_opt — The potential optative (optative + ἄν): review report

The review started over from the beginning. The earlier edits (made by /tmp/rv/edit_pot.py, already in the site backup) were re-checked against the sources and kept: the obligatory ἄν, the position and repetition of ἄν, use in subordinate clauses, the firm-refusal row, the mild-command row, the unattainable-wish note and the See-also block. Every § and page in the See-also block was checked again: Goodwin 1879 §§ 202, 206, 207, 210 N., 211, 212, 226, 2 (b) N. 1–2, 251, 283, 1; Янзина урок 19 § 2 p. 137 and доп. разделы § 5–6 pp. 249–250; Нач. курс III p. 73 and II p. 152 (урок 51). All are correct.

All 20 quotations match GLAUx (Isoc. 8.107 and 17.47 also match the Perseus TEI). Every ref is correct.

## 1. Errors found and fixed
- **Ex. 9 (Hdt. 1.2.1)**, g, intro "How to translate" (en/ru/ka) and part key: εἴησαν δ’ **ἄν** οὗτοι → δ’ **ἂν** οὗτοι. Before a non-enclitic word ἄν takes the grave. Smyth 1829 prints "εἴησαν δ᾽ ἂν οὗτοι Κρῆτες". GLAUx has an acute here, but elsewhere in Herodotus it puts the acute only before enclitics (τις, μιν, σφι…), so this is a digitisation slip. See also §5.
- **Ex. 9, rel and εἴησαν analysis**: the potential optative here refers to the PAST ("these must have been Cretans"). This use is found in Herodotus and is doubtful in Attic prose (Smyth 1829; Kühner–Gerth I § 396: "bei den Attikern nur in Beziehung auf die Gegenwart oder Zukunft"). rel changed from "cautious guess" to "cautious guess (about the past — Herodotean)", with the same change in ru/ka, and the εἴησαν note was added. The same remark was added to the intro bullet that quotes this sentence, because the intro also says "now or in the future".
- **Ex. 5 (Xen. Cyr. 8.3.26), rel**: "polite / modest" → "firm refusal (οὐκ ἄν) + modest assent" (ru/ka the same). βασιλείαν μὲν οὐκ ἂν δεξαίμην is a firm refusal, the use given in the intro table row (Smyth 1824 a, 1826 a; Goodwin 1879 § 226 (b), οὐκ ἂν μεθείμην).
- **Ex. 18 (Thuc. 8.66.5)**, part οὐκ ἄν: it said only "belonging to ᾤετο". Changed in all three languages to give both readings. Most naturally ἄν goes with ᾤετο (past potential). It can also be taken with τραπέσθαι, since ἄν is often placed before verbs of thinking (Goodwin MT § 220, 1, with the parallel Dem. 18.225). The sense hardly changes.
- **Ex. 2 (Pl. Apol. 38b), lit**: που 'somehow' / «где-то» / „როგორმე“ → 'I suppose' / «думаю» / „ვფიქრობ“.
- **Ex. 19 (Xen. Cyr. 6.1.38)**: r of τι changed from attr → adv. ὅ τι is one word, the neuter of ὅστις (acc. of respect); this matches the opt_desid handout. ru tr «Араспас» → «Арасп», as in the lexicon and opt_desid.

## 2. Theory changes
- What it is: "an optative in a main clause" → "an optative, usually in a main clause" (Smyth 1824 c: also used in dependent clauses). "now or in the future" + "(in Attic prose it does not refer to the past)" (Smyth 1829; K–G I § 396). "never the future optative" → "the future optative is not used so (only in a few suspect passages)" (Smyth 1834; Goodwin 1879 § 210 N.). en/ru/ka.
- Main uses, last paragraph: "A potential optative is in fact such a sentence with the 'if' left unsaid" → "Goodwin explains it as such a 'then' clause whose condition is left unsaid; but usually no definite 'if' is in the speaker's mind, and none need be supplied" (Goodwin 1879 § 226, 2 (b); Smyth 1825).
- Pitfalls: κἄν = καὶ ἄν, "but also καὶ ἐάν 'even if' before a subjunctive" (Smyth 1766, 1768 a). Herodotean past use noted at εἴησαν δ’ ἂν οὗτοι Κρῆτες.
- See also: added Smyth §§ 1824–1834, 1766, 1768 a; CGCG 34.13 (+ Note 1), 34.14, 38.35; Goodwin MT § 220, 1; Kühner–Gerth I § 396. I read all of these in the local files.
- Kept after checking: "polite request, mild command (2nd person, esp. present)" (Янзина p. 137: «вежливое приказание (во 2 л.; особ. praes. opt.)»; Goodwin § 226 N. 1; Smyth 1830); the firm-refusal row (Smyth 1824 a, 1826 a; Янзина p. 137).

## 3. ChatGPT remarks
None of the remarks in the brief concern pot_opt.

## 4. Card fixes
6 lines in /tmp/rv/pot_opt.fix.tsv (a new file):
- ex 9 ἂν: lemma ἄν, particle. The token changed in g; the card must be regenerated so that it shows ἂν.
- ex 13 (Apol. 41a) καὶ, καὶ#2: adverb → conjunction (they join Orpheus, Musaeus, Hesiod, Homer).
- ex 18 (Thuc. 8.66.5) καὶ: conjunction → adverb ('even/also': ἐνῆσαν γὰρ καὶ οὓς…).
- ex 19 ὅ, τι: ὅς relative nom. / τις indefinite nom. → ὅστις, relative pronoun: accusative singular neuter. This follows the convention of opt_desid, relative and subj_delib.

## 5. Unresolved / disputed points; lexicon
- Hdt. 1.2.1: the accent was corrected against the GLAUx digitisation (Smyth 1829 supports ἂν). If the owner wants strict GLAUx fidelity, revert, but the acute before οὗτοι is orthographically wrong.
- Thuc. 8.66.5 is classified as a "past potential" contrast example, but its ἄν is ambiguous (now explained in the analysis). A cleaner replacement could be sought, for example the sentence of Xen. Anab. 1.5.8 with θᾶττον ἢ ὥς τις ἂν ᾤετο. Янзина p. 249 quotes it only in adapted form ("ср."), so it would have to be checked in GLAUx first. I did not replace it because that would need new cards.
- Ex. 1 (Apol. 28b): ru/ka tr add "мне"/"მითხრას" ('to me'), which en does not have. This is harmless and was left.
- Ex. 7 (Isoc. 8.107) ἐπὶ τῶν μεγίστων: kept as neuter ('in the greatest matters') after reading the TEI context (108 follows with examples of Athens and Sparta's affairs).
- Lexicon: **ὁμοιότροπος** (card lemma, Thuc. 1.6.6) has no entry in data/lexicon.json.

## 6. Replacement of ex. 18 (Thuc. 8.66.5 → Thuc. 7.55.2)
- **Why**: in Thuc. 8.66.5 (οὓς οὐκ ἄν ποτέ τις ᾤετο ἐς ὀλιγαρχίαν τραπέσθαι), ἄν can go with ᾤετο or with τραπέσθαι, so the example of the past potential was disputed. The owner's rule is to replace disputed examples.
- **New example**: Thuc. 7.55.2 — `… καὶ ἐπειδή γε καὶ ταῖς ναυσὶν ἐκρατήθησαν, [ὃ οὐκ ἂν ᾤοντο], πολλῷ δὴ μᾶλλον ἔτι.` It matches GLAUx exactly. There is no anchor, since Thucydides is not on the site.
- **Why it is undisputed**: Smyth § 1784 quotes ὃ οὐκ ἂν ᾤοντο itself as a past potential ("which they could not have expected"). There is no infinitive, so ἄν can only go with ᾤοντο, and there is no condition in the sentence.
- **Content**: I wrote new rel (unchanged class: past potential), parts (ἐκρατήθησαν, ὃ, οὐκ ἂν, ᾤοντο, πολλῷ δὴ μᾶλλον ἔτι), lit, tr (en/ru/ka) and r (15 roles for 15 words). The ellipsis of ἠπόρουν, which is understood from the preceding clause, is explained in the analysis.
- **Author balance**: unchanged (Thuc. 2, Xen. 6, Pl. 4, Dem. 3, Lys. 2, Isoc. 2, Hdt. 1).
- **Intro**: no intro block quoted or named the old example, so the intro needed no change. The See-also entry Goodwin MT § 220, 1 (ἄν separated from its infinitive by οἴομαι) had been added for the old example; it is still correct in general and was kept.
- **Cards**: in /tmp/rv/pot_opt.fix.tsv I deleted the old line `pot_opt|18|καὶ||adverb`, which belonged to Thuc. 8.66.5 and would now hit the wrong καί. I added 15 lines with lemma and parse for every word of the new g. The cards for ex. 18 in pot_opt.cards.tsv still show the old sentence and must be regenerated.
- **Lexicon**: the entry for κρατέω ("prevail over, rule (+ gen.)") has no passive sense "be defeated". This is not wrong, but the learner has to work it out.

## 6) Open points settled (13 Dec 2026)
- Hdt. 1.2.1 accent ἂν (grave) against GLAUx — KEPT: grave before a following word (οὗτοι) is the correct orthography; GLAUx's acute is a digitisation slip, not a textual variant.
- Thuc. 8.66.5 ambiguous past-potential example — KEPT: already replaced; the contrast example is now Thuc. 7.55.2 ὃ οὐκ ἂν ᾤοντο (Smyth § 1784), unambiguous.
- Ex. 1 ru/ka add 'to me' — FIXED: tr ru «Так вот, пожалуй, кто-нибудь мог бы сказать:», ka „ამიტომ, შესაძლოა, ვინმემ თქვას:“ (no 'to me', potential sense and οὖν kept, like en).
- Ex. 7 ἐπὶ τῶν μεγίστων neuter — KEPT: context (Isoc. 8.108) supports 'in the greatest matters'.
- ὁμοιότροπος no lexicon entry — KEPT: covered by tools/handouts_glosses.json ("of like character"); card ex. 8 shows it.
