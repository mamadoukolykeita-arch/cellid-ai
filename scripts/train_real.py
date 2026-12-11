"""Entraîne le module IA sur les fréquences alléliques RÉELLES.

Europe (EuropaDB 2023) sert à l'entraînement ; la Norvège (NorskDB 2023) sert de
test externe (autre population). Sortie : results/model_rf_real.joblib + metrics_real.json.

Usage : .venv/bin/python scripts/train_real.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cellid.features import FEATURES, featurize  # noqa: E402
from cellid.simulate import CLASSES, make_dataset, sim_a, sim_b  # noqa: E402

from app.services.seed import POPULATIONS, parse_frequency_file  # noqa: E402


def main(n_train: int = 900, n_test: int = 250) -> None:
    t0 = time.time()
    F = parse_frequency_file(POPULATIONS["Europe (norSTR 2023)"])
    FB = parse_frequency_file(POPULATIONS["Norvège (norSTR 2023)"])
    print(f"Chargement : {len(F)} loci Europe, {len(FB)} loci Norvège")

    print("Génération des jeux de données…")
    Xa, ya, _ = featurize(make_dataset(sim_a, F, n_train, 11), F)
    Xat, yat, rat = featurize(make_dataset(sim_a, F, n_test, 12), F)
    Xbt, ybt, rbt = featurize(make_dataset(sim_b, FB, n_test, 13), F)
    print(f"  prêt en {time.time() - t0:.0f} s — {len(ya)} train / {len(ybt)} test externe")

    from cellid.analysis import rule_class

    def ev(y, p):
        return {
            "accuracy": round(accuracy_score(y, p), 4),
            "macro_f1": round(f1_score(y, p, average="macro"), 4),
        }

    out = {
        "donnees": {
            "entrainement": "Europe (norSTR 2023)",
            "test_externe": "Norvège (norSTR 2023)",
            "n_train": len(ya),
            "n_test": len(ybt),
        },
        "regles": {"test_A": ev(yat, [rule_class(r) for r in rat]), "test_B_externe": ev(ybt, [rule_class(r) for r in rbt])},
    }

    models = {
        "Régression logistique": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
        "Forêt aléatoire": RandomForestClassifier(400, random_state=0, n_jobs=-1),
    }
    fitted = {}
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    for name, model in models.items():
        scores = cross_val_score(model, Xa, ya, cv=cv, scoring="accuracy")
        model.fit(Xa, ya)
        fitted[name] = model
        out[name] = {
            "validation_croisée_A": {"moyenne": round(scores.mean(), 4), "écart_type": round(scores.std(), 4)},
            "test_A": ev(yat, model.predict(Xat)),
            "test_B_externe": ev(ybt, model.predict(Xbt)),
        }
        print(f"{name}: A={out[name]['test_A']} B={out[name]['test_B_externe']}")

    rf = fitted["Forêt aléatoire"]
    out["rapport_RF_test_B"] = classification_report(ybt, rf.predict(Xbt), output_dict=True, zero_division=0)
    out["duree_s"] = round(time.time() - t0, 1)

    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    (results / "metrics_real.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    joblib.dump(
        {"model": rf, "features": FEATURES, "classes": [str(c) for c in rf.classes_], "source": "Europe norSTR 2023"},
        results / "model_rf_real.joblib",
    )
    print(json.dumps({k: v for k, v in out.items() if k != "rapport_RF_test_B"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
