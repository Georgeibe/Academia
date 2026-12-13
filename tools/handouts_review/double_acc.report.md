# double_acc — Double accusative: review report

All 20 quotations were checked against GLAUx (all are exact). The 8 anchored examples were also checked against the site texts: all match. Refs are correct ("Pl. Meno" follows the site-wide form). This handout had been partly reviewed before (intro additions from /tmp/rv/scripts/double_acc.py). I re-checked those additions and kept them: Goodwin §§ 164, 165 N. 1, 166 N. 4 and 197 N. 2 confirm them.

## 1. Errors found and fixed
- **Ex. 6, Xen. Oec. 12.13, parts `οὗτοι` and `διδαχθῆναι`** (en/ru/ka). Before: "(the drunkards)". After: "(those just mentioned, who cannot resist wine or sleep)". Reason: in context (12.11–13), οὗτοι αὖ follows the mention of οἱ τοῦ ὕπνου (12.12), after the drunkards. The question repeats the one in 12.12 ("these alone … or others besides?"). So οὗτοι means the slaves of wine and of sleep together, not the drunkards alone.
- **Ex. 4, Xen. Mem. 2.8.1, tr.en.** Before: "by the work of my hands". After: "by my own work". Reason: τῷ σώματι is inside the omitted (…) part.
- **Ex. 4, tr.ka.** Before: "საარსებო ჩემი შრომით ვიშოვო". After: "საარსებო სახსრები ჩემი შრომით ვიშოვო". Reason: the adjective had no noun.
- **Ex. 10, Pl. Apol. 31d, parts `οὐδὲν`.** Added that it can also be taken as an adverbial accusative (Smyth § 1609). Two sound readings exist: the inner object (Goodwin § 165) and the adverbial accusative.
- **Cards (double_acc.fix.tsv):** ex. 10, both occurrences of οὔτ’: lemma τε → οὔτε (the lexicon has the entry οὔτε).

Checked and found correct:
- Ex. 9 ἴθι has lemma ἔρχομαι (site convention for εἶμι forms).
- Ex. 14 ἀφελώμεθα is an aor. mid. subj. of ἀφαιρέω (deliberative).
- Ex. 19 ᾕρηντο is a plpf. mid., consistent with the analysis.
- Ex. 4 Ἀττικῇ has lemma Ἀττικός (site convention).

## 2. Theory changes
- **"How to recognise".** Old: "One verb, two accusatives that are not joined by καί". New: the same, plus "(and neither of them is an accusative of time or space, of respect, or the subject of an infinitive)". Reason: Smyth § 1633 says the accusative of extent is freely used alongside other accusatives.
- **"Passive transformation".** Old: "The agent is ὑπό + genitive." New: "normally ὑπό + genitive; with perfect and pluperfect passives often the dative (dative of agent)". Source: Goodwin 1879 § 197, 2 (p. 244); Smyth § 1488. The old wording was over-general.
- **"See also":**
  - Начальный курс II, lesson 43: p. 99 → pp. 99–100. The εὖ ποιεῖν point is on p. 100.
  - Goodwin: added § 197, 2 and the ἐπιτετραμμένοι example under § 197 N. 2.
  - Added Smyth §§ 1613–1618, 1619–1625, 1628–1632, 1748 and 1488 (all read).
  - Added Kühner–Gerth I § 411, pp. 318–328 (1, 6, 7, Anm. 7).
  - Added CGCG 30.9, 30.10 and 35.15.
  - Added Штеле § 74 a, e, g. The § letters come from the book's subject index: διδάσκω, αἰτέω, ἀφαιρέομαι 74e; ποιέω (εὖ) 74a and g.
- **Checked and kept:**
  - Yanzina lesson 6 § 4, pp. 80–81 and lesson 17 § 3, pp. 127–128. The terminology note about Yanzina (accusativus/nominativus duplex for type B only) is confirmed.
  - Начальный курс III, p. 57.
  - Goodwin §§ 136, 159 N. 4, 164 and 166.
  - The κακῶς πάσχειν / ἀκούειν note (Goodwin § 165 N. 1).
  - ἐπιτρέπω → ἐπιτετραμμένοι τὴν φυλακήν (Goodwin § 197 N. 2; Smyth § 1748).

## 3. ChatGPT remarks
None of the remarks apply to this handout.

## 4. Card fixes
2 new lines in /tmp/rv/double_acc.fix.tsv. There was no earlier file.

## 5. Unresolved / disputed points
- Kühner–Gerth § 411: page numbers are certain only for the whole section (318–328, from the running heads). Sub-items are cited by number, not by page.
- Штеле: § numbers only, because the scan's page numbers are unclear.
- Ex. 14 (Dem. 20.83), lit.ru «отнимем ли мы это — его сына? (= у его сына)» is clumsy but explained in the text, so I left it.

## 6) Open points settled (13 Dec 2026)
- Kühner–Gerth § 411: pages certain only for the whole section — KEPT: the handout cites "§ 411, pp. 318–328" with sub-items by number only (1, 6, 7, Anm. 7), which is accurate and makes no claim about sub-item pages.
- Штеле cited by § only — KEPT: "§ 74 a, e, g" is a complete reference. No uncertain scan page number is added.
- Ex. 14 (Dem. 20.83) lit.ru «отнимем ли мы это — его сына? (= у его сына)» clumsy — FIXED: now «отнимем ли мы это (вин.) — его сына (вин.)?» (по-русски: «у его сына»). Both accusatives are marked, and the Russian idiom is given separately. en/ka unchanged (ka შვილს already reads naturally).
