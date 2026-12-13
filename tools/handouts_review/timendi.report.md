# Review: timendi — Clauses after verbs of fearing (verba timendi)

What I checked:
- All 20 examples against GLAUx: verbatim text, ref, anchor and context sentences. Ex. 11 (Pl. Resp. 368b) and ex. 19 (Dem. 1.18) differ only by the GLAUx split artefacts "οὐ -δ’" and "τα- θατέρου".
- Every r array, word by word, and every ru/ka translation against the en.
- The intro in en/ru/ka against Smyth §§ 2186, 2220–2239; Goodwin 1879 § 218 with N. 1–3 (pp. 262–263); Goodwin 1900 §§ 1378–1380; Goodwin MT §§ 365–377; KG II § 553 b; CGCG 43.1–43.6 and 34.10; Янзина pp. 218 and 257; Начальный курс II, урок 32, pp. 16–17; Штеле § 118 c (pp. 124–125).
- Every Greek phrase quoted in the intro, in GLAUx: Isoc. 12.75, Thuc. 4.108.1, Thuc. 5.105.3, Pl. Grg. 457e and 462e, Pl. Cra. 436a, Pl. Phlb. 13a, Dem. 9.75, Xen. Anab. 3.5.3, Lys. 13.51, Xen. Cyr. 5.2.12.
- No passage is reused from used_examples.tsv or from the other new handouts.
- The handout is consistent with negation, purpose, impediendi and curandi.

## 1. Errors found and fixed (/tmp/nh/out/timendi.json)

| Place | Before → after | Reason / source |
|---|---|---|
| intro 4 (future indicative), en/ru/ka | "It is more usual after ὅπως μή" → "It is somewhat less rare after ὅπως μή, as after verbs of effort (Goodwin 1879 § 218 N. 1)" | Smyth § 2231 says only "sometimes". Goodwin N. 1 says μή + future is "very rarely used", but ὅπως μή "is sometimes used here". The old wording could be read as "more usual than the subjunctive". |
| intro 4 (μὴ οὐ + optative), en/ru/ka | "rare (Smyth § 2225 b) … One instance: Xen. Anab. 3.5.3" → "rare, and Smyth calls the instances suspect … The passage Smyth names: …" | Smyth § 2225 b: "rare and suspicious (X. A. 3.5.3)". |
| intro 4, en/ru/ka | "μὴ οὐ normally keeps the subjunctive (examples 9, 10)" → "(example 9; example 10 has the subjunctive after a primary tense)" | Ex. 10 (Oec. 16.6) depends on δεῖ, which is not a past tense. |
| intro 7, ru | «(с прошедшим формой: …)» → «(с формой прошедшего времени: …)» | The Russian was ungrammatical. |
| ex. 15, ka tr | თავად მე არ მომიბრუნდეს → თავად ჩემს წინააღმდეგ არ შემობრუნდეს | მომიბრუნდეს means "turn towards me". ἐπ’ αὐτόν με τράποιτο means "turn against me". |
| ex. 16, part συλληφθήσοιτο, en/ru/ka | "Smyth § 2231 calls it the only instance" → "… the only instance after ὅπως μή (for three future optatives after plain μή see § 2229 a)" | § 2229 a lists X. H. 6.4.27, X. M. 1.2.7 and P. Euth. 15d after μή. The old note was over-general. |
| ex. 20, ka tr | თქვენ კეთილად გექცევიან → თქვენდამი კეთილად არიან განწყობილნი | εὖνοι means "well disposed", not "treat you kindly". |
| ex. 12, r and part οὐκέτι | conj → adv | Site practice: in the built handouts μηκέτι, μήποτε, μηδέποτε and οὐδαμῶς are coded adv, and the new curandi does the same. |

## 2. Intro changes
Only the four intro fixes in the table above. All other § and page references were verified and are correct:
- Smyth 2221 a (μή is not "whether"), 2222 (origin), 2224 a, 2225 a–b, 2226 (vivid subjunctive, "especially Thucydides"), 2228, 2229, 2230–2232, 2233 a, 2234–2238 a, 2186 c.
- Goodwin MT 373 (Grg. 457e), 375 (Crat. 436 B = GLAUx 436a), 368 (Lys. 13.51).
- CGCG 43.3 n. 1 (aspect only) and n. 2 (oblique optative vs retained subjunctive).
- НК II, урок 32: the advice to translate with an infinitive when the subject is the same is really there ("боится прийти").

## 3. Author's doubtful points — verdicts
- Ex. 13: ἣν as the object of ἄγοντες, with the proleptic object of δέδοικα as the alternative. **Accept.** Both readings are stated in all three languages. Goodwin MT 369, 2 renders it "enjoying peace".
- Ex. 6: μοι as dative of disadvantage / ethic dative (iobj). **Accept.** The GLAUx alternative is mentioned.
- Ex. 15: optative by assimilation (cf. Smyth § 2186 c). **Accept.** § 2186 c covers final and object clauses, "rarely in prose".
- Ex. 16: the document is the subject of συλληφθήσοιτο. **Accept.** The next sentence (he destroys the γραμματεῖον) supports it.
- Ex. 17: πορευομένων is a genitive absolute without an expressed subject. **Accept.** Goodwin MT 365 quotes the sentence.
- Ex. 14: ἦν (ἦν δ’ ἐγώ) is from ἠμί. **Accept.** I added a card fix for the lemma.
- Ex. 10: generic accusative φοβούμενον with first-person γνῶ. **Accept.** The point is stated.
- Lys. 13.51 MSS and Dem. 9.75 v.l.: correctly attributed to Smyth §§ 2232 and 2231. **Accept.**
- Crat. 436a vs Goodwin's 436 B: **accept** the GLAUx section.
- Sister-handout titles: all match index.json and the new files.
  - curandi: «Придаточные после глаголов стремления и заботы»
  - impediendi: «Конструкции после глаголов препятствия»
  - interrog: «Прямые и косвенные вопросы» / „პირდაპირი და ირიბი კითხვები“
- Georgian advice (არ + კავშირებითი ≈ μή; „რომ … ვერ/არ“ + მყოფადი ≈ μὴ οὐ): it is sound, and the examples read naturally. A native-speaker check is still advisable (point 5).

## 4. Card fixes / glosses
- 20 card fixes (timendi.fix.tsv):
  - 16 fear-clause μή: adverb → conjunction. This follows the reviewed practice in negation ex. 12–14 and purpose ex. 19. μή in ὅπως μή and in εἰ μή / μὴ βοηθεῖν is left as an adverb.
  - κακηγορουμένῃ: middle → middle/passive (LSJ: Pass. Pl. R. 368b).
  - ἀξίως: adjective → adverb.
  - ἦν: lemma εἰμί → ἠμί.
  - εἰληγμένης: perfect middle → middle/passive.
- 6 glosses (timendi.gloss.tsv): ἀφωνία, κακηγορέω, τηνικάδε, γραμματεῖον, παρακρούω, Μενέξενος.

## 5. Points still open
- Purpose ex. 20 (δέδοικα μή) still parses μή as an adverb in the built site, while purpose ex. 19 has conjunction. This is outside this handout; harmonise it when convenient.
- The Georgian translation advice in intro 7 should be read by a native speaker.
- The cards were not regenerated: mkcards.sh runs git, which is forbidden here.
