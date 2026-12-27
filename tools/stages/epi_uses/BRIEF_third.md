# ἐπί with the accusative in Plato and Xenophon: against an enemy, or simply to? (AI review)
You read alone, from the Greek. sheet.md has one item for each ἐπί (ἐπ’, ἐφ’) + accusative: `- [id] sentence`. The ἐπί in question stands between ** **; the other words carry their number (word/12). Answer only for the marked one. Nothing in the sheet says what is expected.

One line for each item, in the order of the sheet, 5 fields separated by TAB:
id<TAB>code<TAB>companions<TAB>sure (1 or 0)<TAB>note

**code**
- `H` hostile: a verb of going, marching, leading, sending, riding, sailing, running, setting out, turning (also a noun of motion, e.g. ἡ ἐπὶ βασιλέα στρατεία) + ἐπί + a person, people, army, city, country, animal hunted, in order to attack: LSJ s.v. ἐπί C.I.4 "against". The context must show the attack: enemies named as such, war, battle, an accusation or legal attack, a hunter and his game. Also said of things (a storm of words, a troop of arguments) if the image is that of an attack.
- `D` plain direction with a verb of motion: to, towards, up to, as far as, on to (a place, a river, a door, a person one visits, one's own people), nothing hostile in it. Marching to a place that has to be reached, not taken, is D; going up to an enemy's position in order to look or to talk is D.
- `F` with a verb of motion, sending, calling: for, to get, to do (ἐπὶ ὕδωρ, ἐπὶ ξύλα, ἐπὶ τὰ ὅπλα "to arms", ἐπὶ δεῖπνον καλεῖν, ἐπὶ θήραν ἐξιέναι); also turning or coming to a subject or activity (ἐπὶ φιλοσοφίαν ἐλθεῖν).
- `N` everything else: no motion; extent in space or time (ἐπὶ πολύ, ἐπὶ τρεῖς ἡμέρας), number, position (ἐπὶ τὰ δεξιά, ἐφ’ ἵππον ἀναβαίνειν goes under D), degree, "in regard to", set over, and so on.
**companions**: for H: `number:word` of the verb (the form that carries the motion; if an infinitive or participle carries it, that one; not the auxiliary) and of the noun, name or pronoun after ἐπί (the noun, not article or adjective; the article only if there is no noun), comma-separated in the order of the sentence. For a noun of motion instead of a verb: the noun. For all other codes `-`. Copy number and word from the sheet, never count. Verb understood or outside the shown words: only the object, and say so in the note.
**sure**: 1; 0 only where the Greek and its context allow H and another code: give the better one, name both in the note.
**note**: short (English); wanted for H (how the context shows the attack, up to 10 words) and for every `sure` 0; else empty.

Traps: πορεύεσθαι ἐπὶ βασιλέα in the Anabasis is hostile when Cyrus marches to fight him (H), but going to the king to submit or to speak is D. A verb of hostile sense whose ἐπί phrase is only the place (ἐπὶ τὸ ἄκρον, seized before the enemy) is D or H: H only if the place is held by an enemy who is attacked. ἰέναι ἐπί τινα to visit or to ask someone is D. ἡγεῖσθαι, παρακαλεῖν ἐπί τι is F. εἰς, πρός are not in question.
Need of more context: the whole text is the field `pages` of /tmp/phil11/data/TEXT.json (TEXT = first part of the id); open it with a small command only for the place you need. Nothing else: no web, no agents, no scripts that judge. Work in slices of about 70 lines, read each sentence as a whole, write ans.tsv in your folder, last line `END<TAB>number of items`. At the end check with a small command: same ids in the same order, 5 fields, every number:word as in the sheet. Reply in three lines at most.

# Third reader
Here two readers (A, B) differed or one was in doubt (`?`). Their answers stand under each item; either, both or none may be right. Decide each from the Greek yourself, one line of the same 5 fields for each item.
Added rules: (1) `H` is also hostile action with a verb that is not one of motion, if ἐπί there means "against" and nothing else (band together, post, prepare, make allies against); that alone is no doubt: sure 1. The companion is then that verb. (2) sure 0 only where H and another code are really both possible; name both readings in the note, each in a few words. (3) The object is the noun; without a noun the participle or pronoun, not the article.
