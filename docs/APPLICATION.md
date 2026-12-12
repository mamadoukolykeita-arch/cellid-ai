# Applications autonomes — CELL-ID AI

En plus de la plateforme FastAPI/MySQL, CELL-ID AI est fourni sous deux formes qui ne
dépendent d'aucun serveur :

1. **Application de bureau macOS** — une vraie fenêtre de logiciel, sans navigateur.
2. **Application web permanente (PWA)** — un lien fixe, installable, qui fonctionne hors ligne.

Les deux embarquent le même moteur scientifique (rapport de vraisemblance
Balding–Nichols, verdicts, anomalies, forêt aléatoire) et les mêmes fréquences publiques
norSTR 2023. Aucune donnée personnelle réelle, aucun compte, aucun envoi réseau.

---

## 1. Application de bureau macOS

### Téléchargement

<https://github.com/mamadoukolykeita-arch/cellid-ai/releases/tag/v1.0.2>

Télécharger `CELL-ID-AI-macOS.zip`, le décompresser, puis glisser **CELL-ID AI.app** dans
le dossier **Applications**.

> L'application n'est pas signée avec un certificat Apple Developer (compte payant).
> Au premier lancement, macOS peut afficher « développeur non identifié » :
> clic droit sur l'application → **Ouvrir** → **Ouvrir**. Cette autorisation n'est
> demandée qu'une fois.

### Ce que l'on voit

Une fenêtre de logiciel, pas un site : barre latérale de navigation (Tableau de bord,
Profils, Analyses, Données), barre d'outils, barre d'état en bas, tableaux denses,
fiches de profils, rapports d'analyse imprimables. Aucune barre d'adresse, aucune
connexion : l'application charge ses fichiers depuis un protocole local `cellid://app/`.

### Menus et raccourcis

| Action | Raccourci |
|---|---|
| Tableau de bord | ⌘1 |
| Nouvelle analyse | ⌘2 |
| Nouveau profil | ⌘3 |
| Imprimer / rapport PDF | ⌘P |
| Recharger / outils de développement | menu Affichage |

Les profils et analyses sont enregistrés dans le profil Electron
(`~/Library/Application Support/CELL-ID AI`) et persistent d'un lancement à l'autre.
Un export/import JSON est disponible dans **Données**.

### Construire l'application soi-même

```bash
cd desktop
npm install
npm run package          # arm64 (Apple Silicon)
bash scripts/build-macos.sh x64   # Intel
```

Le script synchronise `docs/app/` vers `desktop/renderer/`, empaquette l'application,
applique l'icône, signe en ad hoc et produit `desktop/dist/CELL-ID-AI-macOS-arm64.zip`.

`npm start` lance la version de développement.

---

## 2. Lien permanent (PWA)

**<https://mamadoukolykeita-arch.github.io/cellid-ai/app/>**

Le site est hébergé par GitHub Pages (HTTPS, disponibilité permanente). Il sert
`docs/app/` : page unique, scripts, fréquences, modèle IA exporté, manifeste et service
worker. Le service worker met tous les fichiers en cache : après la première visite,
l'application démarre sans connexion.

### Installer la version web

| Appareil | Méthode |
|---|---|
| Chrome / Edge (macOS, Windows, Linux) | Icône d'installation dans la barre d'adresse, ou menu ⋮ → « Installer CELL-ID AI » |
| Safari (macOS 14+) | Menu Fichier → « Ajouter au Dock » |
| iPhone / iPad | Partager → « Sur l'écran d'accueil » |
| Android | Menu ⋮ → « Installer l'application » |

### Mettre à jour le lien

Le déploiement est automatique à chaque push sur `main` : GitHub Pages publie `docs/`.
Après une modification de la PWA, incrémenter `CACHE` dans `docs/app/sw.js` pour forcer
le renouvellement du cache hors ligne.

---

## 3. Vérification scientifique du portage

Le moteur JavaScript (`docs/app/assets/core.js`) est un portage fidèle de
`cellid/analysis.py`. Il a été comparé au moteur Python sur 36 cas (identiques, exclus,
partiels, mixtures, données manquantes, aléatoires) :

- mêmes nombres de loci comparés, divergences, mixtures, partiels et sans-donnée ;
- même verdict ;
- même `log10 LR` à 1,4 × 10⁻¹⁴ près ;
- même classe et même probabilité IA que la forêt aléatoire Python (exportée arbre par arbre).

Un test automatisé (`tests/test_pwa_assets.py`) vérifie les données exportées et rejoue
une comparaison JS/Python. Le script d'export est `scripts/export_pwa.py` ; il produit
`frequencies.json`, `demo.json` et `model_rf.json`.

---

## 4. Limites

- Pas de déconvolution des mélanges, pas de stutter, pas de seuils analytiques de laboratoire.
- Les fréquences dépendent de la population ; le LR n'est pas une probabilité de culpabilité.
- Le module IA est expérimental : sur le test externe Norvège, il n'apporte pas de gain par
  rapport aux règles (90,1 % contre 90,6 %).
- Application pédagogique, non destinée à une expertise judiciaire ou médicale.
