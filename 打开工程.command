#!/bin/bash
set -e
source "$(dirname "$0")/env.sh"
exec "$GD" --editor --path "$ROOT/game"
