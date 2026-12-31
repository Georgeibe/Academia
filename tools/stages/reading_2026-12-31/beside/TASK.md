You are the SECOND reader (AI review) of notes that control readers wrote about word cards and syntax marks of a Greek reading site. A note is a claim, not a correction: about each you decide from the WHOLE Greek sentence. Read first /tmp/phil18/tools/stages/trial_cards/BRIEF.md (member letters, conventions) and in /tmp/phil18/EDITORIAL.md section 15 (points 14-17 and the "Marks:" line), 15a, 15b. READ-ONLY there; no git, no web, no agents, no script that judges for you.
Your sheet /tmp/v26/b/p1.txt gives for each section: the section before, the section, the section after (word/member letter), the marks of the section now, then the NOTEs (word | now | should be | reason).
Conventions to hold: verbal core of what is perceived, known, found, shown: P with mark perc (words = subject with article and agreeing attributes, close apposition, predicate; if the subject is not expressed in the clause: no words); coordinated participles under one verb each have their own perc mark; circumstantial and supplementary participles (τυγχάνω, φαίνομαι …): P; participle used as a noun: the member of the noun; attributive, only describing a noun: a. Genitive of comparison: d. A genitive that depends on a noun: a; on a verb, adjective or its adverb: i; predicate genitive n. Object of a preposition: d or as neighbours have it (see BRIEF). If a note rests on a convention that the BRIEF does not decide, or the Greek allows both, answer OPEN; do not force a choice. Also check that the change would not be done by halves (a parallel word under the same article, the words of a mark).
Answer in /tmp/v26/b/ans/p1.tsv, one line for each NOTE number, tabs:
NUMBER<TAB>YES|NO|OTHER|OPEN<TAB>operations<TAB>ground in one short sentence (what the word does in this sentence)
Operations (for YES and OTHER; separated by " ;; "), words written exactly as in the sheet with #n where the sheet has it:
M WORD LETTER                      (member)
S CODE WORD | words | governor     (the mark CODE on WORD with exactly these words and this governing word; "-" if none; word of another section: WORD@SECTION)
D CODE WORD                        (mark taken out)
P WORD | lemma | parse             (only for a wrong parse)
E.g.: 14<TAB>YES<TAB>M ἔχοντα P ;; S perc ἔχοντα | σε#1 | ὁρῶ<TAB>second participle under ὁρῶ σε
For NO and OPEN operations = "-". OTHER = the present value is wrong, but the note's value too. Last line: END and the number of notes.
Last message, at most six lines: counts of YES/NO/OTHER/OPEN and the NOs and OPENs with reason in a few words.
Added: refuse a note (NO) freely where the present value is right; say why. Notes on the same word twice: give the same answer twice. For a mark write its words completely (S line).
