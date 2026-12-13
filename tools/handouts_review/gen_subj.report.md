# gen_subj — Subjective vs. objective genitive (and possessive): review report

Scope: all 20 examples and all 6 theory blocks (en/ru/ka) checked from scratch. I found no earlier fix.tsv or report for this handout.

Checks run:
- Every quotation checked against GLAUx. All are verbatim.
  - verify.py flags Pl. Phd. 66c–d, but this is a false positive caused by a stray page-marker token “E” in GLAUx.
- The 8 anchored examples also checked against the site texts. All match.
- Ref boundaries checked word by word.

## 1. Errors found and fixed

| Ex. | What | Before → after | Reason / source |
|---|---|---|---|
| 7 Pl. Apol. 19b | ref | “Pl. Apol. 19b” → “Pl. Apol. 19a–b” | The quote begins in 19a (ἀναλάβωμεν … ἐξ ἧς); διαβολὴ γέγονεν is in 19b (GLAUx Stephanus sections). Anchor apology-19 unchanged. |
| 16 Pl. Phd. 66c | ref (and the 3 mentions in the Exceptions block) | “66c” → “66c–d” | διὰ τὸ σῶμα, δουλεύοντες τῇ τούτου θεραπείᾳ is in 66d. |
| 4 Thuc. 2.97.1 | tr en/ru/ka | “was so large that … it reached” / «по величине была такова, что…» / „იმხელა იყო, რომ…“ → “In extent, the empire … reached …” / «По величине держава … простиралась …» / „სიდიდით … იყო გადაჭიმული“ | The Greek (ἐγένετο … μέγεθος … καθήκουσα) has no consecutive clause. |
| cards | 13 fixes (see section 4) | | |

All rel classifications were confirmed. Smyth § 1331 cites ex. 13 (Xen. Anab. 4.7.20, ἡ τῶν Ἑλλήνων εὔνοια) as objective. ex. 7 (ἡ ἐμὴ διαβολή) matches Smyth § 1334.

## 2. Theory changes (en/ru/ka in step)

- **How to decide, point 2** — this was over-categorical.
  - Old: “with intransitive actions (ἔφοδος, κατάβασις) only a subjective genitive is possible”.
  - New: “the genitive is normally subjective, although even such a noun can take a genitive of the goal where a preposition would be more precise: ἐν ἀποβάσει τῆς γῆς ‘in a landing on their land’ (Thuc. 1.108.5, form checked in GLAUx; Smyth § 1333)”.
- **Point 3 (preposition)**: added a reference to KG § 414, Anm. 3 (pp. 336–337).
- **Point 4 (two dependents)**: added a reference to KG § 414, Anm. 4 (p. 337).
- **Point 5 (position)**.
  - Old: “the rule is *often* broken”.
  - New: “*sometimes* not observed”. Yanzina’s note 38 says «иногда».
  - Added that the Начальный курс gives the same rule (Genetivus 14–15) and that CGCG 28.15 allows both positions.
  - Russian/Georgian: the subject of «оговаривает» is now explicit (Янзина / იანზინა).
- **Pronouns bullet** (block 3) — over-categorical, as the brief flagged.
  - Old: “the reflexive *always* stands between article and noun and is used when the owner is the subject”.
  - New:
    - the reflexive stands in attributive position, normally ὁ ἑαυτοῦ υἱός, also ὁ υἱὸς ὁ ἑαυτοῦ; other placements are rare (Smyth § 1184; CGCG 28.16);
    - it refers *as a rule* to the subject (Yanzina, lesson 5, § 2), and in a dependent clause it may refer to the subject of the main clause, the indirect reflexive (Smyth § 1225).
  - The demonstrative-genitive reference was corrected from Goodwin § 142, 1, Note to the precise § 142, 4, Note 3.
- **Exceptions bullet on word order**: added that Smyth § 1331 cites Xen. Anab. 4.7.20 as objective.
- **See also**:
  - Goodwin § 142, 4, Note 3 added.
  - Added, all read locally:
    - Smyth: §§ 1184–1185, 1196–1197, 1225, 1297, 1301, 1303–1304, 1328–1334;
    - KG I: § 414, 2–3 (pp. 332–334) with Anm. 3–4 (pp. 336–337); § 454, Anm. 11 (p. 560);
    - CGCG: 28.15–16, 30.28;
    - Штеле: § 82 a.
- All the Goodwin 1879 references already in the handout were verified and are correct: § 167, 1–3; § 169, 1 and 3; § 147, Notes 1, 3, 4; § 142, 1, Note; § 142, 2, Note 2.
- These references were also verified and are correct:
  - Yanzina: lesson 3 § 5 (p. 59, note 26); lesson 4 § 5 (p. 70, note 38); lesson 5 § 2 (p. 72);
  - Начальный курс III: Genetivus 1–2 (p. 58), 14–15 (p. 60).

## 3. ChatGPT remarks
None of the listed remarks concern gen_subj.

## 4. Card fixes: 13 (/tmp/rv/gen_subj.fix.tsv, new file)
- ex. 4 Ἀβδήρων: masc. → neut. (τὰ Ἄβδηρα).
- ex. 9:
  - ἀδικουμένων: middle → middle/passive participle (‘the wronged’; no “present passive … gen. pl.” string is allowed, so this is the closest allowed string);
  - κάλλιον: accusative → nominative sg. neut. (comparative), predicate of ἦν.
- ex. 14 εἴργεσθαι: middle → present passive infinitive (‘be excluded’).
- ex. 15:
  - ὀνομαζόμενα: → present middle/passive participle, nom. pl. neut. (passive sense; closest allowed string);
  - καταβάλλεται: → present passive indicative, 3 sg.
- ex. 16 (Phd.):
  - τὸ, σῶμα (first occurrence) and ἄλλο: accusative → nominative. They agree with the subject οὐδὲν ἄλλο … ἢ τὸ σῶμα καὶ αἱ … ἐπιθυμίαι;
  - τούτου (first occurrence): masc. → neut. (= τοῦ σώματος);
  - τὸ#2 and σῶμα#2: nominative → accusative (διὰ τὸ σῶμα);
  - ἀναγκαζόμεθα: middle → present passive indicative, 1 pl.

## 5. Unresolved or disputed points
- **Xen. Anab. 4.7.20**: grammatically, τῆς τῶν Ἑλλήνων εὐνοίας could also mean “to win the Greeks’ goodwill” (subjective). The context (the guide wants his own enemies’ land burnt), the standard translations and Smyth § 1331 all favour objective, so I left it without comment.
- **Pl. Menex. 241b τὸν ἐχόμενον φόβον**: ἐχόμενον can be taken as middle (‘persisting, clinging’) or passive. The card says middle and the gloss says ‘that held fast’. Left as is.
- **Lexicon glosses (not edited):**
  - the card lemma for εἴργεσθαι is the lexicon headword **ἔργω**, the Ionic/epic form; the Attic and LSJ headword is **εἴργω**. Suggest renaming the headword (the cards depend on it, so I did not change the lemma);
  - see also gen_obj report § 5 (γείνομαι accent, δέος duplication, Ὀρόντης gloss, ἐπιστήμων gloss).

## 6) Open points settled (13 Dec 2026)
- Ex. 13 (Xen. Anab. 4.7.20) τῆς τῶν Ἑλλήνων εὐνοίας could be subjective — FIXED (alternative now stated): the τῶν Ἑλλήνων part (en/ru/ka) now cites Smyth § 1331, names the subjective reading ('to win the Greeks' goodwill') and says why the context excludes it. (the current reading stays: KEPT objective (Smyth § 1331 quotes this very phrase as an objective genitive, 'good-will towards the Greeks'))
- Ex. 12 (Pl. Menex. 241b) ἐχόμενον middle or passive — FIXED (alternative now stated): the φόβον part (en/ru/ka) now gives middle 'clinging, persisting' and the passive alternative 'held fast, entrenched'. The τῶν Ἑλλήνων part also cites Smyth § 2577 ('the fear felt by the Greeks', subjective). (the current reading stays: KEPT middle (card; GLAUx also tags it middle))
- Lexicon: εἴργεσθαι under headword ἔργω (Ionic) — KEPT: the entry now displays "εἴργω (Ion. ἔργω)" (overrides file); the key stays because the cards depend on it.
- Lexicon items referred to the gen_obj report (γείνομαι accent, δέος, Ὀρόντης, ἐπιστήμων) — KEPT: all four now have correct entries (γείνομαι "be born; (aor.) beget…", δέος "fear, alarm", Ὀρόντης "Orontas…", ἐπιστήμων "knowing, expert in (+ gen.)…"). None of them is on this handout's cards.
