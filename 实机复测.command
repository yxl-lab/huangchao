#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p qa tmp
tag="local_$(date +%Y%m%d_%H%M%S)"
echo '使用发行版进行约 10 分钟高画质和约 90 秒流畅档测试。原始验收记录会保留。'
bash src/probe.sh "${tag}_high" 602
bash src/probe.sh "${tag}_fast" 90 fast
for suffix in high fast; do "$PY" src/diagnostics.py "${tag}_$suffix"; done
echo "$ROOT/qa/$tag"
