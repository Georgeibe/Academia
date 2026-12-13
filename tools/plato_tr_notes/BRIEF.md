# Experimental translations of Plato for the site «Ἀνάγνωσις» (word-by-word Greek reader)

Input files in /tmp/plato/tr/:
- <text>_grc.json — the Greek text, one entry per Stephanus section ("2a", "2b", … ). THIS is what you translate.
- <text>_en.json — H. N. Fowler's English translation (CC BY-SA), same keys: only for checking your understanding and for who speaks; do not translate from it.
- <text>_ru_old.json — old Russian translation (Karpov 1863 or Solovyov), same keys where present: do not copy or paraphrase it.

Rules
1. Translate from the Greek, section by section, EXACTLY the Greek of that key — a sentence that runs over a section boundary is split at the same point as the Greek (the reader shows the translation next to that section). Never move text between sections, never merge or skip keys. Output has exactly the same keys as <text>_grc.json.
2. Faithful, close but natural modern literary language; the reader is a learner who compares the translation with the Greek word by word, so keep the structure of the Greek where the language allows, no additions, no omissions, no commentary. Keep particles' force where it matters (μέν … δέ, γε, δή, ἄρα, οὖν), oaths (νὴ Δία "клянусь Зевсом" / "ზევსს ვფიცავ").
3. Dialogue: mark each change of speaker with the speaker's short name and a colon at the start of his words, e.g. Russian "Евтифрон: … Сократ: …", Georgian "ევთიფრონი: … სოკრატე: …". In the Phaedo frame (Echecrates/Phaedo) and in Phaedo's narration inside it, follow the Greek (narration needs no names; direct speech in narration is set in quotation marks « »). Use Fowler only to see who speaks.
4. Proper names: Russian in the traditional forms (Сократ, Евтифрон, Мелет, Критон, Федон, Эхекрат, Кебет, Симмий, Ксантиппа, Аполлодор, Асклепий, Аид, Делос, Тартар, Ахеронт, Пирифлегетон, Коцит, Стикс, Флиунт); Georgian in the forms used in Georgian classical scholarship (სოკრატე, ევთიფრონი, მელეტოსი, კრიტონი, ფედონი, ექეკრატე, კებეტი, სიმია, ქსანთიპე, ასკლეპიოსი, ჰადესი).
5. Georgian: literary modern Georgian, the same closeness to the Greek; Georgian script only (no Latin/Cyrillic letters).
6. Where the Greek is doubtful or a reading is uncertain, translate the text as printed and list the place in your notes file — do not guess silently.
7. Work in chunks (e.g. 10–15 sections at a time) and write the JSON file progressively so nothing is lost; at the end check with python3 that the file loads, has exactly the keys of <text>_grc.json, that no value is empty, and (Georgian) that no Latin/Cyrillic letters occur, (Russian) no Latin letters.
8. Work only in /tmp/plato/tr/. Do not touch /home/claude/academia.

Output: /tmp/plato/tr/out_<text>_<lang>[_part].json ({key: translation}) and /tmp/plato/tr/notes_<text>_<lang>[_part].md (doubtful places, names, decisions). Final report: ≤150 words.
