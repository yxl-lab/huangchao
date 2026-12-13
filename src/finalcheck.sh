#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
APP=dist/Huangchao.app/Contents/MacOS/Huangchao
date
bash src/build.sh pack
shasum -a 256 dist/Huangchao.app/Contents/Resources/Huangchao.pck > qa/release.sha256
"$APP" --minimized --resolution 704x396 --audio-driver Dummy -- check "$ROOT/qa/Final" >qa/actions.log 2>&1
grep -q 'CHECK_END 2 true' qa/actions.log
"$APP" --minimized --resolution 704x396 --audio-driver Dummy -- shots "$ROOT/qa/Final" all >qa/Final.log 2>&1
grep -c '^SHOT ' qa/Final.log
if grep -En 'ERROR|legal false' qa/{inputs,Final,actions}.log; then exit 1; fi
date
bash src/probe.sh endurance 602
bash src/probe.sh smooth 91 fast
"$PY" src/diagnostics.py
date
bash src/capture.sh >qa/encode.log 2>&1
date
