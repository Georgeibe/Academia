#!/bin/bash
# Publish. Everything that changes the published files (version bump, commit, synchronising with the remote) happens
# FIRST; the regression tests and the stage gate then run on exactly the commit that is pushed. If the remote moves
# or a file changes while the checks run, they run again. Nothing unchecked is ever pushed.
# usage: tools/publish.sh "commit message"
cd "$(dirname "$0")/.." || exit 1
[ -n "$1" ] || { echo 'usage: tools/publish.sh "message"'; exit 1; }
branch=$(git rev-parse --abbrev-ref HEAD); remote=$(git config "branch.$branch.remote" || echo origin)
old=$(grep -o 'app.js?v=[^"]*' index.html | head -1 | cut -d= -f2)
new="c$(date +%s)"
[ -n "$old" ] && grep -rl "$old" index.html js/*.js | xargs sed -i "s/$old/$new/g"
# the stylesheet too: a new rule with an old ?v= stays invisible on devices that cached the old file
sed -i -E "s/(css\/style\.css\?v=)[^\"]*/\1s$(date +%s)/" index.html
git add -A && git commit -qm "$1" || { echo "Not published: nothing to commit."; exit 1; }
for try in 1 2 3; do
  git pull -q --rebase=merges "$remote" "$branch" || { echo "Not published: could not rebase on $remote/$branch (the commit stays local)."; exit 1; }
  # nothing in the texts already published changed unless tools/stages/changes.tsv says so (FETCH_HEAD = the published state)
  git fetch -q "$remote" "$branch" && python3 tools/semdiff.py FETCH_HEAD --strict | tail -45 && [ "${PIPESTATUS[0]}" = 0 ] || { echo "Not published: a published text changed in a way nobody declared (tools/semdiff.py). The commit stays local."; exit 1; }
  # everything still belongs to the same word, and every single change was allowed for that word, field and value (token_changes.tsv)
  python3 tools/key_check.py FETCH_HEAD | tail -60 && [ "${PIPESTATUS[0]}" = 0 ] || { echo "Not published: a word was lost or changed in a way nobody allowed (tools/key_check.py). The commit stays local."; exit 1; }
  tools/check.sh || { echo "Not published: a check failed, or could not run and so proves nothing: see above (the commit stays local, nothing was pushed)."; exit 1; }
  python3 tools/stages.py gate || { echo "Not published: see .claude/skills/anagnosis-publication/SKILL.md (tools/stages.py status). The commit stays local, nothing was pushed."; exit 1; }
  if [ -n "$(git status --porcelain)" ]; then echo "Not published: files changed while the checks ran (what was checked is not what is committed):"; git status --short | head; exit 1; fi
  checked=$(git rev-parse HEAD)
  git fetch -q "$remote" "$branch"
  if [ "$(git merge-base HEAD FETCH_HEAD)" != "$(git rev-parse FETCH_HEAD)" ]; then echo "The remote moved while the checks ran: synchronising and checking again ($try)."; continue; fi
  # push exactly the commit that was checked
  if git push -q "$remote" "$checked:refs/heads/$branch"; then git log --oneline -1 "$checked"; exit 0; fi
  echo "Push refused: synchronising and checking again ($try)."
done
echo "Not published after 3 attempts."; exit 1
