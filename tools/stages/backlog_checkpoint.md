# Контрольная точка, 29 декабря 2026
Ветка philology-backlog-1, рабочая папка /tmp/phil18, HEAD f59286fe (начало), задание владельца 01:18.
Готово: листы /tmp/v15/b1/{s1,s2,l1..l6}.tsv, задания TASK_*.md, программа /tmp/v15/mkb1.py, alts.json (id L1..L440, src = исходный ответ редактора).
Запущено 01:35: s1.r1 s1.r2 s2.r1 s2.r2 l1 l2 l3 (ответы /tmp/v15/b1/ans/). Дальше: l4 l5 l6; вторые читатели только для спорных ALT.
Готово ~01:50: s1, s2 решены (программа /tmp/v15/apply1.py уже применена к tools/*, реестр tools/stages/syntax_backlog_2026-12-29.tsv), конвейер pipe18.sh после них. ALT: первые читатели l1–l6 готовы, вторые m1–m4 запущены 01:52 (ans/m*.r2.tsv, порядок flip2.json), 24 условных — conv_keep.json (/tmp/v15/mk2.py).
01:35: ALT решены полностью (440): /tmp/v15/apply2.py применена, реестр tools/stages/alternatives_2026-12-29.tsv; словарь: tools/lexicon_extra.tsv, lexicon_words.tsv, test_lexicon.py. Идёт конвейер (pipe2.log). Дальше: проверка согласования (артикли, метки), коммит, чтение изменённых разделов (card_read), provenance, таблицы, стадии, полная проверка 76, gate, отчёт.
02:28: коммит bb96ff82 (данные трёх этапов). Контрольное чтение 340 разделов: листы /tmp/v15/r1/*.txt, ответы r1/ans, три читателя запущены. Потом: card_read take (id K1..K3-2912), исправления, конвейер, provenance → adj/noun/pron_evidence → degree_tables → handouts_tokens → decl3 → стадии → коммит → chk.sh 76 → gate.
02:55: ответы K1–K3 приняты (кроме cyropaedia-2.01, отказ → tools/stages/refused_answers_2026-12-29), исправления fix5.py и fix6.py внесены, конвейер прошёл; остались 70 разделов: листы /tmp/v15/r2, читатель K4-2912.
04:50: осталась запись решений A06 (237 отличий программ прочитаны читателем, tools/stages/morph_read_2026-12-29.tsv; массовая запись решений и принятие версии morpheus для 6 работ не разрешены автоматическим режимом: спросить владельца; программа /tmp/v15/acc.py). Листы r4 (36 разделов) читает K4. Дальше: take r4 (id K5-2912), provenance, evidence, A09, A11, коммит, chk.sh 76, gate, push, отчёт.

## Второе задание, 29 декабря 2026, 09:03 (ветка та же, начало 8ab82c3a)
Готово к 10:50: CGCG в трёх частях открыта (refbooks); 237 решений A06 записаны (аудит: a06_audit_2026-12-29.tsv); Morpheus принят для шести работ; 215 меток инфинитивов (infinitive_marks_2026-12-29.tsv); контрольные чтения N1–N6, N7 идёт (/tmp/v18/r4); 332 отличия по шести работам прочитаны (/tmp/v18/m1/ans).
Ждёт владельца: принять базу Lemming f6e8355b6363 для crito, protagoras, gorgias, psymposium, statesman, memorabilia (файл равен опубликованному автором, CRC32 58ba8c3d). После этого: pin lemming_db, exec A06, решения из прочитанных причин.
Дальше: take r4, evidence, decl, стадии, коммит, chk.sh 78, gate, push, отчёт.
