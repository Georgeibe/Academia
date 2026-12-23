#!/bin/bash
# Publish. Everything that changes the published files (version bump, commit, synchronising with the remote) happens
# FIRST; then the commit to be published is fixed by its SHA, the comparison with the published state, the regression tests and the
# stage gate run on it, and exactly this SHA is pushed. If the remote moved while the checks ran, all is done again. If HEAD, the index
# or a file changed meanwhile, or the remote cannot be asked, it stops. Nothing unchecked is ever pushed.
# usage: tools/publish.sh [--all] [--with FILE]… "commit message"      every file that differs from HEAD is listed and must be named with --with;
#                     --all names all the changed files git knows. A new file must be named with --with (or added with git add). Any other stops it
cd "$(dirname "$0")/.." || exit 1
new_files=(); others=(); all=
while [ "$1" = --with ] || [ "$1" = --all ]; do
  if [ "$1" = --all ]; then all=1; shift; else [ -n "$2" ] && [ ! -d "$2" ] || { echo "Not published: --with needs the name of one file, not ${2:-nothing}"; exit 1; }; new_files+=("$2"); others+=(":(exclude,literal)$2"); shift 2 || exit 1; fi
done
[ -n "$1" ] && [ $# = 1 ] || { echo 'usage: tools/publish.sh [--all] [--with FILE]… "message"'; exit 1; }
stop() { echo "Not published: $1"; exit 1; }
branch=$(git symbolic-ref -q --short HEAD) || stop "no branch is checked out."
remote=$(git config "branch.$branch.remote" || echo origin); published=refs/anagnosis/published
foreign=$(git ls-files --others --exclude-standard -- . "${others[@]}") || stop "git ls-files failed."
[ -z "$foreign" ] || stop "new files nobody named (--with FILE, or remove them):
$(echo "$foreign" | head -20)"
changed=$(git -c core.quotepath=off diff --name-only --no-renames HEAD -- . "${others[@]}") || stop "git diff failed."
[ -z "$changed" ] || echo "changed files not named with --with:
$changed"
[ -z "$changed" ] || [ -n "$all" ] || stop "name each of them (--with FILE), or give --all if all of them belong to this publication."
for f in "${new_files[@]}"; do git add -- ":(literal)$f" || stop "$f cannot be added."; done
old=$(grep -o 'app.js?v=[^"]*' index.html | head -1 | cut -d= -f2)
new="c$(date +%s)"
[ -n "$old" ] && grep -rl "$old" index.html js/*.js | xargs sed -i "s/$old/$new/g"
# the stylesheet too: a new rule with an old ?v= stays invisible on devices that cached the old file
sed -i -E "s/(css\/style\.css\?v=)[^\"]*/\1s$(date +%s)/" index.html
git add -u && git commit -qm "$1" || stop "nothing to commit."
ANAGNOSIS_CHECK_REPORT=$(mktemp) || exit 1; export ANAGNOSIS_CHECK_REPORT; trap 'rm -f "$ANAGNOSIS_CHECK_REPORT"' EXIT
# the published state, into a ref of our own: FETCH_HEAD may be an old one, or be overwritten by another git command
fetch() { git fetch -q --no-tags "$remote" "+refs/heads/$branch:$published" && base=$(git rev-parse --verify -q "$published^{commit}") || stop "$remote/$branch could not be fetched, so nobody knows what is published (the commit stays local)."; }
# HEAD, index and files are still the commit that is checked
still() {
  [ "$(git rev-parse HEAD)" = "$checked" ] && [ "$(git symbolic-ref -q --short HEAD)" = "$branch" ] || stop "HEAD moved while the checks ran ($1): ${checked:0:10} was checked, HEAD is $(git rev-parse --short=10 HEAD). Nothing was pushed."
  local s; s=$(git status --porcelain) || stop "git status failed ($1)."
  [ -z "$s" ] || stop "files changed while the checks ran ($1): what was checked is not what is committed:
$(echo "$s" | head)"
}
fetch
for try in 1 2 3; do
  git rebase -q --rebase-merges "$base" || { git rebase --abort 2> /dev/null; stop "could not rebase on $remote/$branch (the commit stays local)."; }
  checked=$(git rev-parse --verify HEAD) || exit 1; still "before the checks"
  # nothing in the texts already published changed unless tools/stages/changes.tsv says so ($base = the published state)
  python3 tools/semdiff.py "$base" --strict | tail -45 && [ "${PIPESTATUS[0]}" = 0 ] || { echo "Not published: a published text changed in a way nobody declared (tools/semdiff.py). The commit stays local."; exit 1; }
  # everything still belongs to the same word, and every single change was allowed for that word, field and value (token_changes.tsv)
  python3 tools/key_check.py "$base" | tail -60 && [ "${PIPESTATUS[0]}" = 0 ] || { echo "Not published: a word was lost or changed in a way nobody allowed (tools/key_check.py). The commit stays local."; exit 1; }
  tools/check.sh || { echo "Not published: a check failed, or could not run and so proves nothing: see above (the commit stays local, nothing was pushed)."; exit 1; }
  still "after the tests"
  python3 tools/stages.py rehash || { echo "Not published: a source is not the one the recorded checks were made with: see above. The commit stays local, nothing was pushed."; exit 1; }
  python3 tools/stages.py gate --checks "$ANAGNOSIS_CHECK_REPORT" --commit "$checked" || { echo "Not published: see .claude/skills/anagnosis-publication/SKILL.md (tools/stages.py status). The commit stays local, nothing was pushed."; exit 1; }
  fetch
  git merge-base --is-ancestor "$base" "$checked" || { echo "The remote moved while the checks ran: synchronising and checking again ($try)."; still "before synchronising"; continue; }
  still "before the push"
  # push exactly the commit that was checked
  if git push -q "$remote" "$checked:refs/heads/$branch"; then git log --oneline -1 "$checked"; exit 0; fi
  echo "Push refused: synchronising and checking again ($try)."; fetch
done
echo "Not published after 3 attempts."; exit 1
