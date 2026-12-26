#!/usr/bin/env python3
"""Steps of the vase-painting reading of Plato's Phaedrus (vase/phaedrus.html, js/vase-phaedrus.js).

usage: python3 tools/vase/phaedrus_steps.py [--check | -v]     writes data/vase/phaedrus.json | compares it | lists the steps

TURNS: speaker and number of words of each of the 373 speeches, by the speaker labels of Burnet's text (Perseus tlg0059.tlg012.perseus-grc2; its
letters are the same as ours, except that Perseus has lost φθονερὸν δὴ ἀνάγκη εἶναι at 239a). The speakers are compared here with the names in the
Russian, the English and the Georgian translation, speech by speech.
CUT divides the long speeches: first Greek words | first words in Russian | in English | in Georgian of every part after the first one. The cuts were
proposed by a word alignment of the translations with the Greek and then read one by one.
A step = a question with its answer; a speech of 23 words or more by Phaedrus begins its own step. PIC: speech or speech.part -> picture beside it,
until the next entry. Greek and translations are cut out of data/phaedrus.json, nothing is typed here.
Step in the file: [picture, state of it, Stephanus, [[speaker, Greek, ru2, en, ka], ...]]; a word ending in + is joined to the next one.
"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '')
d = json.load(open(R + 'data/phaedrus.json', encoding='utf8')); W = d['W']
TURNS = """S7 F42 S12 F12 S14 F6 S20 F2 S2 F50 S57 F39 S138 F23 S5 F39 S49 F18 S13 F37 S7 F6 S2 F14 S2 F17 S2 F18 S21 F16 S220 F4 S115 F37 S88 F1122 S48 F5 S7 F27 S120 F37 S27 F8 S85 F58 S105 F44
S25 F100 S14 F15 S3 F46 S14 F4 S16 F2 S4 F2 S16 F8 S463 F12 S30 F2 S986 F30 S86 F33 S56 F10 S111 F4 S12 F2 S10 F6 S10 F3 S182 F10 S82 F5 S35 F26 S8 F3 S21 F10 S4374 F69 S29 F35 S53 F6
S12 F1 S51 F2 S31 F2 S11 F3 S44 F2 S15 F16 S13 F2 S17 F2 S43 F45 S86 F11 S165 F3 S18 F1 S23 F47 S24 F2 S4 F1 S29 F6 S42 F5 S15 F1 S48 F4 S58 F5 S49 F15 S25 F1 S52 F29 S21 F20 S20 F2 S6
F1 S18 F2 S16 F1 S26 F2 S48 F5 S13 F3 S15 F3 S19 F3 S20 F1 S17 F3 S30 F3 S20 F1 S22 F14 S61 F7 S9 F33 S12 F1 S20 F9 S13 F2 S17 F3 S9 F1 S11 F5 S30 F11 S21 F2 S12 F30 S21 F6 S55 F10 S5
F41 S43 F12 S54 F12 S38 F3 S27 F5 S47 F6 S47 F4 S17 F3 S21 F1 S19 F2 S75 F6 S15 F5 S28 F2 S49 F9 S114 F2 S103 F29 S32 F16 S23 F1 S25 F4 S116 F4 S14 F3 S23 F9 S70 F13 S12 F6 S19 F10 S19
F2 S66 F19 S19 F21 S44 F25 S76 F2 S26 F3 S137 F45 S56 F3 S12 F2 S64 F3 S9 F2 S48 F6 S14 F18 S16 F1 S88 F3 S49 F2 S16 F1 S39 F3 S11 F2 S38 F7 S53 F2 S20 F2 S229 F11 S50 F11 S12 F2 S11 F5
S119 F32 S26 F3 S97 F2 S29 F2 S185 F11 S14 F2 S11 F2 S19 F1 S11 F3 S26 F7 S257 F11 S62 F12 S46 F1 S107 F5 S19 F6 S22 F16 S69 F15 S20 F2 S23 F5 S66 F20 S64 F6 S10 F2 S39 F8 S91 F8 S32 F2
S71 F3 S146 F10 S102 F6 S30 F5 S31 F2 S5 F15 S2 F12 S12 F3 S89 F10 S5 F2 S57 F9 S1"""
PIC = """0 -|9.1 lys:0|10 poor|10.1 megara|11 -|12 copy:0|12.1 copy:1|12.2 copy:2|12.3 copy:0|13 -|16 cloak|16.1 -|25 boreas:0|28 altar|30 boreas:1|30.1 monsters:0|30.2 monsters:1|30.3 delphi:0|30.4 typhon|30.5 -
32 place:0|32.1 place:1|32.2 place:2|32.3 place:3|33 -|34 town|34.1 bait|34.2 -
35 lys:1|35.1 repent|35.2 account:0|35.3 account:1|35.4 newlove|35.6 sick|35.7 choice|35.8 gossip:0|35.9 friends:0|35.10 gossip:1|35.11 gossip:2|35.12 quarrel|35.13 isolate|35.15 friends:0|35.16 body|35.17 friends:0|35.18 praise:0|35.19 praise:1|35.20 friends:1|35.21 kin|35.22 needy:0|35.23 needy:1|35.24 needy:2|35.25 age|35.27 blame|35.28 all|35.30 lys:2
36 -|40 lathe|40.2 twice|41 -|42 sages|44.1 vessel|45 -|45.1 gold:0|46.1 -|46.2 arrange|47 gold:1|48 -|49 grip|49.1 -|53 oath|54 -
62 muses|62.1 boy:0|62.2 boy:1|62.3 define|62.6 two:0|62.7 two:1|62.8 two:2|62.9 hybris:0|62.10 hybris:1|62.11 hybris:0|62.12 hybris:2|64 nymph|66 -|66.1 boy:2|66.2 weak|66.5 jealous|66.8 soft:0|66.9 soft:1|66.10 boy:2|66.11 bereft:0|66.12 bereft:1|66.13 bereft:2|66.14 flatter|66.15 oldyoung:0|66.16 oldyoung:1|66.18 oldyoung:2|66.20 debt:0|66.22 debt:1|66.23 ostrakon|66.24 bereft:1|66.25 wolf|66.26 -
68 -|68.1 nymph|68.2 -|69 noon|70 -|72 daimon:0|72.1 daimon:1|74 -|78 eros:0|80.2 eros:1|80.3 helen:0|80.5 helen:1|82 sailors|84 wash|86 -
90 stesi|90.1 mania|90.3 delphi:1|90.4 sibyl|90.5 names:0|90.7 birds:0|90.8 birds:1|90.9 purify:0|90.10 purify:1|90.11 muse:0|90.12 muse:1|90.13 eros:2|90.16 moves:0|90.17 moves:1|90.18 arche:0|90.20 arche:1|90.21 immort:0|90.22 immort:1|90.23 immort:0|90.24 chariot:0|90.25 chariot:1|90.26 fall:0|90.27 fall:0|90.28 fall:1|90.29 wing:0|90.30 wing:1|90.31 wing:2|90.32 zeus:0|90.33 zeus:1|90.34 zeus:2|90.35 steep:0|90.36 steep:1|90.37 rim:0|90.39 plain:0|90.41 plain:1|90.42 manger|90.43 rim:1|90.44 rim:2|90.45 crush|90.46 meadow|90.47 law:0|90.48 law:1|90.49 lives:0|90.50 lives:1|90.51 years|90.52 judge|90.53 lots|90.54 recall:0|90.55 recall:1|90.56 crazy:0|90.57 crazy:1|90.58 bird:0|90.59 bird:1|90.60 recall:1|90.61 few:0|90.62 few:1|90.63 dim|90.64 radiant:0|90.65 radiant:1|90.66 sight:0|90.67 sight:1|90.68 beast|90.69 shudder|90.70 feather:0|90.71 feather:1|90.72 feather:2|90.73 flow:0|90.74 flow:1|90.75 nosleep|90.76 flow:2|90.77 slave:0|90.78 slave:1|90.79 pteros|90.81 follow:1|90.82 image|90.84 follow:0|90.86 pour|90.87 follow:2|90.88 follow:3|90.90 court:2|90.91 horses:0|90.93 horses:1|90.94 horses:2|90.95 pull:0|90.98 pull:1|90.99 pull:2|90.100 pull:3|90.101 pull:0|90.102 pull:2|90.103 tame|90.104 court:0|90.105 court:1|90.106 court:2|90.107 ganymede|90.108 echo|90.109 mirror|90.112 ask:0|90.113 ask:1|90.114 olympic:0|90.115 olympic:1|90.116 honor:0|90.118 honor:1|90.119 depart|90.121 gift|90.122 palin:0|90.123 palin:1|90.124 brothers
91 -|91.1 polit:0|94 bend|94.1 polit:1|96 decree:0|100 decree:1|104 decree:2|106 -|114 cicada:0|114.1 cicada:1|114.2 cicada:2|116 cicada:3|116.2 cicada:4|116.4 -|118 truth|121 crowd|124 -|126 ass:0|128 ass:1|130 -|132 ass:2|134 rhet:0|136 rhet:1|138 -|140 psych|141 trial:0|142 nestor|144 trial:0|148 trial:1|152 zeno|156 steps|168 hunt|170 read:0|172 pan|172.1 -|174 read:0|175 lys:1|176 -|178 clear:0|182 clear:1|188 truth|190 clear:1|192 read:1|194 -|196 pan|196.1 read:1|199 lys:1|200 swim|202 animal:0|204 animal:1|206 midas:0|208.1 midas:1|210 -
212 contra|214 mania|216 fourth:0|218 fourth:0|218.1 fourth:1|220 -|224 collect:0|224.1 collect:1|226 divide:0|226.1 divide:1|226.2 divide:2|228 tracks:0|228.1 tracks:1|228.2 kings|230 books:0|234 books:1|236.1 sizes|236.2 measure|240 polus|242 thras:0|242.1 thras:1|244 -|248 -|250 doctor:0|250.1 doctor:2|252 doctor:1|254 tragic:0|255 tragic:1|256 harmony:0|256.1 harmony:1|258 tragic:1|260 sage:0|260.2 sage:1|261 books:1|262 three|264 anax:0|266.1 anax:1|268 pair:0|272 pair:1|276 pair:1|276.1 parts:0|276.2 parts:1|278 blind|280 pair:0|282 parts:0|284 parts:1|286 fit:0|288 -|292 psych|292.1 fit:1|292.2 recog:0|292.4 recog:1|292.5 -|294 roads:0|296 -|298 wolf2|300 roads:0|300.1 trial:2|302 -|304 coward:0|304.1 coward:1|304.2 coward:2|306 -|308 tisias:0|308.2 roads:1|308.3 tisias:1|308.4 roads:1|310 -
320 theuth:0|320.1 theuth:1|320.2 theuth:2|320.5 theuth:4|320.6 theuth:3|320.7 seeming|322 oak|324 -|326 paint:0|326.1 paint:1|326.2 rolls:0|326.3 rolls:1|328 insoul:0|332 adonis:0|332.1 adonis:1|334 ink|338 garden:0|338.1 garden:1|340 sow:0|340.1 sow:1|342 -|346 define|346.1 variety|348 -|352 rolls:0|352.1 insoul:1|352.3 -|354 message|356 sophos:0|358 sophos:1|360 -|362 iso:0|366 iso:0|366.1 iso:1|368 -|370 prayer:0|370.1 prayer:1|372 -"""
CUT = {
9: """γέγραφε γὰρ|Лисий ведь|For Lysias|რადგან სიტყვა,""",
10: """ἔγωγ’ οὖν|Я, во|I am|ასე რომ,""",
12: """τῷ δὲ|Но ему|Yet even|მისთვის კი
ἐπορεύετο δ’|А шёл|And he|გალავნის გარეთ
δεομένου δὲ|Когда же|But when|მაგრამ როცა""",
16: """εἰ δὲ|А если|And if|თუ ეს""",
30: """ἐγὼ δέ|Я же,|But I,|მე კი,
καὶ ἐπιρρεῖ|и нахлынет|and multitudes|და შემოედინება
ἐμοὶ δὲ|У меня|But I|მე კი
ὅθεν δὴ|Поэтому, распрощавшись|And so|ამიტომაც ამ
ἀτάρ ὦ|Но, друг|But, my|მაგრამ, მეგობარო,""",
32: """ἥ τε αὖ|А под|then, too,|თანაც ჭადრის
εἰ δ’|А если|Then again,|ან, თუ
πάντων δὲ|Но изящнее|But the|ყველაზე მოხდენილი""",
34: """ὥσπερ γὰρ|Ведь как|For as|როგორც მშიერ
νῦν δ’|А сейчас,|So now|ახლა კი,""",
35: """ὡς ἐκείνοις|Ведь тех|For lovers|რადგან იმათ
ἔτι δὲ|Кроме того,|And besides,|გარდა ამისა,
τοῖς δὲ|невлюблённым же|but non-lovers|არშეყვარებულებს კი
ἔτι δὲ|Далее, если|And besides,|გარდა ამისა,
καίτοι πῶς|И разве|And how|მაშ, როგორ
καὶ γὰρ|Ведь они|For they|თავად აღიარებენ,
καὶ μὲν|И вот|And if|და, აგრეთვე,
εἰ τοίνυν|Если же|Now if|თუ კი დამკვიდრებული
τοὺς δὲ|невлюблённые же,|but the|არშეყვარებულები კი,
ἔτι δὲ|Кроме того,|Moreover, many|გარდა ამისა,
τοὺς δὲ|невлюблённых же|but no|არშეყვარებულებს კი
καὶ μὲν|И вот|And then,|და, აგრეთვე,
πολλὰ γὰρ|ведь огорчает|for they|ბევრი რამ
τῶν δὲ|а силы|and they are|ხოლო ვისაც
ὅσοι δὲ|А те,|But those|ხოლო ვინც
καὶ μὲν|И вот|And then,|და, აგრეთვე,
τοῖς δὲ|а у невлюблённых,|But in|არშეყვარებულებისთვის კი,
καὶ μὲν|И вот|And then,|და, აგრეთვე,
τοιαῦτα γὰρ|Ведь вот|For such|რადგან სიყვარული
ἐὰν δέ|Если же|But if|თუ კი
εἰ δ’|Если же|But if|თუ კი
ἔτι δὲ|Далее, если|Besides, if|გარდა ამისა,
καὶ μὲν|И вот|And then,|და, აგრეთვე,
ἀλλ’ ἴσως|Но, может|Perhaps, however,|მაგრამ იქნებ
οὐ δὲ ὅσοι|и не тем, кто насладится|and not to those who will|და არა მათ,
οὐ δὲ τοῖς|и не тем, кто увлечён|and not to those who will|და არა მათ, ვინც ცოტა
σὺ οὖν|Итак, ты|Do you,|ამიტომ შენ
ἴσως ἂν|Может быть,|Perhaps you|იქნებ მკითხო,
οὔ τε|Ведь и|for the|რადგან არც
ἐγὼ μὲν|Я считаю,|Now I|მე, ჩემი""",
40: """εἰ γὰρ|Если надо,|For if|თუ საჭიროა,
καὶ οὖν|И вот|It seemed|და, მართლაც,
καὶ ἐφαίνετο|и мне|and he|და მეჩვენებოდა,""",
44: """πλῆρές πως|Грудь моя,|Why, my|მკერდი რაღაცნაირად
λείπεται δὴ|остаётся, думаю,|so the|მაშ, მგონი,""",
45: """τῶν ἐν|ты обещал|only do|დამპირდი, რომ""",
46: """αὐτίκα περὶ|Вот сразу|For example,|მაგალითად, იმაზე,
ἀλλ’ οἶμαι|Нет, думаю,|could omit|არა, მგონი,""",
49: """ἀλλὰ διανοήθητι|а подумай,|Just make|არამედ გაითვალისწინე,""",
53: """ἦ μήν|— что,|I take|— ჭეშმარიტად,""",
62: """ἦν οὕτω|Жил-был мальчик,|Now there|იყო ერთი
καί ποτε|И как-то,|and once|და ერთხელ,
τοὺς δὲ|А большинство|but most|უმრავლესობას კი
ἐγὼ οὖν|Так пусть|Now you|მაშ, მე
ὅτι μὲν|Итак, что|Now everyone|რომ სიყვარული
δεῖ αὖ|Нужно, в|We must|კვლავ უნდა
τούτω δὲ|Эти два|These two|ეს ორი
δόξης μὲν|Когда мнение|Now when|როცა შეხედულება
ὕβρις δὲ|А у|Now excess|კადნიერებას კი
περὶ μὲν|Ведь в|For example,|რადგან საჭმელთან
καὶ τἆλλα|ясно и|The reason|და სხვა სახელებიც,
ἡ γὰρ|вожделение, которое,|so I|რადგან სურვილი,""",
66: """εἶεν ὦ|Впрочем, об|Well then,|— ჰოდა,
τῷ δὴ|Тот, кем|He who|ვისაც სურვილი
οὔ τε|Поэтому ни|So the|ამიტომ მიჯნური
τοσούτων κακῶν|Столько бед,|Such mental|როცა ამდენი
φθονερὸν δὴ|Ревнивым, конечно,|And he|მაშ, აუცილებლად
τοῦτο δὲ|А это|This is|ეს კი
τὰ μὲν|Итак, в|In respect|ასე რომ,
ὀφθήσεται δὴ|Окажется, что|He will|დავინახავთ, რომ
τὸ γὰρ|при таком|A person|ასეთი სხეულის
τοῦτο μὲν|Это, как|This may|ეს, როგორც
σαφὲς δὴ|Вот что|Now it|ეს კი
ἀλλὰ μὴν|Но и|But he|მაგრამ, აგრეთვე,
ἔτι τοίνυν|Кроме того,|Moreover the|გარდა ამისა,
ἔστι μὲν|Есть, конечно,|Now there|არის, რა
παιδικοῖς δὲ|а для|but a|სატრფოსთვის კი
καὶ μὴν|Кроме того,|Now compulsion|ხოლო იძულება,
νεωτέρῳ γὰρ|Ведь старший,|For he|უფროსი, უმცროსთან
τῷ δὲ|а возлюбленному|But what|სატრფოს კი
μὴ ὅτι|не то|to say|რომ არაფერი
καὶ ἐρῶν|И пока|And while|და შეყვარებული
τότε δὴ|Когда же|But now|ხოლო მაშინ,
ὁ δὲ|а другой|but the|ეს კი
φυγὰς δὴ|Вот он|He runs|ამის გამო
εἰ δὲ|иначе неизбежно|for otherwise|თორემ აუცილებელი
ταῦτά τε|Так вот,|These things,|ამიტომ, ყმაწვილო,
τοῦτ’ ἐκεῖνο|Вот оно,|There it|სწორედ ესაა,""",
68: """ἆρ’ οἶσθ’|Знаешь ли|But if|თუ მეორის
καὶ τί|И к|Why make|და რა""",
70: """τῶν δὲ|а прочих|but you|დანარჩენებს კი""",
72: """εἰμὶ δὴ|Так вот,|Now I|მე მისანი
ὡς δή|Ведь, друг|How prophetic|რადგან, მეგობარო,""",
80: """εἰ δ’|Если же|If Love|თუ ეროსი
ταύτῃ τε|так вот,|So then|ამით შესცოდეს
ἐμοὶ μὲν|Итак, мне,|Now I,|მე კი,
τῶν γὰρ|Ведь, лишившись|For when|რადგან თვალისჩინი
ἐγὼ οὖν|Я же|Now I|მე კი""",
82: """λεγόντων ὡς|как мы|had happened|როცა ვამბობდით,""",
90: """λεκτέος δὲ|Сказать же|And I|ასე კი
εἰ μὲν|Ведь если|For if|ვინაიდან, სიშლეგე
ἥ τε|Ведь и|For the|რადგან დელფოში
καὶ ἐὰν|и если|and if|და თუ
τόδε μὴν|Но вот|And it|ეს კი,
ἀλλ’ ὡς|Нет, считая,|No, they|არამედ, რაკი
ἐπεὶ καὶ|Так ведь|So also,|ასევე გონიერთა
ὅσῳ δὴ|И вот,|that in|და რამდენადაც
ἀλλὰ μὴν|Но и|Moreover, when|და ასევე
ὅθεν δὴ|и вот,|and so,|საიდანაც, განწმენდანი
τρίτη δὲ|Третья же|And a|მესამე კი
ὃς δ’|А кто|But he|ხოლო ვინც
τοσαῦτα μέν|Вот столько,|All these|აი, რამდენი
ἀλλὰ τόδε|но пусть|Let him|არამედ მან,
ἡμῖν δὲ|Нам же,|We, on|ჩვენ კი,
δεῖ οὖν|Итак, прежде|First, then,|ამრიგად, ჯერ
μόνον δὴ|Лишь то,|Only that|მხოლოდ ის,
ἐξ ἀρχῆς|Начало же|But the|საწყისი კი
ἀρχῆς γὰρ δὴ|Ведь если|for if the beginning were destroyed,|რადგან, თუ
τοῦτο δὲ|А оно|And this|ეს კი
ἀθανάτου δὲ|А раз|But since|ხოლო რაკი
εἰ δ’|если же|but if|ხოლო თუ
περὶ μὲν|О её|Concerning the|მის უკვდავებაზე,
ἐοικέτω δὴ|Пусть же|We will|დაემსგავსოს იგი
καὶ πρῶτον|И прежде|Now the|და, პირველ
πῇ δὴ|Так вот,|Now we|ახლა კი
τελέα μὲν|Совершенная и|now when|სრულყოფილი და
ἀθάνατον δὲ|бессмертным же|It is|უკვდავი კი
ἀλλὰ ταῦτα|Но это|Let that,|მაგრამ ეს,
πέφυκεν ἡ|Сила крыла|The natural|ფრთის ძალა
τούτοις δὴ|этим-то и|by these|სწორედ ამით
ὁ μὲν|И вот|Now the|ცაში დიდი
μένει γὰρ|Ведь Гестия|Hestia alone|რადგან ჰესტია
πολλαὶ μὲν|И вот,|There are|ცის შიგნით
ὅταν δὲ|Когда же|But when|ხოლო როცა
βρίθει γὰρ|ведь конь,|for the|რადგან სიავის
αἱ μὲν|Ведь те,|For those|რადგან ისინი,
τὸν δὲ|Наднебесное же|But the|ცისმიღმიერი ადგილი
ἔχει δὲ|А обстоит|It is,|ის კი
ἅτ’ οὖν|И вот,|Now the|ვინაიდან ღმერთის
ἐν δὲ|Во время|In the|ამ შემოვლისას
καὶ τἆλλα|и, так|and in|და სხვა
καὶ οὗτος|И такова|Such is|და ესაა
ἡ δὲ|другая то|and another|მეორე ხან
θόρυβος οὖν|И вот|So there|ამრიგად, ხდება
οὗ δ’|А причина|But the|ხოლო ის,
θεσμός τε|И закон|And this|ადრასტეიას წესი
ὅταν δὲ|когда же,|but when,|ხოლო როცა
ἀλλὰ τὴν|но той,|but the|არამედ ის,
ἕκτῃ ποιητικὸς|шестой подойдёт|to the sixth,|მეექვსეს პოეტი
εἰς μὲν|ведь туда|For each|რადგან იქ,
αἱ δὲ|А прочие,|but the|დანარჩენები კი,
τῷ δὲ|А на|But in|ათასე წელს
οὐ γὰρ|Ведь та|For the|რადგან სული,
τοῦτο δ’|а это|and this|ეს კი
διὸ δὴ|Поэтому-то по|And therefore|ამიტომ სამართლიანად
τοῖς δὲ|Человек же,|Now a|ასეთ მოსაგონრებს
ἔστι δὴ|Вот к|All my|აი, აქამდე
αἰτίαν ἔχει|что он|My discourse|რომ შლეგურ
καθάπερ γὰρ|Ведь, как|For, as|რადგან, როგორც
ἀναμιμνῄσκεσθαι δὲ|а припоминать|but it|აქაურიდან კი
ὀλίγαι δὴ|И вот|Few then|ცოტაღა რჩება
δικαιοσύνης μὲν|У справедливости,|Now in|სამართლიანობისა და
κάλλος δὲ|красоту же|But at|მშვენიერება კი
ἣν ὠργιάζομεν|которое мы|which we|რომელსაც ვდღესასწაულობდით,
ταῦτα μὲν|о красоте|But beauty,|მშვენიერების შესახებ
ὄψις γὰρ|Ведь зрение|for sight|რადგან მხედველობა
ὁ μὲν|И вот|Now he|ის, ვინც
ὁ δὲ|а недавно|But he|ის კი,
ἰδόντα δ’|А когда|And as|ხოლო როცა
ἃ πάλαι|и что,|which were|რაც დიდი
ζεῖ οὖν|И вот|Now in|მაშ, ამ
ὅταν μὲν|И вот,|Then when|როცა ის ყმაწვილის
ὅταν δὲ|а когда|but when|ხოლო როცა
ἐκ δὲ|От смешения|So, because|ორივეს შერევისგან
ἰδοῦσα δὲ|а увидев|And when|ხოლო როცა
ὅθεν δὴ|Поэтому по|Therefore the|ამიტომ თავისი
πρὸς γὰρ|ведь, помимо|for it not|რადგან, გარდა
λέγουσι δὲ|Говорят, я|But some|ზოგიერთი ჰომეროსიდი,
τούτοις δὴ|Этому можно|You may|ამათ შეიძლება
τῶν μὲν|И вот|Now he|ზევსის თანმხლებთაგან
καὶ οὕτω|И так,|And so|და ასე,
τόν τε|Так вот,|Now each|ამრიგად, მშვენიერთა
οἱ μὲν|И вот|The followers|ზევსის მიმდევრები
ἐὰν οὖν|И если|If they|და თუ
καὶ τούτων|и, считая|Now they|და, რაკი
ὅσοι δ’|А те,|And those|ისინი კი,
οἱ δὲ|А спутники|and likewise|აპოლონისა და
ὅση ἑκάστῳ|не пользуясь|so far|რამდენადაც თითოეულს
προθυμία μὲν|Так вот,|Thus the|ამრიგად, ჭეშმარიტად
καθάπερ ἐν|Как в|In the|როგორც ამ
τῶν δὲ|Из коней|Let us|ცხენებიდან კი,
ὁ μὲν|Так вот,|The horse|ამრიგად, მათგან
ὁ δ’|а другой|The other,|მეორე კი,
ὅταν δ’|И вот,|Now when|ამრიგად, როცა
ὁ δὲ|а другой|but the|მეორე კი
τὼ δὲ|Те двое|And they|ისინი კი
καὶ πρὸς|И вот|And they|და აი,
ἰδοῦσα δὲ|увидев же,|and when|ხოლო როცა
ἀπελθόντε δὲ|Отойдя подальше,|And as|უფრო შორს
καὶ πάλιν|и, снова|and again,|და კვლავ,
ὁ δ’|а возничий,|The effect|მეეტლე კი,
ὅταν δὲ|Когда же|Now when|ხოლო როცა
ἅτε οὖν|И вот,|Now the|რაკი, ამრიგად,
καὶ διὰ|и поэтому|and may|და ამის
προσεμένου δὲ|Когда же|And when|ხოლო როცა
ὅταν δὲ|Когда же|And as|ხოლო როცა
καὶ οἷον|и как|and just|და როგორც
ἐρᾷ μὲν|И вот|So he|ამრიგად, მას
καὶ ὅταν|И когда|And in|და როცა
ἐπιθυμεῖ δὲ|Он желает,|Like the|სურს კი,
ἐν οὖν|И вот,|Now as|ერთად წოლისას
ὁ δὲ|а конь|and the|სატრფოს ცხენს
ἐὰν μὲν|И вот,|If now|ამრიგად, თუ
τελευτήσαντες δὲ|а умерев,|and when|ხოლო როცა
ἐὰν δὲ|Если же|If however|ხოლო თუ
καὶ διαπραξαμένω|и, совершив,|and when|და რაკი
φίλω μὲν|Так вот,|So these|ამრიგად, ესენიც
ἐν δὲ|А при|And at|აღსასრულისას კი
εἰς γὰρ|ведь тем,|for it|რადგან სიბნელესა
ταῦτα τοσαῦτα|Вот какие|These blessings,|ამდენს, ყმაწვილო,
αὕτη σοι|Вот тебе,|There, dear|აჰა, შენთვის,
ἀλλὰ τῶν|Но, прощая|Pardon, I|მაშ, წინანდელისთვის
ἐν τῷ|А если|And if|ხოლო თუ""",
91: """καὶ γάρ|Ведь недавно,|Indeed, lately|ვინაიდან, საოცარო,""",
94: """καὶ πρὸς|и, помимо|and besides|და მოსახვევის""",
113: """οὐ γάρ|Ведь не|Certainly not|რა თქმა""",
114: """εἰ οὖν|И вот,|Now if|მაშ, თუ
ἐὰν δὲ|если же|perhaps they|ხოლო თუ""",
116: """ἐξ ὧν|от них|From them|მათგან შემდეგ
Τερψιχόρᾳ μὲν|Так вот,|They tell|ტერფსიქორეს აუწყებენ
τῇ δὲ πρεσβυτάτῃ|а старейшей,|and to|ხოლო უხუცეს
πολλῶν δὴ|Так вот,|So for|ამრიგად, მრავალი""",
134: """ἐγὼ γὰρ|Ведь я|I do|მე ხომ""",
136: """τοῦ δὲ|а у|A real|ლაპარაკის ჭეშმარიტი""",
172: """καὶ ἔγωγε|И я-то,|and I,|მე კი,""",
196: """ἢ οὐδὲν|Или я|Or am|თუ არაფერს""",
202: """ἐμοὶ μὲν|Мне-то показалось,|It seemed|მე კი,""",
208: """ὅτι δ’|А что|and you|ხოლო რომ""",
210: """ἦν γάρ|Ведь в|for there|რადგან მათში,""",
218: """ἴσως μὲν|быть может,|We described|ალბათ რაღაც""",
224: """ὥσπερ τὰ|Так было|just as|ისევე, როგორც""",
226: """ἀλλ’ ὥσπερ|но так,|As our|არამედ როგორც
πάλιν τοῦτο|снова рассекала|cutting off|კვლავ ამას""",
228: """καὶ μέντοι|И, право,|And whether|და, აკი,
τὰ δὲ|А тех,|But tell|ახლა კი""",
236: """Τεισίαν δὲ|А Тисию|And shall|ტისიასსა და
ταῦτα δὲ|Слушая это|And once|ერთხელ ეს""",
242: """διαβάλλειν τε|и клеветать,|and most|ცილისწამებაშიც და""",
250: """καὶ ἐπιστάμενος|и, зная|and because|და, რაკი""",
256: """ὦ μοχθηρέ|«Несчастный, ты|He would|„საბრალოვ, შავი""",
260: """ὥσπερ ἐγώ|как я|do we|როგორც მე
ὦ Φαῖδρέ|«Федр и|Phaedrus and|„ფედროს და
καὶ ταῦτα|и, обучая|and believe|და, ამას""",
262: """ὅσον δὲ|А поскольку|But so|ხოლო რამდენადაც""",
266: """ὃ καὶ|Это и|This was|ეს პერიკლემაც""",
276: """ἆρ’ οὐχ|Не так|In considering|განა ასე
τίνα πρὸς|какую оно|what power|რა ძალა""",
288: """ἀλλ’ οἱ|Но нынешние|But those|მაგრამ ახლანდელი""",
292: """τούτων δὲ|Когда же|Now they|ამათ რომ
δεῖ δὴ|Так вот,|The student|მაშ, ეს
ὅταν δὲ|А когда|But when|ხოლო როცა
ταῦτα δ’|то, когда|when he has acquired|ამ ყველაფრის
ἀλλ’ ὅτι|Но в|and if|მაგრამ რასაც""",
294: """ἀλλ’ εἴ|Так что|If you|მაშ, თუ""",
300: """τὸ παράπαν|Ведь в|For in|რადგან სასამართლოებში
οὐ δὲ|Ведь иногда|For sometimes|რადგან ზოგჯერ""",
304: """ἀλλὰ τὸν|но трус должен|the coward|არამედ მხდალმა
ὁ δ’|А тот,|The coward|ის კი,""",
308: """ὥστ’ εἰ|Поэтому, если|And so,|ასე რომ,
ταῦτα δὲ|А этого|But this|ამას კი
οὐ γὰρ|Ведь не|For those|რადგან, მაშასადამე,
ὥστ’ εἰ|Так что|Therefore, if|ასე რომ,""",
320: """τοῦτον δὴ|Он первым|He it|სწორედ მან
βασιλέως δ’|А царём|Now the|იმ დროს
ὁ δὲ|а тот|But Thamus|მან კი
πολλὰ μὲν|Многое, говорят,|The story|ამბობენ, რომ
ὁ δ’|А тот|But Thamus|„უდიდესო ხელოვანო
τοῦτο γὰρ|Ведь в|For this|რადგან ეს
σοφίας δὲ|А мудрость|and you|მოწაფეებს კი""",
322: """τοῖς μὲν|Тогдашним людям,|The people|მაშინდელ ხალხს,""",
326: """ταὐτὸν δὲ|То же|And so|იგივეა სიტყვებიც:
ὅταν δὲ|А когда|And every|ხოლო როცა
πλημμελούμενος δὲ|А когда|when ill-treated|ხოლო როცა""",
332: """ἐφ’ οἷς|а в том,|plant his|მიწათმოქმედების ხელოვნებას""",
338: """ὅταν δὲ ἄλλοι|А когда|When others|ხოლო როცა""",
340: """οἳ ἑαυτοῖς|которые способны|which are not|რომლებსაც ძალუძთ""",
346: """οὕτω τιθῇ|не будет так|and must arrange|ისე არ""",
350: """τὸ γὰρ|Ведь не|For whether|რადგან ცხადშიც""",
352: """ἀλλὰ τῷ|но что|but that|არამედ ჭეშმარიტად
δεῖν δὲ|и что|that such|და რომ
τοὺς δὲ|а с|and who|სხვებს კი""",
354: """εἰ μὲν|если он|If he|თუ ეს""",
366: """ὥστε οὐδὲν|так что|so that|ასე რომ,
φύσει γάρ|ведь по|for my|რადგან ბუნებით,""",
370: """πλούσιον δὲ|Богатым пусть|May I|მდიდრად ბრძენი"""}

toks, glue, sec = {}, set(), {}
n = lambda x: re.sub(r'[^\w]', '', x)
for p, ss in d['pages']:
    for s in ss:
        a, b = s[2]; i = a; at = f"{p}{'abcde'[s[0] - 1]}"
        for x in s[1].split():
            if not re.search(r'\w', x): continue
            f = W[i - 1][0]
            if n(f) != n(x):                                   # one printed word, two entries (οὐ-δέ)
                assert n(f) + n(W[i][0]) == n(x), (at, x, f)
                toks[i] = f; glue.add(i); sec[i] = at; i += 1; x = x[len(f):]
            toks[i] = x; sec[i] = at; i += 1
        assert i == b + 1, at
T, i = [], 1
for x in TURNS.split(): T.append((x[0], i, i + int(x[1:]) - 1)); i += int(x[1:])
assert i == len(W) + 1, 'TURNS do not give every word of data/phaedrus.json'
def tr(l, names, end=':'):
    t = ' '.join(d['tr'][l][k] for k in sorted(d['tr'][l]))
    q = re.split(rf'(?:^|(?<=[^\w,] ))({"|".join(names)}){re.escape(end)}(?= |$)', t); r = []
    for i in range(1, len(q), 2):                              # a name repeated inside one speech (after a paragraph, after the speech read aloud) is left out
        w = 'SF'[names.index(q[i])]
        if r and r[-1][0] == w: r[-1][1] += ' ' + q[i + 1].strip()
        else: r.append([w, q[i + 1].strip()])
    assert [x[0] for x in r] == [x[0] for x in T], f'{l}: speakers differ from the Greek'
    return [x[1] for x in r]
TR = [tr('ru2', ['Сократ', 'Федр']), tr('en', ['Socrates', 'Phaedrus'], '.'), tr('ka', ['სოკრატე', 'ფედროსი'])]
pic = {x.split()[0]: x.split()[1] for x in PIC.replace('\n', '|').split('|')}
st = lambda x: re.sub(r'[^\w’]', '', x)
out, cur, used = [], '-', set()
for z, (w, a, b) in enumerate(T):
    cut = [(a, 0, 0, 0)]
    for x in (CUT[z].split('\n') if z in CUT else []):
        gr, *f = x.split('|'); q = gr.split(); i = next(j for j in range(cut[-1][0] + 1, b) if [st(toks.get(j + c, '')) for c in range(len(q))] == q)
        cut.append((i, *(TR[n][z].index(f[n], cut[-1][n + 1] + 1) for n in range(3))))
    cut.append((b + 1, None, None, None))
    for j, (c, e) in enumerate(zip(cut, cut[1:])):
        k = f'{z}.{j}' if j else str(z)
        if k in pic: cur = pic[k]; used.add(k)
        x, y = c[0], e[0] - 1
        line = [w, ' '.join(toks[i] + ('+' if i in glue else '') for i in range(x, y + 1)), *(TR[n][z][c[n + 1]:e[n + 1]].strip() for n in range(3))]
        if w == 'S' or j or y - x + 1 >= 23 or z == 0 or k in pic: out.append([*(cur.replace('-', '').split(':') + [''])[:2], x, y, [line]])
        else: out[-1][3] = y; out[-1][4].append(line)
assert not set(pic) - used, f'PIC names no part of the text: {set(pic) - used}'
new = []
for v, k, x, y, l in out:
    a, b = sec[x], sec[y]; new.append([v, k, a if a == b else f"{a}–{b[-1] if a[:-1] == b[:-1] else b}", l])
words = [f.rstrip('+') for s in new for l in s[3] for f in l[1].split()]; assert words == [toks[i] for i in range(1, len(W) + 1)]
F = R + 'data/vase/phaedrus.json'; txt = '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in new) + '\n]\n'
if '-v' in sys.argv:
    for i, (v, k, r, l) in enumerate(new): print(i, v + (':' + k if k else ''), r, ' / '.join(f"{s}: {g[:26]}…{g[-14:]} «{ru[:22]}…{ru[-14:]}» {ka[:14]}…{ka[-10:]}" for s, g, ru, en, ka in l))
if '--check' in sys.argv:
    if not os.path.exists(F) or open(F, encoding='utf8').read() != txt: print('data/vase/phaedrus.json is out of date: run python3 tools/vase/phaedrus_steps.py'); sys.exit(1)
    print(f'vase steps of the Phaedrus: {len(new)} steps, {len(words)} words, in order and up to date')
else: open(F, 'w', encoding='utf8').write(txt)
