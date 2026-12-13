# orat_obl (Indirect discourse: an overview) — review report

Scope: all 20 examples (Greek, ref, rel, parts, lit, tr, r, cards) and the whole intro, in en/ru/ka. Before this review the handout had no edits and there was no fix.tsv, so everything was checked from the start.
Quotations: all 20 match GLAUx verbatim (accents and breathings too). The 8 anchored examples (Apol. 21a, 21b; Anab. 5.2.17, 6.4.19; Cyr. 4.2.6, 7.3.3, 7.5.2; Mem. 1.1.2) also match the site texts. Refs are correct. Dem. 6.18 also occurs word for word at Dem. 10.13; the ref given is correct. The Isoc. 6.49 text matches Perseus TEI (tlg0010.tlg016).

## 1. Errors found and fixed
- **Ex. 1 Pl. Symp. 174a, ἐποίει (parts en/ru/ka).** Before, the clause was explained only as "the narrator's own remark, not part of the report, so not changed". That is one possible reading. But a past indicative in a subordinate clause of reported speech stays unchanged anyway (Smyth 2620, 2623 b; Goodwin 1879 § 247 and § 242, 1 N.). The note now gives that rule and says the clause may also be the narrator's comment (Smyth 2624; CGCG 41.21).
- **Ex. 7 Xen. Anab. 5.2.17, r.** πολλοί: attr → pnom. In οἱ πολέμιοι πολλοί, with predicate position and an understood εἰσί, πολλοί is the predicate; the lit translation ("the enemies (are) many") already takes it that way.
- **Ex. 10 Xen. Cyr. 4.2.6, καταλήψοιντο / πορεύοιντο (parts).**
  - Before, the direct form was given only as καταληψόμεθα / ἐὰν πορευώμεθα. In context (Cyr. 4.2.6) Cyrus asks δοκεῖτε ἄν … ἡμᾶς καταλαβεῖν; and the Hyrcanians answer about Cyrus' army. The direct form is therefore probably 2nd person (καταλήψεσθε / ἐὰν πορεύησθε) or "we". Both are now given, and the subject is named.
  - The claim that the future optative occurs "only in indirect discourse" is now completed with "and in ὅπως-clauses after a past verb" (Smyth 1862 b; Goodwin 1879 § 202, 4 and § 203 N. 3).
- **Ex. 14 Pl. Apol. 21b, tr ru/ka.** These had drifted to "I know that I am not wise". Changed to match the Greek and the English: «Ведь я не сознаю за собой, что я мудр, — ни в большом, ни в малом.» / „რადგან მე არ ვაცნობიერებ, რომ ბრძენი ვარ — არც დიდში და არც მცირეში.“
- **Cards:** 8 fixes in orat_obl.fix.tsv. See section 4.

Checked and correct (no change):
- μηδένα with the infinitive after ἀνεῖλεν (Smyth 2723; Goodwin 1879 § 283, 3).
- σοφὸς ὤν, nominative or dative after σύνοιδα ἐμαυτῷ (Smyth 2108; Goodwin 1879 § 280 N. 2).
- οὐκ ἂν ἔφη ἐξαγαγεῖν.
- ὅτι recitativum in Cyr. 7.3.3 (CGCG 41.5).
- Retained ἢν κελεύῃ in Thuc. 8.29.1 (Goodwin 1879 § 247).
- ὁπότε + optative in Cyr. 7.5.2.
- The personal passive ἀγγέλλεται + nominative participle.
- εἶπεν + infinitive = command in Phd. 59e (Smyth 1997; CGCG 51.32).

## 2. Theory changes
- **Block 0.** "it is a matter of established usage, not of meaning" → "mostly a matter of established usage rather than of meaning, though where a verb allows two constructions they can differ in nuance". Reason: the old wording contradicted the handout's own table, where ὡς and the participle are said to carry a nuance. Sources: Smyth 2144 ("no or only slight difference"), 2579; CGCG 41.6, 41.13. Changed in en/ru/ka.
- **Block 1, φημί.** "φημί never takes ὅτι" → "almost always takes the infinitive (ὅτι / ὡς after it is very rare in classical prose)". Smyth 2017 a cites φημὶ ὅτι at X. A. 7.1.5 and φημὶ ὡς at L. 7.19 and X. H. 6.3.7. Goodwin 1879 § 260, 2 N. 1 says "regularly".
- **Block 1, ὡς.** "sometimes preferred when … someone's claim" → "preferred when the reporter presents the statement as someone's opinion or claim, often one he doubts" (Smyth 2579; CGCG 41.6).
- **Block 5 (See also).**
  - Начальный курс II, урок 56: page 196 → 196–197. The σύνοιδα ἐμαυτῷ passage is on p. 197.
  - Added Smyth §§ 1997, 2017–2018, 2106, 2108, 2144, 2579–2580, 2615–2633 (with 2624 and 2628), 2723.
  - Added CGCG §§ 41.4–41.23, 51.19–51.27, 51.32, 52.10, 52.12.
  - All of these were read in the local files.
- **Re-verified and kept:**
  - Goodwin 1879 §§ 241–248, § 260, 2 N. 1–2, § 280 N. 1–3 (including the example οἶδα τοῦτο μαθεῖν / μαθών, which is Goodwin's own) and § 283, 3–4.
  - Янзина урок 4, с. 67–69; урок 20 § 2, с. 145–148; урок 27 §§ 5–6, с. 205–207; доп. § 7.2, с. 252.
  - Начальный курс II, с. 47, 54, 63.
  - The rest of the theory agrees with Goodwin 1879 §§ 242–248 and Smyth 2615–2633:
    - the tense table, including the impf. → present infinitive;
    - the imperfect and pluperfect kept "as a rule";
    - unreal indicatives and optatives never changed;
    - ἄν dropped with ἐάν → εἰ;
    - infinitive by assimilation;
    - implied indirect discourse;
    - the narrator's inserted remark (Smyth 2624; CGCG 41.21).

## 3. ChatGPT remarks
None of the listed remarks concerns orat_obl.

## 4. Card fixes: 8 (orat_obl.fix.tsv)
- ex7 ἄκρα: lemma ἄκρον, nom. pl. neut. → ἄκρα, noun nom. sg. fem. ('citadel'; the verb ἐστιν is singular).
- ex14 οὔτε ×2: lemma τε → οὔτε (conjunction).
- ex17 κεχειροτονημένους: perfect middle → perfect middle/passive participle. It is passive, 'have been elected', as the parts already say.
- ex18 and ex19 ἀγγέλλεται: present middle → present passive indicative.
- ex19 ὀψίαν: "adverb" → adjective acc. sg. fem. (agrees with δείλην).
- ex20 ὅσπερ: lemma ὅς → ὅσπερ (the lexicon has the entry).

## 5. Unresolved, disputed, lexicon notes
- Ex. 3 Prt. 353e: ἂν … ἀποκρίνασθαι is explained as a potential optative. An unreal ἀπεκρίναντο ἄν is formally possible too, but the context (a hypothetical answer of the many) favours the potential reading. Not changed.
- Ex. 16 Isoc. 6.49: οἶδα πολλοὺς … κτησαμένους could also be read as 'I know many people who…' (object + participle). The participle of indirect discourse is the standard analysis, and the translation already allows both readings. Not changed.
- Ex. 3 and others: the cards give the lemma ἀποκρίνω and εἶπεν → λέγω, while the parts say ἀποκρίνομαι / εἶπον. This is a site convention and was left as it is.
- Lexicon: the en gloss of ἀναιρέω ("I take up, abolish, murder") lacks the oracle sense 'give an answer (of an oracle)'. The ru and ka glosses have it, and that is the sense needed in Apol. 21a. Not edited.

## 6) Open points settled (13 Dec 2026)
- Ex. 3 (Prt. 353e) ἂν … ἀποκρίνασθαι potential vs unreal — FIXED (alternative now stated): the ἄν part (en/ru/ka) now says that ἄν + inf. can formally also stand for an unreal indicative (Smyth § 2023; ἀπεκρίναντο ἄν) and why the context favours the potential reading. (the current reading stays: KEPT potential)
- Ex. 16 (Isoc. 6.49) οἶδα πολλοὺς … κτησαμένους: indirect-discourse participle vs 'I know many people who…' — FIXED (alternative now stated): the οἶδα part (en/ru/ka) now names the alternative (πολλούς as plain object) and notes that the translation fits both. (the current reading stays: KEPT the indirect-discourse analysis)
- Card lemmas ἀποκρίνω (for ἀποκρίνομαι) and εἶπεν → λέγω vs parts — KEPT: site convention (the lexicon entry ἀποκρίνω is glossed "(mid.) answer, reply"; εἶπον is the aorist of λέγω in the lexicon); the parts name the form actually used.
- Lexicon ἀναιρέω en lacks the oracle sense — KEPT: en now reads "… (of an oracle) answer, ordain", the sense needed in Apol. 21a (ex. 2 card).
