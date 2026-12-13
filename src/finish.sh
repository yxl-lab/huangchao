#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
shasum -a 256 -c qa/release.sha256
"$PY" src/trace.py
"$PY" -B src/ledger.py --check >qa/ledger.log
bash src/inputs.sh
bash src/rebuild_check.sh >qa/rebuild.log 2>&1 &
job=$!
if node src/check_pages.cjs >qa/pagecheck.log 2>&1; then cat qa/pagecheck.log; else tail -20 qa/pagecheck.log; wait "$job"; exit 1; fi
wait "$job"
tail -5 qa/rebuild.log
grep -q 'PORTABLE_REBUILD_OK' qa/rebuild.log
