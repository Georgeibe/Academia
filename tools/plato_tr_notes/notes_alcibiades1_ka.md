# Alcibiades I — experimental Georgian translation (ka): notes

This is translated from the Greek in alcibiades1_grc.json, not from the Russian. All 162 sections (103a–135e) are done. Each section is translated on its own, and a sentence that crosses a section boundary is split at the same point as the Greek. The Greek has no speaker marks, so Fowler was used only to see who speaks. Speaker labels are "სოკრატე:" and "ალკიბიადე:", and a label is set only where the speaker changes. When a speech runs on into the next section, that section has no label at its start (for example 103b, 104a, 105a–106a). In addresses the vocatives are "ალკიბიადე" and "სოკრატე". No address stands right before a colon, so an address cannot be read as a label (113c, 135d). A python3 check passes: the keys match the Greek file, no value is empty, there are no Latin, Cyrillic or Greek letters, and no speaker label is repeated by mistake.

## Fixed terms (the same as in the Euthyphro, Crito and Phaedo translations)
- ψυχή = სული. σῶμα = სხეული. φρόνησις = გონიერება. φρόνιμος / ἄφρων = გონიერი / უგუნური. νοῦς = გონება.
- σωφροσύνη / σώφρων = ზომიერება / ზომიერი. σωφρονήσας (134b) = "ზომიერი გახდა". μετρίως (130c) does not use ზომიერ-; it is "სათანადო ზომით", as in the Phaedo.
- ἀρετή = სათნოება. ἀνδρεία = სიმამაცე. δειλία = სიმხდალე. δικαιοσύνη = სამართლიანობა. κοσμιότης = წესიერება. σοφία / σοφός = სიბრძნე / ბრძენი. ἐπιστήμη = ცოდნა.
- εἶδος / ἰδέα = სახე. In 119c ἰδέα (looks) is "შენი სახის".
- δίκαιον / ἄδικον = სამართლიანი / უსამართლო. συμφέρον = სასარგებლო. καλόν / αἰσχρόν = მშვენიერი / სამარცხვინო. ἀγαθόν / κακόν = კარგი / ბოროტი. In the ethical argument (115a–116d) κακός is "ბოროტი". Where it is said of a craftsman or of a person (125a–b, 134b, 135c) it is "ცუდი".
- εὐδαίμων = ბედნიერი. ἄθλιος = უბედური.
- ἐραστής = მიჯნური. ἔρως = სიყვარული. δημεραστής = "ხალხის მიჯნური". τὸ δαιμόνιον ἐναντίωμα = "დაიმონიური წინააღმდეგობა".
- ἐπιμελεῖσθαι / ἐπιμέλεια = ზრუნვა. θεραπεύειν = მოვლა. ἀμαθία = უმეცრება. ἄγνοια = უცოდინრობა. πλανᾶσθαι = იბნევა.
- φιλία = მეგობრობა. ὁμόνοια / διχόνοια = ერთსულოვნება / განხეთქილება. εὐβουλία = "კეთილი თათბირი". ἀβουλία = "თათბირის უუნარობა".
- ἐξουσία = ნებისმიერობა (the licence to do what one likes). ἀρχή = ხელისუფლება. τυραννίς = ტირანია. δουλοπρεπές / ἐλευθεροπρεπές = "მონის შესაფერი" / "თავისუფლის შესაფერი".
- θεοφιλῶς (134d) = "ღმერთთა საყვარლად". This follows θεοφιλές = "ღმერთთა საყვარელი" in the Euthyphro. τὸ ἄθεον (134e) = უღმერთო.
- Arts: γυμναστική = გიმნასტიკა. μουσική (108c–d) = მუსიკა, not "მუზათა ხელოვნება" as in the Phaedo, because the derivation from the Muses (მუზა → მუსიკა) carries the argument here. κιθαρίζειν = "კითარაზე დაკვრა". παιδοτρίβης = მწვრთნელი. σκυτική = მეწაღეობა. κυβερνητική = მესაჭეობა. χοροδιδασκαλία = "გუნდის სწავლება". μετρητική = "საზომი ხელოვნება". ἀριθμητική = არითმეტიკა.
- ἑλληνίζειν = "ელინურად ლაპარაკი". βαρβαρίζοντες = "ბარბაროსულად მეტყველნი". πεττεύειν = "ქვებით თამაში". ἀστραγαλίζειν = "კოჭების თამაში".
- Oaths: νὴ Δία = ზევსს ვფიცავ. μὰ Δί’ οὐκ ἔγωγε = "ზევსს ვფიცავ, მე — არა". μὰ τοὺς θεούς = "ღმერთებს ვფიცავ". πρὸς Διός = "ზევსის გულისათვის". πρὸς θεῶν = "ღმერთების გულისათვის". οὐ μὰ τὸν Φίλιον (109d) = "ვფიცავ მეგობრობის მფარველს". As in the Euthyphro (6b), the name Zeus is not added.
- Vocatives: ὦ φίλε = ძვირფასო. ὠγαθέ = "ჩემო კარგო". ὦ ἄριστε / ὦ βέλτιστε = "უკეთილშობილესო" / "საუკეთესოვ". ὦ γενναῖε = კეთილშობილო. ὦ μακάριε = ნეტარო. ὦ ἑταῖρε = მეგობარო. ὦ παῖ Κλεινίου = "კლეინიასის ძეო".
- γνῶθι σαυτόν = "შეიცან თავი შენი". The phrase is split between 124a and 124b at the same point as the Greek ("შეიცან" / "თავი შენი"). ἰδὲ σαυτόν (132d) = "იხილე თავი შენი".

## Names
სოკრატე, ალკიბიადე, კლეინიასი (both the father and the brother), დეინომაქე, პერიკლე, ქსანთიპოსი (Xanthippus, written so that he is not confused with ქსანთიპე), კიროსი, ქსერქსე, არტაქსერქსე, ამესტრისი, ჰომეროსი, ოდისეა, ილიადა, აქაველები, ტროელები, პენელოპე, ოდისევსი, ტანაგრა, კორონეა, ლაკედემონი / ლაკედემონელები, ბეოტიელები, ევრიპიდე, პეპარეთელები, პითოკლეიდე, ანაქსაგორა, დამონი, ზენონი, ისოლოქოსის ძე პითოდოროსი, კალიადესის ძე კალიასი, მეიდიასი, ჰერაკლე, ჰერაკლიდები, აქემენე, პერსევსი, ევრისაკე, დედალოსი, ჰეფესტოსი, არგოსი, სპარსეთი / სპარსელები, სალამინი, ეაკოსი, ეგინა, ეფორები, ზოროასტრი, ჰორომაზესი, ზოპიროსი თრაკიელი, მესენე, ილოტები, ეზოპე, ერქია, ლამპიდო, ლეოტიქიდე, არქიდამოსი, აგისი, დელფო (დელფოს წარწერა), პითო (ἐν Πυθοῖ, 129a), ერექთევსი, სოფრონისკე, ფენარეტე. δῆμος = ხალხი. ἐκκλησία = "სახალხო კრება". βῆμα = ტრიბუნა. μέγας βασιλεύς = "დიდი მეფე". Measures: მინა, პლეთრი, მტკაველი, წყრთა.

## Doubtful places and decisions
- 104a/104b: the printed text breaks off at "ἐν τῇ σεαυτοῦ" (end of 104a), and 104b begins "ἐνταῦθα". The usual "πόλει, οὔσῃ μεγίστῃ τῶν Ἑλληνίδων, καὶ" is missing in our Greek, whether by omission or by the way the sections were split. It is translated as printed: "შენსავე —" / "იქ …". It is probably a fault in the source file; check it against an edition.
- 105a ἀλλὰ νῦν ἐπὶ τίνι δή ποτε ἐλπίδι ζῇς: translated as printed.
- 105c–d τί δὴ οὖν … τοῦτ’ ἐστί σοι πρὸς / λόγον: the quotation is split at the section boundary as „რა კავშირშია ეს შენს / სათქმელთან?“.
- 109d πρὸς τὸν Φίλιον: see Oaths above.
- 110e τὰ πεττευτικά γε καὶ τὰ μή: rendered "რა არის ქვებით თამაშში სწორი და რა არა". The phrase is elliptic.
- 113c, Euripides (Hipp. 352): this is woven into Socrates' sentence and has no quotation marks ("შენგან, ეტყობა, გაიგონე ეს და არა ჩემგან").
- 114d ἐν ἐμοὶ ἐμμελέτησον: "ჩემზე ივარჯიშე".
- 116b καλῶς / εὖ πράττειν, εὐπραγία: the double sense ("act well" / "fare well") is kept as "მშვენივრად / კარგად მოქმედება" and "კეთილმოქმედება". The sense "fare well" is weaker in Georgian. The same holds for εὖ / κακῶς πράξετε in 134a and 134d–135b.
- 118e ἐγὼ οἶμαι αἴτιος οὐ προσέχων τὸν νοῦν: following Fowler, this is given to Alcibiades ("I am to blame for not attending to him"). Some editors give it to Socrates or read it as "he (Pericles) is to blame".
- 119b κοινὴ βουλή: "საერთო თათბირია საჭირო". 124b κοινὴ βουλή is rendered the same way.
- 120a–b, the Meidias parenthesis: the broken syntax is kept with dashes. ὀρτυγοκόπος = "მწყერთა მცემელი". τὴν ἀνδραποδώδη … τρίχα = "მონური თმა … სულში". ἀμουσία = უმუზობა.
- 121d τὸ τοῦ κωμῳδοποιοῦ: "კომედიის შემქმნელის თქმისა არ იყოს". The poet is not named (Fowler names Plato Comicus).
- 122c, the list of Spartan virtues: εὐχέρεια = მოხერხებულობა, εὐκολία = "მშვიდი ხასიათი", εὐταξία = დისციპლინა, φιλονικία = "გამარჯვების სიყვარული". The exact nuances are debatable.
- 123b–c ζώνη / καλύπτρα: სარტყელი / ლეჩაქი. κόσμος (the queen's adornment) = სამკაული.
- 129b αὐτὸ ταὐτό and 130d αὐτὸ τὸ αὐτό / ἀντὶ τοῦ αὐτοῦ αὐτὸ ἕκαστον: a famous crux. Rendered literally as "თვით ეს თავისთავადი", "თვით თავისთავადი", "თავისთავადის ნაცვლად … თვით თითოეული". The interpretation is left open.
- 129c τομεύς / σμίλη: "საჭრისი / სადგისი". These are approximate tool names.
- 132a, the quotation from Homer (Il. 2.547): „დიდსულოვანი ერექთევსის ხალხი“.
- 133a κόρη: "გუგა". The Greek play on κόρη (pupil, girl or doll, "image") cannot be kept.
- 133c: our Greek prints the passage that some editions omit (ἆρ’ οὖν, ὅθ’ ὥσπερ κάτοπτρα … καὶ γιγνώσκοιμεν ἡμᾶς αὐτούς), the comparison of God with a mirror known from Eusebius and Stobaeus. Fowler does not translate it. It is translated here as printed, and the speaker turns inside it follow the sense (Socrates asks, Alcibiades agrees). The odd ὅθ’ is rendered simply as "მაშ, როგორც …". κάτοπτρα = სარკეები. ἔνοπτρον = ამრეკლავი.
- 135c: the condition is not named (ἵνα μὴ ὀνομάζωμεν αὐτὸ ἐπὶ καλῷ ἀνδρί), and it stays unnamed in the translation.
- 135d μεταβαλεῖν τὸ σχῆμα: "იერს გავცვლით", the same as σχῆμα = იერი in the Phaedo (the sense is "our roles"). παιδαγωγεῖν = "აღმზრდელივით თან ახლება".
- 135e πελαργός: ყარყატი. The stork is cared for by its young in old age.
- The task description gives ἀσέβεια as უღმერთობა, but notes_euthyphro_ka.md uses ღვთისმოუშიშობა. ἀσέβεια does not occur in Alcibiades I, so this text is not affected. Only ἄθεον (134e) = უღმერთო occurs.
