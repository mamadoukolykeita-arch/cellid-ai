# Applications autonomes — CELL-ID AI

En plus de la plateforme FastAPI/MySQL, CELL-ID AI est fourni sous deux formes qui ne
dépendent d'aucun serveur :

1. **Application de bureau macOS** — une vraie fenêtre de logiciel, sans navigateur.
2. **Application web permanente (PWA)** — un lien fixe, installable, qui fonctionne hors ligne.

Les deux embarquent le même moteur scientifique (rapport de vraisemblance
Balding–Nichols, verdicts, anomalies, forêt aléatoire) et les mêmes fréquences publiques :
**Mali / Afrique de l'Ouest** (Burkina Faso 2024, 17/20 loci) par défaut, plus norSTR 2023
(Europe, Norvège) pour comparer. Aucune donnée personnelle réelle, aucun compte, aucun
envoi réseau. La page **Réalités du Mali** de l'application résume les limites et les
usages ; la note complète est dans [`docs/mali.md`](mali.md).

---

## 1. Application de bureau macOS

### Téléchargement

<https://github.com/mamadoukolykeita-arch/cellid-ai/releases/tag/v2.0.1>

Télécharger `CELL-ID-AI-macOS.zip`, le décompresser, puis glisser **CELL-ID AI.app** dans
le dossier **Applications**.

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
