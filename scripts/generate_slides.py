"""Génère le support de soutenance (PPTX) de CELL-ID AI.

Usage : .venv/bin/python scripts/generate_slides.py
Sortie : docs/Soutenance_CELL-ID_AI.pptx
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "Soutenance_CELL-ID_AI.pptx"

GREEN = RGBColor(0x0F, 0x7B, 0x5F)
DARK = RGBColor(0x0B, 0x1F, 0x1A)
MUTED = RGBColor(0x5E, 0x73, 0x6C)
LIGHT = RGBColor(0xEE, 0xF6, 0xF3)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
AMBER = RGBColor(0xC9, 0x8A, 0x1B)
RED = RGBColor(0xB3, 0x45, 0x3B)

W, H = Inches(13.333), Inches(7.5)
FONT = "Calibri"


def _text(tf, text, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT, space_after=6):
    p = tf.paragraphs[0] if not tf.paragraphs[0].text else tf.add_paragraph()
    p.text = text
    p.alignment = align
    p.space_after = Pt(space_after)
    for run in p.runs:
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = FONT
    return p


def _bullets(tf, items, size=18, color=DARK, space_after=10):
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 and not tf.paragraphs[0].text else tf.add_paragraph()
        p.text = "•  " + item
        p.space_after = Pt(space_after)
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.name = FONT


def add_slide(prs, title: str | None = None, subtitle: str | None = None, bg=WHITE):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = bg
    if title:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.12))
        bar.fill.solid(); bar.fill.fore_color.rgb = GREEN; bar.line.fill.background()
        box = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), W - Inches(1.4), Inches(0.9))
        tf = box.text_frame
        _text(tf, title, size=30, bold=True, color=DARK)
        if subtitle:
            sub = slide.shapes.add_textbox(Inches(0.7), Inches(1.25), W - Inches(1.4), Inches(0.5))
            _text(sub.text_frame, subtitle, size=14, color=MUTED)
    return slide


def add_number(slide, n: int):
    box = slide.shapes.add_textbox(W - Inches(1.1), H - Inches(0.55), Inches(0.6), Inches(0.3))
    _text(box.text_frame, str(n), size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def add_picture_fit(slide, path: Path, left, top, max_w, max_h):
    from PIL import Image
    with Image.open(path) as im:
        ratio = im.width / im.height
    w = max_w
    h = int(w / ratio)
    if h > max_h:
        h = max_h
        w = int(h * ratio)
    l = int(left + (max_w - w) / 2)
    t = int(top + (max_h - h) / 2)
    slide.shapes.add_picture(str(path), l, t, width=w, height=h)


def add_chip(slide, text, left, top, width, color=GREEN, size=15):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, Inches(0.55))
    shape.fill.solid(); shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    tf = shape.text_frame
    tf.margin_top = Pt(2); tf.margin_bottom = Pt(2)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    _text(tf, text, size=size, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


def add_table(slide, headers, rows, left, top, width, col_widths=None, font_size=12):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, Inches(0.4) * (len(rows) + 1))
    table = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, frac in enumerate(col_widths):
            table.columns[i].width = Emu(int(width * frac / total))
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid(); cell.fill.fore_color.rgb = DARK
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
            for run in p.runs:
                run.font.size = Pt(font_size); run.font.bold = True
                run.font.color.rgb = WHITE; run.font.name = FONT
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.size = Pt(font_size); run.font.color.rgb = DARK
                    run.font.name = FONT
    return table


def main() -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    n = 0

    # 1. Titre
    slide = add_slide(prs, bg=DARK)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(1.6), W - Inches(1.8), Inches(1.2))
    _text(box.text_frame, "CELL-ID AI", size=64, bold=True, color=GREEN)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(2.9), W - Inches(1.8), Inches(1.0))
    _text(box.text_frame, "Vérification de concordance génétique entre profils STR", size=28, bold=True, color=WHITE)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(4.0), W - Inches(1.8), Inches(0.8))
    _text(box.text_frame, "Bio-informatique  ·  base de données MySQL  ·  apprentissage automatique",
          size=16, color=RGBColor(0xC9, 0xD8, 0xD2))
    box = slide.shapes.add_textbox(Inches(0.9), Inches(5.6), W - Inches(1.8), Inches(0.9))
    _text(box.text_frame, "Mamadou Koly Keita  —  Projet de soutenance  —  2026", size=15, color=RGBColor(0xC9, 0xD8, 0xD2))
    add_number(slide, 1)

    # 2. Plan
    n += 1
    slide = add_slide(prs, "Plan de la présentation")
    tf = slide.shapes.add_textbox(Inches(0.9), Inches(1.6), W - Inches(1.8), H - Inches(2.0)).text_frame
    _bullets(tf, [
        "Problématique et objectifs",
        "Contexte biologique : ADN, STR, CODIS",
        "Architecture et base de données",
        "Méthode : rapport de vraisemblance et verdicts",
        "Démonstration de l'application",
        "Résultats : LR, tests, module IA",
        "Limites, éthique et perspectives",
    ], size=21, space_after=13)
    add_number(slide, 2)

    # 3. Problématique
    n += 1
    slide = add_slide(prs, "Problématique", "Trois questions auxquelles un outil sérieux doit répondre")
    cards = [
        ("Comment comparer ?", "Deux profils STR peuvent-ils provenir de la même personne ?", GREEN),
        ("Quelle valeur ?", "Quel poids donner à une concordance, sachant que les fréquences varient ?", AMBER),
        ("Quand refuser ?", "Que faire si un locus manque, si le profil est dégradé ou mélangé ?", RED),
    ]
    for i, (head, body, color) in enumerate(cards):
        left = Inches(0.7 + i * 4.05)
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.9), Inches(3.7), Inches(2.5))
        shape.fill.solid(); shape.fill.fore_color.rgb = LIGHT; shape.line.color.rgb = color
        tf = shape.text_frame
        tf.margin_left = Inches(0.2); tf.margin_right = Inches(0.2)
        _text(tf, head, size=20, bold=True, color=color)
        _text(tf, body, size=14, color=DARK, space_after=0)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(5.1), W - Inches(1.8), Inches(1.0))
    _text(box.text_frame, "Objectif : un LR transparent, explicable, et un système qui peut dire « je ne peux pas conclure ».",
          size=18, bold=True, color=DARK, align=PP_ALIGN.CENTER)
    add_number(slide, 3)

    # 4. Biologie
    n += 1
    slide = add_slide(prs, "Du gène au profil numérique")
    tf = slide.shapes.add_textbox(Inches(0.7), Inches(1.7), Inches(6.4), Inches(4.8)).text_frame
    _bullets(tf, [
        "ADN : 3 milliards de paires de bases, 99,9 % identiques entre individus",
        "STR : répétitions de 2 à 7 bases, très polymorphes",
        "20 loci CODIS, dont FGA, vWA, D21S11, TH01…",
        "Un génotype = deux allèles hérités des parents",
        "Microvariants (9.3, 14.3) et allèles manquants gérés",
    ], size=17, space_after=11)
    steps = ["Prélèvement", "Extraction", "PCR multiplex", "Électrophorèse", "Profil 20 loci"]
    for i, word in enumerate(steps):
        add_chip(slide, word, Inches(7.4), Inches(1.8 + i * 0.95), Inches(3.6), color=GREEN if i < 4 else DARK, size=14)
        if i < 4:
            arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.05), Inches(2.33 + i * 0.95), Inches(0.3), Inches(0.36))
            arrow.fill.solid(); arrow.fill.fore_color.rgb = MUTED; arrow.line.fill.background()
    add_number(slide, 4)

    # 5. Architecture
    n += 1
    slide = add_slide(prs, "Architecture en trois couches")
    add_picture_fit(slide, DOCS / "figures" / "fig_architecture.png",
                    Inches(0.7), Inches(1.5), W - Inches(1.4), Inches(4.6))
    box = slide.shapes.add_textbox(Inches(0.7), Inches(6.25), W - Inches(1.4), Inches(0.7))
    _text(box.text_frame, "FastAPI + Jinja2  ·  SQLAlchemy + MySQL  ·  cœur scientifique cellid indépendant du web  ·  modèle IA",
          size=12, color=MUTED, align=PP_ALIGN.CENTER)
    add_number(slide, 5)

    # 6. Base de données
    n += 1
    slide = add_slide(prs, "Base de données : 11 tables", "Individus, échantillons, profils, loci, fréquences, analyses, résultats, anomalies, audit")
    add_picture_fit(slide, DOCS / "uml" / "mld.png",
                    Inches(0.6), Inches(1.55), W - Inches(1.2), Inches(4.8))
    box = slide.shapes.add_textbox(Inches(0.7), Inches(6.35), W - Inches(1.4), Inches(0.55))
    _text(box.text_frame, "Contraintes d'unicité, clés étrangères, index, journal d'audit — 514 fréquences réelles",
          size=12, color=MUTED, align=PP_ALIGN.CENTER)
    add_number(slide, 6)

    # 7. Méthode LR
    n += 1
    slide = add_slide(prs, "Rapport de vraisemblance", "Le cœur scientifique : Hp (même personne) contre Hd (personnes différentes)")
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.85), Inches(5.5), Inches(1.2))
    box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.color.rgb = GREEN
    tf = box.text_frame
    _text(tf, "LR = P(données | Hp) / P(données | Hd)", size=20, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
    tf2 = slide.shapes.add_textbox(Inches(6.7), Inches(1.7), Inches(5.9), Inches(4.7)).text_frame
    _bullets(tf2, [
        "Correction de sous-structure : theta = 0,01 (Balding-Nichols)",
        "Hétérozygote et homozygote : formules distinctes",
        "Divergence : modèle de mutation mu = 0,002",
        "Une divergence contribue négativement au LR",
        "LR total = produit des loci ; affichage en log10",
        "Posteriori affiché seulement si applicable",
    ], size=15, space_after=9)
    box = slide.shapes.add_textbox(Inches(0.8), Inches(3.5), Inches(5.5), Inches(2.8)).text_frame
    _bullets(box, [
        "Locus concordant : LR = 1 / P(génotype)",
        "Locus divergent : LR = mu^k / P(génotype)",
        "Locus partiel : 1 - (1 - p)^2",
        "Locus mixte : détection, pas de déconvolution",
    ], size=14, space_after=9)
    add_number(slide, 7)

    # 8. Verdicts
    n += 1
    slide = add_slide(prs, "Des verdicts explicites — et le droit de ne pas conclure")
    add_table(slide,
              ["Situation", "Verdict", "Illustration"],
              [
                  ["20 loci concordants, LR très élevé", "Concordance forte", "log10(LR) = +22,40"],
                  ["Divergences multiples", "Exclusion", "log10(LR) = -26,88"],
                  ["Un allèle partagé à chaque locus", "Lien de parenté", "LR d'identité non applicable"],
                  ["Plus de 2 allèles sur ≥ 30 % des loci", "Échantillon mixte", "refus de conclure"],
                  ["Moins de 8 loci exploitables", "Données insuffisantes", "refus de conclure"],
              ],
              Inches(0.8), Inches(2.0), W - Inches(1.6),
              col_widths=[0.44, 0.30, 0.26], font_size=14)
    box = slide.shapes.add_textbox(Inches(0.8), Inches(5.9), W - Inches(1.6), Inches(0.8))
    _text(box.text_frame, "Le LR n'est affiché que lorsqu'il répond à la bonne question : jamais pour une parenté ou un mélange.",
          size=14, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
    add_number(slide, 8)

    # 9. Application
    n += 1
    slide = add_slide(prs, "L'application, de bout en bout", "Une vraie application web, pas une maquette")
    tf = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(5.4), Inches(4.6)).text_frame
    _bullets(tf, [
        "Compte, session, CSRF, mots de passe scrypt",
        "Saisie et import de profils sur 20 loci",
        "Comparaison et verdict par locus",
        "Anomalies : dropout, mélange, divergence, parenté",
        "Historique et tableau de bord",
        "Export PDF et API documentée",
    ], size=16, space_after=10)
    steps = [
        ("Saisir un profil", GREEN),
        ("Comparer deux profils", GREEN),
        ("Lire le verdict", DARK),
        ("Exporter le rapport", AMBER),
    ]
    for i, (word, color) in enumerate(steps):
        add_chip(slide, word, Inches(6.8), Inches(2.0 + i * 1.0), Inches(4.6), color=color, size=15)
        if i < 3:
            arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.0), Inches(2.55 + i * 1.0), Inches(0.3), Inches(0.35))
            arrow.fill.solid(); arrow.fill.fore_color.rgb = MUTED; arrow.line.fill.background()
    box = slide.shapes.add_textbox(Inches(6.8), Inches(6.15), Inches(4.6), Inches(0.6))
    _text(box.text_frame, "20 loci · 11 tables · rapport PDF natif · API documentée", size=11, color=MUTED, align=PP_ALIGN.CENTER)
    add_number(slide, 9)

    # 10. Démo
    n += 1
    slide = add_slide(prs, "Démonstration : 7 profils, 6 scénarios")
    add_table(slide,
              ["Comparaison", "Verdict", "Divergences", "log10(LR)"],
              [
                  ["1 vs 2 — même personne", "Concordance forte", "0", "+22,40"],
                  ["1 vs 3 — personne différente", "Exclusion", "14", "-26,88"],
                  ["1 vs 4 — enfant", "Lien de parenté", "17", "non applicable"],
                  ["1 vs 5 — ADN dégradé", "Concordance forte", "0", "+16,79"],
                  ["1 vs 6 — contaminé", "Échantillon mixte", "4", "non applicable"],
                  ["1 vs 7 — mutation", "Une divergence", "1", "+19,83"],
              ],
              Inches(0.8), Inches(1.9), W - Inches(1.6),
              col_widths=[0.40, 0.30, 0.14, 0.16], font_size=14)
    box = slide.shapes.add_textbox(Inches(0.8), Inches(5.85), W - Inches(1.6), Inches(0.8))
    _text(box.text_frame, "Chaque scénario est généré avec une graine fixée : la démonstration est reproductible.",
          size=13, color=MUTED, align=PP_ALIGN.CENTER)
    add_number(slide, 10)

    # 11. IA
    n += 1
    slide = add_slide(prs, "Module IA : un résultat honnête", "Entraînement Europe, test externe Norvège — jamais vu à l'entraînement")
    add_picture_fit(slide, DOCS / "figures" / "fig_ia.png",
                    Inches(0.7), Inches(1.6), Inches(8.1), Inches(4.7))
    tf = slide.shapes.add_textbox(Inches(9.0), Inches(1.9), Inches(3.7), Inches(4.5)).text_frame
    _bullets(tf, [
        "Règles : 90,6 %",
        "Forêt aléatoire : 90,1 %",
        "Test interne : 99,9 %… circulaire",
        "L'IA ne dépasse pas les règles",
        "Conservée comme indicateur d'incertitude, jamais décideuse",
    ], size=14, space_after=11)
    add_number(slide, 11)

    # 12. Limites
    n += 1
    slide = add_slide(prs, "Ce que le système fait — et ce qu'il ne fait pas")
    left = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.7), Inches(4.5))
    left.fill.solid(); left.fill.fore_color.rgb = LIGHT; left.line.color.rgb = GREEN
    tf = left.text_frame; tf.margin_left = Inches(0.3)
    _text(tf, "Ce qu'il fait", size=20, bold=True, color=GREEN)
    _bullets(tf, [
        "LR par locus, transparent et corrigé",
        "Gestion du dropout et des microvariants",
        "Détection des mélanges et refus de conclure",
        "Tests automatisés et rapport PDF",
    ], size=14, space_after=8)
    right = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.5))
    right.fill.solid(); right.fill.fore_color.rgb = RGBColor(0xFB, 0xEF, 0xEC); right.line.color.rgb = RED
    tf = right.text_frame; tf.margin_left = Inches(0.3)
    _text(tf, "Ce qu'il ne fait pas", size=20, bold=True, color=RED)
    _bullets(tf, [
        "Déconvolution de mélanges",
        "Modélisation du stutter",
        "Validation par un laboratoire accrédité",
        "Usage judiciaire ou médical",
    ], size=14, space_after=8)
    add_number(slide, 12)

    # 13. Conclusion
    n += 1
    slide = add_slide(prs, "Conclusion", bg=DARK)
    tf = slide.shapes.add_textbox(Inches(0.9), Inches(1.6), W - Inches(1.8), Inches(4.6)).text_frame
    _bullets(tf, [
        "Une chaîne complète : biologie, base MySQL, web, PDF, IA",
        "17 tests automatisés, application déployable",
        "Données publiques réelles, profils synthétiques",
        "Un système qui sait dire « je ne peux pas conclure »",
        "Un résultat IA négatif, assumé et discuté",
    ], size=20, color=WHITE, space_after=16)
    add_number(slide, 13)

    # 14. Merci
    n += 1
    slide = add_slide(prs, bg=GREEN)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(2.1), W - Inches(1.8), Inches(1.4))
    _text(box.text_frame, "Merci de votre attention", size=46, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(3.6), W - Inches(1.8), Inches(1.0))
    _text(box.text_frame, "Questions et démonstration", size=24, color=RGBColor(0xDD, 0xEE, 0xE8), align=PP_ALIGN.CENTER)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(5.2), W - Inches(1.8), Inches(1.2))
    _text(box.text_frame, "http://127.0.0.1:8000   ·   demo@cellid.ai   ·   demo1234",
          size=15, color=WHITE, align=PP_ALIGN.CENTER)
    _text(box.text_frame, "Documentation : /docs   ·   Cahier des charges et mémoire fournis",
          size=12, color=RGBColor(0xC9, 0xD8, 0xD2), align=PP_ALIGN.CENTER)
    add_number(slide, 14)

    prs.save(OUT)
    print(f"PPTX : {OUT} ({OUT.stat().st_size / 1024:.0f} Ko, {len(prs.slides)} diapositives)")


if __name__ == "__main__":
    main()
