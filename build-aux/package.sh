#!/usr/bin/env bash
set -euo pipefail

ENGINE_VERSION="0.1.6"
ENGINE_URL="https://github.com/NuvioMedia/nuvio-engine/releases/download/v${ENGINE_VERSION}"
JELLYFIN_TAG="v12.4"

if [[ "$(uname -s)" == Darwin ]]; then
  PLATFORM="macos"
  ENGINE_ZIP="nuvio-engine-macos-universal-${ENGINE_VERSION}.zip"
  ENGINE_SHA256="6cecb4de12b128cec492e86cb9fa92df20faaacd4c486b84af029153987845b1"
  ENGINE_FILE="lib/libnuvio_engine.dylib"
  if [[ "$(uname -m)" == arm64 ]]; then JELLYFIN_RUNTIME="osx-arm64"; else JELLYFIN_RUNTIME="osx-x64"; fi
  MPV_LIBRARY="$(brew --prefix mpv)/lib/libmpv.dylib"
  FFMPEG_FOLDER="$(brew --prefix ffmpeg)/bin"
  EXE=""
  ROOT="$PWD"
else
  PLATFORM="windows"
  ENGINE_ZIP="nuvio-engine-windows-x86_64-${ENGINE_VERSION}.zip"
  ENGINE_SHA256="0f7f6b7921f8db103c55f573044ed4da340aacd3bf5db7a92291682a2024c58e"
  ENGINE_FILE="bin/nuvio_engine.dll"
  JELLYFIN_RUNTIME="win-x64"
  MPV_LIBRARY="$MINGW_PREFIX/bin/libmpv-2.dll"
  FFMPEG_FOLDER="$MINGW_PREFIX/bin"
  EXE=".exe"
  ROOT="$(cygpath -m "$PWD")"
fi

echo "==> resources"
rm -rf build dist
meson setup build
meson compile -C build
gresource="$(find build -name chelsea.gresource | head -1)"
test -n "$gresource"
export CHELSEA_GRESOURCE="$ROOT/$gresource"

echo "==> schemas, translations and version"
version=$(sed -n "s/^[[:space:]]*version:[[:space:]]*'\([^']*\)'.*/\1/p" meson.build | head -1)
echo "$version" > build/version
mkdir -p build/schemas build/locale
cp data/io.github.riyaniii.Chelsea.gschema.xml build/schemas/
glib-compile-schemas build/schemas
for po in po/*.po; do
  [[ -e "$po" ]] || continue
  lang=$(basename "$po" .po)
  mkdir -p "build/locale/$lang/LC_MESSAGES"
  msgfmt -o "build/locale/$lang/LC_MESSAGES/chelsea.mo" "$po"
done

echo "==> Nuvio engine"
mkdir -p build/nuvio
curl -fsSL --retry 3 -o "build/nuvio/$ENGINE_ZIP" "$ENGINE_URL/$ENGINE_ZIP"
if command -v sha256sum >/dev/null; then
  echo "$ENGINE_SHA256  build/nuvio/$ENGINE_ZIP" | sha256sum -c -
else
  echo "$ENGINE_SHA256  build/nuvio/$ENGINE_ZIP" | shasum -a 256 -c -
fi
unzip -q -o "build/nuvio/$ENGINE_ZIP" -d build/nuvio
engine="$(find build/nuvio -path "*/$ENGINE_FILE" | head -1)"
test -f "$engine"

echo "==> Jellyfin"
git clone -q --depth 1 --branch "$JELLYFIN_TAG" https://github.com/jellyfin/jellyfin.git build/jellyfin-source
dotnet publish build/jellyfin-source/Jellyfin.Server/Jellyfin.Server.csproj -c Release \
  --runtime "$JELLYFIN_RUNTIME" --self-contained true \
  -p:DebugSymbols=false -p:DebugType=none -p:RunAnalyzers=false -p:TreatWarningsAsErrors=false \
  --output build/jellyfin
test -f "build/jellyfin/jellyfin$EXE"

echo "==> PyInstaller"
mkdir -p build/pypkg
cp -R src build/pypkg/chelsea
export CHELSEA_ROOT="$ROOT"
binaries=("$MPV_LIBRARY" "$FFMPEG_FOLDER/ffmpeg$EXE" "$FFMPEG_FOLDER/ffprobe$EXE" "$ROOT/$engine")
separator=":"
if [[ "$PLATFORM" == windows ]]; then
  separator=";"
  for index in "${!binaries[@]}"; do
    binaries[$index]="$(cygpath -m "${binaries[$index]}")"
  done
fi
export CHELSEA_BINARIES="$(IFS="$separator"; echo "${binaries[*]}")"
python3 -m PyInstaller --clean --noconfirm --workpath build/pyinstaller --distpath dist build-aux/chelsea.spec
cp -R build/jellyfin dist/Chelsea/_internal/jellyfin

echo "==> checks"
internal="dist/Chelsea/_internal"
for needed in share/chelsea/chelsea.gresource share/glib-2.0/schemas/gschemas.compiled \
              "$(basename "$MPV_LIBRARY")" "ffmpeg$EXE" "ffprobe$EXE" "$(basename "$engine")" \
              "jellyfin/jellyfin$EXE"; do
  if [[ ! -e "$internal/$needed" ]]; then
    echo "missing from the bundle: $needed" >&2
    exit 1
  fi
done
for typelib in Gtk-4.0.typelib Adw-1.typelib; do
  find dist/Chelsea -iname "$typelib" | grep -q . || { echo "missing typelib: $typelib" >&2; exit 1; }
done
echo "Done: dist/Chelsea ($version)"
