# Review: dat_temp (Dative of time)

## 1. Errors found and fixed (JSON)
- Ex. 7 (Xen. Anab. 6.1.13) τῇ μὲν νυκτὶ ταύτῃ τοῦτο τὸ τέλος ἐγένετο: reading it only as a dative of time is doubtful. The stock phrase "this was the end of X" has the genitive depending on τέλος in Anab. 1.10.18, so the dative can also be one of interest/reference (‘such was the end of that night’), and the handout's own translation already reads it that way. The alternative is now stated in the analysis in en/ru/ka. In the Types table this example was replaced by the unambiguous ex. 8, τῇδε τῇ νυκτί (Xen. Cyr. 7.5.25), "tonight".
- Ex. 20 ka lit: «ერთ დღეს» (‘on one day’) → «ერთ დღეში» (‘in one day’), to match en/ru and the analysis.
- All 20 examples were checked against GLAUx. The Greek is verbatim and refs and anchors are right (only abbreviation variants differ). None is in used_examples.tsv. The context of ex. 9 (Lys. 23.6: τῇ ἕνῃ καὶ νέᾳ and ἔφασαν in the previous sentence) and ex. 12 (Goodwin 1879 § 189 quotes τετάρτῳ ἔτει ξυνέβησαν) was confirmed. Roles were checked; no change needed.

## 2. Intro changes (en/ru/ka)
- Exceptions: "μάχῃ (Thuc. 3.54)" → "(Thuc. 3.54.4)". This was checked in GLAUx: μάχῃ τε τῇ ἐν τῇ ἡμετέρᾳ γῇ γενομένῃ παρεγενόμεθα ὑμῖν. Since ὑμῖν is the dative governed by παρεγενόμεθα, μάχῃ = ‘in the battle’, so Smyth's classification holds.
- Types table: see ex. 7 above.
- The following sources were verified: Smyth 1530, 1539–1543, 1447, 1583 (τήνδε τὴν ἡμέραν Aes. 3.7), with 1542 c covering ἐν τρισὶν ἡμέραις, ἐν οὕτως ὀλίγῳ χρόνῳ and μιᾷ νυκτί, and 1542 e covering μάχῃ and ἐκείνῃ τῇ ἐσβολῇ. Also Goodwin 1879 § 189 + N. 1–2 (p. 235: μιᾷ νυκτί, νουμηνίᾳ) and 1900 §§ 1192–1195; KG § 426, 2 ("Lokativischer Dativ"; χρόνῳ as originally comitative with Th. 1.98; Anm. 5–7); CGCG 30.46 and 30.56; Yanzina p. 113 n. 6 and урок 27 p. 201 (the Olympiads "from the 4th c. BC" is Yanzina's own statement; Diog. Laert. 2.3); Начальный курс III p. 64 (no. 17, quotes Phd. 57a); Штеле § 79 e.
- Intro Greek was verified in GLAUx: Anab. 7.4.6, Hell. 1.1.10, Xen. Symp. 4.12, Hell. 1.1.14, Thuc. 1.98.3, 6.27.1, 2.20.1, Anab. 4.8.8, Apol. 19a (GLAUx sentence starts at 18e). δέκα ἔτεσι πρότερον comes from the existing dat_mens handout, so the two are consistent.
- The intro is consistent with acc_ext (dative = point, usually with an attribute; ἐν νυκτί; inclusive ordinals), dat_mens and gen_temp, which both cite Thuc. 2.27.1 and the Smyth § 1447 a / 1543 statements.

## 3. Author's doubtful points
- Ex. 12 δεκάτῳ / τετάρτῳ: correctly stated (Goodwin 1879 has τετάρτῳ).
- Ex. 18 τρίτῳ μηνί, starting point not stated: fine (Smyth § 1540 quotes it).
- Ex. 20 μιᾷ ἡμέρᾳ as time within which, with the alternative given: fine (Smyth § 1542 c).
- Ex. 3 τῆς δίκης coded iobj: acceptable (genitive with a comparative-like word); attr is possible.
- Ex. 13: ambiguous attachment, with the same sense either way. Fine.
- Ex. 4 τῇ πρώτῃ τραγῳδίᾳ as a dative of means: standard reading. Fine.
- Ex. 16 lower-case ἀνθεστηριῶνος: copied from GLAUx. Fine.
- Apol. 19a / 18e: the reference is to the Stephanus page of the phrase; fine.
- Thuc. 3.54: now checked (3.54.4), see 2.

## 4. Card fixes and glosses
- 6 card fixes (dat_temp.fix.tsv): ἐστεμμένη perf. middle → middle/passive participle; τὸ and φάρμακον nom. → acc. (object of ἔπιεν); ἄλλου neuter → masculine (‘from someone else’); ἔδομεν present → aorist; προτέρῳ adverb → adjective dat. sg. n.
- 6 glosses (dat_temp.gloss.tsv): 4 empty ones (Φαίδων, ἀνθεστηριών, Θαργήλια, Γλαύκιππος) and 2 bad ones (πυρριχιστής was garbled "dancer of the, the chorus of…"; συμβαίνω was only ‘happen’, but ex. 12 needs ‘come to terms’).

## 5. Still open
- Ex. 7 remains a less clear example (see 1). If the owner wants only unambiguous examples, replace it with another unused non-Xenophon passage (Xenophon is already at 6).
