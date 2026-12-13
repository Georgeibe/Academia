# Review: gen_excl — Genitive of exclamation (genetivus exclamationis)

What I checked:
- All 20 examples: 4 prose examples against GLAUx, and 16 verse examples against the Perseus TEI lines, with the surrounding lines.
- The intro in en/ru/ka against Smyth, Goodwin GG 1879/1900, Goodwin MT, Kühner–Gerth, CGCG, Янзина and Начальный курс III.
- The prose cards, and every "tok" entry (lemma + parse) of the verse examples.

## 1. Errors found and fixed (in /tmp/nh/out/gen_excl.json)

| Ex. / place | Before → after | Reason / source |
|---|---|---|
| intro 5 "Mistakes", en/ru/ka | "Joining the nominative to the genitive … is a mistake" → "Misreading the nominative: κακοδαίμων is the speaker himself, not an attribute of the head; … (it can also be taken with κακοδαίμων as a genitive of cause, see ex. 18)" | The old bullet called a reading a learner error, yet ex. 18 itself gives that reading as a sound alternative. Kühner–Gerth I § 420, 1 a lists poetic adjectives of feeling (τάλας, μέλεος, δείλαιος …) with a genitive of cause, a class to which κακοδαίμων belongs. The intro no longer contradicts the example. |
| ex. 20 (Med. 1051–1052), part τὸ … προσέσθαι, en/ru/ka | "τό is nom. or acc. (the case cannot be decided…; Goodwin, Moods and Tenses § 805)" → "… (the case cannot be decided…); on τό + infinitive in exclamations see Goodwin, MT § 805" | Goodwin MT § 805 is about the infinitive with τό in exclamations (Ar. Nub. 268, 819). It says nothing about the case of τό, so the citation was misattributed. |
| ex. 17 (Cho. 875–876), tr en | "Alas, alas, all is lost — my master is struck down! Alas once more — I cry it a third time!" → "Alas! Utter woe — my master is struck down! Alas once more — my third cry!" | "all is lost" was added. πανοίμοι = "oh utter woe!" (LSJ, citing this line). |
| ex. 17, tr ru | «Увы, трижды увы — …» → «Увы! Горе, горе — …» | «трижды увы» clashed with «кричу я в третий раз» (the servant counts οἴμοι – πανοίμοι – οἴμοι). |

Verified and correct (no change):
- Prose text: all four prose texts are verbatim in GLAUx, with correct refs ("Pl. Euthd.", "Pl. Resp." as in used_examples) and anchors. Context checked:
  - Ages. 7.5: news of the battle of Corinth.
  - Euthd. 303a: Ctesippus' line. This is a different sentence from the gen_causae ὦ Πόσειδον … δεινῶν λόγων.
  - Resp. 509b–c: Glaucon's reply.
  - Cyr. 2.2.3–4: the soldier εἶπε πρὸς αὑτόν.
- Verse text: all 16 verse texts are verbatim in Perseus, with correct line numbers and speakers.
  - Eq. 143–144, Nub. 153, Av. 60–61, IA 327 (Agamemnon), Lys. 312, Ant. 80–82 (Ismene), El. 1177–1179 (Orestes), Aj. 979–980 (Teucer), OC 1399–1400 (Polynices), Or. 412, Ba. 1248–1250, Sept. 597–598, Cho. 875–877, Nub. 1322–1324, 818–819, Med. 1051–1052.
  - Kühner–Gerth § 420, 1 a itself quotes Resp. 509c, Av. 61, Nub. 153, Or. 412, Cho. 875, Med. 1051 and Cyr. 2.2.3 as genitives of exclamation. Goodwin GG § 1129 quotes Eq. 144 and Nub. 153. CGCG 38.50 quotes El. 1179.
- Lengths and fields: r and tok lengths are right, all fields are present, there are no links, and the mixed_script check passes.
- tok entries: all 16 verse examples were checked word by word. Every lemma and parse is right in context, and every parse string is in parses_site.txt. I found no tok error.
- Intro quotations checked:
  - Xen. Cyr. 3.1.39, Pl. Euthd. 303a, Pl. Phdr. 227c ὢ γενναῖος, Pl. Hp. Ma. 293a in GLAUx.
  - Aesch. Pers. 285 and Soph. Ant. 554 (speaker Ismene) in Perseus.
  - ὦ Ζεῦ καὶ θεοί is the example of Smyth § 1283.

## 2. Intro changes
Only the "Mistakes" bullet above. Every citation was checked:
- Smyth § 1407: φεῦ τοῦ ἀνδρός, τῆς τύχης, and the rule for 2nd/3rd person with οἴμοι τάλαινα S. Ant. 554. Smyth limits the rule to tragedy; CGCG 38.50 n. 1 states it generally, so the intro's wording is covered.
- Smyth §§ 1283, 1288, 2015, 2682, 2684: content as claimed.
- Goodwin 1879 § 173, 3 (ToC "In Exclamations … 225"). Goodwin 1900 § 1129 (p. 239, Eq. 144, Nub. 153).
- Goodwin MT § 805: quotes τῆς μωρίας, τὸ Δία νομίζειν, Nub. 819.
- Kühner–Gerth I § 420, 1 a (pp. 388–389; "meist mit Interjektionen", "Ohne Interjektion … Eur. M. 1051 … X. Cy. 2.2.3").
- CGCG 30.30, 38.43–38.45, 38.50 with ex. 77 (Phdr. 227c), ex. 78 (El. 1179) and n. 1 (Ant. 554), 38.51.
- Янзина p. 240 (φεῦ τοῦ ἀνδρός, ὦ Πόσειδον, Nub. 153).
- Начальный курс III, 20) GENETIVUS EXCLAMATIONIS, p. 61. This matches the page used in the baseline gen_causae.

The claim that the construction is rare in prose and belongs to drama is consistent with KG (its examples are almost all poetic; "poet. mehrere Adj.") and with the author's corpus search. Sister handouts are named by their exact titles ("Genitive of cause", "Genitive of the charge"). The Russian and Georgian translation advice is real, language-specific advice.

## 3. Author's doubtful points — verdicts
- Ex. 2 μοι with βοηθήσων (iobj): **accept**.
- Ex. 4 κληθέντα as a supplementary participle with τυχεῖν, and τὸ … τυχεῖν in apposition to τῆς τύχης: **accept**. KG prints the passage the same way.
- Ex. 1 ἱκανοὶ ἦσαν without ἄν = "could have": **accept** (verbs of ability and fitness in the imperfect without ἄν).
- Ex. 5 ἀλλαντοπώλης coded pnom (echo of line 143): **accept**. "-" would also be defensible.
- Ex. 15 ὡς causal or exclamatory: **accept both as stated**.
- Ex. 18 κακοδαίμων as a nominative of exclamation, or governing the genitive: **accept both**. The intro was brought into line (see § 1).
- Ex. 19 τὸν Δία (Perseus) vs τὸ Δία (Goodwin MT § 805): **verified**. Goodwin prints τὸ Δία; following Perseus is correct for the site.
- Ex. 20 φρενί (Perseus) vs φρενός (KG, who supplies ἐμοί): **verified in KG**, and following Perseus is correct.
- Ex. 17 πεπληγμένου (Perseus) vs τελουμένου (KG): **verified in KG**, and following Perseus is correct.
- Ex. 16 βροτοῖς … τοῖσι δυσσεβεστέροις as the dative with ξυναλλάσσοντος: **accept**. LSJ s.v. δυσσεβής cites A. Th. 598 as a comparative.
- Ex. 14 τάλας coded attr (apposition to the implied "I"): **accept** (ROLES2: apposition = attr).
- Tragic ἆρα lemmatised as ἄρα "particle": **accept**. LSJ s.v. ἆρα: "in Poets sts. like ἄρα … in exclamations (S. Aj. 738)".
- The headword ὑπερδείδω: **confirmed**. LSJ s.v. ὑπερδείδω: "fear for one, ὡς ὑπερδέδοικά σου S. Ant. 82".
- The other tok choices (ἐνδίκως → ἔνδικος + adverb, πρῶτα → πρῶτος, ξυν- → συναλλάσσω, γεγώς → γίγνομαι, τό nom. sg. n.): **accept**. They follow site practice and EDITORIAL § 5.

## 4. Card fixes / glosses
- 1 card fix (gen_excl.fix.tsv): ex. 2 Πυππὰξ is an interjection, not a noun. Lemma Πυππάξ → πυππάξ, parse "interjection".
- The verse tok entries were checked in the JSON and none needed changing.
- 15 glosses (gen_excl.gloss.tsv) for lemmas missing from the site lexicon, from LSJ: ἀλλαντοπώλης, λεπτότης, χάσμημα, βαβαιάξ, ὑπερδείδω, ὤμοι, κέλευθος, δυσπραξία, ἔνδικος, Βρόμιος, δυσσεβής, πανοίμοι, πρόσφθεγμα, κάκη, πυππάξ.

## 5. Still open
- Verse refs that cover several lines are given as ranges (e.g. "Eur. Med. 1051–1052"). Their format needs the site owner's decision, but they are consistent within the handout.
- πυππάξ: Burnet/GLAUx accent it πυππάξ (Πυππὰξ in the text), but LSJ, which has only πυππάζω, writes πύππαξ. The lemma follows the text, and the gloss notes LSJ's accent.
- Soph. El. 920 (φεῦ τῆς ἀνοίας) is counted as exclamatory by Kühner–Gerth. The author rejected it as ambiguous, which is a defensible choice.
