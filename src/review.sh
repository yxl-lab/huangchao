#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
"$BL" -b 'blender/皇朝录像厅.blend' -t 2 --python-exit-code 1 -P src/validate_blend.py > qa/readback.log 2>&1
tail -7 qa/readback.log
bash src/angles.sh >tmp/angles.log 2>&1
tail -5 tmp/angles.log
bash src/rebuild_check.sh >qa/rebuild.log 2>&1
tail -6 qa/rebuild.log
