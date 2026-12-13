# CELL-ID AI

**Plateforme de vérification de concordance génétique entre profils STR.**
Projet de soutenance — bio-informatique, base de données MySQL et module d'apprentissage automatique.

> Démonstrateur pédagogique. Les profils sont synthétiques, générés à partir de fréquences
> alléliques publiques. Aucune donnée personnelle réelle n'est utilisée. Ce logiciel ne
> constitue pas une expertise judiciaire.

**Page publique des livrables :** <https://mamadoukolykeita-arch.github.io/cellid-ai/>
**Application permanente (installable, hors ligne) :** <https://mamadoukolykeita-arch.github.io/cellid-ai/app/>
**Dépôt public :** <https://github.com/mamadoukolykeita-arch/cellid-ai>
**Livraison v2.0.2 :** <https://github.com/mamadoukolykeita-arch/cellid-ai/releases/tag/v2.0.2>

> Deux façons d'utiliser CELL-ID AI sans serveur : les applications natives macOS et
> Windows, et l'application web permanente (PWA), installable sur Linux, Android et
> iPhone/iPad. Toutes embarquent le même moteur scientifique et les mêmes données ;
> elles fonctionnent hors ligne et ne contiennent que des profils synthétiques.

---

## 1. Ce que fait l'application

- **Comptes et sessions** : inscription, connexion, mots de passe hachés (scrypt), CSRF.
- **Cloisonnement des données** : chaque compte ne voit que ses profils et analyses ;
  un administrateur voit l'ensemble. Toute tentative d'accès croisé renvoie 404.
- **Profils STR** : saisie des 20 loci CODIS, validation, qualité de lecture, recherche.
- **Analyses** : comparaison de deux profils, statut par locus, rapport de vraisemblance
  (Balding–Nichols, θ = 0,01), verdict, anomalies, **module IA** (forêt aléatoire).
- **Rapport PDF** : export d'une analyse complète avec détail par locus et limites.
- **API JSON** documentée automatiquement sur `/docs`. `/api/analyze` peut être protégée
  par un jeton Bearer (`API_TOKEN`).
- **Sécurité transverse** : en-têtes CSP/HSTS, limite de taille des requêtes, limitation des
  tentatives de connexion, cookie `Secure` en production (`COOKIE_SECURE=1`).
- **Base MySQL** réelle : 11 tables, contraintes, index, journal d'audit.
- **Station d'analyse 2.0** (bureau et PWA) : thème sombre/clair, palette de commandes
  ⌘K, laboratoire de scénarios interactif, note d'analyse copiable ou téléchargeable.
- **Robustesse** : balayage de θ (0 à 0,05) et jackknife par locus, calculés dans chaque
  rapport ; un verdict qui change avec ces paramètres est signalé.
- **Intégrité** : empreinte SHA-256 du dossier calculée localement, incluse dans la note
  d'analyse téléchargeable ; toute modification des données change l'empreinte.
- **Référence Mali / Afrique de l'Ouest** : Burkina Faso 2024 (17/20 loci), loci absents
  exclus et jamais imputés.
- **Base vierge au premier lancement** : 0 profil, 0 analyse. Le jeu de démonstration
  (6 profils synthétiques) se charge à la demande, et « Tout effacer » remet la base à zéro.

## 2. Stack

| Couche | Technologie |
|---|---|
| Web | FastAPI, Jinja2, Bootstrap 5 |
| Base | MySQL 8+ (SQLAlchemy 2, PyMySQL) |
| Science | NumPy, scikit-learn, joblib |
| Rapports | ReportLab |
| Tests | pytest, httpx / TestClient |

## 3. Démarrage rapide (macOS)

```bash
# 1. MySQL (une seule fois)
brew install mysql
brew services start mysql
mysql -u root -e "CREATE DATABASE IF NOT EXISTS cell_id_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'cellid_app'@'localhost' IDENTIFIED BY 'cellid_app_2026';
GRANT ALL PRIVILEGES ON cell_id_ai.* TO 'cellid_app'@'localhost'; FLUSH PRIVILEGES;"

# 2. Environnement Python
cd CELLID-AI
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configuration
cp .env.example .env      # adapter si besoin

# 4. Base + fréquences réelles + démo
python scripts/init_db.py

# 5. Lancer
uvicorn app.main:app --reload
```

Ouvrir <http://127.0.0.1:8000>.

**Compte de démonstration :** `demo@cellid.ai` / `demo1234`

## 4. Pages

| URL | Description |
|---|---|
| `/` | Présentation publique |
| `/login`, `/register` | Authentification |
| `/dashboard` | Statistiques, analyses récentes |
| `/profiles` | Liste et recherche des profils |
| `/profiles/new` | Saisie d'un profil (20 loci) |
| `/profiles/{id}` | Détail et qualité d'un profil |
| `/analyses` | Historique |
| `/analyses/new` | Comparer deux profils |
| `/analyses/{id}` | Verdict, LR, détail par locus, anomalies, IA |
| `/analyses/{id}/report.pdf` | Rapport PDF |
| `/docs` | Documentation OpenAPI |
| `/api/loci`, `/api/populations`, `/api/analyze`, `/api/metrics` | API JSON |
| `/health` | Sonde de santé |

> `/api/metrics` sert les métriques réelles (`results/metrics_real.json`, avec le champ
> `source`). `/api/analyze` reste public par défaut ; renseigner `API_TOKEN` pour exiger
> l'en-tête `Authorization: Bearer <token>`.

## 5. Application de bureau et PWA

Deux déclinaisons ne nécessitent ni serveur ni base de données :

- **Application de bureau macOS** (Apple Silicon) : archive `CELL-ID-AI-macOS.zip` de la
  release — fenêtre native Electron avec barre latérale, tableaux, fiches et rapports ;
  aucun lien, aucun réseau, données persistées sur le poste. Sur Mac Intel, utiliser la PWA.
- **Application portable Windows** : archive `CELL-ID-AI-Windows-x64.zip` — décompresser et
  lancer `CELL-ID AI.exe`, sans installation ni droits administrateur. Windows 10/11 x64.
  Non signée : SmartScreen → « Informations complémentaires » → « Exécuter quand même ».
- **PWA permanente** : <https://mamadoukolykeita-arch.github.io/cellid-ai/app/> —
  même interface, installable sur **Linux, Android, iPhone/iPad** (et macOS/Windows).
  Une fois installée, elle s'ouvre dans sa propre fenêtre et fonctionne hors ligne.
  Les données restent sur chaque appareil (export/import JSON pour les transférer).

La population par défaut est la référence **Mali / Afrique de l'Ouest** (Burkina Faso
2024, 17/20 loci) ; l'Europe et la Norvège restent disponibles pour comparer. La correction
de sous-structure θ est réglable (0,01–0,03). Voir la page **Réalités du Mali** dans
l'application et `docs/mali.md`.

Le moteur JavaScript est un portage vérifié de `cellid/analysis.py` (comparaisons
Europe et Mali, mêmes verdicts, même LR à 1,4 × 10⁻¹⁴ près, même forêt aléatoire),
contrôlé par `tests/test_pwa_assets.py`. Voir `docs/APPLICATION.md` et
`scripts/export_pwa.py`.

## 6. Données réelles

### Mali / Afrique de l'Ouest

Aucune table autosomal STR publiée pour le Mali n'a été identifiée. La référence par
défaut est l'étude de **Zeye et al. 2024** sur **396 individus non apparentés au Burkina
Faso** (20 loci, *Scientific Reports* 14: 7369, <https://doi.org/10.1038/s41598-024-58179-4>),
fichier `data/BurkinaFaso_WestAfrica_2024.txt`. Dix-sept loci sur vingt sont disponibles ;
`D1S1656`, `D10S1248` et `D22S1045` sont marqués « sans donnée » et exclus du calcul,
jamais imputés. C'est un **substitut régional documenté**, pas une table malienne :
voir `docs/mali.md` pour les limites et la procédure de remplacement.

### Europe et Norvège (norSTR)

Les fréquences alléliques proviennent du package scientifique **norSTR** (CRAN, Magnus Dehli Vigeland) :

- `data/EuropaDB_v2023.txt` → population **Europe (norSTR 2023)** ;
- `data/NorskDB_v2023.txt` → population **Norvège (norSTR 2023)**, test externe.

Elles couvrent les **20 loci CODIS** et incluent les **microvariants** (9.3, 14.3, 30.2, etc.).
Les profils de démonstration sont générés à partir de ces fréquences et de la référence
ouest-africaine (graine fixée : reproductible).

> Les fichiers sources sont redistribués par le package norSTR (GPL-3). Citer la source dans
> le mémoire : *Vigeland, M. D. (2023). norSTR: Allele frequencies for 50 forensic STR markers. CRAN.*

## 7. Méthode scientifique

- Rapport de vraisemblance par locus, correction de sous-structure de **Balding–Nichols** (θ = 0,01 par défaut, réglable jusqu'à 0,03 pour les populations endogames).
- Modèle de mutation simple (μ = 0,002) : une divergence contribue **négativement** au LR.
- Statuts par locus : concordant, compatible (partiel), divergent, mixte, sans donnée.
- Verdicts : concordance forte, probable, une divergence, lien de parenté, exclusion, mélange,
  données insuffisantes. Le système peut **refuser de conclure**.
- Le LR affiché n'est **pas applicable** aux verdicts de parenté ou de mélange : l'interface
  le signale explicitement.

### Résultats du module IA (fréquences réelles)

Entraînement sur l'Europe, test externe sur la Norvège (`results/metrics_real.json`) :

| Approche | Test interne Europe | Test externe Norvège |
|---|---|---|
| Règles | 89,9 % | **90,6 %** |
| Régression logistique | 99,7 % | 89,7 % |
| Forêt aléatoire | 99,9 % | 90,1 % |

**Conclusion honnête : sur des fréquences réelles, l'IA n'apporte pas de gain significatif
par rapport aux règles.** Le chiffre de 99,9 % est circulaire (même simulateur) et ne doit pas
être présenté comme une performance. L'IA est conservée comme indicateur d'incertitude
expérimental, pas comme décisionnaire. C'est un résultat scientifique défendable en soutenance.

## 8. Structure

```
CELLID-AI/
├── app/
│   ├── main.py                 # routes FastAPI
│   ├── models.py               # 11 tables SQLAlchemy
│   ├── database.py             # moteur + sessions
│   ├── security.py             # scrypt, sessions, CSRF
│   ├── services/
│   │   ├── analysis_service.py # pont base ↔ bio-informatique + IA
│   │   ├── frequencies.py      # chargement des fréquences
│   │   ├── reports.py          # PDF ReportLab
│   │   └── seed.py             # fréquences réelles + profils de démo
│   ├── templates/              # Jinja2 (pages liées)
│   └── static/
├── cellid/                     # cœur scientifique (LR, parse, simulateurs)
├── data/                       # EuropaDB / NorskDB 2023
├── db/schema.sql               # DDL MySQL généré
├── docs/
│   ├── Cahier_des_charges_CELL-ID_AI.pdf/.docx
│   ├── Memoire_CELL-ID_AI.pdf/.docx   # mémoire de soutenance (37 pages)
│   ├── Soutenance_CELL-ID_AI.pptx     # support de présentation (14 diapositives)
│   ├── DEPLOIEMENT.md          # guide pas à pas
│   ├── APPLICATION.md          # PWA permanente + application de bureau
│   ├── app/                    # application autonome (PWA : HTML/CSS/JS, fréquences, modèle)
│   ├── figures/                # figures du mémoire (LR, IA, fréquences, architecture)
│   └── uml/                    # cas d'usage, classes, séquence, MLD (PNG/SVG/DOT)
├── desktop/                    # enveloppe Electron macOS (fenêtre native, hors ligne)
├── results/                    # modèle IA + métriques
├── scripts/
│   ├── init_db.py              # création + seed
│   ├── train_real.py           # entraînement IA sur fréquences réelles
│   ├── export_pwa.py           # export fréquences + démo + forêt aléatoire pour la PWA
│   ├── generate_icons.py       # icônes PWA et bureau
│   ├── generate_cdc.py         # cahier des charges PDF + DOCX
│   ├── generate_uml.py         # diagrammes UML
│   ├── generate_figures.py     # figures du mémoire
│   ├── generate_memoire.py     # mémoire PDF + DOCX (sommaire paginé)
│   ├── memoire_content.py      # contenu structuré du mémoire
│   ├── generate_slides.py      # support de soutenance PPTX
│   └── export_schema.py        # DDL depuis les modèles
└── tests/                      # 31 tests (unitaire + intégration)
```

### Documents

- **Mémoire de soutenance** : `docs/Memoire_CELL-ID_AI.pdf` (37 pages, sommaire et listes
  paginés, 8 figures, 20 tableaux) et `.docx` modifiable.
- **Support de soutenance** : `docs/Soutenance_CELL-ID_AI.pptx` (14 diapositives).
- **Cahier des charges** : `docs/Cahier_des_charges_CELL-ID_AI.pdf` (15 pages, avec annexes UML)
  et `.docx` modifiable.
- **Diagrammes UML** : `docs/uml/` (cas d'utilisation, classes, séquence, modèle logique de données).
- **Guide de déploiement** : `docs/DEPLOIEMENT.md` (local, tunnel, Render, Docker, Railway).
- **Applications autonomes** : `docs/APPLICATION.md` (lien PWA permanent, installation, bureau macOS).

Régénérer les documents :

```bash
.venv/bin/python scripts/generate_figures.py
.venv/bin/python scripts/generate_memoire.py
.venv/bin/python scripts/generate_slides.py
```

## 9. Tests

```bash
source .venv/bin/activate
pytest -q tests
```

Les tests web utilisent une base **SQLite isolée** (`test_cellid.db`), jamais la base MySQL de démo.

## 10. Déploiement

Le dépôt contient `Procfile`, `render.yaml` et `Dockerfile`. Les 31 tests se lancent avec `pytest -q tests`.
Le schéma est portable MySQL **et** PostgreSQL (le pilote est choisi automatiquement à partir
de `DATABASE_URL`).

### Render — déploiement en un clic (recommandé)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/mamadoukolykeita-arch/cellid-ai)

1. Ouvrir <https://render.com/deploy?repo=https://github.com/mamadoukolykeita-arch/cellid-ai>.
2. Se connecter avec GitHub, valider le Blueprint `render.yaml`.
3. Render crée le service web **et** la base PostgreSQL, génère `SECRET_KEY` et lance
   `python scripts/init_db.py` au démarrage (tables + fréquences + compte de démo).

> Si l'offre gratuite PostgreSQL n'est plus disponible sur votre compte, créer une base MySQL
> gratuite chez Aiven/Railway puis renseigner `DATABASE_URL` (`mysql+pymysql://…`) dans les
> variables d'environnement Render.

### Docker

```bash
docker build -t cellid-ai .
docker run -p 8000:8000 --env-file .env cellid-ai
```

### Tunnel temporaire (démonstration immédiate)

```bash
cloudflared tunnel --url http://127.0.0.1:8000
```

Une URL publique permanente nécessite un compte d'hébergement ; le tunnel s'arrête avec le Mac.

## 11. Limites et éthique

- Données synthétiques et fréquences publiques uniquement ; aucune donnée de laboratoire réelle.
- Le LR dépend de la population, de la qualité des profils et du modèle de mutation.
- Pas de déconvolution des mélanges, pas de stutter, pas de seuils analytiques de laboratoire.
- Ne pas utiliser pour une décision judiciaire ou médicale.

## 12. Licence

Code sous licence **MIT** (voir `LICENSE`). Les fréquences alléliques de `data/` proviennent
du package **norSTR** (GPL-3) et restent soumises à leur licence d'origine ; la citation
de la source est obligatoire. Les documents (mémoire, cahier des charges, support) sont
fournis à des fins pédagogiques.
