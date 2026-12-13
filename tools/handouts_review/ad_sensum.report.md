# ad_sensum — review report (resumed review)

All 20 Greek quotations were checked against GLAUx: all are verbatim, and all refs are correct.
- Cuts are marked "…" in ex. 4, 11, 13, 14, 16 and 19.
- Phdr. 259e–260a is right: in GLAUx the clause with δικάσουσιν falls in 260a.
- 12 of the 20 examples are the very passages that Smyth (§§ 958, 959, 997, 1013, 1044, 1239, 2502 a–c, e), Goodwin (§ 135, 3) or Kühner–Gerth (§ 365) quote. This confirms their classification.

Earlier edits in the JSON (ex. 4, 7 r, 13 tr.ka, 17 parts, intro) and the earlier fix.tsv lines were re-checked and kept.

## 1) Errors found and fixed
- **Ex. 4 (Thuc. 4.88.1), lit en/ru/ka**: "the oaths which the authorities … sent him out with" misread the syntax. οὓς is the object of ὀμόσαντα. Now: "(binding him) by the oaths which the authorities of the Lacedaemonians, having sworn (ptc. n. pl.), sent (pl.) him out (with)". ru «…клятвами, которыми поклявшись (прич. ср. р. мн. ч.), власти лакедемонян отправили (мн. ч.) его»; ka corrected likewise.
- **Ex. 4, ὀμόσαντα**: added Smyth § 959, which quotes τὰ τέλη … ἐξέπεμψαν. The KG § 365 a reference was verified: KG quotes "τὰ τέλη (Magistratspersonen) τῶν Λακεδαιμονίων ὀμόσαντα … ἐξέπεμψαν".
- **Part roles of phrases** (they did not match the syntax):
  - ex. 2 τὰ Ἀναξαγόρου βιβλία: attr → subj;
  - ex. 7 ναυτικὸς … στρατός: attr → subj;
  - ex. 13 ἡ μιαρὰ καὶ ἀναιδὴς αὕτη κεφαλή: attr → subj;
  - ex. 18 ἀρίστη διδασκαλία: attr → pnom. The analysis already called it the predicate.

## 2) Theory changes
- **"What it is", neuter plural + singular verb.**
  - Before: "is **not** itself a construction according to sense".
  - Problem: this contradicts Smyth. § 926 lists § 958 (neuter plural with singular verb) among the cases of construction according to sense, and § 958 says the neuter plural "is regarded as a collective".
  - New wording (en/ru/ka): it is explained by the sense (a collective whole; Smyth § 958; KG § 364; CGCG 27.2), and Smyth § 926 counts it among sense constructions. In Attic prose, however, it is the regular agreement, the norm for a reader. Constructio ad sensum "in the usual, narrower sense" is a departure from the regular agreement.
  - The σχῆμα Ἀττικόν term is kept. NK III p. 65 says the same: pluralis neutri expresses "идею собирательности".
- **"Exceptions", first bullet**: added a counter-example, τὰ τέλη τῶν Λακεδαιμονίων ὑπέσχετο, with a singular verb (Thuc. 1.58.1, checked in GLAUx; quoted by KG § 365 "Jedoch …"). It shows the plural with persons is a tendency, not a rule.
- **All references in the intro and "See also" were verified, with nothing to correct**:
  - Goodwin 1879: § 135, 2 (incl. "Several are found in Xenophon"); § 135, 3; § 135 N. 1 and N. 4; § 137 N. 2; § 138 N. 2 c, N. 3–4; § 151 N. 2 (a), (b).
  - Smyth: §§ 926, 949 a, 950, 958–959, 996–997, 1013–1014, 1044, 1048, 1239 (and a), 2502 a–e.
  - KG I §§ 364–365, S. 64–66.
  - CGCG 27.2, 27.6, 27.8, 27.9, 27.11.
  - Yanzina урок 3 § 7, pp. 60–61.
  - NK III V, p. 65 (section starts p. 64).
- **Intro Greek examples checked in GLAUx**:
  - Xen. Anab. 4.5.25 τὰ δὲ κτήνη … ἐτρέφοντο;
  - Xen. Mem. 2.7.13 φωνήεντα ἦν τὰ ζῷα;
  - οὐκ ἐγίγνετο τὰ ἱερά (e.g. Xen. Anab. 2.2.3, 6.4.13);
  - Thuc. 4.86.1 ὅρκοις … καταλαβὼν τὰ τέλη.

## 3) ChatGPT remarks
- **"Thuc. 4.88.1 ὀμόσαντα: aorist active participle, nom. pl. neut."**: ACCEPTED (the card had already been fixed earlier, and the fix is kept).
  - The form is ambiguous: it could be acc. sg. m. or nom./acc. pl. n.
  - In context it agrees with τὰ τέλη, the subject of ἐξέπεμψαν: the magistrates swore the oaths. Thuc. 4.86.1 says Brasidas bound τὰ τέλη by oaths.
  - It cannot be acc. sg. m. with αὐτόν (Brasidas), which would make him the one who swore.
  - KG § 365 a reads it this way.

## 4) Card fixes
2 new lines, appended to ad_sensum.fix.tsv:
- ex. 15 ἦν (in ἦν δ’ ἐγώ): lemma εἰμί → ἠμί "say". The parse "imperfect active indicative, 1st person singular" is kept. Goodwin 1879 lists "ἦν δ’ ἐγώ, said I".
- ex. 12 ἐπιμέμνηνται: lemma ἐπιμιμνήσκομαι → ἐπιμιμνῄσκομαι, to add the iota subscript as in the part analysis. The parse is unchanged.

The 9 earlier lines were kept, so the file now has 11 lines.

## 5) Unresolved or disputed points
- **Ex. 15, θησαυροποιὸς ἀνήρ**: the part role is "attr" while r gives ἀνήρ "subj". The phrase is appositional to τις, so neither label is wrong. Left as is.
- **Ex. 11**: Μηθύμνης (after πλήν) is attr and ἀπ’ Ἀθηναίων is iobj, which differs from the usual "PP noun = adv" convention. Both are defensible and were left.
- **Card glosses (not editable via fix.tsv)**: ex. 11 ἀπέστη shows the transitive gloss of ἀφίστημι, though the lemma and parse (intransitive root aorist) are correct.
- A shared scratch folder (/tmp/rv/me2) is also used by another agent. Once during this session ad_sensum.json was found reverted to its original state. The edits were re-applied, and my backup copies were removed from that folder. The final file was verified.

## 6) Open points settled (13 Dec 2026)
- Ex. 15 θησαυροποιὸς ἀνήρ: part role attr vs r ἀνήρ subj — FIXED: the phrase is an apposition to τις (resumed by οὗτος), and ROLES2 classes apposition as attr; r[13] ἀνήρ subj → attr so r and the part agree, and the part (en/ru/ka) now says "in apposition to τις".
- Ex. 11 Μηθύμνης attr, ἀπ’ Ἀθηναίων iobj — KEPT: both follow the role scheme (ROLES2): πλὴν Μηθύμνης limits the noun Λέσβος (adnominal → attr), and ἀπό + gen. is the required complement of ἀφίσταμαι "revolt from" (like ἀπέχεσθαι ἀπό τινος → iobj).
- Ex. 11 ἀπέστη card gloss transitive — KEPT: lexicon.json ἀφίστημι already has "(intrans.) I stand aloof, revolt (from), depart" (en) and «(непер.) отпадать» / "(გარდაუვ.) განდგომა"; the card's first line is only the first sense; lemma/parse correct, nothing to change.
- Shared scratch folder / file once reverted — KEPT: re-checked /tmp/hw/out/ad_sensum.json: the earlier edits (ex. 4 lit, part roles of ex. 2, 7, 13, 18, intro Thuc. 1.58.1 counter-example, Smyth § 926) are all present; JSON valid, len(r) correct for all 20.
