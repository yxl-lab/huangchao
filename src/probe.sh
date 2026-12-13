#!/bin/bash
set -e
source "$(dirname "$0")/../env.sh"
tag="${1:-run}"
secs="${2:-602}"
shift "$(( $#>1 ? 2 : $# ))"
mkdir -p qa tmp
if [ ! -x tmp/thermal ] && command -v swiftc >/dev/null; then swiftc src/thermal.swift -o tmp/thermal || echo "温度状态采样不可用"; fi
APP="$ROOT/dist/Huangchao.app/Contents/MacOS/Huangchao"
echo "run $tag $secs"; date
/usr/bin/time -l /usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network-outbound (remote ip "*:*"))' "$APP" --minimized --audio-driver Dummy --resolution 704x396 --position 12,38 -- bench "$ROOT/qa/$tag" "$secs" "$@" >"qa/$tag.log" 2>&1 &
parent=$!
sleep 1
child="$(pgrep -P "$parent" |head -1)"
if [ -n "$child" ]; then
 if [ -e tmp/thermal ]; then tmp/thermal "$child" > "qa/${tag}_thermal.csv" & fi
 echo "unix_s,rss_KiB,cpu_pct" > "qa/${tag}_rss.csv"
 while kill -0 "$child" 2>/dev/null; do
  ps -p "$child" -o rss=,%cpu= | awk -v d="$(date +%s)" 'NF==2{print d","$1","$2}' >> "qa/${tag}_rss.csv"
  sleep 4
 done
fi
wait "$parent"
cp "$HOME/Library/Application Support/Godot/app_userdata/Huangchao/logs/godot.log" "qa/${tag}_engine.log"
date
