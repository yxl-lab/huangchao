#!/bin/bash
# bash src/angles.sh [十进制种子]。需已导入的 Godot 4.5.1 工程。
set -eo pipefail
source "$(dirname "$0")/../env.sh"
seed="${1:-19971018}"
if ! [[ "$seed" =~ ^-?[0-9]+$ ]]; then
    echo '请用整数作为随机种子。' >&2
    exit 2
fi
out="$ROOT/qa/angles"
mkdir -p "$out"
"$GD" --path "$ROOT/game" --script "$ROOT/src/angles.gd" \
    --minimized --resolution 704x396 --audio-driver Dummy \
    -- "$out" "$seed" 2>&1 | tee "$out/run.log"
if grep -Eq 'SCRIPT ERROR|ANGLES_FAIL|^ERROR:' "$out/run.log" ||
   ! grep -q '^ANGLES_END count=8 ' "$out/run.log"; then
    echo "抽查未通过，请检查 $out/run.log" >&2
    exit 1
fi
for stem in 01_hall_chairs 02_hall_shelves 03_stairs_up 04_stairs_down \
            05_foyer_counter 06_foyer_doors 07_loft_desk 08_loft_table; do
    test -s "$out/$stem.png"
done
echo "已保存八张图片及角度记录到 $out"
