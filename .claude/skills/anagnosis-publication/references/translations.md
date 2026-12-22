# A05 — translations and speakers
Procedure: DEVELOPMENT.md, Plato paragraphs under "Folders" (extract_plato_tr.py, add_tr.py, speaker_check.py, tr_check.py).
- Historical translations (Fowler, Lamb, Karpov, Solovyov…): the words are never changed. Only the cut between sections moves, always logged in `tools/tr_section_moves.tsv`; approximate cuts made with AI are marked as approximate there.
- `python3 tools/stages.py exec WORK A05` (after A02: it uses Burnet's speaker labels written there). Items = every section and translation whose speaker sequence differs from Burnet's. The speakers of the dialogue must be in the `ABBR` table of `tools/speaker_check.py` (names as the translations print them), otherwise every section is reported. Real shifts are repaired with `speaker_check.py --shift` / `--fixbounds` and logged.
- `python3 tools/tr_check.py`: no missing section, no key outside the Greek, text sequence unchanged. After a deliberate, logged change (`tools/tr_typos.tsv`, a new translation): `tr_check.py --update` and commit the fingerprint with the change.
- Import rubbish (markup, CSS, footnote numbers) is removed in the extractor, not by hand in the data.
- The site's own experimental translations (ru2, ka) are checked against the Greek separately, in parts with a shared glossary (`tools/plato_tr_notes/`), and labelled experimental.
- A narrated dialogue without speaker names (Parmenides) gives `speaker_check.py` nothing to compare: "0 differences" is no proof that the cuts are right. Run `python3 tools/tr_align.py WORK` (old Russian against ru2, word by word), read every proposed cut, apply and log. Perseus may have put the narrator's name (`Ceph.`) into the English text: it is markup, not the translator's words.
- **No speaker labels at all (profile `prose`):** `stages.py exec WORK A05` runs `tools/tr_anchor.py` (names, negation, length per section). It lists suspects
  and misses four misplaced cuts in ten and every wrong verb, so the stage also requires that each translation was **read whole beside the Greek**: one line
  per data file and language in `tools/stages/checks.tsv` (`anabasis-1|translation ru|main-full|…`, `agents-full` or `human`). First compare `tr` in the
  data with its source file (`tools/rus_*.json`, `kat_*.json`, `eng_*.json`): a difference that no log explains is an error of the data.
