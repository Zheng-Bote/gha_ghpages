#!/usr/bin/env bash
set -euo pipefail

# --- KONFIGURATION ---
APP_NAME="SSG_gh_docs_bot"
BUILD_DIR="${BUILD_DIR:-build}"
APP_DIR="${APP_DIR:-AppDir}"
EXECUTABLE_NAME="gh_docs_bot"
ICON_PATH="ssg-logo_512x512.png"
SKIP_BUILD="${SKIP_BUILD:-0}"

# 1. Projekt bauen (optional überspringen, wenn CI bereits gebaut/getestet hat)
if [ "$SKIP_BUILD" != "1" ]; then
  echo "Baue das Projekt..."
  rm -rf "$BUILD_DIR"
  cmake -S . -B "$BUILD_DIR" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr -DBUILD_TESTING=OFF
  JOBS="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 2)"
  cmake --build "$BUILD_DIR" -j"$JOBS"
elif [ ! -x "$BUILD_DIR/$EXECUTABLE_NAME" ]; then
  echo "Fehler: SKIP_BUILD=1 gesetzt, aber $BUILD_DIR/$EXECUTABLE_NAME fehlt." >&2
  exit 1
fi

# 2. AppDir vorbereiten
echo "Erstelle AppDir-Struktur..."
rm -rf "$APP_DIR"
mkdir -p "$APP_DIR/usr/bin"
mkdir -p "$APP_DIR/usr/share/icons/hicolor/512x512/apps"
mkdir -p "$APP_DIR/usr/share/applications"
mkdir -p "$APP_DIR/usr/lib"

cp "$BUILD_DIR/$EXECUTABLE_NAME" "$APP_DIR/usr/bin/$APP_NAME"

# Shared Libraries für dynamisch geladene Plugins (Office, Markdown inkl. md4c-html)
shopt -s nullglob
LIB_PATTERNS=(
  "$BUILD_DIR/_deps/libzip-build/libzip.so"*
  "$BUILD_DIR/_deps/pugixml-build/libpugixml.so"*
  "$BUILD_DIR/_deps/md4c-build/src/libmd4c.so"*
  "$BUILD_DIR/_deps/md4c-build/src/libmd4c-html.so"*
)

LIB_ARGS=()
for lib in "${LIB_PATTERNS[@]}"; do
  cp -a "$lib" "$APP_DIR/usr/lib/"
  if [ -f "$lib" ] && [ ! -L "$lib" ]; then
    LIB_ARGS+=(--library "$lib")
  fi
done
shopt -u nullglob

# 3. Metadaten (.desktop Datei)
echo "Erstelle .desktop-Datei..."
cat > "$APP_DIR/usr/share/applications/$APP_NAME.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=SSG_gh_docs_bot
Comment=Static Site Generator with gh_docs_bot
Exec=$APP_NAME
Icon=$APP_NAME
Categories=Utility;
Terminal=true
EOF

# 4. Icon kopieren
cp "$ICON_PATH" "$APP_DIR/usr/share/icons/hicolor/512x512/apps/$APP_NAME.png"
cp "$ICON_PATH" "$APP_DIR/$APP_NAME.png"

# 5. linuxdeploy in $BUILD_DIR/tools/ bereitstellen (hält Repo-Root sauber)
TOOLS_DIR="$BUILD_DIR/tools"
mkdir -p "$TOOLS_DIR"
LINUXDEPLOY="$TOOLS_DIR/linuxdeploy-x86_64.AppImage"
if [ ! -f "$LINUXDEPLOY" ]; then
  echo "Lade linuxdeploy..."
  curl -fsSL -o "$LINUXDEPLOY" "https://github.com/linuxdeploy/linuxdeploy/releases/download/continuous/linuxdeploy-x86_64.AppImage"
  chmod +x "$LINUXDEPLOY"
fi

# 6. AppImage generieren (ohne FUSE in CI/Containern)
echo "Generiere AppImage..."
APPIMAGE_EXTRACT_AND_RUN=1 ARCH=x86_64 "$LINUXDEPLOY" \
  --appdir "$APP_DIR" \
  "${LIB_ARGS[@]}" \
  --executable "$APP_DIR/usr/bin/$APP_NAME" \
  --desktop-file "$APP_DIR/usr/share/applications/$APP_NAME.desktop" \
  --icon-file "$APP_DIR/$APP_NAME.png" \
  --output appimage

# 7. plugins.tar.gz im von action.yml erwarteten Layout (./plugins/plugin_*.so)
if [ -d "$BUILD_DIR/plugins" ]; then
  echo "Packe plugins.tar.gz..."
  tar -czf plugins.tar.gz -C "$BUILD_DIR" plugins
fi

echo "Fertig: $APP_NAME-x86_64.AppImage (und plugins.tar.gz)"
