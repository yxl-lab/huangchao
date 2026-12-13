#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
mkdir -p tmp qa game/models game/audio assets/signs dist blender
case "${1:-pack}" in
 art) for f in prints vshop_art loft_art used cinema_sound; do "$PY" "src/$f.py"; done ;;
 model) "$PY" src/hall.py; bash src/import.sh ;;
 pack) bash src/package.sh ;;
 blender) "$BL" -b -t 3 --python-exit-code 1 -P src/scene.py -- "${@:2}" ;;
 all) bash src/build.sh art; bash src/build.sh model; bash src/build.sh pack; bash src/build.sh blender hall reverse loft ;;
esac
