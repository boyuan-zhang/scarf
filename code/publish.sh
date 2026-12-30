#!/bin/zsh
# build, test in both browser engines, commit, push, and wait until the site shows the new page.  code/publish.sh "what changed"
set -e
cd "${0:A:h}/.."
python3 -I code/build.py
O=$(mktemp -d)
python3 -m http.server 8471 --bind 127.0.0.1 --directory "$PWD" > /dev/null 2>&1 & W=$!; trap "kill $W 2>/dev/null" EXIT; sleep .6; U=http://127.0.0.1:8471/
node code/stitches.mjs | tail -1; node code/test.mjs $U > $O/chrome.txt & T=$!
swiftc -O code/apple.swift -o $O/apple 2>/dev/null; $O/apple $U $O/a 390 664 light > $O/apple.txt
wait $T || true
echo "Chrome: $(grep -c '^ok' $O/chrome.txt) ok, $(grep -vc '^ok' $O/chrome.txt || true) not ok"; grep -v '^ok' $O/chrome.txt || true
echo "Safari engine: $(ls $O/a-*.png | wc -l | tr -d ' ') screens drawn, overlaps: $(grep -c OVERLAP $O/apple.txt || true)"
if grep -qv '^ok' $O/chrome.txt || grep -q OVERLAP $O/apple.txt; then echo "stopped, nothing published"; exit 1; fi
git pull -q --rebase --autostash
git add -A; git commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" || echo "nothing new to commit"
git push -q
for i in {1..50}; do curl -s "https://boyuan-zhang.github.io/scarf/" -H 'Cache-Control: no-cache' | cmp -s - index.html && echo "live" && exit 0; sleep 3; done
echo "pushed, but the site still shows the old page"
