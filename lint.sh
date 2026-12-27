#!/bin/sh
# quick check that every script compiles
cd "$(dirname "$(readlink -f "$0")")"; timeout 40 godot --headless --path . --quit-after 2 -- lint 2>&1 | grep -E 'Parse Error|Compile Error|reload' | sort -u
