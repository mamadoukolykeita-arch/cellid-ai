# Applications autonomes — CELL-ID AI

En plus de la plateforme FastAPI/MySQL, CELL-ID AI est fourni sous trois formes qui ne
dépendent d'aucun serveur :

1. **Application de bureau macOS** — une vraie fenêtre de logiciel, sans navigateur.
2. **Application portable Windows** — même fenêtre native, sans installation.
3. **Application web permanente (PWA)** — un lien fixe, installable sur **Linux, Android,
   iPhone/iPad** (et macOS/Windows), qui fonctionne hors ligne.

Toutes embarquent le même moteur scientifique (rapport de vraisemblance
Balding–Nichols, verdicts, anomalies, forêt aléatoire) et les mêmes fréquences publiques :
**Mali / Afrique de l'Ouest** (Burkina Faso 2024, 17/20 loci) par défaut, plus norSTR 2023
(Europe, Norvège) pour comparer. Aucune donnée personnelle réelle, aucun compte, aucun
envoi réseau. La page **Réalités du Mali** de l'application résume les limites et les
usages ; la note complète est dans [`docs/mali.md`](mali.md).

---

## 1. Application de bureau macOS

### Téléchargement

<https://github.com/mamadoukolykeita-arch/cellid-ai/releases/tag/v2.0.2>

Télécharger `CELL-ID-AI-macOS.zip`, le décompresser, puis glisser **CELL-ID AI.app** dans
le dossier **Applications**. L'archive de la release est construite pour **Apple Silicon**
(M1 et suivants). Sur un Mac Intel, utiliser la PWA (identique) ou construire la variante
`x64` avec `bash scripts/build-macos.sh x64`.

> L'application n'est pas signée avec un certificat Apple Developer (compte payant).
> Au premier lancement, macOS peut afficher « développeur non identifié » :
> clic droit sur l'application → **Ouvrir** → **Ouvrir**. Cette autorisation n'est
> demandée qu'une fois.

### Ce que l'on voit

Une fenêtre de logiciel, pas un site : barre latérale de navigation (Tableau de bord,
Profils, Analyses, Laboratoire, Données, Réalités du Mali), barre d'outils, barre d'état
en bas, tableaux denses, fiches de profils, rapports d'analyse imprimables, palette de
commandes ⌘K et thème clair/sombre. Aucune barre
d'adresse, aucune connexion : l'application charge ses fichiers depuis un protocole
local `cellid://app/`.

### Menus et raccourcis

| Action | Raccourci |
|---|---|
| Tableau de bord | ⌘1 |
| Nouvelle analyse | ⌘2 |
| Nouveau profil | ⌘3 |
| Laboratoire de scénarios | ⌘4 |
| Palette de commandes | ⌘K |
| Imprimer / rapport PDF | ⌘P |
| Recharger / outils de développement | menu Affichage |

Au premier lancement, la base est **vide** : 0 profil, 0 analyse. Le jeu de démonstration
(6 profils synthétiques) se charge à la demande depuis le tableau de bord, la palette ⌘K ou
la page Données ; « Tout effacer » remet la base à zéro.

La version 2.0 ajoute un **laboratoire de scénarios** (même personne, ADN dégradé,
parent-enfant, personnes différentes, contamination) avec courbe du LR en fonction de θ,
et une carte **Robustesse** dans chaque rapport (balayage de θ et jackknife par locus).
Une **note d'analyse** prête à coller ou à télécharger est générée avec le verdict, les
paramètres et les limites. Une **empreinte SHA-256** calculée localement scelle le dossier :
toute modification des données produit une autre empreinte.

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
applique l'icône, signe en ad hoc et produit `desktop/dist/CELL-ID-AI-macOS-arm64.zip`
(renommé `CELL-ID-AI-macOS.zip` pour la release). Pour un Mac Intel, utiliser
`bash scripts/build-macos.sh x64`.

`npm start` lance la version de développement.

---

## 2. Application portable Windows

### Téléchargement

<https://github.com/mamadoukolykeita-arch/cellid-ai/releases/tag/v2.0.2>

Télécharger `CELL-ID-AI-Windows-x64.zip`, le décompresser où vous voulez, puis lancer
**CELL-ID AI.exe**. Aucune installation, aucun droit administrateur : le dossier peut être
placé sur une clé USB ou dans `Documents`. Windows 10 et 11, processeurs Intel/AMD x64
(ARM via l'émulation Windows).

> L'exécutable n'est pas signé avec un certificat Microsoft. Au premier lancement,
> SmartScreen peut afficher « Windows a protégé votre ordinateur » :
> **Informations complémentaires** → **Exécuter quand même**. Cette autorisation n'est
> demandée qu'une fois.

Les données sont enregistrées dans `%APPDATA%\CELL-ID AI` et persistent d'un lancement à
l'autre. L'export/import JSON reste disponible dans **Données**.

### Construire l'application Windows soi-même

```bash
cd desktop
npm install
npm run package:win        # x64 → dist/CELL-ID-AI-Windows-x64.zip
```

`electron-packager` applique l'icône `.ico` et les métadonnées de version sans Wine
(éditeur de ressources PE en JavaScript). Aucune signature Windows n'est appliquée.

---

## 3. Lien permanent (PWA)

**<https://mamadoukolykeita-arch.github.io/cellid-ai/app/>**

Le site est hébergé par GitHub Pages (HTTPS, disponibilité permanente). Il sert
`docs/app/` : page unique, scripts, fréquences, modèle IA exporté, manifeste et service
worker. Le service worker met tous les fichiers en cache : après la première visite,
l'application démarre sans connexion.

### Installer la version web

| Appareil | Méthode |
|---|---|
| Windows / Linux (Chrome, Edge, Brave) | Icône d'installation dans la barre d'adresse, ou menu ⋮ → « Installer CELL-ID AI ». L'application s'ouvre dans sa propre fenêtre. |
| macOS (Chrome, Edge) | Même méthode ; Safari 14+ : menu Fichier → « Ajouter au Dock ». |
| iPhone / iPad (Safari) | Bouton Partager → « Sur l'écran d'accueil » → « Ajouter ». |
| Android (Chrome) | Menu ⋮ → « Installer l'application » ou « Ajouter à l'écran d'accueil ». |

Une fois installée, l'application n'a plus besoin de connexion : le service worker sert
tous les fichiers depuis le cache local. Les profils et analyses restent **sur l'appareil**
(chaque appareil a sa propre base). Pour transférer un dossier d'un appareil à l'autre,
utiliser **Données → Exporter mes données**, puis **Importer une sauvegarde** sur l'autre
appareil. Aucun compte, aucune synchronisation serveur.

> Le bouton **Installer** de la barre d'outils affiche la procédure adaptée à l'appareil
> (Safari sur iPhone, Chrome sur Android, etc.). Il disparaît lorsque l'application est
> déjà installée.

### Limites propres au navigateur

- Sur iPhone/iPad, l'impression passe par le partage iOS ; la **note d'analyse** peut être
  copiée ou téléchargée.
- Le stockage local du navigateur peut être effacé par l'utilisateur ou par iOS après une
  longue période sans ouverture : exporter régulièrement une sauvegarde.
- Les performances du laboratoire et des rapports restent celles d'un appareil mobile ;
  le calcul est identique à la version de bureau.

### Mettre à jour le lien

Le déploiement est automatique à chaque push sur `main` : GitHub Pages publie `docs/`.
Après une modification de la PWA, incrémenter `CACHE` dans `docs/app/sw.js` pour forcer
le renouvellement du cache hors ligne.

---

## 3. Référence Mali / Afrique de l'Ouest

La population par défaut est **« Mali / Afrique de l'Ouest (Burkina Faso 2024) »** :

- aucune table autosomal STR publiée pour le Mali n'a été identifiée (PubMed, Europe PMC,
  OpenAlex, Crossref) ;
- la référence retenue est l'étude de Zeye et al. 2024 sur 396 individus non apparentés
  au Burkina Faso (20 loci, *Scientific Reports* 14: 7369) ;
- 17 loci sur 20 sont disponibles ; `D1S1656`, `D10S1248` et `D22S1045` sont marqués
  « sans donnée » et **exclus** du calcul, jamais imputés ;
- la correction de sous-structure θ est réglable (0,01 par défaut, 0,02 ou 0,03 pour les
  populations endogames) dans l'application de bureau et la PWA ;
- la page **Réalités du Mali** détaille les usages, les contraintes de terrain (chaleur,
  chaîne de conservation, consentement, interprétation) et le cadre institutionnel.

Cette table est un **substitut régional documenté**, pas une table malienne. Elle doit
être remplacée dès qu'une table malienne publiée sera disponible (procédure dans
[`docs/mali.md`](mali.md)).

---

## 4. Vérification scientifique du portage

Le moteur JavaScript (`docs/app/assets/core.js`) est un portage fidèle de
`cellid/analysis.py`. Il a été comparé au moteur Python sur des cas identiques, exclus,
partiels, mixtures, données manquantes et aléatoires, pour l'Europe **et** pour la
référence Mali (17 loci, trois loci absents) :

- mêmes nombres de loci comparés, divergences, mixtures, partiels et sans-donnée ;
- même verdict ;
- même `log10 LR` à 1,4 × 10⁻¹⁴ près ;
- même classe et même probabilité IA que la forêt aléatoire Python (exportée arbre par arbre).

Un test automatisé (`tests/test_pwa_assets.py`) vérifie les données exportées, l'exclusion
des loci absents et rejoue une comparaison JS/Python sur les deux populations. Le script
d'export est `scripts/export_pwa.py` ; il produit `frequencies.json`, `demo.json` et
`model_rf.json`.

---

## 5. Limites

- Pas de déconvolution des mélanges, pas de stutter, pas de seuils analytiques de laboratoire.
- Les fréquences dépendent de la population ; le LR n'est pas une probabilité de culpabilité.
- La référence Mali est burkinabè : approximation régionale, sous-structure non résolue.
- Le module IA est expérimental : sur le test externe Norvège, il n'apporte pas de gain par
  rapport aux règles (90,1 % contre 90,6 %) ; il est entraîné sur des données européennes.
- Application pédagogique, non destinée à une expertise judiciaire ou médicale.
