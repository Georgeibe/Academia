# Participles under a verb of perceiving, knowing, showing (Plato, Xenophon)

You read alone; another reader has the same items. AI review, from the Greek. Open no other file in this folder than this one and your sheet; nothing in a repository; no git.

Rule of the owner (31 December 2026): a participle that is the **verbal core** of the complement of a verb of perceiving, knowing, remembering, finding, showing and the like (ὁρῶ αὐτὸν ἰόντα, οἶδα ταῦτα οὕτως ἔχοντα, ἤκουσα αὐτοῦ λέγοντος, σύνοιδα ἐμαυτῷ ἁμαρτών / ἁμαρτόντι) has the member **P**. The subject of the participle and its predicate noun or adjective have functions of their own. Participles used as nouns, attributes and doubtful places are judged one by one, not by the mark.

Each item: id, the participle with its parse, the word that governs it, the words the mark has now, the sentence (the participle in **stars**, the governing word in [brackets]), and the present member codes of the words near by that agree with the participle or belong to the mark. The present member of the participle itself is NOT shown.

Codes: S subject of an infinitive or participle · o accusative object · i dative or genitive complement of a verb or adjective · n predicate noun or adjective · a attribute (inside a noun phrase, apposition) · d adverbial, also a noun after a preposition · s subject of a finite verb · P verbal core.

One line for each item, 7 fields, tab-separated, in the order of the sheet:

`id  class  member  subject  predicate  mark  note`

- class: **V** verbal core of the complement of the governing word (member P) · **K** circumstantial participle, not a complement: "seeing him *while he was* …", agreeing with a word that is the object for itself (member P too, but the mark perc would be wrong) · **N** used as a noun, with or without article ("the ones who …"): member is the noun's function · **A** attribute of a noun, inside its phrase: member a · **?** open: two readings hold; member of the more probable one, both readings in the note.
- member: P, or for N and A the code.
- subject: the word(s) that are the subject of the participle with the code each should have, `αὐτὸν:S`; only head nouns or pronouns, no articles. `-` if none is expressed. **Do not choose between S, o and i** (after the pilot: "I see him" and "I see that he …" shade into each other, a genitive after ἀκούω or a dative after σύνοιδα is both governed and subject): if the present code is S, o or i (s in the nominative), give it unchanged. Only another code (a, d, n, P, none) at a word that is the head of the subject is wrong: then give the right one, with a note. A nominative subject that the participle shares with the governing verb is not required among the words of the mark.
- predicate: predicate noun or adjective of the participle (with ὄντα, γιγνόμενον, καλούμενον …), `σοφὸν:n`; `-` if none.
- mark: 1 the mark perc is right (governing word and words); 0 wrong: say in the note what is right. A mark without words though the subject is expressed: 0 and the words. No objects or adverbs in the words; subject with article and all attributes that agree, coordinated subjects, and all coordinated predicates. A dependent genitive or a prepositional phrase never belongs to them. In the note give the full list of the words as it should be: `words: τὸν ἄνδρα σοφὸν`.
- note: short; required for K, N, A, ? and mark 0, otherwise empty.

Traps: ὁρῶ τοὺς φεύγοντας can be "I see the fugitives" (N) — an article makes a noun only if there is no other subject; τὸν ἄνδρα ὁρῶ παρόντα (V) beside τὸν παρόντα ἄνδρα ὁρῶ (A). οἷος, ὅσος, relative pronouns can be the subject. Several participles under one verb: each on its own. πολλοὺς ὁρῶ βουλομένους: V. A participle that depends on another participle or infinitive inside the complement is K or belongs to it, not V.
Write your answer file with a small script or the Write tool, then check: number of lines, order of ids, 7 fields. Final message: at most six lines (counts of classes, the doubtful cases of the RULE, not of single places).
