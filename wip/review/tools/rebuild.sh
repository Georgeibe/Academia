#!/bin/bash
# merge card fixes, build handouts from wip/handouts_src, align tokens, run tests, dump cards
set -e
R=/home/claude/georgeibe/academia
cd $R
python3 -I /tmp/ho/merge_fixes.py
rm -rf /tmp/ho/out && cp -r wip/handouts_src /tmp/ho/out
python3 tools/handouts_build.py /tmp/ho/out > /tmp/ho/build.log 2>&1
python3 tools/handouts_tokens.py > /tmp/ho/tok.log 2>&1
python3 tools/test_handouts.py > /tmp/ho/test.log 2>&1 || true
tail -3 /tmp/ho/test.log
grep -i "parse not on site\|miss" /tmp/ho/tok.log | head || true
python3 -I /tmp/ho/cards.py $R/data/handouts $R/wip/review
