#!/bin/bash
# lane.sh NAME GB command… : one test after the other, and only when there is memory for it. What it says goes to $BT/NAME.log ("began", "ended"). Start it with nohup … & and look into the log: a whole chapter takes ten minutes and more.
# GB: 3 for a small chapter, 5 for a phone page of Boston, 8 for all of Boston. Two software-drawn games at once can lose the picture ("the graphics card dropped out"): that is the test machine, not the game
# FIRST=1: before everybody else who is waiting (whoever repairs things while others look)
BT="${BT:-/tmp/betamax}"; mkdir -p "$BT"; export BT; N=$1; G=$2; shift 2
( [ -n "$FIRST" ] && touch "$BT/lane.first"; while :; do if [ -z "$FIRST" ] && [ -e "$BT/lane.first" ]; then sleep 2; continue; fi; flock -w 3 9 && break; done; [ -n "$FIRST" ] && rm -f "$BT/lane.first"; while [ "$(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo)" -lt "$G" ]; do sleep 4; done; echo "began $(date +%T)"; timeout "${MAX:-1700}" "$@"; echo "ended $(date +%T)" ) 9>"$BT/lane.lock" > "$BT/$N.log" 2>&1
