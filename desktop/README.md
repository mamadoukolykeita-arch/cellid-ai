# CELL-ID AI — application de bureau macOS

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

Résultat : `dist/CELL-ID AI-darwin-arm64/CELL-ID AI.app`.

Pour une autre architecture : modifier `--arch=arm64` en `--arch=x64` dans le script
`package` de `package.json`.

## Fonctionnement

- Protocole local `cellid://app/` : aucun serveur, aucune requête réseau.
- Données persistées dans le stockage local Electron (`~/Library/Application Support/CELL-ID AI`).
- Menu : navigation, impression/PDF, liens vers les livrables.
- La fenêtre s'ouvre sans barre d'adresse ; l'application ne dépend d'aucun lien.

## Signature

L'application produite n'est pas signée par un certificat Apple Developer. Pour une
signature ad hoc :

```bash
codesign --deep --force --sign - "dist/CELL-ID AI-darwin-arm64/CELL-ID AI.app"
```

Au premier lancement d'une version téléchargée, macOS demande une confirmation :
clic droit → Ouvrir.
