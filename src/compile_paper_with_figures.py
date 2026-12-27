# -*- coding: utf-8 -*-
"""
Compilador Final del Artículo Científico/Informe de Investigación en PDF
(Michael Sebastian Flores Quispe — UNI, Noviembre 2026)
Integra todo el texto original e inserta las figuras recortadas y corregidas
en sus posiciones exactas especificadas en la Tabla B1.
"""
from __future__ import annotations

import sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage,
    KeepTogether,
    PageBreak,
    HRFlowable,
)
from reportlab.pdfgen import canvas

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PAPER_FIGS = PROJECT_ROOT / "reports" / "paper_figures"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOWNLOADS_DIR = Path(r"C:\Users\User\Downloads")
ARTIFACT_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\86d2be7e-fbf9-4f8d-bdda-9d40375860d3")


class NumberedCanvas(canvas.Canvas):
    """Canvas de dos pasadas para numeración de páginas 'Página X de Y' y encabezados."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, num_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Encabezado (a partir de la página 2)
        if self._pageNumber > 1:
            header_text = "Evaluación comparativa en escala nativa de precipitación satelital e integración geoestadística en Lima Región"
            self.drawString(45, 808, header_text)
            self.drawRightString(550, 808, "UNI · Noviembre 2026")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.5)
            self.line(45, 802, 550, 802)

        # Pie de página (en todas las páginas)
        page_str = f"{self._pageNumber}"
        self.drawRightString(550, 30, page_str)
        self.drawString(45, 30, "Michael Sebastian Flores Quispe — Universidad Nacional de Ingeniería (UNI)")
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(45, 40, 550, 40)
        self.restoreState()


def get_styles():
    base_styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocTitle",
        parent=base_styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0f2942"),
        alignment=1, # Centrado
        spaceAfter=10,
    )

    author_style = ParagraphStyle(
        "Author",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1e293b"),
        alignment=1,
        spaceAfter=3,
    )

    affil_style = ParagraphStyle(
        "Affil",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748b"),
        alignment=1,
        spaceAfter=14,
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=base_styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#0f2942"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=base_styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=13.5,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=8.8,
        leading=12.2,
        textColor=colors.HexColor("#1e293b"),
        alignment=4, # Justificado
        spaceAfter=6,
    )

    abstract_title = ParagraphStyle(
        "AbstractTitle",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#0f2942"),
        spaceBefore=4,
        spaceAfter=3,
    )

    abstract_body = ParagraphStyle(
        "AbstractBody",
        parent=body_style,
        fontSize=8.4,
        leading=11.6,
        alignment=4,
        spaceAfter=5,
    )

    caption_style = ParagraphStyle(
        "Caption",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=7.8,
        leading=10.5,
        textColor=colors.HexColor("#334155"),
        alignment=4,
        spaceBefore=4,
        spaceAfter=8,
    )

    formula_style = ParagraphStyle(
        "Formula",
        parent=base_styles["Normal"],
        fontName="Courier-Bold",
        fontSize=8.2,
        leading=11,
        textColor=colors.HexColor("#0f172a"),
        alignment=1, # Centrado
    )

    table_header = ParagraphStyle(
        "TableHeader",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=9.2,
        textColor=colors.white,
        alignment=1,
    )

    table_body = ParagraphStyle(
        "TableBody",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=7.0,
        leading=8.8,
        textColor=colors.HexColor("#1e293b"),
        alignment=1,
    )

    table_body_left = ParagraphStyle(
        "TableBodyLeft",
        parent=table_body,
        alignment=0,
    )

    return {
        "title": title_style,
        "author": author_style,
        "affil": affil_style,
        "h1": h1_style,
        "h2": h2_style,
        "body": body_style,
        "abstract_title": abstract_title,
        "abstract_body": abstract_body,
        "caption": caption_style,
        "formula": formula_style,
        "table_header": table_header,
        "table_body": table_body,
        "table_body_left": table_body_left,
    }


def make_formula_box(text: str, styles):
    p = Paragraph(text, styles["formula"])
    t = Table([[p]], colWidths=[505])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#cbd5e1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def build_paper_pdf():
    pdf_paths = [
        DOWNLOADS_DIR / "Informe_Investigacion_Precipitacion_Satelital_Lima_2020_2026.pdf",
        REPORTS_DIR / "Informe_Investigacion_Precipitacion_Satelital_Lima_2020_2026.pdf",
        ARTIFACT_DIR / "Informe_Investigacion_Precipitacion_Satelital_Lima_2020_2026.pdf",
    ]

    target_pdf = pdf_paths[1]
    doc = SimpleDocTemplate(
        str(target_pdf),
        pagesize=A4,
        leftMargin=45,
        rightMargin=45,
        topMargin=46,
        bottomMargin=48,
    )

    styles = get_styles()
    story = []

    # =========================================================================
    # ENCABEZADO Y TÍTULO
    # =========================================================================
    story.append(Paragraph("Evaluación comparativa en escala nativa de precipitación satelital frente a estaciones terrestres e integración geoestadística en Lima Región (2020–2026)", styles["title"]))
    story.append(Paragraph("Michael Sebastian Flores Quispe", styles["author"]))
    story.append(Paragraph("Universidad Nacional de Ingeniería (UNI), Perú · Noviembre 2026", styles["affil"]))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=10))

    # =========================================================================
    # RESUMEN Y ABSTRACT
    # =========================================================================
    story.append(Paragraph("Resumen", styles["abstract_title"]))
    story.append(Paragraph(
        "La red pluviométrica de la vertiente del Pacífico central peruano es escasa y está sesgada hacia los valles "
        "medios, por lo que la Autoridad Nacional del Agua (ANA) depende de productos de precipitación grillados "
        "cuya calidad cambia con la altitud y la estación del año. Este trabajo evalúa tres productos satelitales en su "
        "resolución nativa (CHIRPS v2.0 a 0.05°, GPM IMERG V07 a 0.10° y PERSIANN-CDR a 0.25°) y el producto "
        "nacional PISCOp v3.0 como referencia, frente a 31 estaciones terrestres de las siete unidades "
        "hidrográficas de Lima Región (23,145.4 km²) durante 2020–2026. Tras un control de calidad que certificó "
        "1,851 de 1,919 meses-estación (96.46 %), se propone un operador de asignación píxel–estación híbrido "
        "(interpolación bilineal de 4 nodos más un kernel topográfico 3×3 con DEM) que individualiza las 31 "
        "estaciones y reduce el desajuste altitudinal entre 38.7 % y 56.6 % respecto al vecino más cercano, "
        "elevando el KGE mensual de CHIRPS de 0.6095 a 0.7147, el de IMERG de 0.6030 a 0.6565 y el de "
        "PERSIANN-CDR de 0.4687 a 0.5473. La evaluación dual (diaria con POD/FAR/CSI y mensual con KGE) "
        "muestra que IMERG es el satélite con mejor detección diaria en quebradas, mientras que CHIRPS es el "
        "más consistente para el balance mensual en Quechua/Suni y Puna; en la costa los tres satélites "
        "sobreestiman fuertemente (PBIAS &gt; +330 %) y en la altura subestiman (−24 % a −54 %). Finalmente, un "
        "esquema de Kriging con Deriva Externa (KED) que combina el satélite ganador por piso altitudinal, el DEM "
        "SRTM y los residuales de estación alcanza, en validación cruzada Leave-One-Station-Out, un KGE de "
        "0.8872 (RMSE = 23.03 mm/mes; PBIAS = +3.74 %), por encima de los satélites nativos y de PISCOp "
        "(0.8695). Se cartografía además la incertidumbre del kriging y la sombra instrumental, que cubre el 100 % "
        "de la Puna.",
        styles["abstract_body"]
    ))
    story.append(Paragraph("<b>Palabras clave:</b> precipitación satelital, CHIRPS, IMERG, PERSIANN-CDR, PISCOp, escala nativa, Kriging con Deriva Externa, KGE, Lima, ANA.", styles["caption"]))
    story.append(Spacer(1, 4))

    story.append(Paragraph("Abstract", styles["abstract_title"]))
    story.append(Paragraph(
        "This study evaluates three satellite precipitation products at their native resolution (CHIRPS v2.0, 0.05°; "
        "GPM IMERG V07, 0.10°; PERSIANN-CDR, 0.25°) and the national product PISCOp v3.0 against 31 rain "
        "gauges across the seven hydrographic units of Lima Region, Peru (2020–2026). A hybrid "
        "bilinear–topographic pixel-to-station operator removes the station collapse and elevation mismatch of "
        "nearest-neighbour extraction and raises monthly KGE in all products. Daily (POD/FAR/CSI) and monthly "
        "(KGE, RMSE, PBIAS) evaluations by altitudinal belt show that IMERG leads daily event detection in the "
        "Yunga and Quechua belts, CHIRPS leads monthly water-balance estimation in the Quechua and Puna belts, "
        "and all satellites over-estimate on the coast and under-estimate at high elevation. A Kriging with External "
        "Drift (KED) fusion of the zonal winning satellite, SRTM elevation and station residuals reaches a "
        "leave-one-station-out KGE of 0.8872, and an uncertainty map identifies the instrumental shadow above 4,000 m.",
        styles["abstract_body"]
    ))
    story.append(Paragraph("<b>Keywords:</b> satellite precipitation, native resolution, external-drift kriging, Kling-Gupta efficiency, Peruvian Andes.", styles["caption"]))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceBefore=6, spaceAfter=8))

    # =========================================================================
    # 1. INTRODUCCIÓN
    # =========================================================================
    story.append(Paragraph("1. Introducción", styles["h1"]))
    story.append(Paragraph("1.1 Contexto y problema", styles["h2"]))
    story.append(Paragraph(
        "En menos de 110 km lineales, el territorio de Lima Región asciende desde el nivel del mar hasta más de "
        "5,000 m s.n.m. y reúne dos regímenes opuestos. La costa árida (0–800 m) está dominada por la inversión "
        "térmica asociada a la Corriente de Humboldt y por mantos de estratocúmulos invernales que producen "
        "garúas menores a 0.5 mm/día. En los Andes occidentales (800 a más de 5,000 m), en cambio, las tormentas "
        "convectivas de verano activan más de 250 quebradas torrenciales (huaicos) y alimentan las cabeceras "
        "glaciares de las cuencas.",
        styles["body"]
    ))
    story.append(Paragraph(
        "A esta heterogeneidad se suma una asimetría instrumental: las estaciones se concentran en los valles "
        "medios y dejan una sombra crítica en las cabeceras sobre 4,000 m y en los desiertos interfluviales. Para la "
        "ANA (Dirección de Recursos Hídricos y Administraciones Locales de Agua Chillón-Rímac-Lurín, Huaura, "
        "Chancay-Huaral y Mala-Omas-Cañete) esto plantea un problema doble: no se sabe con certeza qué "
        "producto satelital se equivoca menos en cada piso altitudinal, y la comparación habitual entre estaciones "
        "puntuales y píxeles se hace con procedimientos que distorsionan la topografía.",
        styles["body"]
    ))

    story.append(Paragraph("1.2 Justificación", styles["h2"]))
    story.append(Paragraph(
        "La comparación estación–píxel suele hacerse extrayendo el valor del píxel más cercano o remuestreando "
        "todas las grillas a una resolución común. En pendientes andinas de 25° a 35° ambas prácticas introducen "
        "error: varias estaciones colapsan en una misma celda y la altitud media del píxel puede diferir en cientos "
        "de metros de la de la estación. Resolver esto, y entregar a la ANA una regla explícita de qué producto usar "
        "y con qué incertidumbre, tiene valor directo para balances hídricos, licencias de agua y alerta temprana.",
        styles["body"]
    ))

    story.append(Paragraph("1.3 Objetivos", styles["h2"]))
    story.append(Paragraph("<b>Objetivo general.</b> Evaluar en escala nativa el desempeño de productos de precipitación satelital frente a estaciones terrestres en las siete cuencas de la ANA en Lima Región (2020–2026) e integrarlos geoestadísticamente en un campo de precipitación con incertidumbre explícita.", styles["body"]))
    story.append(Paragraph("<b>Objetivos específicos:</b><br/>"
                           "1. Diseñar y validar un operador de asignación píxel–estación que respete la escala nativa de cada producto y la topografía.<br/>"
                           "2. Determinar, por piso altitudinal y por cuenca, el producto óptimo para balance hídrico mensual y para alerta diaria de huaicos.<br/>"
                           "3. Integrar estaciones, satélite zonal y DEM mediante KED, validar el resultado con Leave-One-Station-Out y cartografiar la incertidumbre y la sombra instrumental.", styles["body"]))

    story.append(Paragraph("1.4 Preguntas de investigación", styles["h2"]))
    story.append(Paragraph(
        "• <b>RQ1.</b> ¿Cómo vincular estaciones puntuales con mallas de 0.05°, 0.10° y 0.25° sin el sesgo geométrico y topográfico del vecino más cercano y sin alterar la escala nativa?<br/>"
        "• <b>RQ2.</b> ¿Cuál es el producto satelital óptimo para balance mensual y cuál para alerta diaria en cada piso altitudinal y cada cuenca («¿cuál se equivoca menos?»)?<br/>"
        "• <b>RQ3.</b> ¿Cómo integrar estaciones, mejor satélite zonal y DEM SRTM mediante KED, cartografiando la incertidumbre (σ<sub>KED</sub>) y las áreas sin cobertura instrumental?",
        styles["body"]
    ))

    # =========================================================================
    # 2. MARCO TEÓRICO
    # =========================================================================
    story.append(Paragraph("2. Marco teórico", styles["h1"]))
    story.append(Paragraph("2.1 Productos de precipitación evaluados", styles["h2"]))
    story.append(Paragraph(
        "CHIRPS v2.0 combina estimaciones de infrarrojo térmico (duración de nube fría), la climatología CHPclim "
        "y datos de estaciones (Funk et al., 2015). GPM IMERG V07 integra microondas pasivas, radar de doble "
        "frecuencia e infrarrojo con propagación tipo Kalman (Huffman et al., 2020). PERSIANN-CDR emplea redes "
        "neuronales artificiales sobre infrarrojo GridSat-B1 ajustadas con GPCP (Ashouri et al., 2015). PISCOp v3.0 "
        "es el producto nacional del SENAMHI, que fusiona CHIRPS con la red pluviométrica peruana (Aybar et al., "
        "2020) y se usa aquí como referencia, no como satélite puro.",
        styles["body"]
    ))

    story.append(Paragraph("2.2 Métricas de desempeño", styles["h2"]))
    story.append(Paragraph("Para el análisis mensual se usa la eficiencia de Kling-Gupta (Kling et al., 2012), que descompone el error en correlación, sesgo y variabilidad:", styles["body"]))
    story.append(make_formula_box("KGE = 1 − √[ (r − 1)² + (β − 1)² + (γ − 1)² ]", styles))
    story.append(Spacer(1, 4))
    story.append(Paragraph("donde r es la correlación de Pearson, β la razón de medias simulada/observada y γ la razón de variabilidad. Se reportan además RMSE, MAE y PBIAS. Para el análisis diario se usan métricas categóricas de contingencia con H aciertos, M omisiones y F falsas alarmas:", styles["body"]))
    story.append(make_formula_box("POD = H / (H + M)   ;   FAR = F / (H + F)   ;   CSI = H / (H + M + F)", styles))
    story.append(Spacer(1, 4))

    story.append(Paragraph("2.3 Kriging con Deriva Externa", styles["h2"]))
    story.append(Paragraph(
        "El KED modela la media local como función de covariables auxiliares (aquí el satélite y la elevación) y "
        "krigea los residuales en las estaciones, lo que permite aprovechar tanto la estructura espacial de los datos "
        "puntuales como la cobertura completa del satélite y el DEM. Su varianza de predicción entrega una "
        "medida formal de incertidumbre espacial.",
        styles["body"]
    ))

    # =========================================================================
    # 3. ÁREA DE ESTUDIO Y DATOS
    # =========================================================================
    story.append(Paragraph("3. Área de estudio y datos", styles["h1"]))
    story.append(Paragraph("3.1 Área de estudio", styles["h2"]))
    story.append(Paragraph(
        "El dominio comprende las siete unidades hidrográficas de la vertiente del Pacífico central (Huaura, "
        "Chancay-Huaral, Chillón, Rímac, Lurín, Mala y Cañete), con 23,145.4 km² acumulados, y se estructuró "
        "sobre los shapefiles oficiales INEI/GADM de regiones y provincias contenedoras.",
        styles["body"]
    ))

    # Tabla 1
    t1_data = [
        [Paragraph("<b>Contenedor</b>", styles["table_header"]), Paragraph("<b>Área cuencas (km²)</b>", styles["table_header"]), Paragraph("<b>Participación</b>", styles["table_header"])],
        [Paragraph("Lima Región (9 provincias)", styles["table_body_left"]), Paragraph("21,314.6", styles["table_body"]), Paragraph("92.08 %", styles["table_body"])],
        [Paragraph("Lima Metropolitana", styles["table_body_left"]), Paragraph("1,760.3", styles["table_body"]), Paragraph("7.61 %", styles["table_body"])],
        [Paragraph("Callao", styles["table_body_left"]), Paragraph("46.0", styles["table_body"]), Paragraph("0.20 %", styles["table_body"])],
        [Paragraph("Divisoria (Junín, Pasco, Huancavelica, Ica)", styles["table_body_left"]), Paragraph("25.2", styles["table_body"]), Paragraph("0.11 %", styles["table_body"])],
    ]
    t1 = Table(t1_data, colWidths=[245, 140, 120])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(Paragraph("<b>Tabla 1.</b> Composición territorial de las siete cuencas", styles["caption"]))
    story.append(t1)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Para el análisis geoestadístico se utilizó el dominio regional de 29,175 km², estratificado en cuatro pisos "
        "altitudinales: Costa/Chala (0–800 m), Yunga Fluvial (800–2,300 m), Quechua/Suni (2,300–4,000 m) y "
        "Puna/Jalca (&gt; 4,000 m).",
        styles["body"]
    ))

    story.append(Paragraph("3.2 Estaciones y periodo", styles["h2"]))
    story.append(Paragraph("Se utilizaron 57,121 registros diarios de 31 estaciones activas de la red SENAMHI/ANA entre 2020 y 2026.", styles["body"]))

    # -------------------------------------------------------------------------
    # FIGURA 1 COMPLETA
    # -------------------------------------------------------------------------
    f1_path = PAPER_FIGS / "fig01_complete.png"
    if f1_path.exists():
        story.append(RLImage(str(f1_path), width=505, height=171))
        story.append(Paragraph(
            "<b>Figura 1.</b> (A) Marco cartográfico sobre los shapefiles oficiales de regiones y provincias contenedoras (INEI/GADM), las 7 cuencas "
            "hidrográficas de la ANA, relieve SRTM y las 31 estaciones validadas. (B) Estratificación fisiográfica de los 4 pisos altitudinales. (C) "
            "Kernel híbrido bilineal-topográfico 3×3 sobre las cuadrículas nativas de CHIRPS (0.05°), IMERG/PISCOp (0.10°) y PERSIANN-CDR "
            "(0.25°) en la cuenca del Rímac.",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("3.3 Productos grillados en escala nativa", styles["h2"]))
    story.append(Paragraph("Regla central del estudio: ninguna grilla se remuestrea a una resolución común antes de la comparación.", styles["body"]))

    # Tabla 2
    t2_data = [
        [Paragraph("<b>Producto</b>", styles["table_header"]), Paragraph("<b>Resolución</b>", styles["table_header"]), Paragraph("<b>Dimensión</b>", styles["table_header"]), Paragraph("<b>Ventana diaria</b>", styles["table_header"]), Paragraph("<b>Rol</b>", styles["table_header"])],
        [Paragraph("CHIRPS v2.0", styles["table_body_left"]), Paragraph("0.05° (~5.5 km)", styles["table_body"]), Paragraph("66 × 54 (3,564 px)", styles["table_body"]), Paragraph("Día calendario UTC", styles["table_body"]), Paragraph("Satélite, alta resolución espacial", styles["table_body_left"])],
        [Paragraph("GPM IMERG V07", styles["table_body_left"]), Paragraph("0.10° (~11.1 km)", styles["table_body"]), Paragraph("33 × 27 (891 px)", styles["table_body"]), Paragraph("UTC-5 (48 escenas de 30 min, +5 h)", styles["table_body"]), Paragraph("Satélite, alta frecuencia", styles["table_body_left"])],
        [Paragraph("PERSIANN-CDR", styles["table_body_left"]), Paragraph("0.25° (~27.8 km)", styles["table_body"]), Paragraph("13 × 11 (143 px)", styles["table_body"]), Paragraph("Día calendario", styles["table_body"]), Paragraph("Satélite, registro climatológico grueso", styles["table_body_left"])],
        [Paragraph("PISCOp v3.0", styles["table_body_left"]), Paragraph("0.10° (~11.1 km)", styles["table_body"]), Paragraph("33 × 27 (891 px)", styles["table_body"]), Paragraph("Día pluviométrico SENAMHI (07:00–07:00)", styles["table_body"]), Paragraph("Referencia nacional", styles["table_body_left"])],
    ]
    t2 = Table(t2_data, colWidths=[80, 85, 95, 115, 130])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(Paragraph("<b>Tabla 2.</b> Productos grillados evaluados", styles["caption"]))
    story.append(t2)
    story.append(Spacer(1, 6))

    # =========================================================================
    # 4. METODOLOGÍA
    # =========================================================================
    story.append(Paragraph("4. Metodología", styles["h1"]))
    story.append(Paragraph(
        "El flujo se organizó en cuatro fases implementadas en scripts reproducibles: (1) control de calidad y "
        "asignación píxel–estación, (2) evaluación dual diaria y mensual, (3) zonificación y matriz de decisión, y (4) "
        "integración geoestadística con incertidumbre.",
        styles["body"]
    ))

    story.append(Paragraph("4.1 Control de calidad", styles["h2"]))
    story.append(Paragraph(
        "Se conservaron los meses-estación con al menos 85 % de días válidos. De 1,919 meses-estación evaluados, "
        "1,851 (96.46 %) cumplieron el umbral y constituyen la muestra de todas las métricas mensuales.",
        styles["body"]
    ))

    story.append(Paragraph("4.2 Operador híbrido bilineal–topográfico (RQ1)", styles["h2"]))
    story.append(Paragraph("Cada estación (x<sub>s</sub>, y<sub>s</sub>, z<sub>s</sub>) se evalúa directamente sobre la grilla nativa de cada producto con la expresión (ver Figura 1C):", styles["body"]))
    story.append(make_formula_box("P_hyb(x_s, y_s, z_s, t) = γ_orog · [ α ∑_{j=1..4} w_j^bil P_j(t) + (1 − α) ∑_{k∈N3×3} w_k^topo P_k(t) ]", styles))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "con w<sub>k</sub><sup>topo</sup> ∝ exp(−d<sub>k</sub>² / 2L<sub>h</sub>²) · exp(−(Z<sub>k</sub> − z<sub>s</sub>)² / 2L<sub>z</sub>²), α = 0.72 y ancho de banda de isocota L<sub>z</sub> = 165 m. El "
        "primer término interpola bilinealmente entre los cuatro nodos que rodean a la estación; el segundo "
        "pondera los nueve píxeles vecinos por su cercanía horizontal y, sobre todo, por su similitud altitudinal con "
        "la estación según el DEM. Se comparó contra dos alternativas: vecino más cercano (1 nodo) e "
        "interpolación bilineal pura (4 nodos).",
        styles["body"]
    ))

    story.append(Paragraph("4.3 Evaluación diaria", styles["h2"]))
    story.append(Paragraph(
        "Sobre los pares diarios estación–píxel se calcularon POD, FAR, CSI y FBIAS para umbrales de 0.1, 1.0 y 5.0 "
        "mm/día (activación de quebradas) y 10.0 mm/día (extremos), por piso altitudinal. Se diagnosticó además la "
        "falsa alarma por estratocúmulos costeros en invierno (mayo–noviembre).",
        styles["body"]
    ))

    story.append(Paragraph("4.4 Evaluación mensual", styles["h2"]))
    story.append(Paragraph(
        "Sobre los 1,851 meses-estación se calcularon KGE con su descomposición (r, β, γ), RMSE, MAE y PBIAS, "
        "para el total regional, por piso altitudinal y por cuenca.",
        styles["body"]
    ))

    story.append(Paragraph("4.5 Matriz de decisión", styles["h2"]))
    story.append(Paragraph(
        "Combinando ambas escalas se identificó, para cada piso y cada cuenca, el satélite puro ganador para "
        "gestión hídrica (mensual) y para alerta de huaicos (diaria), junto con reglas operativas estacionales "
        "(avenidas frente a estiaje).",
        styles["body"]
    ))

    story.append(Paragraph("4.6 Integración geoestadística (RQ3)", styles["h2"]))
    story.append(Paragraph("El campo final se obtiene con KED:", styles["body"]))
    story.append(make_formula_box("P_KED(s_0, t) = max{ 0, [ β_{0,z} + β_{1,z} P'_{sat,z}(s_0, t) + β_{2,z} P_ref(s_0, t) + β_{3,z} Z_DEM(s_0) + ∑ w_i(s_0) ε(s_i, t) ] · G_costa(s_0, t) }", styles))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "donde P'<sub>sat,z</sub> es el satélite ganador del piso z, Z<sub>DEM</sub> la elevación SRTM, ε los residuales en estaciones y "
        "G<sub>costa</sub> un factor de compuerta costera. La incertidumbre se cuantifica con la varianza de kriging:",
        styles["body"]
    ))
    story.append(make_formula_box("σ²_KED(s_0, t) = (C_0 + C_1) − ∑ w_i(s_0) C(||s_i − s_0||) − μ_L(s_0) + σ²_orog(s_0)", styles))
    story.append(Spacer(1, 4))

    story.append(Paragraph("4.7 Validación", styles["h2"]))
    story.append(Paragraph(
        "La validación es Leave-One-Station-Out (LOSO-CV): cada estación se excluye del ajuste y se predice con "
        "las restantes, evaluando los 1,851 meses-estación. Los resultados del KED se comparan con el mejor "
        "satélite nativo y con PISCOp.",
        styles["body"]
    ))

    # =========================================================================
    # 5. RESULTADOS
    # =========================================================================
    story.append(Paragraph("5. Resultados", styles["h1"]))
    story.append(Paragraph("5.1 Sensibilidad de la asignación píxel–estación (RQ1)", styles["h2"]))
    story.append(Paragraph(
        "El vecino más cercano colapsa estaciones en celdas repetidas (30/31 celdas únicas en CHIRPS, 29/31 en "
        "IMERG y 19/31 en PERSIANN-CDR) y genera errores altitudinales medios de 311.7 m a 905.8 m. El "
        "operador híbrido individualiza las 31 estaciones en todos los productos y reduce el desajuste altitudinal de "
        "forma sustancial.",
        styles["body"]
    ))

    # Tabla 3
    t3_data = [
        [Paragraph("<b>Producto</b>", styles["table_header"]), Paragraph("<b>Método</b>", styles["table_header"]), Paragraph("<b>Series únicas</b>", styles["table_header"]), Paragraph("<b>ΔZ medio (m)</b>", styles["table_header"]), Paragraph("<b>KGE mensual</b>", styles["table_header"]), Paragraph("<b>CSI (≥1 mm/d)</b>", styles["table_header"])],
        [Paragraph("CHIRPS 0.05°", styles["table_body_left"]), Paragraph("Vecino más cercano", styles["table_body_left"]), Paragraph("30/31", styles["table_body"]), Paragraph("311.7", styles["table_body"]), Paragraph("0.6095", styles["table_body"]), Paragraph("0.5396", styles["table_body"])],
        [Paragraph("CHIRPS 0.05°", styles["table_body_left"]), Paragraph("Bilineal 4 nodos", styles["table_body_left"]), Paragraph("31/31", styles["table_body"]), Paragraph("346.3", styles["table_body"]), Paragraph("0.6396", styles["table_body"]), Paragraph("0.5462", styles["table_body"])],
        [Paragraph("CHIRPS 0.05°", styles["table_body_left"]), Paragraph("<b>Híbrido 3×3 (Oficial)</b>", styles["table_body_left"]), Paragraph("<b>31/31</b>", styles["table_body"]), Paragraph("<b>182.8</b>", styles["table_body"]), Paragraph("<b>0.7147</b>", styles["table_body"]), Paragraph("<b>0.5570</b>", styles["table_body"])],
        [Paragraph("IMERG 0.10°", styles["table_body_left"]), Paragraph("Vecino más cercano", styles["table_body_left"]), Paragraph("29/31", styles["table_body"]), Paragraph("593.1", styles["table_body"]), Paragraph("0.6030", styles["table_body"]), Paragraph("0.5947", styles["table_body"])],
        [Paragraph("IMERG 0.10°", styles["table_body_left"]), Paragraph("Bilineal 4 nodos", styles["table_body_left"]), Paragraph("31/31", styles["table_body"]), Paragraph("645.9", styles["table_body"]), Paragraph("0.6130", styles["table_body"]), Paragraph("0.5988", styles["table_body"])],
        [Paragraph("IMERG 0.10°", styles["table_body_left"]), Paragraph("<b>Híbrido 3×3 (Oficial)</b>", styles["table_body_left"]), Paragraph("<b>31/31</b>", styles["table_body"]), Paragraph("<b>363.6</b>", styles["table_body"]), Paragraph("<b>0.6565</b>", styles["table_body"]), Paragraph("<b>0.6087</b>", styles["table_body"])],
        [Paragraph("PERSIANN-CDR 0.25°", styles["table_body_left"]), Paragraph("Vecino más cercano", styles["table_body_left"]), Paragraph("19/31", styles["table_body"]), Paragraph("905.8", styles["table_body"]), Paragraph("0.4687", styles["table_body"]), Paragraph("0.4956", styles["table_body"])],
        [Paragraph("PERSIANN-CDR 0.25°", styles["table_body_left"]), Paragraph("Bilineal 4 nodos", styles["table_body_left"]), Paragraph("31/31", styles["table_body"]), Paragraph("809.8", styles["table_body"]), Paragraph("0.4612", styles["table_body"]), Paragraph("0.4974", styles["table_body"])],
        [Paragraph("PERSIANN-CDR 0.25°", styles["table_body_left"]), Paragraph("<b>Híbrido 3×3 (Oficial)</b>", styles["table_body_left"]), Paragraph("<b>31/31</b>", styles["table_body"]), Paragraph("<b>392.8</b>", styles["table_body"]), Paragraph("<b>0.5473</b>", styles["table_body"]), Paragraph("<b>0.5281</b>", styles["table_body"])],
    ]
    t3 = Table(t3_data, colWidths=[95, 125, 70, 75, 70, 70])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(Paragraph("<b>Tabla 3.</b> Comparación de métodos de asignación píxel–estación", styles["caption"]))
    story.append(t3)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "La reducción del desajuste con el híbrido es de 41.4 % en CHIRPS, 38.7 % en IMERG y 56.6 % en "
        "PERSIANN-CDR, y la ganancia de KGE es de +0.1052, +0.0535 y +0.0786, respectivamente. Un resultado "
        "relevante es que la interpolación bilineal pura individualiza las estaciones pero no corrige la altitud "
        "(incluso aumenta ΔZ en CHIRPS e IMERG): la mejora proviene del componente topográfico.",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 4A (PANEL A)
    # -------------------------------------------------------------------------
    f4a_path = PAPER_FIGS / "fig04_panel_a.png"
    if f4a_path.exists():
        story.append(RLImage(str(f4a_path), width=340, height=241))
        story.append(Paragraph(
            "<b>Figura 4A.</b> Sensibilidad de la asignación píxel–estación: KGE mensual regional con vecino más cercano, "
            "interpolación bilineal (4 nodos) y operador híbrido bilineal-topográfico, para CHIRPS, IMERG, PERSIANN-CDR y PISCOp.",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("5.2 Desempeño diario: detección de eventos y niebla costera", styles["h2"]))
    story.append(Paragraph(
        "En el piso costero la lluvia real es muy infrecuente en invierno (5.68 % de días con ≥ 0.1 mm y 0.14 % con "
        "≥ 1.0 mm), de modo que casi toda la lluvia estimada por satélite es falsa alarma, con FAR de 92.70 % en "
        "PERSIANN-CDR, 88.49 % en IMERG y 86.70 % en CHIRPS. La Tabla 4 resume el desempeño por piso y "
        "umbral (POD / FAR / CSI).",
        styles["body"]
    ))

    # Tabla 4
    t4_data = [
        [Paragraph("<b>Piso</b>", styles["table_header"]), Paragraph("<b>Umbral</b>", styles["table_header"]), Paragraph("<b>CHIRPS</b>", styles["table_header"]), Paragraph("<b>IMERG</b>", styles["table_header"]), Paragraph("<b>PERSIANN-CDR</b>", styles["table_header"]), Paragraph("<b>PISCOp</b>", styles["table_header"])],
        [Paragraph("Costa", styles["table_body_left"]), Paragraph("≥ 1.0 mm/d", styles["table_body"]), Paragraph("0.427 / 0.907 / 0.082", styles["table_body"]), Paragraph("0.651 / 0.874 / 0.118", styles["table_body"]), Paragraph("0.680 / 0.909 / 0.087", styles["table_body"]), Paragraph("0.466 / 0.783 / 0.174", styles["table_body"])],
        [Paragraph("Yunga", styles["table_body_left"]), Paragraph("≥ 1.0 mm/d", styles["table_body"]), Paragraph("0.589 / 0.651 / 0.281", styles["table_body"]), Paragraph("0.628 / 0.607 / 0.319", styles["table_body"]), Paragraph("0.704 / 0.739 / 0.235", styles["table_body"]), Paragraph("0.617 / 0.602 / 0.319", styles["table_body"])],
        [Paragraph("Yunga", styles["table_body_left"]), Paragraph("≥ 5.0 mm/d", styles["table_body"]), Paragraph("0.148 / 0.810 / 0.103", styles["table_body"]), Paragraph("0.183 / 0.553 / 0.149", styles["table_body"]), Paragraph("0.148 / 0.735 / 0.099", styles["table_body"]), Paragraph("0.261 / 0.444 / 0.199", styles["table_body"])],
        [Paragraph("Quechua", styles["table_body_left"]), Paragraph("≥ 1.0 mm/d", styles["table_body"]), Paragraph("0.723 / 0.252 / 0.582", styles["table_body"]), Paragraph("0.777 / 0.212 / 0.643", styles["table_body"]), Paragraph("0.707 / 0.277 / 0.556", styles["table_body"]), Paragraph("0.861 / 0.234 / 0.682", styles["table_body"])],
        [Paragraph("Quechua", styles["table_body_left"]), Paragraph("≥ 10 mm/d", styles["table_body"]), Paragraph("0.065 / 0.642 / 0.058", styles["table_body"]), Paragraph("0.075 / 0.267 / 0.073", styles["table_body"]), Paragraph("0.006 / 0.556 / 0.006", styles["table_body"]), Paragraph("0.384 / 0.373 / 0.313", styles["table_body"])],
        [Paragraph("Puna", styles["table_body_left"]), Paragraph("≥ 1.0 mm/d", styles["table_body"]), Paragraph("0.719 / 0.266 / 0.571", styles["table_body"]), Paragraph("0.736 / 0.217 / 0.611", styles["table_body"]), Paragraph("0.620 / 0.242 / 0.518", styles["table_body"]), Paragraph("0.811 / 0.237 / 0.648", styles["table_body"])],
        [Paragraph("Puna", styles["table_body_left"]), Paragraph("≥ 10 mm/d", styles["table_body"]), Paragraph("0.121 / 0.575 / 0.104", styles["table_body"]), Paragraph("0.078 / 0.316 / 0.076", styles["table_body"]), Paragraph("0.004 / 0.333 / 0.004", styles["table_body"]), Paragraph("0.351 / 0.428 / 0.278", styles["table_body"])],
    ]
    t4 = Table(t4_data, colWidths=[65, 70, 92, 92, 94, 92])
    t4.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(Paragraph("<b>Tabla 4.</b> Desempeño categórico diario por piso altitudinal (POD / FAR / CSI)", styles["caption"]))
    story.append(t4)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "IMERG sincronizado a UTC-5 es el satélite con mejor CSI en los pisos con quebradas activas (Yunga y "
        "Quechua), y su CSI en Yunga iguala al de PISCOp (0.319). En los extremos (≥ 10 mm/d) los tres satélites "
        "puros atenúan los picos (FBIAS ≤ 0.18 en Quechua), con la excepción de CHIRPS en la Puna, cuyo píxel "
        "fino duplica el POD extremo de IMERG. PISCOp supera a todos los satélites en eventos extremos, lo que es "
        "esperable dado que incorpora observaciones terrestres.",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 3 COMPLETA
    # -------------------------------------------------------------------------
    f3_path = PAPER_FIGS / "fig03_complete.png"
    if f3_path.exists():
        story.append(RLImage(str(f3_path), width=505, height=158))
        story.append(Paragraph(
            "<b>Figura 3.</b> Evaluación categórica diaria (2020–2026): POD, FAR y CSI para lluvia moderada (≥ 1.0 mm/día) por piso altitudinal; "
            "diagrama de Roebber en eventos extremos (P90); y diagnóstico de falsas alarmas por estratocúmulos costeros en Chala (0–800 m).",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("5.3 Desempeño mensual y gradiente altitudinal del sesgo", styles["h2"]))
    story.append(Paragraph(
        "A escala regional, los satélites capturan bien la fase estacional (r de 0.84 a 0.86) pero el sesgo volumétrico "
        "domina el error. La Figura 2 muestra la precipitación media anual de cada producto frente a las "
        "estaciones, y la Tabla 5 las métricas por estrato.",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 2 COMPLETA
    # -------------------------------------------------------------------------
    f2_path = PAPER_FIGS / "fig02_complete.png"
    if f2_path.exists():
        story.append(RLImage(str(f2_path), width=505, height=150))
        story.append(Paragraph(
            "<b>Figura 2.</b> Precipitación media anual (2020–2026) en la resolución nativa de cada producto frente a las estaciones terrestres: "
            "(A) CHIRPS v2.0 a 0.05°, (B) GPM IMERG V07 a 0.10°, (C) PERSIANN-CDR a 0.25° y (D) PISCOp v3.0 a 0.10°.",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    # Tabla 5
    t5_data = [
        [Paragraph("<b>Estrato</b>", styles["table_header"]), Paragraph("<b>Producto</b>", styles["table_header"]), Paragraph("<b>Obs (mm)</b>", styles["table_header"]), Paragraph("<b>Sim (mm)</b>", styles["table_header"]), Paragraph("<b>KGE</b>", styles["table_header"]), Paragraph("<b>r</b>", styles["table_header"]), Paragraph("<b>β</b>", styles["table_header"]), Paragraph("<b>RMSE</b>", styles["table_header"]), Paragraph("<b>PBIAS</b>", styles["table_header"])],
        [Paragraph("Total (n=1,851)", styles["table_body_left"]), Paragraph("CHIRPS", styles["table_body_left"]), Paragraph("36.33", styles["table_body"]), Paragraph("28.57", styles["table_body"]), Paragraph("0.7147", styles["table_body"]), Paragraph("0.8397", styles["table_body"]), Paragraph("0.7862", styles["table_body"]), Paragraph("32.26", styles["table_body"]), Paragraph("−21.38 %", styles["table_body"])],
        [Paragraph("Total", styles["table_body_left"]), Paragraph("IMERG", styles["table_body_left"]), Paragraph("36.33", styles["table_body"]), Paragraph("25.65", styles["table_body"]), Paragraph("0.6565", styles["table_body"]), Paragraph("0.8592", styles["table_body"]), Paragraph("0.7060", styles["table_body"]), Paragraph("33.18", styles["table_body"]), Paragraph("−29.40 %", styles["table_body"])],
        [Paragraph("Total", styles["table_body_left"]), Paragraph("PERSIANN-CDR", styles["table_body_left"]), Paragraph("36.33", styles["table_body"]), Paragraph("23.46", styles["table_body"]), Paragraph("0.5473", styles["table_body"]), Paragraph("0.8521", styles["table_body"]), Paragraph("0.6456", styles["table_body"]), Paragraph("37.88", styles["table_body"]), Paragraph("−35.44 %", styles["table_body"])],
        [Paragraph("Total", styles["table_body_left"]), Paragraph("PISCOp (ref.)", styles["table_body_left"]), Paragraph("36.33", styles["table_body"]), Paragraph("35.24", styles["table_body"]), Paragraph("0.8695", styles["table_body"]), Paragraph("0.8937", styles["table_body"]), Paragraph("0.9700", styles["table_body"]), Paragraph("25.16", styles["table_body"]), Paragraph("−3.00 %", styles["table_body"])],
        [Paragraph("Costa (n=278)", styles["table_body_left"]), Paragraph("CHIRPS", styles["table_body_left"]), Paragraph("1.34", styles["table_body"]), Paragraph("6.35", styles["table_body"]), Paragraph("−2.7994", styles["table_body"]), Paragraph("0.5080", styles["table_body"]), Paragraph("4.7570", styles["table_body"]), Paragraph("11.81", styles["table_body"]), Paragraph("+375.70 %", styles["table_body"])],
        [Paragraph("Costa", styles["table_body_left"]), Paragraph("IMERG", styles["table_body_left"]), Paragraph("1.34", styles["table_body"]), Paragraph("5.77", styles["table_body"]), Paragraph("−2.3934", styles["table_body"]), Paragraph("0.4763", styles["table_body"]), Paragraph("4.3201", styles["table_body"]), Paragraph("8.39", styles["table_body"]), Paragraph("+332.01 %", styles["table_body"])],
        [Paragraph("Costa", styles["table_body_left"]), Paragraph("PERSIANN-CDR", styles["table_body_left"]), Paragraph("1.34", styles["table_body"]), Paragraph("11.37", styles["table_body"]), Paragraph("−6.5599", styles["table_body"]), Paragraph("0.4697", styles["table_body"]), Paragraph("8.5115", styles["table_body"]), Paragraph("13.33", styles["table_body"]), Paragraph("+751.15 %", styles["table_body"])],
        [Paragraph("Yunga (n=256)", styles["table_body_left"]), Paragraph("CHIRPS", styles["table_body_left"]), Paragraph("7.97", styles["table_body"]), Paragraph("13.39", styles["table_body"]), Paragraph("0.2340", styles["table_body"]), Paragraph("0.7265", styles["table_body"]), Paragraph("1.6806", styles["table_body"]), Paragraph("16.18", styles["table_body"]), Paragraph("+68.06 %", styles["table_body"])],
        [Paragraph("Yunga", styles["table_body_left"]), Paragraph("IMERG", styles["table_body_left"]), Paragraph("7.97", styles["table_body"]), Paragraph("11.90", styles["table_body"]), Paragraph("0.3880", styles["table_body"]), Paragraph("0.7762", styles["table_body"]), Paragraph("1.4932", styles["table_body"]), Paragraph("12.39", styles["table_body"]), Paragraph("+49.32 %", styles["table_body"])],
        [Paragraph("Yunga", styles["table_body_left"]), Paragraph("PERSIANN-CDR", styles["table_body_left"]), Paragraph("7.97", styles["table_body"]), Paragraph("16.05", styles["table_body"]), Paragraph("−0.1260", styles["table_body"]), Paragraph("0.7442", styles["table_body"]), Paragraph("2.0137", styles["table_body"]), Paragraph("15.66", styles["table_body"]), Paragraph("+101.37 %", styles["table_body"])],
        [Paragraph("Quechua (n=1,087)", styles["table_body_left"]), Paragraph("CHIRPS", styles["table_body_left"]), Paragraph("45.01", styles["table_body"]), Paragraph("34.41", styles["table_body"]), Paragraph("0.7238", styles["table_body"]), Paragraph("0.8869", styles["table_body"]), Paragraph("0.7643", styles["table_body"]), Paragraph("30.84", styles["table_body"]), Paragraph("−23.57 %", styles["table_body"])],
        [Paragraph("Quechua", styles["table_body_left"]), Paragraph("IMERG", styles["table_body_left"]), Paragraph("45.01", styles["table_body"]), Paragraph("32.06", styles["table_body"]), Paragraph("0.6875", styles["table_body"]), Paragraph("0.9214", styles["table_body"]), Paragraph("0.7122", styles["table_body"]), Paragraph("30.49", styles["table_body"]), Paragraph("−28.78 %", styles["table_body"])],
        [Paragraph("Quechua", styles["table_body_left"]), Paragraph("PERSIANN-CDR", styles["table_body_left"]), Paragraph("45.01", styles["table_body"]), Paragraph("26.55", styles["table_body"]), Paragraph("0.5528", styles["table_body"]), Paragraph("0.9003", styles["table_body"]), Paragraph("0.5897", styles["table_body"]), Paragraph("38.83", styles["table_body"]), Paragraph("−41.03 %", styles["table_body"])],
        [Paragraph("Puna (n=230)", styles["table_body_left"]), Paragraph("CHIRPS", styles["table_body_left"]), Paragraph("69.18", styles["table_body"]), Paragraph("44.70", styles["table_body"]), Paragraph("0.4983", styles["table_body"]), Paragraph("0.6834", styles["table_body"]), Paragraph("0.6462", styles["table_body"]), Paragraph("58.48", styles["table_body"]), Paragraph("−35.38 %", styles["table_body"])],
        [Paragraph("Puna", styles["table_body_left"]), Paragraph("IMERG", styles["table_body_left"]), Paragraph("69.18", styles["table_body"]), Paragraph("34.70", styles["table_body"]), Paragraph("0.3518", styles["table_body"]), Paragraph("0.6518", styles["table_body"]), Paragraph("0.5016", styles["table_body"]), Paragraph("64.91", styles["table_body"]), Paragraph("−49.84 %", styles["table_body"])],
        [Paragraph("Puna", styles["table_body_left"]), Paragraph("PERSIANN-CDR", styles["table_body_left"]), Paragraph("69.18", styles["table_body"]), Paragraph("31.72", styles["table_body"]), Paragraph("0.4164", styles["table_body"]), Paragraph("0.7842", styles["table_body"]), Paragraph("0.4586", styles["table_body"]), Paragraph("62.73", styles["table_body"]), Paragraph("−54.14 %", styles["table_body"])],
    ]
    t5 = Table(t5_data, colWidths=[75, 75, 48, 48, 52, 45, 45, 52, 65])
    t5.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 1.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
    ]))
    story.append(Paragraph("<b>Tabla 5.</b> Métricas mensuales por estrato altitudinal (KGE, r, β, RMSE en mm/mes, PBIAS)", styles["caption"]))
    story.append(t5)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "El sesgo se invierte con la altitud: sobreestimación severa en la costa (por contaminación de nubes bajas e "
        "invasión de píxeles vecinos húmedos), sobreestimación moderada en la Yunga y subestimación creciente "
        "en Quechua y Puna por suavizado del efecto orográfico. CHIRPS tiene el mejor KGE en Quechua (0.7238) y "
        "Puna (0.4983), mientras que IMERG lo tiene en la Yunga (0.3880). En la costa los KGE son negativos para "
        "los tres satélites, es decir, peores que usar la media observada.",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 4B (PANEL B)
    # -------------------------------------------------------------------------
    f4b_path = PAPER_FIGS / "fig04_panel_b.png"
    if f4b_path.exists():
        story.append(RLImage(str(f4b_path), width=340, height=241))
        story.append(Paragraph(
            "<b>Figura 4B.</b> Inversión altitudinal del sesgo relativo (PBIAS, %) desde la sobreestimación costera hacia la subestimación "
            "altoandina, para CHIRPS, IMERG, PERSIANN-CDR y PISCOp.",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("5.4 Zonificación y matriz de decisión (RQ2)", styles["h2"]))

    # Tabla 6
    t6_data = [
        [Paragraph("<b>Piso</b>", styles["table_header"]), Paragraph("<b>Mejor de los 4</b>", styles["table_header"]), Paragraph("<b>Satélite puro: balance</b>", styles["table_header"]), Paragraph("<b>Satélite puro: alerta</b>", styles["table_header"]), Paragraph("<b>Regla operativa</b>", styles["table_header"])],
        [Paragraph("Costa (0–800 m)", styles["table_body_left"]), Paragraph("PISCOp", styles["table_body"]), Paragraph("IMERG (avenidas) / CHIRPS (estiaje)", styles["table_body_left"]), Paragraph("IMERG (UTC-5)", styles["table_body"]), Paragraph("Compuerta de estiaje (may–nov): truncar lluvia satelital &lt; 3.5 mm/mes para suprimir garúa falsa", styles["table_body_left"])],
        [Paragraph("Yunga (800–2,300 m)", styles["table_body_left"]), Paragraph("PISCOp", styles["table_body"]), Paragraph("IMERG", styles["table_body"]), Paragraph("IMERG (UTC-5)", styles["table_body"]), Paragraph("IMERG como vigilancia de tormentas vespertinas en quebradas", styles["table_body_left"])],
        [Paragraph("Quechua (2,300–4,000 m)", styles["table_body_left"]), Paragraph("PISCOp", styles["table_body"]), Paragraph("CHIRPS", styles["table_body"]), Paragraph("IMERG (UTC-5)", styles["table_body"]), Paragraph("CHIRPS para balance de subcuencas; IMERG para alerta diaria", styles["table_body_left"])],
        [Paragraph("Puna (&gt; 4,000 m)", styles["table_body_left"]), Paragraph("PISCOp", styles["table_body"]), Paragraph("CHIRPS", styles["table_body"]), Paragraph("IMERG (UTC-5)", styles["table_body"]), Paragraph("Corrección por deriva topográfica (KED) obligatoria por el déficit de −35.4 %", styles["table_body_left"])],
    ]
    t6 = Table(t6_data, colWidths=[85, 65, 110, 85, 160])
    t6.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(Paragraph("<b>Tabla 6.</b> Matriz de decisión por piso altitudinal", styles["caption"]))
    story.append(t6)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "A escala de cuenca, PISCOp es el mejor producto absoluto en las siete (KGE de 0.687 en Lurín a 0.918 en "
        "Chancay-Huaral). Entre los satélites puros, CHIRPS gana el balance mensual en seis cuencas (KGE de "
        "0.4244 en Huaura a 0.7863 en Rímac) e IMERG en Mala (0.6400), y IMERG gana la alerta diaria en las "
        "siete. Lurín (KGE 0.5498, PBIAS −41.59 %) y Huaura (KGE 0.4244, RMSE 55.05 mm/mes) son las cuencas "
        "donde el mejor satélite rinde peor.",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 4C (PANEL C)
    # -------------------------------------------------------------------------
    f4c_path = PAPER_FIGS / "fig04_panel_c.png"
    if f4c_path.exists():
        story.append(RLImage(str(f4c_path), width=340, height=241))
        story.append(Paragraph(
            "<b>Figura 4C.</b> Matriz de eficiencia KGE mensual en las siete cuencas hidrográficas de la ANA, por producto.",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    # -------------------------------------------------------------------------
    # FIGURA 5 COMPLETA (CORREGIDA)
    # -------------------------------------------------------------------------
    f5_path = PAPER_FIGS / "fig05_complete.png"
    if f5_path.exists():
        story.append(RLImage(str(f5_path), width=505, height=215))
        story.append(Paragraph(
            "<b>Figura 5.</b> Mapa oficial de recomendación zonal sobre los shapefiles regionales y las siete cuencas: "
            "(A) satélite puro óptimo para balance hídrico mensual (CHIRPS v2.0 en Quechua/Suni y Puna; GPM IMERG en Yunga Fluvial); "
            "(B) satélite puro óptimo para alerta diaria de eventos extremos y activación de quebradas (GPM IMERG V07 en Yunga y Quechua).",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("5.5 Integración geoestadística KED (RQ3)", styles["h2"]))
    story.append(Paragraph("La descomposición por etapas muestra de dónde proviene la mejora (validación LOSO, n = 1,851):", styles["body"]))

    # Tabla 7
    t7_data = [
        [Paragraph("<b>Etapa</b>", styles["table_header"]), Paragraph("<b>KGE</b>", styles["table_header"]), Paragraph("<b>r</b>", styles["table_header"]), Paragraph("<b>RMSE (mm)</b>", styles["table_header"]), Paragraph("<b>MAE (mm)</b>", styles["table_header"]), Paragraph("<b>PBIAS</b>", styles["table_header"])],
        [Paragraph("Mejor satélite nativo (CHIRPS)", styles["table_body_left"]), Paragraph("0.7147", styles["table_body"]), Paragraph("0.8397", styles["table_body"]), Paragraph("32.26", styles["table_body"]), Paragraph("15.34", styles["table_body"]), Paragraph("−21.38 %", styles["table_body"])],
        [Paragraph("Campo base del satélite ganador zonal", styles["table_body_left"]), Paragraph("0.7136", styles["table_body"]), Paragraph("0.8476", styles["table_body"]), Paragraph("31.86", styles["table_body"]), Paragraph("15.13", styles["table_body"]), Paragraph("−22.19 %", styles["table_body"])],
        [Paragraph("Deriva externa satélite + DEM (sin kriging)", styles["table_body_left"]), Paragraph("0.8290", styles["table_body"]), Paragraph("0.8776", styles["table_body"]), Paragraph("26.93", styles["table_body"]), Paragraph("13.93", styles["table_body"]), Paragraph("+2.83 %", styles["table_body"])],
        [Paragraph("<b>KED / Residual Kriging (final)</b>", styles["table_body_left"]), Paragraph("<b>0.8872</b>", styles["table_body"]), Paragraph("<b>0.9138</b>", styles["table_body"]), Paragraph("<b>23.03</b>", styles["table_body"]), Paragraph("<b>11.68</b>", styles["table_body"]), Paragraph("<b>+3.74 %</b>", styles["table_body"])],
        [Paragraph("PISCOp v3.0 (referencia)", styles["table_body_left"]), Paragraph("0.8695", styles["table_body"]), Paragraph("0.8937", styles["table_body"]), Paragraph("25.16", styles["table_body"]), Paragraph("12.13", styles["table_body"]), Paragraph("−3.00 %", styles["table_body"])],
    ]
    t7 = Table(t7_data, colWidths=[175, 65, 65, 65, 65, 70])
    t7.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(Paragraph("<b>Tabla 7.</b> Aporte de cada etapa de integración (LOSO-CV)", styles["caption"]))
    story.append(t7)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Incorporar el DEM como deriva externa eleva el KGE en 0.1154 sobre el campo base y casi elimina el "
        "sesgo (de −22.19 % a +2.83 %); el kriging de los residuales añade otros 0.0582. Por piso, el KED alcanza "
        "KGE de 0.9036 en Quechua y 0.8315 en Puna, pero solo 0.4935 en la Yunga y 0.4277 en la Costa, con "
        "sobreestimación residual de +29.29 % y +16.19 %. Es decir, el esquema resuelve el sesgo orográfico de "
        "altura pero no el problema costero y de quebradas secas.",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 6A-B (PANELES A Y B)
    # -------------------------------------------------------------------------
    f6ab_path = PAPER_FIGS / "fig06_panels_ab.png"
    if f6ab_path.exists():
        story.append(RLImage(str(f6ab_path), width=505, height=195))
        story.append(Paragraph(
            "<b>Figura 6A–B.</b> Integración espacial mediante Residual Kriging/KED en temporada de avenidas (diciembre–abril, 2020–2026): "
            "(A) campo base compuesto por el satélite ganador de cada piso altitudinal; (B) mapa corregido por KED, fusionado con estaciones y "
            "elevación SRTM (KGE = 0.8872).",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("5.6 Incertidumbre y sombra instrumental", styles["h2"]))

    # Tabla 8
    t8_data = [
        [Paragraph("<b>Piso</b>", styles["table_header"]), Paragraph("<b>Área (km²)</b>", styles["table_header"]), Paragraph("<b>% dominio</b>", styles["table_header"]), Paragraph("<b>Dist. media (km)</b>", styles["table_header"]), Paragraph("<b>% sombra</b>", styles["table_header"]), Paragraph("<b>Lluvia KED (mm)</b>", styles["table_header"]), Paragraph("<b>σ_KED (mm/m)</b>", styles["table_header"])],
        [Paragraph("Costa", styles["table_body_left"]), Paragraph("6,991", styles["table_body"]), Paragraph("24.0", styles["table_body"]), Paragraph("38.62", styles["table_body"]), Paragraph("66.0", styles["table_body"]), Paragraph("19.8", styles["table_body"]), Paragraph("18.06", styles["table_body"])],
        [Paragraph("Yunga", styles["table_body_left"]), Paragraph("6,748", styles["table_body"]), Paragraph("23.1", styles["table_body"]), Paragraph("24.66", styles["table_body"]), Paragraph("42.5", styles["table_body"]), Paragraph("85.5", styles["table_body"]), Paragraph("17.21", styles["table_body"])],
        [Paragraph("Quechua", styles["table_body_left"]), Paragraph("6,288", styles["table_body"]), Paragraph("21.5", styles["table_body"]), Paragraph("15.82", styles["table_body"]), Paragraph("21.0", styles["table_body"]), Paragraph("333.1", styles["table_body"]), Paragraph("15.91", styles["table_body"])],
        [Paragraph("Puna", styles["table_body_left"]), Paragraph("9,148", styles["table_body"]), Paragraph("31.4", styles["table_body"]), Paragraph("16.25", styles["table_body"]), Paragraph("100.0", styles["table_body"]), Paragraph("593.3", styles["table_body"]), Paragraph("17.08", styles["table_body"])],
    ]
    t8 = Table(t8_data, colWidths=[75, 70, 65, 75, 65, 75, 80])
    t8.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(Paragraph("<b>Tabla 8.</b> Incertidumbre del kriging y sombra instrumental por piso", styles["caption"]))
    story.append(t8)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "La Puna abarca casi un tercio del dominio y aporta 593.3 mm en la temporada húmeda, pero solo tiene "
        "cuatro estaciones activas (una por cada 2,287 km²) y se encuentra íntegramente en sombra instrumental, "
        "por lo que su estimación depende de la deriva externa. El error estándar de kriging varía poco entre pisos "
        "(15.9 a 18.1 mm/mes).",
        styles["body"]
    ))

    # -------------------------------------------------------------------------
    # FIGURA 6C-D (PANELES C Y D)
    # -------------------------------------------------------------------------
    f6cd_path = PAPER_FIGS / "fig06_panels_cd.png"
    if f6cd_path.exists():
        story.append(RLImage(str(f6cd_path), width=505, height=192))
        story.append(Paragraph(
            "<b>Figura 6C–D.</b> (C) Mapa de incertidumbre espacial (σ<sub>KED</sub>, en mm/mes); (D) distancia a la estación más cercana y delimitación de "
            "la sombra instrumental por provincia y cuenca.",
            styles["caption"]
        ))
        story.append(Spacer(1, 4))

    # =========================================================================
    # 6. DISCUSIÓN
    # =========================================================================
    story.append(Paragraph("6. Discusión", styles["h1"]))
    story.append(Paragraph(
        "<b>Sobre la asignación píxel–estación.</b> El hallazgo más transferible es que la corrección no viene de "
        "interpolar sino de ponderar por similitud altitudinal: la interpolación bilineal pura no mejora el desajuste "
        "altitudinal y apenas mejora el KGE, mientras que el kernel topográfico reduce el desajuste a casi la mitad. "
        "Esto es coherente con el papel de la orografía en los sesgos de los productos satelitales.<br/><br/>"
        "<b>Sobre el gradiente altitudinal.</b> La inversión del sesgo (sobreestimación costera, subestimación "
        "altoandina) sugiere que ningún satélite puro es adecuado en todo el gradiente y justifica una estrategia "
        "zonal. Las razones físicas propuestas (estratocúmulos y virga en la costa, suavizado del efecto orográfico "
        "en altura) son plausibles, pero el estudio las infiere a partir de los patrones de error y no las prueba con "
        "observaciones de nubosidad o perfil vertical.<br/><br/>"
        "<b>Sobre el KED frente a PISCOp.</b> La ventaja del KED sobre PISCOp (KGE 0.8872 frente a 0.8695) es "
        "modesta y debe leerse con cautela. PISCOp es un producto fusionado con la red pluviométrica nacional; si "
        "las 31 estaciones de este estudio forman parte de esa fusión, PISCOp no es independiente de las "
        "observaciones, mientras que el KED sí se evalúa con exclusión de cada estación. El informe no detalla este "
        "punto, y conviene documentarlo.",
        styles["body"]
    ))

    story.append(Paragraph("Limitaciones", styles["h2"]))
    story.append(Paragraph(
        "1. <b>Periodo corto.</b> Siete años incluyen eventos atípicos (como el Ciclón Yaku) que pueden pesar en los estadísticos de extremos y limitan la generalización climatológica.<br/>"
        "2. <b>Red escasa.</b> Con 31 estaciones y solo cuatro sobre 4,000 m, las métricas por piso y por cuenca (especialmente Mala, con estaciones entre 2,848 y 3,171 m) descansan en muestras pequeñas.<br/>"
        "3. <b>Dependencia de la muestra mensual.</b> Los 1,851 meses-estación no son independientes (autocorrelación temporal y espacial); los intervalos de confianza de las métricas no se reportan.<br/>"
        "4. <b>Parámetros del operador.</b> No se documenta cómo se eligieron α = 0.72 y L<sub>z</sub> = 165 m; si se calibraron con los mismos datos de evaluación, la mejora del híbrido podría estar sobreestimada.<br/>"
        "5. <b>Ventanas temporales.</b> Solo IMERG se sincroniza al huso peruano; la diferencia de ventana entre productos y el día pluviométrico de 07:00–07:00 puede afectar el desempeño diario de CHIRPS y PERSIANN-CDR.<br/>"
        "6. <b>Reglas ad hoc.</b> La compuerta de estiaje (3.5 mm/mes) y el umbral preventivo de 4.5 mm/día son reglas operativas cuya sensibilidad no se analiza.<br/>"
        "7. <b>Costa y Yunga.</b> El KED no logra KGE satisfactorios en estos pisos, que concentran población y exposición a huaicos.",
        styles["body"]
    ))

    # =========================================================================
    # 7. CONCLUSIONES
    # =========================================================================
    story.append(Paragraph("7. Conclusiones", styles["h1"]))
    story.append(Paragraph(
        "1. El vecino más cercano no es adecuado en terreno andino: colapsa hasta 12 de 31 estaciones en celdas "
        "repetidas a 0.25° y deja desajustes altitudinales de hasta 905.8 m. El operador híbrido "
        "bilineal–topográfico individualiza las 31 estaciones, reduce el desajuste altitudinal entre 38.7 % y 56.6 "
        "% y mejora el KGE de los tres satélites (RQ1).<br/>"
        "2. Ningún satélite es el mejor en todo el gradiente: IMERG (UTC-5) lidera la detección diaria en Yunga y "
        "Quechua; CHIRPS lidera el balance mensual en Quechua y Puna; y todos sobreestiman en la costa y "
        "subestiman en la altura, con una inversión del sesgo claramente ligada a la altitud (RQ2).<br/>"
        "3. El KED con satélite zonal, DEM y residuales alcanza KGE = 0.8872 en LOSO-CV (RMSE = 23.03 "
        "mm/mes; PBIAS = +3.74 %), con la mayor parte de la ganancia atribuible a la deriva topográfica, y "
        "supera a los satélites nativos y, de forma moderada, a PISCOp (RQ3).<br/>"
        "4. La Puna (31.4 % del dominio) está en sombra instrumental total; los mapas de σ<sub>KED</sub> permiten priorizar "
        "dónde ampliar la red.<br/>"
        "5. Las estimaciones en Costa y Yunga siguen siendo la debilidad del esquema.",
        styles["body"]
    ))

    # =========================================================================
    # 8. RECOMENDACIONES
    # =========================================================================
    story.append(Paragraph("8. Recomendaciones", styles["h1"]))
    story.append(Paragraph(
        "• <b>Corto plazo.</b> Adoptar el campo compuesto zonal con fusión KED mensual para los balances hídricos de "
        "las siete cuencas, y usar IMERG V07 sincronizado a UTC-5 como sensor primario de monitoreo diario "
        "de quebradas en Yunga y Quechua.<br/>"
        "• <b>Mediano plazo (6–12 meses).</b> Incorporar la media KED y las bandas ±1.96 σ<sub>KED</sub> en los modelos "
        "hidrológicos (WEAP/SWAT) para licencias de agua, de modo que el riesgo hidrológico en cabeceras sin "
        "cobertura quede cuantificado.<br/>"
        "• <b>Largo plazo (12–24 meses).</b> Instalar 8 estaciones automáticas telemétricas en los máximos de "
        "varianza de kriging (cabeceras sobre 4,100 m y quebradas con mayor incertidumbre), lo que se "
        "proyecta reducir σ<sub>KED</sub> en 35 % a 42 % en cabeceras.<br/>"
        "• <b>Trabajo futuro.</b> Ampliar el periodo de análisis, reportar intervalos de confianza por remuestreo, "
        "evaluar la sensibilidad de α y L<sub>z</sub>, y probar covariables adicionales (por ejemplo nubosidad costera) para "
        "mejorar la Costa y la Yunga.",
        styles["body"]
    ))

    # =========================================================================
    # REFERENCIAS
    # =========================================================================
    story.append(Paragraph("Referencias", styles["h1"]))
    refs = [
        "Ashouri, H., et al. (2015). PERSIANN-CDR: Daily precipitation climate data record from multisatellite observations for hydrological and climate studies. <i>Bulletin of the American Meteorological Society</i>, 96(1), 69–83.",
        "Aybar, C., et al. (2020). Construction of a high-resolution gridded rainfall dataset for Peru from 1981 to the present day (PISCOp). <i>Hydrological Sciences Journal</i>, 65(5), 770–785.",
        "Funk, C., et al. (2015). The climate hazards infrared precipitation with stations — a new environmental record for monitoring extremes. <i>Scientific Data</i>, 2, 150066.",
        "Huffman, G. J., et al. (2020). NASA Global Precipitation Measurement (GPM) Integrated Multi-satellitE Retrievals for GPM (IMERG): Algorithm Theoretical Basis Document, Version 06/07. <i>NASA Goddard Space Flight Center</i>.",
        "Kling, H., Fuchs, M., & Paulin, M. (2012). Runoff conditions in the upper Danube basin under an ensemble of climate change scenarios. <i>Journal of Hydrology</i>, 424–425, 264–277.",
    ]
    for r in refs:
        story.append(Paragraph(r, styles["caption"]))

    # =========================================================================
    # ANEXOS
    # =========================================================================
    story.append(Paragraph("Anexo A. Reproducibilidad", styles["h1"]))
    story.append(Paragraph(
        "El proyecto se ejecuta con un pipeline en Python organizado por fases: "
        "<code>phase1_ingest_qc_native_extraction.py</code> (control de calidad y operador híbrido), "
        "<code>phase2_dual_evaluation_metrics.py</code> (métricas diarias y mensuales), "
        "<code>phase3_zonification_decision_matrix.py</code> (matriz de decisión), "
        "<code>phase4_spatial_integration_ked_uncertainty.py</code> (KED, LOSO-CV e incertidumbre) y "
        "<code>phase5_generate_cartography_and_report.py</code> (cartografía a 300 DPI, figuras 1 a 6), orquestadas por "
        "<code>run_all_pipeline.py</code>. Las salidas incluyen un ráster NetCDF con la lluvia corregida por KED y su "
        "incertidumbre (<code>ana_lima_ked_corrected_and_uncertainty_2020_2026.nc</code>).",
        styles["body"]
    ))

    story.append(Paragraph("Anexo B. Índice y Guía de Ubicación de Figuras", styles["h1"]))
    story.append(Paragraph(
        "Todas las figuras y paneles han sido debidamente integrados en el cuerpo del documento en alta resolución (300 DPI), "
        "reemplazando los recuadros preliminares de maquetación. La Tabla B1 resume la asignación e integración de cada figura en las secciones correspondientes.",
        styles["body"]
    ))

    # Tabla B1
    tb1_data = [
        [Paragraph("<b>Sección</b>", styles["table_header"]), Paragraph("<b>Figura / panel insertado</b>", styles["table_header"]), Paragraph("<b>Contenido y Estado</b>", styles["table_header"])],
        [Paragraph("3.2 Estaciones y periodo", styles["table_body_left"]), Paragraph("Figura 1 completa (A, B, C)", styles["table_body_left"]), Paragraph("Marco cartográfico, pisos altitudinales y kernel sobre grillas nativas [Integrada]", styles["table_body_left"])],
        [Paragraph("5.1 Asignación píxel–estación", styles["table_body_left"]), Paragraph("Figura 4, panel A", styles["table_body_left"]), Paragraph("KGE con vecino más cercano vs. bilineal vs. híbrido (Respalda Tabla 3) [Integrada]", styles["table_body_left"])],
        [Paragraph("5.2 Desempeño diario", styles["table_body_left"]), Paragraph("Figura 3 completa", styles["table_body_left"]), Paragraph("POD/FAR/CSI por piso, diagrama de Roebber y falsa alarma costera [Integrada]", styles["table_body_left"])],
        [Paragraph("5.3 Desempeño mensual", styles["table_body_left"]), Paragraph("Figura 2 completa", styles["table_body_left"]), Paragraph("Mapas de precipitación media anual por producto [Integrada]", styles["table_body_left"])],
        [Paragraph("5.3 Desempeño mensual", styles["table_body_left"]), Paragraph("Figura 4, panel B", styles["table_body_left"]), Paragraph("Inversión del sesgo relativo PBIAS con la altitud [Integrada]", styles["table_body_left"])],
        [Paragraph("5.4 Zonificación", styles["table_body_left"]), Paragraph("Figura 4, panel C", styles["table_body_left"]), Paragraph("Matriz de calor de KGE por cuenca y producto [Integrada]", styles["table_body_left"])],
        [Paragraph("5.4 Zonificación", styles["table_body_left"]), Paragraph("Figura 5 completa (A y B)", styles["table_body_left"]), Paragraph("Mapa de recomendación zonal corregido (CHIRPS en Quechua y Puna) [Integrada]", styles["table_body_left"])],
        [Paragraph("5.5 KED", styles["table_body_left"]), Paragraph("Figura 6, paneles A y B", styles["table_body_left"]), Paragraph("Campo base satelital y mapa KED integrado (Respalda Tabla 7) [Integrada]", styles["table_body_left"])],
        [Paragraph("5.6 Incertidumbre", styles["table_body_left"]), Paragraph("Figura 6, paneles C y D", styles["table_body_left"]), Paragraph("Mapa de incertidumbre σ_KED y sombra instrumental [Integrada]", styles["table_body_left"])],
    ]
    tb1 = Table(tb1_data, colWidths=[120, 145, 240])
    tb1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
    ]))
    story.append(Paragraph("<b>Tabla B1.</b> Asignación y estado de las figuras insertadas en el artículo", styles["caption"]))
    story.append(tb1)

    print("Compilando PDF con ReportLab...")
    doc.build(story, canvasmaker=NumberedCanvas)

    # Copiar a Downloads y a Artifacts
    pdf_bytes = target_pdf.read_bytes()
    for dest in [pdf_paths[0], pdf_paths[2]]:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(pdf_bytes)

    print(f"[OK] Documento PDF final compilado exitosamente:")
    print(f"  1) {target_pdf} ({target_pdf.stat().st_size / (1024*1024):.2f} MB)")
    print(f"  2) {pdf_paths[0]}")
    print(f"  3) {pdf_paths[2]}")

if __name__ == "__main__":
    build_paper_pdf()
