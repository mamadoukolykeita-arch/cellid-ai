"""Exporte les données scientifiques pour l'application statique (PWA).

Génère dans docs/app/assets/ :
  - frequencies.json : populations norSTR 2023 + statistiques de référence IBS ;
  - demo.json        : profils synthétiques de démonstration ;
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
    for name, filename in POPULATIONS.items():
        freqs = parse_frequency_file(filename)
        freqs = {loc: freqs[loc] for loc in NAMES}
        populations[name] = {
            loc: {str(a): round(float(f), 6) for a, f in sorted(dist.items())}
            for loc, dist in freqs.items()
        }
        m0, sd0 = baseline_ibs(freqs)
        baselines[name] = {"mean_ibs": round(m0, 6), "sd_ibs": round(sd0, 6)}
        print(f"{name}: {len(freqs)} loci, IBS {m0:.3f} ± {sd0:.3f}")

    europe = parse_frequency_file(POPULATIONS["Europe (norSTR 2023)"])
    reference = draw_profile(europe, rng)
    demo = [
        {
            "code": "DEMO-A1",
            "nom": "Sujet A — référence (joue)",
            "tissu": "joue",
            "origine": "synthetique",
            "genotypes": dict(zip(NAMES, reference)),
        },
        {
            "code": "DEMO-A2",
            "nom": "Sujet A — second prélèvement (sang)",
            "tissu": "sang",
            "origine": "synthetique",
            "genotypes": dict(zip(NAMES, reference)),
        },
        {
            "code": "DEMO-B",
            "nom": "Sujet B — joue",
            "tissu": "joue",
            "origine": "synthetique",
            "genotypes": dict(zip(NAMES, draw_profile(europe, rng))),
        },
        {
            "code": "DEMO-ENFANT",
            "nom": "Enfant du sujet A",
            "tissu": "sang",
            "origine": "synthetique",
            "genotypes": dict(zip(NAMES, parent_child(reference, europe, rng))),
        },
        {
            "code": "DEMO-C",
            "nom": "Sujet C — ADN dégradé",
            "tissu": "trace",
            "origine": "synthetique",
            "genotypes": dict(zip(NAMES, degrade(reference, rng))),
        },
        {
            "code": "DEMO-D",
            "nom": "Sujet D — échantillon contaminé",
            "tissu": "trace",
            "origine": "synthetique",
            "genotypes": dict(zip(NAMES, contaminate(reference, europe, rng))),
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

    (OUT / "frequencies.json").write_text(
        json.dumps({"populations": populations, "baselines": baselines}, ensure_ascii=False),
        encoding="utf-8",
    )
    (OUT / "demo.json").write_text(json.dumps(demo, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "model_rf.json").write_text(json.dumps(model, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for name in ("frequencies.json", "demo.json", "model_rf.json"):
        size = (OUT / name).stat().st_size / 1024
        print(f"  {name}: {size:.0f} Ko")


if __name__ == "__main__":
    main()
