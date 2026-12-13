#!/usr/bin/env bash
# Construit CELL-ID AI pour Windows (x64) et produit une archive portable.
# electron-packager applique l'icône et les métadonnées via resedit (sans Wine).
set -euo pipefail
cd "$(dirname "$0")/.."

ARCH="${1:-x64}"
npm run sync

npx electron-packager . "CELL-ID AI" \
  --platform=win32 \
  --arch="$ARCH" \
  --out=dist \
  --overwrite \
  --icon=build/icon \
  --app-version=2.0.2 \
  --app-copyright="Mamadou Koly Keita" \
  --extra-resource=renderer \
  --asar \
  --ignore="^/(dist|renderer)"

APP="dist/CELL-ID AI-win32-${ARCH}"
ARCHIVE="dist/CELL-ID-AI-Windows-${ARCH}.zip"

rm -f "$ARCHIVE"
(cd dist && zip -q -r -X "$(basename "$ARCHIVE")" "CELL-ID AI-win32-${ARCH}")

echo "Application : $APP"
echo "Archive     : $ARCHIVE"
