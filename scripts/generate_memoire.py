"""Génère le mémoire de soutenance CELL-ID AI en DOCX et PDF.

Usage : .venv/bin/python scripts/generate_memoire.py
Sortie : docs/Memoire_CELL-ID_AI.docx et docs/Memoire_CELL-ID_AI.pdf
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.memoire_content import (  # noqa: E402
    ANNEE,
    AUTEUR,
    CONTENU,
    ENCADRANT,
    ETABLISSEMENT,
    MENTION,
    SOUS_SOUS_TITRE,
    SOUS_TITRE,
    TITRE,
    VERSION,
)

DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Numérotation des figures et tableaux (calculée avant le rendu)
# ---------------------------------------------------------------------------
FIGURES: list[str] = []
TABLEAUX: list[str] = []
for block in CONTENU:
    if block[0] == "figure":
        FIGURES.append(f"Figure {len(FIGURES) + 1} — {block[3]}")
    elif block[0] == "table":
        TABLEAUX.append(f"Tableau {len(TABLEAUX) + 1} — {block[3]}")

TOC_ENTRIES = [
    (block[0], block[1])
    for block in CONTENU
    if block[0] in ("h1", "h2") and block[1] != "Sommaire"
]

WIDTH_OVERRIDES = {
    "vingt loci CODIS": [0.30, 0.30, 0.40],
    "Jeux de données": [0.28, 0.22, 0.08, 0.12, 0.30],
    "Résultats des six comparaisons": [0.14, 0.23, 0.12, 0.15, 0.36],
    "Règles de décision": [0.34, 0.18, 0.48],
    "Exactitude des approches": [0.36, 0.32, 0.32],
    "Répartition des tests": [0.16, 0.72, 0.12],
    "Acteurs et droits": [0.18, 0.32, 0.50],
    "Choix technologiques": [0.22, 0.22, 0.56],
    "Endpoints de l'API": [0.24, 0.12, 0.64],
    "Profils synthétiques": [0.08, 0.42, 0.50],
    "Principaux outils": [0.16, 0.22, 0.30, 0.32],
    "Glossaire des termes": [0.26, 0.74],
    "Abréviations utilisées": [0.20, 0.80],
    "Variables du module IA": [0.30, 0.70],
    "Temps mesurés": [0.34, 0.24, 0.42],
}


def col_widths(headers: list[str], caption: str, available: float) -> list[float]:
    for key, fractions in WIDTH_OVERRIDES.items():
        if key.lower() in caption.lower():
            return [available * f for f in fractions]
    n = len(headers)
    if n == 2:
        return [available * 0.32, available * 0.68]
    if n == 3:
        return [available * 0.24, available * 0.46, available * 0.30]
    if n == 4:
        return [available * 0.08, available * 0.20, available * 0.54, available * 0.18]
    if n == 5:
        return [available * 0.16, available * 0.20, available * 0.12, available * 0.14, available * 0.38]
    return [available / n] * n


# ---------------------------------------------------------------------------
# DOCX
# ---------------------------------------------------------------------------
def render_docx(path: Path) -> None:
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    GREEN = RGBColor(0x0F, 0x7B, 0x5F)
    DARK = RGBColor(0x0B, 0x1F, 0x1A)
    MUTED = RGBColor(0x6B, 0x7F, 0x79)

    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    for name, size, color in (("Heading 1", 17, DARK), ("Heading 2", 12.5, GREEN)):
        st = styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(16)
        st.paragraph_format.space_after = Pt(7)
        st.paragraph_format.keep_with_next = True

    # Styles personnalisés
    from docx.enum.style import WD_STYLE_TYPE

    code_style = styles.add_style("Code Block", WD_STYLE_TYPE.PARAGRAPH)
    code_style.font.name = "Consolas"
    code_style.font.size = Pt(8)
    code_style.paragraph_format.space_after = Pt(0)
    code_style.paragraph_format.line_spacing = 1.0

    caption_style = styles.add_style("Caption FR", WD_STYLE_TYPE.PARAGRAPH)
    caption_style.font.name = "Calibri"
    caption_style.font.size = Pt(8.5)
    caption_style.font.italic = True
    caption_style.font.color.rgb = MUTED
    caption_style.paragraph_format.space_after = Pt(10)

    # En-tête / pied de page
    header = section.header.paragraphs[0]
    header.text = f"{TITRE} — Mémoire de projet de fin d'études"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Page ")
    run.font.size = Pt(8)
    run.font.color.rgb = MUTED
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "16")
    rpr.append(sz)
    r.append(rpr)
    fld.append(r)
    footer._p.append(fld)

    # --- Page de garde ---
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(MENTION.upper())
    r.font.size = Pt(11)
    r.font.color.rgb = MUTED
    r.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITRE)
    r.bold = True
    r.font.size = Pt(38)
    r.font.color.rgb = GREEN

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SOUS_TITRE)
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = DARK

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SOUS_SOUS_TITRE)
    r.font.size = Pt(11.5)
    r.font.color.rgb = MUTED

    for _ in range(4):
        doc.add_paragraph()

    meta = [
        ("Présenté par", AUTEUR),
        ("Année", ANNEE),
        (ENCADRANT.split(" : ")[0], ENCADRANT.split(" : ", 1)[1] if " : " in ENCADRANT else ""),
        (ETABLISSEMENT.split(" : ")[0], ETABLISSEMENT.split(" : ", 1)[1] if " : " in ETABLISSEMENT else ""),
        ("Version", VERSION),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for k, v in meta:
        cells = table.add_row().cells
        cells[0].text = k
        cells[1].text = v
        for run in cells[0].paragraphs[0].runs:
            run.bold = True
    doc.add_page_break()

    fig_i = tab_i = 0
    first_h1 = True
    for block in CONTENU:
        kind = block[0]
        if kind == "h1":
            heading = doc.add_heading(block[1], level=1)
            if not first_h1:
                heading.paragraph_format.page_break_before = True
            first_h1 = False
            if block[1] == "Sommaire":
                note = doc.add_paragraph()
                nr = note.add_run(
                    "Sommaire automatique : dans Word, clic droit sur le sommaire puis "
                    "« Mettre à jour les champs » pour calculer la pagination."
                )
                nr.italic = True
                nr.font.size = Pt(8.5)
                nr.font.color.rgb = MUTED
                toc_p = doc.add_paragraph()
                fld = OxmlElement("w:fldSimple")
                fld.set(qn("w:instr"), r'TOC \o "1-2" \h \z \u')
                placeholder = OxmlElement("w:r")
                t = OxmlElement("w:t")
                t.text = "Mettre à jour le champ pour afficher le sommaire."
                placeholder.append(t)
                fld.append(placeholder)
                toc_p._p.append(fld)
                doc.add_paragraph()
                doc.add_heading("Liste des figures", level=2)
                for caption in FIGURES:
                    p = doc.add_paragraph(caption, style="List Bullet")
                    for run in p.runs:
                        run.font.size = Pt(8.8)
                doc.add_heading("Liste des tableaux", level=2)
                for caption in TABLEAUX:
                    p = doc.add_paragraph(caption, style="List Bullet")
                    for run in p.runs:
                        run.font.size = Pt(8.8)
        elif kind == "h2":
            doc.add_heading(block[1], level=2)
        elif kind == "p":
            p = doc.add_paragraph(block[1])
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif kind == "bullets":
            for item in block[1]:
                p = doc.add_paragraph(item, style="List Bullet")
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif kind == "quote":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(block[1])
            r.italic = True
            r.font.size = Pt(11)
            r.font.color.rgb = GREEN
        elif kind == "table":
            headers, rows, caption = block[1], block[2], block[3]
            tab_i += 1
            cp = doc.add_paragraph(f"Tableau {tab_i} — {caption}", style="Caption FR")
            cp.paragraph_format.keep_with_next = True
            table = doc.add_table(rows=1, cols=len(headers))
            table.style = "Light Grid Accent 1"
            for i, h in enumerate(headers):
                cell = table.rows[0].cells[i]
                cell.text = h
                for run in cell.paragraphs[0].runs:
                    run.bold = True
                    run.font.size = Pt(8.8)
            for row in rows:
                cells = table.add_row().cells
                for i, value in enumerate(row):
                    cells[i].text = str(value)
                    for run in cells[i].paragraphs[0].runs:
                        run.font.size = Pt(8.6)
            doc.add_paragraph()
        elif kind == "figure":
            fig_i += 1
            image_path, width_cm, caption = block[1], block[2], block[3]
            doc.add_picture(str(ROOT / image_path), width=Cm(width_cm))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp = doc.add_paragraph(f"Figure {fig_i} — {caption}", style="Caption FR")
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind == "code":
            code_text, caption = block[1], block[2]
            table = doc.add_table(rows=1, cols=1)
            table.style = "Table Grid"
            cell = table.rows[0].cells[0]
            shading = OxmlElement("w:shd")
            shading.set(qn("w:fill"), "F3F7F5")
            cell._tc.get_or_add_tcPr().append(shading)
            cell.text = ""
            lines = code_text.split("\n")
            for i, line in enumerate(lines):
                p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
                p.style = "Code Block"
                p.add_run(line)
            cp = doc.add_paragraph(caption, style="Caption FR")
        elif kind == "pagebreak":
            doc.add_page_break()

    doc.save(path)


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def render_pdf(path: Path) -> None:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        Image as RLImage,
        KeepTogether,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    GREEN = colors.HexColor("#0F7B5F")
    DARK = colors.HexColor("#0B1F1A")
    MUTED = colors.HexColor("#6B7F79")
    LIGHT = colors.HexColor("#EEF6F3")
    LINE = colors.HexColor("#DCE7E3")
    CODE_BG = colors.HexColor("#F3F7F5")

    ss = getSampleStyleSheet()
    styles = {
        "cover_mention": ParagraphStyle("cover_mention", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=10, textColor=MUTED, alignment=TA_CENTER, leading=14),
        "cover_title": ParagraphStyle("cover_title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=38, textColor=GREEN, leading=44, spaceAfter=10),
        "cover_sub": ParagraphStyle("cover_sub", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=16, textColor=DARK, alignment=TA_CENTER, leading=21),
        "cover_sub2": ParagraphStyle("cover_sub2", parent=ss["Normal"], fontName="Helvetica", fontSize=10.5, textColor=MUTED, alignment=TA_CENTER, leading=15),
        "cover_meta": ParagraphStyle("cover_meta", parent=ss["Normal"], fontName="Helvetica", fontSize=10, textColor=DARK),
        "h1": ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=16.5, textColor=DARK, spaceBefore=8, spaceAfter=8, leading=21),
        "h2": ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12, textColor=GREEN, spaceBefore=11, spaceAfter=5, leading=16),
        "body": ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.6, leading=14, alignment=TA_JUSTIFY, textColor=colors.HexColor("#1B2622"), spaceAfter=6),
        "bullet": ParagraphStyle("bullet", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=13.4, leftIndent=14, bulletIndent=4, spaceAfter=3, alignment=TA_JUSTIFY, textColor=colors.HexColor("#1B2622")),
        "quote": ParagraphStyle("quote", parent=ss["Normal"], fontName="Helvetica-Oblique", fontSize=10.5, leading=15, leftIndent=18, rightIndent=18, textColor=GREEN, spaceBefore=6, spaceAfter=10, alignment=TA_CENTER),
        "caption": ParagraphStyle("CaptionFR", parent=ss["Normal"], fontName="Helvetica-Oblique", fontSize=8, leading=11, textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10),
        "tabcaption": ParagraphStyle("TabCaptionFR", parent=ss["Normal"], fontName="Helvetica-Oblique", fontSize=8, leading=11, textColor=MUTED, spaceBefore=4, spaceAfter=3),
        "code": ParagraphStyle("CodeFR", parent=ss["Normal"], fontName="Courier", fontSize=7.3, leading=9.6, textColor=DARK),
        "toc_h1": ParagraphStyle("toc_h1", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=9.4, leading=13.6, textColor=DARK),
        "toc_h2": ParagraphStyle("toc_h2", parent=ss["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.6, leftIndent=14, textColor=colors.HexColor("#1B2622")),
        "toc_page": ParagraphStyle("toc_page", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=13, textColor=GREEN, alignment=TA_RIGHT),
        "list": ParagraphStyle("list", parent=ss["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.6, leftIndent=14, bulletIndent=4, textColor=colors.HexColor("#1B2622")),
    }

    class MemoireDoc(SimpleDocTemplate):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.headings: dict[str, int] = {}
            self.captions: dict[str, int] = {}

        def afterFlowable(self, flowable):
            if not isinstance(flowable, Paragraph):
                return
            name = flowable.style.name
            text = flowable.getPlainText()
            if name == "H1":
                self.headings.setdefault(text, self.page)
            elif name == "H2":
                self.headings.setdefault(text, self.page)
            elif name in ("CaptionFR", "TabCaptionFR"):
                self.captions.setdefault(text, self.page)

    def footer(canvas, doc):
        if doc.page == 1:
            return
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(2.2 * cm, 1.1 * cm, "CELL-ID AI — Mémoire de projet de fin d'études")
        canvas.drawRightString(A4[0] - 2.2 * cm, 1.1 * cm, f"Page {doc.page}")
        canvas.setStrokeColor(LINE)
        canvas.line(2.2 * cm, 1.45 * cm, A4[0] - 2.2 * cm, 1.45 * cm)
        canvas.restoreState()

    available = A4[0] - 4.4 * cm

    def build_once(target, heading_pages: dict[str, int] | None, caption_pages: dict[str, int] | None):
        doc = MemoireDoc(
            target,
            pagesize=A4,
            leftMargin=2.2 * cm,
            rightMargin=2.2 * cm,
            topMargin=1.9 * cm,
            bottomMargin=1.9 * cm,
            title=f"{TITRE} — Mémoire de projet de fin d'études",
            author=AUTEUR,
            subject=SOUS_TITRE,
        )
        story = []

        # Couverture
        story.append(Spacer(1, 2.6 * cm))
        story.append(Paragraph(MENTION.upper(), styles["cover_mention"]))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph(TITRE, styles["cover_title"]))
        story.append(Paragraph(SOUS_TITRE, styles["cover_sub"]))
        story.append(Spacer(1, 0.35 * cm))
        story.append(Paragraph(SOUS_SOUS_TITRE, styles["cover_sub2"]))
        story.append(Spacer(1, 3.6 * cm))
        meta_rows = [
            [Paragraph("<b>Présenté par</b>", styles["cover_meta"]), Paragraph(AUTEUR, styles["cover_meta"])],
            [Paragraph("<b>Année</b>", styles["cover_meta"]), Paragraph(ANNEE, styles["cover_meta"])],
            [Paragraph("<b>Encadrant</b>", styles["cover_meta"]), Paragraph(ENCADRANT.split(" : ", 1)[-1], styles["cover_meta"])],
            [Paragraph("<b>Établissement</b>", styles["cover_meta"]), Paragraph(ETABLISSEMENT.split(" : ", 1)[-1], styles["cover_meta"])],
            [Paragraph("<b>Version</b>", styles["cover_meta"]), Paragraph(VERSION, styles["cover_meta"])],
        ]
        mt = Table(meta_rows, colWidths=[3.6 * cm, 8.6 * cm], hAlign="CENTER")
        mt.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(mt)
        story.append(PageBreak())

        fig_i = tab_i = 0
        first_h1 = True
        skip_break = False
        for block in CONTENU:
            kind = block[0]
            if kind == "h1":
                if not first_h1:
                    story.append(PageBreak())
                first_h1 = False
                story.append(Paragraph(block[1], styles["h1"]))
                if block[1] == "Sommaire":
                    story.append(Spacer(1, 0.15 * cm))
                    rows = []
                    cmd = [
                        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
                        ("LEFTPADDING", (0, 0), (-1, -1), 0),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                        ("LINEBELOW", (0, 0), (-1, -2), 0.25, LINE),
                    ]
                    for idx, (level, text) in enumerate(TOC_ENTRIES):
                        page = str(heading_pages.get(text, "")) if heading_pages else ""
                        style = styles["toc_h1"] if level == "h1" else styles["toc_h2"]
                        rows.append([Paragraph(text, style), Paragraph(page, styles["toc_page"])])
                        if level == "h2":
                            cmd.append(("LEFTPADDING", (0, idx), (0, idx), 14))
                    toc = Table(rows, colWidths=[available - 1.5 * cm, 1.5 * cm])
                    toc.setStyle(TableStyle(cmd))
                    story.append(toc)

                    story.append(Spacer(1, 0.5 * cm))
                    story.append(Paragraph("Liste des figures", styles["h2"]))
                    for caption in FIGURES:
                        page = str(caption_pages.get(caption, "")) if caption_pages else ""
                        story.append(Paragraph(f"{caption}  ·  {page}" if page else caption, styles["list"], bulletText="•"))
                    story.append(Spacer(1, 0.35 * cm))
                    story.append(Paragraph("Liste des tableaux", styles["h2"]))
                    for caption in TABLEAUX:
                        page = str(caption_pages.get(caption, "")) if caption_pages else ""
                        story.append(Paragraph(f"{caption}  ·  {page}" if page else caption, styles["list"], bulletText="•"))
            elif kind == "h2":
                story.append(Paragraph(block[1], styles["h2"]))
            elif kind == "p":
                story.append(Paragraph(block[1], styles["body"]))
            elif kind == "bullets":
                for item in block[1]:
                    story.append(Paragraph(item, styles["bullet"], bulletText="•"))
            elif kind == "quote":
                story.append(Paragraph(block[1], styles["quote"]))
            elif kind == "table":
                headers, rows, caption = block[1], block[2], block[3]
                tab_i += 1
                cap = f"Tableau {tab_i} — {caption}"
                data = [[Paragraph(f"<b>{h}</b>", ParagraphStyle("th", parent=styles["body"], fontSize=7.8, textColor=colors.white, leading=10)) for h in headers]]
                for row in rows:
                    data.append([Paragraph(str(v), ParagraphStyle("td", parent=styles["body"], fontSize=7.5, leading=9.8, spaceAfter=0)) for v in row])
                widths = col_widths(headers, caption, available)
                table = Table(data, colWidths=widths, repeatRows=1)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), DARK),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                    ("GRID", (0, 0), (-1, -1), 0.3, LINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(KeepTogether([Paragraph(cap, styles["tabcaption"]), table]))
                story.append(Spacer(1, 7))
            elif kind == "figure":
                fig_i += 1
                image_path, width_cm, caption = block[1], block[2], block[3]
                img = RLImage(str(ROOT / image_path))
                width = width_cm * cm
                height = width * img.drawHeight / img.drawWidth
                max_height = 18.5 * cm
                if height > max_height:
                    width = max_height * img.drawWidth / img.drawHeight
                    height = max_height
                img.drawWidth, img.drawHeight = width, height
                cap = f"Figure {fig_i} — {caption}"
                story.append(Spacer(1, 4))
                story.append(KeepTogether([img, Paragraph(cap, styles["caption"])]))
            elif kind == "code":
                code_text, caption = block[1], block[2]
                inner = [Paragraph(line.replace(" ", "&nbsp;") if line.startswith(" ") else line, styles["code"]) for line in code_text.split("\n")]
                box = Table([[inner]], colWidths=[available])
                box.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
                    ("BOX", (0, 0), (-1, -1), 0.4, LINE),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]))
                story.append(KeepTogether([box, Paragraph(caption, styles["caption"])]))
            elif kind == "pagebreak":
                story.append(PageBreak())

        doc.build(story, onFirstPage=footer, onLaterPages=footer)
        return doc.headings, doc.captions

    first_headings, first_captions = build_once(io.BytesIO(), None, None)
    build_once(str(path), first_headings, first_captions)


def main() -> None:
    docx_path = DOCS / "Memoire_CELL-ID_AI.docx"
    pdf_path = DOCS / "Memoire_CELL-ID_AI.pdf"
    render_docx(docx_path)
    render_pdf(pdf_path)
    print(f"DOCX : {docx_path} ({docx_path.stat().st_size / 1024:.0f} Ko)")
    print(f"PDF  : {pdf_path} ({pdf_path.stat().st_size / 1024:.0f} Ko)")
    print(f"Figures : {len(FIGURES)} | Tableaux : {len(TABLEAUX)} | Entrées de sommaire : {len(TOC_ENTRIES)}")


if __name__ == "__main__":
    main()
