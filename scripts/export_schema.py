"""Exporte le schéma SQL (MySQL) depuis les modèles SQLAlchemy vers db/schema.sql."""
from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateIndex, CreateTable

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import models  # noqa: F401,E402  (enregistre les tables)
from app.database import Base  # noqa: E402


def main() -> None:
    dialect = mysql.dialect()
    lines = [
        "-- CELL-ID AI — schéma MySQL 8+ (généré depuis les modèles SQLAlchemy)",
        "-- Données synthétiques et fréquences alléliques publiques uniquement.",
        "",
        "CREATE DATABASE IF NOT EXISTS cell_id_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
        "USE cell_id_ai;",
        "",
    ]
    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=dialect)).strip()
        lines.append(ddl + ";")
        for index in table.indexes:
            lines.append(str(CreateIndex(index).compile(dialect=dialect)).strip() + ";")
        lines.append("")
    out = ROOT / "db" / "schema.sql"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Écrit {out} ({len(Base.metadata.sorted_tables)} tables)")


if __name__ == "__main__":
    main()
