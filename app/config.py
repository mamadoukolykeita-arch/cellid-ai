"""Configuration centralisée de la plateforme CELL-ID AI."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _env(key: str, default: str) -> str:
    return os.getenv(key, default)


def _env_bool(key: str, default: str = "0") -> bool:
    return os.getenv(key, default).strip().lower() in {"1", "true", "yes", "on"}


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


def _normalize_database_url(url: str) -> str:
    """Accepte les URL Render/Heroku et choisit le bon pilote SQLAlchemy.

    Render fournit ``postgresql://...`` ; SQLAlchemy a besoin du pilote
    explicite. On ne touche pas aux URL MySQL/SQLite déjà qualifiées.
    """
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


class Settings:
    app_name = "CELL-ID AI"
    app_version = "1.0.1"
    secret_key = _env("SECRET_KEY", "dev-secret-a-changer-en-production")
    database_url = _normalize_database_url(
        _env(
            "DATABASE_URL",
            "mysql+pymysql://cellid_app:cellid_app_2026@127.0.0.1:3306/cell_id_ai?charset=utf8mb4",
        )
    )
    # Population de fréquences utilisée par défaut pour les calculs.
    default_population = _env("DEFAULT_POPULATION", "Mali / Afrique de l'Ouest (Burkina Faso 2024)")
    debug = _env("DEBUG", "0") == "1"
    session_cookie = "cellid_session"
    # En production (HTTPS), passer COOKIE_SECURE=1 pour le cookie de session.
    cookie_secure = _env_bool("COOKIE_SECURE", "0")
    # Si renseigné, /api/analyze exige l'en-tête Authorization: Bearer <token>.
    api_token = _env("API_TOKEN", "")
    # Limitation simple des tentatives de connexion (anti-force brute).
    login_max_attempts = _env_int("LOGIN_MAX_ATTEMPTS", 20)
    login_window_seconds = _env_int("LOGIN_WINDOW_SECONDS", 300)
    # Limite de sécurité : au-delà, on refuse l'import (anti-DoS simple).
    max_profiles = 5000
    max_request_bytes = 1_000_000


settings = Settings()

DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"
TEMPLATES_DIR = BASE_DIR / "app" / "templates"
STATIC_DIR = BASE_DIR / "app" / "static"
