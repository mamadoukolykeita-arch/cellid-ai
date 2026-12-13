"""Vérifie les données exportées pour la PWA et la fidélité du moteur JavaScript.

Le test compare le portage JS (`docs/app/assets/core.js`) au moteur Python sur des
profils aléatoires, pour la référence Mali/Afrique de l'Ouest et pour l'Europe.
Il est ignoré si Node.js n'est pas disponible.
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

MALI = "Mali / Afrique de l'Ouest (Burkina Faso 2024)"
EUROPE = "Europe (norSTR 2023)"
NORWAY = "Norvège (norSTR 2023)"
MALI_LOCI = set(NAMES) - {"D1S1656", "D10S1248", "D22S1045"}


@pytest.fixture(scope="module")
def assets():
    frequencies = json.loads((ASSETS / "frequencies.json").read_text(encoding="utf-8"))
    demo = json.loads((ASSETS / "demo.json").read_text(encoding="utf-8"))
    model = json.loads((ASSETS / "model_rf.json").read_text(encoding="utf-8"))
    return frequencies, demo, model


def test_pwa_assets_are_complete(assets):
    frequencies, demo, model = assets
    assert set(frequencies["populations"]) == {MALI, EUROPE, NORWAY}
    assert set(frequencies["populations"][MALI]) == MALI_LOCI
    assert set(frequencies["populations"][EUROPE]) == set(NAMES)
    assert set(frequencies["populations"][NORWAY]) == set(NAMES)
    for population in frequencies["populations"].values():
        for locus, dist in population.items():
            assert len(dist) >= 5, locus
            assert abs(sum(dist.values()) - 1.0) < 1e-4, locus
    assert frequencies["meta"]["populations"][MALI]["loci_disponibles"] == 17
    assert len(demo) == 6
    assert all(set(profile["genotypes"]) == set(NAMES) for profile in demo)
    assert all("synthétique" in profile["origine"] for profile in demo)
    assert model["n_estimators"] == 400
    assert len(model["trees"]) == 400
    assert set(model["classes"]) == {
        "contaminated", "degraded", "different", "mutation", "parent_child", "same"
    }


def test_pwa_loci_absents_sont_exclus():
    """Un locus absent de la table de population doit être « sans donnée », pas imputé."""
    frequencies = json.loads((ASSETS / "frequencies.json").read_text(encoding="utf-8"))
    population = frequencies["populations"][MALI]
    freqs = {loc: {float(a): f for a, f in dist.items()} for loc, dist in population.items()}
    profile = [
        f"{sorted(freqs[loc])[0]}/{sorted(freqs[loc])[0]}" if loc in freqs else "10/10"
        for loc in NAMES
    ]
    result = compare(profile, profile, freqs)
    assert result["n"] == 17
    assert result["nodata"] == 3
    rows = {row["locus"]: row for row in result["rows"]}
    for locus in ("D1S1656", "D10S1248", "D22S1045"):
        assert rows[locus]["status"] == "nodata"
        assert rows[locus]["log10_lr"] == 0


def test_version_pwa_et_bureau_alignees():
    """La version affichée, le cache et le paquet desktop doivent rester synchrones."""
    app_js = (ASSETS / "app.js").read_text(encoding="utf-8")
    index = (ROOT / "docs" / "app" / "index.html").read_text(encoding="utf-8")
    service_worker = (ROOT / "docs" / "app" / "sw.js").read_text(encoding="utf-8")
    manifest = json.loads((ROOT / "docs" / "app" / "manifest.webmanifest").read_text(encoding="utf-8"))
    package = json.loads((ROOT / "desktop" / "package.json").read_text(encoding="utf-8"))
    assert 'APP_VERSION = "2.0.2"' in app_js
    assert 'id="app-version">2.0.2<' in index
    assert 'cellid-ai-v2.0.2' in service_worker
    assert manifest["theme_color"] == "#0a100e"
    assert manifest["background_color"] == "#0a100e"
    assert package["version"] == "2.0.2"
    assert 'href="#/lab"' in index


def test_pwa_installable_multiplateforme():
    """La PWA doit être installable sur Mac, Windows/Linux, Android et iPhone."""
    manifest = json.loads((ROOT / "docs" / "app" / "manifest.webmanifest").read_text(encoding="utf-8"))
    index = (ROOT / "docs" / "app" / "index.html").read_text(encoding="utf-8")
    app_js = (ASSETS / "app.js").read_text(encoding="utf-8")
    css = (ASSETS / "app.css").read_text(encoding="utf-8")
    assert manifest["display"] == "standalone"
    assert manifest["id"] == "./"
    assert manifest["start_url"] == "./"
    assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])
    assert 'rel="apple-touch-icon"' in index
    assert 'apple-mobile-web-app-capable' in index
    assert 'viewport-fit=cover' in index
    assert 'id="install-app"' in index
    assert 'id="install-modal"' in index
    for needle in ("beforeinstallprompt", "installSteps", "isIOS", "isAndroid", "isStandalone"):
        assert needle in app_js
    for needle in ("safe-area-inset-bottom", "safe-area-inset-top", "100dvh", "pointer: coarse"):
        assert needle in css


def test_paquet_windows_portable():
    """L'archive Windows doit être reproductible depuis macOS, avec icône et métadonnées."""
    script = (ROOT / "desktop" / "scripts" / "build-windows.sh").read_text(encoding="utf-8")
    package = json.loads((ROOT / "desktop" / "package.json").read_text(encoding="utf-8"))
    assert "--platform=win32" in script
    assert "--arch=" in script
    assert "--icon=build/icon" in script
    assert "--app-version=2.0.2" in script
    assert (ROOT / "desktop" / "build" / "icon.ico").is_file()
    assert package["scripts"]["package:win"] == "bash scripts/build-windows.sh"


def test_pwa_demarrage_base_vierge():
    """Aucun profil ne doit être créé automatiquement : la démonstration est facultative."""
    app_js = (ASSETS / "app.js").read_text(encoding="utf-8")
    assert "seedDemo" not in app_js
    assert "loadDemoProfiles" in app_js
    assert "purgeDemoStore" in app_js
    assert "cleanup2" in app_js
    assert 'return { v: 2, seeded: false, cleanup2: true, profiles: [], analyses: [] };' in app_js
    assert "Charger la démonstration" in app_js
    assert "Base vierge" in app_js


@pytest.mark.skipif(NODE is None, reason="Node.js requis pour vérifier le moteur JS")
def test_javascript_robustness_helpers(assets):
    """θ et jackknife doivent produire des séries complètes et numériques."""
    frequencies, _, _ = assets
    population = frequencies["populations"][MALI]
    baseline = frequencies["baselines"][MALI]
    payload = {"freqs": population, "baseline": baseline, "core": str(ASSETS / "core.js")}
    script = """
const fs = require('fs');
const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
require(payload.core);
const C = globalThis.CellID;
const freqs = C.prepareFreqs(payload.freqs);
const alleles = (loc) => Object.keys(freqs[loc]).map(Number).sort((a, b) => a - b);
const profile = C.NAMES.map((loc) => freqs[loc]
  ? `${alleles(loc)[0]}/${alleles(loc)[1]}` : '10/10');
const sweep = C.sweepTheta(profile, profile, freqs, payload.baseline, [0, 0.01, 0.02, 0.03]);
const loo = C.leaveOneOut(profile, profile, freqs, payload.baseline, 0.01);
process.stdout.write(JSON.stringify({ sweep, loo }));
"""
    completed = subprocess.run(
        [NODE, "-e", script],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    data = json.loads(completed.stdout)
    assert [round(item["theta"], 3) for item in data["sweep"]] == [0, 0.01, 0.02, 0.03]
    assert all(isinstance(item["log10_lr"], (int, float)) for item in data["sweep"])
    assert all(item["verdict"] == "strong" for item in data["sweep"])
    assert len(data["loo"]) == 17
    assert all(isinstance(item["log10_lr"], (int, float)) for item in data["loo"])


@pytest.mark.skipif(NODE is None, reason="Node.js requis pour vérifier le moteur JS")
@pytest.mark.parametrize("population_name", [MALI, EUROPE])
def test_javascript_engine_matches_python(assets, tmp_path, population_name):
    frequencies, _, _ = assets
    population = frequencies["populations"][population_name]
    freqs = {loc: {float(a): f for a, f in dist.items()} for loc, dist in population.items()}
    baseline = frequencies["baselines"][population_name]

    rng = random.Random(1234)
    cases = []
    for _ in range(12):
        a = [f"{rng.choice(sorted(freqs[loc]))}/{rng.choice(sorted(freqs[loc]))}" if loc in freqs else "10/10" for loc in NAMES]
        b = [f"{rng.choice(sorted(freqs[loc]))}/{rng.choice(sorted(freqs[loc]))}" if loc in freqs else "10/10" for loc in NAMES]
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
