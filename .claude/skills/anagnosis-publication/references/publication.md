# PUBLISH
Only when the owner says so in the conversation. `tools/publish.sh [--with NEW_FILE]… "message"` (a new file git does not know stops it, unless named):
1. version bump, commit, fetch, rebase — everything that changes the published files comes first; the SHA to be published is fixed;
2. `tools/check.sh` — all regression tests (list: DEVELOPMENT.md → "Tests"). It writes a report; the gate takes only that as proof that every required test
   ran and passed on this very state. Required: `required_checks` of `registry.json` and every file `tools/**/test_*.py` that exists;
   then `stages.py rehash`: the large sources are read again whole (Lemming, 7.9 GB: about a minute);
3. `python3 tools/stages.py gate --checks REPORT --commit SHA` — managed texts: every required stage PASS and current; legacy texts: every change since the baseline reviewed; every text on the site registered;
4. HEAD, index and files must be unchanged; the remote is asked again (no answer = stop); if it moved, steps 1–3 run again; then exactly the checked SHA is pushed.
`stages.py gate` alone looks at the stages only and says that the tests are not proved.
If it stops, the commit stays local and nothing was pushed.
If the gate blocks: `python3 tools/stages.py status WORK`, do the stage. Do not edit the journal, do not move a text to `legacy`, do not delete a test.
Legacy texts (on the site before 2026-12-21): unchanged ones are not blocked and have no stage credit. A changed one needs, for the stages covering what changed: automatic → `run`; reviewed → `exec` (lists the changed sections), `decide`, `record`. `python3 tools/stages.py status WORK` shows which. A legacy text becomes managed after an AUDIT in which every stage is PASS.
Report after publishing: what changed, what was excluded, what is still marked unverified; AI review is called AI review.
