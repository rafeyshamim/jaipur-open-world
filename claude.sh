#!/bin/sh
# The bridge between the game and Claude Code (local files only, no network).
#   ./claude.sh wait          sleeps until the player says something new, prints it (uses no tokens while waiting)
#   ./claude.sh do "goto Hawa Mahal" "say Aa gaya!"     orders for the character:
#        say TEXT | goto PLACE | drive PLACE | come | follow | wait | roam | time HOUR
cd "$(dirname "$(readlink -f "$0")")/talk" 2>/dev/null || { echo "start the game once first"; exit 1; }
case "$1" in
  wait) touch in.txt awake; trap 'rm -f awake' EXIT; n=$(cat .seen 2>/dev/null || wc -l < in.txt); [ "$n" -gt "$(wc -l < in.txt)" ] && n=0
        while [ "$(wc -l < in.txt)" -le "$n" ]; do sleep 0.7; done; tail -n +$((n + 1)) in.txt; wc -l < in.txt > .seen ;;
  do) shift; for l in "$@"; do printf '%s\n' "$l"; done >> out.txt ;;
  *) sed -n 2,6p ../claude.sh ;;
esac
