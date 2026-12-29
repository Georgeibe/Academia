# Reading word cards of the Anabasis in their sentences
The site shows for every Greek word a card: lemma, part of speech and parse, sentence member, for some prepositions the case. Read EVERY card of your sheet in its sentence and report every card that is wrong there. Analysers agreeing proves
nothing: a form that can be two things is often filed as the wrong one. Judge by the Greek, your knowledge of the grammar (Smyth, CGCG, Kühner–Gerth) and LSJ. Read only the sheet and this brief; no repository, no internet, no scripts that judge.

## The sheet
`## section`, then the text: `form‹lemma POS parse/member +case›`. No lemma = same as the form. No brackets = plain conjunction / particle / negative / one-case preposition (report it if it is something else here, e.g. καὶ is fine always, ὅτι = ὅ τι is not).
Parse short: nom gen dat acc voc · sg pl du · m f n · pres impf fut aor pf plpf · act mid pass m/p · ind subj opt imp inf ptc · comp sup · N noun, A adjective, V verb. The article has no letter: ‹nom sg m›.
Member after `/`: s subject · p finite verb · n predicate noun/adjective/participle · o object in the accusative · i object or complement in the genitive or dative, also after a preposition · a attribute, apposition · d adverbial · S subject of an infinitive or
participle · P infinitive or participle as verbal core. These come from an automatic parse. Report a member only if it is plainly wrong between: s, S, o, n, p, i (subject for object, object for predicate, dative for subject …). Leave a / d / i / P questions of taste.
`Greek:` the same text with its punctuation; `before:` / `after:` the words around it, where the neighbouring section is not on the sheet: context only, nothing to report there.
`mark CODE: words ← governing words @ marked verb` = a syntax mark: aci accusative + infinitive, nci, gen_abs, acc_abs, ei_opt, obl_opt, pot_opt, iter_opt, final_opt, fut_ptc, tygx (τυγχάνω/λανθάνω/φθάνω + ptc), art_inf, an_inf, perc, hoste_inf, hoste_ind, prin … Report a mark that is wrong.
`F12 word: …` = an open question of a program (Morpheus, Lemming, our inflection tables): decide it. The programs are often wrong: Morpheus knows few names and writes its analyses roughly.

## Conventions of the site, not errors
- One headword per word: πράττω → πράσσω, θάλαττα → θάλασσα, ξύν → σύν, ἐθέλω, middle headwords under the active (πορεύομαι → πορεύω, μεταπέμπομαι → μεταπέμπω, αἱρέομαι → αἱρέω). εἶπον → λέγω, ἐρῶ/εἴρηκα → ἐρῶ or λέγω, εἶδον → ὁράω, ἦλθον → ἔρχομαι, but ἰέναι, ᾔει → εἶμι (compounds «ἄπειμι (εἶμι)»).
- Comparatives and superlatives under the positive (πλείων, πλεῖστος → πολύς; μᾶλλον, μάλιστα → μάλα; κρείττων, κράτιστος → κρατύς; βελτίων, ἄριστος → ἀγαθός; ἐλάττων → ἐλαχύς). BUT whether the word is an adverb or an adjective here must be right: ἧττον, μεῖον, πλέον, πρότερον, ὕστερον, πρῶτον, βέλτιον, χεῖρον, κάλλιον, θᾶττον, τάχιστα, μάλιστα.
- οὔ τε, οὐ δέ, μή τε stand as two words with cards οὔτε, οὐδέ; ὅ τι as two words under ὅστις.
- Present-stem and perfect-stem forms that serve middle and passive are "m/p"; aorist and future middle and passive are kept apart. ἥκω, ᾠχόμην, οἶδα by their form (ἧκε impf; οἶδα pf).
- Substantivised adjectives stay adjectives (οἱ πολέμιοι, οἱ βάρβαροι, ethnics in -ιος); αὐτός is "personal pronoun" everywhere; ὁ δέ, οἱ μέν are the article.
- δύο: numeral with its case, dual, as on the cards (`numeral: accusative dual`; since 25 December 2026); other undeclined numerals: "numeral (indeclinable)"; ἐμός, πᾶς, ἄλλος, ἕκαστος, οὐδείς are adjectives.
- Gender of a genitive or dative plural (or of a masc./neut. singular) is decided by what the word refers to here.

## Answer
A file, one line per finding, fields separated by TAB, nothing else:
`section<TAB>word<TAB>FIX<TAB>right lemma<TAB>right parse<TAB>right member or case<TAB>reason in a few words, naming the words of the sentence that prove it`
- A program takes the answer and refuses the whole of it if one line is not of this form: always 7 fields (F-lines 3), a section and a word of the sheet, a reason, at least one value that differs from the card shown, one line for a word.
- Leave empty what is right already. word = as in the sheet; if it stands more than once in the section add #1, #2 … (the n-th of exactly this spelling); without it the line is refused. Member = one of the letters above (`-` = none); after a preposition a, g or d = its case.
- Parse in full English words as on the site (a word that no parse of the site has is refused; ἀλλήλων is "personal pronoun" there): `verb: aorist active subjunctive, 3rd person singular` · `verb: present middle/passive participle, accusative singular masculine` · `noun: accusative plural neuter` · `adjective: nominative singular neuter (comparative)` · `adverb (comparative)` · `relative pronoun: …`.
- ALT instead of FIX: the card is defensible, but another analysis is equally good (say which). ASK: something is wrong or doubtful, but you cannot decide.
- MEANING instead of FIX: the lemma is the wrong word for this sense (homonym).
- For every F-number of the sheet: `F12<TAB>OK<TAB>reason` or `F12<TAB>FIX<TAB>reason` (and with FIX also the FIX line). Reasons may be two or three words.
  OK = what the item asks about stays as it is; FIX = your FIX line changes just that. A program asks about lemma and parse (`case_role`: case and member), `readers differ` about the fields or the mark named there. So if only the member is wrong and the program asked about
  the parse: `OK`, and a FIX line for the member. OK with a FIX line on what was asked, or FIX without one, is refused.
- Last line: `END<TAB>number of sections read<TAB>CODE of this sheet` (it stands at the end of the sheet). It ties the answer to this one sheet; every reader has a sheet of his own.
Do not report cards that are right. Do not report spelling of lemmas by convention. Write the answer sheet by sheet as you go. In your final message: only the number of lines and what was unclear in the brief.

## Answers to questions of earlier readers
- δέω = need, ask, δεῖ, δέομαι; δέω² = bind. Wrong syntax mark: word field `mark CODE: words` (as in the sheet), FIX, reason; missing mark: `mark+ CODE: words` (never the code alone; words of this section, with #n where a word stands more than once). If the cards are right and only the mark is wrong, write the mark line alone. Adverbial πρῶτον, ὕστερον, πρότερον, δεύτερον, ταχύ and adverbial comparatives / superlatives: adverb. Adverbial πολύ, μικρόν, ὀλίγον, τὸ πρῶτον: leave.
- ὡς "about" with numerals: adverb. μύριοι 10,000: lemma μύριοι, numeral (declined). ἄν = ἐάν without brackets: report it. Object or subject filed as `a`: report it when it is plain. Accusative of respect or time: d. σταθμούς, παρασάγγας: leave.
- Words of two classes (29 December 2026, EDITORIAL.md 15a): ἅμα, ἐγγύς: preposition where the word itself governs the case, else adverb. ὡς, ὅτι before a superlative "as … as possible": adverb; conjunction where ὡς has a verb or predicate of its own (ὡς τάχιστα "as soon as"; ὡς ἐδύνατο τάχιστα, ὡς μάλιστα ἐδύνατο, ὡς οἷόν τε μάλιστα). οὐδέ, μηδέ (all texts): conjunction where it joins to a denial (also οὐδ’ ἄρα, οὐδέ γε, οὐδὲ μήν going on from one), adverb "not even, not either" within its clause. ξένος, νεκρός, στρεπτός: noun in the fixed sense "guest, stranger, mercenary", "corpse", "collar", adjective as a property. ὅσπερ, ὅπερ, ἅπερ …: lemma ὅσπερ. καθάπερ: conjunction under καθά. οὗ, ᾗ with -περ as adverbs stay. Words of a mark aci, nci, acc_abs, perc: no dependent genitive.
