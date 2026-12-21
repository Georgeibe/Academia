# PUBLISH
Only when the owner says so in the conversation. `tools/publish.sh "message"`:
1. version bump, commit, `git pull --rebase` — everything that changes the published files comes first;
2. `tools/check.sh` — all regression tests (list: DEVELOPMENT.md → "Tests"; the gate also checks that none was removed from check.sh);
3. `python3 tools/stages.py gate` — managed texts: every required stage PASS and current; legacy texts: every change since the baseline reviewed; every text on the site registered;
4. the working tree must be unchanged by the checks; if the remote moved meanwhile, steps 1–3 run again; then exactly the checked commit is pushed.
If it stops, the commit stays local and nothing was pushed.
If the gate blocks: `python3 tools/stages.py status WORK`, do the stage. Do not edit the journal, do not move a text to `legacy`, do not delete a test.
Legacy texts (on the site before 2026-12-21): unchanged ones are not blocked and have no stage credit. A changed one needs, for the stages covering what changed: automatic → `run`; reviewed → `exec` (lists the changed sections), `decide`, `record`. `python3 tools/stages.py status WORK` shows which. A legacy text becomes managed after an AUDIT in which every stage is PASS.
Report after publishing: what changed, what was excluded, what is still marked unverified; AI review is called AI review.
