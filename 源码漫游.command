#!/bin/bash
set -e
source "$(dirname "$0")/env.sh"
if [ ! -d game/.godot/imported ]; then mkdir -p tmp; bash src/import.sh; fi
exec "$GD" --path "$ROOT/game"
