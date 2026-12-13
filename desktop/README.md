# CELL-ID AI — applications de bureau macOS et Windows

Cette application empaquette la PWA `docs/app/` dans une fenêtre Electron native.

## Développement

```bash
npm install
npm start        # copie docs/app -> renderer/ puis lance Electron
```

## Construire l'application

```bash
npm run package
```

Résultat : `dist/CELL-ID AI-darwin-arm64/CELL-ID AI.app` et
`dist/CELL-ID-AI-macOS-arm64.zip` (renommé `CELL-ID-AI-macOS.zip` pour la release).

Pour une autre architecture :

```bash
bash scripts/build-macos.sh x64
```

### Windows (x64)

```bash
npm run package:win
```

Résultat : `dist/CELL-ID AI-win32-x64/CELL-ID AI.exe` et
`dist/CELL-ID-AI-Windows-x64.zip`. L'icône et les métadonnées de version sont appliquées
par `electron-packager` via `resedit` (aucun Wine requis). L'exécutable est portable :
le dossier se déplace tel quel, sans installation.

## Fonctionnement

- Protocole local `cellid://app/` : aucun serveur, aucune requête réseau.
- Données persistées dans le stockage local Electron (`~/Library/Application Support/CELL-ID AI`
  sur macOS, `%APPDATA%\CELL-ID AI` sur Windows).
- Référence par défaut : Mali / Afrique de l'Ouest (Burkina Faso 2024, 17/20 loci),
  avec correction de sous-structure θ réglable ; page « Réalités du Mali » intégrée.
- Station d'analyse 2.0 : thème clair/sombre, palette ⌘K, laboratoire de scénarios,
  robustesse (balayage θ, jackknife) et note d'analyse copiable.
- Menu : navigation, impression/PDF, liens vers les livrables.
- La fenêtre s'ouvre sans barre d'adresse ; l'application ne dépend d'aucun lien.

## Signature

L'application produite n'est pas signée par un certificat Apple Developer. Pour une
signature ad hoc :

```bash
codesign --deep --force --sign - "dist/CELL-ID AI-darwin-arm64/CELL-ID AI.app"
```

Au premier lancement d'une version téléchargée, macOS demande une confirmation :
clic droit → Ouvrir. Sur Windows, l'exécutable n'est pas signé : SmartScreen →
« Informations complémentaires » → « Exécuter quand même ».
