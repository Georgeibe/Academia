# Review: attica (Attic syntax: neuter plural subject with a singular verb, schema Atticum)

## 1. Errors found and fixed (in the JSON)
- **Ex. 12 (Pl. Phd. 103c), tr ru.**
  - Before: «я не говорю, что меня ничто не смущает» ("nothing troubles me"). That drops πολλά, the very subject the example is about, and does not match en/ka.
  - After: «я не говорю, что многое меня не смущает».
- **Checked against GLAUx (verify script): no change needed.**
  - All 20 Greek texts are verbatim; refs and anchors are right. Plato refs follow the site form.
  - No passage is in used_examples.tsv. The flagged refs (Anab. 4.4.2, Apol. 33c, Lys. 1.17, Apol. 28a, Thuc. 2.89.7) are other sentences of the same section.
  - Ex. 17 (Lys. 3.37) carries a "tok" field although it is prose. GLAUx has the sentence (0540-003) with the same lemmas and tags, so the tok entries are correct. I left the field in place; it is harmless.

## 2. Intro changes
- **Block 4, "Outside Attic".**
  - Before: "Homer uses the plural verb much more often (Smyth § 959 a)". This misreports Smyth, who says that Homer uses the singular three times as often as the plural.
  - After (en/ru/ka): "Homer still prefers the singular verb, but only about three times as often as the plural".
- **Block 4, "Things of different gender" (ex. 11).**
  - Smyth § 1057 is stated for predicate adjectives, so it is now cited as such.
  - Added Smyth § 2502 d (a neuter relative agreeing with the idea rather than the antecedent).
  - "governs ᾕρηκεν … αἱρήσει" changed to "is the subject of the singular ᾕρηκεν … αἱρήσει" in all three languages.
- **Block 4, ἔστιν ἅ.**
  - Before: "the fixed phrase keeps the singular (cf. Smyth § 2513)". This is inaccurate: Smyth § 2513 gives εἰσὶν οἵ as the normal plural, with ἔστιν οἵ less often.
  - After: with the neuter relative the singular ἔστι is regular (ex. 20); with a masculine relative Attic usually has εἰσὶν οἵ, less often ἔστιν οἵ.
- **Block 4.** "Goodwin § 135" is now marked "1879" (3 places per language), as in the See-also list.
- **Block 8.** Штеле is now cited as § 68 a. The book's index has "Подлежащее 68; Сказуемое 68". The same index gives "dat. sociativus 80", which matches § 80 in dat_soc, so these index numbers are § numbers.
- **Verified and correct, no change needed.**
  - Smyth § 958; § 959 with a (the quotation "Attic regularly uses the singular verb" is exact); § 960 (δόξαν / δόξαντα ταῦτα); § 961 (Pindaric construction, P. R. 462e); § 1003 a; § 1052 (ἀδύνατα ἦν, ἑτοῖμα ἦν T. 2.56).
  - Goodwin 1879 § 135, 2 and N. 1 (p. 193; "Several are found in Xenophon"); Goodwin 1900 § 899, 2.
  - KG I § 364 with Anm. (p. 64: "einheitliche Masse"; participle and predicate adjective stay plural; δόξαν ταῦτα); § 365 a–b (pp. 64–65; "Jedoch: Th. 1, 58 τὰ τέλη … ὑπέσχετο"; Pl. Lach. 180e).
  - CGCG 27.2.
  - Yanzina урок 3, § 7, pp. 60–61 (the Russian rule is quoted verbatim apart from the capital letter).
  - НК III p. 65 (ζῷα τρέχει, «зверье бегает»).
  - Greek quoted in the intro, verified in GLAUx: Pl. Lach. 180e τὰ … μειράκια … ἐπιμέμνηνται; Thuc. 4.1.3 ἀδύνατα ἦν.
  - Consistency with ad_sensum: same terms (σχῆμα Ἀττικόν, collective whole, the regular agreement in Attic prose) and same sources. The exceptions are referred to that handout by its exact title. Nothing contradicts it.

## 3. Author's doubtful points: verdicts
- **Scope** (only the rule, no plural-verb examples): right. This matches how ad_sensum divides the material.
- **Ex. 11** (ἅ ← διαβολή + φθόνος, via Smyth § 1057): acceptable as an analogy. It is now worded so, with § 2502 d added (see 2). It is the least prototypical example, but the agreement facts are certain.
- **Ex. 16** (ἡμῖν interest vs. agent): both readings are stated in all three languages. That is enough.
- **Ex. 20** (ἔστι δὲ ἅ bracketed): fine. The intro note is corrected (see 2).
- **Ex. 5** (πλέα): confirmed as neuter plural of πλέως. LSJ s.v. σκηνάω quotes this very passage (τὰ ἱερά, ἐν οἷς ἐσκήνηντο). The card is fixed (see 4).
- **Ex. 8 ὀρθίους, ex. 15 ἀφεστηκότα** (pnom), **τούτων** (iobj): consistent with ROLES2.
- **Ex. 7** (ὦ conj, vocative "-"): correct per ROLES2.
- **Georgian advice** (inanimate plural subject with a singular verb): correct for Georgian usage and useful. It is a statement about Georgian, not about a Greek grammar, so it needs no source.

## 4. Card fixes and glosses
- attica.fix.tsv: 6 fixes.
  - ex. 1 τὰ τοξεύματα: accusative → nominative. It is the subject of the example; the old card contradicted the analysis.
  - ex. 5 πλέα: feminine singular → neuter plural.
  - ex. 14 παραλελειμμένα, εἰρημένων and ex. 15 λεγόμενα: "middle" → "middle/passive"; the meaning is passive.
- attica.gloss.tsv: 8 glosses (Μελησίας, οὔτι, παρασιτέω, σκηνάω, συσσιτέω, ἀπειρία, ἀτολμία, ἐναποθνῄσκω).
- Ex. 17 has a tok field, so no card fix is possible there; its tok entries were checked and are correct.

## 5. Points still open
- Comparison block: "hence the traditional name ‘Attic’" is a reasonable explanation, but none of the grammars read states it. It can stay as a plain inference.
- Checks re-run after the edits: JSON valid, 20 examples, r lengths, parts in g, no links, all languages filled. mixed_script: clean.
