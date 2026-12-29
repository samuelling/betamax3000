#!/bin/bash
# builds the game for testing (dist/, with its test hooks) and looks for the mistakes that have happened: nothing but "built … KB" and "suspicious comments: 0" means clean
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; BT="${BT:-/tmp/betamax}"; mkdir -p "$BT"; export BT
cd "$R"; node build.mjs --dev 2>&1 | tail -n 1; python3 tools/ship/comments.py | tail -n 5
# names that do not exist, things declared twice, syntax: eslint lives outside the project, and is fetched the first time
L="$BT/eslint"; [ -d "$L/node_modules/eslint" ] || { mkdir -p "$L"; (cd "$L"; echo '{"name":"lint","private":true,"type":"module"}' > package.json; npm i --silent eslint@9 globals@17 > /dev/null 2>&1); }
rm -rf "$L/src"; cp -r src "$L/src"; cp tools/ship/eslint.config.mjs "$L/"; (cd "$L"; npx eslint src 2>&1 | grep -v "^$" | grep -v "__V__\|__H__\|util.js\|problem"); true
