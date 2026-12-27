#!/bin/sh
# Rebuild the people: sh tools/run_people.sh [name ...]
cd "$(dirname "$0")/.." && BLENDER_USER_RESOURCES=$HOME/.cache/jaipur-blender exec blender -b --python-exit-code 1 --python tools/prep_people.py -- "$@"
