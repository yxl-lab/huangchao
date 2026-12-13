#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
"$GD" --path game --minimized --audio-driver Dummy --resolution 640x360 -- "$1" "$ROOT/qa/$2" "${@:3}" >"qa/$2.log" 2>&1
tail -13 "qa/$2.log"
