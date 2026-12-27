#!/bin/sh
# starts the game; the first time it fetches the city and prepares the models
cd "$(dirname "$(readlink -f "$0")")" || exit 1
command -v godot >/dev/null || { echo "Godot 4.8 is needed: https://godotengine.org/download"; exit 1; }
[ -f city/net.bin ] || ./get_city.sh || exit 1
[ -f .godot/ready ] || { echo "Preparing models, only the first time ..."; godot --headless --path . --import >/dev/null 2>&1 && touch .godot/ready; }
exec godot --path . "$@"
