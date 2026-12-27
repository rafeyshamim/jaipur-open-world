#!/bin/sh
# Full rebuild: models, import, animations. Then (optional) the contact sheet.
set -e
cd "$(dirname "$0")/.."
sh tools/run_people.sh
godot --headless --path . --import
godot --headless --path . -s tools/bake_people.gd
if [ -n "$1" ]; then
	d=$(mktemp -d)
	godot --headless --path . -s tools/check_people.gd -- "$d"
	BLENDER_USER_RESOURCES=$HOME/.cache/jaipur-blender blender -b --python-exit-code 1 --python tools/render_check.py -- "$d" "$1"
	rm -r "$d"
fi
