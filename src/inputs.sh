#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
"$GD" --path "$ROOT/game" --script "$ROOT/src/inputs.gd" --headless --audio-driver Dummy --max-fps 60 --quit-after 360 >qa/inputs.log 2>&1
grep -E '^(FAIL|PASS|INPUTS_END|SCRIPT ERROR)' qa/inputs.log
grep -q 'INPUTS_END failed=false' qa/inputs.log
