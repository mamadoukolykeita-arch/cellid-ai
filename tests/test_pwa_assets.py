"""Vérifie les données exportées pour la PWA et la fidélité du moteur JavaScript.

Le test compare le portage JS (`docs/app/assets/core.js`) au moteur Python sur des
profils aléatoires. Il est ignoré si Node.js n'est pas disponible.
"""
from __future__ import annotations

import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from cellid.analysis import compare
from cellid.loci import NAMES

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "app" / "assets"
NODE = shutil.which("node")


@pytest.fixture(scope="module")
def assets():
    frequencies = json.loads((ASSETS / "frequencies.json").read_text(encoding="utf-8"))
    demo = json.loads((ASSETS / "demo.json").read_text(encoding="utf-8"))
    model = json.loads((ASSETS / "model_rf.json").read_text(encoding="utf-8"))
    return frequencies, demo, model


def test_pwa_assets_are_complete(assets):
    frequencies, demo, model = assets
    assert set(frequencies["populations"]) == {
        "Europe (norSTR 2023)",
        "Norvège (norSTR 2023)",
    }
    for population in frequencies["populations"].values():
        assert set(population) == set(NAMES)
        assert all(len(dist) >= 5 for dist in population.values())
    assert len(demo) == 6
    assert all(set(profile["genotypes"]) == set(NAMES) for profile in demo)
    assert model["n_estimators"] == 400
    assert len(model["trees"]) == 400
    assert set(model["classes"]) == {
        "contaminated", "degraded", "different", "mutation", "parent_child", "same"
    }


@pytest.mark.skipif(NODE is None, reason="Node.js requis pour vérifier le moteur JS")
def test_javascript_engine_matches_python(assets, tmp_path):
    frequencies, _, _ = assets
    population = frequencies["populations"]["Europe (norSTR 2023)"]
    freqs = {loc: {float(a): f for a, f in dist.items()} for loc, dist in population.items()}
    baseline = frequencies["baselines"]["Europe (norSTR 2023)"]

    rng = random.Random(1234)
    cases = []
    for _ in range(12):
        a = [f"{rng.choice(sorted(freqs[loc]))}/{rng.choice(sorted(freqs[loc]))}" for loc in NAMES]
        b = [f"{rng.choice(sorted(freqs[loc]))}/{rng.choice(sorted(freqs[loc]))}" for loc in NAMES]
        if rng.random() < 0.3:
            b = [value if rng.random() > 0.15 else "-" for value in a]
        cases.append({"a": a, "b": b})

    expected = []
    for case in cases:
        result = compare(case["a"], case["b"], freqs)
        expected.append(
            {
                "log10_lr": result["log10_lr"],
                "verdict": result["verdict"],
                "n": result["n"],
                "mismatch": result["mismatch"],
            }
        )

    payload = {
        "cases": cases,
        "freqs": population,
        "baseline": baseline,
        "core": str(ASSETS / "core.js"),
    }
    script = """
const fs = require('fs');
const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
require(payload.core);
const C = globalThis.CellID;
const freqs = C.prepareFreqs(payload.freqs);
const out = payload.cases.map((c) => {
  const r = C.compare(c.a, c.b, freqs, payload.baseline);
  return { log10_lr: r.log10_lr, verdict: r.verdict, n: r.n, mismatch: r.mismatch };
});
process.stdout.write(JSON.stringify(out));
"""
    completed = subprocess.run(
        [NODE, "-e", script],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    actual = json.loads(completed.stdout)
    assert len(actual) == len(expected)
    for got, want in zip(actual, expected):
        assert got["verdict"] == want["verdict"]
        assert got["n"] == want["n"]
        assert got["mismatch"] == want["mismatch"]
        assert abs(got["log10_lr"] - want["log10_lr"]) < 1e-9
