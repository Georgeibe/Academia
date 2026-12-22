# Anagnosis (anagnosis.uk)

Use the skill `anagnosis-publication` (`.claude/skills/anagnosis-publication/SKILL.md`) for: importing a new work,
preparing a text for publication, correcting word cards (morphology, lemmas), substantial changes to translations,
auditing a work, and every publication. Start with `python3 tools/stages.py status`.

**The session you are in is the coordinator.** For «Проведи полную проверку следующего произведения по регламенту Anagnosis», and for every task with several packages, read
`.claude/skills/anagnosis-publication/references/coordination.md` first and follow it: it fixes the order, the choice of the next work, the agents, the independent check, the saving of results. Do not ask the owner for what it decides.

| task | skill |
|---|---|
| stages, cards, import, audit, publication | `anagnosis-publication` |
| reading a translation beside the Greek, giving packages of it to agents | `anagnosis-translation-review` |
| judging a difference in the Greek of a prose text, a scan of Marchant | `anagnosis-prose-collation` |

If a skill is not listed in the session (the repository was cloned later), read its SKILL.md as a file.

**Nothing is done twice.** Before each task: the existing tools, the journals and earlier decisions, finished and active branches, the versions of data and
programs, the work of other agents. The rule, with what justifies a second reading: section "No repeated work" of that skill. Work agreed but not started: TODO.md.

Publish only on the owner's explicit request, and only with `tools/publish.sh` (tests + stage gate). `git pull --rebase` before pushing.
Rules of the project: DEVELOPMENT.md, EDITORIAL.md, DATA_SOURCES.md. A check by an AI is recorded as AI, never as a person.
