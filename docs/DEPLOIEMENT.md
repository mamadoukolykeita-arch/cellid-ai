# Guide de déploiement — CELL-ID AI

Ce guide couvre trois scénarios : **local** (soutenance), **tunnel temporaire** (démonstration à distance)
et **hébergement public permanent**.

---

## 1. Déploiement local (recommandé pour la soutenance)

### Prérequis
- macOS / Linux, Python 3.13
- MySQL 8+ en service

### Étapes

```bash
# 1. Base de données
brew install mysql
brew services start mysql

mysql -u root <<'SQL'
CREATE DATABASE IF NOT EXISTS cell_id_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'cellid_app'@'localhost' IDENTIFIED BY 'cellid_app_2026';
GRANT ALL PRIVILEGES ON cell_id_ai.* TO 'cellid_app'@'localhost';
FLUSH PRIVILEGES;
SQL

# 2. Application
cd CELLID-AI
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configuration
cp .env.example .env
# Éditer .env : mettre une SECRET_KEY aléatoire
python -c "import secrets; print(secrets.token_urlsafe(48))"

# 4. Initialisation (tables + fréquences réelles + compte démo)
python scripts/init_db.py

# 5. Lancement
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Ouvrir <http://127.0.0.1:8000> — compte : `demo@cellid.ai` / `demo1234`.

> `./run.sh` automatise les étapes 2 à 5.

### Vérification

```bash
curl -s http://127.0.0.1:8000/health          # {"status":"ok",...}
open http://127.0.0.1:8000/docs               # API documentée
pytest -q tests                               # 28 tests
```

---

## 2. Démonstration à distance (tunnel temporaire)

Aucun compte d'hébergement requis, mais l'URL ne vit que pendant la démonstration.

```bash
brew install cloudflared
# Terminal 1 : l'application
uvicorn app.main:app --host 127.0.0.1 --port 8000
# Terminal 2 : le tunnel
cloudflared tunnel --url http://127.0.0.1:8000
```

Cloudflare affiche une URL `https://xxx.trycloudflare.com` accessible par le jury.
Alternative : `ngrok http 8000`.

---

## 3. Hébergement public permanent

Une URL permanente exige **un compte** (Render, Railway, Fly.io…). L'application est prête :
`Procfile`, `render.yaml`, `Dockerfile` et le dépôt GitHub
<https://github.com/mamadoukolykeita-arch/cellid-ai> sont fournis.

Le schéma est portable **MySQL et PostgreSQL** : `app/config.py` convertit automatiquement
`postgres://…` en `postgresql+psycopg://…`.

### 3.1 Render — Blueprint en un clic (recommandé)

1. Ouvrir <https://render.com/deploy?repo=https://github.com/mamadoukolykeita-arch/cellid-ai>.
2. Se connecter avec GitHub et valider le Blueprint.
3. `render.yaml` crée le service web **et** la base PostgreSQL, génère `SECRET_KEY`, puis lance
   au démarrage `python scripts/init_db.py` (tables + fréquences + compte de démo).
4. Vérifier `https://<service>.onrender.com/health`, puis se connecter avec
   `demo@cellid.ai` / `demo1234`.

> Si l'offre PostgreSQL gratuite n'est pas disponible, créer une base MySQL chez Aiven/Railway
> et renseigner `DATABASE_URL` au format `mysql+pymysql://…`.

### 3.2 Base managée manuelle (MySQL)

1. Créer une base MySQL chez Railway / Aiven / Clever Cloud.
2. Récupérer l'URL de connexion, par exemple :
   `mysql://user:pass@host:3306/defaultdb`
3. La convertir au format SQLAlchemy :
   `mysql+pymysql://user:pass@host:3306/defaultdb?charset=utf8mb4`
4. Initialiser la base **une fois** depuis un poste local :

```bash
export DATABASE_URL="mysql+pymysql://user:pass@host:3306/defaultdb?charset=utf8mb4"
python scripts/init_db.py
```

> Le plan gratuit de Render met le service en veille après inactivité : le premier chargement
> peut prendre 30–60 s. Prévoir un réveil avant la soutenance.

### 3.3 Docker (VPS ou local)

```bash
docker build -t cellid-ai .
docker run -p 8000:8000 --env-file .env cellid-ai
```

Le conteneur lit `DATABASE_URL` : pointer vers un MySQL accessible depuis le conteneur
(`host.docker.internal` sur Mac, IP du serveur en production).

### 3.4 Railway (alternative)

```bash
railway login
railway init
railway add --plugin mysql
railway variables set SECRET_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(48))")
railway up
```

Puis exécuter l'initialisation dans le conteneur :
`railway run python scripts/init_db.py`.

---

## 4. Variables d'environnement

| Variable | Obligatoire | Description |
|---|---|---|
| `SECRET_KEY` | **Oui** (production) | Signature des sessions. Ne jamais committer. |
| `DATABASE_URL` | **Oui** (production) | `mysql+pymysql://user:pass@host:3306/base?charset=utf8mb4` |
| `DEFAULT_POPULATION` | Non | Population par défaut (défaut : Europe norSTR 2023). |
| `DEBUG` | Non | `0` en production. |
| `COOKIE_SECURE` | **Oui** en HTTPS | `1` : cookie de session émis uniquement en HTTPS. |
| `API_TOKEN` | Non | Si renseigné, `/api/analyze` exige `Authorization: Bearer <token>`. |
| `LOGIN_MAX_ATTEMPTS` | Non | Tentatives de connexion par fenêtre (défaut : 20). |
| `LOGIN_WINDOW_SECONDS` | Non | Durée de la fenêtre anti-force brute (défaut : 300 s). |

Sans `DATABASE_URL`, l'application retombe sur la base locale `cell_id_ai`.

---

## 5. Après déploiement — checklist

- [ ] `GET /health` renvoie `200` et `{"status":"ok"}`.
- [ ] Inscription et connexion fonctionnent (cookie de session).
- [ ] `/profiles` liste les profils ; `/api/loci` renvoie 20 loci.
- [ ] Une analyse produit un verdict et un PDF téléchargeable.
- [ ] `SECRET_KEY` n'est pas la valeur d'exemple.
- [ ] Le mot de passe MySQL n'est pas celui de démonstration.
- [ ] Le mot de passe du compte démo a été changé ou le compte supprimé.
- [ ] HTTPS actif (Render/Railway le fournissent).
- [ ] Sauvegarde de la base planifiée (`mysqldump`).

### Sauvegarde / restauration

```bash
mysqldump -u cellid_app -p cell_id_ai > backup_$(date +%F).sql
mysql -u cellid_app -p cell_id_ai < backup_2026-12-11.sql
```

---

## 6. Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `Can't connect to MySQL` | MySQL arrêté / URL erronée | `brew services start mysql`, vérifier `DATABASE_URL` |
| `ModuleNotFoundError: jinja2` | dépendances incomplètes | `pip install -r requirements.txt` |
| Page blanche / 500 | migration de schéma manquante | `python scripts/init_db.py --reset` (⚠️ efface tout) |
| `CSRF token missing` | cookie désactivé | Autoriser les cookies, recharger le formulaire |
| PDF vide | ReportLab absent | `pip install reportlab` |
| Modèle IA absent | fichier `results/*.joblib` non déployé | `python scripts/train_real.py` ou ignorer (le LR reste valide) |

---

## 7. Sécurité en production

- Générer une `SECRET_KEY` unique : `python -c "import secrets;print(secrets.token_urlsafe(48))"`.
- Mettre `COOKIE_SECURE=1` derrière HTTPS (Render/Railway le fournissent).
- Protéger `/api/analyze` avec `API_TOKEN` si l'API ne doit pas être publique.
- Les données sont cloisonnées par compte (profils et analyses) ; l'administrateur voit tout.
- Utiliser un utilisateur MySQL dédié, avec droits limités à la base.
- Servir derrière HTTPS (obligatoire pour des données sensibles).
- Désactiver `--reload` et `DEBUG`.
- Sauvegarder la base avant toute mise à jour.
- Rappel : le projet est **pédagogique**. Ne jamais y charger de données personnelles réelles.
