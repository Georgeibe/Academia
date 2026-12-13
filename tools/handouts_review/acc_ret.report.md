# Review: acc_ret — Retained accusative with the passive (accusativus retentus)

I checked all 20 examples against GLAUx: verbatim text, refs, anchors, context and no reuse. I also checked the whole intro (en/ru/ka) against Smyth, Goodwin 1879/1900, KG I, CGCG, Штеле and Янзина, and checked the cards and roles. The handout was made consistent with double_acc (passive transformation, retained acc. = obj) and acc_resp (body parts).

## 1. Errors found and fixed (/tmp/nh/out/acc_ret.json)

| Place | Before → after | Reason / source |
|---|---|---|
| intro 1, en/ru/ka | "Russian textbooks speak of the accusative ‘сохраняемый при страдательном залоге’ (Штеле § 74 e …)" → "Штеле (§ 74 e) gives the school example Κῦρος πλοῖα αἰτεῖται … (active αἰτῶ Κῦρον πλοῖα)" | The term is not in Штеле, Янзина or Начальный курс II–III (grep "сохраня…"). Штеле only writes «В пассиве:». |
| intro 1, 5, en/ru/ka | τοῦτο οὐκ ἐψεύσθησαν → τοῦτο μὲν οὐκ ἐψεύσθησαν (+ Xen. Anab. 2.2.13 in intro 1) | The text has μέν (ex. 12). § 1574 in "See also" keeps Smyth's own wording. |
| intro 2, en/ru/ka | ἄλλο τι μεῖζον ἐπιταχθήσεσθε → ἄλλο τι μεῖζον … ἐπιταχθήσεσθε | Thuc. 1.140.5 has εὐθύς between the words (ex. 8). |
| intro 4, en/ru/ka | "with δεθεὶς τὰς χεῖρας … Smyth too speaks of respect (§ 1601 a, Note)" → Smyth counts the part of the body with a passive such as Homer's βέβληαι κενεῶνα as respect (§ 1601 a, Note) | § 1601 a N. does not mention δεθείς. It gives τὸν πλῆξ’ αὐχένα / βέβληαι κενεῶνα. |
| intro 4, en/ru/ka | ὄνομα ἓν κεκλημένοι Σικελιῶται (Thuc. 4.64; Smyth § 1621) → attributed to Smyth, with the text of Thucydides: ὄνομα ἓν κεκλημένους Σικελιώτας (dependent on an infinitive) | GLAUx Thuc. 4.64.3 has the accusative. Smyth normalised it to the nominative. |
| intro 4, ka | "საიტის ცხრილი" ("the site's table") → "საიტის მასალა" | It is a handout, not a table (also in ex. 10). |
| intro 4, en/ru/ka | agent πρός / ἀπό + gen. → added "Smyth § 1678" | § 1678: πρός "chiefly in poetry and Hdt."; ἀπό "indirect agent and source … chiefly in Thuc.". This confirms the claim and ex. 7 and 9. |
| intro 5, en/ru/ka | "In the present and perfect the [middle/passive] forms are the same" → "present, imperfect, perfect and pluperfect" | The statement was incomplete. |
| intro 6, en/ru/ka | πόλεμος ἐπολεμεῖτο → ὁ … κατὰ γῆν πόλεμος οὕτως ἐπολεμεῖτο Xen. Hell. 4.8.1 | The quotation must be verbatim (same fix as in acc_int). |
| intro 7, en | ὑπὸ βασιλέως … πεπραγμένος τοὺς φόρους → … τοὺς … φόρους (example 6); ὅσ’ ὑβρίσθην → ὅσ’ αὐτὸς ὑβρίσθην | Thuc. 8.5.5 has τοὺς ἐκ τῆς ἑαυτοῦ ἀρχῆς φόρους, and Dem. 21.21 has αὐτός. |
| ex. 10, tr ru/ka | the Russian and Georgian had no "died" | ἐτελεύτησαν was untranslated (en "and so died"). Now «… после того как им отрубили головы, погибли» / „… თავები მოჰკვეთეს და ასე აღესრულნენ“. |
| ex. 10–11 role clash | τὰς κεφαλὰς / τὴν χεῖρα: obj → **adv** (r and parts) | See § 3. |

Verified with no change needed:
- All 20 Greek texts are verbatim. Ex. 1, 4, 6, 7 and 15 differ only by " ·"/" ," spacing.
- Refs are right, and the anchors are right (6/20).
- Every r array was checked.
- Smyth quotes ex. 5, 6, 8, 9, 10, 12, 17, 18 and 19 (§§ 1574, 1621, 1632, 1748 a–b). KG § 411 Anm. 7 cites ex. 12, 13, 18 and 20.
- Context checks:
  - Isoc. 16.46: the cut removes only the genitive absolute.
  - Thuc. 5.37.1: Xenares and Cleobulus are the ephors of 5.36.
  - Pl. Leg. 917d: κατὰ δραχμὴν ἑκάστην goes with ὁπόσης ἂν τιμῆς ἀξιώσῃ, as analysed.
  - Lys. 22.2: πεισθείσης … ταῦτα follows the speaker's proposal.

## 2. Intro changes
Only the fixes in the table above. I verified every citation:
- Smyth §§ 1574, 1601 a N., 1604, 1618, 1619–1632, 1678, 1744–1750 (1750 = implied cognate subject).
- Goodwin 1879:
  - § 197, 1 and N. 1–2 (p. 244): N. 2 is the retained accusative, with ἐκκόπτεσθαι τὸν ὀφθαλμόν / ἀποτέμνεσθαι τὴν κεφαλήν "nothing to do with § 160".
  - § 198 (pp. 244–245)
  - § 164 (p. 217)
  - § 165 N. 1 (κακῶς πάσχειν / ἀκούειν, p. 217)
  - § 166 N. 4 (p. 218)
- Goodwin 1900 §§ 1239–1240 (pp. 265–266).
- KG I:
  - § 411 Anm. 7 (pp. 326–327: Thuc. 4.12 τραυματισθεὶς πολλά, Lys. 13.50, X. An. 2.2.13 and 5.7.11)
  - § 378, 7 (p. 125: ἐπιτρέπω/ἐπιτάσσω/ἐπιστέλλω; Th. 1.126, 5.37, 1.140)
- CGCG 30.9, 35.15.
- Штеле § 74 e–f (Κῦρος πλοῖα αἰτεῖται; οἱ προδόται μεγάλα βλάπτονται).
- Янзина урок 6 § 4.
- The intro's account of body-part accusatives matches acc_resp: Goodwin § 197 N. 2 and Smyth § 1748 b give the retained reading; KG § 410, 6, CGCG 30.14 and acc_resp give respect.

## 3. Author's doubtful points — verdicts
- **Role-code clash for body-part accusatives (ex. 10 Xen. Anab. 2.6.1 τὰς κεφαλάς, ex. 11 Hdt. 6.114 τὴν χεῖρα): settled as adv.**
  - The settled baseline acc_resp codes the same type adv: ex. 9 Xen. Cyr. 8.8.3 ἀπετμήθησαν τὰς κεφαλάς, plus ex. 8 and 10. Its § 6 decision may not be reopened (EDITORIAL § 8).
  - With adv, the identical phrase from the same author now has the same sentence-member code on both sheets.
  - Both readings stay stated in en/ru/ka:
    - The analyses of ex. 10–11 give the retained reading (Smyth § 1748 b quotes ex. 10) and the respect reading (KG, CGCG, acc_resp). They add that the role is marked adverbial as in "Accusative of respect", and that the retained reading explains the accusative's origin.
    - Intro block 4 gives the same rule ("Role code on this site …").
  - Other retained accusatives stay obj, as in double_acc (τὰ κτήματα, τὰ δύο μέρη).
- Ex. 4 is labelled type A, with the second οἷα (σκωφθῆναι) being type C as stated: **accept**.
- Ex. 13 αὐτός attr: **accept**. It is intensive with the subject of the infinitive, as in "καὶ αὐτὸς …" elsewhere on the site.
- Ex. 19 γενόμενός subj / φανερὸς pnom: **accept** (ὁ … γενόμενος is a substantivized participle, and πωλῶν is supplementary).
- Avoiding Pl. Tht. 147b: **accept**. CGCG 35.15 uses Tht. 146d αἰτηθεὶς ἓν πολλὰ δίδως, but that is not needed.
- Quotations taken only from grammars:
  - Hdt. 7.10 and Xen. Cyr. 6.3.3 are attributed to Smyth § 1748 a: **accept**.
  - Thuc. 4.64 is now corrected (see table).
  - Κῦρος πλοῖα αἰτεῖται is an attributed school example: **accept**.
- Ex. 1 (25 words): **accept**.
- Two readings: **accept all**.
  - Ex. 14 μείζω: internal accusative / adverb.
  - Ex. 20 πολλά: KG's τραύματα / adverbial.
  - Ex. 10–11 as above.

## 4. Card fixes / glosses
- 11 card fixes (acc_ret.fix.tsv). The most important:
  - Ex. 8 ξυγχωρήσετε: "aorist subjunctive" → **future indicative** (εἰ + fut. ind.; the subjunctive would be -ήσητε).
  - Ex. 9 Ξενάρους: lemma "χεναρες" (garbage) → Ξενάρης.
  - Ex. 11 πελέκεϊ: fem. → masc. (πέλεκυς, ὁ).
  - Ex. 3 μόνος: "adverb" → nom. sg. m. adjective.
  - Passive meanings: πεπραγμένος → middle/passive, ἐπεσταλμένοι → passive, τυπτέσθω → middle/passive.
  - Adverbs: δικαίως, πρῶτον, κάκιον, σοφώτερα.
- 13 glosses (acc_ret.gloss.tsv):
  - 12 empty: Χαβρίας, Ξενάρης, Λάμπρος, Ῥαμνούσιος, ῥητορικός, ἐποφείλω, Κυνέγειρος, Εὐφορίων, σιτοπώλης, ἀνακόπτω, τραυματίζω, λιποψυχέω.
  - 1 sense added: πράσσω "exact payment from someone (πράσσειν τινά τι)", from LSJ. ἐποφείλω, ἀνακόπτω and λιποψυχέω are glossed from LSJ, which cites these very passages (Th. 8.5, Th. 4.12).

## 5. Points still open
- Ex. 2 (Dem. 20.75): GLAUx ends with ".", but the en/ru/ka translations render the ironic hortatory subjunctive as a question ("shall we stand by …?"). This is defensible (indignant deliberative), but an editor may prefer an exclamation. I had no edition here to check the punctuation.
- The owner may still prefer obj in both handouts for body parts. That would mean reopening acc_resp § 6, which I did not do.
- The cards were not regenerated (mkcards.sh runs git in the repository).
