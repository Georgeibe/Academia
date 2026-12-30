#!/usr/bin/env python3
"""Find fixed expressions (idioms) in every site text.

Writes data/idioms.json  = {id: [greek, ru, en, ka]}
and in each data/<text>.json the key I = [[[token indices, 0-based], id], ...].

Pattern elements: 'L:lemma|lemma' (lemma), 'Q' (nominative participle), 'S' (superlative), 'P' (accusative of a person), 'F:regex' (form without accents/breathings, lower case,
full match), suffix '?' = optional. Mode 'seq' = in this order with at most `gap` words between
neighbours; 'bag' = in any order within `win` consecutive words. Never across a sentence end.
"""
import json, glob, os, re, sys, unicodedata as ud
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import echo_uses, read_uses

here = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(here, '..', 'data')

# id: (mode, gap/win, [elements], greek, ru, en, ka)
ID = {
 'eis_cheiras': ('bag', 5, ['F:εις', 'F:χειρας', 'L:ἔρχομαι|εἶμι|ἀφικνέομαι|ἥκω'], 'εἰς χεῖρας ἰέναι (ἐλθεῖν)',
   'вступать в рукопашную, сходиться врукопашную', 'come to close quarters, come to blows', 'ხელჩართულ ბრძოლაში შესვლა'),
 'eis_logous': ('bag', 4, ['F:εις', 'F:λογους', 'L:ἔρχομαι|εἶμι|ἀφικνέομαι|ἥκω'], 'εἰς λόγους ἐλθεῖν (τινί)',
   'вступить в переговоры, заговорить (с кем-л.)', 'enter into talks (with sb.)', 'მოლაპარაკებაში შესვლა (ვინმესთან)'),
 'eu_poiein': ('seq', 2, ['F:ευ', 'L:ποιέω'], 'εὖ ποιεῖν (τινα)',
   'делать добро, благодетельствовать (кому-л.)', 'do good to, benefit (sb.)', 'სიკეთის კეთება (ვინმესთვის)'),
 'kakos_poiein': ('seq', 2, ['F:κακως', 'L:ποιέω'], 'κακῶς ποιεῖν (τινα)',
   'делать зло, вредить (кому-л.)', 'do harm to, injure (sb.)', 'ბოროტების კეთება, ზიანის მიყენება'),
 'eu_prattein': ('seq', 1, ['F:ευ', 'L:πράσσω'], 'εὖ πράττειν',
   'благоденствовать, быть счастливым (не «хорошо делать»)', 'fare well, prosper', 'კეთილდღეობა, ბედნიერად ყოფნა'),
 'kakos_prattein': ('seq', 1, ['F:κακως', 'L:πράσσω'], 'κακῶς πράττειν',
   'бедствовать, быть в беде', 'fare badly, be in trouble', 'გაჭირვებაში ყოფნა'),
 'eu_echein': ('seq', 1, ['F:ευ|καλως', 'L:ἔχω'], 'εὖ (καλῶς) ἔχειν',
   'быть в порядке, хорошо обстоять', 'be well, be in good order', 'კარგად ყოფნა, წესრიგში ყოფნა'),
 'kakos_echein': ('seq', 1, ['F:κακως', 'L:ἔχω'], 'κακῶς ἔχειν',
   'быть в плохом состоянии, плохо себя чувствовать', 'be in a bad state, be ill', 'ცუდად ყოფნა'),
 'peri_pollou': ('seq', 3, ['F:περι', 'F:πολλου|πλειονος|πλεισ?του|παντος|ολιγου|ουδενος|μηδενος|ελαχιστου|μεγαλου', 'L:ποιέω|ἡγέομαι'],
   'περὶ πολλοῦ (πλείστου, παντός, ὀλίγου, οὐδενός) ποιεῖσθαι',
   'высоко (выше всего, мало, ни во что) ценить', 'value highly (above all, little, not at all)', 'მაღლა (ყველაფერზე მეტად, ცოტად, არაფრად) დაფასება'),
 'diken_didonai': ('bag', 4, ['F:δικην|δικας', 'L:δίδωμι|δοτέος'], 'δίκην διδόναι',
   'нести наказание, быть наказанным', 'pay the penalty, be punished', 'სასჯელის მიღება, დასჯა'),
 'diken_lambanein': ('bag', 2, ['F:δικην|δικας', 'L:λαμβάνω'], 'δίκην λαμβάνειν (παρά τινος)',
   'наказывать (кого-л.), получать удовлетворение', 'punish (sb.), exact a penalty', 'დასჯა (ვინმესი)'),
 'diken_pheugein': ('bag', 4, ['F:δικην|γραφην|δικας', 'L:φεύγω'], 'δίκην (γραφὴν) φεύγειν',
   'быть обвиняемым, находиться под судом', 'be prosecuted, be a defendant', 'ბრალდებულად ყოფნა'),
 'graphen_graphesthai': ('bag', 4, ['F:γραφην', 'L:γράφω'], 'γραφὴν γράφεσθαι (τινα)',
   'подавать письменное обвинение (на кого-л.)', 'bring a written indictment (against sb.)', 'წერილობითი ბრალდების შეტანა'),
 'charin_eidenai': ('bag', 4, ['F:χαριν|χαριτας', 'L:οἶδα|ἔχω'], 'χάριν εἰδέναι (ἔχειν) τινί',
   'быть благодарным кому-л.', 'be grateful to sb.', 'მადლიერად ყოფნა ვინმესი'),
 'charin_apodidonai': ('bag', 4, ['F:χαριν|χαριτας', 'L:ἀποδίδωμι'], 'χάριν ἀποδιδόναι',
   'отблагодарить, воздать благодарностью', 'return a favour, repay kindness', 'მადლობის გადახდა, სამაგიეროს მიზღვა'),
 'logon_didonai': ('bag', 3, ['F:λογον', 'L:δίδωμι|ἀποδίδωμι|ὑπέχω'], 'λόγον διδόναι',
   'давать отчёт, отчитываться', 'give an account, render account', 'ანგარიშის ჩაბარება'),
 'en_no_echein': ('seq', 2, ['F:εν', 'F:νω', 'L:ἔχω'], 'ἐν νῷ ἔχειν',
   'намереваться, иметь в виду', 'intend, have in mind', 'განზრახვა, ფიქრად ქონა'),
 'noun_prosechein': ('bag', 4, ['F:νουν', 'L:προσέχω'], 'τὸν νοῦν προσέχειν (τινί)',
   'обращать внимание (на что-л.)', 'pay attention (to sth.)', 'ყურადღების მიქცევა'),
 'hos_sup': ('seq', 0, ['F:ως|οτι', 'S'], 'ὡς (ὅτι) + превосх. степень',
   '«как можно …»: ὡς τάχιστα — как можно скорее, ὡς πλεῖστοι — как можно больше', '“as … as possible”: ὡς τάχιστα — as fast as possible', '«რაც შეიძლება …»: ὡς τάχιστα — რაც შეიძლება სწრაფად'),
 'hos_acc': ('seq', 0, ['A:ὡς', 'P'], 'ὡς + вин. п. (о лице)',
   'к (кому-л.) — только с лицами, после глаголов движения: ὡς βασιλέα — к царю', 'to (a person), only with persons, after verbs of motion: ὡς βασιλέα - to the king', 'ვინმესთან (მხოლოდ პირებზე, მოძრაობის ზმნებთან): ὡς βασιλέα - მეფესთან'),
 # in Plato and Xenophon from tools/oichomai_uses.tsv (tools/read_uses.py); the pattern serves the study texts
 'oichetai_ptc': ('bag', 3, ['L:οἴχομαι', 'Q'], 'οἴχομαι + причастие (ᾤχετο ἀπιών)',
   'уйти прочь, умчаться, скрыться: главную мысль несёт причастие, οἴχομαι добавляет «прочь, и был таков»: ᾤχετο ἀπιών — ушёл прочь, ᾤχετο ἀπελαύνων — ускакал, ᾤχετο ἀποδράς — тайком бежал, ᾤχετο ἄγων — увёл с собой', 'be off, be gone (doing): the participle carries the main idea, οἴχομαι adds “off, away, and was gone”: ᾤχετο ἀπιών - he was off, ᾤχετο ἀπελαύνων - he rode off, ᾤχετο ἀποδράς - he stole away, ᾤχετο ἄγων - he took (him) off with him', 'წავიდა და გაქრა: მთავარ აზრს მიმღეობა გადმოსცემს, οἴχομαι უმატებს „შორს, და გაქრა“: ᾤχετο ἀπιών — წავიდა, ᾤχετο ἀπελαύνων — გაჭენდა, ᾤχετο ἀποδράς — მალულად გაიქცა, ᾤχετο ἄγων — თან წაიყვანა'),
 'ten_tachisten': ('seq', 0, ['F:την', 'F:ταχιστην'], 'τὴν ταχίστην (ὁδόν)',
   'кратчайшим путём, как можно скорее', 'by the quickest way, as fast as possible', 'უმოკლესი გზით, რაც შეიძლება სწრაფად'),
 'ou_monon': ('seq', 12, ['F:ου|ουκ|ουχ|μη', 'F:μονον', 'F:αλλα|αλλ', 'F:και'], 'οὐ μόνον … ἀλλὰ καί',
   'не только …, но и', 'not only … but also', 'არა მარტო …, არამედ'),
 'allos_te_kai': ('seq', 0, ['F:αλλως|αλλα', 'F:τε', 'F:και'], 'ἄλλως τε καί',
   'особенно, в особенности', 'especially, above all', 'განსაკუთრებით'),
 'kalos_kagathos': ('seq', 1, ['F:καλο[ςνυι]|καλω|καλων|καλοις|καλους|καλη|καλην', 'F:κ?αγαθο[ςνυι]|κ?αγαθω|κ?αγαθων|κ?αγαθοις|κ?αγαθους|κ?αγαθη|κ?αγαθην'],
   'καλὸς κἀγαθός', 'благородный, достойный человек (идеал гражданина)', 'gentleman, noble and good man', 'კეთილშობილი, ღირსეული ადამიანი'),
 'te_hysteraia': ('seq', 0, ['F:τη', 'F:υστεραια'], 'τῇ ὑστεραίᾳ (ἡμέρᾳ)',
   'на следующий день', 'on the next day', 'მეორე დღეს'),
 'hama_hemera': ('seq', 1, ['F:αμα', 'F:ημερα|ηοι|εω'], 'ἅμα (τῇ) ἡμέρᾳ, ἅμα ἕῳ',
   'на рассвете', 'at daybreak', 'განთიადისას'),
 'kata_kratos': ('seq', 0, ['F:κατα|ανα', 'F:κρατος'], 'κατὰ κράτος',
   'изо всех сил; силой, приступом', 'with all one’s might; by storm', 'მთელი ძალით; იერიშით'),
 'kata_tachos': ('seq', 0, ['F:κατα|δια', 'F:ταχος|ταχεων'], 'κατὰ τάχος, διὰ ταχέων',
   'быстро, поспешно', 'quickly, in haste', 'სწრაფად, ჩქარა'),
 'ek_toutou': ('seq', 0, ['F:εκ|εξ', 'F:τουτου|τουτων'], 'ἐκ τούτου (τούτων)',
   'после этого; вследствие этого', 'after this; in consequence', 'ამის შემდეგ; ამის გამო'),
 'en_touto': ('seq', 0, ['F:εν', 'F:τουτω'], 'ἐν τούτῳ',
   'тем временем; в этом', 'meanwhile; in this', 'ამასობაში; ამაში'),
 'en_to_paronti': ('seq', 0, ['F:εν', 'F:τω', 'F:παροντι'], 'ἐν τῷ παρόντι',
   'в настоящий момент, сейчас', 'at present, for the moment', 'ამჟამად'),
 'to_onti': ('seq', 0, ['F:τω', 'F:οντι'], 'τῷ ὄντι',
   'на самом деле, действительно', 'in reality, really', 'სინამდვილეში, ნამდვილად'),
 'ou_pollo_hysteron': ('seq', 1, ['F:πολλω|ολιγω|μικρω', 'F:υστερον'], 'οὐ πολλῷ (ὀλίγῳ) ὕστερον',
   'немного спустя', 'not long after, a little later', 'ცოტა ხნის შემდეგ'),
 'ouden_hetton': ('seq', 0, ['F:ουδεν|μηδεν', 'F:ηττον|ησσον'], 'οὐδὲν ἧττον',
   'тем не менее, ничуть не меньше', 'none the less', 'მიუხედავად ამისა, არანაკლებ'),
 'ouch_hekista': ('seq', 0, ['F:ουχ|ουκ', 'F:ηκιστα'], 'οὐχ ἥκιστα',
   'не в последнюю очередь, особенно', 'not least, especially', 'არანაკლებ, განსაკუთრებით'),
 'malista_ge': ('seq', 0, ['F:μαλιστα|πανυ', 'F:γε?'], 'μάλιστά γε, πάνυ γε',
   'конечно, именно так (ответ)', 'certainly, quite so (in answers)', 'რა თქმა უნდა, ზუსტად ასე'),
 'panu_men_oun': ('seq', 0, ['F:πανυ', 'F:μεν', 'F:ουν'], 'πάνυ μὲν οὖν',
   'совершенно верно, разумеется', 'certainly, by all means', 'სრულიად სწორია, რა თქმა უნდა'),
 'pos_gar_ou': ('seq', 0, ['F:πως', 'F:γαρ', 'F:ου|ουκ|ουχ'], 'πῶς γὰρ οὔ;',
   'как же иначе? конечно', 'of course (lit. how not?)', 'როგორ არა? რა თქმა უნდა'),
 'ti_men': ('seq', 0, ['F:τι', 'F:μην'], 'τί μήν;',
   'а как же? конечно', 'of course, what else?', 'აბა რა? რა თქმა უნდა'),
 'hos_epos_eipein': ('seq', 0, ['F:ως', 'F:επος', 'F:ειπειν'], 'ὡς ἔπος εἰπεῖν',
   'так сказать; почти', 'so to speak; almost', 'ასე ვთქვათ; თითქმის'),
 'hos_eikos': ('seq', 0, ['F:ως', 'F:εικος'], 'ὡς εἰκός',
   'как и следовало ожидать, естественно', 'as is likely, naturally', 'როგორც მოსალოდნელი იყო'),
 'delon_hoti': ('seq', 0, ['F:δηλον', 'F:οτι'], 'δῆλον ὅτι',
   'ясно, что; очевидно', 'clearly, obviously', 'ცხადია, რომ'),
 'eu_oida_hoti': ('seq', 1, ['F:ευ', 'L:οἶδα', 'F:οτι'], 'εὖ οἶδ’ ὅτι',
   'наверняка, я уверен', 'I am sure, certainly', 'კარგად ვიცი, ნამდვილად'),
 'ouk_estin_hopos': ('seq', 0, ['F:ουκ|ουδ', 'F:εστιν?|ην', 'F:οπως'], 'οὐκ ἔστιν ὅπως',
   'никак невозможно, ни в коем случае', 'there is no way that', 'არანაირად არ შეიძლება'),
 'estin_hoi': ('seq', 0, ['A:ἔστιν|ἔστι|εἰσίν|ἦν|ἦσαν', 'A:οἵ|ὧν|οἷς|οὕς|αἵ|ἅς|ὅτε|οὗ|ὅπου|ὅπῃ|ἃ'], 'ἔστιν οἵ, ἔστιν ὅτε, ἔστιν οὗ',
   'некоторые; иногда; кое-где', 'some; sometimes; somewhere', 'ზოგი; ზოგჯერ; სადღაც'),
 'mega_phronein': ('seq', 1, ['F:μεγα|μειζον|μεγιστον', 'L:φρονέω'], 'μέγα φρονεῖν',
   'гордиться, быть высокого мнения о себе', 'be proud, think highly of oneself', 'ამაყობა, თავის დიდად მიჩნევა'),
 'eis_kalon': ('seq', 0, ['F:εις|ες', 'F:καλον'], 'εἰς καλόν',
   'кстати, вовремя', 'at the right moment, opportunely', 'დროულად, სწორედ დროზე'),
 'hopla_tithesthai': ('bag', 4, ['F:οπλα', 'L:τίθημι'], 'τίθεσθαι τὰ ὅπλα',
   'построиться в боевой порядок, стать под оружием; (иногда) сложить оружие', 'take up position under arms, ground arms', 'იარაღით მწყობრში დადგომა'),
 'eirenen_poieisthai': ('bag', 4, ['F:ειρηνην|σπονδας', 'L:ποιέω|σπένδω'], 'εἰρήνην (σπονδὰς) ποιεῖσθαι',
   'заключать мир (договор, перемирие)', 'make peace (a truce)', 'ზავის (ხელშეკრულების) დადება'),
 'pragmata_parechein': ('bag', 4, ['F:πραγματα', 'L:παρέχω'], 'πράγματα παρέχειν (τινί)',
   'доставлять хлопоты, беспокоить', 'cause trouble (to sb.)', 'შეწუხება, საქმის გაჩენა'),
 'epi_poda': ('seq', 1, ['F:επι', 'F:ποδα', 'L:ἀνάγω|ἀναχωρέω'], 'ἐπὶ πόδα ἀνάγειν',
   'отступать шагом назад, лицом к врагу', 'retire step by step, facing the enemy', 'უკან დახევა მტრისკენ პირით'),
 'chairein_keleuein': ('bag', 4, ['F:χαιρειν', 'L:κελεύω|λέγω|ἐάω|φημί'], 'χαίρειν κελεύειν (ἐᾶν)',
   'распрощаться, оставить в покое', 'bid farewell, dismiss', 'გამოთხოვება, თავის დანებება'),
 'ex_isou': ('seq', 0, ['F:εξ', 'F:ισου'], 'ἐξ ἴσου',
   'поровну, на равных', 'on equal terms, equally', 'თანაბრად'),
 # only where tools/idiom_uses.tsv puts it (read in the sentence): no pattern
 'eis_cheiras_give': (None, 0, [], 'εἰς χεῖρας ἰέναι (ἐλθεῖν) τινί',
   'отдаться, попасть в чьи-л. руки; сдаться (кому: дат.)', 'put oneself, come into sb’s hands; surrender (to: dat.)', 'ვინმეს ხელში ჩავარდნა, დანებება (ვის: მიც.)'),
 'to_loipon_rest': (None, 0, [], 'τὸ λοιπόν (+ род. / gen.)',
   'остальное, оставшаяся часть (чего: род.)', 'the rest, what is left (of: gen.)', 'დანარჩენი, დარჩენილი ნაწილი (რისა: ნათ.)'),
 'ti_malista': (None, 0, [], 'τί μάλιστα;',
   'что именно? почему именно?', 'what exactly? why exactly?', 'კერძოდ რა? კერძოდ რატომ?'),
 'hoion_te': (None, 0, [], 'οἷόν τε (без ἐστί / without ἐστί)',
   'возможно; ὡς οἷόν τε насколько возможно', 'possible; ὡς οἷόν τε as far as possible', 'შესაძლებელია; ὡς οἷόν τε რამდენადაც შესაძლებელია'),
 'me_pollakis': (None, 0, [], 'μὴ πολλάκις',
   'чтобы как-нибудь не, чего доброго', 'lest perchance, that … not by some chance', 'ვაითუ, იმის შიშით რომ როგორმე'),
 'para_doxan': (None, 0, [], 'παρὰ δόξαν',
   'против ожидания, неожиданно', 'contrary to expectation', 'მოლოდინის საწინააღმდეგოდ'),
 'hiera_gignetai': (None, 0, [], 'γίγνεται τὰ ἱερά (σφάγια)',
   'жертвы благоприятны, знамения удались', 'the sacrifices, the omens turn out favourable', 'მსხვერპლი კარგის მომასწავებელია'),
 'logon_emballo': (None, 0, [], 'ἐμβάλλω λόγον',
   'заводить речь, предлагать для обсуждения', 'bring up a subject, propose for discussion', 'საუბრის ჩამოგდება, განსახილველად წამოყენება'),
 'logos_hairei': (None, 0, [], 'ὁ λόγος αἱρεῖ',
   'рассуждение доказывает, разум велит', 'the argument proves, reason requires', 'მსჯელობა ამტკიცებს, გონება მოითხოვს'),
 'echo_amphi': (None, 0, [], 'ἔχω ἀμφί τι',
   'быть занятым чем-л.', 'be busy with sth.', 'რაღაცით დაკავებული ყოფნა'),
 'to_loipon': ('seq', 0, ['F:το|του', 'F:λοιπον|λοιπου'], 'τὸ λοιπόν, τοῦ λοιποῦ',
   'впредь, в будущем', 'for the future, henceforth', 'მომავალში, ამიერიდან'),
 'en_merei': ('seq', 0, ['F:εν', 'F:μερει'], 'ἐν μέρει',
   'по очереди; в свою очередь', 'in turn', 'რიგრიგობით'),
 'hoi_en_telei': ('seq', 0, ['F:οι|των|τοις|τους', 'F:εν', 'F:τελει'], 'οἱ ἐν τέλει',
   'власти, должностные лица', 'the authorities, those in office', 'ხელისუფლება, თანამდებობის პირები'),
 'ta_epitedeia': ('seq', 0, ['F:τα|των|τοις', 'F:επιτηδεια|επιτηδειων|επιτηδειοις'], 'τὰ ἐπιτήδεια',
   'съестные припасы, продовольствие', 'provisions, supplies', 'სურსათი, მარაგი'),
 'ouden_deinon': ('seq', 0, ['F:ουδεν|μηδεν', 'F:δεινον'], 'οὐδὲν δεινόν',
   'ничего страшного', 'nothing terrible', 'არაფერი საშიში'),
 'hosper_an_ei': ('seq', 0, ['F:ωσπερ', 'F:αν', 'F:ει'], 'ὥσπερ ἂν εἰ',
   'как если бы', 'just as if', 'თითქოს'),
 'ouk_eis_makran': ('seq', 0, ['F:εις', 'F:μακραν'], 'εἰς μακράν',
   'надолго, в далёком будущем', 'for a long time, at a distance', 'დიდხანს, შორს'),
 'met_oligon': ('seq', 0, ['F:μετ', 'F:ολιγον'], 'μετ’ ὀλίγον',
   'вскоре', 'shortly after', 'მალე'),
 'di_ochlou': ('bag', 4, ['F:δι|δια', 'F:οχλου', 'L:γίγνομαι|εἰμί'], 'δι’ ὄχλου εἶναι (γίγνεσθαι) τινί',
   'докучать, быть в тягость (кому-л.)', 'be troublesome, be a nuisance (to sb.)', 'შეწუხება, ტვირთად ყოფნა (ვინმესთვის)'),
 'gen_time': ('seq', 0, ['F:τοσουτων|τοσουτου', 'F:ετων|χρονου|ημερων|μηνων'], 'τοσούτων ἐτῶν, τοσούτου χρόνου (род. п. времени)',
   'родительный времени: «в течение / за столько-то времени» (часто при отрицании): τοσούτων ἐτῶν οὐδὲ προσεῖπον — за столько лет даже не заговорил; πολλοῦ χρόνου οὐκ — давно не', 'genitive of time within which (often with a negative): τοσούτων ἐτῶν οὐδὲ προσεῖπον — in all these years I never even spoke to you; πολλοῦ χρόνου οὐκ — not for a long time', 'დროის ნათესაობითი: „ამდენი ხნის განმავლობაში“ (ხშირად უარყოფით): τοσούτων ἐτῶν οὐδὲ προσεῖπον — ამდენი წლის განმავლობაში არც კი გამოგელაპარაკე'),
 'gen_time_neg': ('seq', 1, ['F:ουπω|ουκετι|ουδε', 'F:πολλου|ολιγου', 'F:χρονου'], 'οὔπω πολλοῦ χρόνου (род. п. времени)',
   'родительный времени: «в течение / за столько-то времени» (часто при отрицании): τοσούτων ἐτῶν οὐδὲ προσεῖπον — за столько лет даже не заговорил; πολλοῦ χρόνου οὐκ — давно не', 'genitive of time within which (often with a negative): τοσούτων ἐτῶν οὐδὲ προσεῖπον — in all these years I never even spoke to you; πολλοῦ χρόνου οὐκ — not for a long time', 'დროის ნათესაობითი: „ამდენი ხნის განმავლობაში“ (ხშირად უარყოფით): τοσούτων ἐτῶν οὐδὲ προσεῖπον — ამდენი წლის განმავლობაში არც კი გამოგელაპარაკე'),
 'alla_men': ('seq', 0, ['F:αλλα', 'F:μην'], 'ἀλλὰ μήν',
   'но ведь, однако же; а кроме того (переход к новому доводу)', 'but surely, yet; moreover (new step in an argument)', 'მაგრამ ხომ, თუმცა; გარდა ამისა (ახალი არგუმენტი)'),
 'ou_deta': ('seq', 0, ['F:ου', 'F:δητα'], 'οὐ δῆτα',
   'конечно нет, нет же (ответ)', 'certainly not (answer)', 'რა თქმა უნდა, არა (პასუხი)'),
 'allo_ti_e': ('seq', 0, ['F:αλλο', 'F:τι', 'F:η'], 'ἄλλο τι ἤ …;',
   '«не правда ли, что …?» — вопрос, ждущий согласия', '“is it not the case that …?” — a question expecting yes', '„განა ასე არ არის, რომ …?“ — დასტურის მომლოდინე კითხვა'),
 'hekon_einai': ('seq', 0, ['F:εκων|εκουσα|εκοντες|εκουσαι', 'F:ειναι'], 'ἑκὼν εἶναι',
   'по своей воле, сознательно (обычно при отрицании: «ни за что не …»)', 'willingly, of one’s own will (usually with a negative)', 'საკუთარი ნებით (ჩვეულებრივ უარყოფით: „არაფრით არ …“)'),
 'hoios_te': ('seq', 1, ['F:οιος|οια|οιον|οιοι|οιαι|οια|οιου|οιων|οιους|οιας', 'F:τ|τε', 'L:εἰμί|γίγνομαι'], 'οἷός τ’ εἰμί + инф.; οἷόν τ’ ἐστί',
   'быть в состоянии, мочь (сделать что-л.); οἷόν τ’ ἐστί — можно, возможно', 'be able (to do sth.); οἷόν τ’ ἐστί — it is possible', 'შეძლება, ძალა შესწევს; οἷόν τ’ ἐστί — შესაძლებელია'),
 'kata_dynamin': ('seq', 0, ['F:κατα', 'F:δυναμιν'], 'κατὰ δύναμιν',
   'по мере сил, насколько возможно', 'as far as one can, to the best of one’s power', 'შეძლებისდაგვარად'),
 'eiper_tis_allos': ('seq', 0, ['F:ειπερ', 'F:τις|τι', 'F:αλλος|αλλο'], 'εἴπερ τις ἄλλος',
   'как никто другой, больше всех', 'if anyone ever did, more than anyone', 'როგორც არავინ სხვა'),
 'ouden_kolyei': ('seq', 0, ['F:ουδεν|μηδεν', 'L:κωλύω'], 'οὐδὲν κωλύει',
   'ничто не мешает, можно', 'nothing prevents, one may well', 'არაფერი უშლის, შეიძლება'),
 'pollou_dei': ('seq', 1, ['F:πολλου', 'F:δει|δειν|εδει|δεησει|δεω|δεομεν'], 'πολλοῦ δεῖ',
   'далеко не, отнюдь нет («многого недостаёт»)', 'far from it, not at all', 'შორს არის, სულაც არა'),
 'di_oligou': ('seq', 0, ['F:δι', 'F:ολιγου'], 'δι’ ὀλίγου',
   'на небольшом расстоянии; вскоре', 'at a short distance; soon', 'ახლოს; მალე'),
 'polemon_poieisthai': ('bag', 3, ['F:πολεμον', 'L:ποιέω|ἐκφέρω|ἄρχω'], 'πόλεμον ποιεῖσθαι (ἐκφέρειν)',
   'вести (начинать) войну', 'wage (begin) war', 'ომის წარმოება (დაწყება)'),
 'machen_poieisthai': ('bag', 3, ['F:μαχην|μαχας', 'L:ποιέω|συνάπτω|συμβάλλω'], 'μάχην ποιεῖσθαι (συνάπτειν)',
   'дать сражение, вступить в бой', 'fight a battle, join battle', 'ბრძოლის გამართვა'),

 # ἔχω: in Plato and Xenophon these marks are placed by hand, from tools/echo_uses.tsv (every form read in its sentence); None = no pattern. LSJ s.v. A.III, B; Smyth 1438, 1441, 599 b, 1963, 2062 a
 'echo_inf': (None, 0, [], 'ἔχω εἰπεῖν (ποιεῖν, λέγειν …)',
   'мочь, быть в состоянии (сделать что-л.): ἔχω с инфинитивом. ἔχεις μοι εἰπεῖν; — можешь ли ты мне сказать? οὐκ ἔχω λέγειν — не могу сказать. Инфинитив может подразумеваться: οὐκ ἔχω — не могу (сказать)',
   'be able, have the means (to do sth.): ἔχω with the infinitive. ἔχεις μοι εἰπεῖν; - can you tell me? οὐκ ἔχω λέγειν - I cannot say. The infinitive may be understood: οὐκ ἔχω - I cannot (say)',
   'შეძლება, ძალა შესწევს (რისიმე გაკეთება): ἔχω ინფინიტივთან. ἔχεις μοι εἰπεῖν; — შეგიძლია მითხრა? οὐκ ἔχω λέγειν — ვერ ვიტყვი. ინფინიტივი შეიძლება იგულისხმებოდეს: οὐκ ἔχω — ვერ (ვიტყვი)'),
 'echo_adv': (None, 0, [], 'ὀρθῶς, οἰκείως, ἀσθενῶς … ἔχειν',
   'быть в каком-л. состоянии: ἔχω с наречием (без дополнения) = «быть» с прилагательным. ἀσθενῶς ἔχειν — быть слабым, ὀρθῶς ἔχει — (это) верно, οἰκείως ἔχειν τινί — быть близким кому-л.; с род. п.: «в отношении чего-л.»',
   'be in a certain state: ἔχω with an adverb (and no object) = “be” with an adjective. ἀσθενῶς ἔχειν - be weak, ὀρθῶς ἔχει - it is right, οἰκείως ἔχειν τινί - be on close terms with sb.; with the genitive: “as regards sth.”',
   'რაიმე მდგომარეობაში ყოფნა: ἔχω ზმნიზედასთან (დამატების გარეშე) = „ყოფნა“ ზედსართავთან. ἀσθενῶς ἔχειν — სისუსტე, სუსტად ყოფნა, ὀρθῶς ἔχει — სწორია, οἰκείως ἔχειν τινί — ვინმესთან სიახლოვე; ნათესაობითთან: „რაიმეს მხრივ“'),
 'echo_houtos': (None, 0, [], 'οὕτως ἔχει, πῶς ἔχει, ἄλλως ἔχει',
   'обстоять, быть таким-то образом: οὕτως ἔχει — дело обстоит так, это так; πῶς ἔχει; — как обстоит дело? ἄλλως ἔχει — дело обстоит иначе; ὡς εἶχεν — как был. О человеке: быть настроенным, чувствовать себя (πῶς ἔχεις;)',
   'be so, stand (of affairs): οὕτως ἔχει - it is so, that is how things stand; πῶς ἔχει; - how is it? ἄλλως ἔχει - it is otherwise; ὡς εἶχεν - just as he was. Of a person: be disposed, feel (πῶς ἔχεις;)',
   'საქმის ვითარება: οὕτως ἔχει — ასეა საქმე, ეს ასეა; πῶς ἔχει; — როგორ არის საქმე? ἄλλως ἔχει — სხვაგვარადაა; ὡς εἶχεν — როგორც იყო. პირზე: განწყობა, თავის გრძნობა (πῶς ἔχεις;)'),
 'echo_ptc': (None, 0, [], 'ἔχω + μετοχή: θαυμάσας ἔχω',
   'описательный перфект: ἔχω с причастием аориста — одна глагольная мысль, «сделал, и так оно остаётся»; ἔχω здесь не значит «иметь». πάλαι θαυμάσας ἔχω — я давно дивлюсь. В аттической прозе редко',
   'a periphrastic perfect: ἔχω with an aorist participle is one verbal idea, “have done and it stays so”; ἔχω does not mean “have, hold” here. πάλαι θαυμάσας ἔχω - I have long wondered. Rare in Attic prose',
   'აღწერითი პერფექტი: ἔχω აორისტის მიმღეობასთან ერთ ზმნურ აზრს ქმნის — „გააკეთა და ასე რჩება“; ἔχω აქ „ქონას“ არ ნიშნავს. πάλαι θαυμάσας ἔχω — დიდი ხანია მიკვირს. ატიკურ პროზაში იშვიათია'),
 'echo_ptc_own': (None, 0, [], 'λαβὼν ἔχω',
   'взял и держит: ἔχω сохраняет своё значение «иметь, держать», а причастие (аориста или перфекта) говорит, как или после чего; дополнение у них общее. καταστρεψάμενος ἔχεις — покорил и теперь владеешь. Это не описательный перфект',
   'has taken and holds: ἔχω keeps its own force “have, hold”, and the participle (aorist or perfect) says how or after what; they share the object. καταστρεψάμενος ἔχεις - you have subdued and now hold. Not a periphrastic perfect',
   'აიღო და უჭირავს: ἔχω ინარჩუნებს საკუთარ მნიშვნელობას „ქონა, ჭერა“, მიმღეობა კი (აორისტის ან პერფექტის) ამბობს, როგორ ან რის შემდეგ; დამატება საერთოა. καταστρεψάμενος ἔχεις — დაიმორჩილე და ახლა ფლობ. ეს აღწერითი პერფექტი არ არის'),
 'echo_ptc_open': (None, 0, [], 'ἔχω + μετοχή (δύο ἑρμηνεῖαι)',
   'ἔχω с причастием, возможны два понимания. 1) ἔχω сохраняет своё значение, причастие говорит, как или после чего: «захватили и держим» (это понимание вероятнее). 2) Описательный перфект, одна глагольная мысль: «захватили». Само предложение не решает',
   'ἔχω with a participle, two readings are possible. 1) ἔχω keeps its own force and the participle says how or after what: “we have seized and hold” (the more likely one). 2) A periphrastic perfect, one verbal idea: “we have seized”. The sentence itself does not decide',
   'ἔχω მიმღეობასთან, შესაძლებელია ორი გაგება. 1) ἔχω ინარჩუნებს საკუთარ მნიშვნელობას, მიმღეობა ამბობს, როგორ ან რის შემდეგ: „ჩავიგდეთ და გვიჭირავს“ (ეს გაგება უფრო სავარაუდოა). 2) აღწერითი პერფექტი, ერთი ზმნური აზრი: „ჩავიგდეთ“. თავად წინადადება არ წყვეტს'),
 # ἐπί + accusative "against": placed by hand from tools/epi_uses.tsv (tools/read_uses.py), in Plato and Xenophon. Smyth 1689.3 d; Middle Liddell s.v. ἐπί
 'epi_hostile': (None, 0, [], 'ἰέναι (ἥκειν, πορεύεσθαι …) ἐπί τινα',
   'идти, выступить против кого-л., напасть на кого-л.: ἐπί с винительным здесь значит «против, на». ἥκειν ἐπὶ τοὺς πολεμίους — выступить против неприятеля, напасть на него. Сам глагол значит только «идти, прийти» (вести, послать, собраться …); враждебный смысл дают ἐπί и контекст. В другом контексте ἐπί с винительным — просто «к, на (куда)»',
   'go, march against sb., attack sb.: ἐπί with the accusative means “against” here. ἥκειν ἐπὶ τοὺς πολεμίους - march against the enemy, attack him. The verb itself means only “go, come” (lead, send, band together …); the hostile sense comes from ἐπί and the context. Elsewhere ἐπί with the accusative is simply “to, towards”',
   'ვინმეს წინააღმდეგ წასვლა, გალაშქრება, თავდასხმა: ἐπί ბრალდებითთან აქ ნიშნავს „წინააღმდეგ“. ἥκειν ἐπὶ τοὺς πολεμίους — მტრის წინააღმდეგ გამოსვლა, მასზე თავდასხმა. თავად ზმნა ნიშნავს მხოლოდ „წასვლას, მოსვლას“ (წაყვანას, გაგზავნას, შეკრებას …); მტრულ აზრს იძლევა ἐπί და კონტექსტი. სხვაგან ἐπί ბრალდებითთან უბრალოდ „-კენ, -ზე“-ა'),
 'echo_q': (None, 0, [], 'οὐκ ἔχω ὅ τι (ὅπως, ποῖ, τί) …',
   'не знать, что (как, куда) …: ἔχω с косвенным вопросом. οὐκ ἔχω ὅ τι εἴπω — не знаю, что сказать; οὐκ ἔχω ὅπως — не вижу, как. Без отрицания: знать, что …',
   'not know what (how, where to) …: ἔχω with a dependent question. οὐκ ἔχω ὅ τι εἴπω - I do not know what to say; οὐκ ἔχω ὅπως - I do not see how. Without a negative: know what …',
   'არ იცოდე, რა (როგორ, საით) …: ἔχω ირიბ კითხვასთან. οὐκ ἔχω ὅ τι εἴπω — არ ვიცი, რა ვთქვა; οὐκ ἔχω ὅπως — ვერ ვხედავ, როგორ. უარყოფის გარეშე: იცოდე, რა …'),
 'echo_echon': (None, 0, [], 'φλυαρεῖς ἔχων, ληρεῖς ἔχων',
   'делать что-л. не переставая: причастие ἔχων при глаголах «болтать вздор, медлить». φλυαρεῖς ἔχων — ты всё болтаешь вздор',
   'keep on doing: the participle ἔχων with verbs of talking nonsense, dawdling. φλυαρεῖς ἔχων - you keep talking nonsense',
   'რისიმე განუწყვეტლივ კეთება: მიმღეობა ἔχων ზმნებთან „სისულელის ლაპარაკი, ყოყმანი“. φλυαρεῖς ἔχων — სულ სისულელეს ლაპარაკობ'),

}

PERS = set(ud.normalize('NFC', x) for x in 'βασιλεύς ἀνήρ ἄνθρωπος στρατηγός σατράπης τύραννος πατήρ μήτηρ ἀδελφός γυνή παῖς ἑταῖρος δεσπότης θεός ἡγεμών ἄρχων πρέσβυς ἐγώ σύ αὐτός ἑαυτοῦ ἐκεῖνος'.split())
MOT = set(ud.normalize('NFC', x) for x in '''ἔρχομαι εἶμι ἄγω ἀνάγω ἀπάγω ἐπανάγω πέμπω ἀποπέμπω ἐκπέμπω πορεύομαι πορεύω ἥκω ἀφικνέομαι ἀπέρχομαι εἰσέρχομαι
 προσέρχομαι ἐξέρχομαι συνέρχομαι παρέρχομαι ἐπανέρχομαι ἀνέρχομαι κατέρχομαι φεύγω καταφεύγω ἀποφεύγω πλέω ἀποπλέω ἐλαύνω ἀπελαύνω
 στέλλω ἀποστέλλω οἴχομαι ἀποχωρέω ἀναχωρέω φοιτάω αὐτομολέω ἀποδιδράσκω κομίζω ἀνέβη ἀναβαίνω καταβαίνω ἀπαίρω πρεσβεύω'''.split())
HOS_EXCL = {'ελθοι ως ημας τα'}
STOPS = set('.;·:!?')
def uses():
    """tools/idiom_uses.tsv: {text: [(section, [word], old mark or -, new mark or -)]}: where a pattern finds the words but not the sense, and where words without a pattern have it; two readers apart"""
    out = {}
    for l in open(os.path.join(here, 'idiom_uses.tsv'), encoding='utf8'):
        if l.startswith('#') or not l.strip(): continue
        r = l.rstrip('\n').split('\t'); assert len(r) == 6 and all(x == '-' or x in ID for x in r[3:5]) and r[3] != r[4], l
        out.setdefault(r[0], []).append((r[1], r[2].split(' '), r[3], r[4]))
    return out
def settle(t, d, out, rows):
    """the marks of a text after tools/idiom_uses.tsv; a line whose words or mark are not there stops the program"""
    sec = {f'{p[0]}.{x[0]}': x[2] for p in d['pages'] for x in p[1]}
    for s, words, old, new in rows:
        if s not in sec: raise SystemExit(f'idiom_uses.tsv: {t} {s}: no such section')
        at = []
        for w in words:
            w, _, z = w.partition('@'); a, b = sec[z or s]; F = [x[0] for x in d['W'][a - 1:b]]; f, _, n = w.partition('#'); h = [i for i, x in enumerate(F) if x == f]
            if len(h) < int(n or 1) or (not n and len(h) > 1): raise SystemExit(f'idiom_uses.tsv: {t} {s} {w}: not one word')
            at.append(a - 1 + h[int(n or 1) - 1])
        hit = [m for m in out if m[1] == old and set(at) & set(m[0])]
        if old != '-' and len(hit) != 1: raise SystemExit(f'idiom_uses.tsv: {t} {s} {words}: the mark {old} is not there')
        out = [m for m in out if m not in hit] + ([[hit[0][0] if hit else at, new]] if new != '-' else [])
    return out
USES_I = uses()
def acute(s):
    return ud.normalize('NFC', ud.normalize('NFD', s).replace('\u0300', '\u0301')).lower()

def norm(s):
    s = ''.join(c for c in ud.normalize('NFD', s) if not ud.combining(c)).lower()
    return re.sub(r"[’'ʼ᾽ʹ]", '', s)

def compile_el(e):
    if e == 'S':
        return ('S', None, False)
    if e == 'P':
        return ('P', None, False)
    if e == 'Q':
        return ('Q', None, False)
    k, v = e[:1], e[2:]
    if k == 'A':
        return ('A', set(acute(x) for x in v.split('|')), False)
    if k == 'L':
        return ('L', set(ud.normalize('NFC', x) for x in v.split('|')), False)
    v = ''.join(c for c in ud.normalize('NFD', v) if not ud.combining(c))
    return ('F', re.compile('(?:' + v + ')$'), False)

PAT = {k: (m, n, [compile_el(e) for e in els]) for k, (m, n, els, *_) in ID.items() if m}

def ok(el, tok):
    k, v, _ = el
    if k == 'L': return tok['lem'] in v
    if k == 'F': return bool(v.match(tok['f']))
    if k == 'A': return tok['a'] in v
    if k == 'P': return tok['pacc']
    if k == 'Q': return tok['ptc']
    return tok['sup']

def find(toks):
    """toks: list of dict(f, lem, sup, end) for one sentence; returns [(ids, key)]"""
    res = []
    n = len(toks)
    for key, (mode, gap, els) in PAT.items():
        if mode == 'seq':
            for i in range(n):
                if not ok(els[0], toks[i]): continue
                chain, j = [i], i
                for el in els[1:]:
                    nxt = next((x for x in range(j + 1, min(n, j + 2 + gap)) if ok(el, toks[x])), None)
                    if nxt is None: break
                    chain.append(nxt); j = nxt
                else:
                    res.append((chain, key))
        else:
            for i in range(n):
                if not ok(els[0], toks[i]): continue
                lo, hi = max(0, i - gap), min(n, i + gap + 1)
                chain, used = [i], {i}
                for el in els[1:]:
                    c = [x for x in range(lo, hi) if x not in used and ok(el, toks[x])]
                    if not c: break
                    x = min(c, key=lambda x: abs(x - i)); chain.append(x); used.add(x)
                else:
                    if max(chain) - min(chain) <= gap: res.append((sorted(chain), key))
    return res

ECHO = echo_uses.lines(); READ = [(u, u.lines()) for u in read_uses.USES]
total = {}
for f in sorted(glob.glob(os.path.join(DATA, '*.json'))):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    if not isinstance(d, dict) or 'W' not in d or 'pages' not in d: continue
    W, L, P = d['W'], d['L'], d['P']
    # sentence ends: look at the character after each token in its section text
    end = [False] * len(W); cut = set()     # cut = words Burnet deletes, [ ]: a fixed expression is read without them (Phd. 66a εἴπερ τις [καὶ] ἄλλος; Chrm. 175e πάνυ μὲν [οὖν] οὐκ is none)
    for pg in d['pages']:
        for sec in pg[1]:
            txt, rng = sec[1], sec[2]
            pos = 0
            for t in range(rng[0] - 1, rng[1]):
                if t >= len(W): break
                k = txt.find(W[t][0], pos)
                if k < 0: continue
                pos = k + len(W[t][0])
                if txt.count('[', 0, k) > txt.count(']', 0, k): cut.add(t)
                tail = txt[pos:pos + 3].lstrip(' ’')
                if tail[:1] in STOPS: end[t] = True
            if rng[1] - 1 < len(W): end[rng[1] - 1] = True
    toks = [{'f': norm(w[0]), 'a': acute(w[0]), 'lem': ud.normalize('NFC', L[w[1]][0]), 'sup': '(superlative)' in P[w[2]][0], 'i': i,
             'ptc': 'participle, nominative' in P[w[2]][0] and 'aorist' not in P[w[2]][0] and ud.normalize('NFC', L[w[1]][0]) != 'οἴχομαι',
             'pacc': 'accusative' in P[w[2]][0] and (L[w[1]][0][:1].isupper() or ud.normalize('NFC', L[w[1]][0]) in PERS)} for i, w in enumerate(W)]
    out, s = [], 0
    for i in range(len(W)):
        if end[i] or i == len(W) - 1:
            sent = [x for x in toks[s:i + 1] if x['i'] not in cut]
            for chain, key in find(sent):
                if key == 'hos_acc':
                    c0 = chain[0]
                    if not any(t['lem'] in MOT for t in sent[max(0, c0 - 5):c0 + 6]):
                        continue
                    ctx = ' '.join(t['f'] for t in sent[max(0, c0 - 1):c0 + 3])
                    if ctx in HOS_EXCL:  # ὡς + participle, not "to"
                        continue
                if key == 'hos_sup' and sent[chain[-1]]['f'].startswith('πρωτ'): continue   # ὅτι πρῶτον = "that first", ὡς πρώτους = "since … first"
                if key == 'allo_ti_e':   # οὐκ ἄλλο τι ἢ / δι’ ἄλλο τι ἢ = 'nothing (no reason) other than'; ᾖ is a verb
                    c0 = chain[0]
                    if c0 and sent[c0 - 1]['f'] in ('ουκ', 'ουχ', 'ου', 'μη', 'δι', 'δια', 'ουδεν', 'μηδεν'): continue
                    if sent[chain[-1]]['a'] not in ('ἤ', 'ἢ'): continue
                out.append([[sent[c]['i'] for c in chain], key])
            s = i + 1
    t = os.path.basename(f)[:-5]
    if t in echo_uses.TEXTS: out = [m for m in out if m[1] not in echo_uses.OLD | read_uses.IDS] + echo_uses.marks(t, d, ECHO) + [m for u, rows in READ for m in read_uses.marks(u, t, d, rows)]
    out = settle(t, d, out, USES_I.get(t, []))
    # drop matches fully contained in a longer one of another idiom
    out.sort(key=lambda x: -len(x[0]))
    keep = []
    for m in out:
        if any(set(m[0]) <= set(k[0]) and m[1] != k[1] for k in keep): continue
        keep.append(m)
    keep.sort(key=lambda x: x[0][0])
    d['I'] = keep
    for m in keep: total[m[1]] = total.get(m[1], 0) + 1
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.basename(f), len(keep))

json.dump({k: list(v[3:]) for k, v in ID.items()}, open(os.path.join(DATA, 'idioms.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
for k in ID: print(k, total.get(k, 0))
