# Euthyphro — experimental Georgian translation (ka): notes

This is translated from the Greek in euthyphro_grc.json, not from the Russian. Each section is translated on its own, and a sentence that crosses a section boundary is split at the same point as the Greek. Speaker labels are "ევთიფრონი:" and "სოკრატე:". In addresses the vocative forms are "ევთიფრონ" and "სოკრატე"; no address stands before a colon, so it cannot be mistaken for a label. The text has no Latin or Cyrillic letters (checked with python3).

## Terminology (used the same way throughout)
- ὅσιον / ἀνόσιον — ღვთისმოსავი / უღვთო; ὁσιότης — ღვთისმოსაობა; ἀνοσιότης — უღვთოობა.
- εὐσεβές / ἀσεβές — ღვთისმოშიში / უღმერთო; εὐσέβεια — ღვთისმოშიშობა; ἀσέβεια (the charge against Socrates) — უღმერთობა. These keep ὅσιον and εὐσεβές apart and give each its own opposite.
- θεοφιλές / θεομισές — ღმერთთა საყვარელი / ღმერთთა საძულველი; προσφιλὲς τοῖς θεοῖς — ღმერთთათვის სათნო; φίλον τοῖς θεοῖς (15b–c) — ღმერთებისთვის საყვარელი. This keeps the link with θεοφιλές that the argument in 15c depends on.
- φιλούμενον / φιλοῦν — საყვარელი / მოყვარული; φερόμενον / φέρον — ტარებული / მტარებელი; ἀγόμενον / ἄγον — წაყვანილი / წამყვანი; ὁρώμενον / ὁρῶν — დანახული / მხედველი; γιγνόμενον — ქმნადი (γίγνεται — იქმნება); πάσχον — განმცდელი.
- θεραπεία — მოვლა; ὑπηρετική — მსახურება; ὑπηρέται — მსახურები.
- δίκη — სარჩელი / საქმე; γραφή — ბრალდება; διώκω — ვდევნი (this keeps the pun in 4a); φεύγω — თავს ვიცავ.
- ἰδέα — იდეა; εἶδος — სახე; οὐσία — არსი; πάθος — განცდა.
- κεχαρισμένον — სასიამოვნო; χάρις (15a) — სიამოვნება.
- δέος / αἰδώς — შიში / სირცხვილი; αἰσχύνεσθαι — ეთაკილება.
- τὸ δαιμόνιον — დაიმონიური; ἐξηγητής — განმმარტებელი; βασιλεύς — მეფე (that is, the archon-king); στοὰ τοῦ βασιλέως — მეფის სტოა.
- Oaths: νὴ Δία — ზევსს ვფიცავ; μὰ Δί’ οὐκ ἔγωγε — ზევსს ვფიცავ, მე — არა; πρὸς Διός — ზევსის გულისათვის; Ἡράκλεις — ჰერაკლე!

## Names
სოკრატე, ევთიფრონი, მელეტოსი; ლიკეიონი; პითოსელი (from the deme Πίτθος); ნაქსოსი; ზევსი, კრონოსი, ურანოსი, ჰეფესტოსი, ჰერა; დიდი პანათენაიები; აკროპოლისი; პეპლოსი; დედალოსი, ტანტალოსი, პროტევსი.

## Doubtful places
These are the same places as in notes_euthyphro_ru2.md:
- 2b τετανότριχα — "სწორთმიანი" (straight-haired); the meaning is disputed.
- 3b τούτων αὐτῶν ἕνεκα — "სწორედ ამის გამო" (for this very reason); this could also be read as "for the sake of the old gods themselves".
- 4e τὸ ὑὸν… ἐπεξιέναι — an articular infinitive with the subject accusative ὑόν.
- 6b πρὸς Φιλίου — "მეგობრობის მფარველის გულისათვის" ("by the patron of friendship"). This is an epithet of Zeus, but the name Zeus is not in the Greek, so it is not added.
- 7b δοκῶ… εἴρηται γάρ — Fowler leaves εἴρηται γάρ untranslated. It is given to Euthyphro here ("მგონია, სოკრატე; რადგან ასე ითქვა"); who says it is unclear.
- 11c οὐ γὰρ ἐθέλουσι σοὶ μένειν — translated as the Greek has it ("შენთან არ სურთ დარჩენა", they do not want to stay with you). Fowler's "they stay fixed" seems to be a mistake.
- 12a–b, the verses of Stasinus — translated as printed ("ზევსს კი, ვინც ეს ჩაიდინა და ვინც ეს ყოველივე დანერგა, არ სურს გაკიცხოს"). The text is uncertain: ἔρξαντα / ῥέξαντα / στέρξαντα, and ἐθέλει νεικεῖν / ἐθέλεις εἰπεῖν.
- 12d σκαληνός / ἰσοσκελής — translated literally as "სხვადასხვაგვერდა / ტოლფერდა" (scalene / isosceles), which here means odd / even.
- 13a οὐ γάρ που λέγεις γε… — translated literally; the sense is disputed.
- 13b ἡ δέ γε βοηλατικὴ βοῶν — the ellipsis is kept ("ხოლო მეხრეობა — ხარების").
- 14c τὸν ἐρῶντα τῷ ἐρωμένῳ — translated as printed ("მიჯნური სატრფოს მიჰყვეს", the lover must follow the beloved). The variant ἐρωτῶντα / ἐρωτωμένῳ (questioner / questioned) is the one Fowler follows.
- 15c ἄλλο τι ἢ θεοφιλές — "განა სხვა რამ ხდება, თუ არა ღმერთთა საყვარელი?" (is it anything other than dear to the gods?).


2026-12-14: at the user's request ἀσέβεια = უღმერთობა (as in the dictionary glosses), ἀσεβής = უღმერთო, ἀσεβέω = უღმერთოდ მოქმედება.
