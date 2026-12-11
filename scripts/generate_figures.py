"""Génère les figures du mémoire de soutenance.

Usage : .venv/bin/python scripts/generate_figures.py
Sortie : docs/figures/*.png
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

GREEN = "#0F7B5F"
DARK = "#0B1F1A"
MUTED = "#6B7F79"
LIGHT = "#EEF6F3"
LINE = "#DCE7E3"
RED = "#B3453B"
AMBER = "#C98A1B"
BLUE = "#3B6EA5"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": "#DCE7E3",
    "axes.labelcolor": DARK,
    "xtick.color": DARK,
    "ytick.color": DARK,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlecolor": DARK,
    "figure.facecolor": "white",
})


def fig_ia() -> None:
    metrics = json.loads((ROOT / "results" / "metrics_real.json").read_text(encoding="utf-8"))
    labels = ["Règles", "Régression\nlogistique", "Forêt\naléatoire"]
    internal = [metrics["regles"]["test_A"]["accuracy"] * 100,
                metrics["Régression logistique"]["test_A"]["accuracy"] * 100,
                metrics["Forêt aléatoire"]["test_A"]["accuracy"] * 100]
    external = [metrics["regles"]["test_B_externe"]["accuracy"] * 100,
                metrics["Régression logistique"]["test_B_externe"]["accuracy"] * 100,
                metrics["Forêt aléatoire"]["test_B_externe"]["accuracy"] * 100]

    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    b1 = ax.bar(x - 0.19, internal, 0.36, label="Test interne (Europe)", color=GREEN)
    b2 = ax.bar(x + 0.19, external, 0.36, label="Test externe (Norvège)", color=BLUE)
    for bars in (b1, b2):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.7,
                    f"{bar.get_height():.1f}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(80, 102)
    ax.set_ylabel("Exactitude (%)")
    ax.set_xticks(x, labels)
    ax.set_title("Module IA : exactitude en test interne et externe")
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E8EFEC", linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "fig_ia.png", dpi=200)
    plt.close(fig)


def fig_lr() -> None:
    from app.database import SessionLocal
    from app.models import Profil
    from app.services.analysis_service import get_freqs, profile_vector
    from cellid.analysis import compare

    db = SessionLocal()
    profils = {p.id: p for p in db.query(Profil).all()}
    rows = []
    for pid in sorted(profils):
        if pid == 1:
            continue
        res = compare(profile_vector(profils[1]), profile_vector(profils[pid]),
                      get_freqs(db, "Europe (norSTR 2023)"))
        rows.append((pid, profils[pid].nom, res))
    db.close()

    applicable = [(pid, nom, r) for pid, nom, r in rows
                  if r["verdict"] in ("strong", "probable", "one_divergence", "exclusion")]
    names = [f"1 vs {pid}" for pid, _, _ in applicable]
    values = [r["log10_lr"] for _, _, r in applicable]
    colors = [GREEN if v > 0 else RED for v in values]
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    bars = ax.barh(names, values, color=colors, height=0.55)
    for bar, val in zip(bars, values):
        x = bar.get_width()
        ax.text(x + (0.8 if x >= 0 else -0.8), bar.get_y() + bar.get_height() / 2,
                f"{val:+.2f}", va="center", ha="left" if x >= 0 else "right", fontsize=8)
    ax.axvline(0, color=DARK, linewidth=0.8)
    ax.set_xlabel("log₁₀(LR) — rapport de vraisemblance")
    ax.set_title("Comparaisons de démonstration avec le profil de référence")
    ax.set_xlim(min(values) - 6, max(values) + 6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#E8EFEC", linewidth=0.8)
    ax.set_axisbelow(True)
    note = "Non affiché : parenté (1 vs 4) et mélange (1 vs 6), où le LR d'identité n'est pas applicable."
    fig.text(0.01, 0.01, note, fontsize=6.8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "fig_lr.png", dpi=200)
    plt.close(fig)


def fig_frequences() -> None:
    from app.database import SessionLocal
    from app.models import FrequenceAllelique, Locus

    db = SessionLocal()
    freqs = [float(f.frequence) for f in db.query(FrequenceAllelique).all()]
    counts = []
    for locus in db.query(Locus).order_by(Locus.nom).all():
        counts.append((locus.nom, db.query(FrequenceAllelique)
                       .filter(FrequenceAllelique.locus_id == locus.id,
                               FrequenceAllelique.population == "Europe (norSTR 2023)").count()))
    db.close()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.3))
    ax1.hist(freqs, bins=32, color=GREEN, edgecolor="white", linewidth=0.4)
    ax1.set_xlabel("Fréquence allélique")
    ax1.set_ylabel("Nombre d'allèles")
    ax1.set_title("Distribution des fréquences (514 valeurs)")
    ax1.spines[["top", "right"]].set_visible(False)

    counts.sort(key=lambda c: c[1], reverse=True)
    ax2.bar([c[0] for c in counts], [c[1] for c in counts], color=BLUE, width=0.65)
    ax2.set_ylabel("Allèles distincts")
    ax2.set_title("Allèles observés par locus (Europe)")
    ax2.tick_params(axis="x", rotation=90, labelsize=6)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.set_ylim(0, max(c[1] for c in counts) + 2)

    fig.tight_layout()
    fig.savefig(OUT / "fig_frequences.png", dpi=200)
    plt.close(fig)


ARCHITECTURE = f'''digraph G {{
  graph [rankdir=LR, fontname="Helvetica", fontsize=10, bgcolor="white", pad="0.25",
         nodesep="0.4", ranksep="0.7", label="Architecture logique de CELL-ID AI",
         labelloc=t, fontsize=14, fontcolor="{DARK}"];
  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=9,
        fillcolor="{LIGHT}", color="{GREEN}", penwidth=1.2];
  edge [color="{MUTED}", fontname="Helvetica", fontsize=8];

  browser [label="Navigateur\\n(interface web)", fillcolor="white"];
  api [label="FastAPI\\napp/main.py\\nJinja2 + Bootstrap", fillcolor="{GREEN}", fontcolor="white"];

  subgraph cluster_services {{
    label="Couche métier";
    fontsize=9; fontcolor="{MUTED}"; color="{LINE}";
    style="rounded,dashed";
    sec [label="Sécurité\\nscrypt · sessions · CSRF"];
    ana [label="Service d'analyse\\npersistance · verdicts"];
    rep [label="Rapports\\nPDF ReportLab"];
  }}

  subgraph cluster_core {{
    label="Cœur scientifique";
    fontsize=9; fontcolor="{MUTED}"; color="{LINE}";
    style="rounded,dashed";
    cellid [label="cellid\\nLR · parse · simulation"];
    ia [label="Modèle IA\\nforêt aléatoire"];
  }}

  db [shape=cylinder, label="MySQL 8\\n11 tables", fillcolor="white"];
  data [shape=folder, label="Fréquences réelles\\nEuropaDB / NorskDB 2023", fillcolor="white"];

  browser -> api [label="HTTP"];
  api -> sec;
  api -> ana;
  api -> rep;
  ana -> cellid;
  ana -> ia;
  ana -> db [label="SQLAlchemy"];
  sec -> db;
  cellid -> data;
}}
'''


def fig_architecture() -> None:
    dot = shutil.which("dot")
    if not dot:
        raise SystemExit("Graphviz requis : brew install graphviz")
    src = OUT / "architecture.dot"
    src.write_text(ARCHITECTURE, encoding="utf-8")
    subprocess.run([dot, "-Tpng", "-Gdpi=190", str(src), "-o", str(OUT / "fig_architecture.png")], check=True)
    subprocess.run([dot, "-Tsvg", str(src), "-o", str(OUT / "fig_architecture.svg")], check=True)


def main() -> None:
    fig_ia()
    fig_lr()
    fig_frequences()
    fig_architecture()
    for name in ("fig_ia", "fig_lr", "fig_frequences", "fig_architecture"):
        p = OUT / f"{name}.png"
        print(f"OK {p.relative_to(ROOT)} ({p.stat().st_size / 1024:.0f} Ko)")


if __name__ == "__main__":
    main()
