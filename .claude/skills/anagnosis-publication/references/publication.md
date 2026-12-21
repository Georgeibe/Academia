# PUBLISH
Only when the owner says so in the conversation. `tools/publish.sh "message"`:
1. `tools/check.sh` — all regression tests (list: DEVELOPMENT.md → "Tests"; the gate also checks that none was removed from check.sh);
2. `python3 tools/stages.py gate` — every managed text: all required stages PASS and describing the data as they are now; every text on the site registered;
3. version bump, commit, `git pull --rebase`, push.
If the gate blocks: `python3 tools/stages.py status WORK`, do the stage. Do not edit the journal, do not move a text to `legacy`, do not delete a test.
Legacy texts (on the site before 2026-12-21) are not blocked and have no stage credit; changes to them go through check.sh as before. A legacy text becomes managed after an AUDIT in which every stage is PASS.
Report after publishing: what changed, what was excluded, what is still marked unverified; AI review is called AI review.
