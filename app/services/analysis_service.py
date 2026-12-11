"""Service d'analyse : relie la base de données au cœur bio-informatique."""
from __future__ import annotations

import logging
from decimal import Decimal
from functools import lru_cache

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from cellid.analysis import VERDICT_FR, compare, parse
from cellid.features import FEATURES, vector
from cellid.loci import NAMES
from cellid.simulate import LABEL_FR

from ..config import RESULTS_DIR
from ..models import Analyse, Anomalie, Genotype, Locus, Profil, ResultatLocus
from .frequencies import load_frequencies

logger = logging.getLogger(__name__)

# Cache process : on garde la MÊME instance de dict pour que le cache id() de
# baseline_ibs reste valide et ne soit jamais garbage-collecté.
_FREQ_CACHE: dict[str, dict[str, dict[float, float]]] = {}


@lru_cache(maxsize=1)
def _ia_bundle():
    """Charge le modèle IA (réel si disponible, sinon le modèle historique)."""
    import joblib

    for name in ("model_rf_real.joblib", "model_rf.joblib"):
        path = RESULTS_DIR / name
        if not path.exists():
            continue
        try:
            bundle = joblib.load(path)
            if list(bundle.get("features", [])) != list(FEATURES):
                logger.warning("Modèle %s ignoré : variables incompatibles.", name)
                continue
            return bundle
        except Exception as exc:  # pragma: no cover - dépend de l'environnement
            logger.warning("Impossible de charger %s : %s", name, exc)
    return None


def predict_ia(res: dict) -> tuple[str | None, float | None]:
    bundle = _ia_bundle()
    if bundle is None:
        return None, None
    x = np.array([vector(res)], dtype=float)
    model = bundle["model"]
    proba = model.predict_proba(x)[0]
    idx = int(np.argmax(proba))
    return str(model.classes_[idx]), round(float(proba[idx]) * 100, 2)

STATUS_MAP = {
    "match": "concordant",
    "partial": "compatible",
    "mismatch": "divergent",
    "mixture": "mixte",
    "nodata": "sans_donnee",
}

VERDICT_COLORS = {
    "strong": "success",
    "probable": "info",
    "one_divergence": "warning",
    "kinship": "primary",
    "exclusion": "danger",
    "mixed": "warning",
    "insufficient": "secondary",
}


def get_freqs(db: Session, population: str) -> dict[str, dict[float, float]]:
    if population not in _FREQ_CACHE:
        _FREQ_CACHE[population] = load_frequencies(db, population)
    return _FREQ_CACHE[population]


def profile_genotypes(profil: Profil) -> dict[str, str]:
    """Reconstruit {locus: "13/15"} à partir des lignes genotype."""
    out: dict[str, str] = {}
    for gt in profil.genotypes:
        nom = gt.locus.nom
        if gt.raw:
            out[nom] = gt.raw
            continue
        a1, a2 = gt.allele1, gt.allele2
        if a1 is None and a2 is None:
            out[nom] = "-"
        elif a1 is None or a2 is None:
            val = a1 if a1 is not None else a2
            out[nom] = f"{fmt_allele(val)}/-"
        else:
            out[nom] = f"{fmt_allele(a1)}/{fmt_allele(a2)}"
    return out


def fmt_allele(value) -> str:
    if value is None:
        return "-"
    f = float(value)
    return str(int(f)) if f.is_integer() else f"{f:g}"


def profile_vector(profil: Profil) -> list[str]:
    gt = profile_genotypes(profil)
    return [gt.get(loc, "-") for loc in NAMES]


def profile_quality(profil: Profil) -> float:
    read = sum(1 for g in profil.genotypes if g.allele1 is not None or g.allele2 is not None)
    return round(100.0 * read / len(NAMES), 1)


def run_analysis(db: Session, profil_a: Profil, profil_b: Profil, user_id: int | None, population: str) -> Analyse:
    freqs = get_freqs(db, population)
    A = profile_vector(profil_a)
    B = profile_vector(profil_b)
    res = compare(A, B, freqs)
    classe_ia, confiance_ia = predict_ia(res)

    analyse = Analyse(
        profil_a_id=profil_a.id,
        profil_b_id=profil_b.id,
        utilisateur_id=user_id,
        loci_compares=res["n"],
        divergences=res["mismatch"],
        log10_lr=Decimal(str(round(res["log10_lr"], 4))),
        probabilite_posteriori=(
            Decimal(str(round(res["posterior_pct"], 4))) if res["posterior_pct"] is not None else None
        ),
        verdict=res["verdict"],
        verdict_libelle=VERDICT_FR.get(res["verdict"], res["verdict"]),
        classe_ia=classe_ia,
        confiance_ia=Decimal(str(confiance_ia)) if confiance_ia is not None else None,
        population=population,
    )
    db.add(analyse)
    db.flush()

    locus_by_name = {l.nom: l for l in db.scalars(select(Locus)).all()}
    for row in res["rows"]:
        loc = locus_by_name[row["locus"]]
        db.add(
            ResultatLocus(
                analyse_id=analyse.id,
                locus_id=loc.id,
                statut=STATUS_MAP.get(row["status"], "sans_donnee"),
                allele_a=str(row["A"]),
                allele_b=str(row["B"]),
                log10_lr=Decimal(str(round(row["log10_lr"], 4))),
            )
        )

    _add_anomalies(analyse, res)
    db.commit()
    db.refresh(analyse)
    return analyse


def _add_anomalies(analyse: Analyse, res: dict) -> None:
    if res["dropout_rate"] > 0.2:
        analyse.anomalies.append(
            Anomalie(
                type="perte_allele",
                gravite="attention",
                message=(
                    f"Taux d'allèles manquants élevé ({res['dropout_rate']*100:.1f} % des loci) : "
                    "dégradation probable de l'ADN."
                ),
            )
        )
    if res["mixture"] > 0:
        analyse.anomalies.append(
            Anomalie(
                type="melange",
                gravite="critique" if res["mixture"] >= 0.3 * max(1, res["n"]) else "attention",
                message=f"{res['mixture']} locus/loci présentent plus de deux allèles : mélange ou contamination.",
            )
        )
    if res["mismatch"] > 0:
        analyse.anomalies.append(
            Anomalie(
                type="divergence",
                gravite="critique" if res["mismatch"] >= 2 else "attention",
                message=f"{res['mismatch']} locus/loci divergents par rapport à une origine commune.",
            )
        )
    if res["verdict"] == "kinship":
        analyse.anomalies.append(
            Anomalie(
                type="parente",
                gravite="info",
                message="Profil compatible avec un lien de parenté du premier degré (parent-enfant).",
            )
        )
    if res["verdict"] == "insufficient":
        analyse.anomalies.append(
            Anomalie(
                type="donnees_insuffisantes",
                gravite="critique",
                message=f"Seulement {res['n']} locus exploitable(s) : conclusion impossible.",
            )
        )


def load_analysis(db: Session, analyse_id: int) -> Analyse | None:
    return db.scalar(
        select(Analyse)
        .options(
            selectinload(Analyse.resultats).selectinload(ResultatLocus.locus),
            selectinload(Analyse.anomalies),
            selectinload(Analyse.profil_a),
            selectinload(Analyse.profil_b),
        )
        .where(Analyse.id == analyse_id)
    )
