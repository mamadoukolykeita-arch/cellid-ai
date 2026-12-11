"""Génération du rapport PDF d'une analyse avec ReportLab."""
from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ..models import Analyse

GREEN = colors.HexColor("#0f7b5f")
DARK = colors.HexColor("#122c26")
LIGHT = colors.HexColor("#eef6f3")
RED = colors.HexColor("#b42318")

STATUS_FR = {
    "concordant": "Concordant",
    "compatible": "Compatible (partiel)",
    "divergent": "Divergent",
    "mixte": "Mixte (>2 allèles)",
    "sans_donnee": "Sans donnée",
}

GRAVITE_FR = {"info": "Information", "attention": "Attention", "critique": "Critique"}


def _styles():
    ss = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=20, textColor=DARK, spaceAfter=2),
        "sub": ParagraphStyle("sub", parent=ss["Normal"], fontName="Helvetica", fontSize=9, textColor=colors.grey, alignment=TA_CENTER),
        "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12, textColor=GREEN, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9, leading=13, alignment=TA_JUSTIFY),
        "small": ParagraphStyle("small", parent=ss["Normal"], fontName="Helvetica", fontSize=7.5, leading=10, textColor=colors.grey),
        "verdict": ParagraphStyle("verdict", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=colors.white, alignment=TA_CENTER),
    }


def build_analysis_pdf(analyse: Analyse) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"Rapport CELL-ID AI #{analyse.id}",
        author="CELL-ID AI",
    )
    st = _styles()
    story = []

    story.append(Paragraph("CELL-ID AI", st["title"]))
    story.append(Paragraph("Rapport de vérification de concordance génétique STR", st["sub"]))
    story.append(Spacer(1, 3 * mm))
    story.append(HRFlowable(width="100%", thickness=1.2, color=GREEN))
    story.append(Spacer(1, 4 * mm))

    meta = [
        ["Numéro d'analyse", f"#{analyse.id:04d}"],
        ["Date", analyse.cree_le.strftime("%d/%m/%Y %H:%M") if analyse.cree_le else "—"],
        ["Opérateur", analyse.utilisateur.nom if analyse.utilisateur else "—"],
        ["Profil A", analyse.profil_a.nom],
        ["Profil B", analyse.profil_b.nom],
        ["Population de référence", analyse.population],
    ]
    t = Table(meta, colWidths=[45 * mm, 125 * mm])
    t.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 0), (0, -1), DARK),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("LINEBELOW", (0, 0), (-1, -2), 0.3, colors.HexColor("#dce7e3")),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 5 * mm))

    verdict = Table([[Paragraph(analyse.verdict_libelle or analyse.verdict, st["verdict"])]], colWidths=[170 * mm])
    verdict.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), GREEN),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("ROUNDEDCORNERS", [4, 4, 4, 4]),
            ]
        )
    )
    story.append(verdict)
    story.append(Spacer(1, 5 * mm))

    lr = float(analyse.log10_lr)
    lr_applicable = analyse.verdict in ("strong", "probable", "one_divergence", "exclusion")
    post = f"{float(analyse.probabilite_posteriori):.2f} % (prior 50/50)" if analyse.probabilite_posteriori is not None else "non calculée"
    lr_txt = f"{lr:.4f}" if lr_applicable else "non applicable à ce verdict"
    ratio_txt = (
        (f"{10 ** lr:,.0f}".replace(",", " ") if lr < 12 else "> 1 000 000 000 000")
        if lr_applicable
        else "non applicable"
    )
    metrics = [
        ["Loci comparés", str(analyse.loci_compares)],
        ["Divergences", str(analyse.divergences)],
        ["log10(LR)", lr_txt],
        ["Rapport de vraisemblance", ratio_txt],
        ["Probabilité a posteriori", post if lr_applicable else "non applicable"],
    ]
    mt = Table(metrics, colWidths=[65 * mm, 105 * mm])
    mt.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.white),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(mt)

    story.append(Paragraph("Détail par locus", st["h2"]))
    rows = [["Locus", "Profil A", "Profil B", "Statut", "log10(LR)"]]
    for r in sorted(analyse.resultats, key=lambda x: x.locus_id):
        rows.append(
            [
                r.locus.nom,
                r.allele_a,
                r.allele_b,
                STATUS_FR.get(r.statut, r.statut),
                f"{float(r.log10_lr):.4f}",
            ]
        )
    lt = Table(rows, colWidths=[30 * mm, 30 * mm, 30 * mm, 50 * mm, 30 * mm], repeatRows=1)
    lt.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), DARK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#dce7e3")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("ALIGN", (4, 0), (4, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(lt)

    if analyse.anomalies:
        story.append(Paragraph("Anomalies détectées", st["h2"]))
        for a in analyse.anomalies:
            story.append(
                Paragraph(
                    f"<b>[{GRAVITE_FR.get(a.gravite, a.gravite)}]</b> {a.message}",
                    st["body"],
                )
            )

    story.append(Paragraph("Limites scientifiques", st["h2"]))
    story.append(
        Paragraph(
            "Ce rapport porte sur des profils synthétiques générés à partir de fréquences "
            "alléliques européennes publiques (norSTR v2023). Il illustre une chaîne de traitement "
            "et ne constitue pas une expertise judiciaire. Le rapport de vraisemblance dépend de la "
            "population de référence, de la qualité des profils et du modèle de mutation. "
            "Seule une validation par un laboratoire accrédité (ISO/IEC 17025) sur des données "
            "autorisées permettrait une conclusion opérationnelle.",
            st["body"],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "Document généré automatiquement par CELL-ID AI — usage pédagogique et démonstratif.",
            st["small"],
        )
    )

    doc.build(story)
    return buf.getvalue()
