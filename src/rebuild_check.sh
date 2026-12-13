#!/bin/bash
# Smoke-test a standalone source tree. Only writes to tmp and stdout.
set -eo pipefail
source "$(dirname "$0")/../env.sh"
mkdir -p tmp
testdir="$(mktemp -d "$ROOT/tmp/portable.XXXXXX")"
printf 'Standalone copy %s\n' "$testdir"
export ORIGINAL="$ROOT"
"$PY" - "$testdir" <<'PY'
from pathlib import Path
import sys,shutil
dest=Path(sys.argv[1])
for name in ['assets','src','game','licenses','blender','tools']:
 shutil.copytree(name,dest/name,ignore=shutil.ignore_patterns('.godot','__pycache__','*.tpz','macos.zip','Godot.app','*.blend1'))
shutil.copy2('env.sh',dest/'env.sh')
shutil.copy2('LICENSE',dest/'LICENSE')
PY
cd "$testdir"
export PYTHONPATH="${PYTHONPATH#*:}"
source env.sh
echo 'Step 1 / Asset hashes without parent project'
"$PY" -B src/ledger.py --check
echo 'Step 2 / Regenerate lettering, sound, model and import'
bash src/build.sh art
bash src/build.sh model
for data in game/models/hall.gltf game/models/hall.bin game/hall_data.json game/upper.json; do cmp "$data" "$ORIGINAL/$data"; echo "$data identical"; done
echo 'Step 3 / Generate an independent release'
bash src/build.sh pack
echo 'Step 4 / Replay input checks in this copy'
dist/Huangchao.app/Contents/MacOS/Huangchao --minimized --audio-driver Dummy --resolution 640x360 -- check "$ROOT/qa/test" >qa/test.log 2>&1
grep -q 'CHECK_END 2 true' qa/test.log
tail -2 qa/test.log
echo PORTABLE_REBUILD_OK
