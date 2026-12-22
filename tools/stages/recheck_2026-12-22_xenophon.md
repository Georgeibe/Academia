# Re-check of reported errors (read-only), 2026-12-22

Print: Marchant, Xenophontis opera omnia t. II, ed. altera. Every place in part A was read on the page image of scan `xenophontisopera02xeno_0`
(short: _0) and again on `xenophontisopera02xeno`. "l." = line of the page as numbered in its margin. OCR was used only to find the leaf.
Proposed lines were tested in memory: each "original" occurs exactly once in its section; each token selector hits exactly the token named.
Nothing in any repository was changed.

## A. Greek text

| place | the site has | print (leaf, line) | verdict | proposed line (tools/text_corrections.tsv) |
|---|---|---|---|---|
| Mem. 2.1.1 | στοιχείων· καὶ | n52 l. 9: στοιχείων; καὶ ὁ ᾿Αρίστιππος | **confirmed** | T1 |
| Mem. 2.1.24 | † διέσῃ † | n58 l. 26: †διέσῃ τί, one dagger, before the word | **confirmed** | T2 |
| Mem. 2.6.39 | ἡμᾶς † † […]· | n78 l. 30: ἡμᾶς †. . .· one dagger, three dots, raised point | **confirmed** (dagger); **open**: form of the gap | T3 |
| Mem. 2.9.5 | εὐθὺς † † τῶν | n84 l. 15: εὐθὺς† τῶν, one dagger after the word | **confirmed** | T4 |
| Mem. 2.1.17 | ἑκόντες ; ἐγὼ | data; also seen n56 l. 24: ἑκόντες; | **confirmed** | T5 |
| Mem. 2.4.3 (two) | παρασκευάζοντας , / ἐλαττοῦσθαι , | data; also seen n69 l. 17, 20: no space | **confirmed** | T6, T7 |
| Mem. 2.6.27 (three) | τινι , / δεήσεται , / πλειόνων , | data; also seen n76 l. 4–5 | **confirmed** | T8 |
| Mem. 2.7.9 | ἐκεῖναι σέ , σὺ | data (n81: this line not in the crop I viewed) | **confirmed** | T9 |
| X. Ap. 13 | δαιμόνιον καλῶ καὶ οἶμαι | n289 l. 2: καλῶ, καὶ | **confirmed** | T10 |
| X. Ap. 21 | ἀγαθοῦ ἀνθρώποις περὶ παιδείας, | n291 l. 7–8: ἀνθρώποις, / περὶ παιδείας, | **confirmed for the comma after ἀνθρώποις**; the comma after παιδείας is already on the site | T11 |
| X. Ap. 25 | διαφθείροιμι καρτερίαν | n292 l. 3–4: δια-/φθείροιμι καρτερίαν, **no comma**, in both scans | **not confirmed**: the site agrees with the print | none |

```
T1  memorabilia-2|1.1|τῶν στοιχείων· καὶ|τῶν στοιχείων; καὶ|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n52), seen 2026-12-22|question mark as printed: the sentence is the question βούλει σκοπῶμεν …;
T2  memorabilia-2|1.24|σκοπούμενος † διέσῃ † τί|σκοπούμενος † διέσῃ τί|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n58), seen 2026-12-22|Marchant prints one dagger, before διέσῃ
T3  memorabilia-2|6.39|ἡμᾶς † † […]·|ἡμᾶς † […]·|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n78), seen 2026-12-22|Marchant prints one dagger and the dots of a gap
T4  memorabilia-2|9.5|εὐθὺς † † τῶν|εὐθὺς † τῶν|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n84), seen 2026-12-22|Marchant prints one dagger, after εὐθὺς (app. crit.: excidit aliquid)
T5  memorabilia-2|1.17|ἑκόντες ; ἐγὼ|ἑκόντες; ἐγὼ|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n56), seen 2026-12-22|stray space before the question mark
T6  memorabilia-2|4.3|παρασκευάζοντας , τῶν|παρασκευάζοντας, τῶν|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n69), seen 2026-12-22|stray space before the comma
T7  memorabilia-2|4.3|ἐλαττοῦσθαι , καὶ|ἐλαττοῦσθαι, καὶ|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n69), seen 2026-12-22|stray space before the comma
T8  memorabilia-2|6.27|τινι , συμμάχων δεήσεται , καὶ τούτων πλειόνων , ἐὰν|τινι, συμμάχων δεήσεται, καὶ τούτων πλειόνων, ἐὰν|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n76), seen 2026-12-22|stray spaces before the commas
T9  memorabilia-2|7.9|ἐκεῖναι σέ , σὺ|ἐκεῖναι σέ, σὺ|punctuation|data of the site only (typographical)|stray space before the comma
T10 xapology|1.13|δαιμόνιον καλῶ καὶ οἶμαι|δαιμόνιον καλῶ, καὶ οἶμαι|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n289), seen 2026-12-22|comma as printed
T11 xapology|1.21|ἀγαθοῦ ἀνθρώποις περὶ παιδείας,|ἀγαθοῦ ἀνθρώποις, περὶ παιδείας,|punctuation|Marchant, Xenophontis opera omnia t. II, ed. altera, page image (xenophontisopera02xeno_0, n291), seen 2026-12-22|comma as printed: περὶ παιδείας is in apposition
```
(The labels T1… are not part of the lines.)

Notes
- T2–T4 keep the site's spacing around daggers ("† πόνων †"); the print sets the dagger tight against the word.
- T3: "[…]" is a word token of its own on the site. In this library [ ] means "deleted by the editor" (EDITORIAL §12a), and §12a says a gap is not a word
  but only recorded. Whether to write "…" or drop the token is for the owner; T3 changes the dagger only.
- Control: Mem. 2.5.3 † πόνων † is right, two daggers in the print (n71 l. 2).

Found beside the task
- An. 3.4.16 "καὶ † † τῶν τοξοτῶν": same error; Marchant t. III, `xenophontisopera03xeno` n110 l. 3 prints one dagger (καὶ† τῶν). Seen in one scan:
  `anabasis-3|4.16|καὶ † † τῶν|καὶ † τῶν|punctuation|Marchant, Xenophontis opera omnia t. III, 1904, page image (xenophontisopera03xeno, n110), seen 2026-12-22|Marchant prints one dagger, after καὶ`
  These three (Mem. 2.6.39, 2.9.5, An. 3.4.16) are all the empty pairs "† †" on the site. Pairs around ONE word or phrase may also hide a single
  dagger, as in Mem. 2.1.24; the other pairs were not checked.
- Marchant's signs missing on the site (§12a), seen on the same pages: X. Ap. 21 ⟨ὅτι⟩ (n291 l. 7), X. Ap. 26 [γάρ] (n292 l. 11).
  data/xapology.json has no [ ] or ⟨ ⟩ at all. Also printed: Mem. 2.1.23 [ἐπὶ] (n58 l. 22), 2.9.4 ⟨ἂν⟩ (n84 l. 12); the only "[" or "⟨" in
  data/memorabilia-2.json is the "[…]" of 6.39.

## B. Word cards

| token | context | the site has | ground | verdict | line |
|---|---|---|---|---|---|
| xapology 224 βέλτιον (§5) | ὑφείμην ἂν βέλτιον ἐμοῦ βεβιωκέναι | ἀγαθός, adj. acc. sg. n. comp. | qualifies βεβιωκέναι "have lived better"; comparative adverb = neuter acc. sg. (Smyth 345) | **confirmed** | K1 |
| xapology 271 χεῖρον (§6) | ὁρᾶν τε χεῖρον | κακός, adj. | qualifies ὁρᾶν; the parallel Mem. 4.8.8 διανοεῖσθαι χεῖρον is an adverb on the site | **confirmed** | K2 |
| xapology 274 ἧττον (§6) | ἀκούειν ἧττον | ἥσσων, adj. | qualifies ἀκούειν; Mem. 4.8.8 ἀκούειν ἧττον is an adverb on the site | **confirmed** | K3 |
| xapology 872 ἧττον (§16) | ἧττον ἐμοῦ δουλεύοντα | ἥσσων, adj. | qualifies δουλεύοντα | **confirmed** | K4 |
| cyr-1 2919, 3277 οἰνοχοεῖ; 2930 οἰνοχοοῦσι; 3048 οἰνοχοήσω | 1.3.8, 1.3.11; 1.3.8; 1.3.9 | οἰνοχοεύω | contract endings and -ήσω come only from οἰνοχοέω (-εύω would give -εύει, -εύουσι, -εύσω). Cambridge Greek Lexicon: οἰνοχοέω, fut. οἰνοχοήσω, X. cited; -εύω is the epic by-form | **confirmed** | K5–K8 |
| cyr-1 718 ἔνθενπερ (1.2.2) | οὐκ ἔνθενπερ … ἄρχονται | ἔνθενπερ, conjunction | relative adverb of place ("from where") | **confirmed** | K9 |

```
K1 xapology|1.5|βέλτιον#2||adverb (comparative)
K2 xapology|1.6|χεῖρον||adverb (comparative)
K3 xapology|1.6|ἧττον||adverb (comparative)
K4 xapology|1.16|ἧττον||adverb (comparative)
K5 cyropaedia-1|3.8|οἰνοχοεῖ|οἰνοχοέω|verb: present active indicative, 3rd person singular
K6 cyropaedia-1|3.8|οἰνοχοοῦσι|οἰνοχοέω|verb: present active indicative, 3rd person plural
K7 cyropaedia-1|3.9|οἰνοχοήσω|οἰνοχοέω|verb: future active indicative, 1st person singular
K8 cyropaedia-1|3.11|οἰνοχοεῖ|οἰνοχοέω|verb: present active indicative, 3rd person singular
K9 cyropaedia-1|2.2|ἔνθενπερ|ἔνθεν|adverb
```

Conditions and consistency
- K1: "#2" is needed; βέλτιον#1 (token 210, ἐμὲ βέλτιον εἶναι) is rightly an adjective.
- K1–K4: keeping the lemma (ἀγαθός, κακός, ἥσσων) is the site's convention for these adverbs. The inconsistency **exists already** and the four lines
  reduce it, not create it. Whole data/, all occurrences:
  - ἧττον: 82 cards adverb, 111 adjective. The adverb is used in the Anabasis, Cyropaedia, Memorabilia, Plato's Apology and Crito; the adjective
    in the Oeconomicus, both Symposia, X. Ap., Rouse and the other Plato. I read the 111 in a short context: nearly all are adverbs in use
    (109 besides the two here); not judged one by one.
  - χεῖρον: 4 adverb, 29 adjective; of the 29 about 8 besides token 271 look adverbial (Hp.Ma. 284, Ion 532 three times, La. 180, Phd. 85, Phdr. 233, Yanzina 3.4).
  - βέλτιον: 10 adverb, 95 adjective (most rightly); a good dozen besides token 224 look adverbial (e.g. Alc. 106.3, 106.4, 107.1, 124.1; Hp.Ma. 283.4, 284.3; Tht. 161.4, 178.4).
  - In X. Ap. itself also μεῖον φρονεῖν (1430, §24) and μεῖον φρονητέον (1531, §26) are carded adjective; ἀπορώτερον διάγειν (1014, §18) is
    debatable. These go beyond the report.
- K5–K8: all 4 cards of οἰνοχοεύω on the site are these 4, so no inconsistency arises. But οἰνοχοέω is in no text and **not in tools/lemma_new.json**:
  without an entry there apply_glosses.py stops with a KeyError. Proposed entry (glosses taken over from οἰνοχοεύω):
  `"οἰνοχοέω": ["οἰνοχοέω", "verb", "to pour out wine, serve as cupbearer", "наливать вино, быть виночерпием", "ღვინის დასხმა, მერიქიფეობა"]`
  Also keyed to οἰνοχοεύω and to be looked at: tools/gov.tsv line 1210, data/lsj.json, data/weisman.json, the verb table (data/verbs/1.json).
  tools/verbs/att_exclude.tsv already states that such forms belong to οἰνοχοέω.
- K9: the other ἔνθενπερ (Cyr. 5.4.51, token 9050) is ἔνθεν / adverb, and all 3 ἔνθαπερ are ἔνθα / adverb, so K9 follows the site (§5) and removes
  the one exception (1 card). Leaving the lemma empty would keep a dictionary entry that itself says "conjunction". LSJ (the site's own index) does have a
  headword ἔνθενπερ; if the owner prefers that, both places must change.

## C. Space before , · ; . in the Greek text (whole site, 47 texts, by program)

| text | sections | places |
|---|---|---|
| memorabilia-2 | 4 | 7 (1.17; 4.3 ×2; 6.27 ×3; 7.9) |
| protagoras | 1 | 1 (356.5: εἴη ;τί — the space stands on the wrong side) |
| all other texts | 0 | 0 |
| **total** | **5** | **8** |

Prt. 356.5: probably `protagoras|356.5|εἴη ;τί ἂν|εἴη; τί ἂν|…`; Burnet's page was not looked at.

## Not looked at
- Memorabilia II and X. Ap. beyond the places above (no full comparison with the print); the n81 line of 2.7.9 on the image.
- The remaining pairs † … † against the print; Burnet for Prt. 356.5.
- The LSJ and Smyth pages themselves: Smyth 345 is cited from memory; for οἰνοχοέω the Cambridge Greek Lexicon was consulted through a summary of its
  online page, not LSJ.
- Translations, sentence-member codes and syntax marks of the tokens; apply_glosses.py was not run.
