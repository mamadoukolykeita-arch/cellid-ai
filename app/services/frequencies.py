"""Chargement des fréquences alléliques réelles depuis la base.

Source : EuropaDB v2023 et NorskDB v2023 du package norSTR (CRAN), dérivées de
bases européennes publiées. Les fichiers bruts sont dans data/.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import FrequenceAllelique, Locus


def load_frequencies(db: Session, population: str | None = None) -> dict[str, dict[float, float]]:
    """Retourne {locus: {allèle: fréquence}} pour une population donnée."""
    population = population or settings.default_population
    rows = db.execute(
        select(Locus.nom, FrequenceAllelique.allele, FrequenceAllelique.frequence)
        .join(FrequenceAllelique, FrequenceAllelique.locus_id == Locus.id)
        .where(FrequenceAllelique.population == population)
    ).all()
    freqs: dict[str, dict[float, float]] = {}
    for nom, allele, freq in rows:
        freqs.setdefault(nom, {})[float(allele)] = float(freq)
    return freqs


def available_populations(db: Session) -> list[str]:
    return list(db.scalars(select(FrequenceAllelique.population).distinct()).all())


def dataset_summary(db: Session) -> dict:
    return {
        "populations": available_populations(db),
        "nb_frequences": db.query(FrequenceAllelique).count(),
        "nb_loci": db.query(Locus).count(),
    }
