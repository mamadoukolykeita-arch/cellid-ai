#!/usr/bin/env bash
# Construit CELL-ID AI.app (macOS), applique l'icône, signe en ad hoc et produit le zip de diffusion.
set -euo pipefail
cd "$(dirname "$0")/.."

ARCH="${1:-arm64}"
npm run sync

npx electron-packager . "CELL-ID AI" \
  --platform=darwin \
  --arch="$ARCH" \
  --out=dist \
  --overwrite \
  --icon=build/icon \
  --app-bundle-id=ai.cellid.desktop \
  --app-version=1.0.2 \
  --extra-resource=renderer \
  --asar \
  --ignore="^/(dist|renderer)"

APP="dist/CELL-ID AI-darwin-${ARCH}/CELL-ID AI.app"

# electron-packager (macOS 26) n'applique pas les .icns : on remplace l'icône par défaut.
cp build/icon.icns "$APP/Contents/Resources/electron.icns"

codesign --deep --force --sign - "$APP"
codesign --verify --deep --strict "$APP"

ditto -c -k --sequesterRsrc --keepParent "$APP" "dist/CELL-ID-AI-macOS-${ARCH}.zip"

echo "Application : $APP"
echo "Archive     : dist/CELL-ID-AI-macOS-${ARCH}.zip"
