#!/bin/bash
# Publish: run the regression tests, bump the app.js version (cache busting), commit, rebase on origin, push.
# usage: tools/publish.sh "commit message"
cd "$(dirname "$0")/.." || exit 1
[ -n "$1" ] || { echo 'usage: tools/publish.sh "message"'; exit 1; }
tools/check.sh || { echo "Not published: fix the failures above first."; exit 1; }
old=$(grep -o 'app.js?v=[^"]*' index.html | head -1 | cut -d= -f2)
new="c$(date +%s)"
grep -rl "$old" index.html js/*.js | xargs sed -i "s/$old/$new/g"
git add -A && git commit -qm "$1" && git pull -q --rebase && git push -q && git log --oneline -1
