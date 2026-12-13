#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
APP="$ROOT/dist/Huangchao.app/Contents/MacOS/Huangchao"
date
shasum -a 256 dist/Huangchao.app/Contents/Resources/Huangchao.pck > qa/release.sha256
"$APP" --minimized --resolution 704x396 --audio-driver Dummy -- check "$ROOT/qa/Final" >qa/actions.log 2>&1
grep -E 'CHECK_END|ACTION|RESET|ERROR' qa/actions.log
grep -q 'CHECK_END 2 true' qa/actions.log
"$APP" --minimized --resolution 704x396 --audio-driver Dummy -- shots "$ROOT/qa/Final" all >qa/Final.log 2>&1
tail -15 qa/Final.log
if grep -Eq 'ERROR:|legal false' qa/Final.log qa/actions.log; then exit 1; fi
bash src/probe.sh endurance 602
tail -22 qa/endurance.log
bash src/probe.sh smooth 91 fast
bash src/capture.sh >qa/encode.log 2>&1
tail -8 qa/encode.log
"$PY" src/trace.py
date
