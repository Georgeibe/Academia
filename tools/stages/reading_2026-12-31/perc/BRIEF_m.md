# Participles near a verb of perceiving, knowing, showing, without a mark (Plato, Xenophon)
Read first BRIEF.md of this folder: rule, codes, classes. There every participle has the mark perc already; here none has. The program took participles that are filed as object, complement, attribute or predicate, with a verb of that kind near by (in [brackets]); most of them probably belong to something else. The present member of the participle and of the words near by is shown (`/o`).
You read alone, another reader has the same items; open no other file; nothing in a repository; no git.
One line for each item, 7 fields, tab-separated, in the order of the sheet: `id  class  member  subject  words  governor  note`
- class V: verbal core of the complement of a verb of perceiving, knowing, remembering, finding, showing (the mark perc is missing). K: circumstantial, supplementary with another verb, or accusative absolute: member P, no perc. N noun, A attribute, X the present code is right and it is none of these (e.g. predicate n). ? open, both readings in the note.
- member: the right member of the participle.
- subject: `word:code` as in BRIEF.md, or `-`.
- words: only for V: the words of the mark: subject with article and agreeing attributes, and predicate; `-` if there are none in the sentence.
- governor: only for V: the governing word as it stands, FORM#n if the form occurs more than once in the sentence shown; otherwise `-`.
- note: one short reason; empty only for N, A, X that keep the present member.
Check number of lines, order of ids, 7 fields. Final message at most five lines.
