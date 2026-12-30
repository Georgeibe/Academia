{
// ---------- catalogue ----------
// A text has either one data file (file) or several books (books: number -> file).
const TEXTS = [
  { id: 'apology', enLabel: { en: 'English — H. N. Fowler (1914)', ru: 'Английский — Г. Н. Фаулер (1914)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1914)' }, file: 'data/apology.json', range: '17a–42a', gr: 'Ἀπολογία Σωκράτους',
    title: { en: 'Apology of Socrates', ru: 'Апология Сократа', ka: 'სოკრატეს აპოლოგია' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' } },
  { id: 'euthyphro', enLabel: { en: 'English — H. N. Fowler (1914)', ru: 'Английский — Г. Н. Фаулер (1914)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1914)' }, file: 'data/euthyphro.json', range: '2a–16a', gr: 'Εὐθύφρων', title: { en: 'Euthyphro', ru: 'Евтифрон', ka: 'ევთიფრონი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'crito', enLabel: { en: 'English — H. N. Fowler (1914)', ru: 'Английский — Г. Н. Фаулер (1914)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1914)' }, file: 'data/crito.json', range: '43a–54e', gr: 'Κρίτων', title: { en: 'Crito', ru: 'Критон', ka: 'კრიტონი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — M. S. Solovyov (1903)', ru: 'Русский — М. С. Соловьёв (1903)', ka: 'რუსული — მ. სოლოვიოვი (1903)' } },
  { id: 'phaedo', enLabel: { en: 'English — H. N. Fowler (1914)', ru: 'Английский — Г. Н. Фаулер (1914)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1914)' }, file: 'data/phaedo.json', range: '57a–118a', gr: 'Φαίδων', title: { en: 'Phaedo', ru: 'Федон', ka: 'ფედონი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'alcibiades', file: 'data/alcibiades.json', range: '103a–135e', gr: 'Ἀλκιβιάδης α', title: { en: 'Alcibiades I', ru: 'Алкивиад I', ka: 'ალკიბიადე I' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'hippiasmajor', enLabel: { en: 'English — H. N. Fowler (1926)', ru: 'Английский — Г. Н. Фаулер (1926)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1926)' }, file: 'data/hippiasmajor.json', range: '281a–304e', gr: 'Ἱππίας μείζων', title: { en: 'Hippias Major', ru: 'Гиппий больший', ka: 'ჰიპიასი დიდი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'laches', file: 'data/laches.json', range: '178a–201c', gr: 'Λάχης', title: { en: 'Laches', ru: 'Лахет', ka: 'ლაქესი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'charmides', file: 'data/charmides.json', range: '153a–176d', gr: 'Χαρμίδης', title: { en: 'Charmides', ru: 'Хармид', ka: 'ქარმიდე' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'ion', file: 'data/ion.json', range: '530a–542b', gr: 'Ἴων', title: { en: 'Ion', ru: 'Ион', ka: 'იონი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'protagoras', file: 'data/protagoras.json', range: '309a–362a', gr: 'Πρωταγόρας', title: { en: 'Protagoras', ru: 'Протагор', ka: 'პროტაგორა' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'meno', vase: true, file: 'data/meno.json', range: '70a–100c', gr: 'Μένων', title: { en: 'Meno', ru: 'Менон', ka: 'მენონი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'gorgias', file: 'data/gorgias.json', range: '447a–527e', gr: 'Γοργίας', title: { en: 'Gorgias', ru: 'Горгий', ka: 'გორგია' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'phaedrus', enLabel: { en: 'English — H. N. Fowler (1914)', ru: 'Английский — Г. Н. Фаулер (1914)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1914)' }, file: 'data/phaedrus.json', range: '227a–279c', gr: 'Φαῖδρος', title: { en: 'Phaedrus', ru: 'Федр', ka: 'ფედროსი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'psymposium', file: 'data/psymposium.json', range: '172a–223d', gr: 'Συμπόσιον', title: { en: 'Symposium', ru: 'Пир', ka: 'ნადიმი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1863)', ru: 'Русский — В. Н. Карпов (1863)', ka: 'რუსული — ვ. კარპოვი (1863)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'theaetetus', enLabel: { en: 'English — H. N. Fowler (1921)', ru: 'Английский — Г. Н. Фаулер (1921)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1921)' }, file: 'data/theaetetus.json', range: '142a–210d', gr: 'Θεαίτητος', title: { en: 'Theaetetus', ru: 'Теэтет', ka: 'თეეტეტი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1879)', ru: 'Русский — В. Н. Карпов (1879)', ka: 'რუსული — ვ. კარპოვი (1879)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'sophist', vase: true, enLabel: { en: 'English — H. N. Fowler (1921)', ru: 'Английский — Г. Н. Фаулер (1921)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1921)' }, file: 'data/sophist.json', range: '216a–268d', gr: 'Σοφιστής', title: { en: 'Sophist', ru: 'Софист', ka: 'სოფისტი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1879)', ru: 'Русский — В. Н. Карпов (1879)', ka: 'რუსული — ვ. კარპოვი (1879)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'statesman', enLabel: { en: 'English — H. N. Fowler (1925)', ru: 'Английский — Г. Н. Фаулер (1925)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1925)' }, file: 'data/statesman.json', range: '257a–311c', gr: 'Πολιτικός', title: { en: 'Statesman', ru: 'Политик', ka: 'პოლიტიკოსი' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1879)', ru: 'Русский — В. Н. Карпов (1879)', ka: 'რუსული — ვ. კარპოვი (1879)' },
    ru2Label: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' } },
  { id: 'parmenides', enLabel: { en: 'English — H. N. Fowler (1926)', ru: 'Английский — Г. Н. Фаулер (1926)', ka: 'ინგლისური — ჰ. ნ. ფაულერი (1926)' }, file: 'data/parmenides.json', range: '126a–166c', gr: 'Παρμενίδης', title: { en: 'Parmenides', ru: 'Парменид', ka: 'პარმენიდე' }, author: { en: 'Plato', ru: 'Платон', ka: 'პლატონი' },
    unit: { en: 'Stephanus page', ru: 'страница Стефана', ka: 'სტეფანუსის გვერდი' },
    kaLabel: { en: 'Georgian (experimental AI translation)', ru: 'Грузинский (экспериментальный перевод ИИ)', ka: 'ქართული (ხელოვნური ინტელექტის ექსპერიმენტული თარგმანი)' },
    ruLabel: { en: 'Russian — V. N. Karpov (1879)', ru: 'Русский — В. Н. Карпов (1879)', ka: 'რუსული — ვ. კარპოვი (1879)' },
    ru2Label: { en: 'Russian (experimental AI translation)', ru: 'Русский (экспериментальный перевод ИИ)', ka: 'რუსული (ხელოვნური ინტელექტის ექსპერიმენტული თარგმანი)' } },
  { id: 'anabasis', enLabel: { en: 'English — C. L. Brownson (1921–1922)', ru: 'Английский — К. Л. Браунсон (1921–1922)', ka: 'ინგლისური — კ. ლ. ბრაუნსონი (1921–1922)' }, gr: 'Κύρου Ἀνάβασις', title: { en: 'Anabasis', ru: 'Анабасис', ka: 'ანაბასისი' },
    author: { en: 'Xenophon', ru: 'Ксенофонт', ka: 'ქსენოფონტი' },
    ruLabel: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' }, unit: { en: 'Chapter', ru: 'Глава', ka: 'თავი' },
    books: { 1: 'data/anabasis-1.json', 2: 'data/anabasis-2.json', 3: 'data/anabasis-3.json', 4: 'data/anabasis-4.json', 5: 'data/anabasis-5.json', 6: 'data/anabasis-6.json', 7: 'data/anabasis-7.json' }, nbooks: 7 },
  { id: 'cyropaedia', enLabel: { en: 'English — W. Miller (1914)', ru: 'Английский — У. Миллер (1914)', ka: 'ინგლისური — უ. მილერი (1914)' }, gr: 'Κύρου Παιδεία',
    ruLabel: { en: 'Russian — G. A. Yanchevetsky (1878)', ru: 'Русский — Г. А. Янчевецкий (1878)', ka: 'რუსული — გ. იანჩევეცკი (1878)' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' }, title: { en: 'Cyropaedia', ru: 'Киропедия', ka: 'კიროპედია' },
    author: { en: 'Xenophon', ru: 'Ксенофонт', ka: 'ქსენოფონტი' }, unit: { en: 'Chapter', ru: 'Глава', ka: 'თავი' },
    books: { 1: 'data/cyropaedia-1.json', 2: 'data/cyropaedia-2.json', 3: 'data/cyropaedia-3.json', 4: 'data/cyropaedia-4.json', 5: 'data/cyropaedia-5.json', 6: 'data/cyropaedia-6.json', 7: 'data/cyropaedia-7.json', 8: 'data/cyropaedia-8.json' }, nbooks: 8 },
  { id: 'memorabilia', gr: 'Ἀπομνημονεύματα', title: { en: 'Memorabilia', ru: 'Воспоминания о Сократе', ka: 'მოგონებანი სოკრატეზე' },
    author: { en: 'Xenophon', ru: 'Ксенофонт', ka: 'ქსენოფონტი' }, unit: { en: 'Chapter', ru: 'Глава', ka: 'თავი' },
    books: { 1: 'data/memorabilia-1.json', 2: 'data/memorabilia-2.json', 3: 'data/memorabilia-3.json', 4: 'data/memorabilia-4.json' }, nbooks: 4 },
  { id: 'xapology', file: 'data/xapology.json', n: 34, gr: 'Ἀπολογία Σωκράτους [πρὸς τοὺς δικαστάς]',
    title: { en: 'Apology of Socrates', ru: 'Апология Сократа', ka: 'სოკრატეს აპოლოგია' }, author: { en: 'Xenophon', ru: 'Ксенофонт', ka: 'ქსენოფონტი' },
    ruLabel: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' }, unit: { en: 'Section', ru: 'Параграф', ka: 'პარაგრაფი' } },
  { id: 'symposium', file: 'data/symposium.json', n: 9, gr: 'Συμπόσιον',
    title: { en: 'Symposium', ru: 'Пир', ka: 'ნადიმი' }, author: { en: 'Xenophon', ru: 'Ксенофонт', ka: 'ქსენოფონტი' },
    ruLabel: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' }, unit: { en: 'Chapter', ru: 'Глава', ka: 'თავი' } },
  { id: 'oeconomicus', file: 'data/oeconomicus.json', n: 21, gr: 'Οἰκονομικός',
    title: { en: 'Oeconomicus', ru: 'Домострой', ka: 'ოიკონომიკოსი' }, author: { en: 'Xenophon', ru: 'Ксенофонт', ka: 'ქსენოფონტი' },
    ruLabel: { en: 'Russian (experimental)', ru: 'Русский (экспериментальный)', ka: 'რუსული (ექსპერიმენტული)' },
    kaLabel: { en: 'Georgian (experimental)', ru: 'Грузинский (экспериментальный)', ka: 'ქართული (ექსპერიმენტული)' }, unit: { en: 'Chapter', ru: 'Глава', ka: 'თავი' } },
  { id: 'cherny', study: true, gr: 'Βιβλίον ἀσκήσεων', title: { en: 'Book of Exercises in Greek Etymology', ru: 'Книга упражнений в греческой этимологии', ka: 'სავარჯიშოების წიგნი ბერძნულ ეტიმოლოგიაში' },
    author: { en: 'E. Cherny', ru: 'Э. Черный', ka: 'ე. ჩერნი' }, unit: { en: 'Exercise', ru: 'Упражнение', ka: 'სავარჯიშო' },
    note: { en: 'Greek exercises and Aesop’s fables (6th ed., 19th c.). No translation; automatic parsing.', ru: 'Греческие упражнения и Эзоповы басни (по 6-му изд., XIX в.). Без перевода; разбор автоматический.', ka: 'ბერძნული სავარჯიშოები და ეზოპეს იგავები (VI გამოც., XIX ს.). თარგმანის გარეშე; ავტომატური ანალიზი.' },
    bookNames: { 1: { en: 'Part I', ru: 'Часть I', ka: 'ნაწილი I' }, 2: { en: 'Part II', ru: 'Часть II', ka: 'ნაწილი II' }, 3: { en: 'Aesop’s fables', ru: 'Эзоповы басни', ka: 'ეზოპეს იგავები' } },
    books: { 1: 'data/cherny-1.json', 2: 'data/cherny-2.json', 3: 'data/cherny-3.json' }, nbooks: 3 },
  { id: 'kuehner', study: true, file: 'data/kuehner.json', gr: 'Ἐκλογαὶ Ἑλληνικαί', title: { en: 'A New Greek Delectus', ru: 'Новый греческий делектус', ka: 'ახალი ბერძნული დელექტუსი' },
    author: { en: 'R. Kühner', ru: 'Р. Кюнер', ka: 'რ. კიუნერი' }, unit: { en: 'Exercise', ru: 'Упражнение', ka: 'სავარჯიშო' },
    note: { en: 'Greek sentences for translation, 74 exercises (transl. A. Allen, London 1839). No translation; automatic parsing.', ru: 'Греческие предложения для перевода, 74 упражнения (пер. А. Аллена, Лондон 1839). Без перевода; разбор автоматический.', ka: 'ბერძნული წინადადებები სათარგმნად, 74 სავარჯიშო (ა. ალენის თარგმ., ლონდონი 1839). თარგმანის გარეშე; ავტომატური ანალიზი.' } },
  { id: 'rouse', study: true, file: 'data/rouse.json', gr: 'Παιδίον Ἑλληνικόν', title: { en: 'A Greek Boy at Home', ru: 'Греческий мальчик дома', ka: 'ბერძენი ბიჭი შინ' },
    author: { en: 'W. H. D. Rouse', ru: 'У. Х. Д. Рауз', ka: 'უ. ჰ. დ. რაუზი' }, unit: { en: 'Chapter', ru: 'Глава', ka: 'თავი' },
    note: { en: 'A story written in Greek for beginners (London 1909): the life of Thrasymachus, a boy in Attica. Text: transcription from github.com/fhardison (no licence is stated there; the book itself is in the public domain). No translation; automatic parsing.', ru: 'Рассказ на греческом для начинающих (Лондон, 1909): жизнь Фрасимаха, мальчика из Аттики. Текст: набор с github.com/fhardison (лицензия там не указана; сама книга — общественное достояние). Без перевода; разбор автоматический.', ka: 'ბერძნულად დაწერილი მოთხრობა დამწყებთათვის (ლონდონი, 1909): ატიკელი ბიჭის, თრასიმაქოსის ცხოვრება. ტექსტი: github.com/fhardison-ის გადანაწერი (ლიცენზია იქ მითითებული არ არის; თვით წიგნი საჯარო საკუთრებაა). თარგმანის გარეშე; ავტომატური ანალიზი.' } },
  { id: 'white', study: true, file: 'data/white.json', gr: 'Πρῶτον βιβλίον Ἑλληνικόν', title: { en: 'First Greek Book', ru: 'Первая греческая книга', ka: 'პირველი ბერძნული წიგნი' },
    author: { en: 'J. W. White', ru: 'Дж. У. Уайт', ka: 'ჯ. უ. უაითი' }, unit: { en: 'Lesson', ru: 'Урок', ka: 'გაკვეთილი' },
    note: { en: 'Greek exercises and Anabasis reading lessons, lessons 3–80 (Boston 1896). No translation; automatic parsing.', ru: 'Греческие упражнения и чтения из «Анабасиса», уроки 3–80 (Бостон, 1896). Без перевода; разбор автоматический.', ka: 'ბერძნული სავარჯიშოები და საკითხავი «ანაბასისიდან», გაკვეთილები 3–80 (ბოსტონი, 1896). თარგმანის გარეშე; ავტომატური ანალიზი.' } },
  { id: 'yanzina', study: true, file: 'data/yanzina.json', gr: 'Ῥήσεις', title: { en: 'Phrases for the lessons of E. V. Yanzina’s textbook', ru: 'Фразы к урокам учебника Э. В. Янзиной', ka: 'ფრაზები ე. იანზინას სახელმძღვანელოს გაკვეთილებისთვის' },
    author: { en: 'Original authors', ru: 'Античные авторы', ka: 'ანტიკური ავტორები' }, unit: { en: 'Lesson', ru: 'Урок', ka: 'გაკვეთილი' },
    note: { en: 'The textbook (Moscow University) is used only as an index; the Greek comes from old editions (digital texts: Perseus, First1KGreek, GLAUx, CC BY-SA 4.0); 7 phrases follow the textbook. Lessons 2–10 so far. No translation; parsing checked by AI review.', ru: 'Фразы к урокам учебника Э. В. Янзиной (тексты — по старым изданиям; цифровые тексты Perseus, First1KGreek и GLAUx: CC BY-SA 4.0; 7 фраз следуют учебнику). Учебник служит только указателем. Пока уроки 2–10. Без перевода; разбор проверен ИИ.', ka: 'სახელმძღვანელო მხოლოდ მაჩვენებელია; ბერძნული ტექსტი — ძველი გამოცემებიდან (ციფრული ტექსტები: Perseus, First1KGreek, GLAUx, CC BY-SA 4.0); 7 ფრაზა სახელმძღვანელოს მიჰყვება. ჯერჯერობით 2–10 გაკვეთილი. თარგმანის გარეშე; ანალიზი შემოწმებულია ხელოვნური ინტელექტით.' } }
];
const ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'];

// ---------- interface strings ----------
const T = {
  en: {
    tagline: 'Ancient Greek, word by word', lib_h: 'Read Ancient Greek, word by word',
    lib_p: 'Tap any word to see its dictionary form, meaning and full parsing.',
    open: 'Read', soon: 'Coming soon', how_h: 'How to read',
    how_p: 'Underlined words are finite verbs; participles and infinitives have their own markings (bold italic and dotted underline by default — you can change them with the ⚙ button). The colour shows the tense; tap a colour to switch it off. Use the language switch at the top for English or Russian meanings. Translations can be shown under each section.',
    decl: ['', '1st declension', '2nd declension', '3rd declension'], decl_att: '2nd declension, Attic', like: 'like', stem: 'stem in', gend: { m: 'masculine', f: 'feminine', n: 'neuter', mf: 'masculine or feminine' }, par: 'Declension table', unpar: 'Hide table', cases: ['Nom.', 'Gen.', 'Dat.', 'Acc.', 'Voc.'], sg: 'Singular', pl: 'Plural', du: 'Dual', recon: 'Grey forms are not found in the corpus and are reconstructed from the pattern.',
    fs: 'Text size', fsDn: 'Smaller text', fsUp: 'Larger text',
    marks: 'Marking of participles and infinitives', ptc: 'Participles', inf: 'Infinitives', sty: { bi: 'bold italic', it: 'italic', dot: 'dotted underline', dash: 'dashed underline', wavy: 'wavy underline', dbl: 'double underline', over: 'line above', box: 'frame', strike: 'strikethrough' },
    bm: 'Bookmark', bm_set: w => `Bookmark saved: ${w}`, bm_del: 'Bookmark removed', bm_cont: 'Continue reading', back: '← Library', tense: { P: 'Present', I: 'Imperfect', F: 'Future', A: 'Aorist', X: 'Perfect', Y: 'Pluperfect' },
    trans: 'Translation', none: 'None', en: 'English', ru: 'Russian', ka: 'Georgian', ru_soon: 'Russian (coming soon)', en_soon: 'English (being prepared)',
    vocab: 'Page vocabulary', vocab_h: p => `Words on this page (${p})`,
    times: n => `${n}× in this text`, same: 'Mark all forms on this page', unsame: 'Clear marks',
    prev: '←', next: '→', loading: 'Loading the text…', failed: 'The text could not be loaded.',
    tab_study: 'Study materials', tab_texts: 'Texts', parts: n => `${n} parts`,
    units: { book: n => `${n} ${n === 1 ? 'book' : 'books'}`, chapter: n => `${n} ${n === 1 ? 'chapter' : 'chapters'}`, section: n => `${n} ${n === 1 ? 'section' : 'sections'}` },
    book: 'Book', books_ready: n => `Book${n > 1 ? 's' : ''} ${n === 1 ? 'I' : 'I–' + ROMAN[n]} available`,
    mtp: "Greek text provided by the Modern Translation Project and used with permission. https://moderntranslationproject.com/plato/ Modern Translation Project materials are not covered by this project's GPL-3.0 licence.",
    legend: {
      crito: 'Russian translation: M. S. Solovyov, in “Tvoreniya Platona” (Plato’s Works), vol. II, Moscow, K. T. Soldatenkov, 1903, pp. 343–359; public domain. Typed from the images of the printed pages; the words, their order and the punctuation are those of the book, only the old spelling is made modern and a few plain misprints are corrected.',
      apology: 'Text, lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0), based on the Perseus Digital Library. English translation: H. N. Fowler (1914), Perseus, CC BY-SA. Russian translation: M. S. Solovyov, in “Tvoreniya Platona” (Plato’s Works), vol. II, Moscow, K. T. Soldatenkov, 1903, pp. 291–323; public domain. Typed from the images of the printed pages; the words, their order and the punctuation are those of the book, only the old spelling is made modern and a few plain misprints are corrected. Georgian translation: Levan Berdzenishvili, used with the translator’s permission. Meanings: Greek Study App dictionary (J. Jansen) and written for this site.',
      anabasis: 'Text: Perseus Digital Library. Lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0), corrected with V. Gorman\'s hand-checked treebank. English translation: C. L. Brownson (1921–1922), Perseus, CC BY-SA. Russian translation: experimental, made for this site directly from the Greek; it may contain errors. Meanings: Greek Study App dictionary (J. Jansen) and written for this site. Georgian translation: experimental, made for this site directly from the Greek; it may contain errors.',
      cyropaedia: 'Text: Perseus Digital Library. Lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0): Book I after the hand annotation of Vanessa B. Gorman, the other books produced automatically and not checked by hand, so occasional errors are possible. English translation: Walter Miller (1914), Perseus, CC BY-SA. Russian translation: G. A. Yanchevetsky (Kiev, 1878; public domain), transcribed from the scan on the Internet Archive in modern spelling, without his notes. Georgian translation: experimental, made for this site directly from the Greek. Meanings: Greek Study App dictionary (J. Jansen) and written for this site.',
      memorabilia: 'Text: Perseus Digital Library. Lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0), annotated by hand in GLAUx. Russian and Georgian translations: experimental, made for this site directly from the Greek; they may contain errors. Meanings: Greek Study App dictionary (J. Jansen) and written for this site.',
      xapology: "Text: Perseus Digital Library. Lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0), produced automatically and checked section by section for this site. Russian and Georgian translations: experimental, made for this site directly from the Greek; they may contain errors. Meanings: Greek Study App dictionary (J. Jansen) and written for this site.",
      symposium: "Text: Perseus Digital Library. Lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0), from V. Gorman's hand-made treebank. Russian and Georgian translations: experimental, made for this site directly from the Greek; they may contain errors. Meanings: Greek Study App dictionary (J. Jansen) and written for this site.",
      oeconomicus: "Text: Perseus Digital Library. Lemmas and parsing: GLAUx corpus (A. Keersmaekers, CC BY-SA 4.0), produced automatically and checked section by section for this site. Russian and Georgian translations: experimental, made for this site directly from the Greek; they may contain errors. Meanings: Greek Study App dictionary (J. Jansen) and written for this site.",
    },
    foot: 'Open project. Corrections are welcome on GitHub.',
  },
  ru: {
    tagline: 'Древнегреческий, слово за словом', lib_h: 'Читайте по-древнегречески, слово за словом',
    lib_p: 'Нажмите на любое слово, чтобы увидеть его словарную форму, значение и полный разбор.',
    open: 'Читать', soon: 'Скоро', how_h: 'Как читать',
    how_p: 'Подчёркнуты личные формы глагола; у причастий и инфинитивов своё обозначение (по умолчанию жирный курсив и пунктирное подчёркивание — его можно поменять кнопкой ⚙). Цвет показывает время; нажмите на цвет, чтобы его отключить. Переключатель языка вверху меняет значения слов на английские или русские. Перевод можно показать под каждым разделом.',
    decl: ['', 'I склонение', 'II склонение', 'III склонение'], decl_att: 'II аттическое склонение', like: 'как', stem: 'основа на', gend: { m: 'муж. р.', f: 'жен. р.', n: 'ср. р.', mf: 'муж. или жен. р.' }, par: 'Парадигма', unpar: 'Скрыть парадигму', cases: ['Им.', 'Род.', 'Дат.', 'Вин.', 'Зват.'], sg: 'Ед. ч.', pl: 'Мн. ч.', du: 'Дв. ч.', recon: 'Серым — формы, которых нет в корпусе; они восстановлены по образцу.',
    fs: 'Размер шрифта', fsDn: 'Мельче', fsUp: 'Крупнее',
    marks: 'Обозначение причастий и инфинитивов', ptc: 'Причастия', inf: 'Инфинитивы', sty: { bi: 'жирный курсив', it: 'курсив', dot: 'пунктир снизу', dash: 'штрихи снизу', wavy: 'волна снизу', dbl: 'двойная линия', over: 'линия сверху', box: 'рамка', strike: 'зачёркивание' },
    bm: 'Закладка', bm_set: w => `Закладка сохранена: ${w}`, bm_del: 'Закладка убрана', bm_cont: 'Продолжить чтение', back: '← Библиотека', tense: { P: 'Настоящее', I: 'Имперфект', F: 'Будущее', A: 'Аорист', X: 'Перфект', Y: 'Плюсквамперфект' },
    trans: 'Перевод', none: 'Нет', en: 'Английский', ru: 'Русский', ka: 'Грузинский', ru_soon: 'Русский (скоро)', en_soon: 'Английский (готовится)',
    vocab: 'Слова страницы', vocab_h: p => `Слова на этой странице (${p})`,
    times: n => `${n}× в этом тексте`, same: 'Отметить все формы на странице', unsame: 'Снять отметки',
    prev: '←', next: '→', loading: 'Загрузка текста…', failed: 'Не удалось загрузить текст.',
    tab_study: 'Учебные материалы', tab_texts: 'Тексты', parts: n => `${n} части`,
    units: { book: n => `${n} ${plRu(n, 'книга', 'книги', 'книг')}`, chapter: n => `${n} ${plRu(n, 'глава', 'главы', 'глав')}`, section: n => `${n} ${plRu(n, 'параграф', 'параграфа', 'параграфов')}` },
    book: 'Книга', books_ready: n => n === 1 ? 'Доступна книга I' : `Доступны книги I–${ROMAN[n]}`,
    mtp: "Греческий текст предоставлен Modern Translation Project и используется с разрешения (Greek text provided by the Modern Translation Project and used with permission). https://moderntranslationproject.com/plato/ Материалы Modern Translation Project не подпадают под лицензию GPL-3.0 нашего проекта.",
    legend: {
      crito: 'Русский перевод: М. С. Соловьёв. Творения Платона, т. II. Москва, издание К. Т. Солдатенкова, 1903, с. 343–359; общественное достояние. Набран по изображениям печатных страниц: слова, их порядок и пунктуация сохранены, осовременена только орфография и исправлено несколько явных опечаток.',
      apology: 'Текст, леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0) на основе Perseus Digital Library. Английский перевод: H. N. Fowler (1914), Perseus, CC BY-SA. Русский перевод: М. С. Соловьёв. Творения Платона, т. II. Москва, издание К. Т. Солдатенкова, 1903, с. 291–323; общественное достояние. Набран по изображениям печатных страниц: слова, их порядок и пунктуация сохранены, осовременена только орфография и исправлено несколько явных опечаток. Грузинский перевод: Леван Бердзенишвили, публикуется с разрешения переводчика. Значения: словарь Greek Study App (J. Jansen) и составленные для этого сайта.',
      anabasis: 'Текст: Perseus Digital Library. Леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0), исправленный по размеченному вручную корпусу В. Горман. Английский перевод: C. L. Brownson (1921–1922), Perseus, CC BY-SA. Русский перевод: экспериментальный, выполнен для этого сайта непосредственно с греческого; возможны ошибки. Значения: словарь Greek Study App (J. Jansen) и составленные для этого сайта. Грузинский перевод: экспериментальный, сделан для этого сайта прямо с греческого; возможны ошибки.',
      cyropaedia: 'Текст: Perseus Digital Library. Леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0); книга I — по ручной разметке Ванессы Б. Горман, остальные размечены автоматически и вручную не проверялись, поэтому возможны отдельные ошибки. Английский перевод: Walter Miller (1914), Perseus, CC BY-SA. Русский перевод: Г. А. Янчевецкий (Киев, 1878; общественное достояние), переписан со скана Internet Archive в современной орфографии, без примечаний переводчика. Грузинский перевод: экспериментальный, сделан для этого сайта прямо с греческого. Значения слов: словарь Greek Study App (J. Jansen) и написанные для этого сайта.',
      memorabilia: 'Текст: Perseus Digital Library. Леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0), размечено вручную. Русский и грузинский переводы: экспериментальные, сделаны для этого сайта прямо с греческого; возможны ошибки. Значения слов: словарь Greek Study App (J. Jansen) и написанные для этого сайта.',
      xapology: "Текст: Perseus Digital Library. Леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0), разметка автоматическая, проверена для этого сайта по параграфам. Русский и грузинский переводы: экспериментальные, сделаны для этого сайта прямо с греческого; возможны ошибки. Значения слов: словарь Greek Study App (J. Jansen) и написанные для этого сайта.",
      symposium: "Текст: Perseus Digital Library. Леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0), по размеченному вручную трибанку В. Горман. Русский и грузинский переводы: экспериментальные, сделаны для этого сайта прямо с греческого; возможны ошибки. Значения слов: словарь Greek Study App (J. Jansen) и написанные для этого сайта.",
      oeconomicus: "Текст: Perseus Digital Library. Леммы и разбор: корпус GLAUx (A. Keersmaekers, CC BY-SA 4.0), разметка автоматическая, проверена для этого сайта по параграфам. Русский и грузинский переводы: экспериментальные, сделаны для этого сайта прямо с греческого; возможны ошибки. Значения слов: словарь Greek Study App (J. Jansen) и написанные для этого сайта.",
    },
    foot: 'Открытый проект. Исправления приветствуются на GitHub.',
  },
  ka: {
    tagline: 'ძველი ბერძნული, სიტყვა-სიტყვით', lib_h: 'იკითხეთ ძველბერძნულად, სიტყვა-სიტყვით',
    lib_p: 'დააჭირეთ ნებისმიერ სიტყვას და ნახავთ მის ლექსიკონურ ფორმას, მნიშვნელობასა და სრულ გრამატიკულ ანალიზს.',
    open: 'კითხვა', soon: 'მალე', how_h: 'როგორ ვიკითხოთ',
    how_p: 'ხაზგასმულია ზმნის პირიანი ფორმები; მიმღეობებსა და ინფინიტივებს საკუთარი აღნიშვნა აქვთ (ნაგულისხმევად მუქი დახრილი და წერტილოვანი ხაზი — შეგიძლიათ შეცვალოთ ⚙ ღილაკით). ფერი დროს აჩვენებს; ფერზე დაჭერით მას გამორთავთ. ყოველი მონაკვეთის ქვეშ შეგიძლიათ თარგმანის ჩვენება.',
    decl: ['', 'I ბრუნება', 'II ბრუნება', 'III ბრუნება'], decl_att: 'II ატიკური ბრუნება', like: 'როგორც', stem: 'ფუძე', gend: { m: 'მამრ.', f: 'მდედრ.', n: 'საშ.', mf: 'მამრ. ან მდედრ. სქ.' }, par: 'პარადიგმა', unpar: 'პარადიგმის დამალვა', cases: ['სახ.', 'ნათ.', 'მიც.', 'ბრალდ.', 'წოდ.'], sg: 'მხ.', pl: 'მრ.', du: 'ორობ.', recon: 'ნაცრისფრად — კორპუსში დაუდასტურებელი, ნიმუშით აღდგენილი ფორმები.',
    fs: 'შრიფტის ზომა', fsDn: 'უფრო პატარა', fsUp: 'უფრო დიდი',
    marks: 'მიმღეობებისა და ინფინიტივების აღნიშვნა', ptc: 'მიმღეობები', inf: 'ინფინიტივები', sty: { bi: 'მუქი დახრილი', it: 'დახრილი', dot: 'წერტილოვანი ხაზი', dash: 'წყვეტილი ხაზი', wavy: 'ტალღოვანი ხაზი', dbl: 'ორმაგი ხაზი', over: 'ხაზი ზემოთ', box: 'ჩარჩო', strike: 'გადახაზვა' },
    bm: 'სანიშნე', bm_set: w => `სანიშნე შენახულია: ${w}`, bm_del: 'სანიშნე წაშლილია', bm_cont: 'კითხვის გაგრძელება', back: '← ბიბლიოთეკა', tense: { P: 'აწმყო', I: 'იმპერფექტი', F: 'მყოფადი', A: 'აორისტი', X: 'პერფექტი', Y: 'პლუსკვამპერფექტი' },
    trans: 'თარგმანი', none: 'არა', en: 'ინგლისური', ru: 'რუსული', ka: 'ქართული', ru_soon: 'რუსული (მალე)', en_soon: 'ინგლისური (მზადდება)',
    vocab: 'გვერდის ლექსიკა', vocab_h: p => `ამ გვერდის სიტყვები (${p})`,
    times: n => `${n}-ჯერ ამ ტექსტში`, same: 'ამ გვერდზე ყველა ფორმის მონიშვნა', unsame: 'მონიშვნის მოხსნა',
    prev: '←', next: '→', loading: 'ტექსტი იტვირთება…', failed: 'ტექსტის ჩატვირთვა ვერ მოხერხდა.',
    tab_study: 'სასწავლო მასალა', tab_texts: 'ტექსტები', parts: n => `${n} ნაწილი`,
    units: { book: n => `${n} წიგნი`, chapter: n => `${n} თავი`, section: n => `${n} პარაგრაფი` },
    book: 'წიგნი', books_ready: n => n === 1 ? 'ხელმისაწვდომია I წიგნი' : `ხელმისაწვდომია I–${ROMAN[n]} წიგნები`,
    mtp: "ბერძნული ტექსტი მოწოდებულია Modern Translation Project-ის მიერ და გამოიყენება ნებართვით (Greek text provided by the Modern Translation Project and used with permission). https://moderntranslationproject.com/plato/ Modern Translation Project-ის მასალებზე ჩვენი პროექტის GPL-3.0 ლიცენზია არ ვრცელდება.",
    legend: {
      crito: 'რუსული თარგმანი: მ. სოლოვიოვი, „Творения Платона“ (პლატონის თხზულებანი), ტ. II, მოსკოვი, კ. სოლდატენკოვის გამოცემა, 1903, გვ. 343–359; საზოგადოებრივი საკუთრება. აკრეფილია ნაბეჭდი გვერდების გამოსახულებებიდან: სიტყვები, მათი რიგი და პუნქტუაცია დაცულია, გათანამედროვებულია მხოლოდ მართლწერა და გასწორებულია რამდენიმე აშკარა ბეჭდვითი შეცდომა.',
      apology: 'ტექსტი, ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0), Perseus Digital Library-ის საფუძველზე. ინგლისური თარგმანი: H. N. Fowler (1914), Perseus, CC BY-SA. რუსული თარგმანი: მ. სოლოვიოვი, „Творения Платона“ (პლატონის თხზულებანი), ტ. II, მოსკოვი, კ. სოლდატენკოვის გამოცემა, 1903, გვ. 291–323; საზოგადოებრივი საკუთრება. აკრეფილია ნაბეჭდი გვერდების გამოსახულებებიდან: სიტყვები, მათი რიგი და პუნქტუაცია დაცულია, გათანამედროვებულია მხოლოდ მართლწერა და გასწორებულია რამდენიმე აშკარა ბეჭდვითი შეცდომა. ქართული თარგმანი: ლევან ბერძენიშვილი, ქვეყნდება მთარგმნელის ნებართვით. მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის შედგენილი.',
      anabasis: 'ტექსტი: Perseus Digital Library. ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0), შესწორებული ვ. გორმანის ხელით შემოწმებული კორპუსით. ინგლისური თარგმანი: C. L. Brownson (1921–1922), Perseus, CC BY-SA. რუსული თარგმანი: ექსპერიმენტული, შესრულებულია ამ საიტისთვის უშუალოდ ბერძნულიდან; შესაძლოა შეიცავდეს შეცდომებს. მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის შედგენილი. ქართული თარგმანი: ექსპერიმენტული, ამ საიტისთვის პირდაპირ ბერძნულიდან შესრულებული; შესაძლებელია შეცდომები.',
      cyropaedia: 'ტექსტი: Perseus Digital Library. ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0); I წიგნი — ვანესა ბ. გორმანის ხელით შესრულებული ანალიზის მიხედვით, დანარჩენი ავტომატურია და ხელით არ შემოწმებულა, ამიტომ შესაძლებელია ცალკეული შეცდომები. ინგლისური თარგმანი: Walter Miller (1914), Perseus, CC BY-SA. რუსული თარგმანი: გ. ა. იანჩევეცკი (კიევი, 1878; საზოგადოებრივი საკუთრება), Internet Archive-ის სკანიდან გადაწერილი თანამედროვე ორთოგრაფიით, მთარგმნელის შენიშვნების გარეშე. ქართული თარგმანი: ექსპერიმენტული, ამ საიტისთვის შესრულებული პირდაპირ ბერძნულიდან. სიტყვების მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის დაწერილი.',
      memorabilia: 'ტექსტი: Perseus Digital Library. ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0), ხელით მონიშნული. რუსული და ქართული თარგმანები: ექსპერიმენტული, ამ საიტისთვის შესრულებული პირდაპირ ბერძნულიდან; შესაძლებელია შეცდომები. სიტყვების მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის დაწერილი.',
      xapology: "ტექსტი: Perseus Digital Library. ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0), ავტომატური, ამ საიტისთვის პარაგრაფების მიხედვით შემოწმებული. რუსული და ქართული თარგმანები: ექსპერიმენტული, ამ საიტისთვის შესრულებული პირდაპირ ბერძნულიდან; შესაძლებელია შეცდომები. სიტყვების მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის დაწერილი.",
      symposium: "ტექსტი: Perseus Digital Library. ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0), ვ. გორმანის ხელით მონიშნული ტრიბანკის მიხედვით. რუსული და ქართული თარგმანები: ექსპერიმენტული, ამ საიტისთვის შესრულებული პირდაპირ ბერძნულიდან; შესაძლებელია შეცდომები. სიტყვების მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის დაწერილი.",
      oeconomicus: "ტექსტი: Perseus Digital Library. ლემები და ანალიზი: კორპუსი GLAUx (A. Keersmaekers, CC BY-SA 4.0), ავტომატური, ამ საიტისთვის პარაგრაფების მიხედვით შემოწმებული. რუსული და ქართული თარგმანები: ექსპერიმენტული, ამ საიტისთვის შესრულებული პირდაპირ ბერძნულიდან; შესაძლებელია შეცდომები. სიტყვების მნიშვნელობები: Greek Study App-ის ლექსიკონი (J. Jansen) და ამ საიტისთვის დაწერილი.",
    },
    foot: 'ღია პროექტი. შესწორებებს სიამოვნებით მივიღებთ GitHub-ზე.',
  },
};
const STY = ['bi', 'it', 'dot', 'dash', 'wavy', 'dbl', 'over', 'box', 'strike'];
const TENSES = ['P', 'I', 'F', 'A', 'X', 'Y'];

// ---------- state ----------
const S = { lang: 'en', tr: 'none', dict: { chd: 1, wsm: 1, krs: 1, lsj: 1 }, on: { P: 1, I: 1, F: 1, A: 1, X: 1, Y: 1 }, vocab: false, last: {}, ptc: 'bi', inf: 'dot', fs: 0.9, bm: null, bms: null };
try { Object.assign(S, JSON.parse(localStorage.getItem('anagnosis') || '{}')); } catch (e) {}
S.dict = Object.assign({ chd: 1, wsm: 1, krs: 1, lsj: 1 }, S.dict || {});
const DICTS = [['chd', { ru: 'Черный', en: 'Cherny (Russian)', ka: 'ჩერნი (რუს.)' }], ['wsm', { ru: 'Вейсман', en: 'Weisman (Russian)', ka: 'ვეისმანი (რუს.)' }],
  ['krs', { ru: 'Краузе (Гомер)', en: 'Krause, Homer (Russian)', ka: 'კრაუზე, ჰომეროსი (რუს.)' }], ['lsj', { ru: 'LSJ (англ., сокращённо, Perseus)', en: 'LSJ (English, abridged, Perseus)', ka: 'LSJ (ინგლ., შემოკლებით, Perseus)' }]];
const DICTL = { ru: 'Словари', en: 'Dictionaries', ka: 'ლექსიკონები' };
// ---------- reading ruler: a band across the window, its lower edge above the line one reads; off until asked for ----------
const rulerRoom = () => [Math.max(0, document.querySelector('.bar')?.getBoundingClientRect().bottom || 0), innerHeight - 60];   // under the controls, above the lower edge
function rulerAt(y, keep) { const r = $('rule'), [a, b] = rulerRoom(); y = Math.round(Math.max(a, Math.min(b, y)));
  r.style.top = y + 'px'; r.setAttribute('aria-valuemin', Math.round(a)); r.setAttribute('aria-valuemax', b); r.setAttribute('aria-valuenow', y); if (keep) { S.rulerY = y; save(); } return y; }
function rulerShow() {
  const on = !!S.ruler && document.body.classList.contains('reading'); let r = $('rule');
  if (!on) { if (r) r.hidden = true; return; }
  if (!r) {
    r = document.createElement('div'); r.id = 'rule'; r.tabIndex = 0; r.setAttribute('role', 'slider'); r.setAttribute('aria-orientation', 'vertical'); document.body.append(r); let d = null;
    r.addEventListener('pointerdown', e => { d = e.clientY - r.getBoundingClientRect().top; r.setPointerCapture(e.pointerId); });
    r.addEventListener('touchmove', e => e.preventDefault(), { passive: false });   // or the browser takes a quick move for a flick of the page and swallows the next tap
    r.addEventListener('pointermove', e => { if (d !== null) rulerAt(e.clientY - d); });
    const end = () => { if (d !== null) { d = null; rulerAt(r.getBoundingClientRect().top, true); } }; r.addEventListener('pointerup', end); r.addEventListener('pointercancel', end);
    r.addEventListener('keydown', e => { const s = { ArrowUp: -8, ArrowDown: 8, PageUp: -80, PageDown: 80 }[e.key]; if (s) { e.preventDefault(); e.stopPropagation(); rulerAt(r.getBoundingClientRect().top + s, true); } });
    const again = () => { if (!r.hidden) rulerAt(S.rulerY ?? innerHeight * .4); }; addEventListener('resize', again); addEventListener('scroll', again, { passive: true });
  }
  r.hidden = false; r.setAttribute('aria-label', ux().rulerT); r.title = ux().rulerT; rulerAt(S.rulerY ?? innerHeight * .4);
}
const save = () => { try { localStorage.setItem('anagnosis', JSON.stringify(S)); } catch (e) {} };
const cache = {};
let D = null, text = null, book = null, page = null, sel = null, sameLem = null, sameVox = '';   // sameVox: of a verb with two words (VOX) only the one that was tapped

const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
if (!T[S.lang]) S.lang = 'en';
if (!['bi','it','dot','dash','wavy','dbl','over','box','strike'].includes(S.ptc)) S.ptc = 'bi';
if (!(S.fs >= 0.7 && S.fs <= 2)) S.fs = 0.9;   // a little smaller by default (B. Crowell's review); a saved size is kept
document.documentElement.style.setProperty('--fs', S.fs);
if (!['bi','it','dot','dash','wavy','dbl','over','box','strike'].includes(S.inf)) S.inf = 'dot';
const t = () => T[S.lang] || T.en;
const ready = x => !!(x.file || x.books);
const nBooks = x => x.books ? Object.keys(x.books).length : 0;
// hash for a place in a text: #apology-17, #anabasis-1-3
const href = (x, b, p) => '#' + x.id + (x.books ? `-${b}` : '') + (p ? `-${p}` : '');
const SCANS = { crito: 'https://archive.org/details/2-1903', apology: 'https://archive.org/details/2-1903' };   // scan of the printed edition a translation was typed from (owner's instruction, December 23, 2026: the only external link of the reader)
const MTP_TEXTS = new Set(['apology', 'euthyphro', 'crito', 'phaedo', 'alcibiades', 'hippiasmajor', 'laches', 'charmides', 'ion', 'protagoras', 'meno', 'gorgias', 'phaedrus', 'psymposium', 'theaetetus', 'sophist', 'statesman', 'parmenides']);   // Greek checked with the Modern Translation Project corpus (DATA_SOURCES.md)
const STEPH = () => D.scheme !== 'section';
const secKey = (p, vs) => STEPH() ? p + 'abcde'[vs - 1] : `${p}.${vs}`;

// ---------- language ----------
function setLang(l) {
  S.lang = l; save();
  document.documentElement.lang = l;
  document.querySelectorAll('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === l));
  $('tagline').textContent = t().tagline;
  $('foot').innerHTML = `${esc(t().foot)} <a href="#sources">${esc((SRCP[S.lang] || SRCP.en).h)}</a>`;
  hide(); route();
}

// ---------- library ----------
const shelfTab = () => S.tab === 'study' ? 'study' : 'texts';
// the tab "Texts" is a contents list: both authors on one page, a row for every work (icon, titles, extent)
const AUTHGR = { Plato: 'Πλάτων', Xenophon: 'Ξενοφῶν Ἀθηναῖος' };
const AUTHN = { Xenophon: { en: 'Xenophon of Athens', ru: 'Ксенофонт Афинский', ka: 'ქსენოფონტ ათენელი' } };
// Russian form of a counted noun: 1 книга, 2 книги, 5 книг, 11 книг, 21 книга
const plRu = (n, one, few, many) => n % 10 === 1 && n % 100 !== 11 ? one : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? few : many;
const AUTHX = { en: { works: n => `${n} ${n === 1 ? 'work' : 'works'}` }, ru: { works: n => `${n} ${plRu(n, 'сочинение', 'сочинения', 'сочинений')}` }, ka: { works: n => `${n} თხზულება` } };
// what a row shows on the right: the Stephanus range (x.range), the number of books, or of chapters or sections (x.n, counted in x.unit)
const extent = x => { const u = x.unit && t().units[x.unit.en.toLowerCase()]; return x.range || (x.books ? t().units.book(nBooks(x)) : x.n && u ? u(x.n) : ''); };
const ico = id => typeof icon === 'function' ? icon(id) : '<svg class="ic" aria-hidden="true"></svg>';   // js/icons.js did not arrive: an empty place, the list stays
function toc() {
  const X = AUTHX[S.lang] || AUTHX.en;
  const au = [...new Set(TEXTS.filter(x => !x.study).map(x => x.author.en))];
  return `<div class="tocs">${au.map(a => { const ws = TEXTS.filter(x => !x.study && x.author.en === a), x = ws[0];
    return `<section class="toc"><h2>${esc(AUTHGR[a] || x.author[S.lang])}</h2>
      <p class="tocsub"><span>${esc((AUTHN[a] || x.author)[S.lang])}</span><span>${esc(X.works(ws.length))}</span></p>
      <div class="toclist">${ws.map(w => `<a class="tocrow${ready(w) ? '' : ' soon'}" href="${href(w, 1)}">${ico(w.id)}<span class="tt"><b>${esc(w.gr.replace(/\s*\[.*\]$/, ''))}</b><span>${esc(w.title[S.lang])}</span></span><span class="ext">${esc(ready(w) ? extent(w) : t().soon)}</span></a>`).join('')}</div></section>`; }).join('')}</div>`;
}
// a card of the tab "Study materials": icon, the title in the interface language, the Greek name under it, then author and note
const studyCard = (id, to, title, gr, author, meta, tag, cls) => `<a class="book${cls}" href="${to}">
      <div class="bkh">${ico(id)}<div><div class="ti">${esc(title)}</div><div class="grs">${esc(gr)}</div></div></div>
      ${author ? `<div class="au">${esc(author)}</div>` : ''}${meta ? `<div class="meta">${esc(meta)}</div>` : ''}
      <span class="tag">${esc(tag)}</span></a>`;
function library() {
  D = null; text = null;
  document.title = 'Anagnosis: Greek reader';
  bmButton();
  const bms = bmList();
  $('app').innerHTML = `<div class="wrap">
    <section class="hero"><h1>${esc(t().lib_h)}</h1><p>${esc(t().lib_p)}</p></section>
    ${bms.length ? `<div class="conts">${bms.map(([x, m]) => `<a class="cont" href="${href(x, m.book, m.page)}">${BM_SVG}<span><b>${esc(t().bm_cont)}</b><br>${esc(x.author[S.lang])}, ${esc(x.title[S.lang])} ${esc(bmWhere(m))}</span></a>`).join('')}</div>` : ''}
    <nav class="tabs" role="tablist">${['texts', 'study'].map(k => `<button role="tab" data-tab="${k}" aria-selected="${shelfTab() === k}">${esc(t()['tab_' + k])}</button>`).join('')}</nav>
    ${shelfTab() === 'texts' ? toc() : `<div class="shelf">${TEXTS.filter(x => x.study).map(x => studyCard(x.id, href(x, 1), x.title[S.lang], x.gr, x.author[S.lang], x.note ? x.note[S.lang] : x.books ? t().books_ready(nBooks(x)) : '', ready(x) ? t().open : t().soon, ready(x) ? '' : ' soon')).join('')}${
      studyCard('lexicon', '#lexicon', LEXT[S.lang].h, 'Λεξικόν', '', LEXT[S.lang].note, LEXT[S.lang].open, ' lexb')}${
      studyCard('luo', '#luo', (PART[S.lang] || PART.en).h, 'Συζυγία ῥήματος', '', (PART[S.lang] || PART.en).card, LEXT[S.lang].open, ' lexb')}${
      studyCard('syntax', '#syntax', SYNT[S.lang].h, 'Συντακτικά', '', SYNT[S.lang].note, LEXT[S.lang].open, ' lexb')}</div>`}
    <section class="howto"><h2>${esc(t().how_h)}</h2><p>${esc(t().how_p)}</p></section></div>`;
}

// ---------- reader ----------
// ---------- the dialogue as a vase painting (vase/<text>.html): a small turning amphora (js/amphora.js) in the top bar, left of the
// language switcher, shown only inside a text with `vase` in TEXTS; it opens the vase painting at the page being read.
// If the amphora cannot be painted (its program or its picture did not arrive), a plain outline of it stands there instead (.plain).
const VASE = { en: 'Read the dialogue as a vase painting', ru: 'Прочитать диалог в формате вазописи', ka: 'წაიკითხეთ დიალოგი ლარნაკის მხატვრობის სახით' };
function vaseSwitch() {
  const x = text && text.vase ? text : null; let a = document.querySelector('.top .vasesw');
  if (a && (!x || a.dataset.id !== x.id)) { a.remove(); a = null; }
  if (!x) return;
  if (!a) {
    a = document.createElement('a'); a.className = 'vasesw'; a.dataset.id = x.id;
    a.innerHTML = `<canvas data-skin="img/vase/${x.id}.webp?v=c1798577465" width="150" height="200" aria-hidden="true"></canvas>`;
    document.querySelector('.top .lang').before(a);
    const cv = a.firstChild, plain = () => { let ok = 0; try { ok = cv.getContext('2d').getImageData(cv.width >> 1, cv.height >> 1, 1, 1).data[3]; } catch (e) {} a.classList.toggle('plain', !ok); };
    if (window.amphora) amphora(cv).then(plain, plain); else plain();
  }
  const V = VASE[S.lang] || VASE.en; a.href = `vase/${x.id}.html#${page}`; a.title = V; a.setAttribute('aria-label', V);
}

// verbs whose middle is a word of its own: διαλέγω "sort", διαλέγομαι "converse" (data/voice.json from tools/voice_heads.tsv: lemma -> { a, m: [headword, en, ru, ka] }). The lemma of the texts, the dictionaries and
// the parse stay what they are; the voice of the parse says which word is shown, and every form of such a verb has been read for it (tools/voice_uses.py)
let VOX = {}, SNS = { s: {}, x: {} }, VOXP = null;   // SNS: the sense chosen for each place, whatever its voice (data/senses.json, tools/senses.py): two bearers of a name; it comes before the rule by voice
const loadVox = () => VOXP || (VOXP = Promise.all(['voice', 'senses'].map(f => fetch(`data/${f}.json?v=c1798577465`).then(r => r.json()).catch(() => null))).then(d => { if (d[0]) VOX = d[0]; if (d[1]) SNS = d[1]; if (!d[0] || !d[1]) VOXP = null; }));
// the word shown for a form: { v: a, m or the letter of the sense, w: [headword, en, ru, ka], t: groups of its table (a, m, * all, - none), o: the other words of the lemma, k: chosen by place }
const voxOf = (lem, parse, id) => {
  const q = SNS.s[lem]; if (q) { const v = (SNS.x[D && D.f] || {})[id]; return q[v] ? { v, w: q[v], t: q[v][4], o: Object.keys(q).filter(k => k !== v).map(k => ({ w: q[k], t: q[k][4] })), k: 1 } : null; }
  const v = VOX[lem] && (/\bactive\b/.test(parse) ? 'a' : /middle|passive/.test(parse) ? 'm' : ''), u = v === 'a' ? 'm' : 'a'; return v ? { v, w: VOX[lem][v], t: v, o: [{ w: VOX[lem][u], t: u }] } : null; };
// a place the readers left open: { p: the senses they named, likelier first when it is one, all: every sense }
const senseOpen = (lem, id) => { const q = SNS.s[lem], v = q && (SNS.x[D && D.f] || {})[id]; if (!v || v[0] !== '?') return null; const a = v.slice(1).split('').filter(k => q[k]); return { one: a.length === 1, all: [...a, ...Object.keys(q).filter(k => !a.includes(k))].map(k => q[k]) }; };
const isName = w => /^\p{Lu}/u.test(w[0]);   // senses.tsv: the bearers of a name have a capital, the senses of a word have not
const voxAt = i => { const w = D.W[i]; return voxOf(D.L[w[1]][0], D.P[w[2]][0], i + 1); };
const voxN = (l, v) => D.W.reduce((n, w, i) => n + (w[1] === l && (voxAt(i) || {}).v === v ? 1 : 0), 0);   // how often the text has this word
const voxGl = w => { const g = glossLang(); return g === 'ru' ? w[2] : g === 'ka' ? w[3] : w[1]; };
const VOXT = {
  en: { on: 'Which bearer of the name is meant here is not established; possible:', os: 'The sense at this place is not established; possible:', ol: 'more likely', m: 'Middle (deponent) of', a: 'Active; the middle is a word of its own:', p: 'Aorist passive in form, not in meaning.', l: ['Middle of', 'Middle, a word of its own'], n: 'Another bearer of the name:', s: 'In another sense:' },
  ru: { on: 'Кто из носителей имени здесь имеется в виду, не установлено; возможны:', os: 'Значение в этом месте не установлено; возможны:', ol: 'вероятнее', m: 'Средний (отложительный) залог глагола', a: 'Действительный залог; средний — отдельное слово:', p: 'Аорист страдательный по форме, но не по значению.', l: ['Средний залог глагола', 'Средний залог, отдельное слово'], n: 'Другое лицо с этим именем:', s: 'В другом значении:' },
  ka: { on: 'აქ სახელის რომელი მატარებელი იგულისხმება, დაუდგენელია; შესაძლოა:', os: 'მნიშვნელობა ამ ადგილას დაუდგენელია; შესაძლოა:', ol: 'უფრო სავარაუდოა', m: 'საშუალი (დეპონენტური) გვარი ზმნისა', a: 'მოქმედებითი გვარი; საშუალი ცალკე სიტყვაა:', p: 'ფორმით ვნებითი აორისტი, მნიშვნელობით — არა.', l: ['საშუალი გვარი ზმნისა', 'საშუალი გვარი, ცალკე სიტყვა'], n: 'ამ სახელის სხვა მატარებელი:', s: 'სხვა მნიშვნელობით:' } };
// the groups of the table that belong to one of the two words: the active ones, or middle and passive together (διαλέξομαι, διελέχθην, διείλεγμαι)
const VOXV = new WeakMap();
function voxTable(V, v) {
  if (!V || v === '*' || v === '-') return V; if (!VOXV.has(V)) VOXV.set(V, {}); const c = VOXV.get(V);
  if (!c[v]) { c[v] = Object.fromEntries(Object.entries(V).filter(([k]) => !/^[pifarlt][isomnp][amp]/.test(k) || (k[2] === 'a') === (v === 'a'))); if (VBY.has(V)) VBY.set(c[v], VBY.get(V).map(B => voxTable(B, v))); }   // a by-form stays with its table
  return c[v];
}
async function reader(id, b, pg) {
  const x = TEXTS.find(a => a.id === id && ready(a));
  if (!x) { location.hash = ''; return; }
  const last = S.last[id] || {};
  if (x.books) {
    if (!x.books[b]) b = x.books[last.book] ? last.book : +Object.keys(x.books)[0];
  } else b = null;
  const file = x.books ? x.books[b] : x.file;
  if (!cache[file]) {
    $('app').innerHTML = `<p class="wrap empty">${esc(t().loading)}</p>`;
    try { cache[file] = await (await fetch(file + '?v=c1798577465')).json(); }
    catch (e) { $('app').innerHTML = `<p class="wrap empty">${esc(t().failed)}</p>`; return; }
  }
  await loadVox();   // also for a text the page of a participle has fetched already (ptcTr)
  D = cache[file]; D.f = file.replace(/^data\/|\.json$/g, ''); text = x; book = b;
  const pages = D.pages.map(p => p[0]);
  page = pages.includes(pg) ? pg : (last.book === b && pages.includes(last.page) ? last.page : pages[0]);
  S.last[id] = { book: b, page }; save();
  const where = x.books ? `${ROMAN[b]}.${page}` : `${page}`;
  document.title = `${x.title[S.lang]} ${where} · Anagnosis`;
  const hasRu = Object.keys(D.tr.ru || {}).length > 0, hasEn = Object.keys(D.tr.en || {}).length > 0, hasKa = Object.keys(D.tr.ka || {}).length > 0, hasRu2 = Object.keys(D.tr.ru2 || {}).length > 0;
  const bookNav = x.books ? `<nav class="pages books" aria-label="${esc(t().book)}">${Array.from({ length: x.nbooks }, (_, i) => i + 1)
    .map(n => `<button data-b="${n}" aria-current="${n === b}" ${x.books[n] ? '' : 'disabled'}>${esc(x.bookNames ? x.bookNames[n][S.lang] : t().book + ' ' + ROMAN[n])}</button>`).join('')}</nav>` : '';
  $('app').innerHTML = `
    <div class="bar${S.fold ? ' folded' : ''}"><div class="wrap">
      <div class="title"><a href="#">${esc(t().back)}</a><button class="fold" id="fold" aria-expanded="${!S.fold}" title="${esc(S.fold ? ux().unfold : ux().fold)}" aria-label="${esc(S.fold ? ux().unfold : ux().fold)}">${S.fold ? '▸' : '▾'}</button><h1>${esc(x.author[S.lang])}, ${esc(x.title[S.lang])}${x.books ? ' · ' + (x.bookNames ? x.bookNames[b][S.lang] : ROMAN[b]) : ''}</h1></div>
      ${bookNav}
      <nav class="pages" aria-label="${esc(x.unit[S.lang])}">${pages.map(p => `<button data-p="${p}" aria-current="${p === page}">${p}</button>`).join('')}</nav>
      <div class="ctrl">
        <div class="key" role="group">${TENSES.map(k => `<button class="T${k}" data-t="${k}" aria-pressed="${!!S.on[k]}"><i></i>${esc(t().tense[k])}</button>`).join('')}${D.R ? rlLegend() : ''}<span class="gearw"><button class="gear" id="gear" aria-expanded="false" title="${esc(t().marks)}" aria-label="${esc(t().marks)}">⚙</button><div class="marks" id="marks" hidden><div><span class="fsl">${esc(t().fs)}</span><div class="fsrow"><button id="fsdn" aria-label="${esc(t().fsDn)}" title="${esc(t().fsDn)}"><small>A</small>−</button><span id="fsv">${Math.round(S.fs * 100)}%</span><button id="fsup" aria-label="${esc(t().fsUp)}" title="${esc(t().fsUp)}">A+</button></div></div><div><label for="mptc">${esc(t().ptc)}</label><select id="mptc">${STY.map(k => `<option value="${k}" ${S.ptc === k ? 'selected' : ''}>${esc(t().sty[k])}</option>`).join('')}</select></div><div><label for="minf">${esc(t().inf)}</label><select id="minf">${STY.map(k => `<option value="${k}" ${S.inf === k ? 'selected' : ''}>${esc(t().sty[k])}</option>`).join('')}</select></div><div><label for="mgll">${esc(ux().gll)}</label><select id="mgll">${[['auto', ux().auto], ['en', 'English'], ['ru', 'Русский'], ['ka', 'ქართული']].map(([k, n]) => `<option value="${k}" ${(S.gll || 'auto') === k ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select></div><div><label class="dck"><input type="checkbox" id="mcol" ${S.nocol ? '' : 'checked'}> ${esc(ux().col)}</label></div><div class="ornset"><label class="dck"><input type="checkbox" id="morn" ${S.ornOff ? '' : 'checked'}> ${esc(ux().orn)}</label><label class="dck"><input type="checkbox" id="morm" ${S.ornStill ? '' : 'checked'}${S.ornOff ? ' disabled' : ''}> ${esc(ux().ornm)}</label></div></div></span><label class="rulerl"><input type="checkbox" id="ruler" ${S.ruler ? 'checked' : ''}> ${esc(ux().ruler)}</label></div>
        <div class="opts">
          <label for="tr" ${x.study ? 'hidden' : ''}>${esc(t().trans)}</label>
          <select id="tr" ${x.study ? 'hidden' : ''}><option value="none">${esc(t().none)}</option><option value="en" ${hasEn ? '' : 'disabled'}>${esc(!hasEn && !x.study ? t().en_soon : x.enLabel ? x.enLabel[S.lang] : t().en)}</option>
            <option value="ru" ${hasRu ? '' : 'disabled'}>${esc(hasRu ? (x.ruLabel ? x.ruLabel[S.lang] : t().ru) : t().ru_soon)}</option>${hasRu2 ? `<option value="ru2">${esc(x.ru2Label ? x.ru2Label[S.lang] : t().ru)}</option>` : ''}${hasKa ? `<option value="ka">${esc(x.kaLabel ? x.kaLabel[S.lang] : t().ka)}</option>` : ''}</select>
          <button class="btn" id="vb" aria-pressed="${S.vocab}">${esc(t().vocab)}</button>
          <button class="btn" id="sxb" aria-pressed="${!!S.syn}" title="${esc((SXL[S.lang] || SXL.en).tip)}">${esc((SXL[S.lang] || SXL.en).btn)}</button>${D.R ? `<button class="btn" id="rlb" aria-pressed="${!!S.rl}" title="${esc((RLB[S.lang] || RLB.en).tip)}">${esc((RLB[S.lang] || RLB.en).btn)}</button>` : ''}
          <span class="gearw dictw"><button class="btn" id="dictb" aria-expanded="false">${esc(DICTL[S.lang] || DICTL.en)}</button><div class="marks dicts" id="dicts" hidden>${DICTS.map(([k, n]) => `<label class="dck"><input type="checkbox" data-dict="${k}" ${S.dict[k] ? 'checked' : ''}> ${esc(n[S.lang] || n.en)}</label>`).join('')}</div></span>
        </div>
      </div>
    </div></div>
    <main class="read wrap ptc-${S.ptc} inf-${S.inf}${S.nocol ? ' nocol' : ''}" id="text" style="--fs:${S.fs}"></main>`;
  $('tr').value = (S.tr === 'ru' && !hasRu) || (S.tr === 'en' && !hasEn) || (S.tr === 'ka' && !hasKa) ? 'none' : S.tr === 'ru2' && !hasRu2 ? (hasRu ? 'ru' : 'none') : S.tr;
  renderText();
  document.querySelectorAll('.pages [aria-current=true]').forEach(c => c.scrollIntoView({ inline: 'center', block: 'nearest' }));
  bmButton();
  if (bmJump) { bmJump = false; if (bmHere()) bmScrollSoon(); }
}

// ---------- bookmark ----------
// One bookmark per text, kept in the browser (localStorage): S.bms[id] = { id, book, page, key, t }.
// Setting a bookmark in one text never touches the bookmarks of the others.
// The red ribbon saves the section at the top of the screen; opening the site in a new tab returns there (a refresh of the library does not).
const BM_SVG = '<svg viewBox="0 0 24 36" aria-hidden="true"><path d="M1 0h22v34l-11-8-11 8z"/></svg>';
let bmJump = false, toastT = 0;
const bmWhere = m => { const x = TEXTS.find(a => a.id === m.id); return x && x.books ? `${ROMAN[m.book]}.${m.key}` : m.key; };
if (S.bm && !S.bms) S.bms = { [S.bm.id]: Object.assign({ t: 0 }, S.bm) };
if (!S.bms) S.bms = {};
delete S.bm;
const bmOf = () => text && S.bms[text.id];
const bmList = () => Object.values(S.bms).map(m => [TEXTS.find(a => a.id === m.id && ready(a)), m]).filter(p => p[0]).sort((a, b) => (b[1].t || 0) - (a[1].t || 0));
const bmHere = () => { const m = bmOf(); return !!(m && (m.book || null) === (book || null) && String(m.page) === String(page)); };
const barBottom = () => { const b = document.querySelector('.bar'); return b && getComputedStyle(b).position === 'sticky' ? Math.max(0, b.getBoundingClientRect().bottom) : 0; };
function bmButton() {
  const b = $('bm'); b.hidden = !text; document.body.classList.toggle('reading', !!text); rulerShow(); vaseSwitch(); bmPlace(); ornLater();
  b.setAttribute('aria-pressed', bmHere()); b.title = t().bm; b.setAttribute('aria-label', t().bm);
  document.querySelectorAll('.sec.bmk').forEach(e => e.classList.remove('bmk'));
  if (bmHere()) { const e = $('s' + bmOf().key); if (e) e.classList.add('bmk'); }
  if (window.CMP) window.CMP(text, book, page);
}
function bmScroll() {
  const m = bmOf(), e = m && $('s' + m.key);
  if (e) {
    const b = document.querySelector('.bar'), stuck = b && getComputedStyle(b).position === 'sticky' ? b.offsetHeight : 0;
    window.scrollTo({ top: Math.max(0, e.getBoundingClientRect().top + window.scrollY - stuck - 10) });
  }
}
// iPad browsers finish layout (fonts, margins, sticky bar) late and may reset the scroll after a page change:
// repeat the jump a few times during the first ~2 s, unless the reader has started scrolling by hand
function bmScrollSoon() {
  let stop = false; const off = () => { stop = true; };
  ['touchstart', 'wheel', 'keydown'].forEach(ev => addEventListener(ev, off, { once: true, passive: true }));
  const go = () => { if (!stop && bmHere()) bmScroll(); };
  [60, 250, 700, 1500, 2200].forEach(d => setTimeout(go, d));
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => setTimeout(go, 30));
}
function toast(msg) {
  const e = $('toast'); e.textContent = msg; e.classList.add('on');
  clearTimeout(toastT); toastT = setTimeout(() => e.classList.remove('on'), 2200);
}
function bmToggle() {
  if (!text) return;
  const top = barBottom() + 28, secs = [...document.querySelectorAll('#text .sec[id]')];
  const cur = secs.find(e => e.getBoundingClientRect().bottom > top) || secs[secs.length - 1];
  if (!cur) return;
  const key = cur.id.slice(1);
  if (bmHere() && bmOf().key === key) { delete S.bms[text.id]; save(); bmButton(); toast(t().bm_del); return; }
  S.bms[text.id] = { id: text.id, book, page, key, t: Date.now() }; save(); bmButton(); toast(t().bm_set(bmWhere(S.bms[text.id])));
}

function sectionHTML(txt, rng) {
  let out = '', cur = 0;
  const inner = /[\u0370-\u03FF\u1F00-\u1FFF][⟨\[⟩\]][\u0370-\u03FF\u1F00-\u1FFF]/.test(txt);   // letters added inside a word: Ἀγάθων⟨ος⟩, ⟨κατα⟩καινόντων are one word with one card
  for (let id = rng[0]; id <= rng[1]; id++) {
    const w = D.W[id - 1], f = w[0];
    if (f !== '[…]' && !/[\u0370-\u03FF\u1F00-\u1FFF]/.test(f)) continue;   // stray punctuation token: plain text, no card; the gap sign has one that explains it
    let i = txt.indexOf(f, cur), shown = f;
    if (inner) { const m = new RegExp([...f].join('[\\[\\]⟨⟩]*'), 'g'); m.lastIndex = cur; const h = m.exec(txt); if (h) { i = h.index; shown = h[0]; if (/[⟨\[][^⟩\]]*$/.test(shown) && /[⟩\]]/.test(txt[i + shown.length] || '')) shown += txt[i + shown.length]; if (/^[^⟨]*⟩/.test(shown) && txt[i - 1] === '⟨') { i--; shown = '⟨' + shown; } } }
    if (i < 0 && inner) { const g = f.normalize('NFD').replace(/[\u0313\u0314]/, '').normalize('NFC'), j = txt.indexOf(']' + g, cur); if (j >= 0) { i = j + 1; shown = g; } }   // [παρ]έχοιμι: the card is that of ἔχοιμι
    if (i < 0) continue;
    out += esc(txt.slice(cur, i));
    let cls = 'w';
    if (w[3]) {
      const tn = w[3] === 'Z' ? 'X' : w[3];
      cls += ` vb T${tn}${S.on[tn] ? '' : ' off'}${w[4] === 'P' ? ' ptc' : w[4] === 'N' ? ' inf' : ''}`;
    }
    if (sameLem !== null && w[1] === sameLem && (!sameVox || (voxAt(id - 1) || {}).v === sameVox)) cls += ' same';
    out += `<span class="${cls}" tabindex="0" data-i="${id}">${esc(shown)}</span>`;
    cur = i + shown.length;
  }
  return out + esc(txt.slice(cur));
}

function vocabHTML(p) {
  const seen = new Map();
  const mainIx = i => { const m = D.L[i][7]; if (!m) return i; const k = D.L.findIndex(l => l[0] === m); return k < 0 ? i : k; };
  const vx = {};   // lemma -> the words of the page: διαλέγομαι, not διαλέγω, where only the middle stands
  for (const [, , rng] of p[1]) for (let id = rng[0]; id <= rng[1]; id++) { const w = D.W[id - 1]; seen.set(mainIx(w[1]), 1); const x = voxAt(id - 1); if (x) (vx[D.L[w[1]][0]] = vx[D.L[w[1]][0]] || new Map()).set(x.v, x.w); }
  const rows = [...seen.keys()].map(i => D.L[i]).filter(l => l[2] !== 'definite article').sort((a, b) => b[5] - a[5]);
  const where = text.books ? `${ROMAN[book]}.${p[0]}` : p[0];
  return `<section class="vocab"><h2>${esc(t().vocab_h(where))}</h2><table><tbody>${rows.map(l =>
    `<tr><td class="g">${vx[l[0]] ? [...vx[l[0]].values()].map(w => esc(w[0])).join('<br>') : esc(l[1])}</td><td class="gl">${vx[l[0]] ? [...vx[l[0]].values()].map(w => esc(voxGl(w))).join('<br>') : esc(gloss(l))}</td><td class="n">${vx[l[0]] ? [...vx[l[0]].keys()].map(v => voxN(D.L.indexOf(l), v)).join('<br>') : l[5] + D.L.reduce((s, m) => s + (m[7] === l[0] ? m[5] : 0), 0)}</td></tr>`).join('')}</tbody></table></section>`;
}

// copy button next to every section number: copies the Greek of the whole section
// a section of a translation added later by an AI (tools/tr_added.tsv → D.TA): said under the section, never credited to the translator named in the selector
const TADD = { en: 'Translation of this section added later by an AI.', ru: 'Перевод этого раздела добавлен позже искусственным интеллектом.', ka: 'ამ მონაკვეთის თარგმანი მოგვიანებით დაამატა ხელოვნურმა ინტელექტმა.' };
const CPY = { en: ['Copy the Greek text', 'Copied'], ru: ['Копировать греческий текст', 'Скопировано'], ka: ['ბერძნული ტექსტის კოპირება', 'დაკოპირდა'] };
const CPY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h2"/></svg>';
function copyText(s) {
  const fall = () => { const a = document.createElement('textarea'); a.value = s; a.setAttribute('readonly', ''); a.style.cssText = 'position:fixed;opacity:0;top:0'; document.body.appendChild(a); a.select(); a.setSelectionRange(0, s.length); let ok = false; try { ok = document.execCommand('copy'); } catch (e) {} a.remove(); return ok; };
  return navigator.clipboard && window.isSecureContext ? navigator.clipboard.writeText(s).then(() => true, fall) : Promise.resolve(fall());
}
document.addEventListener('click', e => {
  const b = e.target.closest('.cpy'); if (!b || !D) return;
  e.preventDefault(); e.stopPropagation();
  const p = D.pages.find(x => x[0] === page), sec = p && p[1].find(x => String(x[0]) === b.dataset.vs);
  if (!sec) return;
  const s = sec[1].replace(/\s*¶\s*/g, ' ').replace(/\s+/g, ' ').trim();
  copyText(s).then(ok => { if (ok) { toast((CPY[S.lang] || CPY.en)[1]); b.classList.add('ok'); setTimeout(() => b.classList.remove('ok'), 1200); } });
}, true);
function renderText() {
  const p = D.pages.find(x => x[0] === page);
  const i = D.pages.indexOf(p);
  const tr = S.tr !== 'none' ? (D.tr[S.tr] || {}) : null;
  const ttl = D.titles && D.titles[page];
  $('text').innerHTML = (S.vocab ? vocabHTML(p) : '') + (ttl ? `<div class="sec"><span class="m"></span><h2 class="ptitle">${esc(ttl)}</h2></div>` : '') + p[1].map(([vs, txt, rng], k) => {
    const key = secKey(page, vs);
    const label = STEPH() ? (k === 0 ? page : '') + 'abcde'[vs - 1] : (k === 0 ? `${page}.${vs}` : vs);
    return `<div class="sec" id="s${key}"><span class="m">${label}<button class="cpy" data-vs="${vs}" title="${esc(CPY[S.lang] ? CPY[S.lang][0] : CPY.en[0])}" aria-label="${esc(CPY[S.lang] ? CPY[S.lang][0] : CPY.en[0])}">${CPY_SVG}</button></span><p class="t">${sectionHTML(txt, rng)}</p>${D.SRC && D.SRC[key] ? `<p class="srcref">${esc(D.SRC[key])}</p>` : ''}${tr && tr[key] ? `<p class="tr">${esc(tr[key].replace(/^¶\s*/, '').replace(/\s*¶\s*/g, ' '))}</p>` : ''}${tr && tr[key] && D.TA && (D.TA[S.tr] || []).includes(key) ? `<p class="tradd">${esc(TADD[S.lang] || TADD.en)}</p>` : ''}${tr && tr[key] && D.TX && (D.TX[S.tr] || {})[key] ? `<p class="tradd">${esc(D.TX[S.tr][key][{ en: 0, ru: 1, ka: 2 }[S.lang] || 0])}</p>` : ''}<div class="nts" data-k="${key}"></div></div>`;
  }).join('') + `<div class="pager">
      ${i > 0 ? `<a class="btn" href="${href(text, book, D.pages[i - 1][0])}">${esc(t().prev)} ${D.pages[i - 1][0]}</a>` : '<span></span>'}
      ${i < D.pages.length - 1 ? `<a class="btn" href="${href(text, book, D.pages[i + 1][0])}">${D.pages[i + 1][0]} ${esc(t().next)}</a>` : ''}
    </div><p class="legend">${esc(t().legend[text.id] || '')}${SCANS[text.id] ? ` <a class="hlink" href="${SCANS[text.id]}" target="_blank" rel="noopener">${esc({ en: 'Scan of the book', ru: 'Скан книги', ka: 'წიგნის სკანი' }[S.lang] || 'Scan of the book')}</a>.` : ''}${MTP_TEXTS.has(text.id) ? ' ' + esc(t().mtp) : ''}</p>`;
  if (bmHere()) { const e = $('s' + bmOf().key); if (e) e.classList.add('bmk'); }
  notesFill(); sxMark(); rlMark(); ornLater();
  if (secJump) {
    const k = STEPH() ? page + secJump : `${page}.${secJump}`, el = document.getElementById('s' + k);
    secJump = null;
    if (el) setTimeout(() => { el.scrollIntoView({ block: 'start' }); window.scrollBy(0, -70); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 2500); }, 60);
  }
}
let secJump = null;

// ---------- syntactic constructions ----------
const CXT = {
  ru: {
    head: 'Конструкция', mem: 'Связанные слова', gov: 'Зависит от', show: 'Показать конструкцию', hide: 'Скрыть конструкцию',
    auto: 'Определено автоматически по синтаксическому разбору; возможны ошибки.',
    und: 'подлежащее подразумевается', undw: 'Подлежащего при инфинитиве нет; что оно мыслится в аккузативе, видно по согласованному с ним сказуемому или причастию:',
    c: {
      aci: ["Винительный с инфинитивом", "accusativus cum infinitivo", "Подлежащее инфинитива, если оно не совпадает с подлежащим главного глагола, стоит в винительном. Оборот обычно зависит от глагола речи, мысли, желания или приказа либо от δεῖ, χρή и переводится придаточным: «что…», «чтобы…». При πείθω «убеждать», ἀναγκάζω, κωλύω винительный — дополнение самого этого глагола (убеждают, заставляют кого); такой инфинитив этой пометки не имеет."],
      nci: ['Именительный с инфинитивом', 'nominativus cum infinitivo', 'Подлежащее инфинитива то же, что у управляющего глагола (δοκεῖ «кажется», λέγεται «говорят»), поэтому оно и именная часть стоят в именительном: «он, кажется, …», «говорят, что он …».'],
      gen_abs: ['Родительный самостоятельный', 'genitivus absolutus', 'Причастие и его подлежащее стоят в родительном и грамматически не связаны с остальным предложением. Переводится придаточным: «когда…», «так как…», «хотя…», «если…».'],
      acc_abs: ["Винительный самостоятельный", "accusativus absolutus", "Причастие безличного глагола в винительном ср. р. (ἐξόν «когда (хотя) можно», δέον «когда нужно», δόξαν «когда решили») стоит вместо родительного самостоятельного. Переводится придаточным: «когда…», «так как…», «хотя…»."],
      tygx: ["Дополнительное причастие (τυγχάνω, λανθάνω, φθάνω)", "participium praedicativum", "Главный смысл несёт причастие, а глагол лишь добавляет оттенок: τυγχάνω + прич. «как раз, случайно …», λανθάνω + прич. «… незаметно», φθάνω + прич. «… раньше (кого-то)», διατελέω + прич. «постоянно …»."],
      perc: ["Причастие после глагола восприятия или знания", "participium praedicativum", "После «видеть, слышать, знать, узнавать» причастие передаёт то, что воспринято: «видел, как они приближаются» (само восприятие) или «узнал, что они приближаются» (узнанный факт, как в косвенной речи). Лицо, о котором идёт речь, стоит обычно в винительном; при «слышать» — и в родительном (σου ἤκουον εὐχομένου — «я слышал, как ты молился»); при σύνοιδα — в дательном, и причастие согласовано с ним (ἐμαυτῷ συνῄδη οὐδὲν ἐπισταμένῳ — «я сознавал, что ничего не знаю»). Если человек знает или замечает что-то о самом себе, причастие стоит в именительном и согласовано с подлежащим (ἴσθι ἀνόητος ὤν — «знай, что ты глупец»). Так же при пассиве, когда о подлежащем видят, обнаруживают или доказывают, что оно делает или каково оно (ἐλεγχθήσεται γελοῖος ὤν — «обнаружится, что он смешон»)."],
      fut_ptc: ['Будущее причастие цели', 'participium futuri finale', 'Будущее причастие (часто с ὡς) выражает цель. Общий пример: ἦλθε μαχούμενος — «пришёл, чтобы сражаться». С ὡς цель подаётся как намерение действующего лица.'],
      art_inf: ['Субстантивированный инфинитив', 'infinitivus cum articulo', 'Инфинитив с артиклем ср. р. ведёт себя как существительное и склоняется через артикль: τὸ μάχεσθαι «сражение», τοῦ μάχεσθαι «сражения», διὰ τὸ εἶναι «из-за того, что был».'],
      prin: ['πρίν с инфинитивом', 'priusquam', 'После утвердительного главного предложения πρίν + инфинитив значит «прежде чем, до того как». Подлежащее инфинитива, если оно отличается, стоит в винительном.'],
      hoste_inf: ["ὥστε с инфинитивом", "infinitivus consecutivus", "Следствие, которое естественно вытекает из главного действия (ожидаемое, возможное): «так, чтобы…», «так что…». Наступило ли оно на деле, не утверждается, хотя часто наступило."],
      hoste_ind: ["ὥστε с изъявительным", "propositio consecutiva", "Следствие, которое утверждается как действительный факт: «так что (и на самом деле)…»."],
      hort_q: ["τί οὐ…? — побуждение", "interrogatio hortativa", "Вопрос с τί οὐ «почему бы не…?» — это предложение сделать что-то, а не вопрос о прошлом. Аорист изъявительного здесь не означает прошедшее: τί οὐκ ἐκαλέσαμεν; «почему бы нам не позвать?»; настоящее (τί οὐ λέγεις;) звучит настойчивее."],
      pot_opt: ["Потенциальный оптатив", "optativus potentialis", "Оптатив с ἄν выражает возможность или смягчённое утверждение: «мог бы», «пожалуй». С οὐ — «не смог бы», а нередко твёрдое «ни за что не …»."],
      unreal: ["Ирреальное условие", "irrealis", "Прошедшее время изъявительного наклонения с ἄν описывает то, чего на деле нет или не было: имперфект обычно — «…бы» (сейчас), аорист — «…бы» (в прошлом). Без условия та же форма может значить «бывало, …» или «можно было бы…»."],
      an_inf: ['ἄν при инфинитиве или причастии', 'potentialis in oratione obliqua', 'В косвенной речи ἄν при инфинитиве или причастии сохраняет значение возможности или нереальности, которое в прямой речи имел оптатив или изъявительное с ἄν.'],
      obl_opt: ["Оптатив косвенной речи", "optativus obliquus", "После прошедшего времени в главном предложении глагол придаточного (ὅτι, ὡς, косвенный вопрос) может стоять в оптативе. По-русски переводится обычным изъявительным: «сказал, что он болен»."],
      iter_opt: ['Повторяющееся действие в прошлом', 'optativus iterativus', 'Оптатив во временном или относительном придаточном (ἐπεί, ὁπότε, ὅστις) после прошедшего времени означает повторение: «всякий раз, когда…».'],
      final_opt: ["Придаточное цели или старания", "optativus finalis", "После прошедшего времени глагол в придаточном цели (ἵνα, ὅπως, ὡς, μή) может стоять в оптативе вместо конъюнктива: «чтобы…»; в придаточном старания с ὅπως изредка — будущий оптатив вместо будущего изъявительного."],
      ei_opt: ["εἰ с оптативом", "condicio potentialis / iterativa", "Условие с εἰ + оптатив: либо «если бы (вдруг)…» о будущем (обычно с ἄν + оптатив в главном), либо «всякий раз, когда…» о повторявшемся в прошлом, либо косвенный вопрос «ли»."],
      wish_opt: ['Оптатив желания', 'optativus cupitivus', 'Оптатив без ἄν (часто с εἴθε, εἰ γάρ) выражает пожелание: «да будет…», «о если бы…».'],
    },
  },
  en: {
    head: 'Construction', mem: 'Related words', gov: 'Depends on', show: 'Show construction', hide: 'Hide construction',
    auto: 'Detected automatically from the syntactic parse; errors are possible.',
    und: 'subject understood', undw: 'The infinitive has no subject of its own in the text; the predicate or participle agreeing with it shows that one is understood in the accusative:',
    c: {
      aci: ["Accusative and infinitive", "accusativus cum infinitivo", "The subject of the infinitive, when it differs from that of the main verb, is in the accusative. It usually depends on a verb of saying, thinking, wishing or ordering, or on δεῖ, χρή, and is translated with “that…” or “to…”. With πείθω “urge, persuade”, ἀναγκάζω, κωλύω the accusative is the object of that verb itself (you persuade or force somebody), and the infinitive has no such mark."],
      nci: ['Nominative and infinitive', 'nominativus cum infinitivo', 'The infinitive has the same subject as the governing verb (δοκεῖ “seems”, λέγεται “is said”), so subject and predicate stay in the nominative: “he seems to be…”.'],
      gen_abs: ['Genitive absolute', 'genitivus absolutus', 'A participle and its subject in the genitive, grammatically independent of the rest of the sentence. Translate with a clause: “when…”, “since…”, “although…”, “if…”.'],
      acc_abs: ["Accusative absolute", "accusativus absolutus", "A neuter accusative participle of an impersonal verb (ἐξόν “it being possible”, δέον “it being necessary”, δόξαν “it having been decided”), used instead of a genitive absolute. Translate with a clause: “when/since/although it was possible…”."],
      tygx: ["Supplementary participle (τυγχάνω, λανθάνω, φθάνω)", "participium praedicativum", "The participle carries the main idea; the verb adds a nuance: τυγχάνω + ptc. “happen to …, just …”, λανθάνω + ptc. “… unnoticed”, φθάνω + ptc. “… first”, διατελέω + ptc. “keep on …”."],
      perc: ["Participle after a verb of perceiving or knowing", "participium praedicativum", "After “see, hear, know, learn” the participle gives what is perceived: “saw them approaching” (actual perception) or “learned that they were approaching” (a fact learned, as in indirect discourse). The person spoken of is mostly in the accusative; with “hear” also in the genitive (σου ἤκουον εὐχομένου “I heard you praying”); with σύνοιδα in the dative, and the participle agrees with it (ἐμαυτῷ συνῄδη οὐδὲν ἐπισταμένῳ “I was conscious that I knew nothing”). If someone knows or notices something about himself, the participle stands in the nominative and agrees with the subject (ἴσθι ἀνόητος ὤν “know that you are a fool”). So too with a passive verb, when the subject is seen, found or proved to do or to be something (ἐλεγχθήσεται γελοῖος ὤν “he will be proved to be ridiculous”)."],
      fut_ptc: ['Future participle of purpose', 'participium futuri finale', 'A future participle (often with ὡς) expresses purpose. General example: ἦλθε μαχούμενος — “came to fight”. With ὡς the purpose is presented as the subject’s intention.'],
      art_inf: ['Articular infinitive', 'infinitivus cum articulo', 'An infinitive with the neuter article works as a noun and is declined through the article: τὸ μάχεσθαι “fighting”, διὰ τὸ εἶναι “because of being”.'],
      prin: ['πρίν with infinitive', 'priusquam', 'After an affirmative main clause πρίν + infinitive means “before”. A different subject of the infinitive is in the accusative.'],
      hoste_inf: ["ὥστε with infinitive", "infinitivus consecutivus", "A result presented as following naturally from the main action (intended, expected or possible): “so as to…”, “so that…”. It does not say whether the result actually occurred; often it did."],
      hoste_ind: ["ὥστε with indicative", "propositio consecutiva", "A result stated as an actual fact: “so that (in fact)…”."],
      hort_q: ["τί οὐ…? — suggestion", "interrogatio hortativa", "A question with τί οὐ ‘why don’t you…?’ that proposes an action rather than asking about the past. The aorist indicative here is not past: τί οὐκ ἐκαλέσαμεν; ‘why don’t we call…?’; the present (τί οὐ λέγεις;) sounds more insistent."],
      pot_opt: ["Potential optative", "optativus potentialis", "The optative with ἄν expresses possibility or a softened statement: “could”, “might”, “would”. With οὐ it may be a firm denial: “I would not, I will not”."],
      unreal: ["Contrary-to-fact", "irrealis", "A past tense of the indicative with ἄν describes what is or was not so: imperfect usually “would (now)”, aorist “would have”. Without a condition the same form can also mean “used to…” or “one would have…”."],
      an_inf: ['ἄν with infinitive or participle', 'potentialis in oratione obliqua', 'In indirect speech ἄν with an infinitive or participle keeps the potential or unreal sense of an optative or indicative with ἄν in direct speech.'],
      obl_opt: ["Optative of indirect discourse", "optativus obliquus", "After a past tense in the main clause, the verb of a ὅτι/ὡς clause or indirect question may be put into the optative. Translate as an ordinary indicative: “said that he was ill”."],
      iter_opt: ['Repeated action in the past', 'optativus iterativus', 'An optative in a temporal or relative clause (ἐπεί, ὁπότε, ὅστις) after a past tense means repetition: “whenever…”.'],
      final_opt: ["Purpose or effort clause", "optativus finalis", "After a past tense the verb of a purpose clause (ἵνα, ὅπως, ὡς, μή) may be in the optative instead of the subjunctive: “in order that…”; in effort clauses with ὅπως, occasionally the future optative instead of the future indicative."],
      ei_opt: ["εἰ with optative", "condicio potentialis / iterativa", "A condition with εἰ + optative: “if… should, were to” about the future (usually with ἄν + optative in the main clause), “if ever, whenever” about repeated past action, or an indirect question “whether”."],
      wish_opt: ['Optative of wish', 'optativus cupitivus', 'The optative without ἄν (often with εἴθε, εἰ γάρ) expresses a wish: “may…”, “if only…”.'],
    },
  },
  ka: {
    head: 'კონსტრუქცია', mem: 'დაკავშირებული სიტყვები', gov: 'დამოკიდებულია', show: 'კონსტრუქციის ჩვენება', hide: 'კონსტრუქციის დამალვა',
    auto: 'განსაზღვრულია ავტომატურად სინტაქსური ანალიზით; შეცდომები შესაძლებელია.',
    und: 'ქვემდებარე იგულისხმება', undw: 'ინფინიტივს საკუთარი ქვემდებარე არ ახლავს; რომ ის აკუზატივში იგულისხმება, ჩანს მასთან შეთანხმებული შემასმენლით ან მიმღეობით:',
  },
};
CXT.ka.c = {
  aci: ["ბრალდებითი ინფინიტივთან", "accusativus cum infinitivo", "ინფინიტივის ქვემდებარე, თუ ის მთავარი ზმნის ქვემდებარისგან განსხვავდება, ბრალდებითშია. კონსტრუქცია ჩვეულებრივ დამოკიდებულია თქმის, ფიქრის, სურვილის ან ბრძანების ზმნაზე ან δεῖ, χρή-ზე და ითარგმნება დამოკიდებული წინადადებით: «რომ…», «რათა…». πείθω («დაყოლიება»), ἀναγκάζω, κωλύω ზმნებთან ბრალდებითი თვით ამ ზმნის დამატებაა (ვის აიძულებენ, ვის აყოლიებენ) და ასეთ ინფინიტივს ეს ნიშანი არ აქვს."],
  nci: ['სახელობითი ინფინიტივთან', 'nominativus cum infinitivo', 'ინფინიტივს იგივე ქვემდებარე აქვს, რაც მმართველ ზმნას (δοκεῖ «ჩანს», λέγεται «ამბობენ»), ამიტომ ქვემდებარეც და სახელადი ნაწილიც სახელობითშია: «ის, როგორც ჩანს, …», «ამბობენ, რომ ის…».'],
  gen_abs: ['ნათესაობითი აბსოლუტური', 'genitivus absolutus', 'მიმღეობა და მისი ქვემდებარე ნათესაობითშია და გრამატიკულად არ უკავშირდება დანარჩენ წინადადებას. ითარგმნება დამოკიდებული წინადადებით: «როცა…», «რადგან…», «თუმცა…», «თუ…».'],
  acc_abs: ["ბრალდებითი აბსოლუტური", "accusativus absolutus", "უპირო ზმნის მიმღეობა საშუალო სქესის ბრალდებითში (ἐξόν «როცა (თუმცა) შეიძლებოდა», δέον «როცა საჭირო იყო», δόξαν «როცა გადაწყდა») იხმარება ნათესაობითი აბსოლუტურის ნაცვლად. ითარგმნება დამოკიდებული წინადადებით: «როცა…», «რადგან…», «თუმცა…»."],
  tygx: ["დამატებითი მიმღეობა (τυγχάνω, λανθάνω, φθάνω)", "participium praedicativum", "მთავარ აზრს მიმღეობა გამოხატავს, ზმნა კი მხოლოდ ელფერს უმატებს: τυγχάνω + მიმღ. «სწორედ, შემთხვევით …», λανθάνω + მიმღ. «… შეუმჩნევლად», φθάνω + მიმღ. «… უფრო ადრე», διατελέω + მიმღ. «განუწყვეტლივ …»."],
  perc: ["მიმღეობა აღქმისა და ცოდნის ზმნის შემდეგ", "participium praedicativum", "«ხედვა, მოსმენა, ცოდნა, შეტყობა» ზმნების შემდეგ მიმღეობა აღქმულს გადმოსცემს: «დაინახა, როგორ ახლოვდებოდნენ» (თვით აღქმა) ან «შეიტყო, რომ ახლოვდებოდნენ» (შეტყობილი ფაქტი, როგორც ირიბ ნათქვამში). პირი, რომელზეც ლაპარაკია, ჩვეულებრივ ბრალდებით ბრუნვაშია; «სმენის» ზმნებთან — ნათესაობითშიც (σου ἤκουον εὐχομένου — «მესმოდა, როგორ ლოცულობდი»); σύνοιδα-სთან — მიცემითში, და მიმღეობა მას ეთანხმება (ἐμαυτῷ συνῄδη οὐδὲν ἐπισταμένῳ — «ვაცნობიერებდი, რომ არაფერი ვიცი»). თუ ადამიანმა რაღაც საკუთარ თავზე იცის ან შენიშნა, მიმღეობა სახელობითშია და ქვემდებარეს ეთანხმება (ἴσθι ἀνόητος ὤν — «იცოდე, რომ უგუნური ხარ»). ასევეა ვნებით გვართან, როცა ქვემდებარეზე ხედავენ, აღმოაჩენენ ან ამტკიცებენ, რომ ის რაღაცას აკეთებს ან როგორიღაცაა (ἐλεγχθήσεται γελοῖος ὤν — «გამოჩნდება, რომ სასაცილოა»)."],
  fut_ptc: ['მყოფადის მიმღეობა მიზნის გამოსახატავად', 'participium futuri finale', 'მყოფადის მიმღეობა (ხშირად ὡς-თან ერთად) მიზანს გამოხატავს. ზოგადი მაგალითი: ἦλθε μαχούμενος — «მოვიდა საბრძოლველად». ὡς-ით მიზანი მოქმედი პირის განზრახვად არის წარმოდგენილი.'],
  art_inf: ['გაარსებითებული ინფინიტივი', 'infinitivus cum articulo', 'ინფინიტივი საშუალო სქესის არტიკლით არსებით სახელად იქცევა და არტიკლით იბრუნვის: τὸ μάχεσθαι «ბრძოლა», τοῦ μάχεσθαι «ბრძოლისა», διὰ τὸ εἶναι «იმის გამო, რომ იყო».'],
  prin: ['πρίν ინფინიტივთან', 'priusquam', 'მტკიცებითი მთავარი წინადადების შემდეგ πρίν + ინფინიტივი ნიშნავს «სანამ, ვიდრე». ინფინიტივის ქვემდებარე, თუ განსხვავებულია, ბრალდებითშია.'],
  hoste_inf: ["ὥστε ინფინიტივთან", "infinitivus consecutivus", "შედეგი, რომელიც ბუნებრივად გამომდინარეობს მთავარი მოქმედებიდან (მოსალოდნელი, შესაძლებელი): «ისე, რომ…», «იმდენად, რომ…». არ არის ნათქვამი, დადგა თუ არა იგი სინამდვილეში, თუმცა ხშირად დადგა."],
  hoste_ind: ["ὥστε თხრობით კილოსთან", "propositio consecutiva", "შედეგი, რომელიც ნამდვილ ფაქტად არის წარმოდგენილი: «ისე რომ (მართლაც)…»."],
  hort_q: ["τί οὐ…? — შეთავაზება", "interrogatio hortativa", "კითხვა τί οὐ-თი „რატომ არ…?“ რაიმეს გაკეთებას გვთავაზობს და არა წარსულზე გვეკითხება. აქ თხრობითი აორისტი წარსულს არ აღნიშნავს: τί οὐκ ἐκαλέσαμεν; „რატომ არ მოვუხმოთ?“; აწმყო (τί οὐ λέγεις;) უფრო დაჟინებით ჟღერს."],
  pot_opt: ["პოტენციური ოპტატივი", "optativus potentialis", "ოპტატივი ἄν-თან ერთად შესაძლებლობას ან შერბილებულ მტკიცებას გამოხატავს: «შეეძლებოდა», «ალბათ». οὐ-სთან — «ვერ შეძლებდა», ხშირად კი მტკიცე უარი: «არამც და არამც არ …»."],
  unreal: ["ირეალური პირობა", "irrealis", "თხრობითი კილოს წარსული დრო ἄν-თან ერთად აღწერს იმას, რაც სინამდვილეში არ არის ან არ ყოფილა: იმპერფექტი ჩვეულებრივ — «…-და» (ახლა), აორისტი — «…-და» (წარსულში). პირობის გარეშე იგივე ფორმა შეიძლება ნიშნავდეს «ხოლმე…» ან «შეიძლებოდა…»."],
  an_inf: ['ἄν ინფინიტივთან ან მიმღეობასთან', 'potentialis in oratione obliqua', 'ირიბ ნათქვამში ἄν ინფინიტივთან ან მიმღეობასთან ინარჩუნებს შესაძლებლობის ან ირეალობის მნიშვნელობას, რომელიც პირდაპირ ნათქვამში ოპტატივს ან ἄν-იან თხრობითს ჰქონდა.'],
  obl_opt: ["ირიბი ნათქვამის ოპტატივი", "optativus obliquus", "როცა მთავარი წინადადების ზმნა წარსულ დროშია, დამოკიდებული წინადადების ზმნა (ὅτι, ὡς, ირიბი კითხვა) შეიძლება ოპტატივში იდგეს. ითარგმნება ჩვეულებრივი თხრობითი კილოთი: «თქვა, რომ ავად არის»."],
  iter_opt: ['განმეორებადი მოქმედება წარსულში', 'optativus iterativus', 'ოპტატივი დროის ან მიმართებით დამოკიდებულ წინადადებაში (ἐπεί, ὁπότε, ὅστις) წარსული დროის შემდეგ განმეორებას ნიშნავს: «ყოველთვის, როცა…».'],
  final_opt: ["მიზნის ან ცდის დამოკიდებული წინადადება", "optativus finalis", "წარსული დროის შემდეგ მიზნის დამოკიდებული წინადადების ზმნა (ἵνα, ὅπως, ὡς, μή) შეიძლება კონიუნქტივის ნაცვლად ოპტატივში იდგეს: «რათა…»; ὅπως-იან ცდის წინადადებაში იშვიათად — მყოფადის ოპტატივი მყოფადი თხრობითის ნაცვლად."],
  ei_opt: ["εἰ ოპტატივთან", "condicio potentialis / iterativa", "პირობა εἰ + ოპტატივით: ან «თუკი (უცებ)…» მომავალზე (ჩვეულებრივ მთავარში ἄν + ოპტატივი), ან «ყოველთვის, როცა…» წარსულში განმეორებულზე, ან ირიბი კითხვა «თუ არა»."],
  wish_opt: ['ნატვრის ოპტატივი', 'optativus cupitivus', 'ოპტატივი ἄν-ის გარეშე (ხშირად εἴθε, εἰ γάρ-თან) ნატვრას გამოხატავს: «დაე…», «ნეტავ…».'],
};
// syntax reading mode: constructions detected from the treebank (D.C) shown in the running text
const SXF = { aci: 'i', nci: 'i', art_inf: 'i', an_inf: 'i', prin: 'i', hoste_inf: 'i', gen_abs: 'p', acc_abs: 'p', tygx: 'p', perc: 'p', fut_ptc: 'p',
  pot_opt: 'm', obl_opt: 'm', iter_opt: 'm', final_opt: 'm', ei_opt: 'm', wish_opt: 'm', unreal: 'm', hoste_ind: 'm', hort_q: 'm' };
const SXH = { hort_q: 'hort_aor', aci: 'acc_inf', nci: 'nom_inf', art_inf: 'art_inf', an_inf: 'orat_obl', prin: 'temporal', hoste_inf: 'hoste', hoste_ind: 'hoste', gen_abs: 'gen_abs', acc_abs: 'acc_abs',
  tygx: 'suppl_ptc', perc: 'suppl_ptc', fut_ptc: 'purpose', pot_opt: 'pot_opt', obl_opt: 'obl_opt', iter_opt: 'temporal', final_opt: 'purpose', ei_opt: 'cond', wish_opt: 'opt_desid', unreal: 'cond' };
const SXL = { en: { noteR: 'This study text has no treebank, so only constructions recognisable from forms and marker words are shown (ἄν + optative or past indicative, wishes, εἰ / ἵνα / ὅπως / ὅτι + optative, ὥστε, πρίν, article + infinitive, future and supplementary participles). The accusative with infinitive and the genitive absolute come from an automatic parse (about 3 in 4 and 4 in 5 are right); the nominative with infinitive is not marked here. Errors are possible.', btn: 'Syntax', tip: 'Show grammatical constructions in the text', i: 'infinitive constructions', p: 'participle constructions', m: 'moods and clauses', note: 'Constructions are found automatically from the treebank and may contain errors. Tap a word for an explanation.', ho: 'Handout with 20 examples' },
  ru: { noteR: 'У этого учебного текста нет синтаксического дерева, поэтому показаны только конструкции, которые узнаются по формам и словам-сигналам: ἄν + оптатив или прошедшее изъявительное, пожелания, εἰ / ἵνα / ὅπως / ὅτι + оптатив, ὥστε, πρίν, артикль + инфинитив, причастие будущего и при τυγχάνω / λανθάνω / φθάνω. Винительный с инфинитивом и родительный самостоятельный найдены автоматическим синтаксическим разбором (верны примерно 3 из 4 и 4 из 5); именительный с инфинитивом здесь не отмечается. Возможны ошибки.', btn: 'Синтаксис', tip: 'Показать грамматические конструкции в тексте', i: 'обороты с инфинитивом', p: 'обороты с причастием', m: 'наклонения и придаточные', note: 'Конструкции найдены автоматически по синтаксическому разбору, возможны ошибки. Нажмите на слово, чтобы увидеть объяснение.', ho: 'Пособие с 20 примерами' },
  ka: { noteR: 'ამ სასწავლო ტექსტს სინტაქსური ხე არ აქვს, ამიტომ ნაჩვენებია მხოლოდ ფორმებითა და სიგნალური სიტყვებით ამოცნობადი კონსტრუქციები: ἄν + ოპტატივი ან წარსული თხრობითი, სურვილი, εἰ / ἵνα / ὅπως / ὅτι + ოპტატივი, ὥστε, πρίν, არტიკლი + ინფინიტივი, მყოფადის მიმღეობა და τυγχάνω / λανθάνω / φθάνω-სთან მიმღეობა. ბრალდებითი ინფინიტივით და დამოუკიდებელი ნათესაობითი ავტომატური სინტაქსური ანალიზითაა ნაპოვნი (სწორია დაახლოებით 4-დან 3 და 5-დან 4); სახელობითი ინფინიტივით აქ არ აღინიშნება. შესაძლებელია შეცდომები.', btn: 'სინტაქსი', tip: 'ტექსტში გრამატიკული კონსტრუქციების ჩვენება', i: 'ინფინიტივიანი ბრუნვები', p: 'მიმღეობიანი ბრუნვები', m: 'კილოები და დამოკიდებული წინადადებები', note: 'კონსტრუქციები ავტომატურად არის ნაპოვნი სინტაქსური ანალიზით; შესაძლებელია შეცდომები. დააჭირეთ სიტყვას ახსნისთვის.', ho: 'სახელმძღვანელო 20 მაგალითით' } };
function sxMark() {
  const box = $('text'); if (!box) return;
  box.classList.toggle('sxon', !!S.syn);
  const old = document.querySelector('.sxleg'); if (old) old.remove();
  if (!S.syn) return;
  const X = SXL[S.lang] || SXL.en;
  box.insertAdjacentHTML('afterbegin', `<p class="sxleg">${['i', 'p', 'm'].map(f => `<span class="sxk sx-${f}">${esc(X[f])}</span>`).join('')}<br><small>${esc(D.Csrc === 'rules' ? X.noteR : X.note)}</small></p>`);
  const CXN = (CXT[S.lang] || CXT.en).c;
  for (const [h, code, m] of D.C || []) {
    const f = SXF[code]; if (!f) continue;
    const q = k => box.querySelector(`[data-i="${k + 1}"]`);
    const he = q(h); if (!he) continue;
    he.classList.add('sx', 'sx-' + f, 'sxh'); he.title = (CXN[code] ? CXN[code][0] : code) + (code === 'aci' && (D.CP || []).includes(h) ? ` (${(CXT[S.lang] || CXT.en).und})` : '');
    for (const k of m) { const e = q(k); if (e) { e.classList.add('sx', 'sx-' + f); if (!e.title) e.title = he.title; } }
  }
}
// sentence members (D.R from tools/roles.py: one code per token): colours instead of the tenses; the legend replaces the tense buttons
const RLC = { s: 'subj', p: 'pred', n: 'pnom', o: 'obj', i: 'iobj', a: 'attr', d: 'adv', S: 'isubj', P: 'ipred', c: 'conj', t: 'art' };
const RLB = { en: { btn: 'Sentence members', tip: 'Colour the words by their function in the sentence (from the treebank)', auto: 'automatic parsing: errors are possible' },
  ru: { btn: 'Члены предложения', tip: 'Окрасить слова по их роли в предложении (по синтаксическому дереву)', auto: 'автоматический разбор: возможны ошибки' },
  ka: { btn: 'წინადადების წევრები', tip: 'სიტყვების შეფერვა წინადადებაში მათი როლის მიხედვით (სინტაქსური ხის მიხედვით)', auto: 'ავტომატური ანალიზი: შეცდომები შესაძლებელია' } };
const RL_ORDER = ['subj', 'pred', 'pnom', 'obj', 'iobj', 'attr', 'adv', 'isubj', 'ipred', 'conj', 'art'];
function rlLegend() {
  const RL = ROLE_L[S.lang] || ROLE_L.en, X = RLB[S.lang] || RLB.en;
  return `<span class="rlleg" hidden>${RL_ORDER.map(r => `<span class="r-${r}">${esc(RL[r])}</span>`).join('')}${D.Rsrc !== 'manual' ? `<small class="rlnote">${esc(X.auto)}</small>` : ''}</span>`;
}
function rlMark() {
  const box = $('text'); if (!box) return;
  const on = !!(S.rl && D && D.R);
  box.classList.toggle('rlon', on);
  const bar = document.querySelector('.bar'); if (bar) bar.classList.toggle('rlon', on);
  const lg = document.querySelector('.rlleg'); if (lg) lg.hidden = !on;
  box.querySelectorAll('[class*=" r-"]').forEach(e => e.className = e.className.replace(/ r-\w+/g, ''));
  if (!on) return;
  box.querySelectorAll('[data-i]').forEach(e => { const r = RLC[D.R[+e.dataset.i - 1]]; if (r) e.classList.add('r-' + r); });
}
let cxOn = true, cxCur = [];
function cxMark(on) {
  document.querySelectorAll('.cx-me,.cx-m,.cx-g').forEach(e => e.classList.remove('cx-me', 'cx-m', 'cx-g'));
  if (!on) return;
  for (const [i, , m, g] of cxCur) {
    const q = k => document.querySelector(`[data-i="${k + 1}"]`);
    q(i)?.classList.add('cx-me'); m.forEach(k => q(k)?.classList.add('cx-m')); g.forEach(k => q(k)?.classList.add('cx-g'));
  }
}
function cxShow(id) {
  if (!D.CX) { D.CX = new Map(); for (const c of D.C || []) { if (!D.CX.has(c[0])) D.CX.set(c[0], []); D.CX.get(c[0]).push(c); } }
  cxCur = D.CX.get(id - 1) || [];
  const X = CXT[S.lang] || CXT.en, words = ks => ks.map(k => D.W[k][0]).join(' ');
  $('cx').innerHTML = cxCur.map(([i, code, m, g]) => {
    const [name, lat, ex] = X.c[code], und = code === 'aci' && (D.CP || []).includes(i);   // CP: aci whose subject is left out (tools/infinitives.py)
    return `<div class="cxb"><div class="cxh">${esc(X.head)}</div><div class="cxn">${esc(name)}${und ? ` <span class="cxu">(${esc(X.und)})</span>` : ''} <span class="lat">· ${esc(lat)}</span></div>
      <div class="cxe">${esc(ex)}</div>${SXH[code] ? `<div class="cxw"><a class="hlink" href="#syntax/${SXH[code]}">${esc((SXL[S.lang] || SXL.en).ho)} →</a></div>` : ''}${m.length ? `<div class="cxw">${esc(und ? X.undw : X.mem + ':')} <b>${esc(words(m))}</b></div>` : ''}${g.length ? `<div class="cxw">${esc(X.gov)}: <b>${esc(words(g))}</b></div>` : ''}</div>`;
  }).join('') + (cxCur.length ? `<p class="note">${esc(X.auto)}</p>` : '');
  $('cx').hidden = !cxCur.length; $('cxt').hidden = !cxCur.length;
  $('cxt').textContent = cxOn ? X.hide : X.show;
  cxMark(cxOn && cxCur.length);
}

// Word meanings follow the language of the chosen translation; with no translation shown
// (or one this text lacks) they follow the interface language.
// L = [lemma, display, pos, en, ru, count, ka]
const glossLang = () => S.gll && S.gll !== 'auto' ? S.gll : S.tr !== 'none' && D && D.tr && D.tr[S.tr] && Object.keys(D.tr[S.tr]).length ? (S.tr === 'ru2' ? 'ru' : S.tr) : S.lang;
const gloss = l => { const g = glossLang(); return g === 'ru' ? (l[4] || l[3]) : g === 'ka' ? (l[6] || l[3]) : l[3]; };

// ---------- reading options added after B. Crowell's review (Dec 2026) ----------
const UIX = {
  en: { ruler: 'Ruler', rulerT: 'Reading ruler: drag it up or down, or use the arrow keys', orn: 'Ornament in the margins', ornm: 'Moving birds', gll: 'Meanings in', auto: 'as the translation', col: 'Colour marking', fold: 'Hide controls', unfold: 'Show controls',
        src: 'Analysis', st: { m: 'original hand annotation', i: 'checked with AI assistance (recorded review)', h: 'checked by a person', r: 'read in its sentence by two AI readers', a: 'automatic, not further checked', d: 'ambiguous: see alternatives' },
        so: { a: 'Perseus AGDT', p: 'Pedalion', g: 'V. Gorman', x: 'GLAUx (automatic)', e: 'Anagnosis tagging (no treebank)' }, fix: 'differs: corrected by Anagnosis',
        altc: 'Also possible in this context', altm: 'Same form, other analyses (out of context)', lsj: 'LSJ (Perseus digitisation, abridged: main senses only)' },
  ru: { ruler: 'Линейка', rulerT: 'Линейка для чтения: двигайте её вверх и вниз пальцем, мышью или стрелками', orn: 'Орнамент на полях', ornm: 'Живые птицы', gll: 'Значения на', auto: 'как перевод', col: 'Цветовая разметка', fold: 'Скрыть панель', unfold: 'Показать панель',
        src: 'Разбор', st: { m: 'исходная ручная разметка', i: 'проверено с помощью ИИ (записанная проверка)', h: 'проверено человеком', r: 'прочитано в предложении двумя читателями-ИИ', a: 'автоматически, без дополнительной проверки', d: 'неоднозначно: см. альтернативы' },
        so: { a: 'Perseus AGDT', p: 'Pedalion', g: 'В. Горман', x: 'GLAUx (автоматически)', e: 'разметка Anagnosis (без трибанка)' }, fix: 'расходится: исправлено Anagnosis',
        altc: 'В этом контексте возможно также', altm: 'Та же форма, другие разборы (вне контекста)', lsj: 'LSJ (оцифровка Perseus, сокращённо: только основные значения)' },
  ka: { ruler: 'სახაზავი', rulerT: 'საკითხავი სახაზავი: გადაადგილეთ ზემოთ და ქვემოთ თითით, მაუსით ან ისრებით', orn: 'ორნამენტი აშიებზე', ornm: 'მოძრავი ჩიტები', gll: 'მნიშვნელობები', auto: 'თარგმანის მიხედვით', col: 'ფერადი მონიშვნა', fold: 'პანელის დამალვა', unfold: 'პანელის ჩვენება',
        src: 'ანალიზი', st: { m: 'ორიგინალური ხელით მონიშვნა', i: 'შემოწმებულია ხელოვნური ინტელექტის დახმარებით (ჩაწერილი შემოწმება)', h: 'შემოწმებულია ადამიანის მიერ', r: 'წინადადებაში წაიკითხა ორმა ხელოვნურმა ინტელექტმა', a: 'ავტომატური, დამატებით შეუმოწმებელი', d: 'ორაზროვანი: იხ. ალტერნატივები' },
        so: { a: 'Perseus AGDT', p: 'Pedalion', g: 'ვ. გორმანი', x: 'GLAUx (ავტომატური)', e: 'Anagnosis-ის მონიშვნა (ტრიბანკის გარეშე)' }, fix: 'შესწორებულია Anagnosis-ის მიერ',
        altc: 'ამ კონტექსტში შესაძლებელია აგრეთვე', altm: 'იგივე ფორმა, სხვა ანალიზი (კონტექსტის გარეშე)', lsj: 'LSJ (Perseus-ის დიგიტალიზაცია, შემოკლებით: მხოლოდ ძირითადი მნიშვნელობები)' } };
const ux = () => UIX[S.lang] || UIX.en;
// where the analysis of this token comes from (data S, Q, AC: tools/provenance.py)
function provInfo(id) {
  const el = $('prov'); const s = D.S ? D.S[id - 1] : null, q = D.Q ? D.Q[id - 1] : null;
  if ((!s || s === '-' && !q) && !tnote(id)) { el.hidden = true; return; }
  const X = ux(), so = s ? X.so[s.toLowerCase()] : '', fixed = !!s && s !== s.toLowerCase();
  const read = q !== 'r' && (D.AR || []).some(([a, b]) => id >= a && id <= b);   // the reading by AI stands beside a hand annotation, a correction, a check by a person
  const parts = [so, fixed ? X.fix : '', q && X.st[q], read && X.st.r].filter(Boolean);
  if (!parts.length && !tnote(id)) { el.hidden = true; return; }
  el.innerHTML = (parts.length ? `<span class="pth">${esc(X.src)}:</span> ${parts.map(esc).join(' · ')}` : '') + tnote(id);
  el.hidden = false;
}
// textual note on this word (variant readings; data TN from tools/text_notes.tsv)
function tnote(id) {
  const n = D.TN && D.TN[id];
  return gcomp(id) + (n ? `<div class="tnote">${esc(S.lang === 'ru' ? n[1] : S.lang === 'ka' ? n[2] : n[0])}</div>` : '');
}
// genitive of comparison: the comparative it depends on (data GC from tools/gen_comp.tsv)
const GCL = { en: 'Genitive of comparison with', ru: 'Родительный сравнения при', ka: 'შედარების ნათესაობითი, სიტყვასთან' };
function gcomp(id) {
  const c = D.GC && D.GC[id]; if (!c) return '';
  return `<div class="gcomp">${esc(GCL[S.lang] || GCL.en)} ${c.map(i => `<span lang="grc">${esc(D.W[i - 1][0])}</span>`).join(', ')}</div>`;
}
// other analyses (tools/alt_forms.py: AF/AP/PG) and readings in context (AC), folded under the main analysis
const ALTX = {
  en: { sum: n => `Other analyses (${n})`, ctx: 'Possible in this context', par: 'Same form, other cells of the paradigm', hom: 'Same form of other words', br: 'Differs only in breathing (editors’ choice)', note: 'Out of context; checked cards and the site’s own tables only.' },
  ru: { sum: n => `Другие разборы (${n})`, ctx: 'Возможно в этом контексте', par: 'Та же форма, другие клетки парадигмы', hom: 'Та же форма других слов', br: 'Отличается только придыханием (выбор издателя)', note: 'Вне контекста; только проверенные карточки и собственные таблицы сайта.' },
  ka: { sum: n => `სხვა ანალიზი (${n})`, ctx: 'შესაძლებელია ამ კონტექსტში', par: 'იგივე ფორმა, პარადიგმის სხვა უჯრები', hom: 'სხვა სიტყვების იგივე ფორმა', br: 'განსხვავდება მხოლოდ სულისკვეთებით (გამომცემლის არჩევანი)', note: 'კონტექსტის გარეშე; მხოლოდ შემოწმებული ბარათები და საიტის ცხრილები.' } };
const acLow = s => s.normalize('NFD').replace(/̀/g, '́').normalize('NFC').toLowerCase();
const afKey = s => acLow(s).normalize('NFD').replace(/[̓̔]/g, '').normalize('NFC');
const pLang = p => S.lang === 'ru' ? p[1] : S.lang === 'ka' ? (p[2] || p[0]) : p[0];
function altRows(id) {
  const w = D.W[id - 1], L = D.L[w[1]], X = ALTX[S.lang] || ALTX.en, g = { ctx: [], par: [], hom: [], br: [] };
  (D.AC && D.AC[id] || []).forEach(a => { const k = S.lang === 'ru' && a[3] ? 3 : S.lang === 'ka' && a[5] ? 5 : 1;   // [lemma, parse, note, ru parse, ru note, ka parse, ka note]
    g.ctx.push(`${esc(a[k])}${a[k + 1] ? ` <span class="note">(${esc(a[k + 1])})</span>` : ''}`); });
  const own = new Set([L[0], L[7], dictKey(L)].filter(Boolean)), me = acLow(w[0]);
  const mine = w[2] != null && D.PG ? new Set(D.PG[w[2]].split(' ')) : new Set();
  for (const r of (D.AF && D.AF[afKey(w[0])]) || []) {
    const ap = D.AP[r[3]], sg = new Set(ap[3].split(' '));
    const same = own.has(r[1]);
    if (same && acLow(r[0]) === me && ([...sg].every(x => mine.has(x)) || [...mine].every(x => sg.has(x)))) continue;   // the token's own analysis
    const txt = `${esc(pLang(ap))}${same ? '' : ` — <span lang="grc">${esc(r[0])}</span>, <a href="#lexicon/${encodeURIComponent(r[1])}" lang="grc">${esc(r[2])}</a>`}`;
    if (acLow(r[0]) !== me) { if (!same) g.br.push(txt); }
    else g[same ? 'par' : 'hom'].push(txt);
  }
  return { g, X };
}
function altInfo(id) {
  const el = $('alts'), { g, X } = altRows(id);
  const n = g.ctx.length + g.par.length + g.hom.length + g.br.length;
  if (!n) { el.hidden = true; el.innerHTML = ''; return; }
  const sec = (k, cls) => g[k].length ? `<div class="${cls}" data-k="${k}"><span class="pth">${esc(X[k])}:</span> ${g[k].join('; ')}</div>` : '';
  el.innerHTML = `<details${S.altOpen ? ' open' : ''}><summary>${esc(X.sum(n))}${g.ctx.length ? ` <span class="actx">· ${esc(X.ctx.toLowerCase())}</span>` : ''}</summary>` +
    sec('ctx', 'altc') + sec('par', 'altm') + sec('hom', 'altm') + sec('br', 'altm') + (n > g.ctx.length ? `<div class="note">${esc(X.note)}</div>` : '') + '</details>';
  el.querySelector('details').addEventListener('toggle', e => { S.altOpen = e.target.open; save(); });
  el.hidden = false;
}
// ---------- word card ----------
// How many times this word was looked up, kept in this browser like the bookmarks.
let VIEWS = {};
try { VIEWS = JSON.parse(localStorage.getItem('anagnosis_views') || '{}'); } catch (e) {}
const SEEN = { en: n => `you looked it up ${n}×`, ru: n => `вы смотрели ${n}×`, ka: n => `თქვენ ნახეთ ${n}-ჯერ` };
// ---------- drag bar of the word card: left/right, kept between cards (S.cardX), double-tap or Home key resets ----------
function cardX(x) {
  const c = $('card'), w = c.offsetWidth || 300, vw = window.innerWidth, lim = Math.max(0, (vw + w) / 2 - 80);   // ≥ 80 px stay on screen
  S.cardX = Math.round(Math.max(-lim, Math.min(lim, x || 0))); c.style.setProperty('--cx', S.cardX + 'px');
  $('grip').setAttribute('aria-valuenow', S.cardX);
}
(() => {
  const g = $('grip'); if (!g) return;
  let x0 = null, c0 = 0, lastTap = 0;
  g.addEventListener('pointerdown', e => { x0 = e.clientX; c0 = S.cardX || 0; g.setPointerCapture(e.pointerId); $('card').classList.add('drag'); e.preventDefault();
    const now = Date.now(); if (now - lastTap < 350) { cardX(0); save(); x0 = null; } lastTap = now; });
  g.addEventListener('pointermove', e => { if (x0 != null) cardX(c0 + e.clientX - x0); });
  const end = () => { if (x0 != null) save(); x0 = null; $('card').classList.remove('drag'); };
  g.addEventListener('pointerup', end); g.addEventListener('pointercancel', end);
  g.addEventListener('click', e => e.stopPropagation());
  g.addEventListener('keydown', e => { const d = { ArrowLeft: -40, ArrowRight: 40 }[e.key];
    if (d) { cardX((S.cardX || 0) + d); save(); e.preventDefault(); } else if (e.key === 'Home') { cardX(0); save(); e.preventDefault(); } });
  window.addEventListener('resize', () => cardX(S.cardX));
})();
let CSEQ = 0;   // card generation: replies of loads started for an earlier card are dropped
const stale = c => c !== CSEQ || !$('card').classList.contains('on');
function show(id, count = true) {
  CSEQ++;
  const w = D.W[id - 1], L = D.L[w[1]], P = D.P[w[2]];
  // L[7]: main dictionary entry of a morphological lemma (εἶμι forms → ἔρχομαι verbs; EDITORIAL.md)
  const dk = dictKey(L), vk = L[7] || L[0];
  const vox = voxOf(L[0], P[0], id);
  $('lem').textContent = vox ? vox.w[0] : L[1]; $('lem').dataset.l = dk; $('lem').dataset.v = vk;
  $('lem').dataset.lsj = L[7] && dk !== L[0] ? L[7] : dk;   // LSJ merges the εἰμί/εἶμι homonyms: show the main entry
  if (count) { VIEWS[L[0]] = (VIEWS[L[0]] || 0) + 1; try { localStorage.setItem('anagnosis_views', JSON.stringify(VIEWS)); } catch (e) {} }
  $('cnt').innerHTML = `${esc(t().times(vox ? voxN(w[1], vox.v) : L[5]))}<span class="seen">${esc((SEEN[S.lang] || SEEN.en)(VIEWS[L[0]] || 0))}</span>`;
  $('gl').textContent = vox ? voxGl(vox.w) : gloss(L);
  mainInfo(L); voxInfo(vox, P[0], senseOpen(L[0], id));
  $('ps').textContent = S.lang === 'ru' ? P[1] : S.lang === 'ka' ? (P[2] || P[0]) : P[0];
  provInfo(id); altInfo(id);
  if (L[0] === 'G' || L[0] === 'Gv') { $('ps').textContent = ''; $('alts').hidden = true; }   // the sign of a gap is no word: no part of speech, no other analyses
  $('same').dataset.l = w[1]; $('same').dataset.x = vox ? vox.v : '';
  $('same').textContent = sameLem === w[1] && sameVox === $('same').dataset.x ? t().unsame : t().same;
  $('dc').hidden = true; $('pd').hidden = true; $('par').hidden = true; parOpen = false; curNoun = null; curAdj = null; curVerb = null;
  // which table: by the parse of this very word (an entry shared with an adverb or a noun has one part of speech for all: φιλόφρων, ἱκανός, ἀδελφός); without a table there, by the entry
  const tk = /(^|· )noun\b/.test(P[0]) ? 'n' : /(^|· )(adjective|numeral|[a-z]+ pronoun|pronoun)\b/.test(P[0]) ? 'a' : L[2] === 'noun' ? 'n' : L[2] === 'adjective' || /pronoun/.test(L[2] || '') ? 'a' : degOf(P[0]) || L[2] === 'adverb' ? 'd' : '';
  const nx = (D.W[id] || [''])[0];      // the next word: an elided form is judged with it
  if (tk === 'n') nounInfo(L[0], w[0], L[2] !== 'noun' && (() => adjInfo(L[0], w[0], P[0], null, false, nx)), P[0]);
  else if (tk === 'd') adjInfo(L[0], w[0], P[0], null, true, nx);
  else if (tk === 'a') adjInfo(L[0], w[0], P[0], L[2] === 'noun' && (() => nounInfo(L[0], w[0])), false, nx);
  $('gov').hidden = true; $('pt').hidden = true; chdInfo(dk); wsmInfo(dk); krsInfo(dk); lsjInfo($('lem').dataset.lsj); if (L[2] === 'verb') { govInfo(vk, vox); ptcInfo(vk, P[0]); verbInfo(vk, w[0], P[0], L, vox); } else if (isPrep(P[0])) prepInfo(L[0], id - 1); else govInfo(vk);
  degInfo(L, P[0], w[0]); idmInfo(id - 1);
  cxShow(id);
  $('card').classList.add('on'); cardX(S.cardX);
  { const G = { en: 'Drag left or right to see the text (double-tap: back to the middle)', ru: 'Перетащите влево или вправо, чтобы видеть текст (двойное касание — обратно в центр)', ka: 'გადაათრიეთ მარცხნივ ან მარჯვნივ, რომ ტექსტი დაინახოთ (ორმაგი შეხება — ცენტრში დაბრუნება)' };
    $('grip').title = G[S.lang] || G.en; $('grip').setAttribute('aria-label', G[S.lang] || G.en); }
  if (sel) sel.classList.remove('sel');
  sel = document.querySelector(`[data-i="${id}"]`);
  if (sel) sel.classList.add('sel');
}
// ---------- morphological lemma and main dictionary entry ----------
const EIMI_TAG = ' (εἶμι)';
const dictKey = L => L[0].endsWith(EIMI_TAG) ? L[0].slice(0, -EIMI_TAG.length) : L[0];   // key in LSJ, Cherny, Weisman
const MAINT = {
  ru: { h: 'Основная словарная статья', eimi: 'Форма глагола εἶμι «идти» (морфологическая лемма). В аттической прозе изъявительное наклонение настоящего времени εἶμι обычно имеет значение будущего; в сослагательном — всегда будущее; в желательном, инфинитиве и причастии — настоящее или будущее (Smyth 1880).' },
  en: { h: 'Main dictionary entry', eimi: 'A form of εἶμι “go” (morphological lemma). In Attic prose the present indicative of εἶμι is regularly future; the subjunctive always future; optative, infinitive and participle either present or future (Smyth 1880).' },
  ka: { h: 'ძირითადი ლექსიკონური სტატია', eimi: 'ზმნა εἶμι «სვლის» ფორმა (მორფოლოგიური ლემა). ატიკურ პროზაში εἶμι-ის აწმყოს თხრობითი კილო ჩვეულებრივ მომავლის მნიშვნელობისაა; კავშირებითი — ყოველთვის მომავალი; ნატვრითი, ინფინიტივი და მიმღეობა — აწმყო ან მომავალი (Smyth 1880).' } };
function voxInfo(x, parse, open) {
  const el = $('voxi'); if (!el) return; el.hidden = !x && !open; if (el.hidden) { el.innerHTML = ''; return; }
  const X = VOXT[S.lang] || VOXT.en;
  if (!x) { const nm = open.all.every(isName); el.innerHTML = `<div class="vopen"><span class="pth">${esc(nm ? X.on : X.os)}</span><ul>${open.all.map((q, i) => `<li>${esc(voxGl(q))}${open.one && !i ? ` <i>(${esc(X.ol)})</i>` : ''}</li>`).join('')}</ul></div>`; return; }
  const lab = !x.k ? X[x.v] : [x.w, ...x.o.map(q => q.w)].every(isName) ? X.n : X.s, link = q => x.t === '-' ? '' : `<a href="#lexicon/${encodeURIComponent(q.w[0])}" lang="grc">${esc(q.w[0])}</a> — `;
  el.innerHTML = `<span class="pth">${esc(lab)}</span> ${x.o.map(q => link(q) + esc(voxGl(q.w))).join('; ')}` + (!x.k && x.t === 'm' && /aorist passive/.test(parse) ? `<div class="men">${esc(X.p)}</div>` : '');
}
function mainInfo(L) {
  const el = $('mainent'); if (!el) return;
  if (!L[7]) { el.hidden = true; return; }
  const X = MAINT[S.lang] || MAINT.en, M = D.L.find(l => l[0] === L[7]);
  const g = M ? gloss(M) : '';
  el.innerHTML = `<span class="pth">${esc(X.h)}:</span> <a href="#lexicon/${encodeURIComponent(L[7])}" lang="grc">${esc(M ? M[1] : L[7])}</a>${g ? ' — ' + esc(g) : ''}` +
    (L[0] === 'εἶμι' || L[0].endsWith(EIMI_TAG) ? `<div class="men">${esc(X.eimi)}</div>` : '');
  el.hidden = false;
}
// dictionary entries in the word card: first two meanings, the rest behind "more…"
function dictCut(v) {
  let cut = v.length;
  const m = v.search(/\s3[.)]\s/);
  if (m > 0) cut = m;
  else if (/\s2[.)]\s/.test(v)) cut = v.length;
  else { const seg = v.split('; '); if (seg.length > 2) cut = seg.slice(0, 2).join('; ').length; }
  if (cut > 220) { const sp = v.lastIndexOf(' ', 220); cut = sp > 80 ? sp : 220; }
  return cut >= v.length - 15 ? v.length : cut;
}
function dictDraw(el, head, v, imgs = '') {
  const cut = dictCut(v);
  if (cut >= v.length) { el.innerHTML = head + esc(v) + imgs; return; }
  const draw = open => {
    el.innerHTML = head + esc(open ? v : v.slice(0, cut).replace(/[;,:\s]+$/, '') + ' …') + ` <button class="lsjm">${esc((open ? LSJL : LSJM)[S.lang] || (open ? LSJL : LSJM).en)}</button>` + (open ? imgs : '');
    el.querySelector('.lsjm').onclick = e => { e.stopPropagation(); draw(!open); };
  };
  draw(false);
}
// ---------- E. Cherny's Greek-Russian dictionary (data/chdict.json: lemma -> text) ----------
let CHD = null;
const loadChd = () => CHD || (CHD = fetch('data/chdict.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const CHDH = { ru: 'Черный', en: 'Cherny (Russian)', ka: 'ჩერნი (რუს.)' };
function chdInfo(lem) {
  $('chd').hidden = true; if (!S.dict.chd) return;
  loadChd().then(C => { const v = C[lem];
    if (!v || !$('card').classList.contains('on') || $('lem').dataset.l !== lem) return;
    dictDraw($('chd'), `<span class="pth">${esc(CHDH[S.lang] || CHDH.ru)}:</span> `, v);
    $('chd').hidden = false; }); }
// ---------- A. D. Weisman, Greek-Russian dictionary (1899, public domain), OCR of the scan; data/weisman.json: lemma -> entry ----------
let WSM = null;
const loadWsm = () => WSM || (WSM = fetch('data/weisman.json?v=c1796545872').then(r => r.json()).catch(() => ({})));
const WSMH = { ru: 'Вейсман', en: 'Weisman (Russian)', ka: 'ვეისმანი (რუს.)' };
const WSMN = { ru: 'распознано по скану 1899 г., возможны опечатки', en: 'OCR of the 1899 edition, typos possible', ka: '1899 წლის სკანის ამოცნობა, შესაძლოა შეცდომები' };
function wsmHTML(v, el, H = WSMH, N = WSMN) {
  const pics = [...v.matchAll(/⟦([\w-]+)⟧/g)].map(m => m[1]);   // Krause illustrations
  v = v.replace(/\s*⟦[\w-]+⟧/g, '');
  const imgs = pics.map(n => `<img class="krimg" src="data/krause_img/${esc(n)}.png" alt="" loading="lazy">`).join('');
  const head = `<span class="pth" title="${esc(N[S.lang] || N.en)}">${esc(H[S.lang] || H.ru)}:</span> `;
  dictDraw(el, head, v, imgs);
}
function wsmInfo(lem) {
  const el = $('wsm'); el.hidden = true; if (!S.dict.wsm) return;
  loadWsm().then(W => { const v = W[lem];
    if (!v || !$('card').classList.contains('on') || $('lem').dataset.l !== lem) return;
    wsmHTML(v, el); el.hidden = false; }); }
// ---------- Krause, Homeric dictionary (Russian, pre-1918, public domain; typed text from BHTA weissman/krause DBs); data/krause.json ----------
let KRS = null;
const loadKrs = () => KRS || (KRS = fetch('data/krause.json?v=k1796553479').then(r => r.json()).catch(() => ({})));
const KRSH = { ru: 'Краузе (Гомер)', en: 'Krause, Homer (Russian)', ka: 'კრაუზე, ჰომეროსი (რუს.)' };
const KRSN = { ru: 'словарь к Гомеру, дореволюционное издание', en: 'Homeric dictionary, pre-1918 edition', ka: 'ჰომეროსის ლექსიკონი, 1918-მდე' };
function krsInfo(lem) {
  const el = $('krs'); el.hidden = true; if (!S.dict.krs) return;
  loadKrs().then(K => { const v = K[lem];
    if (!v || !$('card').classList.contains('on') || $('lem').dataset.l !== lem) return;
    wsmHTML(v, el, KRSH, KRSN); el.hidden = false; }); }
// ---------- LSJ (Perseus, CC BY-SA; data/lsj.json: lemma -> condensed senses) ----------
let LSJ = null;
const loadLsj = () => LSJ || (LSJ = fetch('data/lsj.json?v=c1796545872').then(r => r.json()).catch(() => ({})));
const LSJM = { en: 'more…', ru: 'ещё…', ka: 'მეტი…' }, LSJL = { en: 'less', ru: 'свернуть', ka: 'აკეცვა' };
function lsjInfo(lem) {
  const el = $('lsj'); el.hidden = true; if (!S.dict.lsj) return;
  loadLsj().then(D => { const v = D[lem];
    if (!v || !$('card').classList.contains('on') || $('lem').dataset.lsj !== lem) return;
    dictDraw(el, `<span class="pth" title="${esc(ux().lsj)}">${esc(ux().lsj)}:</span> `, v);
    el.hidden = false; }); }
// ---------- fixed expressions (data/idioms.json: id -> [greek, ru, en, ka]; D.I = [[token idx...], id]) ----------
let IDM = null;
const loadIdm = () => IDM || (IDM = fetch('data/idioms.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const IDMX = { ru: 'Конструкция с ', en: 'Construction with ', ka: 'კონსტრუქცია: ' }, IDMG = { echo: 'ἔχω', epi: 'ἐπί' };   // uses of ἔχω (ids echo_…, tools/echo_uses.tsv): grammar, not a fixed expression
const IDMH = { ru: 'Устойчивое выражение', en: 'Fixed expression', ka: 'მყარი გამოთქმა' };
function idmMark(ks) {
  document.querySelectorAll('.id-m').forEach(e => e.classList.remove('id-m'));
  ks.forEach(k => document.querySelector(`[data-i="${k + 1}"]`)?.classList.add('id-m'));
}
function idmInfo(i) {
  const el = $('idm'); el.hidden = true; idmMark([]);
  const occ = (D.I || []).filter(m => m[0].includes(i)); if (!occ.length) return;
  loadIdm().then(T => {
    if (!$('card').classList.contains('on') || !sel || +sel.dataset.i !== i + 1) return;
    const lg = glossLang(), k = lg === 'ru' ? 1 : lg === 'ka' ? 3 : 2;
    el.innerHTML = occ.map(([ks, id]) => { const r = T[id]; if (!r) return '';
      return `<div class="cxb idb"><div class="cxh">${(IDMG[id.split('_')[0]] ? esc(IDMX[lg] || IDMX.en) + `<span lang="grc" style="text-transform:none;font-size:14px">${IDMG[id.split('_')[0]]}</span>` : esc(IDMH[lg] || IDMH.en))}</div><div class="cxn" lang="grc">${esc(r[0])}</div>` +
        `<div class="cxe">${esc(r[k] || r[2])}</div><div class="cxw"><b lang="grc">${esc(ks.map((x, j) => (j && x - ks[j - 1] > 1 ? '… ' : '') + D.W[x][0]).join(' '))}</b></div></div>`; }).join('');
    el.hidden = false; idmMark([].concat(...occ.map(m => m[0])));
  });
}
// ---------- degrees of comparison: shown in #pt for comparative / superlative forms ----------
const DEGH = { ru: ['сравнительная степень', 'превосходная степень'], en: ['comparative', 'superlative'], ka: ['შედარებითი ხარისხი', 'აღმატებითი ხარისხი'] };
const DEGX = { // irregular / common: lemma -> [comparative [ru, en, ka], superlative [ru, en, ka]]
  'ἀγαθός': [['лучший', 'better', 'უკეთესი'], ['наилучший, самый лучший', 'best', 'საუკეთესო']],
  'κακός': [['худший', 'worse', 'უარესი'], ['наихудший', 'worst', 'ყველაზე ცუდი']],
  'πολύς': [['больший, более многочисленный', 'more', 'მეტი'], ['наибольший, самый многочисленный', 'most', 'ყველაზე მეტი, უმეტესი']],
  'μέγας': [['больший', 'greater, larger', 'უფრო დიდი'], ['величайший, самый большой', 'greatest, largest', 'უდიდესი']],
  'μικρός': [['меньший', 'smaller, less', 'უფრო პატარა'], ['наименьший', 'smallest, least', 'უმცირესი']],
  'ὀλίγος': [['меньший (числом)', 'fewer, less', 'უფრო ცოტა'], ['наименьший, очень немногие', 'fewest, least', 'ყველაზე ცოტა']],
  'καλός': [['более прекрасный', 'more beautiful, finer', 'უფრო ლამაზი'], ['прекраснейший', 'most beautiful, finest', 'ულამაზესი']],
  'κρατύς': [['более сильный, лучший', 'stronger, better', 'უფრო ძლიერი'], ['сильнейший, наилучший', 'strongest, best', 'უძლიერესი']],
  'ῥᾴδιος': [['более лёгкий', 'easier', 'უფრო ადვილი'], ['легчайший', 'easiest', 'ყველაზე ადვილი']],
  'ταχύς': [['более быстрый', 'faster, quicker', 'უფრო სწრაფი'], ['быстрейший', 'fastest, quickest', 'ყველაზე სწრაფი']],
  'μάλα': [['больше, скорее', 'more, rather', 'უფრო'], ['больше всего, особенно', 'most, especially', 'ყველაზე მეტად']],
  'ἐχθρός': [['более враждебный', 'more hostile', 'უფრო მტრული'], ['злейший (враг)', 'most hostile, worst (enemy)', 'უმტრესი']],
  'πρότερος': [['прежний, более ранний (πρότερον — раньше)', 'former, earlier (πρότερον - before)', 'წინა, ადრინდელი (πρότερον - ადრე)'], ['первый', 'first', 'პირველი']],
  'ὕστερος': [['последующий, более поздний (ὕστερον — позже)', 'later, latter (ὕστερον - later)', 'შემდგომი, უფრო გვიანი'], ['последний', 'last', 'უკანასკნელი']],
  'ἥσσων': [['более слабый, худший, уступающий', 'weaker, inferior', 'უფრო სუსტი, ნაკლები'], ['слабейший, наименьший (ἥκιστα — меньше всего)', 'weakest, least', 'ყველაზე სუსტი, უმცირესი']],
  'μείων': [['меньший', 'less, smaller', 'ნაკლები'], ['наименьший', 'least', 'უმცირესი']],
  'ἐλαχύς': [['меньший', 'smaller, less', 'უფრო მცირე'], ['наименьший', 'smallest, least', 'უმცირესი']],
  'κρείσσων': [['более сильный, лучший', 'stronger, better', 'უფრო ძლიერი, უკეთესი'], ['сильнейший, наилучший', 'strongest, best', 'უძლიერესი']],
  'ἐχθίων': [['более ненавистный, более враждебный', 'more hateful, more hostile', 'უფრო საძულველი'], ['самый ненавистный, злейший', 'most hateful', 'ყველაზე საძულველი']],
  'πρέσβυς': [['старший, более старый', 'older, elder', 'უფროსი'], ['старейший, самый старший', 'oldest, eldest', 'უხუცესი']],
  'γεραιός': [['старший, более старый', 'older, elder', 'უფროსი'], ['старейший', 'oldest', 'უხუცესი']],
  'ἦκα': [['меньше', 'less', 'უფრო ნაკლებად'], ['меньше всего, вовсе не', 'least, not at all', 'ყველაზე ნაკლებად']],
  'ἐγγύς': [['ближе', 'nearer', 'უფრო ახლოს'], ['ближе всего', 'nearest', 'ყველაზე ახლოს']],
  'βελτίων': [['лучший', 'better', 'უკეთესი'], ['наилучший', 'best', 'საუკეთესო']],
  'λωΐων': [['лучший, более желательный', 'better, more desirable', 'უკეთესი'], ['наилучший', 'best', 'საუკეთესო']],
  'φίλος': [['более милый, более дорогой', 'dearer', 'უფრო ძვირფასი'], ['самый милый, дражайший', 'dearest', 'უძვირფასესი']] };
const ENSYN = new Set('strong weak rich poor wise old young new great small short long fast quick hard harsh sweet safe dear near high low deep brave bold fair true swift light wide few slow kind clear close late large big cheap broad narrow thick thin rough calm wild dark bright cold warm hot dry wet pure easy happy ready mighty wealthy worthy heavy early angry holy lucky noble gentle simple'.split(' '));
function enDeg(w, sup) {
  const irr = { bad: ['worse', 'worst'], good: ['better', 'best'], little: ['less', 'least'], much: ['more', 'most'], many: ['more', 'most'], far: ['farther', 'farthest'] };
  if (irr[w]) return irr[w][sup ? 1 : 0];
  if (!ENSYN.has(w)) return (sup ? 'most ' : 'more ') + w;
  if (/[^aeiou]y$/.test(w)) return w.slice(0, -1) + (sup ? 'iest' : 'ier');
  if (/e$/.test(w)) return w + (sup ? 'st' : 'r');
  if (/[^aeiou][aeiou][bdgmnpt]$/.test(w)) w += w.slice(-1);
  return w + (sup ? 'est' : 'er');
}
const DEGG = { // lemma -> [comparative, superlative] Greek forms
  'ἀγαθός': ['ἀμείνων, βελτίων, κρείττων', 'ἄριστος, βέλτιστος, κράτιστος'], 'κακός': ['κακίων, χείρων, ἥττων', 'κάκιστος, χείριστος, ἥκιστα'],
  'πολύς': ['πλείων (πλέων)', 'πλεῖστος'], 'μέγας': ['μείζων', 'μέγιστος'], 'μικρός': ['μικρότερος, ἐλάττων', 'μικρότατος, ἐλάχιστος'],
  'ὀλίγος': ['ἐλάττων, μείων', 'ὀλίγιστος, ἐλάχιστος'], 'καλός': ['καλλίων', 'κάλλιστος'], 'κρατύς': ['κρείττων', 'κράτιστος'],
  'ῥᾴδιος': ['ῥᾴων', 'ῥᾷστος'], 'ταχύς': ['θάττων (θάσσων)', 'τάχιστος'], 'μάλα': ['μᾶλλον', 'μάλιστα'], 'ἐχθρός': ['ἐχθίων', 'ἔχθιστος'],
  'πρότερος': ['πρότερος', 'πρῶτος'], 'ὕστερος': ['ὕστερος', 'ὕστατος'], 'ἥσσων': ['ἥσσων (ἥττων)', 'ἥκιστος (ἥκιστα)'],
  'ἐλαχύς': ['ἐλάσσων (ἐλάττων)', 'ἐλάχιστος'], 'κρείσσων': ['κρείσσων (κρείττων)', 'κράτιστος'], 'ἐχθίων': ['ἐχθίων', 'ἔχθιστος'],
  'πρέσβυς': ['πρεσβύτερος', 'πρεσβύτατος'], 'γεραιός': ['γεραίτερος', 'γεραίτατος'], 'ἦκα': ['ἧσσον (ἧττον)', 'ἥκιστα'],
  'ἐγγύς': ['ἐγγύτερον, ἐγγυτέρω', 'ἐγγύτατα, ἐγγυτάτω'], 'βελτίων': ['βελτίων', 'βέλτιστος'], 'λωΐων': ['λῴων', 'λῷστος'],
  'φίλος': ['φιλαίτερος, φίλτερος', 'φιλαίτατος, φίλτατος'], 'μείων': ['μείων', 'ἐλάχιστος'],
  'ἡδύς': ['ἡδίων', 'ἥδιστος'], 'αἰσχρός': ['αἰσχίων', 'αἴσχιστος'], 'ἀλγεινός': ['ἀλγίων, ἀλγεινότερος', 'ἄλγιστος, ἀλγεινότατος'],
  'μακρός': ['μακρότερος, μάσσων', 'μακρότατος, μήκιστος'], 'μάσσων': ['μάσσων', 'μήκιστος'], 'βραδύς': ['βραδύτερος, βραδίων', 'βραδύτατος, βράδιστος'],
  'ἐχθρός': ['ἐχθίων', 'ἔχθιστος'] };
DEGG['πλείων'] = DEGG['πολύς']; DEGG['κράτιστος'] = DEGG['κρείττων'] = DEGG['κρείσσων']; DEGG['λωίων'] = DEGG['λωΐων'];
// regular -τερος / -τατος: rebuild both nominatives from the attested form
function degForms(form, adv) {
  const f = form.normalize('NFD').toLowerCase(), m = /^(.*)τ[εα]́?[ρτ][^τρ]*$/.exec(f); if (!m) return null;
  let st = m[1];
  if (adv && /ω$/.test(f)) { st = st.replace(/́/g, '').normalize('NFC'); return [st + 'τέρω', st + 'τάτω']; }
  if (!/[́̀͂]/.test(st)) { // accent moved to the suffix (χαλεπωτάτου): put the acute back on the stem's last vowel
    const i = st.search(/[αεηιουω][̓̔̈]*[^αεηιουω]*$/); if (i < 0) return null;
    st = st.slice(0, i + 1) + '́' + st.slice(i + 1); }
  st = st.normalize('NFC');
  return adv ? [st + 'τερον', st + 'τατα'] : [st + 'τερος', st + 'τατος'];
}
function degGloss(L, sup, lg, k) {
  let v = DEGX[L[0]] && DEGX[L[0]][sup ? 1 : 0][k]; if (v) return v;
  if (L[2] !== 'adjective' && L[2] !== 'adverb') return;
  const adv = L[2] === 'adverb';
  const g = (lg === 'ru' ? L[4] : lg === 'ka' ? L[6] : L[3]) || L[3] || '';
  if (/[Ͱ-Ͽἀ-῿]/.test(g.split('\n')[0]) || /^(более|самый|more |most )/.test(g)) return;
  let ws = g.split('\n')[0].replace(/\([^)]*\)/g, '').split(';')[0].split(',').map(x => x.trim().replace(/^very /, ''))
    .filter(x => x && !/^(I |to |of |one's )/.test(x));
  if (k === 1 && ws.some(x => !/ /.test(x))) ws = ws.filter(x => !/ /.test(x));
  ws = ws.slice(0, 2);
  if (!ws.length) return;
  return ws.map(w => k === 0 ? (sup ? (adv ? 'наиболее ' : 'самый ') : 'более ') + w : k === 2 ? (sup ? 'ყველაზე ' : 'უფრო ') + w : adv ? (sup ? 'most ' : 'more ') + w : enDeg(w, sup)).join(', ');
}
function degInfo(L, p, form) {
  const m = /\((comparative|superlative)\)/.exec(p || ''); if (!m) return;
  const sup = m[1] === 'superlative', lg = glossLang(), k = lg === 'ru' ? 0 : lg === 'ka' ? 2 : 1;
  const gr = DEGG[L[0]] || degForms(form || '', L[2] === 'adverb') || [];
  const rows = [0, 1].map(j => { const v = degGloss(L, !!j, lg, k); if (!v && !gr[j]) return '';
    const h = `<span class="pth">${esc((DEGH[lg] || DEGH.en)[j])}:</span> `;
    const body = (gr[j] ? `<span lang="grc">${esc(gr[j])}</span>` + (v ? ' — ' : '') : '') + esc(v || '');
    return `<div${j === (sup ? 1 : 0) ? ' class="degc"' : ''}>${h}${body}</div>`; }).filter(Boolean);
  if (!rows.length) return;
  $('pt').innerHTML = rows.join('');
  $('pt').hidden = false;
}
// ---------- participle meanings (data/ptc.json: lemma -> {"aor-act": [ru, en, ka], ...}) ----------
let PTC = null;
const loadPtc = () => PTC || (PTC = fetch('data/ptc.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const PTCH = { ru: 'как причастие', en: 'as participle', ka: 'მიმღეობად' };
function ptcKey(p) {
  const m = /(future perfect|present|aorist|perfect|future|pluperfect) (active|middle\/passive|middle|passive) participle/.exec(p || '');
  if (!m) return null;
  const tn = { 'future perfect': 'perf', pluperfect: 'perf', present: 'pres', aorist: 'aor', perfect: 'perf', future: 'fut' }[m[1]];
  return tn + '-' + { active: 'act', 'middle/passive': 'mid', middle: 'mid', passive: 'pass' }[m[2]];
}
function ptcInfo(lem, p) {
  const k = ptcKey(p); if (!k) return;
  const c0 = CSEQ; loadPtc().then(T => { if (stale(c0)) return; const r = T[lem] && T[lem][k];
    if (!r || !$('card').classList.contains('on') || $('lem').dataset.v !== lem) return;
    const lg = glossLang(), v = lg === 'ru' ? r[0] : lg === 'ka' ? (r[2] || r[1]) : r[1];
    $('pt').innerHTML = `<span class="pth">${esc(PTCH[lg] || PTCH.en)}:</span> ${esc(v)}`;
    $('pt').hidden = false; }); }
// ---------- verb government (data/gov.json: lemma -> [[code, ru, en, ka, form?], ...]) ----------
let GOV = null;
const loadGov = () => GOV || (GOV = fetch('data/gov.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const GOVT = {
  ru: { h: 'Управление', '0': 'без доп.', g: 'род.', n: 'им.', d: 'дат.', a: 'вин.', i: 'инф.', p: 'прич.', aa: '2 вин.' },
  en: { h: 'Government', '0': 'no object', g: 'gen.', n: 'nom.', d: 'dat.', a: 'acc.', i: 'inf.', p: 'ptc.', aa: '2 acc.' },
  ka: { h: 'მართვა', '0': 'უობიექტო', g: 'ნათ.', n: 'სახ.', d: 'მიც.', a: 'ბრალ.', i: 'ინფ.', p: 'მიმღ.', aa: '2 ბრალ.' } };
const govLabel = (c, X) => c === '0' ? X['0'] : '+ ' + (c === 'aa' ? X.aa : c.split('').map(k => X[k]).join(' + '));
const govCls = c => c === '0' ? 'nil' : c === 'i' || c === 'p' ? 'inf' : c[0] === 'g' ? 'gen' : c[0] === 'd' || c === 'nd' ? 'dat' : 'acc';
const itl = s => esc(s).replace(/_([^_]+)_/g, '<i>$1</i>');
// of the two words of a verb: a row that names the middle (διαλέγομαι + dat.) belongs to it alone
const voxGov = (rows, v) => { const R = rows && v ? rows.filter(r => /μαι$/.test(r[4] || '') === (v === 'm')) : rows; return R && R.length ? R : null; };
function govInfo(lem, vox) {
  loadGov().then(G => {
    const rows = voxGov(G[lem], vox && vox.t !== '*' && vox.t !== '-' && vox.t);
    if (!rows || !$('card').classList.contains('on') || $('lem').dataset.v !== lem) return;
    const lg = glossLang(), k = lg === 'ru' ? 1 : lg === 'ka' ? 3 : 2, X = GOVT[lg] || GOVT.en;
    $('gov').innerHTML = `<div class="govh">${esc(X.h)}</div>` + rows.map(r =>
      `<div class="govr">${r[4] ? `<b lang="grc">${esc(r[4])}</b> ` : ''}<span class="gc ${govCls(r[0])}">${esc(govLabel(r[0], X))}</span> ${itl(r[k] || r[2])}` +
      (r[5] ? `<div class="gove"><span lang="grc">${esc(r[5])}</span> — <a href="#${esc(r[7])}">${esc(r[6])}</a></div>` : '') + '</div>').join('');
    $('gov').hidden = false;
  });
}
// ---------- prepositions: case taken in this place + meanings (data/preps.json: lemma -> {g|d|a: [ru, en, ka]}) ----------
let PREPS = null;
const loadPreps = () => PREPS || (PREPS = fetch('data/preps.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const PREPH = { ru: 'здесь', en: 'here', ka: 'აქ' };
const PRENC = { ru: 'падеж в этом месте не установлен', en: 'the case is not determinable here', ka: 'ბრუნვა ამ ადგილას დაუდგენელია' };
// the block follows the word's function in this place (token parse), not the dictionary part of speech;
// crasis parses name the preposition after "·" (κἀν = καί + ἐν)
const isPrep = p => /^preposition|· preposition/.test(p || '');
function prepCase(i, lem) {
  // governed case precomputed at build time (tools/prep_cases.py + reviewed tools/prep_case_fixes.tsv); "" = no mark
  if (D.PC && Object.prototype.hasOwnProperty.call(D.PC, i)) return D.PC[i] || null;
  const CS = { genitive: 'g', dative: 'd', accusative: 'a' };
  const post = lem === 'ἕνεκα' || lem === 'χάριν';
  for (let k = 1; k <= 5; k++) {
    const j = post ? i - k : i + k, w = D.W[j]; if (!w) break;
    const m = /(genitive|dative|accusative)/.exec(D.P[w[2]][0]); if (m) return CS[m[1]];
    if (/^(verb|preposition)/.test(D.P[w[2]][0])) break;
  }
  return null;
}
function prepInfo(lem, i) {
  const c0 = CSEQ; loadPreps().then(T => { if (stale(c0)) return;
    const r = T[lem]; if (!r || !$('card').classList.contains('on') || $('lem').dataset.l !== lem) return;
    const lg = glossLang(), k = lg === 'ru' ? 0 : lg === 'ka' ? 2 : 1, X = GOVT[lg] || GOVT.en, c = prepCase(i, lem);
    const cs = ['g', 'd', 'a'].filter(x => r[x]).sort((a, b) => (b === c) - (a === c));
    $('gov').innerHTML = `<div class="govh">${esc(X.h)}</div>` + cs.map(x =>
      `<div class="govr${c && x !== c ? ' dim' : ''}"><b lang="grc">${esc(lem)}</b> <span class="gc ${govCls(x)}">${esc(govLabel(x, X))}</span> ${esc(r[x][k] || r[x][1])}` +
      (x === c && cs.length > 1 ? ` <span class="here">← ${esc(PREPH[lg] || PREPH.en)}</span>` : '') + '</div>').join('') +
      (!c && cs.length > 1 ? `<div class="govr dim">${esc(PRENC[lg] || PRENC.en)}</div>` : '');
    $('gov').hidden = false;
  });
}
let NOUNS = null, parOpen = false, curNoun = null, ADJS = null, curAdj = null;
const loadAdjs = () => ADJS || (ADJS = fetch('data/adjs.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
// pronoun paradigms (tools/nominal_tables.tsv): same format, a[6] = 0 three genders, 1 m./f. + n., 2 no gender; no article
let PRONS = null; const loadProns = () => PRONS || (PRONS = fetch('data/prons.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const GSH = { en: { m: 'm.', f: 'f.', n: 'n.', mf: 'm./f.' }, ru: { m: 'м.', f: 'ж.', n: 'ср.', mf: 'м./ж.' }, ka: { m: 'მამრ.', f: 'მდედრ.', n: 'საშ.', mf: 'მამრ./მდედრ.' } };
// adjective paradigm: data/adjs.json = {lemma: [m, f, n (10 forms each, '|'), m/f/n status ('a' attested in the corpus, 'g' generated), two-ending]}
// the two files side by side: the part of speech of a lemma does not say in which of them its table stands (δεῖνα, οὔτις)
const loadAdjPro = lem => Promise.all([loadProns(), loadAdjs(), loadTeos()]).then(([P, A]) => ({ a: P[lem] || A[lem], pron: !!P[lem] }));
// verbal adjectives in -τέος (tools/verbal_adjectives.py, data/teos.json): {word: [verb, government, f a personal form is found | p possible, none found | n there is no such construction | o open]}
let TEOS = null, TEO = {}; const loadTeos = () => TEOS || (TEOS = fetch('data/teos.json?v=c1798200343').then(r => r.json()).then(d => TEO = d).catch(() => ({})));
const TEOT = {
  en: { of: 'Verbal adjective of {v}.', A: 'accusative', G: 'genitive', D: 'dative', I: 'infinitive or clause', or: 'or', per: 'Personal: “to be …”, agrees with its subject.', imp: 'Impersonal: -τέον, rarely -τέα, “one must …”{o}; the one who must stands in the dative, sometimes in the accusative.', obj: ', object in the {c}', inf: ', with {c}',
    f: '', p: 'No personal form was found in our evidence: those forms are a model; they are possible, because the verb has an accusative object.', n: 'Only impersonal: the verb has no accusative object, so there is no personal construction, and the word is not declined.', o: 'Whether it can also be personal (“to be …”) is open: no such form was found, and none is made up here.' },
  ru: { of: 'Отглагольное прилагательное от {v}.', A: 'винительном', G: 'родительном', D: 'дательном', I: 'инфинитивом или придаточным', or: 'или', per: 'Личная конструкция: «тот, кого (то, что) следует …», согласуется с подлежащим.', imp: 'Безличная конструкция: -τέον, реже -τέα, «нужно …»{o}; тот, кто должен, стоит в дательном, иногда в винительном.', obj: ', дополнение в {c} падеже', inf: ', с {c}',
    f: '', p: 'Личных форм в наших источниках не найдено: эти формы — образец; они возможны, так как у глагола есть дополнение в винительном.', n: 'Только безлично: у глагола нет дополнения в винительном, поэтому личной конструкции нет, и слово не склоняется.', o: 'Возможна ли и личная конструкция — вопрос открытый: такой формы не найдено, и здесь она не придумана.' },
  ka: { of: '{v}-ს ზმნური ზედსართავი.', A: 'ბრალდებითში', G: 'ნათესაობითში', D: 'მიცემითში', I: 'ინფინიტივით ან დამოკიდებული წინადადებით', or: 'ან', per: 'პირიანი კონსტრუქცია: „უნდა იქნეს …“, ეთანხმება ქვემდებარეს.', imp: 'უპირო კონსტრუქცია: -τέον, იშვიათად -τέα, „საჭიროა …“{o}; ის, ვისაც მართებს, მიცემითშია, ზოგჯერ ბრალდებითში.', obj: ', დამატება {c}', inf: ', {c}',
    f: '', p: 'პირიანი ფორმა ჩვენს წყაროებში არ მოიძებნა: ეს ფორმები ნიმუშია; შესაძლებელია, რადგან ზმნას დამატება ბრალდებითში აქვს.', n: 'მხოლოდ უპირო: ზმნას ბრალდებითში დამატება არა აქვს, ამიტომ პირიანი კონსტრუქცია არ არსებობს და სიტყვა არ იბრუნვის.', o: 'შეიძლება თუ არა პირიანი კონსტრუქციაც („უნდა იქნეს …“) — ღია საკითხია: ასეთი ფორმა არ მოიძებნა და აქ არ არის გამოგონილი.' } };
function teoNote(lem) {
  const x = TEO[lem], X = TEOT[S.lang] || TEOT.en; if (!x) return ''; const cs = [...x[1]].filter(c => 'AGD'.includes(c)).map(c => X[c]), whole = x[2] === 'f' || x[2] === 'p';
  const o = (cs.length ? X.obj.replace('{c}', cs.join(` ${X.or} `)) : '') + (x[1].includes('I') ? X.inf.replace('{c}', X.I) : '');
  return [X.of.replace('{v}', x[0]), whole ? X.per : '', X.imp.replace('{o}', o), X[x[2]]].filter(Boolean).map(t => `<p class="note">${esc(t)}</p>`).join('');
}
// degrees of comparison (tools/degree_tables.py, data/degs.json): deg: lemma → [comparatives, superlatives], each with its own table in tab; '=lemma:word' the table of another word that also serves here (κρείττων for ἀγαθός);
// adv the same for the adverbs, which are not declined; own: the table of data/adjs.json is itself a comparative or superlative; gl: meanings of the irregular words
let DEGS = null; const loadDegs = () => DEGS || (DEGS = fetch('data/degs.json?v=c1798196003').then(r => r.json()).catch(() => ({ deg: {}, tab: {}, adv: {}, own: {}, gl: {} })));
const DGT = {
  en: { p: 'Positive', c: 'Comparative', s: 'Superlative', adv: 'adverb', no: 'The adverbs are not declined.', nn: 'The neuter of the adjective may have the same form.', own: 'A word of its own (dictionary: {l}); it also serves as a degree of {p}, not always in the same sense.', adj: 'adjective', out: 'The form of the text itself does not stand in this table.', many: 'The form of the text stands in none of these tables; choose one.' },
  ru: { p: 'Положительная', c: 'Сравнительная', s: 'Превосходная', adv: 'наречие', no: 'Наречия не склоняются.', nn: 'Средний род прилагательного может иметь ту же форму.', own: 'Самостоятельное слово (в словаре — {l}); служит и степенью к {p}, но не всегда в том же значении.', adj: 'прилагательное', out: 'Самой формы текста в этой таблице нет.', many: 'Формы текста нет ни в одной из этих таблиц; выберите таблицу.' },
  ka: { p: 'დადებითი', c: 'შედარებითი', s: 'აღმატებითი', adv: 'ზმნიზედა', no: 'ზმნიზედები არ იბრუნვის.', nn: 'ზედსართავის საშუალო სქესს შეიძლება იგივე ფორმა ჰქონდეს.', own: 'დამოუკიდებელი სიტყვა (ლექსიკონში — {l}); {p}-ის ხარისხადაც იხმარება, მაგრამ არა ყოველთვის იმავე მნიშვნელობით.', adj: 'ზედსართავი', out: 'თვით ტექსტის ფორმა ამ ცხრილში არ არის.', many: 'ტექსტის ფორმა არცერთ ამ ცხრილში არ არის; აირჩიეთ ცხრილი.' } };
const DST = {};      // the box on the card (pd) and the one in the lexicon (lnoun): what is shown, which degree is chosen
const degOf = p => (/\((comparative|superlative)\)/.exec(p || '') || ['', ''])[1][0] || '';
const degName = x => x[0] === '=' ? x.slice(x.indexOf(':') + 1) : x;
// a word of the text as the tables write it: acute for grave, without the second accent of an enclitic, small letter (tools/degree_tables.py, like): Ἄμεινόν = ἄμεινον; and is it this form, whole or elided (βέλτιστ’, φίλταθ’)
function degPlain(f) { let n = 0; return f.normalize('NFD').replace(/\u0300/g, '\u0301').replace(/[\u0301\u0342]/g, x => n++ ? '' : x).normalize('NFC').toLowerCase(); }
// elided only by a short vowel (α, ε, ι, ο; no consonant, no diphthong, not the long ᾱ of -τέρᾱ); π, τ, κ become φ, θ, χ before a rough breathing and only there: nxt = the next word of the text
function degRough(w) { const m = /^[^\p{L}]*([αεηιουω][αεηιουω]?[\u0300-\u036f]*)/iu.exec((w || '').normalize('NFD')); return !!m && m[1].includes('\u0314'); }
function degLike(w, y, nxt) { const f = degPlain(w), c = degPlain(y); if (f === c || f === c + 'ν' && /[σξψ]ι$/.test(c)) return true;
  if (!/[’᾽']$/.test(f) || !/[αειο]$/.test(c) || /[αεου]ι$/.test(c) || c.endsWith('τέρα')) return false;
  const s = c.slice(0, -1), h = { 'τ': 'θ', 'π': 'φ', 'κ': 'χ' }[s.slice(-1)]; return f.slice(0, -1) === (h && degRough(nxt) ? s.slice(0, -1) + h : s); }
// the degree of a card: named in its parse, or that of the word itself (πρῶτος is a superlative whether the card says so or not)
function degHere(G, lem, parse) { return degOf(parse) || G.own[lem] || ''; }
// the table that has the form of this card in the cell of its parse (gender, number, case; an adverb: the neuter it comes from), and that form as the table writes it. No such cell (a dialect form, a crasis): the form is null and nothing is marked;
// then the only table of this degree, or '?' = none is chosen, for more than one is possible. '' = the positive
function degCells(v, c, adv) {
  if (adv) return [v[2].split('|')[3], v[2].split('|')[8]]; if (!c) return [];
  const g = c.g >= 0 ? [c.g] : c.com ? [0, 1] : [0, 1, 2]; return g.map(g => c.n === 'dual' ? ((v[7] || [])[g] || '').split('|')[+(c.c === 1 || c.c === 2)] : v[g].split('|')[c.c + (c.n === 'plural' ? 5 : 0)]).filter(Boolean);
}
function degPick(G, lem, form, parse, nxt) {
  const d = degHere(G, lem, parse); if (!d || !G.deg[lem]) return ['', null];
  let y0 = null; const c = proCell(parse), adv = /(^|· )adverb\b/.test(parse || ''), l = G.deg[lem][d === 's' ? 1 : 0], has = x => { const v = G.tab[degName(x)];
    return !!v && !!form && degCells(v, c, adv).some(w => w.split('/').some(z => degLike(form, z, nxt) && (y0 = z))); };
  // a crasis (ὤριστε, τοὔλαττον): the form hidden in it, letter for letter after its first vowel; that the card is right is checked by tools/degree_tables.py (crased)
  const hid = x => { const v = G.tab[degName(x)], b = s => noAcc(degPlain(s)).normalize('NFD').replace(/[\u0313\u0314\u0308]/g, '').normalize('NFC'); return !!v && !!form && degCells(v, c, false).some(w => w.split('/').some(z => b(form).endsWith(b(z).slice(1)) && (y0 = z))); };
  const x = l.find(/^crasis of /.test(parse || '') ? hid : has); return x ? [x, y0] : [l.length > 1 && form ? '?' : l[0] || '', null];
}
function degBoxHTML(id) {
  const S0 = DST[id]; if (!S0) return ''; const { a, form, pron, parse, lem, G } = S0, X = DGT[S.lang] || DGT.en, L = G.deg[lem] || [[], []], A = G.adv[lem] || [[], []], own = degHere(G, lem, parse), pos = a && !G.own[lem];
  if (!L.some(x => x.length) && !A.some(x => x.length)) return a ? adjParHTML(a, form, pron, parse, lem) : '';
  const adv = /(^|· )adverb\b/.test(parse || ''), cur = S0.deg, head = a && a !== 'indecl' ? (a[0].split('|')[0] || a[2].split('|')[0] || lem) : lem;
  const tab = (v, y) => `<button type="button" class="vtab${v === cur ? ' on' : ''}" data-dg="${id}" data-dv="${esc(v)}" aria-pressed="${v === cur}" lang="grc">${esc(y)}</button>`;
  const row = (nm, h) => h ? `<div class="dgr"><span class="pth">${esc(nm)}:</span> ${h}</div>` : '', mine = (y, j) => form && adv && own === 'cs'[j] && degLike(form, y, S0.next);
  const line = j => L[j].map(x => tab(x, degName(x))).join(' ') + (A[j].length ? ` <span class="dga">${esc(X.adv)}: ${A[j].map(y => `<span lang="grc"${mine(y, j) ? ' class="me"' : ''}>${esc(y)}</span>`).join(', ')}</span>` : '');
  let h = `<div class="dgs">${row(X.p, pos ? tab('', head) : G.own[lem] || A.flat().includes(lem) ? '' : `<span lang="grc"${form && !own ? ' class="me"' : ''}>${esc(lem)}</span>`)}${row(X.c, line(0))}${row(X.s, line(1))}</div>`;
  const nm = degName(cur), T = cur && cur !== '?' ? G.tab[nm] : null, k = S.lang === 'ru' ? 1 : S.lang === 'ka' ? 2 : 0;
  if (T) { if (G.gl[nm]) h += `<p class="dgm"><b lang="grc">${esc(nm)}</b> — ${esc(G.gl[nm][k])}</p>`;
    if (cur[0] === '=') h += `<p class="note">${esc(X.own.replace('{l}', cur.slice(1, cur.indexOf(':'))).replace('{p}', head))}</p>`;
    h += adjParHTML(T, own && !adv && L[own === 's' ? 1 : 0].includes(cur) && S0.pick === cur ? S0.shown : null, false, parse, nm, true); }
  else if (pos && !cur) h += adjParHTML(a, own ? null : form, pron, parse, lem, !pron);
  if (form && own && !adv && !S0.shown && S0.pick === cur && cur) h += `<p class="note">${esc(X[T ? 'out' : 'many'])}</p>`;
  if (A.some(x => x.length)) h += `<p class="note">${esc(X.no + (L.some(x => x.length) ? ' ' + X.nn : ''))}</p>`;
  return h;
}
function degSet(id, o) { const [p, y] = degPick(o.G, o.lem, o.form, o.parse, o.next); DST[id] = { ...o, pick: p, shown: y, deg: p }; }
document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-dg]'); if (!b || !DST[b.dataset.dg]) return; const id = b.dataset.dg; DST[id].deg = b.dataset.dv;
  const box = b.closest('.dgbox'); box.innerHTML = degBoxHTML(id); const n = [...box.querySelectorAll('[data-dg]')].find(x => x.dataset.dv === DST[id].deg); if (n) n.focus({ preventScroll: true }); });
// only: the word is an adverb of an entry of its own (μᾶλλον, ἐγγύς): a table only if it has degrees
function adjInfo(lem, form, parse, other, only, next) {
  const c0 = CSEQ; Promise.all([loadAdjPro(lem), loadDegs()]).then(([{ a, pron }, G]) => { if (stale(c0)) return;
    const dg = !pron && (G.deg[lem] || G.adv[lem]); if (!a && other && !dg) return other();
    if (!a && !dg || only && !dg || !$('card').classList.contains('on')) return;
    if (dg) degSet('pd', { a, form, pron, parse, lem, G, next });
    curAdj = { a, form, pron, parse, lem, dg: !!dg }; curNoun = null;
    $('par').hidden = false; $('par').textContent = t().par;
  });
}
const DEFECT = {
  teon: { en: 'Verbal adjective in -τέον used impersonally (“one must …”): only the neuter; it is not declined.', ru: 'Отглагольное прилагательное на -τέον в безличном употреблении («нужно …»): только средний род, не склоняется.', ka: 'ზმნური ზედსართავი -τέον, უპირო ხმარებით („საჭიროა …“): მხოლოდ საშუალო სქესი, არ იბრუნვის.' },
  'δύο': { en: 'Declined in the dual only. Beside a genitive or dative plural δύο may also stand unchanged.', ru: 'Склоняется только в двойственном числе. При родительном и дательном множественного числа δύο может оставаться без изменения.', ka: 'იბრუნვის მხოლოდ ორობით რიცხვში. მრავლობითის ნათესაობითთან და მიცემითთან δύο შეიძლება უცვლელი დარჩეს.' },
  'ἄμφω': { en: 'Dual only: one form for the three genders.', ru: 'Только двойственное число: одна форма для трёх родов.', ka: 'მხოლოდ ორობითი რიცხვი: ერთი ფორმა სამივე სქესისთვის.' },
  'ἐπανάγκης': { en: 'Used only in the neuter: ἐπάναγκές (ἐστι).', ru: 'Употребляется только в среднем роде: ἐπάναγκές (ἐστι).', ka: 'იხმარება მხოლოდ საშუალო სქესში: ἐπάναγκές (ἐστι).' },
  f: { en: 'Feminine only.', ru: 'Только женский род.', ka: 'მხოლოდ მდედრობითი სქესი.' }, m: { en: 'Masculine only.', ru: 'Только мужской род.', ka: 'მხოლოდ მამრობითი სქესი.' } };
// notes under a table whose cell stands for more than one gender or case
const SHARED = {
  g: { en: 'A small m. or f. after a form: the gender in which it was found; for a gender not named it is reconstructed.', ru: 'Маленькое «м.» или «ж.» после формы: род, в котором она найдена; для неназванного рода восстановлена.', ka: 'ფორმის შემდეგ პატარა „მამრ.“ ან „მდედრ.“: სქესი, რომელშიც ის დასტურდება; დაუსახელებელი სქესისთვის აღდგენილია.' },
  c: { en: 'A small case name after a form of the dual: the case in which it was found; for a case not named it is reconstructed.', ru: 'Маленькое название падежа после формы двойственного числа: падеж, в котором она найдена; для неназванного восстановлена.', ka: 'ორობითის ფორმის შემდეგ პატარა ბრუნვის სახელი: ბრუნვა, რომელშიც ის დასტურდება; დაუსახელებლისთვის აღდგენილია.' },
  gc: { en: 'A small gender or case after a form: where it was found; for a gender or case not named it is reconstructed.', ru: 'Маленькое обозначение рода или падежа после формы: где она найдена; для неназванного рода или падежа восстановлена.', ka: 'ფორმის შემდეგ სქესის ან ბრუნვის პატარა აღნიშვნა: სად დასტურდება; დაუსახელებლისთვის აღდგენილია.' },
  one: { en: 'm./f.: one form; the sources of the parses do not tell the two genders apart.', ru: 'м./ж.: одна форма; источники разборов не различают здесь мужской и женский род.', ka: 'მამრ./მდედრ.: ერთი ფორმა; გარჩევის წყაროები აქ სქესს არ განასხვავებს.' } };
// signs of the noun tables (EDITORIAL.md §16): the colour is never the only one
const EVS = {
  en: { s: 'tb.', d: 'dict.', q: 'gender?', qn: '“gender?”: found, but the source does not tell the gender, so none is proved.', mf: 'm./f.?', uw: 'Dotted', un: '* line: found in an ancient text, but the parse is automatic and was not read.', sw: 'Ochre', sn: '* with “tb.”: found only in a textbook of the site, in no ancient text; the sentence may be its author’s own.',
        dn: '“dict.”: found in no text; this form is given by a dictionary.', mn: '“m.” or “f.”: found in that gender; “m./f.?”: found, but the source does not tell the gender, so neither is proved.' },
  ru: { s: 'уч.', d: 'сл.', q: 'род?', qn: '«род?» — найдена, но источник не указывает род, и ни один не доказан.', mf: 'м./ж.?', uw: 'Пунктир', un: '*: форма найдена в античном тексте, но разбор автоматический и не проверен.', sw: 'Охристым', sn: '* и пометой «уч.» — форма найдена только в учебнике, не в античном тексте; фразу мог составить сам автор учебника.',
        dn: '«сл.» — в текстах не найдена; эту форму приводит словарь.', mn: '«м.» или «ж.» — найдена именно в этом роде; «м./ж.?» — найдена, но источник не указывает род, и ни один из двух не доказан.' },
  ka: { s: 'სახ.', d: 'ლექს.', q: 'სქესი?', qn: '„სქესი?“: დასტურდება, მაგრამ წყარო სქესს არ მიუთითებს და არც ერთი არ მტკიცდება.', mf: 'მამრ./მდედრ.?', uw: 'წერტილოვანი', un: '* ხაზი: ფორმა დასტურდება ანტიკურ ტექსტში, მაგრამ გარჩევა ავტომატურია და შეუმოწმებელი.', sw: 'ოქრისფერი', sn: '* და „სახ.“: ფორმა მხოლოდ სახელმძღვანელოშია, ანტიკურ ტექსტში არა; წინადადება შესაძლოა თვით ავტორს ეკუთვნოდეს.',
        dn: '„ლექს.“: ტექსტებში არ დასტურდება; ამ ფორმას ლექსიკონი იძლევა.', mn: '„მამრ.“ ან „მდედრ.“: დასტურდება სწორედ ამ სქესში; „მამრ./მდედრ.?“: დასტურდება, მაგრამ წყარო სქესს არ მიუთითებს და არც ერთი არ მტკიცდება.' } };
// one form of a table with what is known of it. src = [[label, mark] …]: one entry, or one for each gender or case that this place of the page stands for: evidence for one of them is no evidence for the other.
// All marks the same: the form alone (with "tb." or "dict."); else the form in the class of its best evidence, and beside it every label that is proved, in the class of its own. used collects what the notes have to explain
const EVO = 'ausdg', EVC = { a: 'at', u: 'au', s: 'sb', d: 'di', g: 'rc' };
function evForm(y, src, used, kind) {
  const ES = EVS[S.lang] || EVS.en, k = [...EVO].find(x => src.some(s => s[1] === x)), tag = q => q === 's' || q === 'd' ? ES[q] : ''; used.add(k);
  const word = `<span class="${EVC[k]}">${esc(y)}</span>`; if (src.every(s => s[1] === k)) return word + (tag(k) ? `<sup class="ev">${esc(tag(k))}</sup>` : '');
  used.add(kind); return word + `<sup class="ev">${src.filter(s => s[1] !== 'g').map(([l, q]) => { used.add(q); return `<span class="${EVC[q]}">${esc(l + (tag(q) ? ' ' + tag(q) : ''))}</span>`; }).join(' ')}</sup>`;
}
function evNotes(used) {
  const ES = EVS[S.lang] || EVS.en, P = (k, x) => `<p class="note ev-${k}">${x}</p>`; let h = '';
  if (used.has('u')) h += P('u', ES.un.replace('*', `<span class="au">${esc(ES.uw)}</span>`)); if (used.has('s')) h += P('s', ES.sn.replace('*', `<span class="sb">${esc(ES.sw)}</span>`));
  if (used.has('d')) h += P('d', esc(ES.dn)); if (used.has('g')) h += P('g', esc(t().recon)); if (used.has('m')) h += P('m', esc(ES.mn));
  const c = used.has('gender') ? used.has('case') ? 'gc' : 'g' : used.has('case') ? 'c' : ''; if (c) h += P('m', esc(SHARED[c][S.lang] || SHARED[c].en)); if (used.has('untold')) h += P('q', esc(ES.qn)); return h;
}
const INDECL = { en: 'Indeclinable.', ru: 'Не склоняется.', ka: 'არ იბრუნვის.' };
// a pronoun (data/prons.json, and the entries of data/adjs.json that have a dual in a[7]: οὐδείς, ἕτερος …) has no article in its table; the form of the card is marked in its own cell,
// the one its parse names, and nowhere else (τούτου masculine is not τούτου neuter); a[7] = [m, f, n: 'nom.-acc.|gen.-dat.'], a[8] = their status
const proCell = parse => { const m = /(nominative|genitive|dative|accusative|vocative) (singular|plural|dual)(?: \(dualis\))?(?: (masculine|feminine|neuter|common))?/.exec(parse || '');
  return m && { com: m[3] === 'common', c: ['nominative', 'genitive', 'dative', 'accusative', 'vocative'].indexOf(m[1]), n: m[2], g: m[3] ? 'mfn'.indexOf(m[3][0]) : -1 }; };
const noAcc = f => f.normalize('NFD').replace(/[\u0300\u0301\u0342]/g, '').normalize('NFC').toLowerCase();
// which of the forms of a cell stands in the text: by its accent (σοῦ, σου), without it (enclitics), and then only by a rule named here for this very lemma, never by cutting off letters in general;
// null = none, or more than one is possible: then the whole cell is marked
function proForm(form, lem, x) {
  const one = l => l.length === 1 ? l[0] : null, f = noAcc(form).replace(/['᾽]$/, '’');
  const exact = x.filter(y => plainAcc(y) === plainAcc(form)); if (exact.length) return exact[0];
  const same = b => { const l = x.filter(y => noAcc(y) === b); return l.length > 1 ? l.find(y => noAcc(y) !== y.toLowerCase()) : l[0] || null; };      // of σοί and σοι the accented one
  if (same(f)) return same(f);
  if (lem === 'ἐγώ' || lem === 'σύ') {
    const g = /^(ἐγω|ἐμοι|ἐμου|ἐμε|συ|σοι|σου|σε)γ[ε’]$/.exec(f); if (g) return same(g[1]);      // ἔμοιγε: γε joins only the accented forms (Smyth 186 a, 325 b)
    const k = /^κἀ?ἀ?μ(οι|ου|ε|’)$/.exec(f); if (k && lem === 'ἐγώ') return same('ἐμ' + (k[1] === '’' ? 'ε' : k[1]));      // κἀμοί = καὶ ἐμοί
  }
  if (lem === 'ὅστις') {
    if (f === 'ὁ' || f === 'τι') return x.find(y => /^ὅ τι$/.test(y.normalize('NFC'))) || null;      // ὅ τι written in two words
    const p = /^(ὁτι|ὁτου|ὁτῳ|ὁντινα)περ$/.exec(f); if (p) return same(p[1]);
  }
  if (/[ιε]ν$/.test(f)) { const v = same(f.slice(0, -1)); if (v) return v; }      // movable ν: οἷστισιν
  if (f.endsWith('’')) return one(x.filter(y => { const n = noAcc(y); return n.length === f.length && n.startsWith(f.slice(0, -1)) && /[αειο]$/.test(n); }));      // μ’ = με, ἄττ’ = ἄττα
  return null;
}
// exact: mark only the cell of the parse (gender, number, case), not every cell that has the same letters
function adjParHTML(a, form, pron, parse, lem, exact) {
  if (a === 'indecl') return `<p class="note">${esc(INDECL[S.lang] || INDECL.en)}</p>`;
  const me = form ? plainAcc(form) : null, G = GSH[S.lang] || GSH.en;
  const F = [0, 1, 2].map(i => a[i].split('|')), St = [a[3], a[4], a[5]];
  const cols = (a[6] === 2 ? [['x', 0]] : a[6] ? [['mf', 0], ['n', 2]] : [['m', 0], ['f', 1], ['n', 2]]).filter(([, g]) => F[g].some(Boolean) || a[7] && a[7][g].length > 1);
  const pro = pron || !!a[7] && !a[9], at = pro && form ? proCell(parse) : null;
  const isCol = g => at && !(at.com && g === 2) && (at.g < 0 || a[6] === 2 || at.g === g || a[6] === 1 && g === 0 && at.g === 1);
  const ex = (exact || TEO[lem]) && form ? proCell(parse) : null, here = (n, c, g) => !ex || ex.n === n && c.includes(ex.c) && (ex.g < 0 ? !ex.com || g < 2 : ex.g === g || a[6] === 1 && g === 0 && ex.g === 1);
  const mine = w => { const x = w.split('/'); return x.length < 2 ? null : proForm(form, lem, x); };
  const fits = w => !at || at.g >= 0 || a[6] !== 0 || w.split('/').some(y => proForm(form, lem, [y]));      // a card without a gender (σαυτόν): only the column that has its form
  const teon = /τέον$/.test(F[2][0]) && !F[0].some(Boolean) && !F[1].some(Boolean);      // one must …: no table of an adjective, so no article either
  const art = (c, i) => { if (pro || teon) return ''; const m = ART.m[i], f = ART.f[i], x = c === 'mf' ? (m === f ? m : `${m}, ${f}`) : ART[c][i]; return artSpan(x); };
  // what the marks say (tools/adj_evidence.py, pron_evidence.py): each gender and each case of the dual for itself, evForm puts them together. X = a[10]: marks of the single forms of a cell; found without a gender
  const X = a[10] || {}, used = new Set(), ES = EVS[S.lang] || EVS.en, cn = c => (t().cases[c] || '').toLowerCase(), GL = 'mfn';
  const mark = (g, i, j, w) => { const m = i < 10 ? St[g][i] : a[8][g][i - 10]; return m === 'p' ? X[GL[g] + i][F1(g, i).split('/').indexOf(w)] : m; }, F1 = (g, i) => i < 10 ? F[g][i] : a[7][g].split('|')[+(i === 11 || i === 12)];
  // gs = the genders, is = the cells that this place of the page stands for
  const src = (y, gs, is) => { let r = gs.flatMap(g => { const ms = is.map(i => mark(g, i, 0, y)); return ms.every(m => m === ms[0]) ? [[gs.length > 1 ? G[GL[g]] : '', ms[0], 'gender']] : is.map((i, n) => [[gs.length > 1 ? G[GL[g]] : '', cn(i % 5)].filter(Boolean).join(' '), ms[n], 'case']); });
    const k = [...EVO].find(x => r.some(s => s[1] === x)); const u = is.map(i => (X['c' + i] || {})[y]).filter(Boolean).sort((p, q) => EVO.indexOf(p) - EVO.indexOf(q))[0];
    if (u && EVO.indexOf(u) < EVO.indexOf(k)) { used.add('untold'); if (r.some(z => z[1] !== 'g')) used.add('gender'); r = [[ES.q, u], ...r.map(([l, m, z]) => [l || G[GL[gs[0]]], m, z])]; } return r; };
  const show = (w, gs, is, on) => { const v = on && mine(w); return w.split('/').map(y => { const s = src(y, gs, is), x = evForm(y, s, used); if (s.some(z => z[1] !== s[0][1])) { if (gs.length > 1) used.add('gender'); if (s.some(z => z[2] === 'case')) used.add('case'); }
    return v === y ? `<span class="me">${x}</span>` : x; }).join('/'); };
  const genders = (c, g, w, of) => c === 'mf' && of(1) === w ? [0, 1] : [g];
  const cell = (g, i, c) => { const w = F[g][i]; if (!w) return '<td>—</td>'; const gs = genders(c, g, w, k => F[k][i]);
    if (pro) { const on = !!at && at.n === (i < 5 ? 'singular' : 'plural') && at.c === i % 5 && isCol(g) && fits(w); return `<td class="${on && !mine(w) ? 'me' : ''}">${show(w, gs, [i], on)}</td>`; }
    return `<td class="${w.split('/').some(x => isMe(x, me, i)) && here(i < 5 ? 'singular' : 'plural', [i % 5], g) ? 'me' : ''}">${art(c, i)}${show(w, gs, [i])}</td>`; };
  let h = '';
  for (const [nm, off] of [[t().sg, 0], [t().pl, 5]]) {
    if (!F.some(f => f.slice(off, off + 5).some(Boolean))) continue;
    h += `<table class="adjt"><tr><th>${esc(nm)}</th>${cols.map(([c]) => `<th>${esc(G[c] || '')}</th>`).join('')}</tr>`;
    for (let c = 0; c < 5; c++) {
      if (!cols.some(([, g]) => F[g][off + c])) continue;
      h += `<tr><th>${esc(t().cases[c])}</th>${cols.map(([cc, g]) => cell(g, off + c, cc)).join('')}</tr>`;
    }
    h += '</table>';
  }
  // the dual has one form for two cases; a case that the word has neither in the singular nor in the plural is not named (ἀλλήλων: no nominative)
  const none = !F.some(f => f.some(Boolean)), hasCase = c => none || F.some(f => f[c] || f[c + 5]);      // δύο, ἄμφω: nothing but the dual, all four cases
  const D = a[7] ? a[7].map(x => x.split('|')) : [];
  if (D.some(x => x.some(Boolean))) h += `<table class="adjt"><tr><th>${esc(t().du)}</th>${cols.map(([c]) => `<th>${esc(G[c] || '')}</th>`).join('')}</tr>` + [0, 1].map(k => { const cs = (k ? [1, 2] : [0, 3]).filter(hasCase);
    return `<tr><th>${esc(cs.map(c => t().cases[c]).join(' '))}</th>${cols.map(([cc, g]) => { const w = D[g][k]; if (!w) return '<td>—</td>';
      const gs = genders(cc, g, w, q => D[q][k]), is = cs.map(c => 10 + c), on = pro && !!at && at.n === 'dual' && cs.includes(at.c) && isCol(g) && fits(w);
      return pro ? `<td class="${on && !mine(w) ? 'me' : ''}">${show(w, gs, is, on)}</td>` : `<td class="${w.split('/').some(x => plainAcc(x) === me) && here('dual', k ? cs : [...cs, 4], g) ? 'me' : ''}">${artSpan(k ? 'τοῖν' : 'τὼ')}${show(w, gs, is)}</td>`; }).join('')}</tr>`; }).join('') + '</table>';
  // words that lack a part of their declension: said in words, not filled up with forms
  if (TEO[lem]) h += teoNote(lem);
  else if (teon) h += `<p class="note">${esc((DEFECT.teon)[S.lang] || DEFECT.teon.en)}</p>`;
  else if (DEFECT[lem]) h += `<p class="note">${esc(DEFECT[lem][S.lang] || DEFECT[lem].en)}</p>`;
  else if (a[6] === 0 && cols.length === 1 && DEFECT[cols[0][0]]) h += `<p class="note">${esc(DEFECT[cols[0][0]][S.lang] || DEFECT[cols[0][0]].en)}</p>`;
  h += evNotes(used);
  if (pron && a[6] === 1) h += `<p class="note">${esc(SHARED.one[S.lang] || SHARED.one.en)}</p>`;
  return h;
}
// verb paradigm: data/verbs/<hash>.json = {lemma: {group: forms}}; group = tense (p i f a r l) + mood (i s o m n p) + voice (a m p);
// finite groups hold 6 forms (1–3 sg, 1–3 pl) joined by '|', participles m,f,n joined by ','; '*' marks a form not found in the corpus (generated)
const VBK = {}, VST = {};
const vbHash = s => { let x = 5381; for (const c of s) x = (x * 33 + c.codePointAt(0)) >>> 0; return x % 64; };
const loadVb = lem => { const k = vbHash(lem); return (VBK[k] = VBK[k] || fetch(`data/verbs/${k}.json?v=c1798577465`).then(r => r.json()).catch(() => ({}))).then(B => B[lem]); };
// a second present stem of the same verb (ἀποκτείνω: ἀποκτείνυμι) has a table of its own, named under "+"; tools/verbs/byforms.tsv
const loadVerb = lem => loadVb(lem).then(V => V && V['+'] ? Promise.all(V['+'].split('|').map(loadVb)).then(B => { VBY.set(V, B.filter(Boolean)); return V; }) : V);
const VBY = new Map();
const VPL = {
  en: { t: { p: 'Present', i: 'Imperfect', f: 'Future', a: 'Aorist', r: 'Perfect', l: 'Pluperfect', t: 'Future perfect' }, v: { a: 'Active', m: 'Middle', p: 'Passive', mp: 'Middle/Passive' },
        m: { i: 'Ind.', s: 'Subj.', o: 'Opt.', m: 'Imp.' }, pn: ['1 sg.', '2 sg.', '3 sg.', '1 pl.', '2 pl.', '3 pl.'], du: ['1 du.', '2 du.', '3 du.'], txt: 'In the text:', alt: 'Table of the other verb of this entry', inf: 'Infinitive', ptc: 'Participle',
        note: 'Grey forms are not found in the corpus (Attic prose: Thucydides, Lysias, Isocrates, Plato, Xenophon, Demosthenes) and are generated from the attested stems or from the principal parts in Weisman’s dictionary. The dual is shown only where a text of the site has it.', only: 'Only the finite forms and infinitives that stand in the texts of this site; there is no full paradigm of this verb here.', h: 'Conjugation' },
  ru: { t: { p: 'Настоящее', i: 'Имперфект', f: 'Будущее', a: 'Аорист', r: 'Перфект', l: 'Плюсквамперфект', t: 'Будущее совершенное' }, v: { a: 'Действ.', m: 'Средний', p: 'Страдат.', mp: 'Средне-страд.' },
        m: { i: 'Изъяв.', s: 'Сосл.', o: 'Желат.', m: 'Повел.' }, pn: ['1 ед.', '2 ед.', '3 ед.', '1 мн.', '2 мн.', '3 мн.'], du: ['1 дв.', '2 дв.', '3 дв.'], txt: 'В тексте:', alt: 'Таблица другого глагола этой статьи', inf: 'Инфинитив', ptc: 'Причастие',
        note: 'Серым — формы, которых нет в корпусе (аттическая проза: Фукидид, Лисий, Исократ, Платон, Ксенофонт, Демосфен); они образованы от засвидетельствованных основ или от основных форм, приведённых у Вейсмана. Двойственное число показано только там, где оно встречается в текстах сайта.', only: 'Показаны только личные формы и инфинитивы, которые встречаются в текстах сайта; полной таблицы этого глагола нет.', h: 'Спряжение' },
  ka: { t: { p: 'აწმყო', i: 'იმპერფექტი', f: 'მყოფადი', a: 'აორისტი', r: 'პერფექტი', l: 'პლუსკვამპერფექტი', t: 'futurum exactum' }, v: { a: 'მოქმ.', m: 'საშუალი', p: 'ვნებ.', mp: 'საშუალ-ვნებ.' },
        m: { i: 'თხრობ.', s: 'კავშ.', o: 'ნატვრ.', m: 'ბრძან.' }, pn: ['1 მხ.', '2 მხ.', '3 მხ.', '1 მრ.', '2 მრ.', '3 მრ.'], du: ['1 ორ.', '2 ორ.', '3 ორ.'], txt: 'ტექსტში:', alt: 'ამ სტატიის მეორე ზმნის ცხრილი', inf: 'ინფინიტივი', ptc: 'მიმღეობა',
        note: 'ნაცრისფრად — კორპუსში დაუდასტურებელი ფორმები, ნაწარმოები დადასტურებული ფუძეებიდან ან ვეისმანის ლექსიკონის ძირითადი ფორმებიდან. ორობითი რიცხვი ნაჩვენებია მხოლოდ იქ, სადაც ის საიტის ტექსტებში გვხვდება.', only: 'ნაჩვენებია მხოლოდ ის პირიანი ფორმები და ინფინიტივები, რომლებიც საიტის ტექსტებში გვხვდება; ამ ზმნის სრული ცხრილი არ არის.', h: 'უღლება' } };
const VTENSE = 'pifarlt';
function vbTenses(V) { return [...VTENSE].filter(t => Object.keys(V).some(k => k[0] === t)); }
function vbVoices(V, t) { return [...'amp'].filter(v => Object.keys(V).some(k => k[0] === t && k[2] === v)); }
// tense and voice of a parsed form ("verb: aorist passive participle …")
function vbSel(V, parse, form) {
  const p = parse || '', S1 = vbSel0(V, p), K = form ? PTCD.verbMarks([V, ...(VBY.get(V) || [])], form, p) : [];
  // the voice on show must be the one in which the cell of the parse stands
  return K.length && !K.some(k => k.g[2] === S1.v || S1.v === 'p' && k.g[2] === 'm' && 'pirlt'.includes(k.g[0]) && !V[k.g.slice(0, 2) + 'p']) ? { t: S1.t, v: K[0].g[2] } : S1;
}
function vbSel0(V, p) {
  const t = /pluperfect/.test(p) ? 'l' : /future perfect/.test(p) ? 't' : /perfect/.test(p) ? 'r' : /imperfect/.test(p) ? 'i' : /future/.test(p) ? 'f' : /aorist/.test(p) ? 'a' : /present/.test(p) ? 'p' : null;
  const T = vbTenses(V), tt = T.includes(t) ? t : T[0];
  const vv = /passive/.test(p) && !/middle/.test(p) ? 'p' : /middle/.test(p) ? 'm' : /active/.test(p) ? 'a' : null;
  if (vv && (VBY.get(V) || []).some(B => Object.keys(B).some(k => k.length === 3 && k[0] === t && k[2] === vv))) return { t: tt, v: vv };   // the by-form has this tense in this voice: εἶμι under ἀπέρχομαι
  const Vs = vbVoices(V, tt);
  return { t: tt, v: Vs.includes(vv) ? vv : (vv === 'm' && Vs.includes('p') && 'af'.includes(tt)) ? 'p' : Vs[0] };
}
// layout after the usual conjugators: one voice at a time, all moods in order, each tense as a block
const VMOOD = [['i', 'Ὁριστική', 'pifarlt'], ['s', 'Ὑποτακτική', 'par'], ['o', 'Εὐκτική', 'pfart'], ['m', 'Προστακτική', 'par'], ['n', 'Ἀπαρέμφατον', 'pfart'], ['p', 'Μετοχή', 'pfart']];
const VMN = { en: { i: 'indicative', s: 'subjunctive', o: 'optative', m: 'imperative', n: 'infinitive', p: 'participle', mp: 'middle/passive' },
  ru: { i: 'изъявительное', s: 'сослагательное', o: 'желательное', m: 'повелительное', n: 'инфинитив', p: 'причастие', mp: 'средне-страд.' },
  ka: { i: 'თხრობითი', s: 'კავშირებითი', o: 'ნატვრითი', m: 'ბრძანებითი', n: 'ინფინიტივი', p: 'მიმღეობა', mp: 'საშუალ-ვნებ.' } };
function vbAllVoices(V) { return [...'amp'].filter(v => [V, ...(VBY.get(V) || [])].some(X => Object.keys(X).some(k => k.length === 3 && k[2] === v))); }
function verbParHTML(id) {
  const S0 = VST[id]; if (!S0) return '';
  const { V, form } = S0, X = VPL[S.lang] || VPL.en, MN = VMN[S.lang] || VMN.en, bys = VBY.get(V) || [];
  // marked is the cell the parse of the card names, never every cell that is written alike (js/ptc.js, verbMarks)
  const MK = form ? PTCD.verbMarks([V, ...bys], form, S0.parse) : [], me = form && ptcParse(S0.parse) ? plainAcc(form) : null;
  const Vs = vbAllVoices(V); if (!Vs.length) return '';
  const v = Vs.includes(S0.v) ? S0.v : Vs[0];
  const hasP = Vs.includes('p');
  // for the passive, present/imperfect/perfect/pluperfect share the middle forms
  const grp = (t, m) => V[t + m + v] ? [V[t + m + v], false] : (v === 'p' && 'pirlt'.includes(t) && V[t + m + 'm']) ? [V[t + m + 'm'], true] : [null, false];
  const dual = (t, m, shared) => V[t + m + (shared ? 'm' : v) + 'd'] || '';   // the dual of a group, only where the table has it: 1st|2nd|3rd person
  const vlab = x => x === 'm' && !hasP ? X.v.mp : X.v[x];
  let gen = false;
  const fm = (w, s, gk, i) => w.split('/').map((y, n) => { const g = y[0] === '*'; if (g) gen = true; const f = g ? y.slice(1) : y;
    const k = MK.find(x => x.s === s && x.g === gk && x.i === i && x.v.includes(n));
    return `<span class="${g ? 'rc' : ''}${k ? k.as > 1 ? ' me' : ' me mep' : ''}">${esc(f)}</span>`; }).join('/') +
    // the cell is the right one, but it does not have the form as the text writes it: said in words, not only by the broken line
    (MK.some(x => x.s === s && x.g === gk && x.i === i && x.as < 2) ? ` <small class="mept">${esc(X.txt)} <span lang="grc">${esc(form)}</span></small>` : '');
  const hasPtc = PKEYS.some(([t0, v0]) => V[t0 + 'p' + v0]);
  const alt = S0.alt ? `<p class="note vbalt"><b lang="grc">${esc((S0.nm || S0.lem).replace(EIMI_TAG, ''))}</b> · <button class="pbtn" data-vbalt="${id}">${esc(X.alt)}: <span lang="grc">${esc((S0.alt.nm || S0.alt.lem).replace(EIMI_TAG, ''))}</span></button></p>` : '';
  let h = alt + (hasPtc ? ptcNav(id, 'conj') : '') + (Vs.length > 1 ? `<div class="vtabs vv">${Vs.map(x => `<button class="vtab${x === v ? ' on' : ''}" data-vp="${id}" data-vv="${x}">${esc(vlab(x))}</button>`).join('')}</div>` : `<p class="vlab">${esc(vlab(v))}</p>`);
  for (const [m, gr, ts] of VMOOD) {
    let blocks = '';
    for (const t of ts) {
      const [g, shared] = grp(t, m), gk = t + m + (shared ? 'm' : v); if (!g) continue;
      let rows = '';
      if (m === 'n') rows = `<div>${fm(g, 0, gk, 0)}</div>`;
      else if (m === 'p') {   // the participle: generated nominatives, each opens its declension
        const pk = shared ? t + 'pm' : t + 'p' + v;
        rows = ptcVars(V, S0.lem, pk).map((x, i) => `<div><button class="pbtn" data-vp="${id}" data-pk="${pk}" data-pi="${i}" lang="grc">` +
          ['m', 'f', 'n'].filter(g2 => !(x.imp && g2 !== 'n')).map((g2, j) => `<span class="${x.att['mfn'.indexOf(g2) * 12] ? '' : 'rc'}${plainAcc(x.R[g2].sg[0]) === me ? ' me' : ''}">${esc(x.R[g2].sg[0])}</span>`).join(', ') + '</button></div>').join('');
        if (rows.includes(' rc')) gen = true;
      }
      else rows = g.split('|').map((w, i) => w ? `<div><span class="pr">${esc(X.pn[i])}</span> ${fm(w, 0, gk, i)}</div>` : '').join('') +
        dual(t, m, shared).split('|').map((w, i) => w ? `<div class="du"><span class="pr">${esc(X.du[i])}</span> ${fm(w, 0, gk + 'd', i)}</div>` : '').join('');
      if (!rows.replace(/<[^>]+>/g, '').trim()) continue;
      blocks += `<div class="cjt"><div class="cjh">${esc(X.t[t])}${shared ? `<small>= ${esc(MN.mp)}</small>` : ''}</div>${rows}</div>`;
    }
    if (blocks) h += `<div class="cjm"><span lang="grc">${gr}</span> <small>${esc(MN[m])}</small></div><div class="cjg">${blocks}</div>`;
  }
  for (const [bi, B] of bys.entries()) {   // the by-form: its own present and imperfect
    const bn = (V['+'] || '').split('|')[bi] || '', eimi = bn === 'εἶμι' || bn.endsWith(EIMI_TAG);
    let b = '';
    for (const [m, gr, ts] of VMOOD) for (const t of ts) {
      const g = B[t + m + v]; if (!g) continue;
      const rows = m === 'n' ? `<div>${fm(g, bi + 1, t + m + v, 0)}</div>` : g.split('|').map((w, i) => w ? `<div><span class="pr">${esc(X.pn[i])}</span> ${fm(w, bi + 1, t + m + v, i)}</div>` : '').join('');
      b += `<div class="cjt"><div class="cjh">${esc(X.t[t])}<small>${esc(MN[m])}</small></div>${rows}</div>`;
    }
    if (b) h += `<div class="cjm byf"><span lang="grc">${esc(B['#'])}</span> <small>${esc(PX().nt[eimi ? 'eimi' : 'byf'])}</small></div><div class="cjg">${b}</div>`;
  }
  if (gen) h += `<p class="note">${esc(X.note)}</p>`;
  if (V['=']) h += `<p class="note">${esc(X.only)}</p>`;
  if (S0.alsoPtc && S0.alsoPtc.length && id === 'pd') {
    const grp = new Map();   // one button per participle and case/number; the genders that share the form together
    for (const [k, c] of S0.alsoPtc) { const key = k + '|' + (c % 12); if (!grp.has(key)) grp.set(key, [k, c, []]); grp.get(key)[2].push('mfn'[Math.floor(c / 12)]); }
    const G2 = GSH[S.lang] || GSH.en;
    h += `<p class="note">${esc(PX().also)} ${esc(PX().asptc)}: ` + [...grp.values()].map(([k, c, gs]) => { const r = c % 12;
      return `<button class="pbtn" data-vp="${id}" data-pk="${k}" data-pcl="${c}">${esc(ptcLabel(k, 'prt'.includes(k[0])).split(' — ')[0])}, ${esc(r < 10 ? t().cases[r % 5] : (r === 10 ? 'N./A.' : 'G./D.'))} ${esc(t()[r < 5 ? 'sg' : r < 10 ? 'pl' : 'du'])} ${esc(gs.map(g => G2[g]).join('/'))}</button>`; }).join(' ') + '</p>';
  }
  return h;
}
let curVerb = null;
function verbInfo(lem, form, parse, T0, vox) {
  // εἶμι and its compounds: the card belongs to the dictionary entry of ἔρχομαι, but a finite form or infinitive stands in the table of its own morphological lemma (EDITORIAL.md 1);
  // the table of the entry is one tap away, and the participles stay there
  const own0 = T0 && T0[7] === lem && PTCD.verbCells(parse) ? loadVerb(T0[0]) : null;
  const c0 = CSEQ; Promise.all([loadVerb(lem), own0]).then(([M, O]) => { if (stale(c0)) return;
    const own = O && PTCD.verbMarks([O], form, parse).length > 0, V = own ? O : vox ? voxTable(M, vox.t) : M, vo = vox && vox.o.find(q => q.t !== vox.t);
    if (!V || V['='] && ptcParse(parse) || !$('card').classList.contains('on') || $('lem').dataset.v !== lem) return;
    const L0 = T0;
    VST.pd = { V, form, parse, lem: own ? T0[0] : lem, alt: own && M ? { V: M, lem } : vo ? { V: voxTable(M, vo.t), lem, nm: vo.w[0], gl: voxGl(vo.w) } : null, nm: vox ? vox.w[0] : '', morph: vox ? vox.w[0] : L0 ? L0[0] : lem, gl: $('gl').textContent, ...vbSel(V, parse, form) }; curVerb = true; curNoun = null; curAdj = null;
    const pp = ptcParse(parse);
    if (pp) {   // a participle: its declension, the cell from the parse; the conjugation and Participia one tap away
      const k = pkeyOf(V, pp.k), vs = ptcVars(V, lem, k), me = plainAcc(form);
      const vi = Math.max(0, vs.findIndex(x => pcells(x.R).some(w => w && PTCD.variants(w).some(y => plainAcc(y) === me))));
      ptcOpen('pd', k, vi, pp.nm, pp.cell, 'tok');
      VST.pd.pv.also = ptcAlso(V, lem, form);
      const SX = CXT[S.lang] || CXT.en;
      VST.pd.pv.ho = (cxCur || []).filter(c => ['gen_abs', 'acc_abs', 'tygx', 'perc', 'fut_ptc'].includes(c[1]) && SXH[c[1]]).map(c =>
        `<p class="note">${esc(PX().here)}: ${esc(SX.c[c[1]][0])} — <a class="hlink" href="#syntax/${SXH[c[1]]}">${esc(PX().ho)} →</a></p>`).join('');
    } else if (!own) VST.pd.alsoPtc = ptcAlsoPtc(V, lem, form);
    $('par').hidden = false; $('par').textContent = parLabel();
  });
}
document.addEventListener('click', e => {   // from the table of εἶμι to that of ἔρχομαι and back
  const b = e.target.closest('[data-vbalt]'), S0 = b && VST[b.dataset.vbalt]; if (!S0 || !S0.alt) return;
  const to = S0.alt; S0.alt = { V: S0.V, lem: S0.lem, nm: S0.nm, gl: S0.gl }; S0.V = to.V; S0.lem = to.lem; S0.nm = to.nm; if (to.nm) { S0.morph = to.nm; S0.gl = to.gl; } Object.assign(S0, vbSel(to.V, S0.parse, S0.form)); S0.pv = null; $('pd').innerHTML = parBoxHTML('pd');
});
document.addEventListener('click', e => {
  const b = e.target.closest('.vtab'); if (!b || b.classList.contains('ptab')) return;
  const id = b.dataset.vp, S0 = VST[id]; if (!S0) return;
  if (b.dataset.vt) { S0.t = b.dataset.vt; const Vs = vbVoices(S0.V, S0.t); if (!Vs.includes(S0.v)) S0.v = (S0.v === 'm' && Vs.includes('p')) ? 'p' : (S0.v === 'p' && Vs.includes('m')) ? 'm' : Vs[0]; }
  if (b.dataset.vv) S0.v = b.dataset.vv;
  const box = id === 'pd' ? $('pd') : $('lvb'); if (box) { box.innerHTML = parBoxHTML(id); const me = box.querySelector('.cjt .me'); if (me && id === 'pd') me.scrollIntoView({ block: 'nearest' }); }
});
// ---------- participles: full declension and the Participia summary ----------
// The declension is generated by js/ptc.js (PTCD.decline) from the nominatives in data/verbs, the same code the tests run.
// data/verbs also holds per participle key: "<key>~" = hex mask per variant of the 36 cells attested in the corpus,
// "<key>!" = note per variant (tr, intr, byf, supp, p2, unc, auto, imp, eimi); data/ptco/<n>.json = the site's occurrences.
const PKEYS = [['p', 'a'], ['p', 'm'], ['f', 'a'], ['f', 'm'], ['f', 'p'], ['a', 'a'], ['a', 'm'], ['a', 'p'], ['r', 'a'], ['r', 'm'], ['t', 'a'], ['t', 'm']];
const PCELL = (g, nm, i) => 'mfn'.indexOf(g) * 12 + (nm === 'sg' ? 0 : nm === 'pl' ? 5 : 10) + i;
const PTO = {};
const loadPtco = lem => { const k = vbHash(lem); return (PTO[k] = PTO[k] || fetch(`data/ptco/${k}.json?v=c1798577465`).then(r => r.json()).catch(() => ({}))).then(B => B[lem] || {}); };
const PTX = {
  en: { sum: 'Participia', conj: 'Conjugation', back: 'Back', lat: { p: 'praesentis', f: 'futuri', a: 'aoristi', r: 'perfecti', t: 'futuri exacti' }, vl: { a: 'activi', m: 'medii', p: 'passivi', mp: 'medii et passivi' },
    loc: { p: 'present', f: 'future', a: 'aorist', r: 'perfect', t: 'future perfect', a2: 'active', m: 'middle', p2: 'passive', mp: 'middle/passive' },
    col: { a: 'Activum', m: 'Medium', p: 'Passivum', mp: 'Medium et passivum' },
    md: { ont: 'stem in -οντ-', aont: 'contracted (-άω): stem in -ωντ-', eont: 'contracted (-έω, -όω; contract future): stem in -ουντ-', ant: 'stem in -αντ-', ent: 'stem in -εντ-', ous: 'stem in -οντ-, nom. -ούς', unt: 'stem in -υντ-', ot: 'perfect stem in -οτ-, fem. -υῖα', wt: 'stem in -ωτ-, fem. -ῶσα', men: '-μενος, -η, -ον, declined like ἀγαθός' },
    ty: { s2: 'second (strong) aorist', s1: 'first (weak) aorist', root: 'root aorist', th: 'θη-aorist', p2a: 'second aorist passive', p1: 'κ-perfect', p2: 'second perfect' },
    nt: { tr: 'transitive', intr: 'intransitive', byf: 'by-form', supp: 'suppletive stem', p2: 'second perfect', unc: 'uncontracted form', auto: 'nominative reconstructed from the attested forms', imp: 'impersonal: neuter only', eimi: 'supplied by εἶμι “go” (EDITORIAL.md)' },
    grey: 'Grey: not found in the corpus (Attic prose), generated by the rules of the model.', dbt: '?: the accent depends on a vowel length that is not known.', none: '—: the form does not exist (impersonal verb).',
    occ: 'On this site', ex: 'Tap a form with a number to see where it occurs.', tr: 'translation', notr: 'no translation of this passage', also: 'The same spelling is also', asfin: 'a finite form', asptc: 'a participle', main: 'main entry', ho: 'Handout', here: 'In this passage' },
  ru: { sum: 'Participia', conj: 'Спряжение', back: 'Назад', lat: { p: 'praesentis', f: 'futuri', a: 'aoristi', r: 'perfecti', t: 'futuri exacti' }, vl: { a: 'activi', m: 'medii', p: 'passivi', mp: 'medii et passivi' },
    loc: { p: 'настоящего времени', f: 'будущего времени', a: 'аориста', r: 'перфекта', t: 'будущего совершенного', a2: 'действ. залога', m: 'сред. залога', p2: 'страд. залога', mp: 'средне-страд. залога' },
    col: { a: 'Activum', m: 'Medium', p: 'Passivum', mp: 'Medium et passivum' },
    md: { ont: 'основа на -οντ-', aont: 'стяжённое (-άω): основа на -ωντ-', eont: 'стяжённое (-έω, -όω; стяжённое будущее): основа на -ουντ-', ant: 'основа на -αντ-', ent: 'основа на -εντ-', ous: 'основа на -οντ-, им. п. -ούς', unt: 'основа на -υντ-', ot: 'основа перфекта на -οτ-, ж. р. -υῖα', wt: 'основа на -ωτ-, ж. р. -ῶσα', men: '-μενος, -η, -ον, склоняется как ἀγαθός' },
    ty: { s2: 'второй (сильный) аорист', s1: 'первый (слабый) аорист', root: 'корневой аорист', th: 'аорист на -θη-', p2a: 'второй аорист пассива', p1: 'перфект на -κ-', p2: 'второй перфект' },
    nt: { tr: 'переходное', intr: 'непереходное', byf: 'параллельная форма', supp: 'супплетивная основа', p2: 'второй перфект', unc: 'нестяжённая форма', auto: 'им. п. восстановлен по засвидетельствованным формам', imp: 'безличный глагол: только ср. р.', eimi: 'от εἶμι «идти» (EDITORIAL.md)' },
    grey: 'Серым — формы, которых нет в корпусе (аттическая проза); они образованы по правилам своего типа.', dbt: '?: ударение зависит от долготы гласного, которая неизвестна.', none: '—: такой формы нет (безличный глагол).',
    occ: 'На сайте', ex: 'Нажмите на форму с числом, чтобы увидеть, где она встречается.', tr: 'перевод', notr: 'перевода этого места нет', also: 'То же написание — ещё и', asfin: 'личная форма', asptc: 'причастие', main: 'основная статья', ho: 'Пособие', here: 'В этом месте' },
  ka: { sum: 'Participia', conj: 'უღლება', back: 'უკან', lat: { p: 'praesentis', f: 'futuri', a: 'aoristi', r: 'perfecti', t: 'futuri exacti' }, vl: { a: 'activi', m: 'medii', p: 'passivi', mp: 'medii et passivi' },
    loc: { p: 'აწმყოს', f: 'მყოფადის', a: 'აორისტის', r: 'პერფექტის', t: 'futurum exactum-ის', a2: 'მოქმ. გვარი', m: 'საშ. გვარი', p2: 'ვნებ. გვარი', mp: 'საშუალ-ვნებ. გვარი' },
    col: { a: 'Activum', m: 'Medium', p: 'Passivum', mp: 'Medium et passivum' },
    md: { ont: 'ფუძე -οντ-', aont: 'შეკუმშული (-άω): ფუძე -ωντ-', eont: 'შეკუმშული (-έω, -όω; შეკუმშული მყოფადი): ფუძე -ουντ-', ant: 'ფუძე -αντ-', ent: 'ფუძე -εντ-', ous: 'ფუძე -οντ-, სახ. -ούς', unt: 'ფუძე -υντ-', ot: 'პერფექტის ფუძე -οτ-, მდედრ. -υῖα', wt: 'ფუძე -ωτ-, მდედრ. -ῶσα', men: '-μενος, -η, -ον, იბრუნვის როგორც ἀγαθός' },
    ty: { s2: 'მეორე (ძლიერი) აორისტი', s1: 'პირველი (სუსტი) აორისტი', root: 'ძირეული აორისტი', th: 'აორისტი -θη-', p2a: 'ვნებითის მეორე აორისტი', p1: 'პერფექტი -κ-', p2: 'მეორე პერფექტი' },
    nt: { tr: 'გარდამავალი', intr: 'გარდაუვალი', byf: 'პარალელური ფორმა', supp: 'სუპლეტიური ფუძე', p2: 'მეორე პერფექტი', unc: 'შეუკუმშავი ფორმა', auto: 'სახელობითი აღდგენილია დადასტურებული ფორმებით', imp: 'უპირო ზმნა: მხოლოდ საშუალო სქესი', eimi: 'εἶμι «სვლის» ფორმა (EDITORIAL.md)' },
    grey: 'ნაცრისფრად — კორპუსში (ატიკური პროზა) დაუდასტურებელი, ნიმუშის წესებით ნაწარმოები ფორმები.', dbt: '?: მახვილი დამოკიდებულია ხმოვნის სიგრძეზე, რომელიც უცნობია.', none: '—: ასეთი ფორმა არ არსებობს (უპირო ზმნა).',
    occ: 'საიტზე', ex: 'დააჭირეთ რიცხვიან ფორმას, რომ ნახოთ, სად გვხვდება.', tr: 'თარგმანი', notr: 'ამ ადგილის თარგმანი არ არის', also: 'იგივე დაწერილობა ასევე არის', asfin: 'პირიანი ფორმა', asptc: 'მიმღეობა', main: 'ძირითადი სტატია', ho: 'სახელმძღვანელო', here: 'ამ ადგილას' } };
const PX = () => PTX[S.lang] || PTX.en;
// the card's table button: a finite verb opens its conjugation, a participle (or a noun, adjective) its declension
const PARV = { en: 'Conjugation table', ru: 'Парадигма', ka: 'პარადიგმა' };
const parLabel = () => curVerb && !(VST.pd && VST.pd.pv) ? (PARV[S.lang] || PARV.en) : t().par;
const PDU = ['τὼ', 'τοῖν'];   // the Attic dual article, one form for the three genders (grave: a word follows it)
// the variants of one participle key: [{R (declension), att (36 booleans), note, m}]
const PVC = new Map();
function ptcVars(V, lem, k) {
  const val = V[k], ck = lem + '|' + k; if (val && PVC.has(ck)) return PVC.get(ck);
  if (!val || typeof PTCD === 'undefined') return [];
  const hints = Object.keys(V).filter(kk => kk.length === 3 && kk[0] === k[0]).flatMap(kk => V[kk].split(/[|,]/)).flatMap(x => x.split('/')).filter(Boolean);
  let [ms, fs, ns] = (val.split(',').concat(['', ''])).slice(0, 3).map(x => x.split('/'));
  const imp = (V[k + '!'] || '') === 'imp'; if (!ms.some(Boolean) && ns[0]) ms = [ns[0].replace(/όν$/, 'ών').replace(/ον$/, 'ων').replace(/ός$/, 'ώς')];
  const masks = (V[k + '~'] || '').split('/'), notes = (V[k + '!'] || '').split('/');
  const out = [];
  ms.forEach((m, i) => {
    if (!m) return;
    const R = PTCD.decline(m, fs[i] || '', ns[i] || '', { lemma: lem, key: k, hints }); if (!R) return;
    let b = 0n; try { b = BigInt('0x' + (masks[i] || '0')); } catch (e) {}
    const att = Array.from({ length: 36 }, (_, c) => !!((b >> BigInt(c)) & 1n));
    out.push({ R, att, note: notes[i] || (notes.length === 1 && ['auto', 'imp', 'eimi'].includes(notes[0]) ? notes[0] : ''), imp: !!imp });
  });
  PVC.set(ck, out); return out;
}
const pcells = R => { const a = []; for (const g of 'mfn') for (const nm of ['sg', 'pl', 'du']) a.push(...R[g][nm]); return a; };
// tense, voice, cell of a parsed participle ("verb: aorist passive participle, genitive plural feminine")
function ptcParse(p) {
  const m = /(present|aorist|future perfect|future|perfect) (active|middle\/passive|middle|passive) participle, (\w+) (singular|plural|dual) (masculine|feminine|neuter)/.exec(p || '');
  if (!m) return null;
  const t = { present: 'p', aorist: 'a', future: 'f', perfect: 'r', 'future perfect': 't' }[m[1]];
  const v = m[2] === 'active' ? 'a' : m[2] === 'passive' && 'af'.includes(t) ? 'p' : 'm';
  const nm = m[4] === 'singular' ? 'sg' : m[4] === 'plural' ? 'pl' : 'du';
  const ci = nm === 'du' ? (/nominative|accusative|vocative/.test(m[3]) ? 0 : 1) : ['nominative', 'genitive', 'dative', 'accusative', 'vocative'].indexOf(m[3]);
  return { k: t + 'p' + v, nm, cell: PCELL(m[5][0], nm, ci) };
}
const pkeyOf = (V, k) => V[k] ? k : (k[2] === 'p' && 'af'.includes(k[0]) && V[k[0] + 'pm'] ? k[0] + 'pm' : k);
function ptcLabel(k, mp) {
  const X = PX(), v = mp && k[2] === 'm' ? 'mp' : k[2];
  const loc = S.lang === 'en' ? `${X.loc[k[0]]} ${{ a: X.loc.a2, m: X.loc.m, p: X.loc.p2, mp: X.loc.mp }[v]} participle` :
    S.lang === 'ru' ? `причастие ${X.loc[k[0]]}, ${{ a: X.loc.a2, m: X.loc.m, p: X.loc.p2, mp: X.loc.mp }[v]}` : `${X.loc[k[0]]} მიმღეობა, ${{ a: X.loc.a2, m: X.loc.m, p: X.loc.p2, mp: X.loc.mp }[v]}`;
  return `participium ${X.lat[k[0]]} ${X.vl[v]} — ${loc}`;
}
function ptcType(k, R) {
  const X = PX(), m = R.m.sg[0], b = PTCD.plain(m);
  let ty = '';
  if (k === 'apa') ty = R.model === 'ont' ? X.ty.s2 : R.model === 'ant' && /[σψξλνρ]ας$/.test(b) ? X.ty.s1 : ['ant', 'ent', 'ous', 'unt'].includes(R.model) ? X.ty.root : '';
  if (k === 'app') ty = /θεις$/.test(b) ? X.ty.th : X.ty.p2a;
  if (k === 'rpa') ty = /κως$/.test(b) ? X.ty.p1 : X.ty.p2;
  return [ty, X.md[R.model]].filter(Boolean).join(', ');
}
const PMP = V => (k, t) => k[2] === 'm' && 'prt'.includes(t);   // present, perfect, future perfect: one middle/passive form
// the box (card #pd, lexicon #lvb): conjugation, Participia summary or one participle's declension
function parBoxHTML(id) {
  const S0 = VST[id]; if (!S0) return '';
  return S0.pv ? (S0.pv.view === 'sum' ? ptcSumHTML(id) : ptcDeclHTML(id)) : verbParHTML(id);
}
function ptcNav(id, here) {
  const X = PX(), S0 = VST[id];
  return `<div class="vtabs vv">` + [['conj', X.conj], ['sum', X.sum]].map(([v, l]) =>
    `<button class="vtab ptab${here === v ? ' on' : ''}" data-vp="${id}" data-pv="${v}">${esc(l)}</button>`).join('') +
    (S0.pv && S0.pv.view === 'decl' && S0.pv.from === 'sum' ? `<button class="vtab ptab" data-vp="${id}" data-pv="sum">← ${esc(X.back)}</button>` : '') + '</div>';
}
function ptcSumHTML(id) {
  const S0 = VST[id], { V, lem } = S0, X = PX();
  const rows = [['p', 'Praesens'], ['f', 'Futurum'], ['a', 'Aoristus'], ['r', 'Perfectum'], ['t', 'Futurum exactum']];
  const hasP = PKEYS.some(([t, v]) => v === 'p' && V[t + 'p' + v]);
  const cols = hasP ? ['a', 'm', 'p'] : ['a', 'm'];
  const cell = (t, v) => {
    const k = t + 'p' + v;
    if (v === 'p' && 'prt'.includes(t)) return V[t + 'pm'] ? `<td class="psame">= ${esc(X.col.m)}</td>` : '<td></td>';
    const vs = ptcVars(V, lem, k); if (!vs.length) return '<td></td>';
    return '<td>' + vs.map((x, i) => {
      const n = ['m', 'f', 'n'].map((g, j) => x.imp && g !== 'n' ? '' : `<span class="${x.att[j * 12] ? '' : 'rc'}">${esc(x.R[g].sg[0])}</span>`).filter(Boolean).join(', ');
      return `<button class="pbtn" data-vp="${id}" data-pk="${k}" data-pi="${i}" lang="grc">${n}</button>${x.note && x.note !== 'auto' ? ` <small class="pnote">${esc(X.nt[x.note] || '')}</small>` : ''}`;
    }).join('<br>') + '</td>';
  };
  let h = ptcNav(id, 'sum') + `<table class="adjt psum"><tr><th></th>${cols.map(v => `<th>${esc(v === 'm' && !hasP ? X.col.mp : X.col[v])}</th>`).join('')}</tr>`;
  for (const [t, nm] of rows) {
    if (!cols.some(v => V[t + 'p' + v])) continue;
    h += `<tr><th>${nm}</th>${cols.map(v => cell(t, v)).join('')}</tr>`;
  }
  h += '</table>';
  h += `<p class="note">${esc(X.grey)}</p>`;
  return h;
}
function ptcDeclHTML(id) {
  const S0 = VST[id], { V, lem } = S0, P0 = S0.pv, X = PX(), G = GSH[S.lang] || GSH.en;
  const vs = ptcVars(V, lem, P0.k); if (!vs.length) return ptcNav(id, '') ;
  const vi = Math.min(P0.vi || 0, vs.length - 1), x = vs[vi], R = x.R, occ = P0.occ || {};
  const nm = P0.nm || 'sg', base = nm === 'sg' ? 0 : nm === 'pl' ? 5 : 10, nrow = nm === 'du' ? 2 : 5;
  const mpm = PMP(V)(P0.k, P0.k[0]);
  const nom = ['m', 'f', 'n'].filter(g => !(x.imp && g !== 'n')).map(g => `<span class="art">${ART[g][0]}</span> ${esc(R[g].sg[0])}`).join(' · ');
  let h = ptcNav(id, '');
  h += `<div class="phd"><div class="pnom" lang="grc">${nom}</div><div class="lexm">${esc(ptcLabel(P0.k, mpm))}</div>` +
    `<div class="lexm"><b lang="grc">${esc(S0.morph || lem)}</b>${!S0.nm && S0.morph && S0.morph !== lem ? ` → <b lang="grc">${esc(lem)}</b> (${esc(X.main)})` : ''}${S0.gl ? ` «${esc(S0.gl)}»` : ''}</div>` +
    `<div class="lexm">${esc(ptcType(P0.k, R))}${x.note ? ` · ${esc(X.nt[x.note] || '')}` : ''}</div></div>`;
  if (vs.length > 1) h += `<div class="vtabs vv">${vs.map((y, i) => `<button class="vtab ptab${i === vi ? ' on' : ''}" data-vp="${id}" data-pvi="${i}" lang="grc">${esc(y.R.m.sg[0])}${y.note && X.nt[y.note] ? ` <small>${esc(X.nt[y.note])}</small>` : ''}</button>`).join('')}</div>`;
  h += `<div class="vtabs vv">${['sg', 'pl', 'du'].map(n => `<button class="vtab ptab${n === nm ? ' on' : ''}" data-vp="${id}" data-pn="${n}">${esc(t()[n])}</button>`).join('')}</div>`;
  const cs = t().cases, cols = ['m', 'f', 'n'];
  let grey = false, dbt = false, none = false;
  h += `<div class="ptw"><table class="adjt ptct"><tr><th></th>${cols.map(g => `<th>${esc(G[g])}</th>`).join('')}</tr>`;
  for (let r = 0; r < nrow; r++) {
    const label = nm === 'du' ? (r === 0 ? `${cs[0]} ${cs[3]} ${cs[4]}` : `${cs[1]} ${cs[2]}`) : cs[r];
    h += `<tr><th>${esc(label)}</th>`;
    for (const g of cols) {
      const c = PCELL(g, nm, r), w = R[g][nm][r];
      if (!w || (x.imp && g !== 'n')) { none = none || x.imp; h += '<td>—</td>'; continue; }
      const n = occ[c] ? occ[c][0] : 0, att = x.att[c] || n > 0, d = R.doubt[`${g}.${nm}.${r}`];
      if (!att) grey = true; if (d) dbt = true;
      const art = nm === 'du' ? PDU[r] : ART[g][base + r];
      h += `<td class="${att ? '' : 'rc'}${c === P0.cell ? ' me' : ''}${n ? ' pocc' : ''}"${n ? ` data-vp="${id}" data-pc="${c}"` : ''}${d ? ` title="${esc(X.dbt)}"` : ''}>${artSpan(art)}<span lang="grc">${esc(PTCD.show(w))}</span>${d ? '<sup>?</sup>' : ''}${n ? `<sup class="pn">${n}</sup>` : ''}</td>`;
    }
    h += '</tr>';
  }
  h += '</table></div>';
  h += [grey && X.grey, dbt && X.dbt, none && X.none].filter(Boolean).map(s => `<p class="note">${esc(s)}</p>`).join('');
  if (P0.also) h += `<p class="note">${esc(X.also)}: ${esc(P0.also)}</p>`;
  if (P0.ho) h += P0.ho;
  // the site's occurrences of this participle
  const tot = Object.values(occ).reduce((a, o) => a + o[0], 0);
  if (tot) {
    const c = P0.ex != null && occ[P0.ex] ? P0.ex : null;
    h += `<section class="pex"><h3>${esc(X.occ)}: ${tot}</h3>`;
    if (c == null) h += `<p class="note">${esc(X.ex)}</p>`;
    else h += occ[c][1].map((e, i) => `<p><span lang="grc">${esc(e[2])}<b>${esc(e[3])}</b>${esc(e[4])}</span> — <a class="lexa" href="#${esc(e[0])}">${esc(lexLab(e[1]))}</a>` +
      ` <button class="ptr" data-vp="${id}" data-ph="${esc(e[0])}" data-pr="${esc(e[5])}">${esc(X.tr)}</button><span class="ptrt" id="ptr-${id}-${i}"></span></p>`).join('') +
      (occ[c][0] > occ[c][1].length ? `<p class="note">… ${occ[c][0]}×</p>` : '');
    h += '</section>';
  }
  return h;
}
// open the declension of key k (variant vi) in box id; nm/cell from the token's parse when there is one
function ptcOpen(id, k, vi, nm, cell, from) {
  const S0 = VST[id]; if (!S0) return;
  S0.pv = { view: 'decl', k, vi: vi || 0, nm: nm || 'sg', cell: cell == null ? null : cell, from: from || '', occ: {}, ho: S0.pv && S0.pv.k === k ? S0.pv.ho : '', also: S0.pv && S0.pv.k === k ? S0.pv.also : '' };
  ptcRender(id);
  loadPtco(S0.lem).then(O => { if (S0.pv && S0.pv.k === k) { S0.pv.occ = O[k] || {}; ptcRender(id); } });
}
function ptcRender(id) { const box = id === 'pd' ? $('pd') : $('lvb'); if (box) box.innerHTML = parBoxHTML(id); }
// translations of the examples: the text's own file, kept like the texts the reader opens
async function ptcTr(hash, ref) {
  const file = 'data/' + hash.replace(/-[^-]+$/, '') + '.json';
  if (!cache[file]) { try { cache[file] = await (await fetch(file + '?v=c1798577465')).json(); } catch (e) { return null; } }
  const T = cache[file].tr || {}, lg = T[S.lang] && Object.keys(T[S.lang]).length ? S.lang : (T.ru ? 'ru' : 'en');
  return (T[lg] || {})[ref] || null;
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-vp]'); if (!b || b.classList.contains('vtab') && !b.classList.contains('ptab')) return;
  const id = b.dataset.vp, S0 = VST[id]; if (!S0) return;
  if (b.dataset.pv) { e.stopPropagation(); if (b.dataset.pv === 'conj') S0.pv = null; else S0.pv = { view: 'sum' }; ptcRender(id); return; }
  if (b.dataset.pk) { const c = b.dataset.pcl ? +b.dataset.pcl : null; ptcOpen(id, b.dataset.pk, +b.dataset.pi || 0, c == null ? 'sg' : ['sg', 'sg', 'sg', 'sg', 'sg', 'pl', 'pl', 'pl', 'pl', 'pl', 'du', 'du'][c % 12], c, S0.pv ? 'sum' : 'conj'); return; }
  if (!S0.pv) return;
  if (b.dataset.pn) { S0.pv.nm = b.dataset.pn; ptcRender(id); return; }
  if (b.dataset.pvi) { S0.pv.vi = +b.dataset.pvi; ptcRender(id); return; }
  if (b.dataset.pc) { S0.pv.ex = S0.pv.ex === +b.dataset.pc ? null : +b.dataset.pc; ptcRender(id); return; }
  if (b.dataset.ph) {
    const out = b.nextElementSibling; if (!out) return;
    if (out.textContent) { out.textContent = ''; return; }
    ptcTr(b.dataset.ph, b.dataset.pr).then(s => { out.textContent = ' ' + (s || PX().notr); });
  }
}, true);
// the same spelling as a finite form or as another participle (λύουσι: 3 pl. or dat. pl. of the participle)
function ptcAlso(V, lem, form, notK) {
  const me = plainAcc(form), out = [], X = VPL[S.lang] || VPL.en;
  for (const [k0, val] of Object.entries(V)) {
    if (k0.length !== 3 || k0[1] === 'p' || k0[1] === 'n') continue;
    val.split('|').forEach((w, i) => { if (w && w.replace(/^\*/, '').split('/').some(y => plainAcc(y) === me)) out.push(`${X.t[k0[0]] || ''} ${(VMN[S.lang] || VMN.en)[k0[1]] || ''} ${X.pn[i] || ''}`.trim()); });
  }
  return out.length ? `${PX().asfin} (${out.join('; ')})` : '';
}
function ptcAlsoPtc(V, lem, form) {
  const me = plainAcc(form), out = [];
  for (const [t, v] of PKEYS) {
    const k = t + 'p' + v;
    for (const x of ptcVars(V, lem, k)) pcells(x.R).forEach((w, c) => { if (w && PTCD.variants(w).some(y => plainAcc(y) === me)) out.push([k, c]); });
  }
  return out;
}
const loadNouns = () => NOUNS || (NOUNS = fetch('data/nouns.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const plainAcc = f => (f || '').normalize('NFD').replace(/\u0300/g, '\u0301').normalize('NFC').toLowerCase();
// is this form of cell i the one of the card (me)? ν may follow only the dative plural in -σι, -ξι, -ψι, accented or not (Smyth 134; tools/table_check.py movable)
const isMe = (y, me, i) => { const p = plainAcc(y); return p === me || i === 7 && /[σξψ][ιί]$/.test(p) && p + 'ν' === me; };
// declension label: "II declension", "II declension (Attic)" for the νεώς type, "(like X)" / "(stem in -X-)", gender
function declLabel(lem, n) {
  const [d, typ, g] = n;
  if (typ === 'indecl') return (INDECL[S.lang] || INDECL.en).replace(/\.$/, '') + (t().gend[g] ? ', ' + t().gend[g] : '');
  const att = d === 2 && (typ === 'νεώς' || lem === 'νεώς');
  let s = d ? (att ? t().decl_att : t().decl[d]) : '';
  if (typ && typ !== lem) s += typ.startsWith('-') ? ` (${t().stem} ${typ})` : ` (${t().like} ${typ})`;
  if (g && t().gend[g]) s += (s ? ', ' : '') + t().gend[g];
  return s;
}
// a feminine noun whose word has only a masculine noun table (ἡ ξένη under ξένος): the table of the adjective, which has the feminine
function nounInfo(lem, form, other, parse) {
  const c0 = CSEQ; loadNouns().then(N => { if (stale(c0)) return;
    const n = N[lem];
    if (other && (!n || n[2] === 'm' && / feminine/.test(parse || ''))) return other();
    if (!n || !$('card').classList.contains('on')) return;
    const s = declLabel(lem, n);
    $('dc').textContent = s; $('dc').hidden = !s;
    curNoun = { n, form }; curAdj = null;
    $('par').hidden = !n[3] && n[1] !== 'indecl'; $('par').textContent = t().par;
  });
}
// article by gender: sg N G D A V, pl N G D A V (vocative with ὦ)
// ὦ before a vocative is the interjection (a particle), not a form of the article: marked so, and named in its title
const VOC = { en: 'ὦ: interjection before the vocative, not a form of the article', ru: 'ὦ — междометие при звательном падеже, а не форма артикля', ka: 'ὦ — შორისდებული წოდებითთან, არა არტიკლის ფორმა' };
const artSpan = x => x === 'ὦ' ? `<span class="art voc" title="${esc(VOC[S.lang] || VOC.en)}">ὦ</span> ` : `<span class="art">${x}</span> `;
const ART = {
  m: ['ὁ', 'τοῦ', 'τῷ', 'τὸν', 'ὦ', 'οἱ', 'τῶν', 'τοῖς', 'τοὺς', 'ὦ'],
  f: ['ἡ', 'τῆς', 'τῇ', 'τὴν', 'ὦ', 'αἱ', 'τῶν', 'ταῖς', 'τὰς', 'ὦ'],
  n: ['τὸ', 'τοῦ', 'τῷ', 'τὸ', 'ὦ', 'τὰ', 'τῶν', 'τοῖς', 'τὰ', 'ὦ'],
};
function paradigmHTML(n0, form0) {
  const { n, form } = n0 ? { n: n0, form: form0 } : curNoun;
  if (n[1] === 'indecl') { const a = ART[n[2]].slice(0, 4).join(', '); return `<p class="note">${esc((INDECL[S.lang] || INDECL.en).replace(/\.$/, ''))}: ${a}.</p>`; }
  const F = n[3].split('|'), st = n[4], me = form ? plainAcc(form) : null;
  const hasPl = F.slice(5).some(Boolean);
  const A = n[2] === 'mf' ? ART.m.map((x, i) => x === ART.f[i] ? x : `${x}/${ART.f[i]}`) : ART[n[2]], art = i => A ? artSpan(A[i]) : '';
  // what is known of a form (tools/noun_evidence.py): a = ancient text, parse checked; u = ancient text, automatic parse; s = only a study book; d = only a dictionary; g = the pattern.
  // p = the forms of the cell differ, or the genders of a noun of two: n[7] = {cell: a mark for each form, or three for each: masculine, feminine, gender not told}. Every mark but a and g has a sign of its own beside the colour
  const X = n[7] || {}, GS = GSH[S.lang] || GSH.en, ES = EVS[S.lang] || EVS.en, mf = n[2] === 'mf', used = new Set();
  // two genders: each that is proved, and "m./f.?" where the best evidence does not tell the gender; a dictionary form has no gender of its own here
  const say = (y, k) => evForm(y, [['', k]], used);
  const two = (y, o) => { const [m, f, c] = o, k = [...EVO].find(x => o.includes(x)); return k === 'g' || k === 'd' ? say(y, k) : evForm(y, [...(c === k && m !== k && f !== k ? [[ES.mf, c]] : []), [GS.m, m], [GS.f, f]], used, 'm'); };
  const forms = (w, i, k) => w.split('/').map((y, j) => k !== 'p' ? say(y, k) : mf ? two(y, X[i].slice(3 * j, 3 * j + 3)) : say(y, X[i][j])).join('/');
  const cell = i => F[i] ? `<td class="${F[i].split('/').some(x => isMe(x, me, i)) ? 'me' : ''}">${art(i)}${forms(F[i], i, st[i])}</td>` : '<td>—</td>';
  // a model dual (grey) only where the noun has both numbers, and in a case that the table has: not for Ἅιδης or δικαιότης; a dual that is attested, or that stands in the text, is always shown
  const ds = n[6] || '', dI = [0, 1, 1, 0, 0], both = F.slice(0, 5).some(Boolean) && hasPl, D0 = n[5] ? n[5].split('|') : [];
  const dst = c => ds.length === 5 ? ds[c] : ds[dI[c]];
  const dw = c => { const w = D0[dI[c]]; return w && (dst(c) !== 'g' || plainAcc(w) === me || both && (F[c] || F[c + 5])) ? w : ''; };
  const DU = [0, 1, 2, 3, 4].some(dw);
  const dcell = c => { const w = dw(c); return w ? `<td class="${plainAcc(w) === me ? 'me' : ''}">${artSpan(c === 4 ? 'ὦ' : dI[c] ? 'τοῖν' : 'τὼ')}${forms(w, 10 + c, dst(c))}</td>` : '<td>—</td>'; };
  let h = `<table><tr><th></th><th>${esc(t().sg)}</th>${hasPl ? `<th>${esc(t().pl)}</th>` : ''}${DU ? `<th>${esc(t().du)}</th>` : ''}</tr>`;
  for (let c = 0; c < 5; c++) h += `<tr><th>${esc(t().cases[c])}</th>${cell(c)}${hasPl ? cell(c + 5) : ''}${DU ? dcell(c) : ''}</tr>`;
  h += '</table>';
  h += evNotes(used);
  return h;
}
function hide() { cxMark(false); idmMark([]); $('card').classList.remove('on'); if (sel) sel.classList.remove('sel'); sel = null; }

// ---------- lexicon: headwords from the texts, E. Cherny and LSJ; verb government; verb examples from the site ----------
// data/lexicon.json = {h: [[lemma, display, pos, en, ru, ka, count]], f: {plain form: [headword idx]}}; data/lexex.json = {lemma: [[hash, label, before, form, after]]}
const LEXT = {
  ru: { h: 'Лексикон', note: 'Словари Черного, Вейсмана и LSJ: значения, управление глаголов, склонение и примеры из текстов сайта.', open: 'Открыть',
        ph: 'Слово по-гречески (λέγω, λεγ…, ἔλεγον или латиницей: oikos) или значение по-русски', none: 'Ничего не найдено.', site: 'на сайте', ex: 'Примеры из текстов',
        times: n => n ? `${n}× в текстах сайта` : 'в текстах сайта не встречается', hint: 'Можно вводить без ударений и придыханий, любую форму, встречающуюся в текстах, а также латиницей (oikos, theos, lego).', forms: 'форма' },
  en: { h: 'Lexicon', note: 'Cherny’s and Weisman’s dictionaries and LSJ: meanings, verb government, declension and examples from the texts on this site.', open: 'Open',
        ph: 'A Greek word (λέγω, λεγ…, ἔλεγον, or oikos in Latin letters) or an English meaning', none: 'Nothing found.', site: 'on this site', ex: 'Examples from the texts',
        times: n => n ? `${n}× in the texts on this site` : 'not found in the texts on this site', hint: 'Accents and breathings are optional; any form that occurs in the texts can be entered; Latin transliteration (oikos, theos, lego) also works.', forms: 'form' },
  ka: { h: 'ლექსიკონი', note: 'ჩერნის, ვეისმანისა და LSJ-ის ლექსიკონები: მნიშვნელობები, ზმნების მართვა, ბრუნება და მაგალითები საიტის ტექსტებიდან.', open: 'გახსნა',
        ph: 'ბერძნული სიტყვა (λέγω, λεγ…, ἔλεγον ან ლათინურად: oikos) ან მნიშვნელობა ქართულად', none: 'ვერაფერი მოიძებნა.', site: 'საიტზე', ex: 'მაგალითები ტექსტებიდან',
        times: n => n ? `${n}× საიტის ტექსტებში` : 'საიტის ტექსტებში არ გვხვდება', hint: 'მახვილები და სუნთქვის ნიშნები არ არის აუცილებელი; შეიძლება ტექსტებში არსებული ნებისმიერი ფორმის შეყვანა.', forms: 'ფორმა' } };
const LEXPOS = {
  ru: { noun: 'сущ.', verb: 'глагол', adjective: 'прил.', adverb: 'нареч.', preposition: 'предлог', conjunction: 'союз', particle: 'частица', pronoun: 'местоим.', 'personal pronoun': 'личн. местоим.', 'relative pronoun': 'относит. местоим.', 'demonstrative pronoun': 'указат. местоим.', 'indefinite pronoun': 'неопред. местоим.', 'interrogative pronoun': 'вопрос. местоим.', article: 'артикль', 'definite article': 'артикль', numeral: 'числит.', interjection: 'междом.' },
  ka: { noun: 'არს. სახ.', verb: 'ზმნა', adjective: 'ზედს. სახ.', adverb: 'ზმნიზედა', preposition: 'წინდებული', conjunction: 'კავშირი', particle: 'ნაწილაკი', pronoun: 'ნაცვალსახ.',
        'personal pronoun': 'პირის ნაცვალსახ.', 'relative pronoun': 'მიმართ. ნაცვალსახ.', 'demonstrative pronoun': 'ჩვენ. ნაცვალსახ.', 'indefinite pronoun': 'განუსაზღვრ. ნაცვალსახ.', 'interrogative pronoun': 'კითხვ. ნაცვალსახ.',
        numeral: 'რიცხვითი', interjection: 'შორისდებული', article: 'არტიკლი', 'definite article': 'არტიკლი' } };
let LEX = null, LEXEX = null;
let CHDX = null;
const loadLex = () => LEX || (LEX = fetch('data/lexicon.json?v=c1798577465').then(r => r.json()).then(d => { d.p = d.h.map(h => lexPlain(h[0])); return d; }));
const loadLexEx = () => LEXEX || (LEXEX = fetch('data/lexex.json?v=c1798577465').then(r => r.json()).catch(() => ({})));
const lexPlain = s => s.normalize('NFD').replace(/[̀-ͯ͂-ͅ]/g, '').toLowerCase().replace(/[ςϲ]/g, 'σ');
const LEXLAB = { ru: { Cherny: 'Черный', Kühner: 'Кюнер', White: 'Уайт' }, ka: { Cherny: 'ჩერნი', Kühner: 'კიუნერი', White: 'უაითი' } };
const lexLab = s => s.replace(/^(Cherny|Kühner|White)\b/, m => (LEXLAB[S.lang] || {})[m] || m);
const isGreek = s => /[Ͱ-Ͽἀ-῿]/.test(s);
const lexGloss = h => S.lang === 'ru' ? (h[4] || h[3]) : S.lang === 'ka' ? (h[5] || h[3]) : h[3];
// Latin letters -> regex over plain Greek (e/o also match η/ω; h- as rough breathing is dropped)
function lexTranslit(q) {
  q = q.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z]/g, '');
  if (!q) return null;
  const M = [['rh', 'ρ'], ['ph', 'φ'], ['th', 'θ'], ['ch', 'χ'], ['kh', 'χ'], ['ps', 'ψ'], ['ks', 'ξ'], ['x', 'ξ'], ['a', 'α'], ['b', 'β'], ['g', 'γ'], ['d', 'δ'],
    ['e', '[εη]'], ['z', 'ζ'], ['i', 'ι'], ['j', 'ι'], ['k', 'κ'], ['c', 'κ'], ['q', 'κ'], ['l', 'λ'], ['m', 'μ'], ['n', 'ν'], ['o', '[οω]'], ['w', 'ω'],
    ['p', 'π'], ['r', 'ρ'], ['s', 'σ'], ['t', 'τ'], ['u', 'υ'], ['y', 'υ'], ['v', 'β'], ['f', 'φ']];
  let out = '', i = 0;
  if (q[0] === 'h' && q.length > 1) i = 1;
  while (i < q.length) {
    const m = M.find(([l]) => q.startsWith(l, i));
    if (!m) { i++; continue; }
    out += m[1]; i += m[0].length;
  }
  return out || null;
}
function lexFind(X, q) {
  q = q.trim(); if (!q) return [];
  const out = [], seen = new Set(), add = i => { if (!seen.has(i)) { seen.add(i); out.push(i); } };
  if (isGreek(q)) {
    const p = lexPlain(q).replace(/[^α-ωσ]/g, '');
    if (!p) return [];
    const nq = q.normalize('NFC').toLowerCase(), own = i => (X.h[i][0].normalize('NFC').toLowerCase() === nq ? 0 : 1), eq = [];   // ἀτεχνῶς before ἀτέχνως
    X.p.forEach((h, i) => { if (h === p) eq.push(i); });
    eq.sort((a, b) => own(a) - own(b)).forEach(add);
    (X.f[p] || []).slice().sort((a, b) => own(a) - own(b)).forEach(add);
    const pre = [];
    X.p.forEach((h, i) => { if (h !== p && h.startsWith(p)) pre.push(i); });
    pre.sort((a, b) => X.h[b][6] - X.h[a][6]).slice(0, 60).forEach(add);
  } else {
    // meaning search: the script of the query decides the language (Cyrillic -> Russian + Cherny, Georgian -> Georgian, Latin -> English)
    const ql = q.toLowerCase().trim(), hits = [];
    const lg = /[\u0400-\u04FF]/.test(ql) ? 'ru' : /[\u10A0-\u10FF]/.test(ql) ? 'ka' : 'en';
    const col = lg === 'ru' ? 4 : lg === 'ka' ? 5 : 3, C = CHDX || {}, SW = X.s || {};
    const rs = ql.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const sole = new RegExp('(^|[;,\\n])\\s*(an? |the )?' + rs + '\\s*($|[;,(\\n])', 'u');        // the word is a meaning by itself: «кошка; кот», "the sun, sunlight"
    const full = new RegExp('(^|[^\\p{L}])' + rs + '($|[^\\p{L}])', 'u');   // the whole word first: «храбро» before «храбрость»
    const wb = new RegExp('(^|[^\\p{L}])' + rs, 'u');
    X.h.forEach((h, i) => {
      const g = (h[col] || '').toLowerCase(), c = lg === 'ru' ? (C[h[0]] || '').toLowerCase() : '';
      if (((SW[h[0]] || {})[lg] || '').split(' ').includes(ql)) hits.push([i, -2]);
      else if (g.includes(ql)) hits.push([i, sole.test(g) ? -2 : full.test(g) ? -1 : wb.test(g) ? 0 : 1]);
      else if (c.includes(ql)) hits.push([i, wb.test(c) ? 2 : 3]);
    });
    const byUse = (a, b) => a[1] - b[1] || X.h[b[0]][6] - X.h[a[0]][6];
    const rx = lexTranslit(q);
    if (rx) {                                     // Latin transliteration: oikos, logos, lego, theos …
      const full = new RegExp('^' + rx + '$'), pre = new RegExp('^' + rx), ex = [], pr = [];
      X.p.forEach((h, i) => { if (full.test(h)) ex.push(i); else if (pre.test(h)) pr.push(i); });
      const bc = (a, b) => X.h[b][6] - X.h[a][6];
      ex.sort(bc).forEach(add);
      const en = hits.filter(x => x[1] === -2).sort(byUse).map(([i]) => i), fm = [];
      for (const f in X.f) if (full.test(f)) fm.push(...X.f[f]);
      en.forEach(add);                            // an English word (cat, sun, ant) before the Greek words that only begin with these letters (κατά, συν-, ἀντι-)
      fm.forEach(add);
      pr.sort(bc).slice(0, 40).forEach(add);
    }
    if (hits.filter(([i]) => !(X.a || {})[X.h[i][0]]).length < 8 && ql.length >= 5) {     // adverbs of adjectives do not count, so that «храбро» still leads to ἀνδρεῖος; убить -> уби(вать), kill -> kil(l)…: also try the stem
      const st = ql.slice(0, -2);
      X.h.forEach((h, i) => { const g = (h[col] || '').toLowerCase(); if (!g.includes(ql) && g.includes(st)) hits.push([i, 4]); });
    }
    hits.sort(byUse).slice(0, 60).forEach(([i]) => add(i));
  }
  return out.slice(0, 60);
}
async function lexicon(q) {
  D = null; text = null; bmButton();
  const X0 = LEXT[S.lang] || LEXT.en;
  document.title = `${X0.h} · Anagnosis`;
  // language switch rebuilds the page: keep a query typed after the entry was opened
  const keep = $('lq') && $('lq').dataset.lang !== S.lang && $('lq').dataset.typed ? $('lq').value : null;
  if (!$('lq') || $('lq').dataset.lang !== S.lang) {
    $('app').innerHTML = `<div class="wrap lex">
      <div class="title lext"><a href="#">${esc(t().back)}</a><h1>${esc(X0.h)}</h1></div>
      <input id="lq" data-lang="${S.lang}" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="${esc(X0.ph)}" aria-label="${esc(X0.h)}">
      <p class="lexhint">${esc(X0.hint)}</p>
      <div id="lres" class="lres"></div><div id="lent" class="lent"></div></div>`;
    $('lq').addEventListener('input', e => { e.target.dataset.typed = '1'; lexList(e.target.value); });
    $('lq').addEventListener('keydown', e => { if (e.key === 'Enter') { const a = document.querySelector('#lres a'); if (a) location.hash = a.getAttribute('href'); } });
  }
  if (!CHDX) loadChd().then(C => { CHDX = C; if ($('lq') && !$('lent').innerHTML) lexList($('lq').value); });
  let X; try { X = await loadLex(); } catch (e) { $('lres').innerHTML = `<p class="empty">${esc(t().failed)}</p>`; return; }
  if (keep !== null) { $('lq').value = keep; $('lq').dataset.typed = '1'; $('lent').innerHTML = ''; lexList(keep); return; }
  const i = q ? X.h.findIndex(h => h[0] === q) : -1;
  $('lq').dataset.typed = '';
  if (i >= 0) { if ($('lq').value === '' ) $('lq').value = X.h[i][1].split(',')[0]; $('lres').innerHTML = ''; lexEntry(X, i); }
  else { $('lent').innerHTML = ''; if (q) $('lq').value = q; lexList($('lq').value); if (!q) $('lq').focus(); }
}
function lexList(q) {
  if (!LEX) return;
  LEX.then(X => {
    if ($('lq').value !== q) return;
    $('lent').innerHTML = '';
    const r = lexFind(X, q), X0 = LEXT[S.lang] || LEXT.en;
    $('lres').innerHTML = !q.trim() ? '' : !r.length ? `<p class="empty">${esc(X0.none)}</p>` :
      r.map(i => { const h = X.h[i];
        const g = /[\u0400-\u04FF]/.test(q) ? (h[4] || h[3]) : /[\u10A0-\u10FF]/.test(q) ? (h[5] || h[3]) : lexGloss(h);
        return `<a class="lexr" href="#lexicon/${encodeURIComponent(h[0])}"><b lang="grc">${esc(h[1] || h[0])}</b> <span>${esc(g || '')}</span>${h[6] ? `<small>${h[6]}×</small>` : ''}</a>`; }).join('');
  });
}
// an adverb and the adjective it belongs to (X.a, tools/adverbs.tsv): two entries, each with the way to the other
const LEXKIN = { ru: ['Наречие от', 'Наречие'], en: ['Adverb of', 'Adverb'], ka: ['ზმნიზედა სიტყვისგან', 'ზმნიზედა'] };
function lexKin(X, lem) {
  const K = LEXKIN[S.lang] || LEXKIN.en, A = X.a || {}, at = l => X.h.find(h => h[0] === l), a = h => `<a href="#lexicon/${encodeURIComponent(h[0])}" lang="grc">${esc(h[1] || h[0])}</a>${lexGloss(h) ? ' — ' + esc(lexGloss(h)) : ''}`;
  const from = A[lem] && at(A[lem]), to = Object.keys(A).filter(k => A[k] === lem).map(at).filter(Boolean);
  const Q = X.v || {}, VK = (VOXT[S.lang] || VOXT.en).l, vf = Q[lem] && at(Q[lem]), vt = Object.keys(Q).filter(k => Q[k] === lem).map(at).filter(Boolean), kin = (l, hs) => `<p class="lexs lexkin"><span class="pth">${esc(l)}:</span> ${hs.map(a).join('; ')}</p>`;
  if (vf || vt.length) return (vf ? kin(VK[0], [vf]) : '') + (vt.length ? kin(VK[1], vt) : '');
  return (from ? `<p class="lexs lexkin"><span class="pth">${esc(K[0])}:</span> ${a(from)}</p>` : '') + (to.length ? `<p class="lexs lexkin"><span class="pth">${esc(K[1])}:</span> ${to.map(a).join('; ')}</p>` : '');
}
// an additional entry (X.x, tools/lexicon_extra.tsv): what is to be known of the word, whence the entry comes, and that the Georgian waits for a native speaker
const LEXADD = { ru: ['Дополнительная статья', 'Источники'], en: ['Additional entry', 'Sources'], ka: ['დამატებითი სტატია', 'წყაროები'] };
// other forms of the headword (X.n, tools/head_variants.tsv): the search leads here from them
const LEXVAR = { ru: 'Варианты', en: 'Variants', ka: 'ვარიანტები' };
function lexExtra(X, hd) {
  const v = (X.n || {})[hd]; if (v) return `<p class="lexs lexvar"><span class="pth">${esc(LEXVAR[S.lang] || LEXVAR.en)}:</span> ${itl(v[S.lang === 'ru' ? 1 : S.lang === 'ka' ? 2 : 0])}</p>`;
  const x = (X.x || {})[hd]; if (!x) return '';
  const K = LEXADD[S.lang] || LEXADD.en, nt = x.note[S.lang === 'ru' ? 1 : S.lang === 'ka' ? 2 : 0];
  return `<p class="lexs"><span class="pth">${esc(K[0])}:</span> ${itl(nt)}</p><p class="lexs"><span class="pth">${esc(K[1])}:</span> ${itl(x.src)}</p>` +
    (S.lang === 'ka' && x.ka === 'ai' ? '<p class="lexs">ქართული ფორმულირება ხელოვნური ინტელექტისაა და მშობლიური ენის მცოდნის შემოწმებას საჭიროებს.</p>' : '');
}
function lexEntry(X, i) {
  const h = X.h[i], hd = h[0], X0 = LEXT[S.lang] || LEXT.en, lg = S.lang;
  const lem = (X.v || {})[hd] || hd, vv = lem !== hd ? 'm' : Object.values(X.v || {}).includes(hd) ? 'a' : '';   // διαλέγομαι: dictionaries, government and table stand under διαλέγω
  const pos = h[2] ? ((LEXPOS[lg] || {})[h[2]] || h[2]) : '';
  $('lent').innerHTML = `<article class="lexe">
    <h2 lang="grc">${esc(h[1] || hd)}</h2>
    <p class="lexm">${pos ? `<span class="lexpos">${esc(pos)}</span> · ` : ''}${esc(X0.times(h[6]))}</p>
    ${lexGloss(h) ? `<p class="lexg">${esc(lexGloss(h))}</p>` : ''}${lexKin(X, hd)}${lexExtra(X, hd)}<div id="lsen"></div>
    <div id="lchd"></div><div id="lwsm" class="lexs"></div><div id="lkrs" class="lexs"></div><div id="llsj"></div><div id="lnoun"></div><div id="lgov"></div><div id="lex"></div></article>`;
  if (h[2] === 'adjective' || h[2] === 'adverb' || /pronoun/.test(h[2] || '')) Promise.all([loadAdjPro(lem), loadDegs()]).then(([{ a, pron }, G]) => {
    const dg = !pron && (G.deg[lem] || G.adv[lem]); if (!a && !dg || h[2] === 'adverb' && !dg || !$('lnoun')) return;
    if (dg) degSet('lnoun', { a, form: null, pron, parse: null, lem, G });
    $('lnoun').innerHTML = `<section class="lexgov lexnoun"><h3>${esc(t().par)}</h3>${dg ? `<div class="dgbox">${degBoxHTML('lnoun')}</div>` : adjParHTML(a, null, pron, null, lem)}</section>`;
  });
  if (h[2] === 'noun') Promise.all([loadNouns(), loadDegs(), loadAdjs()]).then(([N, G, A]) => {
    const n = N[lem]; if (!n || !$('lnoun')) return; const dg = G.deg[lem] || G.adv[lem]; if (dg) degSet('lnoun', { a: A[lem], form: null, pron: false, parse: 'comparative: (comparative)', lem, G });
    $('lnoun').innerHTML = `<section class="lexgov lexnoun"><h3>${esc(t().par)}</h3><p class="lexm">${esc(declLabel(lem, n))}</p>${n[3] || n[1] === 'indecl' ? paradigmHTML(n, null) : ''}${dg ? `<div class="dgbox">${degBoxHTML('lnoun')}</div>` : ''}</section>`;
  });
  loadChd().then(C => { if (!C[lem] || !$('lchd')) return; $('lchd').innerHTML = `<p class="lexs"><span class="pth">${esc(CHDH[lg] || CHDH.ru)}:</span> ${esc(C[lem])}</p>`; });
  loadWsm().then(W => { if (!W[lem] || !$('lwsm')) return; wsmHTML(W[lem], $('lwsm')); });
  loadKrs().then(K => { if (!K[lem] || !$('lkrs')) return; wsmHTML(K[lem], $('lkrs'), KRSH, KRSN); });
  loadLsj().then(L => { if (!L[lem] || !$('llsj')) return; $('llsj').innerHTML = `<p class="lexs"><span class="pth">${esc(ux().lsj)}:</span> ${esc(L[lem])}</p>`; });
  loadGov().then(G => {
    const rows = voxGov(G[lem], vv); if (!rows || !$('lgov')) return;
    const k = lg === 'ru' ? 1 : lg === 'ka' ? 3 : 2, GX = GOVT[lg] || GOVT.en;
    $('lgov').innerHTML = `<section class="lexgov"><h3>${esc(GX.h)}</h3>` + rows.map(r =>
      `<div class="govr">${r[4] ? `<b lang="grc">${esc(r[4])}</b> ` : ''}<span class="gc ${govCls(r[0])}">${esc(govLabel(r[0], GX))}</span> ${itl(r[k] || r[2])}` +
      (r[5] ? `<div class="gove"><span lang="grc">${esc(r[5])}</span> — <a class="lexa" href="#${esc(r[7])}">${esc(r[6])}</a></div>` : '') + '</div>').join('') + '</section>';
  });
  loadVox().then(() => { const q = SNS.s[lem], el = $('lsen'); if (q && el) el.innerHTML = `<ol class="lsen">${Object.values(q).map(w => `<li>${esc(lg === 'ru' ? w[2] : lg === 'ka' ? w[3] : w[1])}</li>`).join('')}</ol>`; });
  if (h[2] !== 'verb' && h[2] !== 'adverb') return;
  if (h[2] === 'verb') loadVerb(lem).then(V0 => {
    const V = vv ? voxTable(V0, vv) : V0; if (!V || !$('lnoun')) return;
    VST.lvb = { V, lem, nm: vv ? hd : '', morph: hd, gl: lexGloss(h), form: null, ...vbSel(V, '') };
    $('lnoun').innerHTML = `<section class="lexgov lexnoun lexverb"><h3>${esc((VPL[S.lang] || VPL.en).h)}</h3><div id="lvb">${parBoxHTML('lvb')}</div></section>`;
  });
  loadLexEx().then(E => {
    const ex = E[hd]; if (!ex || !ex.length || !$('lex')) return;
    $('lex').innerHTML = `<section class="lexex"><h3>${esc(X0.ex)}</h3>` + ex.map(e =>
      `<p><span lang="grc">${esc(e[2])}<b>${esc(e[3])}</b>${esc(e[4])}</span> — <a class="lexa" href="#${esc(e[0])}">${esc(lexLab(e[1]))}</a></p>`).join('') + '</section>';
  });
}
$('app').addEventListener('click', e => {
  const a = e.target.closest('a.lexa'); if (!a) return;
  e.preventDefault();
  RET = { hash: location.hash, y: window.scrollY, label: (LEXT[S.lang] || LEXT.en).h };
  const m = a.textContent.trim().match(/(\d+[a-e])$/) || a.textContent.trim().match(/(\d+\.\d+)$/);
  LAND = { sid: m ? 's' + m[1] : null };
  backBtn();
  location.hash = a.getAttribute('href');
});

// ---------- routing ----------
function route() {
  if (location.hash === '#luo') return paradigm();
  if (location.hash === '#sources') return sources();
  const sx = location.hash.match(/^#syntax(?:\/([a-z_]+))?$/);
  if (sx) return syntax(sx[1] || '');
  const lx = location.hash.match(/^#lexicon(?:\/(.*))?$/);
  if (lx) { let q = ''; try { q = decodeURIComponent(lx[1] || ''); } catch (e) {} return lexicon(q); }
  // #text-book-page[-section] or #text-page[-section]: the section (number, or Stephanus letter) is scrolled to
  const m = location.hash.slice(1).match(/^([a-z]+)(?:-(\d+))?(?:-(\d+|[a-e]))?(?:-(\d+|[a-e]))?$/);
  const x = m && TEXTS.find(a => a.id === m[1]);
  if (!x) return library();
  if (x.books) { secJump = m[4] || null; reader(x.id, m[2] ? +m[2] : null, m[3] ? +m[3] : null); }
  else { secJump = m[3] || null; reader(x.id, null, m[2] ? +m[2] : null); }
}



// ---------- sources and licences (data/sources.json; the links to sources and licences stand on this page only) ----------
const SRCP = {
  en: { h: 'Sources and licences', back: '← Library', lic: 'Licence', src: 'Source', ed: 'Edition', ch: 'Changes made here', works: 'Used for', pd: 'public domain',
    p: ['The programs of this site (js, css, tools) are under the GNU GPL 3.0. That licence covers our own code only.', 'Every text, translation, dictionary and annotation below keeps its own licence. Material under CC BY-SA may be passed on, also as changed here, under the same licence, with the names given below.', 'Neither Perseus nor any other source named here has reviewed or approved this site.'],
    kind: { greek: 'Greek texts', treebank: 'Word analysis and syntax', translation: 'Translations', dictionary: 'Dictionaries', notes: 'Notes', textbook: 'Study books', font: 'Fonts', software: 'Programs', other: 'Other' } },
  ru: { h: 'Источники и лицензии', back: '← Библиотека', lic: 'Лицензия', src: 'Источник', ed: 'Издание', ch: 'Что изменено здесь', works: 'Где используется', pd: 'общественное достояние',
    p: ['Программы сайта (js, css, tools) распространяются под GNU GPL 3.0. Эта лицензия относится только к нашему коду.', 'Каждый текст, перевод, словарь и разбор ниже сохраняет собственную лицензию. Материалы под CC BY-SA, в том числе изменённые здесь, можно распространять под той же лицензией с указанием названных ниже имён.', 'Ни Perseus, ни другие названные здесь источники сайт не проверяли и не одобряли.'],
    kind: { greek: 'Греческие тексты', treebank: 'Разбор слов и синтаксис', translation: 'Переводы', dictionary: 'Словари', notes: 'Комментарии', textbook: 'Учебные книги', font: 'Шрифты', software: 'Программы', other: 'Прочее' } },
  ka: { h: 'წყაროები და ლიცენზიები', back: '← ბიბლიოთეკა', lic: 'ლიცენზია', src: 'წყარო', ed: 'გამოცემა', ch: 'რა შეიცვალა აქ', works: 'სად გამოიყენება', pd: 'საზოგადოებრივი საკუთრება',
    p: ['საიტის პროგრამები (js, css, tools) ვრცელდება GNU GPL 3.0 ლიცენზიით. ეს ლიცენზია მხოლოდ ჩვენს კოდს ეხება.', 'ქვემოთ ჩამოთვლილი ყოველი ტექსტი, თარგმანი, ლექსიკონი და ანალიზი საკუთარ ლიცენზიას ინარჩუნებს. CC BY-SA ლიცენზიის მასალა, მათ შორის აქ შეცვლილი, შეიძლება გავრცელდეს იმავე ლიცენზიით, ქვემოთ დასახელებული სახელების მითითებით.', 'არც Perseus-ს და არც აქ დასახელებულ სხვა წყაროს ეს საიტი არ შეუმოწმებია და არ მოუწონებია.'],
    kind: { greek: 'ბერძნული ტექსტები', treebank: 'სიტყვების ანალიზი და სინტაქსი', translation: 'თარგმანები', dictionary: 'ლექსიკონები', notes: 'კომენტარები', textbook: 'სასწავლო წიგნები', font: 'შრიფტები', software: 'პროგრამები', other: 'სხვა' } },
};
async function sources() {
  D = null; text = null; bmButton(); const X = SRCP[S.lang] || SRCP.en, L = v => v && typeof v === 'object' ? v[S.lang] || v.en : v || '';
  document.title = `${X.h} · Anagnosis`; $('app').innerHTML = `<p class="wrap empty">${esc(t().loading)}</p>`;
  let A; try { A = await (await fetch('data/sources.json?v=c1798577465')).json(); } catch (e) { $('app').innerHTML = `<p class="wrap empty">${esc(t().failed)}</p>`; return; }
  if (location.hash !== '#sources') return;
  const link = (u, x) => /^https:\/\//.test(u || '') ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(x)}</a>` : esc(x);
  const work = w => { const m = w.match(/^([a-z]+)(?:-\d+)?$/), x = m && TEXTS.find(y => y.id === m[1]); return x ? x.title[S.lang] : w; };
  const row = r => `<article class="srce"><h3>${esc(L(r.title))}</h3>${r.edition ? `<p><b>${esc(X.ed)}:</b> ${esc(L(r.edition))}</p>` : ''}
    <p><b>${esc(X.src)}:</b> ${(r.sources || []).map(q => link(q.url, L(q.name))).join('; ')}</p>
    <p><b>${esc(X.lic)}:</b> ${link(r.licence_url, L(r.licence) || X.pd)}</p>${L(r.changes) ? `<p><b>${esc(X.ch)}:</b> ${esc(L(r.changes))}</p>` : ''}${(r.works || []).length ? `<p><b>${esc(X.works)}:</b> ${esc([...new Set(r.works.map(work))].join(', '))}</p>` : ''}</article>`;
  $('app').innerHTML = `<div class="wrap srcp"><p><a href="#">${esc(X.back)}</a></p><h1>${esc(X.h)}</h1>${X.p.map(p => `<p>${esc(p)}</p>`).join('')}
    ${Object.keys(X.kind).map(k => { const Z = A.filter(r => r.kind === k); return Z.length ? `<section><h2>${esc(X.kind[k])}</h2>${Z.map(row).join('')}</section>` : ''; }).join('')}</div>`;
}

// ---------- conjugation of λύω (study material: one page, the layout of the classic paradigm sheet) ----------
const PART = {
  en: { h: 'Conjugation of λύω', card: 'The full paradigm of λύω: all tenses, moods, voices, infinitives and participles', back: '← Library',
    grp: { p: 'Present', f: 'Future', a: 'Aorist', x: 'Perfect', q: 'Future perfect' }, act: 'active', mid: 'middle', pas: 'passive', mp: 'middle-passive',
    rows: { pi: 'Primary indicative', si: 'Secondary indicative', sj: 'Subjunctive', op: 'Optative', im: 'Imperative', in: 'Infinitive', pt: 'Participle' },
    impf: 'imperfect', plpf: 'pluperfect', per: ['1 sg', '2 sg', '3 sg', '1 pl', '2 pl', '3 pl'], ipr: ['2 sg', '3 sg', '2 pl', '3 pl'], ptg: ['masc.', 'fem.', 'neut.'], sit: 'imperfect · aorist · pluperfect',
    note: 'The stem λυ- is red. Grey italic: periphrastic or rare forms. λύει/λύῃ: both 2nd sg. endings are Attic. The future and the aorist have no secondary indicative; the future has no subjunctive or imperative.',
    dec: 'Participles in full', cases: ['nom.', 'gen.', 'dat.', 'acc.'], sg: 'singular', pl: 'plural', gn: ['masculine', 'feminine', 'neuter'],
    decn: 'The vocative equals the nominative. Participles in -μενος decline like the adjective ἀγαθός (accent: λελυμένος keeps it on -μέν-).' },
  ru: { h: 'Спряжение глагола λύω', card: 'Полная парадигма λύω: все времена, наклонения, залоги, инфинитивы и причастия', back: '← Библиотека',
    grp: { p: 'Настоящее', f: 'Будущее', a: 'Аорист', x: 'Перфект', q: 'Будущее совершенное' }, act: 'действ.', mid: 'средний', pas: 'страд.', mp: 'средне-страд.',
    rows: { pi: 'Изъявительное (главные времена)', si: 'Изъявительное (исторические времена)', sj: 'Сослагательное', op: 'Желательное', im: 'Повелительное', in: 'Инфинитив', pt: 'Причастие' },
    impf: 'имперфект', plpf: 'плюсквамперфект', per: ['1 ед.', '2 ед.', '3 ед.', '1 мн.', '2 мн.', '3 мн.'], ipr: ['2 ед.', '3 ед.', '2 мн.', '3 мн.'], ptg: ['м. р.', 'ж. р.', 'ср. р.'], sit: 'имперфект · аорист · плюсквамперфект',
    note: 'Основа λυ- выделена красным. Серым курсивом — описательные или редкие формы. λύει/λύῃ: в аттическом встречаются оба окончания 2 л. ед. ч. У будущего и аориста нет второго ряда изъявительного (их «исторические» формы — это сам аорист), у будущего нет сослагательного и повелительного.',
    dec: 'Склонение причастий', cases: ['им.', 'род.', 'дат.', 'вин.'], sg: 'единственное', pl: 'множественное', gn: ['мужской', 'женский', 'средний'],
    decn: 'Звательный падеж совпадает с именительным. Причастия на -μενος склоняются как прилагательное ἀγαθός (у λελυμένος ударение всегда на -μέν-).' },
  ka: { h: 'λύω ზმნის უღლება', card: 'λύω-ს სრული პარადიგმა: ყველა დრო, კილო, გვარი, ინფინიტივი და მიმღეობა', back: '← ბიბლიოთეკა',
    grp: { p: 'აწმყო', f: 'მყოფადი', a: 'აორისტი', x: 'პერფექტი', q: 'მყოფადი სრული' }, act: 'მოქმ.', mid: 'საშუალი', pas: 'ვნებ.', mp: 'საშუალ-ვნებ.',
    rows: { pi: 'თხრობითი (მთავარი დროები)', si: 'თხრობითი (ისტორიული დროები)', sj: 'კავშირებითი', op: 'სურვილობითი', im: 'ბრძანებითი', in: 'ინფინიტივი', pt: 'მიმღეობა' },
    impf: 'იმპერფექტი', plpf: 'პლუსკვამპერფექტი', per: ['1 მხ.', '2 მხ.', '3 მხ.', '1 მრ.', '2 მრ.', '3 მრ.'], ipr: ['2 მხ.', '3 მხ.', '2 მრ.', '3 მრ.'], ptg: ['მამ.', 'მდედ.', 'საშ.'], sit: 'იმპერფექტი · აორისტი · პლუსკვამპერფექტი',
    note: 'ფუძე λυ- წითლადაა. ნაცრისფერი დახრილით — აღწერითი ან იშვიათი ფორმები. λύει/λύῃ: ატიკურში ორივე დაბოლოება გვხვდება.',
    dec: 'მიმღეობების ბრუნება', cases: ['სახ.', 'ნათ.', 'მიც.', 'ბრალ.'], sg: 'მხოლობითი', pl: 'მრავლობითი', gn: ['მამრობითი', 'მდედრობითი', 'საშუალი'],
    decn: 'წოდებითი ემთხვევა სახელობითს. -μενος-ზე დაბოლოებული მიმღეობები ბრუნდება როგორც ზედსართავი ἀγαθός.' } };
let PARD = null;
const parWord = w => w.replace(/(λ[υύῦ])(?!.*λ[υύῦ])/, '<b class="st">$1</b>');
const parStem = f => f.split(/(\s+|\/)/).map(w => parWord(esc(w))).join('');
const PAUX = /(^| )(ὦ|ᾖς?|ὦμεν|ἦτε|ὦσι\(ν\)|εἴη[ςν]?|εἶμεν|εἶτε|εἶεν|ἴσθι|ἔστω|ἔστε|ὄντων|ἔσομαι|ἔσει|ἔσται|ἐσόμεθα|ἔσεσθε|ἔσονται|ἔσεσθαι)$/;
const parForm = f => f.split(' / ').map(x => `<span${PAUX.test(x) ? ' class="rare"' : ''}>${parStem(x)}</span>`).join(' / ');
async function paradigm() {
  D = null; text = null; bmButton();
  const X = PART[S.lang] || PART.en;
  document.title = `${X.h} · Anagnosis`;
  if (!PARD) { try { PARD = await (await fetch('data/paradigm_luo.json?v=c1798577465')).json(); } catch (e) { $('app').innerHTML = '<div class="wrap"><p>…</p></div>'; return; } }
  const P = PARD.P;
  const G = [['p', ['pa', 'act'], ['pm', 'mp']], ['f', ['fa', 'act'], ['fm', 'mid'], ['fp', 'pas']], ['a', ['aa', 'act'], ['am', 'mid'], ['ap', 'pas']], ['x', ['xa', 'act'], ['xm', 'mp']], ['q', ['qa', 'act'], ['qm', 'mp']]];
  const cols = G.flatMap(g => g.slice(1).map(c => ({ g: g[0], k: c[0], v: c[1] })));
  const head1 = `<tr><th class="rl" rowspan="2"></th><th class="pp" rowspan="2"></th>${G.map(g => `<th class="g g-${g[0]}" colspan="${g.length - 1}">${esc(X.grp[g[0]])}</th>`).join('')}</tr>`;
  const head2 = `<tr>${cols.map(c => `<th class="v g-${c.g}">${esc(X[c.v])}</th>`).join('')}</tr>`;
  const DK = Object.fromEntries(PARD.DEC.map(([k, h, g]) => [k, g]));
  const body = ['pi', 'si', 'sj', 'op', 'im', 'in', 'pt'].map(r => {
    const sgpl = X.per[0].split(' ')[1] ? [X.per[0].split(' ')[1], X.per[3].split(' ')[1]] : ['sg', 'pl'];
    const per = r === 'im' ? X.ipr : r === 'in' ? [''] : r === 'pt' ? [0, 1].flatMap(n => X.cases.map(c => `${c} ${sgpl[n]}`)) : X.per, n = per.length;
    return per.map((pl, i) => `<tr class="r-${r}${i === 0 ? ' r0' : ''}">${i === 0 ? `<th class="rl" rowspan="${n}">${esc(X.rows[r])}${r === 'si' ? `<div class="sub">${esc(X.sit)}</div>` : r === 'pt' ? `<div class="sub">${esc(X.ptg.join(' · '))}</div>` : ''}</th>` : ''}<td class="pp">${esc(pl)}</td>${cols.map(c => {
      const v = r === 'pt' ? (DK[c.k] ? DK[c.k].map(col => col[i]).join(' · ') : null) : P[c.k][r];
      if (r === 'pt' && v) return `<td class="g-${c.g}">${parStem(v)}</td>`;
      if (!v) return i === 0 ? `<td class="e g-${c.g}" rowspan="${n}"></td>` : '';
      const f = Array.isArray(v) ? v[i] : v;
      return `<td class="g-${c.g}">${f ? parForm(f) : ''}</td>`; }).join('')}</tr>`).join(''); }).join('');
  $('app').innerHTML = `<div class="wrap par"><div class="title lext"><a href="#">${esc(X.back)}</a><h1>${esc(X.h)}</h1></div>
    <p class="parnote">${esc(X.note)}</p>
    <div class="pscroll"><table class="ptab"><thead>${head1}${head2}</thead><tbody>${body}</tbody></table></div>
    <p class="parnote">${esc(X.decn)}</p></div>`;
}

// ---------- syntax handouts ----------
const SYNT = {
  en: { h: 'Syntax handouts', note: 'Greek constructions with 20 real examples each, analysed and translated', try: 'Try to translate first, then open the analysis. Links lead to the passage on this site.', open: 'Analysis and translation', lit: 'Literally', ex: n => `${n} examples from classical authors`, list: 'Handouts' },
  ru: { h: 'Пособия по синтаксису', note: 'Греческие конструкции: по 20 реальных примеров с разбором и переводом', try: 'Сначала попробуйте перевести сами, потом откройте разбор. Ссылки ведут к месту в тексте на сайте.', open: 'Разбор и перевод', lit: 'Дословно', ex: n => `${n} примеров из классических авторов`, list: 'Пособия' },
  ka: { h: 'სინტაქსის სახელმძღვანელოები', note: 'ბერძნული კონსტრუქციები: თითოეულზე 20 რეალური მაგალითი ანალიზითა და თარგმანით', try: 'ჯერ თავად სცადეთ თარგმნა, შემდეგ გახსენით ანალიზი. ბმულები მიგიყვანთ საიტზე ტექსტის შესაბამის ადგილას.', open: 'ანალიზი და თარგმანი', lit: 'სიტყვასიტყვით', ex: n => `${n} მაგალითი კლასიკური ავტორებიდან`, list: 'სახელმძღვანელოები' } };
let SYNIDX = null;
const SYNTOP = {
  en: { h: 'Start here: the 10 most frequent constructions', note: 'Frequency counted in the Attic texts of the site (Xenophon, Plato’s Apology); inside every section below the handouts also go from the most to the least frequent (for some uses of the cases the count is an estimate).' },
  ru: { h: 'С чего начать: 10 самых частых оборотов', note: 'Частота подсчитана по аттическим текстам сайта (Ксенофонт, «Апология» Платона); в каждом разделе ниже пособия тоже идут от самых частых к самым редким (для части значений падежей — приблизительная оценка).' },
  ka: { h: 'საიდან დავიწყოთ: 10 ყველაზე ხშირი კონსტრუქცია', note: 'სიხშირე დათვლილია საიტის ატიკურ ტექსტებში (ქსენოფონტე, პლატონის „აპოლოგია“); ქვემოთ თითოეულ განყოფილებაშიც სახელმძღვანელოები ყველაზე ხშირიდან ყველაზე იშვიათისკენ მიდის (ბრუნვების ზოგი მნიშვნელობისთვის — მიახლოებითი შეფასებით).' } };
const SYNCAT = { en: { cases: 'Uses of the cases', inf: 'Infinitive', ptc: 'Participle', moods: 'Moods', clauses: 'Subordinate clauses', other: 'Indirect speech, negation, agreement', particles: 'Particles' },
  ru: { cases: 'Значения падежей', inf: 'Инфинитив', ptc: 'Причастие', moods: 'Наклонения', clauses: 'Придаточные предложения', other: 'Косвенная речь, отрицание, согласование', particles: 'Частицы' },
  ka: { cases: 'ბრუნვების მნიშვნელობები', inf: 'ინფინიტივი', ptc: 'მიმღეობა', moods: 'კილოები', clauses: 'დამოკიდებული წინადადებები', other: 'ირიბი თქმა, უარყოფა, შეთანხმება', particles: 'ნაწილაკები' } };
const L3 = o => o ? (o[S.lang] || o.en || '') : '';
const grMark = g => esc(g).replace(/\[/g, '<mark>').replace(/\]/g, '</mark>');
const ROLES = ['subj', 'pred', 'pnom', 'obj', 'iobj', 'attr', 'adv', 'isubj', 'ipred', 'conj', 'art', 'gov', 'comp', 'mod'];
const ROLE_L = { en: { subj: 'subject', pred: 'predicate (finite verb)', pnom: 'predicate noun / adjective', obj: 'direct object', iobj: 'indirect object', attr: 'attribute', adv: 'adverbial', isubj: 'subject of an infinitive / participle', ipred: 'infinitive / participle (verbal core)', conj: 'conjunction, preposition, particle', art: 'article', gov: 'governing word', comp: 'case form / complement', mod: 'particle' },
  ru: { subj: 'подлежащее', pred: 'сказуемое', pnom: 'именная часть сказуемого', obj: 'прямое дополнение', iobj: 'косвенное дополнение', attr: 'определение', adv: 'обстоятельство', isubj: 'подлежащее оборота (инф. / прич.)', ipred: 'инфинитив / причастие оборота', conj: 'союз, предлог, частица', art: 'артикль', gov: 'управляющее слово', comp: 'падежная форма / дополнение', mod: 'частица' },
  ka: { subj: 'ქვემდებარე', pred: 'შემასმენელი', pnom: 'შემასმენლის სახელადი ნაწილი', obj: 'პირდაპირი დამატება', iobj: 'ირიბი დამატება', attr: 'მსაზღვრელი', adv: 'გარემოება', isubj: 'ბრუნვის ქვემდებარე (ინფ. / მიმღ.)', ipred: 'ბრუნვის ინფინიტივი / მიმღეობა', conj: 'კავშირი, თანდებული, ნაწილაკი', art: 'არტიკლი', gov: 'მმართველი სიტყვა', comp: 'ბრუნვის ფორმა / დამატება', mod: 'ნაწილაკი' } };
const SYNQ = { en: 'Search: construction, Greek word or Latin term', ru: 'Поиск: конструкция, греческое слово или латинский термин', ka: 'ძებნა: კონსტრუქცია, ბერძნული სიტყვა ან ლათინური ტერმინი' };
const SYNQ0 = { en: 'Nothing found', ru: 'Ничего не найдено', ka: 'ვერაფერი მოიძებნა' };
const SYNALSO = { en: 'Also shows', ru: 'Также иллюстрирует', ka: 'ასევე გვიჩვენებს' };
const sxNorm = s => s.normalize('NFD').replace(/[\u0300-\u036f\u0342-\u0345]/g, '').toLowerCase().replace(/ς/g, 'σ');
const SYNSEE = { en: 'Related handouts', ru: 'Связанные пособия', ka: 'დაკავშირებული სახელმძღვანელოები' };
const SYNC = { en: 'Colour sentence members', ru: 'Цвета членов предложения', ka: 'წინადადების წევრების ფერები' };
const wNorm = w => w.normalize('NFC').toLowerCase().replace(/[^\p{L}\p{M}’']/gu, '').replace(/'/g, '’');
// colour the words of each analysed part inside the Greek sentence
function grRoles(g, parts, wi, rr) {
  const toks = g.match(/\[|\]|\s+|[^\s\[\]]+/g) || [];
  const role = new Array(toks.length).fill(null);
  let inMark = false; const inside = toks.map(t => { if (t === '[') inMark = true; else if (t === ']') inMark = false; return inMark; });
  if (!rr) for (const p of parts) {
    if (!ROLES.includes(p[2])) continue;
    for (const w of p[0].split(/\s+/)) {
      const n = wNorm(w); if (!n) continue;
      const cand = toks.map((t, i) => i).filter(i => !role[i] && !/^\s|^[\[\]]$/.test(toks[i]) && wNorm(toks[i]) === n);
      const i = cand.find(i => inside[i]) ?? cand[0];
      if (i !== undefined) role[i] = p[2];
    }
  }
  let k = 0;
  return toks.map((t, i) => {
    if (t === '[') return '<mark>'; if (t === ']') return '</mark>';
    if (/^\s/.test(t) || !wNorm(t)) return esc(t);
    const j = wi ? wi[k] : null; const rk = rr ? rr[k] : role[i]; k++;
    const cls = (j != null ? 'w' : '') + (rk && rk !== '-' ? ` r-${rk}` : '');
    return cls ? `<span class="${cls.trim()}"${j != null ? ` data-i="${j + 1}" tabindex="0"` : ''}>${esc(t)}</span>` : esc(t);
  }).join('');
}
async function syntax(id) {
  D = null; text = null; bmButton();
  const X = SYNT[S.lang] || SYNT.en;
  try { if (!SYNIDX) SYNIDX = await (await fetch('data/handouts/index.json?v=c1798577465')).json(); } catch (e) { $('app').innerHTML = `<div class="wrap"><p class="empty">${esc(t().failed)}</p></div>`; return; }
  if (!id) {
    document.title = `${X.h} · Anagnosis`;
    $('app').innerHTML = `<div class="wrap syn"><div class="title lext"><a href="#">${esc(t().back)}</a><h1>${esc(X.h)}</h1></div>
      <input type="search" id="synq" class="synq" placeholder="${esc((SYNQ[S.lang] || SYNQ.en))}" autocomplete="off">
      ${SYNIDX.some(h => h.top) ? `<section class="syncat"><h2 class="exh">${esc((SYNTOP[S.lang] || SYNTOP.en).h)}</h2><p class="synnote">${esc((SYNTOP[S.lang] || SYNTOP.en).note)}</p>
      <div class="shelf">${SYNIDX.filter(h => h.top).sort((a, b) => a.top - b.top).map(h => `<a class="book" href="#syntax/${h.id}" data-q="${esc(sxNorm([h.gr, h.title.en, h.title.ru, h.title.ka, h.kw || ''].join(' ')))}"><div class="gr">${esc(h.gr)}</div><div class="au">${esc(L3(h.title))}</div><div class="meta">${esc(X.ex(h.n))}</div><span class="tag">${esc(LEXT[S.lang].open)}</span></a>`).join('')}</div></section>` : ''}
      ${[...new Set(SYNIDX.map(h => h.cat || 'other'))].map(c => `<section class="syncat"><h2 class="exh">${esc((SYNCAT[S.lang] || SYNCAT.en)[c] || c)}</h2>
      <div class="shelf">${SYNIDX.filter(h => (h.cat || 'other') === c).map(h => `<a class="book" href="#syntax/${h.id}" data-q="${esc(sxNorm([h.gr, h.title.en, h.title.ru, h.title.ka, h.kw || ''].join(' ')))}"><div class="gr">${esc(h.gr)}</div><div class="au">${esc(L3(h.title))}</div><div class="meta">${esc(X.ex(h.n))}</div><span class="tag">${esc(LEXT[S.lang].open)}</span></a>`).join('')}</div></section>`).join('')}<p class="empty" id="synnone" hidden>${esc((SYNQ0[S.lang] || SYNQ0.en))}</p></div>`;
    $('synq').addEventListener('input', e => {
      const q = sxNorm(e.target.value.trim()).split(/\s+/).filter(Boolean);
      document.querySelectorAll('.syn .book').forEach(b => { b.hidden = !q.every(w => b.dataset.q.includes(w)); });
      document.querySelectorAll('.syncat').forEach(c => { c.hidden = !c.querySelector('.book:not([hidden])'); });
      $('synnone').hidden = !!document.querySelector('.syn .book:not([hidden])');
    });
    window.scrollTo(0, 0); return;
  }
  let H; try { H = (await Promise.all([fetch(`data/handouts/${id}.json?v=c1798577465`).then(r => r.json()), loadVox()]))[0]; } catch (e) { location.hash = '#syntax'; return; }
  document.title = `${L3(H.title)} · Anagnosis`;
  D = Object.assign({ tr: {}, C: [], I: [], pages: [] }, H.D || { W: [], L: [], P: [] });
  const RL = ROLE_L[S.lang] || ROLE_L.en;
  const used = new Set(H.examples.flatMap(e => e.r || e.parts.map(p => p[2])));
  const legend = `<p class="rleg"><label class="rtog"><input type="checkbox" id="rcol"${S.rcol === 0 ? '' : ' checked'}> ${esc(SYNC[S.lang] || SYNC.en)}</label>${ROLES.filter(r => used.has(r)).map(r => `<span class="r-${r}">${esc(RL[r])}</span>`).join('')}</p>`;
  const ex = H.examples.map(e => `<li class="ex"><div class="g" lang="grc">${grRoles(e.g, e.parts, e.w, e.r)}</div>
    <div class="ref">${e.anchor ? `<a href="#${e.anchor}">${esc(e.ref)}</a>` : esc(e.ref)} · <span class="rel">${esc(L3(e.rel))}</span></div>${(e.also || []).length ? `<div class="also">${esc(SYNALSO[S.lang] || SYNALSO.en)}: ${e.also.map(j => SYNIDX.find(h => h.id === j)).filter(Boolean).map(h => `<a class="hlink" href="#syntax/${h.id}">${esc(L3(h.title))}</a>`).join(', ')}</div>` : ''}
    <details><summary>${esc(X.open)}</summary><ul class="pp">${e.parts.map(([w, d, r]) => `<li><b lang="grc" class="${r ? 'r-' + r : ''}">${esc(w)}</b> — ${esc(L3(d))}</li>`).join('')}</ul>
    <p class="lit">${esc(X.lit)}: ${esc(L3(e.lit))}</p><p class="trn">${esc(L3(e.tr))}</p></details></li>`).join('');
  $('app').innerHTML = `<div class="wrap syn${S.rcol === 0 ? ' nocol' : ''}"><div class="title lext"><a href="#syntax">${esc(t().back.replace(/[^←]*$/, ' ' + X.list))}</a></div>
    <h1>${esc(L3(H.title))}</h1><p class="sub" lang="grc">${esc(H.gr)}</p>
    ${H.intro.map(b => `<section class="sbox"><h2>${esc(L3(b.h))}</h2>${L3(b.html)}</section>`).join('')}
    ${(H.see || []).length ? `<section class="sbox see"><h2>${esc(SYNSEE[S.lang] || SYNSEE.en)}</h2><ul>${H.see.map(j => SYNIDX.find(h => h.id === j)).filter(Boolean).map(h => `<li><a class="hlink" href="#syntax/${h.id}">${esc(L3(h.title))}</a> <span lang="grc" class="muted">${esc(h.gr)}</span></li>`).join('')}</ul></section>` : ''}
    <h2 class="exh">${esc(X.ex(H.examples.length))}</h2><p class="note">${esc(X.try)}</p>${legend}<ol class="exs">${ex}</ol></div>`;
  window.scrollTo(0, 0);
}

// ---------- events ----------
document.querySelector('.lang').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setLang(b.dataset.lang); });
$('app').addEventListener('click', e => {
  const tb = e.target.closest('[data-tab]');
  if (tb) { S.tab = tb.dataset.tab; save(); library(); return; }
  const fb = e.target.closest('#fsdn,#fsup');
  if (fb) {
    const nv = Math.round(Math.min(2, Math.max(0.7, S.fs + (fb.id === 'fsup' ? 0.1 : -0.1))) * 10) / 10;
    if (nv === S.fs) return;
    // keep the paragraph at the top of the screen in place
    const anchor = [...document.querySelectorAll('#text .sec')].find(el => el.getBoundingClientRect().bottom > 80);
    const top = anchor ? anchor.getBoundingClientRect().top : 0;
    S.fs = nv; save(); ornLater();
    $('text').style.setProperty('--fs', nv);
    document.documentElement.style.setProperty('--fs', nv);
    $('fsv').textContent = Math.round(nv * 100) + '%';
    if (anchor) window.scrollBy(0, anchor.getBoundingClientRect().top - top);
    return;
  }
  if (e.target.id === 'dictb') { const m = $('dicts'); m.hidden = !m.hidden; e.target.setAttribute('aria-expanded', !m.hidden); return; }
  if ($('dicts') && !$('dicts').hidden && !e.target.closest('.dictw')) { $('dicts').hidden = true; $('dictb').setAttribute('aria-expanded', 'false'); }
  if (e.target.id === 'fold') { S.fold = !S.fold; save(); const b = document.querySelector('.bar'); b.classList.toggle('folded', S.fold); e.target.textContent = S.fold ? '▸' : '▾'; e.target.setAttribute('aria-expanded', !S.fold); e.target.title = S.fold ? ux().unfold : ux().fold; return; }
  if (e.target.id === 'morn') { S.ornOff = !e.target.checked; save(); $('morm').disabled = S.ornOff; placeMargins(); return; }
  if (e.target.id === 'morm') { S.ornStill = !e.target.checked; save(); placeMargins(); return; }
  if (e.target.id === 'ruler') { S.ruler = e.target.checked; save(); rulerShow(); return; }
  if (e.target.id === 'mcol') { S.nocol = !e.target.checked; save(); $('text').classList.toggle('nocol', S.nocol); return; }
  if (e.target.id === 'gear') { const m = $('marks'); m.hidden = !m.hidden; e.target.setAttribute('aria-expanded', !m.hidden); return; }
  if ($('marks') && !$('marks').hidden && !e.target.closest('.gearw')) { $('marks').hidden = true; $('gear').setAttribute('aria-expanded', 'false'); }
  const bb = e.target.closest('.books button');
  if (bb) { location.hash = href(text, +bb.dataset.b); return; }
  const pb = e.target.closest('.pages button');
  if (pb) { location.hash = href(text, book, pb.dataset.p); return; }
  const kb = e.target.closest('.key button');
  if (kb) { const k = kb.dataset.t; S.on[k] = S.on[k] ? 0 : 1; save(); kb.setAttribute('aria-pressed', !!S.on[k]); renderText(); return; }
  if (e.target.id === 'sxb') { S.syn = !S.syn; save(); e.target.setAttribute('aria-pressed', S.syn); sxMark(); return; }
  if (e.target.id === 'rlb') { S.rl = !S.rl; save(); e.target.setAttribute('aria-pressed', S.rl); rlMark(); return; }
  if (e.target.id === 'vb') { S.vocab = !S.vocab; save(); e.target.setAttribute('aria-pressed', S.vocab); renderText(); return; }
  const w = e.target.closest('.w');
  if (w) show(+w.dataset.i);
  else if ($('card').classList.contains('on') && !e.target.closest('button,a,input,select,textarea,label,.cmp')
           && !(window.getSelection && String(window.getSelection()))) hide();
});
$('app').addEventListener('change', e => { if (e.target.dataset && e.target.dataset.dict) { S.dict[e.target.dataset.dict] = e.target.checked ? 1 : 0; save();
    const L = $('lem') && $('lem').dataset.l; if (L && $('card').classList.contains('on')) (e.target.dataset.dict === 'lsj' ? lsjInfo($('lem').dataset.lsj) : ({ chd: chdInfo, wsm: wsmInfo, krs: krsInfo })[e.target.dataset.dict](L)); return; }
  if (e.target.id === 'rcol') { S.rcol = e.target.checked ? 1 : 0; save(); e.target.closest('.syn').classList.toggle('nocol', !e.target.checked); return; }
  if (e.target.id === 'tr') { S.tr = e.target.value; save(); hide(); renderText(); }
  if (e.target.id === 'mgll') { S.gll = e.target.value; save(); const sel0 = document.querySelector('[data-i].sel'); if (sel0 && $('card').classList.contains('on')) show(+sel0.dataset.i, false); return; }
  if (e.target.id === 'mptc' || e.target.id === 'minf') { const k = e.target.id.slice(1); $('text').classList.remove(k + '-' + S[k]); S[k] = e.target.value; save(); $('text').classList.add(k + '-' + S[k]); } });
$('app').addEventListener('keydown', e => { if (e.key === 'Enter') { const w = e.target.closest('.w'); if (w) show(+w.dataset.i); } });
$('close').addEventListener('click', hide);
$('bm').addEventListener('click', bmToggle);
// the bookmark is fixed (it must stay usable while reading) but sits just right of the language switcher
// illuminated margins (js/margins.js, css/margins.css, img/margins): vines repeated alongside the reading column #text,
// scrolling with it, birds that flutter on hover; hidden by margins.js when a side margin is too narrow; ⚙ turns them or their motion off
let ORN = null;
function placeMargins() {
  const tx = document.body.classList.contains('reading') && $('text');
  if (ORN && ORN.el !== tx) { ORN.api.destroy(); ORN = null; }
  if (!tx || !window.mountAnagnosisMargins) return;
  if (!ORN) ORN = { el: tx, api: mountAnagnosisMargins(tx, { assetBase: new URL('img/margins/', document.baseURI).href, gap: 40, edge: 14, minTileHeight: 520, maxTileHeight: 820 }) };
  ORN.api.setDecorations(!S.ornOff); ORN.api.setMotion(!S.ornStill); ORN.api.refresh();
}
function ornLater() { requestAnimationFrame(placeMargins); }
function bmPlace() { const l = document.querySelector('.top .lang'); if (l) document.documentElement.style.setProperty('--bm-r', Math.max(0, document.documentElement.clientWidth - l.getBoundingClientRect().right - 30) + 'px'); }
addEventListener('resize', bmPlace);
$('app').addEventListener('click', e => { if (e.target.closest('.cont')) bmJump = true; });
$('cxt').addEventListener('click', () => {
  cxOn = !cxOn; const X = CXT[S.lang] || CXT.en;
  $('cxt').textContent = cxOn ? X.hide : X.show; cxMark(cxOn);
});
$('par').addEventListener('click', () => {
  parOpen = !parOpen;
  if (parOpen) $('pd').innerHTML = curNoun ? paradigmHTML() : curAdj ? curAdj.dg ? `<div class="dgbox">${degBoxHTML('pd')}</div>` : adjParHTML(curAdj.a, curAdj.form, curAdj.pron, curAdj.parse, curAdj.lem) : curVerb ? parBoxHTML('pd') : '';
  $('pd').hidden = !parOpen; $('par').textContent = parOpen ? t().unpar : parLabel();
  if (parOpen && curVerb) { const me = $('pd').querySelector('.cjt .me'); if (me) me.scrollIntoView({ block: 'center' }); }
});
$('same').addEventListener('click', e => {
  const l = +e.target.dataset.l, x = e.target.dataset.x || ''; sameLem = sameLem === l && sameVox === x ? null : l; sameVox = x;
  const id = sel ? +sel.dataset.i : null; renderText(); if (id) show(id, false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') hide();
  if (!D || /input|select/i.test(e.target.tagName)) return;
  const i = D.pages.findIndex(p => p[0] === page);
  if (e.key === 'ArrowRight' && i < D.pages.length - 1) location.hash = href(text, book, D.pages[i + 1][0]);
  if (e.key === 'ArrowLeft' && i > 0) location.hash = href(text, book, D.pages[i - 1][0]);
});
window.addEventListener('hashchange', () => { hide(); sameLem = null; route(); window.scrollTo({ top: 0 }); landing(); });

// ---------- commentary: Goodwin & White (1894) for Books I-IV, Boise (1860) for V-VII, data/notes/<text>-<book>.json = {"ch.sec": [[greek, note], ...]} ----------
const NOTES = {};
const NTL = { ru: ['Комментарий', ' (англ.)'], en: ['Notes', ''], ka: ['კომენტარი', ' (ინგლ.)'] };
const NSRC = b => +b >= 5 ? 'J. R. Boise, 1860' : 'Goodwin & White, 1894; G. = Goodwin, Greek Grammar, 1879';
function notesFill() {
  if (!text || text.id !== 'anabasis') return;
  const f = `data/notes/${text.id}-${book}.json?v=g2`;
  // translator's notes to the Russian translation (alternative readings): data/trnotes/<text>-<book>.json, shown in the Russian interface
  const ft = `data/trnotes/${text.id}-${book}.json?v=t2`;
  const getJ = u => (NOTES[u] = NOTES[u] || fetch(u).then(r => r.ok ? r.json() : {}).catch(() => ({})));
  Promise.all([getJ(f), S.lang === 'ru' ? getJ(ft) : Promise.resolve({})]).then(([N, TN]) => {
    const X = NTL[S.lang] || NTL.en;
    document.querySelectorAll('.nts').forEach(el => {
      const n = N[el.dataset.k] || [], tn = TN[el.dataset.k] || []; if ((!n.length && !tn.length) || el.dataset.done) return; el.dataset.done = 1;
      el.innerHTML = `<button class="ntb" aria-expanded="false">${esc(X[0])} · ${n.length + tn.length}</button><div class="ntl" hidden>` +
        (tn.length ? '<p class="nsrc">Примечания к переводу</p>' + tn.map(([g, t]) => `<p><b lang="grc">${esc(g)}</b> ${itl(t)}</p>`).join('') : '') +
        (n.length ? `<p class="nsrc">${esc(NSRC(book) + X[1])}</p>` + n.map(([g, t]) => `<p><b lang="grc">${esc(g)}</b> ${gref(itl(t))}</p>`).join('') : '') + '</div>';
      el.querySelector('.ntb').onclick = e => { e.stopPropagation(); const l = el.querySelector('.ntl'); l.hidden = !l.hidden; e.target.setAttribute('aria-expanded', !l.hidden); };
    });
  });
}

// ---------- Goodwin, Greek Grammar (revised ed., 1879; public domain): scanned pages data/goodwin/<pdf page>.webp,
// section map data/goodwin/map.json = {s: {"161": [page, y-fraction]}}; "G. 161" in the Goodwin & White notes opens the section ----------
let GMAP = null;
const loadGmap = () => GMAP || (GMAP = fetch('data/goodwin/map.json?v=g1').then(r => r.json()).catch(() => ({ s: {} })));
const gref = s => s.replace(/G\. (\d{1,3})((?:, (?:[IVX]+\.|N\.|Rem\.|\d+|[a-e]\b|and)(?: ?\d+\b| [a-e]\b)*)*)/g, (m, n) => `<a class="gref" href="#" data-g="${n}">${m}</a>`);
const GRT = { ru: 'Goodwin, «Greek Grammar» (1879)', en: 'Goodwin, Greek Grammar (1879)', ka: 'Goodwin, «Greek Grammar» (1879)' };
function gramOpen(n) {
  loadGmap().then(M => {
    const e = M.s[n]; if (!e) return;
    let v = $('gram'); if (!v) { v = document.createElement('div'); v.id = 'gram'; v.setAttribute('role', 'dialog'); document.body.appendChild(v); }
    let p = e[0];
    const draw = y => {
      v.innerHTML = `<div class="gh"><span>${esc(GRT[S.lang] || GRT.en)} · § ${n}</span><button class="gp" aria-label="prev">‹</button><button class="gn" aria-label="next">›</button><button class="gx" aria-label="close">✕</button></div>` +
        `<div class="gb"><img src="data/goodwin/${p}.webp" alt="p. ${p}">${p < 440 ? `<img src="data/goodwin/${p + 1}.webp" alt="">` : ''}</div>`;
      const b = v.querySelector('.gb'), im = b.querySelector('img');
      const go = () => { b.scrollTop = Math.max(0, im.offsetHeight * y - 8); };
      go(); if (!im.complete) im.onload = go;
      v.querySelector('.gp').onclick = () => { if (p > 1) { p--; draw(0); } };
      v.querySelector('.gn').onclick = () => { if (p < 440) { p++; draw(0); } };
      v.querySelector('.gx').onclick = () => v.remove();
    };
    draw(e[1]);
  });
}
document.addEventListener('click', e => { const a = e.target.closest('.gref'); if (!a) return; e.preventDefault(); e.stopPropagation(); gramOpen(a.dataset.g); }, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && $('gram')) $('gram').remove(); });

// ---------- jump to a government example and back ----------
let RET = null, LAND = null;
const BACKL = { ru: 'Назад', en: 'Back', ka: 'უკან' };
function landing() {
  if (!LAND) return;
  const L0 = LAND, t0 = Date.now();
  (function tryIt() {
    if (LAND !== L0) return;
    const el = L0.sid ? document.getElementById(L0.sid) : null;
    if (el || (L0.y != null && $('text'))) {
      if (el) { el.scrollIntoView({ block: 'center' }); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 2000); }
      else window.scrollTo({ top: L0.y });
      LAND = null; return;
    }
    if (Date.now() - t0 < 6000) setTimeout(tryIt, 80);
  })();
}
function backBtn() {
  let b = $('back');
  if (!RET) { if (b) b.remove(); return; }
  if (!b) { b = document.createElement('div'); b.id = 'back'; document.body.appendChild(b); }
  b.innerHTML = `<button class="bk">← ${esc(BACKL[S.lang] || BACKL.en)}: ${esc(RET.label)}</button><button class="bx" aria-label="close">✕</button>`;
  b.querySelector('.bk').onclick = () => { const r = RET; RET = null; backBtn(); LAND = { y: r.y }; if (location.hash === r.hash) landing(); else location.hash = r.hash; };
  b.querySelector('.bx').onclick = () => { RET = null; backBtn(); };
}
$('card').addEventListener('click', e => {
  const a = e.target.closest('.gove a'); if (!a) return;
  e.preventDefault();
  RET = { hash: location.hash, y: window.scrollY, label: document.title.split(' · ')[0] };
  const m = a.textContent.trim().match(/(\d+[a-e])$/) || a.textContent.trim().match(/(\d+\.\d+)$/);
  LAND = { sid: m ? 's' + m[1] : null };
  backBtn();
  const h = a.getAttribute('href');
  if (location.hash === h) { hide(); landing(); } else location.hash = h;
});
// opening the site with no address goes straight to the bookmark
// only once per tab: a refresh of the library page stays on the library
let firstVisit = true;
try { firstVisit = !sessionStorage.getItem('anagnosis-open'); sessionStorage.setItem('anagnosis-open', '1'); } catch (e) {}
if (firstVisit && !location.hash.slice(1) && bmList().length) {
  const [x, m] = bmList()[0];
  bmJump = true; history.replaceState(null, '', href(x, m.book, m.page));
}
setLang(S.lang);
}
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) navigator.serviceWorker.register('sw.js').catch(() => {});
