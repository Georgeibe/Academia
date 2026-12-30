# Does the expression stand here? second sheet (AI review)
sheet.md: places where two words stand near each other (found by a program, so many may not belong together). Punctuation is left out: where it matters read the section in /tmp/v21/branch/data/TEXT.json (TEXT = the text name on the line), field pages. Read the full sentence and give a code:
- me_pollakis: `P` μὴ πολλάκις "lest perchance, that … not by some chance" · `O` "not often"
- para_doxan: `E` παρὰ δόξαν "contrary to expectation" · `O` "against one's own opinion" or other: say which
- hiera: `F` τὰ ἱερά (σφάγια) γίγνεται "the omens, the sacrifice turn out favourable" · `O` other (rites take place; ἱερὰ καλά with its own adjective; the words do not belong together)
- logon: `P` ἐμβάλλω λόγον "bring up, start a talk, propose for discussion" · `O` other
- hairei: `R` ὁ λόγος αἱρεῖ "the argument proves, reason requires" · `O` other
- the last group, sophist, needs no code list: at the end of your file write one line `muden<TAB>…`: Sophist 251d μήτε τὴν οὐσίαν κινήσει καὶ στάσει προσάπτωμεν μήτε ἄλλο ἄλλῳ μηδὲν μηδενί: which is the function of μηδενί (indirect object of προσάπτωμεν, or attribute of ἄλλῳ), sure 1/0, ground.
One line each, 4 fields, TAB: id, code, sure 1/0, ground (up to 15 words). No web, no agents, no look at other readers' answers. Last line END<TAB>number of coded places (without the muden line). Reply in three lines.
