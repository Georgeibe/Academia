# Predicate genitives in the words of the marks aci, nci (Plato, Xenophon)

You read alone; another reader has the same items. AI review, from the Greek. Open no other file in this folder than this one and your sheet; nothing in a repository; no git.

A mark aci / nci names an infinitive, its words (the subject with article and attributes, and the predicate) and the governing word. Rule of the owner (31 December 2026): a genitive that is **itself the predicate** of the infinitive belongs to the words (τίνων ἔφησθα εἶναι τὸν ἔρωτα; παντὸς ἔδοξεν εἶναι "seemed to be anybody's business"; ὑμᾶς ἑαυτοῦ εἶναι "that you are his"; τῶν σωφρονικῶν εἶναι "to be one of the sensible"; πατρὸς γενέσθαι "be born of"; ἐτῶν … εἶναι). A genitive that **depends on another word** (on the subject, on a predicate noun or adjective, on a comparative, on a noun, a verb, a preposition) stays outside, as before.

Each item: id, the words now, the governor, the sentence: the infinitive in **stars**, the words of the mark in <angle brackets>, the governor in [square brackets], some genitives with their present member code in (round brackets): n predicate, a attribute, i complement, d adverbial, S subject. The program marked genitives by their code; many belong to another clause. Judge only the clause of the starred infinitive.

One line for each item, 6 fields, tab-separated, in the order of the sheet:
`id  predicate  words  code  sure  note`
- predicate: the genitive(s) that are themselves the predicate of this infinitive, with their article, attributes and coordinated genitives, in the order of the text; `-` if there is none.
- words: the genitive words of the present mark that must go out (dependent ones), or `-`.
- code: the member each predicate genitive should have if its present code is wrong (`ἵππων:n`), otherwise `-`. The head of the genitive phrase has n, its article t, its attribute a.
- sure: 1, or 0 if both readings hold (then both in the note).
- note: required when predicate is not `-` (one short reason) or sure is 0.
A genitive used as a predicate beside another predicate counts too. With a series of infinitives each has only its own predicate; if εἶναι is one for two members, both predicates belong to it. Predicative prepositional phrases (ἀπὸ τοῦ …, παρὰ σοῦ) are not predicate genitives.
Repeat a form that occurs more than once in the sentence as FORM#n counted inside the sentence shown. Write the answer file, check number of lines, order of ids, 6 fields. Final message at most five lines.
