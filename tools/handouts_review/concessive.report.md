# concessive — Concessive clauses and phrases: review report

I reviewed all 20 examples, all intro blocks and the See-also block. No earlier fix file existed, so this is the first pass of fixes. All 20 quotations match GLAUx word for word, accents included. In ex. 8, 9 and 10, GLAUx prints the crasis κἂν as "κα- κἂν"; this is a tokenisation artefact, not a real difference. All refs and anchors are correct (Euthd. 287e, Isoc. 15.11, Thuc. 8.96.1, Dem. 18.145 and the others checked in context). Author balance: Xen. 6, Pl. 5, Thuc. 3, Lys. 2, Isoc. 2, Dem. 2. The JSON is valid and len(r) equals the word count in every example. Scratch files and scripts are in /tmp/rv/w_concessive/ (backup: concessive.before.json; edits: edit_con.py).

## 1. Errors found and fixed (handout JSON)
- **Ex. 2 (Xen. Mem. 2.2.7)**, rel and εἰ καί part (en/ru/ka). CGCG 49.19 quotes this very sentence as a neutral condition ("even if she has done all these things"). Since Lamprocles does not dispute the facts, "although" and "even if" both fit. The rel and the part now say so: "‘although’ (fact granted; ‘even if’ also possible)".
- **Ex. 7 (Xen. Oec. 2.12)**, τύχοι ἔχων. The part now gives both readings of the optative: the oblique optative after the past ἐδόκει (for ἐὰν … τύχῃ), or a simple remote supposition (εἰ + opt.).
- **Ex. 10 (Pl. Symp. 212e)**, tr en: "But I — laugh if you like — I know…" → "But I, even if you laugh, still know perfectly well that I am telling the truth." The old wording turned the concessive clause into an imperative, which is the wrong model in this handout, and it lost ὅμως.
- **Ex. 11 (Pl. Apol. 20e)**, part "μέγα λέγειν" ("adv. acc.") → "τι … μέγα λέγειν". μέγα agrees with τι: "to say something big", i.e. "boast". This is now consistent with the cards (τι obj, μέγα attr). I also added a note that Smyth § 2381 quotes this sentence.
- **Ex. 13 (Pl. Euthd. 287e)**: added a part for ὅτι χρῇ. ὅτι = ὅ τι, and χρῇ is a present subjunctive (deliberative) after (οὐκ) ἔχω. Smyth §§ 2546 and 2549 quote the parallel οὐκ ἔχω ὅ τι χρήσωμαι τοῖς λόγοις from the same dialogue (Euthd. 287c, checked in GLAUx).
- **Ex. 17 (Xen. Cyr. 3.2.15)**, tr en/ru/ka. The old version turned the participle into a main clause ("how little we can foresee — and how much we undertake"), so the concession was lost. New en: "Cyrus, how much we men undertake to do, though we can foresee so little of the future!" (ru/ka the same). The δυνάμενοι part now notes that Goodwin 1879 § 277, 5 and Янзина p. 167 use this sentence as their model concessive participle.
- **Ex. 18 (Xen. Anab. 3.1.10)**, φοβούμενοι: "concessive only through ὅμως" was over-categorical → "the contrast with συνηκολούθησαν is made explicit by ὅμως" (en/ru/ka).

## 2. Theory changes
- **How to recognise**: "καίπερ (in classical prose only with a participle)" → "practically only with a participle; with a finite verb only in isolated cases" (K–G II § 578, Anm. 3, p. 490). K–G's own instance is Pl. Symp. 219c, but GLAUx (Burnet) reads καὶ περὶ ἐκεῖνό γε there, so even that case is textually doubtful.
- **Types table**: εἰ καί "as a rule grants a fact" → "commonly grants a fact" (Smyth § 2375 "commonly admits").
- **εἰ καί vs καὶ εἰ paragraph**: "καί belongs to the whole clause / to εἰ" could be read as the opposite of CGCG 49.20, which describes καὶ εἰ as having scope over the whole εἰ-clause. The paragraph is rewritten to fit all the sources: in εἰ καί the καί stands inside the clause and goes with its content; in καὶ εἰ it stands before the conjunction and strengthens the condition as a whole (Smyth §§ 2372, 2375; Янзина p. 167; K–G II § 578, 2). Added Smyth § 2378 (εἰ καί = "even if"), a corrected wording of § 2374 ("rejects a strict rule"), and CGCG 49.20 ("in practice the difference is often very slight"). The Янзина remark that was only in ru is now in en and ka as well.
- **Pitfalls**:
  - The quotation of Anab. 6.1.13 is completed: ἤροντο εἰ καὶ γυναῖκες συνεμάχοντο **αὐτοῖς**; ru/ka already translated "with them".
  - The Янзина ref (lesson 23, note 7) for Anab. 1.3.20 was added to en.
  - καίτοι + participle: "very rare in classical Greek, common later" → "rare, if found at all, in classical Greek (Smyth § 2893 b: best attested in Pl. Rep. 511d)". I could not confirm "common later" in the local sources, so it was dropped.
  - New pitfall: κἂν εἰ is often simply καὶ εἰ, whatever the mood of the verb (Smyth § 1766 b).
- **See also**: added Smyth § 1766 b; Kühner–Gerth II § 578, pp. 488–490 (Anm. 1, 3); CGCG 49.19–49.21, 52.44, 59.23. The Goodwin § 277, 5 entry now notes that its example is Cyr. 3.2.15.
- **References checked in the local files and correct**: Goodwin 1879 § 277, 5 + N. 1 (b) p. 301, § 278 p. 302, § 283, 2 and 4 p. 308; Smyth §§ 2066, 2070 c, 2082–2083, 2369–2382, 2893; Янзина lesson 23 § 3 p. 167 (notes 7–9), lesson 19 § 4 pp. 139–140, lesson 25 § 4 (table on p. 182, note 20); Нач. курс III pp. 54 and 74.
- **Intro quotations checked in GLAUx**: Pl. Apol. 32a, Xen. Anab. 1.3.20, Xen. Anab. 6.1.13, Thuc. 8.40.3.

## 3. ChatGPT remarks
None of the remarks in the brief concern concessive.

## 4. Card fixes
28 lines in /tmp/rv/concessive.fix.tsv (a new file):
- καί in εἰ καί / καὶ εἰ / καὶ τότε / καὶ οὕτω: conjunction → adverb ("even, also") in ex. 3, 4, 5, 6, 7, 12, 19.
- Ex. 4 (Thuc. 6.11.1): τῶν, πολλῶν, ὄντων neuter → masculine (the Sicilians); χαλεπῶς → adverb.
- Ex. 5 (Lys. 7.16): ἐξημάρτανον 1 sg → 3 pl (the slaves).
- κἂν (ex. 8, 9, 10) → "crasis of καί + ἐάν · conjunction".
- Ex. 9 (Dem. 18.97): καθείρξας lemma κατείργω → καθείργνυμι, matching the part analysis; the aspirated θ shows the stem of εἵργω "shut in".
- Ex. 10 (Pl. Symp. 212e): γελᾶτε indicative → present subjunctive (after κἄν).
- Ex. 13 (Pl. Euthd. 287e): ὅτι → ὅστις, relative pronoun acc. sg. n.; χρῇ indicative → present middle subjunctive.
- οὔτε lemma τε → οὔτε (ex. 3 and 15, two each).
- Ex. 15 (Thuc. 8.96.1): οὐδέν acc. → nom. sg. n.
- Ex. 16 (Dem. 18.145): ἀθλίως, κακῶς → adverb.
- Ex. 19 (Lys. 12.73): διακείμενοι perfect → present middle/passive participle.
- Ex. 20 (Pl. Apol. 17a): γε adverb → particle.

## 5. Unresolved / disputed points; lexicon
- Ex. 16, αὐτοῦ τοῦ πολέμου: the card parse is "personal pronoun", but here αὐτοῦ is intensive ("the war itself"). The allowed parse list has no intensive parse, so the card was left as it is. The part analysis does not contradict it.
- Ex. 6 (Thuc. 3.47.4), μόνον: an adverb on the card. It can also be read as a predicative adjective with ὅ. Left unchanged.
- Lexicon (data/lexicon.json):
  - **καθείργνυμι** has no entry. **κατείργω**, the lemma on the old card, has no entry either.
  - **τηλικοῦτος**: the en gloss "so great" lacks "of such an age", which ru/ka have and which ex. 14 needs.
  - **κἄν** has an empty entry.
  - **ἔπος**: the en gloss "a word, so to speak" mixes the gloss with the idiom ὡς ἔπος εἰπεῖν.
  - **οἰκίσκος**: ru «клетка; домик» / ka "გალია; სახლაკი" put "cage" first; in Dem. 18.97 the sense is "small room".

## 6) Open points settled (13 Dec 2026)
- Ex. 16 αὐτοῦ (τοῦ πολέμου) intensive, card "personal pronoun" — KEPT: the site parses every form of αὐτός as "personal pronoun" (no intensive parse in parses_allowed.txt; same in all handouts); the intensive use is shown by role attr in r and by "the war itself" in lit/tr (en/ru/ka).
- Ex. 6 (Thuc. 3.47.4) μόνον adverb vs predicative adjective with ὅ — KEPT: GLAUx tags μόνον as adverb (d, ADV of ἐστι); "what alone is still allied" fits both readings and the word lies outside the concessive construction.
- Lexicon καθείργνυμι / κατείργω missing — FIXED: proposed an entry for καθείργνυμι (card lemma of ex. 9 καθείρξας) in concessive.gloss.tsv, from LSJ (which cites this very passage, D. 18.97).
- Lexicon τηλικοῦτος en lacks "of such an age" — KEPT: already fixed in lexicon.json: "so great; (of persons) of such an age, so old (or so young)".
- Lexicon κἄν empty — FIXED: proposed a full en/ru/ka entry in concessive.gloss.tsv (LSJ s.v. κἄν; Вейсман).
- Lexicon ἔπος en mixes gloss with ὡς ἔπος εἰπεῖν — KEPT: already fixed: "word; (pl.) epic verses, poetry" with the idiom on a separate line in en/ru/ka.
- Lexicon οἰκίσκος ru/ka put "cage" first — KEPT: already fixed: ru «комнатка, каморка; клетка», ka "პატარა ოთახი; გალია".
