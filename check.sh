#!/bin/sh
# plays the game by itself and checks it: ./check.sh [base|drive|friend|taxi|places|views|speed]
cd "$(dirname "$(readlink -f "$0")")" && W="--windowed --resolution 960x540"; [ "$1" = speed ] && W=--fullscreen; tools/quiet.sh "${LIMIT:-75}" $W -- check "$@" 2>&1 | grep -E '^(PASS|FAIL|RESULT|ready|size)|SCRIPT ERROR|SHADER ERROR|^size|at: .*\.gd'
