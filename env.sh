# Bash. Paths can be overridden when using a different local toolchain.
export ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
if [[ -z "${GD:-}" ]]; then
 for base in "$ROOT/tools" "$ROOT/../tools" /Applications; do
  if [ -x "$base/Godot.app/Contents/MacOS/Godot" ]; then GD="$base/Godot.app/Contents/MacOS/Godot"; break; fi
 done
fi
if [ -z "${PY:-}" ] && [ -x "$ROOT/../tmp/py" ]; then PY="$ROOT/../tmp/py"; fi
export GD="${GD:-godot}" PY="${PY:-python3}"
export PYTHONPATH="$ROOT/src:$ROOT/../tmp/modules${PYTHONPATH:+:$PYTHONPATH}"
export BL="${BL:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [ -z "${FF:-}" ] && [ -d "$ROOT/../tmp/modules/imageio_ffmpeg/binaries" ]; then
 FF=$(find "$ROOT/../tmp/modules/imageio_ffmpeg/binaries" -name 'ffmpeg-*'|head -1)
fi
export FF="${FF:-ffmpeg}"
if [ -z "${TEMPLATE:-}" ] && [ -f "$ROOT/../tools/macos.zip" ]; then TEMPLATE="$ROOT/../tools/macos.zip"; fi
export TEMPLATE="${TEMPLATE:-$ROOT/tools/macos.zip}"
