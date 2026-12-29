#!/bin/bash
# offline.sh file.mjs [args…] : runs a small program that uses the game's own modules, without a browser (for maps, distances, joints, plans). The file lies in tools/bench/offline/ and writes its imports as 'game/…'
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; BT="${BT:-/tmp/betamax}"; mkdir -p "$BT"; F=$1; shift; cd "$R"
npx esbuild "tools/bench/offline/$F" --bundle --platform=node --format=esm --outfile="$BT/offline_$F" --log-level=error '--define:__DEV__=true' "--alias:game=$R/src" --loader:.html=text --loader:.css=text || exit 1; node "$BT/offline_$F" "$@"
