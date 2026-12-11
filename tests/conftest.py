"""Configuration pytest : base SQLite isolée, jamais la base MySQL de démo."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DB = ROOT / "test_cellid.db"
if DB.exists():
    DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{DB}"
os.environ["SECRET_KEY"] = "secret-de-test-uniquement"
os.environ["DEFAULT_POPULATION"] = "Europe (norSTR 2023)"
