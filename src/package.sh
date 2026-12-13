#!/bin/bash
# Use the verified official template, and sign locally without any developer account.
set -euo pipefail
source "$(dirname "$0")/../env.sh"
mkdir -p tmp dist qa
if [ ! -f "$TEMPLATE" ]; then
 mkdir -p "$(dirname "$TEMPLATE")"
 for file in tools/*_export_templates.tpz ../tools/*_export_templates.tpz; do
  if [ -f "$file" ]; then unzip -p "$file" templates/macos.zip > "$TEMPLATE"; break; fi
 done
fi
if [ ! -s "$TEMPLATE" ]; then echo "缺少 Godot 4.5.1 导出模板，请参阅 README.md" >&2; exit 1; fi
if [ "$(shasum -a 256 "$TEMPLATE" | cut -d' ' -f1)" != "$(cut -d' ' -f1 tools/template.sha256)" ]; then echo "导出模板摘要不匹配" >&2; exit 1; fi
TARGET="${BUILD_DIR:-$ROOT/dist}/Huangchao.app"
CONTENTS="$TARGET/Contents"
mkdir -p "$CONTENTS/MacOS" "$CONTENTS/Resources"
"$GD" --headless --path game --export-pack "Hualin macOS" "$ROOT/tmp/Huangchao.pck" > tmp/export.log 2>&1 || { tail -40 tmp/export.log; exit 1; }
test -s tmp/Huangchao.pck
mv tmp/Huangchao.pck "$CONTENTS/Resources/Huangchao.pck"
(
 unzip -p "$TEMPLATE" 'macos_template.app/Contents/MacOS/godot_macos_release.universal' >tmp/godot_release
 lipo tmp/godot_release -thin arm64 -output "$CONTENTS/MacOS/Huangchao"
 chmod +x "$CONTENTS/MacOS/Huangchao"
)
unzip -p "$TEMPLATE" 'macos_template.app/Contents/Resources/PrivacyInfo.xcprivacy' > "$CONTENTS/Resources/PrivacyInfo.xcprivacy"
cp LICENSE licenses/OFL-*.txt licenses/Godot_*.txt "$CONTENTS/Resources/"
cp src/Info.plist "$CONTENTS/"
if [ -e assets/Huangchao.icns ]; then cp assets/Huangchao.icns "$CONTENTS/Resources/"; fi
codesign --force --sign - --timestamp=none "$TARGET"
codesign --verify --deep --strict --verbose=2 "$TARGET"
du -sh "$TARGET"
