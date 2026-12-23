# Full check of a work: the coordinator's regulation

For "Проведи полную проверку следующего произведения по регламенту Anagnosis" and every task with more than one package. The owner names the work or says "next"; everything else is decided here.

**One coordinator.** The main AI of the session. It alone gives out work, decides, writes to the repository, commits, pushes. Agents read and answer into files under /tmp; they never publish, merge or
write to the repository, and what they report is not the owner's word.

## Order
1. **Look** (SKILL.md, "No repeated work"): `git fetch`, `git branch -r`, `TODO.md`, `completed.tsv`, `stages.py status`, `tr_read.py coverage`. A branch with unfinished work on the same text is continued, not begun again.
2. **Choose.** "Next" = the first work in the queue of `TODO.md` that is not finished; the owner's sentence is his word to begin it. Finished = every stage of its profile PASS over the whole text (`--full`, not `delta`), or
   what is left waits only for the owner or is BLOCKED. A stage that is only STALE through corrections is brought up to date on the way and is no reason to choose the work. Say in one line which work, what is proved, what is left.
3. **Working branch** in its own worktree (superpowers:using-git-worktrees), never on `main`. A branch of unpublished checks (`git branch -r --no-merged origin/main`, `git worktree list`) is continued also for the next work, until the
   owner has published it; otherwise a new one from the published `main`.
4. **Stages A01–A12** by SKILL.md, in order; what is proved for the present state is taken over. A missing source = BLOCKED, named in the report; the other stages go on.
5. **Translations** (A05, sense): skill `anagnosis-translation-review`. Every translation of the work.
6. **Independent check**: every correction of content, and the sample of what was found right.
7. `tools/check.sh`, `stages.py gate`, `semdiff.py origin/main --strict`: all without a skip. An unexpected error is not gone round: superpowers:systematic-debugging, a test that fails first, then the repair.
8. **Report and stop.** Publication only on the owner's word for this very state (`references/publication.md`).

## Packages and agents
- Independent packages go to agents by themselves, without asking the owner: up to fifteen at once while there is independent work (owner, December 23, 2026), heavy programs one per core. No two agents on the same sheet, except when a second reading is meant.
- A brief holds: the one task, the files to read, the output file and its form, what must not be done, "No repeated work" if the agent looks for anything itself. No history of the conversation, no expected result.
- What an agent delivers is taken over by a program that refuses an incomplete answer; look at a few lines yourself before relying on it. Keep the raw answers in the repository (`cards_answers/`): on December 23, 2026 the reading of the Anabasis could be proved again only because they had survived in /tmp.
- A pipeline of programs stops at the first one that fails: a later one run on half-written data makes hundreds of false differences. Nobody reads or writes `data/` while it runs.
- Size: translations 80-100 sections; cards, lemmas, suspects (A06, A08, A12) 100-150 rows with their sentences, one book or part of a work to an agent, answer = the lines of `stages.py decide --file` (id, verdict, reference, note).
  A class of like rows is decided by one agent, and the second reader gets every row of it that changes something, and 5 % of the rest.
- A very large work (Anabasis A06: about 2,900 rows): one book as a pilot, its result and price reported, then the rest without asking.
- **After each package**: record, commit, push the working branch. The journal in the repository is the memory. A new session continues from `tr_read.py coverage` and `stages.py status`, not from the chat.

## Waiting (owner, December 23, 2026)
- Never a fixed `sleep` of minutes. A program in the background: `tools/wait_for.sh pid PID` or `log FILE REGEX` (looks every 15 s inside one command and returns at once), or the notice of the harness that it ended. The timeout of a command is the longest wait, not the wait.
- Before waiting: is there independent work? Prepare the next sheets, take over answers, judge findings, write the report. Wait only when everything left depends on the running program.
- Two waits for the same mark are never sent in one go: the second would run after the first has already found it.
- **Slots**: a queue file with all packages lies ready; a reader gets 150-300 KB of sheets (two to four sheets of one work and language), so that the number of notices stays small; heavy programs are not started beside a full check on two cores.
- A final message of a reader is three lines; the findings stand in the answer file, which a program checks.
- December 23, 2026, from the visible part of the record: at least 30 minutes were lost by three waits of 590 s sent after the program had ended; the rest of the fixed waits hid programs that were really running (55 stages: about 14 min; check.sh: about 11 min).

## Form of sheets and answers (so that a program, not the coordinator, takes them over)
- Cards: `card_read.py pack / take`; translations: `tr_read.py pack / take`, second reader `tr_review.py`; everything else (doubtful words, classes, second readings): a sheet whose items begin `### ID text section`,
  the answer `id<TAB>verdict<TAB>value<TAB>reason`, last line `END<TAB>number`; `python3 tools/packets.py check SHEET ANSWER [--key KEY]` refuses a broken, incomplete, contradictory or mechanical answer and counts planted errors,
  `packets.py compare SHEET A B --out F` makes the sheet for the third reader. A few planted errors belong in every sheet of right-or-wrong questions: they cost nothing and say what the reading is worth.
- **Queue**: the next packages lie ready before the running ones end; a slot that becomes free gets the next one at once. Order: what the running task waits for, then second readers, then new sheets from `TODO.md`.
- **Checked by another agent before the coordinator reads it**: every proposed correction (second reader, versions in random order, without the reason; he may refuse both and give his own words), every inventory or report whose claims lead to a decision.
- **Batches**: results are entered together, then the pipeline and the stages run once. Cards, translations and collation change different parts of the data: three branches side by side, joined by `python3 tools/join_data.py` during the merge.
- **Stages side by side**: works may run in parallel (`xargs -P`, one process per core), the stages of one work in order. Two A06 may run side by side: the Lemming cache is locked and joined. A test of the whole corpus runs once for all works
  while no file changes (`stages.py run` says so in its log). Join the branches first, run the stages after: a stage run on a branch is run again after the join.

## Kinds of check, never one for another
| kind | recorded as | says |
|---|---|---|
| program | receipt, `programs` in `checks.tsv` | only what the program compares |
| read by an AI | `main-ai`, `agent` | an AI has read this state |
| sample of what was found right, read by a fresh AI among planted errors | line in `checks.tsv` (`agents-sample`), numbers in the report | how much the first reading missed |
| read a second time by another AI that did not know the first verdict | second line or note "second reader" | independent, still AI |
| read by a person | only that person's own line in `human_signoff.tsv` | human |

A sum in a report names the kind: "read by agents: 59 of 59; second reader: 7 corrections and 15 of the others; by a person: 0".

## Skills
Superpowers, when installed: dispatching-parallel-agents and subagent-driven-development (packages), using-git-worktrees, test-driven-development (tools), systematic-debugging, requesting-code-review (changes of tools),
verification-before-completion (before every "done"). Not installed: this page is enough. The owner's rules stand above them.
A new skill only if (1) extending an existing one is not enough and (2) a trial with and without it on the same control tasks shows a gain (form: `tools/stages/trial_2026-12-22_translation_review.md`).
