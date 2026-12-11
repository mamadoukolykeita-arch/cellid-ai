"""Génère les diagrammes UML (Graphviz) : cas d'utilisation, classes, séquence, MLD.

Usage : .venv/bin/python scripts/generate_uml.py
Sortie : docs/uml/*.dot, *.png, *.svg
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "uml"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "Helvetica"
GREEN = "#0F7B5F"
DARK = "#0B1F1A"
LIGHT = "#EEF6F3"
LINE = "#6B7F79"

HEADER = f'''digraph G {{
  graph [fontname="{FONT}", fontsize=11, bgcolor="white", pad="0.3", nodesep="0.35", ranksep="0.55"];
  node  [fontname="{FONT}", fontsize=10, color="{LINE}"];
  edge  [fontname="{FONT}", fontsize=9, color="{LINE}"];
'''

DIAGRAMS: dict[str, str] = {}

# ---------------------------------------------------------------------------
# 1. Cas d'utilisation
# ---------------------------------------------------------------------------
DIAGRAMS["cas_utilisation"] = HEADER + f'''
  graph [rankdir=LR, label="CELL-ID AI — Diagramme de cas d'utilisation", labelloc=t, fontsize=15, fontcolor="{DARK}"];
  node [shape=box, style="rounded,filled", fillcolor="{GREEN}", fontcolor="white", width=2.2];
  visiteur [label="Visiteur"];
  utilisateur [label="Utilisateur"];
  admin [label="Administrateur"];

  node [shape=ellipse, style="filled", fillcolor="{LIGHT}", fontcolor="{DARK}", width=3.4, height=0.7];
  uc01 [label="UC01\\nCréer un compte / se connecter"];
  uc02 [label="UC02\\nSaisir un profil STR (20 loci)"];
  uc03 [label="UC03\\nConsulter la qualité d'un profil"];
  uc04 [label="UC04\\nComparer deux profils"];
  uc05 [label="UC05\\nLire le verdict et le détail"];
  uc06 [label="UC06\\nConsulter les anomalies"];
  uc07 [label="UC07\\nExporter le rapport PDF"];
  uc08 [label="UC08\\nConsulter l'historique"];
  uc09 [label="UC09\\nInterroger l'API JSON"];
  uc10 [label="UC10\\nSuperviser les comptes"];

  visiteur -> uc01;
  utilisateur -> uc01;
  utilisateur -> uc02;
  utilisateur -> uc03;
  utilisateur -> uc04;
  utilisateur -> uc05;
  utilisateur -> uc06;
  utilisateur -> uc07;
  utilisateur -> uc08;
  utilisateur -> uc09;
  admin -> uc10;

  uc04 -> uc05 [style=dashed, arrowhead=open, label="«include»"];
  uc05 -> uc06 [style=dashed, arrowhead=open, label="«include»"];
  uc05 -> uc07 [style=dashed, arrowhead=open, label="«extend»"];
}}
'''

# ---------------------------------------------------------------------------
# 2. Diagramme de classes
# ---------------------------------------------------------------------------
DIAGRAMS["classes"] = HEADER + f'''
  graph [rankdir=TB, label="CELL-ID AI — Diagramme de classes", labelloc=t, fontsize=15, fontcolor="{DARK}"];
  node [shape=record, style="filled", fillcolor="white", fontsize=9];

  Utilisateur [label="{{Utilisateur|+ id : int\\l+ nom : str\\l+ email : str\\l+ mot_de_passe_hash : str\\l+ role : enum\\l+ cree_le : datetime\\l}}"];
  Individu [label="{{Individu|+ id : int\\l+ code_anonyme : str\\l+ origine_donnees : enum\\l+ cree_le : datetime\\l}}"];
  Echantillon [label="{{Echantillon|+ id : int\\l+ type_tissu : enum\\l+ date_collecte : date\\l}}"];
  Profil [label="{{Profil|+ id : int\\l+ nom : str\\l+ qualite : decimal\\l+ cree_le : datetime\\l}}"];
  Genotype [label="{{Genotype|+ id : int\\l+ allele1 : decimal\\l+ allele2 : decimal\\l+ raw : str\\l+ statut : enum\\l|+ comparaison()\\l}}"];
  Locus [label="{{Locus|+ id : int\\l+ nom : str\\l+ chromosome : int\\l+ allele_min : decimal\\l+ allele_max : decimal\\l}}"];
  Frequence [label="{{FrequenceAllelique|+ id : int\\l+ allele : decimal\\l+ frequence : decimal\\l+ population : str\\l+ source : str\\l}}"];
  Analyse [label="{{Analyse|+ id : int\\l+ loci_compares : int\\l+ divergences : int\\l+ log10_lr : decimal\\l+ probabilite_posteriori : decimal\\l+ verdict : str\\l+ classe_ia : str\\l+ confiance_ia : decimal\\l+ population : str\\l|+ executer()\\l}}"];
  Resultat [label="{{ResultatLocus|+ id : int\\l+ statut : enum\\l+ allele_a : str\\l+ allele_b : str\\l+ log10_lr : decimal\\l}}"];
  Anomalie [label="{{Anomalie|+ id : int\\l+ type : enum\\l+ gravite : enum\\l+ message : str\\l}}"];
  Audit [label="{{JournalAudit|+ id : bigint\\l+ action : str\\l+ details : text\\l+ date_action : datetime\\l}}"];

  Utilisateur -> Analyse [label="1..*", arrowhead=none];
  Utilisateur -> Profil [label="importe", arrowhead=none];
  Utilisateur -> Audit [label="génère", arrowhead=none];
  Individu -> Echantillon [label="1..*", arrowhead=none];
  Echantillon -> Profil [label="1..*", arrowhead=none];
  Profil -> Genotype [label="1..20", arrowhead=none];
  Locus -> Genotype [label="1..*", arrowhead=none];
  Locus -> Frequence [label="1..*", arrowhead=none];
  Analyse -> Profil [label="A / B", arrowhead=none];
  Analyse -> Resultat [label="1..20", arrowhead=none];
  Analyse -> Anomalie [label="0..*", arrowhead=none];
  Resultat -> Locus [label="1", arrowhead=none];
}}
'''

# ---------------------------------------------------------------------------
# 4. Modèle logique de données (MLD)
# ---------------------------------------------------------------------------
DIAGRAMS["mld"] = HEADER + f'''
  graph [rankdir=LR, label="CELL-ID AI — Modèle logique de données (MLD)", labelloc=t, fontsize=15, fontcolor="{DARK}"];
  node [shape=record, style="filled", fillcolor="white", fontsize=8.5];

  utilisateur [label="{{utilisateur|PK id\\lnom\\lemail (UQ)\\lmot_de_passe_hash\\lrole\\lcree_le\\l}}"];
  individu [label="{{individu|PK id\\lcode_anonyme (UQ)\\lorigine_donnees\\lcree_le\\l}}"];
  echantillon [label="{{echantillon|PK id\\lFK individu_id\\ltype_tissu\\ldate_collecte\\l}}"];
  profil [label="{{profil|PK id\\lFK echantillon_id\\lFK importe_par\\lnom\\lqualite\\lcree_le\\l}}"];
  genotype [label="{{genotype|PK id\\lFK profil_id\\lFK locus_id\\lallele1\\lallele2\\lraw\\lstatut\\lUQ(profil_id, locus_id)\\l}}"];
  locus [label="{{locus|PK id\\lnom (UQ)\\lchromosome\\lallele_min\\lallele_max\\l}}"];
  frequence [label="{{frequence_allelique|PK id\\lFK locus_id\\lallele\\lfrequence\\lpopulation\\lsource\\lUQ(locus_id, allele, population)\\l}}"];
  analyse [label="{{analyse|PK id\\lFK profil_a_id\\lFK profil_b_id\\lFK utilisateur_id\\lloci_compares\\ldivergences\\llog10_lr\\lprobabilite_posteriori\\lverdict\\lclasse_ia\\lconfiance_ia\\lpopulation\\lcree_le\\l}}"];
  resultat [label="{{resultat_locus|PK id\\lFK analyse_id\\lFK locus_id\\lstatut\\lallele_a\\lallele_b\\llog10_lr\\l}}"];
  anomalie [label="{{anomalie|PK id\\lFK analyse_id\\ltype\\lgravite\\lmessage\\l}}"];
  audit [label="{{journal_audit|PK id\\lFK utilisateur_id\\laction\\ldetails\\ldate_action\\l}}"];

  individu -> echantillon [label="1,N"];
  echantillon -> profil [label="1,N"];
  profil -> genotype [label="1,20"];
  locus -> genotype [label="1,N"];
  locus -> frequence [label="1,N"];
  profil -> analyse [label="A", style=dashed];
  profil -> analyse [label="B", style=dashed];
  utilisateur -> analyse [label="1,N"];
  analyse -> resultat [label="1,20"];
  analyse -> anomalie [label="0,N"];
  utilisateur -> profil [label="importe", style=dashed];
  utilisateur -> audit [label="1,N"];
}}
'''


# ---------------------------------------------------------------------------
# 3. Diagramme de séquence (rendu matplotlib : flèches et libellés propres)
# ---------------------------------------------------------------------------
PARTICIPANTS = [
    "Navigateur",
    "FastAPI\nmain.py",
    "ServiceAnalyse",
    "Cœur cellid\n(LR)",
    "Modèle IA",
    "MySQL",
]

MESSAGES = [
    (0, 1, "POST /analyses  (CSRF + session)", False),
    (1, 2, "run_analysis(A, B)", False),
    (2, 5, "SELECT profils + fréquences", False),
    (5, 2, "génotypes, fréquences", True),
    (2, 3, "compare(A, B, freqs)", False),
    (3, 3, "LR par locus (Balding–Nichols)", False),
    (3, 2, "statuts, log10(LR), verdict, anomalies", True),
    (2, 4, "vector(résultat)", False),
    (4, 2, "classe + confiance", True),
    (2, 5, "INSERT analyse, résultats, anomalies", False),
    (2, 1, "analyse persistée", True),
    (1, 0, "303 → /analyses/{id}", True),
    (0, 1, "GET /analyses/{id}", False),
    (1, 5, "SELECT analyse", False),
    (5, 1, "verdict, LR, loci, IA, anomalies", True),
    (1, 0, "HTML complet", True),
    (0, 1, "GET .../report.pdf", False),
    (1, 0, "PDF ReportLab", True),
]


def render_sequence(png: Path, svg: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle

    n = len(PARTICIPANTS)
    top = 1.0
    step = 1.0 / (len(MESSAGES) + 3)
    fig_w, fig_h = 11.5, 0.55 * len(MESSAGES) + 3.4
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.set_xlim(0, n)
    ax.set_ylim(-0.4, top + 0.05)
    ax.axis("off")

    xs = [i + 0.5 for i in range(n)]
    green, dark, muted = "#0F7B5F", "#0B1F1A", "#6B7F79"

    for x, name in zip(xs, PARTICIPANTS):
        ax.add_patch(Rectangle((x - 0.42, top - 0.14), 0.84, 0.14, facecolor=green,
                               edgecolor=green, zorder=3))
        ax.text(x, top - 0.07, name, ha="center", va="center", color="white",
                fontsize=8.5, fontweight="bold", zorder=4)
        ax.plot([x, x], [-0.05, top - 0.14], linestyle=(0, (3, 3)), color=muted, linewidth=0.8, zorder=1)

    y = top - 0.2
    for src, dst, label, dashed in MESSAGES:
        y -= step
        if src == dst:
            # auto-appel : petite boucle
            x = xs[src]
            ax.add_patch(FancyArrowPatch((x + 0.06, y + 0.012), (x + 0.42, y + 0.012),
                                         connectionstyle="arc3,rad=-1.6", arrowstyle="-|>",
                                         mutation_scale=8, color=dark, linewidth=0.9,
                                         linestyle="--" if dashed else "-", zorder=2))
            ax.text(x + 0.48, y + 0.012, label, ha="left", va="center", fontsize=7.6, color=dark)
            continue
        x1, x2 = xs[src], xs[dst]
        ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>", mutation_scale=9,
                                     color=dark, linewidth=1.0,
                                     linestyle="--" if dashed else "-", zorder=2,
                                     shrinkA=1, shrinkB=1))
        ax.text((x1 + x2) / 2, y + 0.014, label, ha="center", va="bottom", fontsize=7.6, color=dark)

    ax.set_title("CELL-ID AI — Séquence : comparer deux profils STR",
                 fontsize=13, fontweight="bold", color=dark, pad=14)
    fig.tight_layout()
    fig.savefig(png, dpi=170, bbox_inches="tight", facecolor="white")
    fig.savefig(svg, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    dot = shutil.which("dot")
    if not dot:
        print("Graphviz introuvable. Installer : brew install graphviz")
        raise SystemExit(1)
    render_sequence(OUT / "sequence.png", OUT / "sequence.svg")
    print("OK sequence (matplotlib)")
    for name, source in DIAGRAMS.items():
        dot_path = OUT / f"{name}.dot"
        dot_path.write_text(source, encoding="utf-8")
        for fmt in ("png", "svg"):
            subprocess.run(
                [dot, f"-T{fmt}", f"-Gdpi=170", str(dot_path), "-o", str(OUT / f"{name}.{fmt}")],
                check=True,
            )
        print(f"OK {name}: {dot_path.name}, {name}.png, {name}.svg")


if __name__ == "__main__":
    main()
