"""Exporte les données scientifiques pour l'application statique (PWA).

Génère dans docs/app/assets/ :
  - frequencies.json : Mali/Afrique de l'Ouest (Burkina Faso 2024), norSTR 2023,
                       statistiques de référence IBS et métadonnées de source ;
  - demo.json        : profils synthétiques de démonstration (contexte malien) ;
  - model_rf.json    : forêt aléatoire exportée pour une inférence en JavaScript.

Usage : .venv/bin/python scripts/export_pwa.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cellid.analysis import baseline_ibs  # noqa: E402
from cellid.loci import NAMES  # noqa: E402
from cellid.simulate import fmt  # noqa: E402

from app.services.seed import POPULATIONS, parse_frequency_file  # noqa: E402

OUT = ROOT / "docs" / "app" / "assets"
OUT.mkdir(parents=True, exist_ok=True)


def draw_profile(freqs, rng):
    out = []
    for loc in NAMES:
        alleles = sorted(freqs[loc])
        p = np.array([freqs[loc][a] for a in alleles], dtype=float)
        p = p / p.sum()
        out.append(fmt(rng.choice(alleles, size=2, p=p)))
    return out


def degrade(profile, rng):
    out = []
    for g in profile:
        a, b = g.split("/")
        u = rng.random()
        if u < 0.06:
            out.append("-")
        elif a != b and u < 0.28:
            out.append(f"{a if rng.random() < 0.5 else b}/-")
        else:
            out.append(g)
    return out


def contaminate(profile, freqs, rng):
    other = draw_profile(freqs, rng)
    merged = []
    for g, h in zip(profile, other):
        alleles = set(g.split("/")) | set(h.split("/"))
        merged.append("/".join(sorted(alleles, key=float)))
    return merged


def parent_child(profile, freqs, rng):
    out = []
    for i, g in enumerate(profile):
        a, b = g.split("/")
        inherited = a if rng.random() < 0.5 else b
        alleles = sorted(freqs[NAMES[i]])
        p = np.array([freqs[NAMES[i]][x] for x in alleles], dtype=float)
        p = p / p.sum()
        other = fmt(rng.choice(alleles, size=1, p=p))
        out.append("/".join(sorted({inherited, other}, key=float)))
    return out


def main() -> None:
    rng = np.random.default_rng(2026)
    populations = {}
    baselines = {}
    parsed = {}
    for name, filename in POPULATIONS.items():
        full = parse_frequency_file(filename)
        freqs = {loc: full[loc] for loc in NAMES if loc in full}
        parsed[name] = freqs
        populations[name] = {
            loc: {str(a): round(float(f), 6) for a, f in sorted(dist.items())}
            for loc, dist in freqs.items()
        }
        m0, sd0 = baseline_ibs(freqs)
        baselines[name] = {"mean_ibs": round(m0, 6), "sd_ibs": round(sd0, 6)}
        print(f"{name}: {len(freqs)} loci, IBS {m0:.3f} ± {sd0:.3f}")

    europe = parsed["Europe (norSTR 2023)"]
    mali_name = next(name for name in POPULATIONS if name.startswith("Mali"))
    mali = parsed[mali_name]
    # Profils de démonstration : tirage dans la référence Mali quand le locus y est
    # disponible, sinon dans la référence européenne. Profils 100 % synthétiques.
    demo_source = {loc: mali.get(loc, europe[loc]) for loc in NAMES}
    reference = draw_profile(demo_source, rng)
    demo = [
        {
            "code": "DEMO-A1",
            "nom": "Aminata Traoré — référence (joue)",
            "tissu": "joue",
            "origine": "Bamako — synthétique",
            "genotypes": dict(zip(NAMES, reference)),
        },
        {
            "code": "DEMO-A2",
            "nom": "Aminata Traoré — second prélèvement (sang)",
            "tissu": "sang",
            "origine": "Bamako — synthétique",
            "genotypes": dict(zip(NAMES, reference)),
        },
        {
            "code": "DEMO-B",
            "nom": "Moussa Keïta — joue",
            "tissu": "joue",
            "origine": "Ségou — synthétique",
            "genotypes": dict(zip(NAMES, draw_profile(demo_source, rng))),
        },
        {
            "code": "DEMO-ENFANT",
            "nom": "Enfant d'Aminata Traoré",
            "tissu": "sang",
            "origine": "Bamako — synthétique",
            "genotypes": dict(zip(NAMES, parent_child(reference, demo_source, rng))),
        },
        {
            "code": "DEMO-C",
            "nom": "Fatoumata Diallo — ADN dégradé",
            "tissu": "trace",
            "origine": "Mopti — synthétique",
            "genotypes": dict(zip(NAMES, degrade(reference, rng))),
        },
        {
            "code": "DEMO-D",
            "nom": "Ibrahim Touré — échantillon contaminé",
            "tissu": "trace",
            "origine": "Sikasso — synthétique",
            "genotypes": dict(zip(NAMES, contaminate(reference, demo_source, rng))),
        },
    ]

    bundle = joblib.load(ROOT / "results" / "model_rf_real.joblib")
    forest = bundle["model"]
    trees = []
    for estimator in forest.estimators_:
        t = estimator.tree_
        trees.append(
            {
                "f": t.feature.astype(int).tolist(),
                "t": [float(x) for x in t.threshold],
                "l": t.children_left.astype(int).tolist(),
                "r": t.children_right.astype(int).tolist(),
                "v": [[float(c) for c in row] for row in t.value.reshape(t.node_count, -1)],
            }
        )
    model = {
        "features": list(bundle["features"]),
        "classes": [str(c) for c in bundle["classes"]],
        "n_estimators": len(trees),
        "trees": trees,
    }

    meta = {
        "theta_default": 0.01,
        "mutation_rate": 0.002,
        "populations": {
            mali_name: {
                "source": "Zeye et al. 2024, Scientific Reports 14: 7369",
                "doi": "10.1038/s41598-024-58179-4",
                "echantillon": "396 individus non apparentés, Burkina Faso",
                "loci_disponibles": len(mali),
                "note": (
                    "Référence ouest-africaine utilisée comme substitut pour le Mali : "
                    "aucune table autosomal STR publiée pour le Mali n'a été identifiée. "
                    "Loci absents (D1S1656, D10S1248, D22S1045) exclus du calcul."
                ),
            },
            "Europe (norSTR 2023)": {
                "source": "norSTR v2023 (CRAN), EuropaDB",
                "loci_disponibles": len(europe),
                "note": "Population de comparaison et d'entraînement du module IA.",
            },
            "Norvège (norSTR 2023)": {
                "source": "norSTR v2023 (CRAN), NorskDB",
                "loci_disponibles": len(parsed["Norvège (norSTR 2023)"]),
                "note": "Test externe du module IA (autre population européenne).",
            },
        },
    }

    (OUT / "frequencies.json").write_text(
        json.dumps({"populations": populations, "baselines": baselines, "meta": meta}, ensure_ascii=False),
        encoding="utf-8",
    )
    (OUT / "demo.json").write_text(json.dumps(demo, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "model_rf.json").write_text(json.dumps(model, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for name in ("frequencies.json", "demo.json", "model_rf.json"):
        size = (OUT / name).stat().st_size / 1024
        print(f"  {name}: {size:.0f} Ko")


if __name__ == "__main__":
    main()
