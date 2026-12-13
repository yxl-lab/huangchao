#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
mkdir -p tmp
"$GD" --headless --path game --import > tmp/import_A.log 2>&1
if grep -l 'mipmaps/generate=false' game/models/*.import > tmp/change; then
 while read -r f; do sed -i '' 's|mipmaps/generate=false|mipmaps/generate=true|;s|detect_3d/compress_to=1|detect_3d/compress_to=0|' "$f"; done < tmp/change
 "$GD" --headless --path game --import > tmp/import_B.log 2>&1
fi
