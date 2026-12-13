# acc_inf — review report

Status at start: no earlier review edits. The working JSON differed from handouts_backup/acc_inf.json only by the stripped site links and the removed `w` field. /tmp/rv/acc_inf.bak is an older version of the handout, without `r` and without part roles. It was not used. There was no acc_inf.fix.tsv. Scratch files are in /tmp/rv/w_dat_mens/ (edit_ai.py, acc_inf.before.json).

Quotations: all 20 Greek texts match GLAUx verbatim. The site texts confirm ex. 1, 2, 6, 7, 13, 15, 19 and 20, and Perseus TEI confirms Isoc. 16.31 and 1.42. All refs are right. Contexts I checked:
- Lys. 12.14: the subject of ἡγεῖτο is Damnippus, and αὐτόν is Theognis.
- Thuc. 5.27.2: the speakers are the Corinthians.
- Thuc. 2.5.6: αὐτούς are the Plataeans.
- Dem. 16.18 and Lys. 30.29.
- Isoc. 16.31: ταύτην is the speaker's mother.

## 1) Errors found and fixed

| Ex. / ref | What | Before → after | Reason / source |
|---|---|---|---|
| 1 Xen. Mem. 4.4.12 | part φημὶ | "always takes the infinitive" → "in indirect statement it regularly takes the infinitive (Smyth § 2017 a)" | The old wording was over-categorical and contradicted intro 1 (φημί also introduces direct speech). Smyth § 2017 a has "almost always followed by the infinitive" and cites φημὶ ὅτι at X. A. 7.1.5. Goodwin 1879 § 260, 2 N. 1 has "regularly". |
| 6 Xen. Anab. 1.7.14 | part role ταύτῃ τῇ ἡμέρᾳ | attr → adv | It is a dative of time, and the head noun has r = adv. |
| 9 Isoc. 16.31 | part ἀριστεῖον; card | part "noun" vs card "adjective acc. sg. **fem.**" → part: "neuter of ἀριστεῖος used as a noun (τὸ ἀριστεῖον ‘prize of valour’)"; card → adjective acc. sg. **neut.** | The form is neuter. The feminine parse was wrong. |
| 10 Isoc. 1.42 | part μηδὲν | the explanation of μή was unsourced → it now says "νόμιζε μηδέν… is felt as μὴ νόμιζέ τι… (Smyth § 2737 a)" | Smyth § 2737 a cites exactly this passage under "after imperatives". |
| 11 Dem. 20.167 | lit.ru | «думаю вас ничего из сказанного не быть в неведении» → «думаю вас ничего из сказанного не знать» | The old literal rendering was ungrammatical. |
| 17 Dem. 2.11 | lit.ru | «утверждаю нужным быть нам помогать олинфянам» → «утверждаю быть нужным нас помогать олинфянам» | The literal rendering must keep the accusative ἡμᾶς (нас, not нам), as the other lit.ru renderings in this handout do. |
| 20 Xen. Symp. 3.4 | lit.ka | „…ადამიანთა უკეთესად გახდომის შემძლედ ყოფნას“ → „ვფიქრობ, ადამიანების გაუმჯობესების შემძლედ ყოფნას“ | გახდომა means "becoming", but βελτίους ποιεῖν is "to make better". |

Everything else was checked and is correct in all three languages: morphology, syntax, cards, r, lit and tr. Points I checked:
- the ἄν placement in ex. 12;
- σφᾶς as the subject of διδόναι under δεῖν in ex. 18;
- the accusative with ἔξεστι for a general rule in ex. 16;
- the predicate accusative with the unexpressed subject after δεῖ in ex. 15;
- the relative-time readings of the aorist infinitives in ex. 2, 3 and 9.

## 2) Theory changes (en/ru/ka in parallel)
- **Intro 0.**
  - Old: "as the object of a verb of saying or thinking". New: "… of saying, thinking or wishing". Verbs of wishing are treated in intro 1 (Goodwin § 260, 1; KG II § 475, 4 c).
  - The illustration is now quoted as in the source: φημὶ γὰρ ἐγὼ τὸ νόμιμον… (example 1).
- **Intro 1.**
  - Old: "Verbs of wishing sometimes". New: "Verbs of wishing (βούλομαι, ἐθέλω), when the subject of the infinitive is a different person … (Goodwin § 260, 1)". "Sometimes" was misleading; this is their regular construction when the subjects differ. The illustrative sentence is Goodwin's own example in § 260, 1. It is not a text quotation, and I did not find it in GLAUx.
  - Old: πρέπει, προσήκει "usually have the person in the dative". New: "take either the dative or the accusative". Sources: Goodwin § 136, N. 3 (πρέπει σοι …); KG II § 475, 4 d, which lists πρέπει and προσήκει with the acc. + inf.; CGCG 51.11 (πρέπει + acc.).
- **Intro 2.**
  - Table, declarative perfect. Old: "completed action, resulting state". New: "state resulting from an earlier action". This unifies the aspect wording, with the perfect as a resulting state, as the reviewer asked.
  - Contradiction removed. The example ἐνόμιζον αὐτὸν γράψαι ‘I thought he had written’ illustrates relative time in indirect speech, but it stood inside the sentence about the dynamic infinitive. It is now attached to the declarative rule, with the note "(the aorist = earlier than ‘thought’)".
  - Negation, old: "μή after ἐλπίζω, ὄμνυμι, ὑπισχνέομαι, ἀπειλέω with the future infinitive and after verbs of denying". New: "μή is regular after verbs of promising and common after verbs of hoping, swearing and threatening (usually with the future infinitive); verbs of denying often add a redundant μή; and occasionally μή stands even after φημί, νομίζω in emphatic declarations (Smyth §§ 2723, 2725–2726, 2739)". Sources: Smyth § 2726 a ("μή is regular after verbs of promising; common after verbs of hoping and swearing"); Goodwin MT § 685; CGCG 51.23.
  - Imperative + μή: added "(Smyth § 2737 a)".
- **Intro 3.**
  - Old: "οἴοιτο εἶναι σοφός". New: "οἴοιτο μὲν εἶναι σοφός". The old wording dropped a word from the quoted text (ex. 19).
  - Old: an accusative pronoun for the main subject "appears only for emphasis or when …". New: "mainly for emphasis or contrast (Smyth § 1974), or when the infinitive depends on an intermediate impersonal infinitive (…, example 18)". The old "only" was over-categorical.
- **Intro 4.**
  - Illustrations are now quoted exactly, with "…" cuts and example numbers: δεῖ δ’ ὑμᾶς… εἰδέναι (ex. 14); φημὶ δὴ δεῖν ἡμᾶς… βοηθεῖν (ex. 17).
  - Old: "νῦν σοι ἔξεστιν ἀνδρὶ γενέσθαι", which is not verbatim (it is Goodwin's shortened form). New: the full νῦν σοι ἔξεστιν, ὦ Ξενοφῶν, ἀνδρὶ γενέσθαι (Xen. Anab. 7.1.21, checked in GLAUx), with the sources Goodwin § 136, N. 3 and CGCG 51.12 (incl. Note 1 on the accusative). ἔξεστι is now separated from πρέπει and προσήκει, which take either case.
  - κελεύω, old: "the accusative is the object of the main verb … its accusative is governed by the main verb". New: with κελεύω and πείθω the accusative is usually understood as the object and at the same time the subject of the infinitive. This is a related construction, not indirect statement: the infinitive is dynamic, with μή. With κελεύω the whole acc. + inf. can also be the object ("he ordered the decree to be read", CGCG 51.11). The old wording was over-categorical.
- **See also.**
  - Янзина § 9 «Отрицания»: "p. 256" → "pp. 256–257". The table begins on p. 256 and continues on p. 257; Yanzina's own footnote 29 cites p. 257.
  - Added: Goodwin MT § 685; Smyth §§ 1972–1978, 2722–2726, 2737 a, 2739; KG II § 475 (pp. 24–30; § 475, 4) and § 476 (pp. 30 ff.); CGCG 51.2–3, 51.10–13, 51.19–27, 51.31; Штеле 1994, «Инфинитив», с. 96–98.
- **Existing references, verified:**
  - Goodwin 1879 § 134, 2–3 (p. 192); § 136 N. 2–3 (pp. 194–195); § 260, 1 N. 1 and 2 N. 1 (pp. 293–294); § 283, 3 (p. 308).
  - Smyth §§ 1865–1866, 1927, 2016–2018.
  - Янзина урок 4 §§ 4.1–4.2, с. 67–70; доп. разделы § 7.1, с. 251.
  - НК II урок 35 (Δεῖ c infinitivus или acc. c. inf.) and урок 54, с. 179 (acc. c. inf. in a relative clause).
  - For Goodwin 1879 §§ 202–203, 246 and 259 I checked only the table of contents for the page numbers.

## 3) ChatGPT remarks
None of the listed remarks concerns acc_inf.

## 4) Card fixes
1 new line in /tmp/rv/acc_inf.fix.tsv (ex. 9 ἀριστεῖον).

## 5) Unresolved or disputed points
- **Ex. 5:** Dem. 7 (On Halonnesus) is generally attributed to Hegesippus. The ref keeps the site/GLAUx convention "Dem. 7.26"; the owner may prefer "[Dem.] 7.26".
- **Intro 2 example:** ἐνόμιζον αὐτὸν γράψαι is a made-up grammar illustration, not a quotation. It is grammatical and was kept, but it is the only unattested Greek left in the intro apart from Goodwin's βούλεται τοὺς πολίτας πολεμικοὺς εἶναι.
- **Smyth § 2737 a** prints the Isocrates passage with a doubled "εἶναι". GLAUx and Perseus both have the single εἶναι, as in our ex. 10. Our text was not changed.
- **Lexicon:** I noticed no wrong glosses for this handout's words. συγγίγνομαι is glossed only "associate with", without the sexual sense that ex. 2 needs, but the part explains it.

## 6) Open points settled (13 Dec 2026)
- Ex. 5 Dem. 7 (Hegesippus), "[Dem.]" — KEPT: the ref already reads "[Dem.] 7.26", the same convention as [Isoc.] 1, [Lys.] 6/20, [Dem.] 50/60 elsewhere in the handouts; nothing left to decide.
- Intro 2, made-up ἐνόμιζον αὐτὸν γράψαι — FIXED: replaced (en/ru/ka) by the attested Lys. 26.14 ὑμᾶς ᾤοντο ὀργισθέντας Λεωδάμαντα ἀποδοκιμάσαι 'they thought that you, in anger, had rejected Leodamas' (GLAUx-checked; aorist inf. = earlier than the main verb), so the point is illustrated by a real sentence.
- Smyth § 2737 a prints a doubled εἶναι in [Isoc.] 1.42 — KEPT: GLAUx and Perseus have one εἶναι; ex. 10 follows the transmitted text, and the Smyth citation is only for the μή rule, which does not depend on the doubling.
- Lexicon συγγίγνομαι lacking the sexual sense — KEPT: data/lexicon.json already has "have sexual intercourse with" (en/ru/ka); the ex. 2 card shows it. No other wrong glosses.
