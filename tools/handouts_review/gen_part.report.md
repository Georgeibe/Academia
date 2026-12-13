# gen_part — review report

Scope: all 20 examples (quotation, reference, anchor, bracketing, `rel`, `parts`, `lit`/`tr` en/ru/ka, `r`), all word cards, all six intro blocks with their references. No earlier fix.tsv or report existed for this handout. The JSON showed no partial edits that needed undoing. Backup of the state before this review: /tmp/rv/w_gen_part/gen_part.before.json.

Quotations: all 20 are verbatim against GLAUx (the only token differences are GLAUx's split spelling `οὐ -δ’`, `οὔ -τε`). The 8 site texts (anabasis-1-10, cyropaedia-2-3, anabasis-1-6, anabasis-1-9, memorabilia-2-4, apology-17/29/23) match the site's own text. References are correct. Note on Lys. 1.7: GLAUx starts that sentence under § 6 and switches to § 7 inside it at ὦ Ἀθηναῖοι. In the standard division § 7 begins with ἐν μὲν οὖν τῷ πρώτῳ χρόνῳ, so I kept "Lys. 1.7". I could not open an online edition to confirm this, so it stays doubtful (see 5).

## 1) Errors found and fixed (examples)
- Ex 3 (Xen. Anab. 1.6.10), `rel`: "genitive of the object, Goodwin § 171" → "genitive of the part + accusative of the person (Goodwin § 171, 1, Note; Smyth § 1346 classes it as partitive)". Goodwin § 171 never uses the term "genitive of the object". His Note to § 171, 1 quotes this very passage, and so does Smyth § 1346.
- Ex 4 (Anab. 1.9.26), `rel`: "genitive of the object (partitive in origin)" → "genitive with a verb of tasting (Goodwin § 171, 2; Smyth § 1355 counts it as partitive)".
- Ex 6 (Xen. Hell. 7.2.19), `rel`: "genitive of time with an adverb (not partitive proper)" → "kept apart here; Goodwin § 182, 2 explains it as partitive or separative, Smyth §§ 1439–1440 as partitive". Smyth § 1440 says "Most of the genitives in 1439 are partitive", and § 1439 has πόρρω … τοῦ βίου.
- Ex 10 (Pl. Resp. 403e), `rel`: "not partitive proper" contradicted the grammars. Goodwin § 168 lists ποῦ τῆς γῆς as partitive, and Smyth § 1439 quotes this exact passage (εἰδέναι ὅπου γῆς ἐστιν), calling it partitive in § 1440. New wording: kept apart here; partitive in Goodwin § 168 and Smyth §§ 1439–1440.
- Ex 11 (Pl. Hp. Mi. 375a) and Ex 12 (Hdt. 1.43.2), `rel`: "genitive of the object (not partitive proper)" → genitive with verbs of missing / hitting (Goodwin § 171, 1; Smyth § 1350, and § 1352, which says it is uncertain whether verbs of missing take a partitive or an ablatival genitive).
- Ex 13 (Thuc. 2.56.4), `rel`: "genitive of place (region)" → "chorographic genitive (Smyth § 1311, under the partitive) + partitive proper".
- Ex 20 (Isoc. 1.42), `parts` μηδέν: the source is added to "(μη- because of the imperative)": Smyth § 2737 a quotes exactly this sentence.
- Ex 20, `tr` ka: „იცოდე, რომ“ ("know that") → „ჩათვალე, რომ“ ("consider that" = νόμιζε).
- Ex 5 (Xen. Mem. 2.4.1), `tr` ka: „ყველა საუნჯეზე უმჯობესიაო“ (a comparative, "better than all") → „ყველა საუნჯეთაგან საუკეთესოაო“ ("the best of all"). The example illustrates superlative + partitive.
- `parts` roles that contradicted `r`: Ex 12 τοῦ Κροίσου παιδός attr → iobj; Ex 15 τῆς τότε πολιτείας attr → iobj; Ex 19 τῆς αὐτῆς παιδείας attr → iobj (in `r` the noun is iobj, the genitive governed by the verb).
- All other `parts`, `lit` and `tr` were checked in context and are correct. Examples: ὧν attracted to ὅς in Ex 7; ὧν … οὐδετέρου referring back to ἀπειρία / ἀτολμία in Thuc. 2.89.6–7; τὴν πολλήν taking the gender of γῆ (Smyth § 1313).

## 2) Theory changes
- "What it is", verbs: "not automatic: it depends on the lexical meaning…" was attributed to Goodwin § 170, but Goodwin § 170, 1 says "Any verb may take a genitive if its action affects the object only in part". New wording: Goodwin states the rule broadly; in practice it depends on the meaning of the verb (en/ru/ka).
- "What it is", neighbouring uses. Old: "partitive in origin, but usually classed as a genitive of the object (Goodwin § 171; the Начальный курс so names it with τυγχάνω, ἁμαρτάνω)". Neither attribution holds. Goodwin § 171 has no such label. Начальный курс ч. II, урок 58, Синтаксис 2 (p. 211) uses "genetivus obiectivus" for verbs of remembering and only adds that τυγχάνω, ἁμαρτάνω also take the genitive. New: Goodwin lists these verbs separately (§ 171); Штеле § 82 b calls it the genitive of the object (checked); Smyth §§ 1345–1355 still counts it as partitive.
- Genitive of place: "Goodwin § 168, N. 3" was the wrong note. N. 3 is about ἔχω + adverb + genitive, while ποῦ τῆς γῆς is in the main text of § 168. Now "Goodwin § 168; § 182, 2". Added that Goodwin § 168, Smyth §§ 1311, 1439–1440 and CGCG 30.29 themselves class these as partitive.
- Sub-types table: the closing note "Only the first group is partitive in the strict sense" is replaced by a statement that this is the handout's own division and that the grammars differ (Smyth: all partitive; Goodwin: verbs separate; Штеле: genitive of the object). The heading "genitive of the object (Goodwin § 171)" now reads "(Goodwin § 171; Штеле § 82 b)".
- "How to recognise": "usually plural or a collective noun" → "often a plural, a collective or a mass noun" (τῆς γῆς, Ex 13). "Not partitive proper" → "kept apart from the partitive proper in this handout (the grammars differ)".
- Pitfalls: superlative + genitive. Added Smyth § 1434: there is also a comparative nuance, but the partitive idea is the stronger. The en wording "Do not take a genitive participle + noun for a partitive: that is a genitive absolute" was categorical. It now matches ru/ka: "usually a genitive absolute, if not governed by any word".
- See also, verified and kept: Goodwin (1879) § 167, 6; § 168 with N. 1–2; § 142, 2, N. 2; § 169, 1–2; § 170; § 171, 1–2; § 182, 2 (all read on the page images/OCR). Янзина урок 3, § 5, с. 60 (read: partitivus, "никогда не ставится между артиклем и существительным" — the handout's "(almost) never" agrees with Smyth § 1307 and Goodwin § 142, 2, N. 2 "rarely"). Начальный курс ч. III, Genetivus 9, с. 60 (read).
- See also, added (all read): Goodwin § 171, 1, Note; Smyth §§ 1306–1319, 1341–1355, 1434, 1439–1440, 1444, 2737 a; CGCG 28.16, 30.21, 30.25–30.26, 30.29, 32.8; Kühner–Gerth I § 414, 5, § 415, 3, § 416 (Anm. 5), § 418, 1 and 3; Штеле § 82 a–b. Page numbers are cited only where I verified them.

## 3) ChatGPT remarks
None of the remarks in the brief concern gen_part.

## 4) Card fixes: 7 lines in /tmp/rv/gen_part.fix.tsv
- ex 2 οὔτε, οὔτε#2: lemma τε → οὔτε.
- ex 11 ἀκουσίως: "adjective" → adverb.
- ex 13 Ἐπίδαυρον: masculine → feminine (Ἐπίδαυρος, ἡ; parts already said f.).
- ex 15 ἵππευον, ἐπεδήμουν: 3rd pl. → 1st sg. (the speaker: "I did not serve in the cavalry nor live in town").
- ex 16 πρώτῳ: lemma πρότερος, "adverb (comparative)" → πρῶτος, adjective dative singular masculine.

## 5) Unresolved, disputed, lexicon notes
- Lys. 1.7: GLAUx's section division differs (see top). Kept 1.7 from the standard text. The online check was blocked, so this is not verified.
- The handout keeps the genitive with verbs of touching/hitting/tasting and the genitive of place/time apart from the "partitive proper". This is a defensible teaching choice, but not the only one. The intro and the `rel` lines now say so instead of declaring one view correct.
- Ex 7 αὐτῶν: taken with ἐθαύμασα (genitive of the person wondered at). Some take it as partitive with τῶν πολλῶν. Not changed.
- Ex 12 ξεῖνος is carded as an adjective (ξένος). It is used as a noun here, but the site cards substantival φίλος/ἐχθρός the same way, so it was left. Ex 12 τοῦ (pronominal article) and Ex 19 αὐτῆς ("the same", carded "personal pronoun") were also left, because parses_allowed has no better string.
- Ex 9 περιιών → lemma περιέρχομαι follows the site convention for compounds of εἶμι (ἰών → ἔρχομαι, ἀπιών → ἀπέρχομαι in lexicon.json). Not changed.
- Lexicon (not edited):
  - The form index has no entry for οὔτε, so cards fall back to τε "and". The headword is also odd: "οὔτε, τε".
  - The form πρωτοσ maps first to πρότερος.
  - Adverbs are carded under their adjectives with adjectival glosses: ἑκουσίως → ἑκούσιος "voluntary". ἀκουσίως has no form entry.
  - Ὀρόντης is used as the lemma key while the headword is Ὀρόντας (Xenophon's form).
  - κρατύς has the headword "κρείττων, ον".

## 6) Open points settled (13 Dec 2026)
- Ex. 16 Lys. 1.7 vs GLAUx 1.6 — KEPT: checked against Bauschatz's translation of Carey's OCT (sites.arizona.edu/jbausch1/?p=200), where § 7 begins "In that initial period, then, Athenians, she was the best of women" = ἐν μὲν οὖν τῷ πρώτῳ χρόνῳ … πασῶν ἦν βελτίστη. The standard numbering is 1.7; GLAUx's division is off by one here.
- Genitive with verbs of touching/hitting and of place/time kept apart from the "partitive proper" — KEPT: a sound teaching choice, and the intro and rel lines already say that grammars group these differently.
- Ex. 7 αὐτῶν with ἐθαύμασα or partitive with τῶν πολλῶν — FIXED: Smyth § 1388 cites this very passage (αὐτῶν ἓν ἐθαύμασα 'I was astonished at one thing in them') as a genitive of the person that seems to depend on the verb but is really governed by the accusative ἓν; GLAUx too attaches αὐτῶν to ἓν. The part (en/ru/ka) now gives this and the plain 'genitive with θαυμάζω' reading, and says that the partitive here is τῶν πολλῶν. It no longer flatly says "not partitive" without explanation. r unchanged.
- Ex. 12 ξεῖνος carded as adjective (ξένος) — KEPT: the ξένος entry is an adjective with "ὁ ξένος - foreigner; guest-friend", the same treatment as substantival φίλος/ἐχθρός.
- Ex. 12 τοῦ (pronominal article), ex. 19 αὐτῆς ('the same') as "personal pronoun" — KEPT: parses_allowed.txt has no better strings; the parts explain both.
- Ex. 9 περιιών lemma περιέρχομαι — KEPT: the current card already has lemma "περίειμι (εἶμι)", consistent with the part.
- Lexicon: οὔτε falling back to τε — KEPT: the ex. 2 cards now have lemma οὔτε ("and not; οὔτε … οὔτε - neither … nor").
- Lexicon: πρωτοσ → πρότερος — KEPT: ex. 15/16 cards have lemma πρῶτος.
- Lexicon: ἑκουσίως/ἀκουσίως under adjectives with adjective glosses — KEPT: both entries (ἑκούσιος, ἀκούσιος) now carry the adverb line ("ἑκουσίως - voluntarily, willingly"; "ἀκουσίως - involuntarily…"), shown on the ex. 11 cards.
- Lexicon: Ὀρόντης key vs headword Ὀρόντας — KEPT: the displayed headword and gloss "Orontas…" are right; the key is only the normalized lemma.
- Lexicon: κρατύς headword "κρείττων, ον" — KEPT: headword now displays "κρατύς (κρείττων, κράτιστος)" (overrides file).
