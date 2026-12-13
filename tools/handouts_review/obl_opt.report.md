# obl_opt (Indirect discourse and the oblique optative) — review report

Scope: all 20 examples and the whole intro, in en/ru/ka. Before this review the handout had no edits and there was no fix.tsv.
Quotations and refs:
- 19/20 match GLAUx verbatim. Ex. 18 Xen. Anab. 7.1.33 is not in GLAUx in this form, but it matches the site text (authoritative) and Smyth 2619 a.
- The refs Pl. Phd. 59e and Pl. Apol. 22d were confirmed by the GLAUx Stephanus divisions: the quoted words fall in 59e and 22d.
- All site-anchored examples match the site texts. Isoc. 17.51 matches Perseus TEI.

## 1. Errors found and fixed
- **Ex. 11 Thuc. 1.86.1, οὐκ (parts en/ru/ka).** Before: "repeating the negative idea of 'deny' — do not translate it". The literal translation, however, reads it as a real negative. Smyth 2743 gives both accounts: a redundant οὐ after 'deny, speak against' + ὡς/ὅτι, which originally was a real negative. The note now gives both readings and says the sense is the same.
- **Ex. 19 Dem. 50.31, ὧν (parts).** Added the attraction of the relative (= τούτων ἅ, where ἅ is the object of λέγοιμι). The genitive is not only "the genitive with μέλει".
- **Cards:** 4 fixes. See section 4.

Checked and correct (no change):
- Future optatives ἔσοιτο, εὑρήσοιμι, λήψοιντο.
- Periphrastic perfect optatives.
- Retained κατείληπται in Dem. 18.169; Goodwin 1879 § 243 cites this very sentence: "the perfect optative might have been used".
- Retained ἀδικοῦσι, retained ὅσ’ ἂν … προεθῇ and ἀπόλλυται.
- Mixed moods in Anab. 1.8.16 (Smyth 2678).
- εἰ + perfect optative in Anab. 6.6.25 (Smyth 2619 N. cites it).
- ἠπόρει ὅτι (= ὅ τι) χρήσαιτο. Burnet/GLAUx print ὅτι, and it is kept verbatim.
- ὥσπερ ἔχω kept in Apol. 22e.

## 2. Theory changes (en/ru/ka)
- **Block 0, primary sequence.** "after a present or future main verb nothing changes" → "after a primary tense (present, future, perfect) nothing changes (a historic present counts as a past tense)". The perfect was missing, and the historic present takes the optative (Smyth 2627 a).
- **Block 0, tense.** "The tense of the original is always kept" → "is kept (as a rule; the optative has no imperfect or pluperfect, so these usually stay in the indicative)". Goodwin 1879 § 242, 1 N. and § 243 N. 1–2 note that the present optative occasionally stands for an imperfect and that a present is occasionally shifted to the imperfect (Smyth 2623 b).
- **Block 0, φημί and verbs of thinking.** "take the infinitive instead" → "as a rule take the infinitive" (Smyth 2017 a, 2018, 2580).
- **Block 1, table.**
  - ἠπόρει ὅ τι γράψειε → "(or γράψῃ)": the deliberative subjunctive may be retained (Goodwin 1879 § 244; CGCG 42.8).
  - "past tenses (incl. the aorist) stay" → "as a rule stay": an aorist indicative can become optative in causal clauses (Goodwin 1879 § 247 N. 2).
- **Block 2, person change.** The example εἶπον ὅτι ἕτοιμος εἴην illustrated person change, but it shows none: the 1st person stays, because the speaker reports his own words.
  - Now: Coeratadas' 'I am ready' → ἔλεγεν ὅτι ἕτοιμος εἴη (Anab. 7.1.33, ex. 18).
  - Added: "when a speaker reports his own words, the person stays: εἶπον ὅτι ἕτοιμος εἴην".
- **Block 5 (See also).** Added:
  - Smyth §§ 1862, 2579, 2615, 2619–2620, 2623–2625, 2627 a, 2632, 2677–2678, 2743;
  - CGCG §§ 41.7–41.15, 41.17–41.21, 42.1–42.8;
  - Goodwin 1879 § 243 (the Elatea example).
  - Re-verified: Goodwin 1879 §§ 241–248, § 202, 4, § 203 N. 3, § 282, 4–5, § 283, 1 N.; Янзина урок 27 §§ 5–6 (с. 205–207), § 7.3 (с. 208–209), урок 19 (с. 138); Начальный курс II урок 37 (с. 53–54); III с. 73.
  - The example ἤρετο εἰ οὐκ αἰσχύνοιντο is real: Aeschin. 1.84, as quoted by Янзина, урок 27 § 7.3.

## 3. ChatGPT remarks
None of the listed remarks concerns obl_opt.

## 4. Card fixes: 4 (obl_opt.fix.tsv)
- ex10 ἧκε: lemma ἵημι → ἥκω (imperfect of ἥκω 'came'; the parts already say so).
- ex10 ὡς (1st occurrence, ὡς τοὺς πρυτάνεις): conjunction → preposition 'to'.
- ex10 κατείληπται: perfect middle → perfect passive indicative.
- ex16 ὅτι (= ὅ τι, indirect interrogative): lemma ὅτι, conjunction → lemma ὅστις, relative pronoun acc. sg. neut. Precedent: concessive.fix.tsv.

## 5. Unresolved, disputed, lexicon notes
- Ex. 10 Ἐλάτεια: the card lemma key is Ἐλατεία, but the headword in tools/handouts_glosses.json is Ἐλάτεια, which is the correct accent. The key was not changed, because the gloss lookup depends on it. Fixing the key in tools/handouts_glosses.json and the card together is suggested.
- Ex. 13 Anab. 1.8.16 ὅ τι: the cards split it into ὅς + τις. This is morphologically defensible, since both halves of ὅστις decline, and was left as it is.
- Ex. 5 Apol. 22d: g begins with "…", which counts as a token, so len(r) = 10 against 11 tokens. The site cards skip "…" (10 cards), so this matches the site and is not an error.
- Ex. 7 Lys. 12.6 ὡς εἶέν τινες … ἀχθόμενοι: existential 'there were some who were vexed' or periphrastic. The parts allow both. Not changed.

## 6) Open points settled (13 Dec 2026)
- Ex. 10 Ἐλάτεια card key Ἐλατεία — FIXED: obl_opt.fix.tsv sets lemma Ἐλάτεια (text forms Ἐλάτεια, Ἐλάτειαν, Ἐλατείᾳ in GLAUx = proparoxytone with short α); obl_opt.gloss.tsv proposes the entry under the correct key (same gloss as the misaccented key in tools/handouts_glosses.json).
- Ex. 13 ὅ τι carded as ὅς + τις — KEPT: both halves decline (ὅστις); morphologically correct.
- Ex. 5 "…" counted as a token — KEPT: not an error; the tokenizer (roleprep_lib.wordtoks) skips "…", len(r) = 10 = words.
- Ex. 7 εἶέν … ἀχθόμενοι existential or periphrastic — FIXED: current analysis kept; the part now names both readings explicitly (en/ru/ka).
