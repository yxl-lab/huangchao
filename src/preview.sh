#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
if (( $# )); then bash src/playtest.sh shots preview "$@"; else bash src/playtest.sh shots preview all; fi
