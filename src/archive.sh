#!/bin/bash
set -eo pipefail
source "$(dirname "$0")/../env.sh"
mkdir -p tmp dist
cd dist
APP=Huangchao.app
ZIP=Huangchao-macOS-arm64.zip
codesign --verify --strict --deep --verbose=2 "$APP"
ditto -c -k --keepParent "$APP" "$ZIP"
unzip -tq "$ZIP"
job=$(mktemp -d "$ROOT/tmp/verify.XXXXXX")
ditto -x -k "$ZIP" "$job"
codesign --verify --strict --deep --verbose=2 "$job/$APP"
cmp "$APP/Contents/Resources/Huangchao.pck" "$job/$APP/Contents/Resources/Huangchao.pck"
lipo -info "$job/$APP/Contents/MacOS/Huangchao"
shasum -a 256 "$ZIP" > APP-SHA256.txt
shasum -a 256 -c APP-SHA256.txt
