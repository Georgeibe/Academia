# verbal_adj — review report

All 20 quotations were checked against GLAUx, and the anchored ones also against the site's texts. Isocrates 2.9, 6.90 and 13.21 were also checked in the Perseus TEI. All are verbatim, and all refs are correct at word level. Some GLAUx sentences begin in the previous section, but the quoted words are in the cited one: Anab. 2.4.6, Lys. 31.25, Dem. 24.25, Resp. 10.595c, Mem. 2.1.28, Dem. 9.45, Anab. 2.2.12, Isoc. 2.9, Thuc. 1.79.2. No earlier fix.tsv existed.

## 1) Errors found and fixed
- Ex. 9 Xen. Anab. 1.3.15, ἐμοὶ τοῦτο οὐ ποιητέον. The parts said "grammars usually cite such cases as impersonal". That is false for this passage: Smyth § 2151 quotes this very sentence under the PERSONAL construction ("this must not be done by me").
  - Rewritten: both readings are possible; Smyth reads it as personal; compare the plural ταῦτα ἡμῖν ποιητέον ἐστίν, clearly impersonal (Goodwin § 281, 2).
  - r τοῦτο obj → subj, which now matches the card's nominative.
  - rel for ex. 9 and ex. 10 (Dem. 5.23) → "personal (τοῦτο subject) or impersonal + object; dative of agent" (en/ru/ka).
  - Ex. 10 parts: the same false sentence was replaced by a cross-reference to Smyth § 2151.
- Ex. 7 Pl. Resp. 10.595c: added the speaker context "(Socrates, of Homer:)" to the tr in all 3 languages. The context was checked in GLAUx.
- Ex. 8 Xen. Mem. 2.1.28:
  - εἴτε (×2): card lemma τε → εἴτε.
  - ὑπό τινος πόλεως: r iobj → adv (prepositional phrase, as elsewhere in the handout).
- Ex. 13 Xen. Anab. 2.2.12, σταθμούς: r obj → adv. The parts already called it an accusative of extent.
- Ex. 18 Thuc. 1.79.2, πολεμητέα: "a favourite of Thucydides" → "especially frequent in Thucydides (Smyth § 1052)".
- Lemmas of verbal adjectives. The cards had copied the GLAUx verb lemmas, against the site's own -τέος entries:

  | Example | Form | Card lemma | Corrected lemma |
  |---|---|---|---|
  | 7 | ῥητέον | λέγω | ῥητέος |
  | 10 | φυλακτέον | φυλάσσω | φυλακτέος |
  | 12 | ἐπιμελητέον | ἐπιμέλω (wrong verb) | ἐπιμελητέος |
  | 14 | ἀγωνιστέον | ἀγωνίζω | ἀγωνιστέος |
  | 15 | βουλευτέον | βουλεύω | βουλευτέος |
  | 16 | σκεπτέον | σκοπέω | σκεπτέος |
  | 17 | ἀδικητέον (×2) | ἀδικέω | ἀδικητέος |
  | 18 | πολεμητέα | πολεμέω | πολεμητέος |

- Other card parses:
  - ὁμοίως (ex. 4, 15) and ῥᾳδίως (ex. 19): "adjective" → adverb.
  - τιμωμένους (ex. 4): middle → passive participle.
  - βασιλευόντων (ex. 16): gen. pl. neuter → masculine ("those who reign").

## 2) Theory changes
- "What it is":
  - Sources added for the stem rule (Goodwin 1879 § 117, 8; Smyth § 471).
  - ἰτέον is from the present stem of εἶμι (Smyth § 471 a).
  - English "dative of agent" now gives the site term "dativus auctoris".
- "Two constructions": "The meaning is the same; the impersonal type is far more frequent in prose" → "Both express the same necessity; the personal type stresses the subject, the impersonal the action; the impersonal type is the more common" (Smyth §§ 2149–2150). The table itself was checked and is correct: Smyth § 2151 (personal only from verbs taking the accusative), § 2152 and § 2152 a (accusative agent); Goodwin § 281.
- "-τός":
  - Removed the unsupported "more often (b) 'can be done'". Smyth § 472, Goodwin § 117, 8 N. 1 and CGCG 37.4 give the two senses without ranking them.
  - Replaced the muddled list, which presented λυτός (two passive senses) as if it showed an active sense and cited ἀδύνατος (not in Smyth § 472). New wording, sourced from Smyth § 472 and CGCG 37.4: ἀόρατος 'unseen/invisible' (both passive senses); μεμπτός 'blamed, blameworthy / blaming'; ἄπρακτος 'not done / doing nothing, unsuccessful'; δυνατός 'possible / able'.
- "Pitfalls":
  - The accusative-agent example now gives the full negated sentence, οὐδενὶ τρόπῳ φαμὲν ἑκόντας ἀδικητέον εἶναι (Crito 49a; Smyth § 2152 a; CGCG 37.3 N. 1). The bare "ἑκόντας ἀδικητέον εἶναι = (we) must willingly do wrong" taught the opposite of the source.
  - The made-up "πολεμητέα ἐστίν" was replaced by the attested ἐψηφίσαντο … πολεμητέα εἶναι (Thuc. 1.88; Goodwin § 281, 2; Smyth § 2152).
  - Added a source for γυμναστικῇ θρεπτέοι (Resp. 3.403c).
  - New bullet on the two meanings of πειστέον, with Resp. 4.421b–c (CGCG 37.3 N. 2; Smyth § 2152).
  - The -τέας/-τεύς bullet was corrected: γραμματέα is the acc. sg. of γραμματεύς, not a word in -τέας.
- "See also":
  - "(1879)" added to Goodwin.
  - Added Smyth §§ 471–473, 1052, 1488, 2149–2152; CGCG 23.29, 23.34, 37.1–4.
  - Янзина's urok 26 reference made precise: § 6, p. 196.
  - Verified as cited: Goodwin 1879 § 117, 8, § 188, 4, § 281; Янзина урок 27 § 2 p. 204; Начальный курс II pp. 113–114, III p. 17 and p. 62.

## 3) ChatGPT remarks
None of the remarks in the brief concerns verbal_adj.

## 4) Card fixes
16 lines in /tmp/rv/verbal_adj.fix.tsv (new file). r changes in ex. 8, 9 and 13 (0-based 7, 8, 12).

## 5) Unresolved / disputed; lexicon
- In accusative-and-infinitive (Dem. 9.45, Crito 49a, Thuc. 1.79.2) the impersonal -τέον/-τέα is parsed as accusative, following GLAUx. A "nominative" analysis is also defensible. Left unchanged.
- Resp. 4.421b–c: CGCG cites 421b, while GLAUx places πειστέον in 421c. Cited as "421b–c".
- Lexicon has no entries for ἀδικητέος, πολεμητέος, δοκιμαστέος, εἰσοιστέος, θρεπτέος. The cards use these lemmas, so entries should be added.
- Lexicon headword for διδακτός reads "διδακτός, ή, όν, ός", which has a stray "ός".

## 6) Open points settled (13 Dec 2026)
- -τέον/-τέα in acc.-and-infinitive parsed accusative — KEPT: the predicate of an infinitive with accusative subject stands in the accusative (cf. ἑκόντας … ἀδικητέον εἶναι, Crito 49a); the neuter form is identical, so acc. (as GLAUx) is the better parse.
- Resp. 4.421b–c — KEPT: "421b–c" covers both CGCG's and GLAUx's location.
- No lexicon entries for ἀδικητέος, πολεμητέος, δοκιμαστέος, εἰσοιστέος, θρεπτέος — KEPT: all five cards already show glosses (handout gloss data, e.g. tools/handouts_glosses.json for δοκιμαστέος, εἰσοιστέος, θρεπτέος).
- διδακτός headword with stray "ός" — KEPT: already fixed ("διδακτός, ή, όν").
