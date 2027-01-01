#!/bin/bash
# starts godot for tests on workspace 10: no sound, no focus, the screen in use does not change.  quiet.sh SECONDS godot-arguments...
# prints godot's output when it is finished
command -v hyprctl >/dev/null || { L=$1; shift; cd "$(dirname "$(readlink -f "$0")")/.." && exec timeout "$L" godot --path . --audio-driver Dummy "$@"; }   # other desktops: a normal window
D="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"; T=$(mktemp -d); LIM=$1; shift
{ echo '#!/bin/bash'; printf 'export Q=%q SHOT=%q TUNE=%q; cd %q\n' "${Q:-}" "${SHOT:-/tmp}" "${TUNE:-}" "$D"; printf 'timeout %q godot --path . --audio-driver Dummy --disable-vsync' "$LIM"; printf ' %q' "$@"; printf ' > %q 2>&1; touch %q\n' "$T/log" "$T/end"; } > "$T/run"
chmod +x "$T/run"; hyprctl dispatch "hl.dsp.exec_cmd('$T/run', { workspace = '10 silent', no_initial_focus = true })" > "$T/h"
grep -q ok "$T/h" || { cat "$T/h"; exit 1; }
n=0; while [ ! -e "$T/end" ] && [ $n -lt $((LIM * 5 + 25)) ]; do sleep .2; n=$((n + 1)); done; cat "$T/log"
