# Review: dat_eth (Ethic dative), reviewed together with dat_comm

## 1. Errors found and fixed (in the JSON)
- Ex. 20 (Pl. Resp. 1.343a), tr en: "you, who thanks to her can't even tell sheep from shepherd" → "you, who — to her shame — can't…". Ka: „მისი წყალობით“ → „მისდა სამარცხვინოდ“. Reason: "thanks to her" turns the dative into a cause. Smyth, KG and Stallbaum (quoted in KG) take it as the nurse sharing the disgrace. The intro table already said "to her shame", so the example now agrees with it.
- Ex. 11 (Pl. Symp. 193b), tr ka: „ერიქსიმაქოსმა … ნუ იფიქრებს“ → „ერიქსიმაქოსი … ნუ იფიქრებს“. A future-series verb takes the subject in the nominative, not the ergative.
- Ex. 12 (Dem. 19.296), tr ka: removed the doubled negative „ნუ, გთხოვთ, ნურავინ…“ → „გთხოვთ, ნურავინ…“.
- Greek of all 20 examples verified verbatim in GLAUx. Ex. 12, 13 and 20 differ only by GLAUx token splits (μη -δ’, οὐ -δέ). Refs follow site abbreviations (Pl. Resp., Tht., Symp.). Ex. 6 and 8 occur several times in Lysias; I checked the right section. Nothing appears in used_examples.tsv.

## 2. Intro changes
- Block 1, ka: „პირველი ან მეორე პირის პირის ნაცვალსახელის“ (doubled „პირის“) → „პირველი ან მეორე პირის ნაცვალსახელის“.
- Block 2: "unstressed (enclitic) pronoun μοι, σοι, or ἡμῖν, ὑμῖν" → "unemphatic pronoun: usually the enclitic μοι, σοι, in the plural ἡμῖν, ὑμῖν", in en, ru and ka. Reason: ἡμῖν and ὑμῖν are not enclitic in Attic.
- Block 6: "the ethic dative is only a first- or second-person pronoun" contradicted the handout's own ex. 20 (αὐτῇ). Changed to "almost always … (third person very rarely, ex. 20)" in en, ru and ka. dat_comm now uses the same wording.
- Checked and correct, no change needed:
  - Smyth § 1486 with a and b: "Dative of Feeling"; μέμνησθέ μοι, Pl. R. 546d, Hdt. 5.92η and 5.30, X. C. 1.3.2; τοι as a petrified dative of feeling; αὐτῇ in R. 343a; "Sometimes the idea cannot be given in translation"; "a form of 1481".
  - Goodwin 1879 § 184, 3, N. 6 ("force of for my sake … sometimes cannot easily be translated", p. 232) and § 184, 5 (ὡς ἐμοί).
  - Goodwin 1900 § 1171 (D. 18.178, p. 248).
  - KG I § 423, 18 d (p. 423: X. Cy. 1.3.2, 1.3.15, Hier. 8.2, Pl. Ap. 20e, Hdt. 5.92, 7 and 5.30, third person in Pl. Civ. 343a).
  - CGCG 30.53 (Xen. Cyr. 1.3.2, Hdt. 5.92η.4).
  - Yanzina p. 240 («дательный нравственного участия», Krylov).
  - Начальный курс III Dativus 18, p. 64 (Pl. Resp. 343a); τοι = σοι, p. 92.
  - Штеле § 78 b (Μή μοι θορυβήσητε).
- Boundary with dat_comm is now consistent in both directions:
  - both: the ethic dative adds no participant;
  - both: it is "a form of" the dative of advantage (Smyth § 1486 b);
  - court formulas are ethic, with an advantage alternative, and dat_comm uses none of them;
  - εἰπέ μοι is an indirect object in both;
  - the dat_comm ex. 15 note contrasts the interest ἡμῖν with Goodwin's ethic πῶς ἡμῖν ἔχεις.

## 3. Author's doubtful points: verdicts
- Ex. 19 ref "Hdt. 5.92η.4" (gx gives 5.92G.4): keep η. It is the standard citation and the one CGCG itself uses ("Hdt. 5.92η.4"). If the build insists on the gx form, use 5.92G.4.
- Court formulas (ex. 6–10): keeping them as ethic, with the advantage reading stated, is sound (Smyth § 1486 b; Штеле § 78 b).
- Ex. 15 and 16: KG lists both as ethic. The advantage alternative stated for ex. 16 is fair.
- Ex. 20: third-person ethic, per Smyth § 1486 a, KG and НК. The alternative is stated; the translation is now aligned (see 1).
- Ex. 6, μάρτυρες as a vocative: agreed. The card parse is now vocative, matching the role "-" and the analysis.
- Role iobj for the ethic dative: consistent with dat_comm and ROLES2.md.
- Pl. Leg. 680c rejected: right.
- Only 4 examples come from texts on the site: accepted; the Apology passages are already used elsewhere.
- Sister title "Emphatic and limiting particles (…)" in ru and ka: the part_emph handout has not been written yet (no out file). Its ru/ka titles must be inserted when it exists.

## 4. Card fixes and glosses
- dat_eth.fix.tsv: 5 fixes.
  - ex. 2 ἔστ’: lemma ἔστε, a conjunction, not an adverb.
  - ex. 4 αὐτῶν: masculine ("of theirs" = the thinkers).
  - ex. 6 and 7 μάρτυρες: vocative.
  - ex. 12 σῳζέσθω: middle/passive (passive sense "be saved").
- dat_eth.gloss.tsv: 7 glosses.
  - δεῖνα, κορυζάω, κωμῳδέω, ἐπιστολιμαῖος, Ἀρταφρένης, Ἐρυξίμαχος.
  - Ὑστάσπης: the site lexicon glosses only the Cyropaedia's Hystaspas (a friend of Cyrus), which is wrong for Hdt. 5.30 (the father of Darius). The new gloss covers both.

## 5. Points still open
- ru/ka title of the part_emph sister handout (see 3).
- Hdt. ref format (η vs G): owner's choice.
