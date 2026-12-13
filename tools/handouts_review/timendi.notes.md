# timendi — Clauses after verbs of fearing (verba timendi) — notes

## Authors and examples
Xen. 6 (all anchored: Symp. 5.8, Anab. 3.4.1, Oec. 16.6, Mem. 2.9.3, Anab. 4.1.6, Anab. 2.4.16), Pl. 5, Dem. 3, Thuc. 3, Isoc. 2, Lys. 1. Anchored 6/20.
Types covered: μή + subj. after primary (1–4, incl. prolepsis 3–4), after past tense: optative (5–6) / retained subjunctive (7–8), μὴ οὐ / μὴ οὐδέ / μὴ … οὐκέτι (9–12), μή + indicative (13–14), ὅπως μή (15–16), nouns and verbs of danger / apprehension / caution (17–20).
Checks run (scripts in /tmp/nhw8): JSON, 20 examples, len(r)==len(wordtoks(g)), parts in g, en/ru/ka non-empty, no links,
every g segment verbatim in GLAUx (GLAUx crasis/split artefacts "τα- θατέρου", "οὐ -δ’" normalised to θατέρου, οὐδ’), no ref or 5-word overlap
with /tmp/nh/used_examples.tsv or other /tmp/nh/out/*.json (re-run after curandi, acc_ptc, dat_soc, attica appeared). All ≤ 24 words.
Every Greek phrase of ≥2 words in the intro was found in GLAUx (introcheck.py); the rest are word lists.

## Sources actually read for the intro
- Smyth §§ 2220–2239 (read in full: 2221 a, 2222, 2224 a, 2225 a–b, 2226, 2227, 2228, 2229, 2230, 2231, 2232, 2233 a, 2234–2238 a); § 2186 c (assimilation of mood in final/object clauses).
- Goodwin GG 1879 (OCR) § 218 with Notes 1–3, pp. 262–263; Goodwin 1900 §§ 1378–1380, pp. 293–294.
- Goodwin, Moods and Tenses (1900) §§ 365–377, pp. 131–136 (365, 367 future, 368 opt. + ἄν incl. Lys. 13.51, 369 indicative, 370 ὅπως μή, 371 ὡς, 372–375 infinitive incl. Pl. Grg. 457e, Pl. Cra. 436, 376 indirect questions).
- Kühner–Gerth II § 553 b, pp. 390–398 (1–3, 6, 9).
- CGCG 43.1–43.6 (43.3 n. 1–2, 43.4, 43.5), 34.10, 44.6 — numbers only.
- Янзина урок 28 § 3, с. 218; доп. разделы § 9, с. 257 (table μὴ οὐ).
- Начальный курс II: урок 32, с. 16–17 (incl. the advice on the Russian infinitive with the same subject), урок 38, с. 64, урок 50, с. 145–146; III, раздел IX, с. 72 (coniunctivus apprehensivus).
- Штеле § 118 c, с. 124–125; § 112 a–b, с. 118–119 (prolepsis, attraction of mood). § numbers read from OCR markers ("ΪΪ8", "1112").
- Existing handouts read for consistency: negation (μὴ οὐ table, Lys. 30.10, Xen. Anab. 1.7.7 codings), purpose (fearing paragraph), art_inf; new curandi.json (title and verbs-of-caution treatment).

## Doubtful points / decisions
- Ex. 13 Dem. 19.96: ἣν = the peace; taken as object of ἄγοντες (εἰρήνην ἄγειν), alternative (GLAUx) proleptic object of δέδοικα — both stated in all three languages.
- Ex. 6 Pl. Symp. 198c: μοι read as dative of disadvantage / ethic dative (iobj); GLAUx attaches it to λέγειν — alternative mentioned.
- Ex. 15 Xen. Mem. 2.9.3: optative τράποιτο explained as assimilation to the optative φοβοίμην (cf. Smyth § 2186 c); Smyth § 2230 quotes the passage without comment.
- Ex. 16 Isoc. 17.22: subject of συλληφθήσοιτο taken to be the document (γραμματεῖον); "he (Pasion) be caught" is conceivable. Smyth § 2231 calls this the only future optative after ὅπως μή.
- Ex. 17 Xen. Anab. 4.1.6: πορευομένων = genitive absolute with subject unexpressed.
- Ex. 14 Pl. Lys. 218d: GLAUx lemmatises ἦν (ἦν δ’ ἐγώ) as εἰμί; analysed as ἠμί.
- Ex. 10 Xen. Oec. 16.6: φοβούμενον (generic acc.) with 1 sg. γνῶ — stated.
- Intro: Lys. 13.51 quoted as printed in GLAUx (καταλυθείη ἂν); Smyth § 2232 notes MSS καταλυθείησαν — stated. Dem. 9.75 γενήσεται, v.l. γένηται (Smyth § 2231) — stated. Pl. Cra. 436a is the GLAUx section (Goodwin MT § 375 cites 436 B).
- Sister-handout titles: curandi ru/ka taken from /tmp/nh/out/curandi.json; impediendi = my own; interrog («Прямые и косвенные вопросы», „პირდაპირი და ირიბი კითხვები“) is a guess — align when interrog is written.
- Georgian advice "არ + კავშირებითი ≈ μή, რომ … არ ≈ μὴ οὐ" and forms like „თავს არ დასხმოდათ“ should be checked by a native speaker.
