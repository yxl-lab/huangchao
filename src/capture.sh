#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
if ! command -v "$FF" >/dev/null; then FF=$("$PY" -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'); export FF; fi
mkdir -p tmp/motion
if [ -f tmp/motion/walk.csv ]; then mv tmp/motion "tmp/take_$(date +%s)"; mkdir tmp/motion; fi
dist/Huangchao.app/Contents/MacOS/Huangchao --minimized --audio-driver Dummy --resolution 640x360 -- capture "$ROOT/tmp/motion/walk" 86 >qa/capture.log 2>&1
"$PY" src/capture.py
