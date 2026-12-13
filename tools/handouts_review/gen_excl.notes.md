# gen_excl — Genitive of exclamation (genetivus exclamationis) — 20 examples (4 prose + 16 verse)

## Scope change (approved by the site owner)
The construction is rare in Attic prose: the whole GLAUx prose corpus gives only 6 sure examples, 2 of them already
used in gen_causae (search scripts in /tmp/nhw1). With the owner's approval the handout also takes examples from Attic
drama (Perseus TEI texts, /tmp/pd/canonical-greekLit/data: tlg0019 Aristophanes, tlg0011 Sophocles, tlg0006 Euripides,
tlg0085 Aeschylus; line numbers from <l n="…">). The intro now says that the construction belongs mainly to drama and
lively speech and that examples 5–20 are verse.

## Examples
- Prose (GLAUx, unchanged): 1 Xen. Ages. 7.5; 2 Pl. Euthd. 303a (Πυππὰξ … καλοῦ λόγου — a different sentence from the
  gen_causae one, which has the same ref); 3 Pl. Resp. 6.509c; 4 Xen. Cyr. 2.2.4 (anchor cyropaedia-2-2).
- Verse (anchor null, field "tok" added): 5 Ar. Eq. 144; 6 Ar. Nub. 153; 7 Ar. Av. 61; 8 Eur. IA 327; 9 Ar. Lys. 312;
  10 Soph. Ant. 82; 11 Soph. El. 1179; 12 Soph. Aj. 980; 13 Soph. OC 1399–1400; 14 Eur. Or. 412; 15 Eur. Ba. 1248–1250;
  16 Aesch. Sept. 597–598; 17 Aesch. Cho. 875–876; 18 Ar. Nub. 1324; 19 Ar. Nub. 818–819; 20 Eur. Med. 1051–1052.
- Counts: Ar. 6, Soph. 4, Eur. 4, Aesch. 2, Xen. 2, Pl. 2.
- Refs that span two or three lines are given as ranges (e.g. "Eur. Med. 1051–1052"); the site does not parse refs of
  verse examples (anchor null), but a reviewer may prefer the first line only.
- Grammar passages: Eq. 144 and Nub. 153 (Goodwin GG 1900 § 1129; Nub. 153 also Начальный курс III p. 61 and K–G);
  El. 1179 (CGCG 38.50 ex. 78); Med. 1051, Av. 61, Or. 412, Cho. 875 (Kühner–Gerth I § 420, 1 a, p. 389);
  Nub. 818–819 (Goodwin MT § 805). Soph. Ant. 554 (οἴμοι τάλαινα) is NOT used as an example: it is a nominative, the
  counter-example to the construction (quoted as such in the Types section). Aesch. Ag. 1146 (ἰὼ ἰὼ λιγείας μόρον
  ἀηδόνος) was checked and rejected: μόρον is an accusative, ἀηδόνος depends on it.
- Other candidates checked and not used (genitive governed by a verb or participle, not exclamatory): Aesch. Pers. 285
  (τῶν Ἀθηνῶν … μεμνημένος — now quoted in the intro as a warning), Aesch. PV 66 (σῶν ὑπερστένω πόνων),
  Ar. Thesm. 870 (ψεῦσον … τῆς ἐπιούσης ἐλπίδος); Soph. El. 920 φεῦ, τῆς ἀνοίας ὥς σʼ ἐποικτίρω (genitive could also
  go with ἐποικτίρω). Many further good verse candidates exist (Ar. Ach. 67, 1205; Nub. 1476; Lys. 295; Av. 1131;
  Pl. 389; Soph. El. 1183; OC 202; Eur. Hipp. 1454; Phoen. 373; Hec. 1255; Andr. 394; Aesch. Pers. 731) — list in
  /tmp/nhw5/cand.txt.
- Every g was checked against the Perseus lines (NFC; minus [ ] and "…") and the prose g against GLAUx
  (/tmp/nhw5/check.py). Elision marks are copied as in Perseus: ʼ (U+02BC) in most plays, ’ (U+2019) in Medea.

## tok (verse word cards)
- One [lemma, parse] per word (same tokenisation as wordtoks and as tools/handouts_tokens.py); every parse is a string
  from /tmp/nh/parses_site.txt; interjections use "interjection" (present in the list).
- Lemmas follow the site lexicon h[0] where the word exists there. NOT in the site lexicon (the card will fall back to
  handouts_glosses.json or to an empty gloss; glosses should be added): ἀλλαντοπώλης (sausage-seller), λεπτότης
  (fineness, subtlety), χάσμημα (gaping, open jaws), βαβαιάξ (interj. of pain/astonishment), ὑπερδείδω (fear
  exceedingly; pf. ὑπερδέδοικα), ὤμοι (interj. = οἴμοι), κέλευθος (way, journey), δυσπραξία (ill success), ἔνδικος
  (just; adv. ἐνδίκως), Βρόμιος (Bromius, name of Dionysus), δυσσεβής (impious), πανοίμοι (interj. "utterly alas"),
  πρόσφθεγμα (address, cry), κάκη (cowardice, baseness).
- Choices to review: tragic ἆρα (El. 1179, Aj. 980) lemmatised as ἄρα "particle" (inferential, long α metri gratia),
  not the site's interrogative ἆρα; ἐνδίκως → ἔνδικος + "adverb" and πρῶτα → πρῶτος + "adjective: accusative plural
  neuter", following the site's practice for adverbs and adverbial neuters; adverbial καί "even" (Med.) → καί
  "adverb" (as the site does); ἐλαύνομαι → "present middle/passive indicative" (the list has no "present passive
  indicative, 1st person singular"); γεγώς → γίγνομαι perfect active participle (poetic form of γεγονώς);
  ξυναλλάσσοντος → συναλλάσσω (one headword for ξυν-/συν-, EDITORIAL § 5); ἡμᾶς → "personal pronoun: accusative
  plural"; τό of the articular infinitive in Med. 1052 → "definite article: nominative singular neuter" (nominative or
  accusative; the case is indeterminate in an exclamation — stated in the analysis); Βρόμιος tagged as noun.
- ὑπερδείδω as headword is my choice by analogy with the site's δείδω (δέδοικα); I could not check the LSJ headword
  locally (doubtful).

## Sources actually read for the intro
- Smyth § 1407 (genitive of cause in exclamations; φεῦ τοῦ ἀνδρός X. C. 3.1.39; τῆς τύχης; οἴμοι τάλαινα S. Ant. 554 —
  first person nominative), § 1405, § 1283, § 1288, § 2015 (exclamatory infinitive, subject in the accusative),
  § 2682, § 2684 (exclamations without a verb: vocative/nominative or genitive of cause).
- Goodwin 1879 OCR § 173, 3 (p. 225); 1900 § 1129 (p. 239: Ar. Eq. 144, Nub. 153). Goodwin, Moods and Tenses § 805
  (infinitive with τό in exclamations: Ar. Nub. 268, 819) and § 796 (τό + inf. loosely explaining a genitive).
- Kühner–Gerth I § 420, 1 a (pp. 388–389: "Hierzu der Gen. in Ausrufungen, meist mit Interjektionen"; examples incl.
  Aesch. Cho. 875, Eur. Or. 412, Phoen. 373, Hipp. 1454, Soph. El. 920, 1183, Ar. Av. 61, Nub. 153; "ohne
  Interjektion" Eur. Med. 1051, Xen. Cyr. 2.2.3; adjectives like τάλας, δείλαιος + gen.).
- CGCG 30.30, 38.43–38.45, 38.50 with n. 1 (Soph. El. 1179 as ex. 78; second/third person vs. nominative for oneself),
  38.51 (exclamatory infinitive) — cited by number only.
- Янзина, «Дополнения к синтаксическим разделам», § 2 «Функции падежей», genitivus exclamationis, p. 240.
- Начальный курс III, Genetivus 20 (exclamationis), p. 61 (Xen. Cyr. 3.1.39; Pl. Euthd. 303a; Ar. Nub. 153).
- Штеле: nothing on the exclamatory genitive (not cited).
- Consistency with gen_causae: exclamatory genitive = adv, ὦ and interjections = conj, vocatives = "-"; Georgian
  "წამოძახილი". The nominative of exclamation (κακοδαίμων, Nub. 1324) is also coded "-".

## Doubtful points / two readings (stated in the analyses)
- Ex. 2 μοι: dative with βοηθήσων (iobj); GLAUx attaches it to ἰών.
- Ex. 4: κληθέντα supplementary participle with τυχεῖν; τὸ … τυχεῖν apposition explaining τῆς τύχης.
- Ex. 1: ἱκανοὶ ἦσαν without ἄν = "could have" (unreal).
- Ex. 5 ἀλλαντοπώλης (one-word echo question) coded pnom (predicate of the previous line ἀλλαντοπώλης ἔσθʼ …).
- Ex. 15 ὡς: causal "for" (chosen) or exclamatory "how!" — both given.
- Ex. 18: κακοδαίμων as nominative of exclamation (chosen) or as adjective governing a genitive of cause
  (K–G § 420, 1 a) — both given.
- Ex. 19: Perseus reads τὸν Δία νομίζειν (Zeus = object, plain exclamatory infinitive); Goodwin MT § 805 quotes the line
  as τὸ Δία νομίζειν (articular infinitive) — stated in the analysis.
- Ex. 20: K–G quotes Med. 1052 with φρενός and supplies ἐμοί; Perseus has φρενί (dative "into my mind"), followed here.
- Ex. 17: K–G quotes Cho. 875 as δεσπότου τελουμένου; Perseus has πεπληγμένου, followed here. πεπληγμένου coded
  ipred (circumstantial participle giving the cause), δεσπότου adv.
- Ex. 16: βροτοῖς … τοῖσι δυσσεβεστέροις taken together as the dative with ξυναλλάσσοντος (iobj); ὄρνις = "omen, fate".
- Ex. 14 τάλας (nominative of the speaker inside the relative clause) coded attr (apposition to the unexpressed "I").

## Checks run (/tmp/nhw5/check.py)
JSON valid; 20 examples; len(r) == len(wordtoks(g)) and len(tok) == len(wordtoks(g)) for all; every part's words
occur in g; all en/ru/ka fields non-empty; allowed tags only, all Greek of the intro inside <span lang="grc">; no "<a",
no "http"; prose g verbatim in GLAUx, verse g verbatim in Perseus; every tok parse in parses_site.txt; no passage from
used_examples.tsv (the only hit is the ref Pl. Euthd. 303a, a different sentence, see above).
