"""Remplissage de la base : loci, fréquences réelles, compte et profils de démo."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from cellid.loci import LOCI, NAMES

from ..config import DATA_DIR
from ..models import (
    Echantillon,
    FrequenceAllelique,
    Genotype,
    Individu,
    Locus,
    Profil,
    Utilisateur,
)
from ..security import hash_password
from .frequencies import load_frequencies

POPULATIONS = {
    "Mali / Afrique de l'Ouest (Burkina Faso 2024)": DATA_DIR / "BurkinaFaso_WestAfrica_2024.txt",
    "Europe (norSTR 2023)": DATA_DIR / "EuropaDB_v2023.txt",
    "Norvège (norSTR 2023)": DATA_DIR / "NorskDB_v2023.txt",
}
SOURCE = "norSTR v2023 (CRAN) ; Zeye et al. 2024, Sci Rep (Burkina Faso)"
DEMO_EMAIL = "demo@cellid.ai"
DEMO_PASSWORD = "demo1234"

_CHROM = {name: chrom for name, chrom, _, _ in LOCI}


def parse_frequency_file(path: Path) -> dict[str, dict[float, float]]:
    out: dict[str, dict[float, float]] = {}
    current = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = re.split(r"\s+", line)
        if len(parts) < 2:
            current = parts[0]
            out.setdefault(current, {})
            continue
        if current is None:
            continue
        try:
            out[current][float(parts[0])] = float(parts[1])
        except ValueError:
            current = parts[0]
            out.setdefault(current, {})
    return out


def seed_loci_and_frequencies(db: Session) -> None:
    existing = {l.nom: l for l in db.scalars(select(Locus)).all()}
    for pop_name, path in POPULATIONS.items():
        if not path.exists():
            continue
        data = parse_frequency_file(path)
        for locus_name in NAMES:
            if locus_name not in data:
                continue
            alleles = sorted(data[locus_name])
            loc = existing.get(locus_name)
            if loc is None:
                loc = Locus(
                    nom=locus_name,
                    chromosome=_CHROM.get(locus_name, 0),
                    allele_min=alleles[0],
                    allele_max=alleles[-1],
                )
                db.add(loc)
                db.flush()
                existing[locus_name] = loc
            else:
                loc.allele_min = min(float(loc.allele_min), alleles[0])
                loc.allele_max = max(float(loc.allele_max), alleles[-1])
            for allele in alleles:
                freq = data[locus_name][allele]
                q = select(FrequenceAllelique).where(
                    FrequenceAllelique.locus_id == loc.id,
                    FrequenceAllelique.allele == allele,
                    FrequenceAllelique.population == pop_name,
                )
                if db.scalar(q) is None:
                    db.add(
                        FrequenceAllelique(
                            locus_id=loc.id,
                            allele=allele,
                            frequence=freq,
                            population=pop_name,
                            source=SOURCE,
                        )
                    )
    db.commit()


def parse_profile_string(text: str) -> tuple[float | None, float | None, str, str]:
    """Retourne (allele1, allele2, statut, raw normalisé)."""
    text = (text or "").strip()
    tokens = [t for t in re.split(r"[/,;\s]+", text) if t]
    nums = [float(t) for t in tokens if re.fullmatch(r"\d+(\.\d+)?", t)]
    missing = any(t in ("-", "?", "0") for t in tokens)
    if not nums:
        return None, None, "echec", "-"
    if len(nums) == 1:
        if missing:
            return nums[0], None, "allele_manquant", f"{_f(nums[0])}/-"
        return nums[0], nums[0], "complet", f"{_f(nums[0])}/{_f(nums[0])}"
    statut = "mixte" if len(nums) > 2 else "complet"
    raw = "/".join(_f(n) for n in nums)
    return nums[0], nums[1], statut, raw


def _f(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


def create_profile(
    db: Session,
    *,
    code_anonyme: str,
    nom: str,
    type_tissu: str,
    genotypes: dict[str, str],
    user_id: int | None = None,
    origine: str = "synthetique",
) -> Profil:
    individu = db.scalar(select(Individu).where(Individu.code_anonyme == code_anonyme))
    if individu is None:
        individu = Individu(code_anonyme=code_anonyme, origine_donnees=origine)
        db.add(individu)
        db.flush()
    echantillon = Echantillon(individu_id=individu.id, type_tissu=type_tissu)
    db.add(echantillon)
    db.flush()
    profil = Profil(echantillon_id=echantillon.id, nom=nom, importe_par=user_id)
    db.add(profil)
    db.flush()

    loci = {l.nom: l for l in db.scalars(select(Locus)).all()}
    read = 0
    for locus_name in NAMES:
        text = genotypes.get(locus_name, "-")
        a1, a2, statut, raw = parse_profile_string(text)
        if a1 is not None or a2 is not None:
            read += 1
        db.add(
            Genotype(
                profil_id=profil.id,
                locus_id=loci[locus_name].id,
                allele1=a1,
                allele2=a2,
                raw=raw,
                statut=statut,
            )
        )
    profil.qualite = round(100.0 * read / len(NAMES), 2)
    db.commit()
    db.refresh(profil)
    return profil


# ---------------------------------------------------------------------------
# Profils de démonstration générés à partir des fréquences réelles
# ---------------------------------------------------------------------------
def _pick(dist: dict[float, float], rng) -> float:
    al = np.array(sorted(dist))
    p = np.array([dist[a] for a in al])
    return float(rng.choice(al, p=p / p.sum()))


def _draw(freqs: dict[str, dict[float, float]], rng) -> list[tuple[float, float]]:
    return [(_pick(freqs[l], rng), _pick(freqs[l], rng)) for l in NAMES]


def _fmt(g: tuple[float, float]) -> str:
    return f"{_f(g[0])}/{_f(g[1])}"


def _as_dict(g: list[tuple[float, float]]) -> dict[str, str]:
    return {loc: _fmt(g[i]) for i, loc in enumerate(NAMES)}


def seed_demo_profiles(db: Session, user: Utilisateur) -> None:
    if db.scalar(select(Profil).limit(1)) is not None:
        return
    freqs = load_frequencies(db, "Europe (norSTR 2023)")
    rng = np.random.default_rng(2026)

    A = _draw(freqs, rng)
    Bdiff = _draw(freqs, rng)
    child = [(_pick(freqs[NAMES[i]], rng), A[i][int(rng.integers(2))]) for i in range(len(NAMES))]
    C = _draw(freqs, rng)
    contaminated = []
    for a, c in zip(A, C):
        contaminated.append("/".join(_f(x) for x in sorted({a[0], a[1], c[0], c[1]})))
    degraded = []
    for g in A:
        u = rng.random()
        if u < 0.10:
            degraded.append("-")
        elif u < 0.35:
            degraded.append(f"{_f(g[int(rng.integers(2))])}/-")
        else:
            degraded.append(_fmt(g))

    create_profile(
        db,
        code_anonyme="DEMO-A",
        nom="Sujet A — référence (joue)",
        type_tissu="joue",
        genotypes=_as_dict(A),
        user_id=user.id,
    )
    create_profile(
        db,
        code_anonyme="DEMO-A",
        nom="Sujet A — second prélèvement (sang)",
        type_tissu="sang",
        genotypes=_as_dict(A),
        user_id=user.id,
    )
    create_profile(
        db,
        code_anonyme="DEMO-B",
        nom="Sujet B — joue",
        type_tissu="joue",
        genotypes=_as_dict(Bdiff),
        user_id=user.id,
    )
    create_profile(
        db,
        code_anonyme="DEMO-ENFANT",
        nom="Enfant du sujet A",
        type_tissu="joue",
        genotypes=_as_dict(child),
        user_id=user.id,
    )
    create_profile(
        db,
        code_anonyme="DEMO-C",
        nom="Sujet C — ADN dégradé",
        type_tissu="cheveu",
        genotypes=dict(zip(NAMES, degraded)),
        user_id=user.id,
    )
    create_profile(
        db,
        code_anonyme="DEMO-D",
        nom="Sujet D — échantillon contaminé",
        type_tissu="salive",
        genotypes=dict(zip(NAMES, contaminated)),
        user_id=user.id,
    )

    # Même personne que A, avec une mutation sur un seul locus.
    mutated = [list(g) for g in A]
    k = int(rng.integers(len(NAMES)))
    mutated[k][int(rng.integers(2))] += float(rng.choice([-1, 1]))
    create_profile(
        db,
        code_anonyme="DEMO-MUT",
        nom="Sujet A — mutation sur un locus",
        type_tissu="joue",
        genotypes=_as_dict([tuple(g) for g in mutated]),
        user_id=user.id,
    )


def seed_all(db: Session) -> dict:
    seed_loci_and_frequencies(db)
    user = db.scalar(select(Utilisateur).where(Utilisateur.email == DEMO_EMAIL))
    if user is None:
        user = Utilisateur(
            nom="Compte de démonstration",
            email=DEMO_EMAIL,
            mot_de_passe_hash=hash_password(DEMO_PASSWORD),
            role="administrateur",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    seed_demo_profiles(db, user)
    return {"email": DEMO_EMAIL, "password": DEMO_PASSWORD, "user_id": user.id}
