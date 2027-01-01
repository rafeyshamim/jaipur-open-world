#!/bin/sh
# shot.sh name lat lon height yaw(0=north,90=east) pitch hour ...   (pictures for checking go to $SHOT)
export SHOT="${SHOT:-/tmp}" TUNE="${TUNE:-}"; cd "$(dirname "$(readlink -f "$0")")" && exec tools/quiet.sh 60 --windowed --resolution 1280x720 -- shot "$@"
