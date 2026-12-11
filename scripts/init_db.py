"""Initialise la base : tables + fréquences réelles + compte et profils de démo.

Usage :
  .venv/bin/python scripts/init_db.py           # crée ce qui manque
  .venv/bin/python scripts/init_db.py --reset   # SUPPRIME et recrée tout
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.services.frequencies import dataset_summary  # noqa: E402
from app.services.seed import seed_all  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Supprime toutes les tables avant de recréer.")
    args = parser.parse_args()
    if args.reset:
        print("Suppression des tables…")
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        info = seed_all(db)
        summary = dataset_summary(db)
    print("Base prête.")
    print(f"  Loci : {summary['nb_loci']} | Fréquences : {summary['nb_frequences']}")
    print(f"  Populations : {', '.join(summary['populations'])}")
    print(f"  Compte démo : {info['email']} / {info['password']}")


if __name__ == "__main__":
    main()
