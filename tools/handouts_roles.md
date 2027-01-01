# Task: assign sentence-member roles (члены предложения) to every Greek word of syntax-handout examples

Do NOT edit /home/claude/academia, /tmp/ho/out or run git. Edit ONLY the 4th column of your files /tmp/ho/roles/<id>.tsv in place.

File format: per example a header `## ex N | ref | English translation`, then one line per Greek word:
`index <TAB> word <TAB> * (inside the [highlighted construction]) <TAB> ROLE <TAB> GLAUx hint`
The ROLE column is pre-filled automatically from the GLAUx treebank (relation, POS, ←head). It is often right but NOT reliable (mis-alignments, '?' = no hint, treebank errors, edge cases). Check EVERY line against the Greek sentence (full Greek of the example is in /tmp/ho/out/<id>.json, field "g"; its analysis in "parts"/"rel"; if the context is unclear read the passage in GLAUx with /tmp/ho/gx.py) and fix the ROLE column. Keep the other columns, the line order and the header lines unchanged. Exactly one ROLE per line from this list:

- subj — подлежащее: subject of a finite verb (main or subordinate clause): noun, pronoun, substantivized adjective/participle (ὁ βουλόμενος), relative pronoun when it is the subject of its clause, ὁ in ὁ δέ/ὁ μέν used as a pronoun.
- pred — сказуемое: every finite verb form (indicative, subjunctive, optative, imperative), in main and subordinate clauses; the copula ἐστί/ἦν etc.; a verbal adjective in -τέος/-τέον when no copula is written.
- pnom — именная часть сказуемого: predicate noun/adjective/participle with a copula or copula-like verb (finite, infinitive or participle: εἶναι, γίγνεσθαι, δοκεῖν, καλεῖσθαι …), predicative genitive/dative (Ἀμφίπολιν ἑαυτοῦ εἶναι → ἑαυτοῦ pnom), predicate accusative in a double accusative of naming/making/choosing (στρατηγὸν αὐτὸν ἀπέδειξε → στρατηγόν pnom), -τέον/-τέος with a written copula (the copula is pred).
- obj — прямое дополнение: accusative object of a verb (finite or non-finite), incl. the inner/cognate accusative and the person/thing accusatives of verbs with two objects (διδάσκω τινά τι → both obj). NOT the accusative subject of an infinitive (isubj), NOT the accusative of respect/extent (adv).
- iobj — косвенное дополнение: object in the genitive or dative governed by a verb/adjective (ἄρχω τινός, πείθομαι τινί, ἀξιός τινος, μεστός τινος, χρῶμαι τινί), dative of agent (ἡμῖν ποιητέον, πέπρακταί μοι), dative of possession (ἔστι μοι), dative of interest; a prepositional phrase that is a required object of the verb (λέγω πρός τινα, ἀπέχεσθαι ἀπό τινος): its noun = iobj.
- attr — определение: any modifier of a noun: agreeing adjective/pronoun/numeral, attributive participle, genitive depending on a noun (possessive, objective, subjective, partitive with a noun, material, measure), apposition, adnominal prepositional phrase (ἡ ἐν Σικελίᾳ μάχη → Σικελίᾳ attr).
- adv — обстоятельство: adverbs (incl. ἅμα, εὐθύς, πάλιν, οὕτως, interrogative πῶς, ποῦ), adverbial cases: dative of means/manner/cause/respect/measure of difference/time, accusative of respect/extent/time, adverbial accusative (τί ‘why’, οὐδέν ‘not at all’), genitive of time/place/price, genitive of comparison with a comparative or a word in -πλάσιος (μείζων ἐκείνου → ἐκείνου adv; the owner, 31 December 2026; but a genitive governed by a verb of comparing, περιγίγνομαί τινος, διαφέρω τινός, is iobj), and the noun of an adverbial prepositional phrase.
- isubj — подлежащее оборота: subject of an infinitive or participle construction: accusative (or nominative/dative) subject of an infinitive, genitive noun of a genitive absolute, accusative of an accusative absolute. A noun that a participium coniunctum agrees with keeps its main-clause role (subj/obj/iobj), not isubj.
- ipred — глагольный центр оборота: infinitive (also articular infinitive) and a participle that is the verbal core of a construction (genitive/accusative absolute, circumstantial = participium coniunctum, supplementary participle after τυγχάνω, παύομαι, οἶδα, ὁρῶ …). A participle used as a noun gets the noun role (subj/obj/iobj/adv …); an attributive participle (ὁ παρὼν καιρός) is attr.
- conj — служебные слова: conjunctions (καί, ἀλλά, ὅτι, ὡς, εἰ, ἐάν, ἵνα, ὥστε, ἐπεί, πρίν …), prepositions, particles (μέν, δέ, γάρ, οὖν, δή, γε, τοι, ἄρα, ἄν, κἄν), negations οὐ/μή/οὐδέ/μηδέ when they negate a word or clause, interjection ὦ.
- art — артикль: the article used as an article (also τοῦ/τῷ/τό of an articular infinitive).
- -  — none: vocatives and their attributes, ἔφη/φησί inserted parenthetically ARE pred (not -), oaths like νὴ Δία (Δία -), words you cannot classify at all (rare).

Principles: every word gets the role it has in ITS OWN clause (a word inside a relative or ὅτι-clause is classified inside that clause). Coordinated members share the role (καί itself is conj). A relative pronoun gets the role it has in the relative clause (ὃν εἶδον → obj). οὐδέν/μηδέν as ‘nothing’ object = obj, as ‘not at all’ = adv. When two readings are possible, choose the one that matches the example's own analysis (parts/rel); if still doubtful, choose the more standard school-grammar reading and list it in your report.

When done, run `python3 /tmp/ho/rolecheck.py <your ids…>` (it validates the files) and reply with: number of lines changed per handout, and at most 10 genuinely doubtful cases (handout, ex, word, your choice, alternative).

## The codes of the word cards and the roles of the handouts (31 December 2026)

| card | s | p | n | o | i | a | d | S | P | c | t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| handout | subj | pred | pnom | obj | iobj | attr | adv | isubj | ipred | conj | art |

A role is not taken over by the table alone: the two systems part where the handouts have their own rule (the agent with ὑπό is iobj or adv here and i on the cards, a vocative is `-`, the noun of a preposition that the verb requires is iobj). What must agree is the genitive of comparison: d on the card, adv here; and the participle that completes a verb of perceiving or knowing (οἶδα, ὁρῶ, ἀκούω …): P on the card, ipred here. Its subject is S / isubj where the verb governs the whole statement, o / obj (i / iobj in the genitive) where it governs the person or thing, and its predicate n / pnom.
`python3 tools/handouts_role_fixes.py --check` compares every word of an example with its place in the text of the site. Corrections of roles are written in `tools/handouts_role_fixes.tsv` with their ground, not into the source by hand.
A relative attracted into the genitive of comparison (πολλαπλασίαν ἧς σὺ ἔχεις) has d on the card, but keeps the role of its own clause here: obj.
The second member of a comparison with ἤ has the function of its counterpart (πείσομαι μᾶλλον τῷ θεῷ ἢ ὑμῖν: ὑμῖν iobj).
The supplementary participle with τυγχάνω, λανθάνω, φθάνω, διατελέω is P on the card and ipred here, its predicate noun n and pnom (τυγχάνει ἄξιος ὤν; the owner, 1 January 2027); `handouts_role_fixes.py --check` compares them.
