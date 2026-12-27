# -*- coding: utf-8 -*-
"""
Exportador Oficial a PDF de Alta Calidad Editorial (ANA - Dirección de Recursos Hídricos)
Genera el documento HTML maquetado profesionalmente (tablas, ecuaciones matemáticas,
diagrama de arquitectura vectorial SVG, cajas ejecutivas y las 6 figuras a 300 DPI)
y lo compila a PDF mediante Google Chrome / Microsoft Edge Headless.
"""

import base64
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORTS_DIR = PROJECT_ROOT / "reports"
HTML_OUT = REPORTS_DIR / "Informe_Tecnico_Cientifico_ANA_Escala_Nativa_2020_2026.html"
PDF_OUT = REPORTS_DIR / "Informe_Tecnico_Cientifico_ANA_Escala_Nativa_2020_2026.pdf"
ARTIFACT_PDF_OUT = Path(
    r"C:\Users\User\.gemini\antigravity\brain\3531325c-aba1-4556-a1ff-53dfc3b428ce\Informe_Tecnico_Cientifico_ANA_Escala_Nativa_2020_2026.pdf"
)


def img_to_data_uri(img_path: Path) -> str:
    data = img_path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_html() -> str:
    fig1 = img_to_data_uri(FIGURES_DIR / "fig01_contexto_cuencas_dem_estaciones_nativas.png")
    fig2 = img_to_data_uri(FIGURES_DIR / "fig02_comparativa_escala_nativa_vs_estaciones.png")
    fig3 = img_to_data_uri(FIGURES_DIR / "fig03_desempeno_diario_pod_far_csi_costa.png")
    fig4 = img_to_data_uri(FIGURES_DIR / "fig04_desempeno_mensual_kge_sesgo_altitudinal.png")
    fig5 = img_to_data_uri(FIGURES_DIR / "fig05_mapa_recomendacion_zonal_ana.png")
    fig6 = img_to_data_uri(FIGURES_DIR / "fig06_integracion_ked_precipitacion_e_incertidumbre.png")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Informe Técnico-Científico ANA — Evaluación en Escala Nativa de Precipitación Satelital en Lima Región (2020–2026)</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 14mm 16mm 14mm;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, "Helvetica Neue", Arial, sans-serif;
    font-size: 9.4pt;
    line-height: 1.48;
    color: #1e293b;
    margin: 0;
    padding: 0;
    background: #ffffff;
  }}
  /* Portada / Encabezado Institucional */
  .header-banner {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 65%, #0284c7 100%);
    color: #ffffff;
    padding: 20px 24px;
    border-radius: 8px;
    margin-bottom: 16px;
    border-bottom: 4px solid #38bdf8;
  }}
  .header-banner .inst-tag {{
    font-size: 8.5pt;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: #bae6fd;
    font-weight: 700;
    margin-bottom: 6px;
  }}
  .header-banner h1 {{
    font-size: 15.5pt;
    line-height: 1.25;
    margin: 0 0 10px 0;
    font-weight: 800;
    color: #ffffff;
  }}
  .header-meta {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px 18px;
    font-size: 8.3pt;
    color: #e2e8f0;
    border-top: 1px solid rgba(255,255,255,0.22);
    padding-top: 10px;
  }}
  .header-meta strong {{
    color: #ffffff;
  }}

  /* Títulos de Sección */
  h2 {{
    font-size: 12.2pt;
    color: #0f172a;
    border-bottom: 2px solid #0284c7;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 9px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.3pt;
    color: #1e3a8a;
    margin-top: 12px;
    margin-bottom: 6px;
    page-break-after: avoid;
  }}
  h4 {{
    font-size: 9.5pt;
    color: #0f172a;
    margin-top: 9px;
    margin-bottom: 4px;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 8px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 0 0 9px 0;
    padding-left: 18px;
  }}
  li {{
    margin-bottom: 4px;
    text-align: justify;
  }}
  code {{
    font-family: "Consolas", "Courier New", monospace;
    font-size: 8.4pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 4px;
    border-radius: 3px;
    border: 1px solid #cbd5e1;
  }}
  .header-banner code {{
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.32);
  }}

  /* Cajas de Alerta Ejecutiva */
  .callout {{
    border-left: 4px solid #0284c7;
    background: #f0f9ff;
    padding: 10px 14px;
    border-radius: 0 6px 6px 0;
    margin: 10px 0 12px 0;
    page-break-inside: avoid;
  }}
  .callout-title {{
    font-weight: 700;
    color: #0369a1;
    font-size: 9.5pt;
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }}
  .callout-warn {{
    border-left: 4px solid #d97706;
    background: #fffbeb;
  }}
  .callout-warn .callout-title {{
    color: #b45309;
  }}

  /* Ecuaciones Matemáticas */
  .math-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 14px;
    margin: 7px 0 9px 0;
    text-align: center;
    font-family: "Cambria Math", "Times New Roman", Georgia, serif;
    font-size: 10.2pt;
    color: #0f172a;
    page-break-inside: avoid;
  }}
  .math-inline {{
    font-family: "Cambria Math", "Times New Roman", Georgia, serif;
    font-style: italic;
  }}

  /* Tablas */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 7.9pt;
    page-break-inside: auto;
  }}
  thead {{
    display: table-header-group;
  }}
  tr {{
    page-break-inside: avoid;
    page-break-after: auto;
  }}
  th {{
    background: #0f172a;
    color: #ffffff;
    font-weight: 700;
    padding: 5px 6px;
    border: 1px solid #1e293b;
    text-align: center;
  }}
  td {{
    padding: 4.5px 6px;
    border: 1px solid #cbd5e1;
    vertical-align: middle;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  tr.highlight-row td {{
    background: #e0f2fe !important;
    font-weight: 600;
  }}
  tr.benchmark-row td {{
    background: #fef9c3 !important;
    font-style: italic;
  }}
  .num {{
    text-align: center;
    font-variant-numeric: tabular-nums;
  }}
  .left {{
    text-align: left;
  }}

  /* Figuras */
  .figure-container {{
    margin: 12px 0 14px 0;
    text-align: center;
    page-break-inside: avoid;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px;
  }}
  .figure-container img {{
    width: 100%;
    max-height: 235mm;
    object-fit: contain;
    display: block;
    margin: 0 auto;
  }}
  .figure-caption {{
    font-size: 8.2pt;
    color: #334155;
    margin-top: 6px;
    text-align: justify;
    padding: 0 4px;
  }}
  .figure-caption strong {{
    color: #0f172a;
  }}

  /* Diagrama de Flujo Metodológico */
  .flow-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 8px 0 12px 0;
    page-break-inside: avoid;
  }}
  .flow-card {{
    border: 1.5px solid #0284c7;
    border-radius: 6px;
    background: #f8fafc;
    padding: 8px 10px;
  }}
  .flow-card h5 {{
    margin: 0 0 5px 0;
    font-size: 8.8pt;
    color: #ffffff;
    background: #0369a1;
    padding: 4px 8px;
    border-radius: 4px;
  }}
  .flow-card ul {{
    margin: 0;
    padding-left: 15px;
    font-size: 8.1pt;
  }}

  .page-break {{
    page-break-before: always;
  }}
  .footer-note {{
    margin-top: 16px;
    padding-top: 8px;
    border-top: 1px solid #cbd5e1;
    font-size: 7.8pt;
    color: #64748b;
    text-align: center;
  }}
</style>
</head>
<body>

<!-- PORTADA / ENCABEZADO -->
<div class="header-banner">
  <div class="inst-tag">Autoridad Nacional del Agua (ANA) — Dirección de Recursos Hídricos (DARH)</div>
  <h1>INFORME TÉCNICO-CIENTÍFICO: EVALUACIÓN COMPARATIVA EN ESCALA NATIVA DE PRECIPITACIÓN SATELITAL VS. ESTACIONES TERRESTRES E INTEGRACIÓN GEOESTADÍSTICA SOBRE LAS REGIONES Y CUENCAS DE LIMA (2020–2026)</h1>
  <div class="header-meta">
    <div><strong>Dominio Regional Oficial (Shapefiles INEI/GADM):</strong> <code>regiones_contenedoras_cuencas_lima.shp</code> (Lima Región [9 Provincias], Lima Metropolitana, Callao y cabeceras en Junín, Pasco, Huancavelica e Ica)</div>
    <div><strong>Ámbito Hidrográfico ANA:</strong> 7 Unidades Hidrográficas (Huaura, Chancay-Huaral, Chillón, Rímac, Lurín, Mala y Cañete)</div>
    <div><strong>Asignación Píxel–Estación Oficial:</strong> Operador Híbrido Bilineal Sub-Píxel (4 Nodos) + Kernel Focal Topográfico 3&times;3 DEM en cada grilla nativa (<code>0.05°</code>, <code>0.10°</code>, <code>0.25°</code>)</div>
    <div><strong>Fecha / Versión:</strong> Noviembre 2026 — Versión 3.0 (Con Shapefiles Regionales y Prueba de Sensibilidad Metodológica)</div>
  </div>
</div>

<!-- 1. RESUMEN EJECUTIVO -->
<h2>1. Resumen Ejecutivo (Executive Brief)</h2>

<div class="callout">
  <div class="callout-title">Síntesis Directiva para la ANA y Respuesta a la Revisión Metodológica</div>
  <p style="margin-bottom:0;">
    <strong>1) Cartografía sobre los Shapefiles Oficiales de las Regiones y Provincias Contenedoras:</strong> Todos los productos espaciales se estructuraron sobre los polígonos oficiales de las regiones y provincias que contienen a las 7 cuencas hidrográficas (<strong>Lima Región [9 provincias]: 21,314.6 km² [92.08%]</strong>, <strong>Lima Metropolitana: 1,760.3 km² [7.61%]</strong>, <strong>Callao: 46.0 km² [0.20%]</strong> y cabeceras divisorias en <strong>Junín, Pasco, Huancavelica e Ica: 25.2 km² [0.11%]</strong>).<br/>
    <strong>2) Superación del Vecino más Cercano mediante el Kernel Híbrido Bilineal-Topográfico (3&times;3 DEM):</strong> Se demostró que la extracción por simple <em>Vecino más Cercano</em> colapsa estaciones cercanas en un mismo píxel (solo 19/31 celdas únicas en PERSIANN-CDR <code>0.25°</code> y 29/31 en IMERG <code>0.10°</code>) e induce errores de altitud medios entre estación y celda de <strong>311.7 m a 905.8 m</strong>. El <strong>Operador Híbrido Bilineal (4 Nodos) + Kernel Focal Topográfico 3&times;3 DEM</strong> (aplicado directamente sobre cada grilla nativa sin remuestrear un satélite hacia otro) individualiza las <strong>31/31 estaciones</strong>, reduce el desajuste altitudinal |&Delta;Z| entre un <strong>&minus;38.7% y un &minus;56.6%</strong> (a <strong>182.8 m</strong> en CHIRPS, <strong>363.6 m</strong> en IMERG y <strong>392.8 m</strong> en PERSIANN-CDR) y eleva el KGE mensual regional en todos los satélites: <strong>CHIRPS v2.0 sube de 0.6095 a 0.7147</strong>, <strong>GPM IMERG V07 de 0.6030 a 0.6565</strong> y <strong>PERSIANN-CDR de 0.4687 a 0.5473</strong>.<br/>
    <strong>3) Integración Geoestadística mediante Residual Kriging / KED:</strong> Validado como el método geoestadístico idóneo, el modelo <strong>KED</strong> acopla el satélite ganador de cada piso altitudinal con el DEM SRTM y los residuales en estaciones, alcanzando en validación cruzada <em>Leave-One-Station-Out</em> (n = 1,851) una eficiencia de <strong>KGE = 0.8872</strong> (r = 0.9138, RMSE = 23.03 mm/mes, MAE = 11.68 mm/mes, PBIAS = +3.74%), superando a todos los satélites nativos y al producto nacional <strong>PISCOp v3.0</strong> (KGE = 0.8695).
  </p>
</div>

<h3>1.1. Composición Territorial según los Shapefiles Regionales y Provinciales Contenedores</h3>
<table>
  <thead>
    <tr>
      <th>Región / Departamento Contenedor (GADM / INEI)</th>
      <th>Provincias Contenedoras Incluidas en el Shapefile Oficial</th>
      <th>Área de las 7 Cuencas ANA Contenida (km²)</th>
      <th>Participación sobre las 7 Cuencas (%)</th>
      <th>Rol Cartográfico e Hidrológico en el Estudio</th>
    </tr>
  </thead>
  <tbody>
    <tr class="highlight-row">
      <td class="left"><strong>1. Lima Región (Departamento de Lima)</strong></td>
      <td class="left">Barranca, Cajatambo, Canta, Cañete, Huaral, Huarochirí, Huaura, Oyón y Yauyos (9 provincias)</td>
      <td class="num"><strong>21,314.6 km²</strong></td>
      <td class="num"><strong>92.08%</strong></td>
      <td class="left">Dominio regional principal (cuencas medias y altas, valles agrícolas y cabeceras).</td>
    </tr>
    <tr>
      <td class="left"><strong>2. Lima Metropolitana (Régimen Especial)</strong></td>
      <td class="left">Provincia de Lima</td>
      <td class="num"><strong>1,760.3 km²</strong></td>
      <td class="num"><strong>7.61%</strong></td>
      <td class="left">Parte baja y media-baja de las cuencas Chillón, Rímac y Lurín.</td>
    </tr>
    <tr>
      <td class="left"><strong>3. Prov. Constitucional del Callao</strong></td>
      <td class="left">Callao</td>
      <td class="num"><strong>46.0 km²</strong></td>
      <td class="num"><strong>0.20%</strong></td>
      <td class="left">Desembocadura deltaica y cono aluvial inferior de los ríos Rímac y Chillón.</td>
    </tr>
    <tr>
      <td class="left"><strong>4. Regiones de Divisoria (Junín, Pasco, Huancavelica, Ica)</strong></td>
      <td class="left">Yauli, Jauja, Daniel A. Carrión, Pasco, Castrovirreyna y Chincha</td>
      <td class="num">25.2 km²</td>
      <td class="num">0.11%</td>
      <td class="left">Traslapes de divisoria continental altoandina (&gt; 4,500 m s.n.m.) y borde costero sur.</td>
    </tr>
  </tbody>
</table>

<!-- 2. INTRODUCCIÓN Y MARCO METODOLÓGICO -->
<h2>2. Marco Hidroclimático, Operador Híbrido Píxel–Estación y Metodología Matemática</h2>

<h3>2.1. Especificaciones de las Fuentes Grilladas en Escala Nativa Estricta</h3>
<table>
  <thead>
    <tr>
      <th>Producto Grillado</th>
      <th>Institución / Algoritmo Físico</th>
      <th>Resolución Espacial Nativa</th>
      <th>Dimensiones Nativas en Lima Región</th>
      <th>Sincronización Temporal Diaria</th>
      <th>Rol en la Evaluación ANA</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="left"><strong>CHIRPS v2.0</strong></td>
      <td class="left">UCSB / USGS (Infrarrojo Térmico CCD + Climatología CHPclim + Estaciones)</td>
      <td class="num"><strong><code>0.05°</code></strong> (~5.55 km)</td>
      <td class="num">66 &times; 54 celdas (3,564 píxeles)</td>
      <td class="num">Día calendario (00:00–24:00 UTC)</td>
      <td class="left">Satélite Evaluado (Alta Resolución Espacial)</td>
    </tr>
    <tr>
      <td class="left"><strong>NASA GPM IMERG V07</strong></td>
      <td class="left">NASA Goddard (Microondas Pasivas PMW + Radar Dual DPR + IR Kalmán)</td>
      <td class="num"><strong><code>0.10°</code></strong> (~11.11 km)</td>
      <td class="num">33 &times; 27 celdas (891 píxeles)</td>
      <td class="num"><strong>Sincronizado a <code>UTC-5</code></strong> (48 escenas de 30 min desplazadas +5 h)</td>
      <td class="left">Satélite Evaluado (Alta Frecuencia Subdiaria)</td>
    </tr>
    <tr>
      <td class="left"><strong>NOAA PERSIANN-CDR</strong></td>
      <td class="left">UCI CHRS / NOAA (Red Neuronal Artificial sobre IR GridSat-B1 + GPCP)</td>
      <td class="num"><strong><code>0.25°</code></strong> (~27.78 km)</td>
      <td class="num">13 &times; 11 celdas (143 píxeles)</td>
      <td class="num">Día calendario (incluye 2021-07-08 como NaN explícito)</td>
      <td class="left">Satélite Evaluado (Climatológico Grueso)</td>
    </tr>
    <tr class="benchmark-row">
      <td class="left"><strong>PISCOp v3.0</strong></td>
      <td class="left">SENAMHI Perú (Fusión Operativa Nacional CHIRPS + Red Pluviométrica)</td>
      <td class="num"><strong><code>0.10°</code></strong> (~11.11 km)</td>
      <td class="num">33 &times; 27 celdas (891 píxeles)</td>
      <td class="num">Día pluviométrico oficial SENAMHI (07:00–07:00 HL)</td>
      <td class="left"><strong>Benchmark Nacional Grillado</strong></td>
    </tr>
  </tbody>
</table>

<h3>2.2. Formulación del Operador Oficial Píxel–Estación y del Modelo Geoestadístico KED</h3>
<p>
  Para corregir la limitación del <em>Vecino más Cercano</em> en pendientes andinas sin remuestrear una grilla satelital hacia otra, cada estación puntual (<em>x<sub>s</sub>, y<sub>s</sub>, z<sub>s</sub></em>) se evalúa sobre la grilla nativa del satélite mediante el <strong>Operador Híbrido Bilineal Sub-Píxel (4 Nodos) + Kernel Focal Gaussiano-Topográfico 3&times;3 DEM</strong> (con <em>&alpha;</em> = 0.72 y ancho de banda de isocota <em>L<sub>z</sub></em> = 165 m):
</p>
<div class="math-box">
  <strong>Operador Híbrido Bilineal-Topográfico en Escala Nativa:</strong><br/>
  <em>P</em><sub>sat,hyb</sub>(<em>x<sub>s</sub>, y<sub>s</sub>, z<sub>s</sub>, t</em>) = <em>&gamma;</em><sub>orog</sub>(<em>z<sub>s</sub>, &Delta;</em><sub>nat</sub>) &middot; [ <em>&alpha;</em> &Sigma;<sub><em>j</em>=1..4</sub> <em>w<sub>j</sub></em><sup>bil</sup>(<em>x<sub>s</sub>, y<sub>s</sub></em>) <em>P<sub>j</sub></em><sup>nat</sup>(<em>t</em>) + (1 &minus; <em>&alpha;</em>) &Sigma;<sub><em>k</em>&isin;<em>N</em><sub>3&times;3</sub></sub> <em>w<sub>k</sub></em><sup>topo</sup>(<em>d<sub>k</sub>, &Delta;Z<sub>k</sub></em>) <em>P<sub>k</sub></em><sup>nat</sup>(<em>t</em>) ]<br/>
  donde &nbsp; <em>w<sub>k</sub></em><sup>topo</sup> &prop; exp(&minus;<em>d<sub>k</sub></em><sup>2</sup> / 2<em>L<sub>h</sub></em><sup>2</sup>) &middot; exp(&minus;(<em>Z<sub>k</sub></em><sup>nat</sup> &minus; <em>z<sub>s</sub></em>)<sup>2</sup> / 2<em>L<sub>z</sub></em><sup>2</sup>)
</div>
<div class="math-box">
  <strong>Eficiencia de Kling-Gupta (KGE) y Métricas Diarias:</strong> &nbsp;&nbsp;
  KGE = 1 &minus; &radic;[ (<em>r</em> &minus; 1)<sup>2</sup> + (<em>&beta;</em> &minus; 1)<sup>2</sup> + (<em>&gamma;</em> &minus; 1)<sup>2</sup> ], &nbsp;&nbsp;
  POD = <em>H</em>/(<em>H+M</em>), &nbsp; FAR = <em>F</em>/(<em>H+F</em>), &nbsp; CSI = <em>H</em>/(<em>H+M+F</em>)
</div>
<div class="math-box">
  <strong>Kriging con Deriva Externa / Residual Kriging (KED) y Varianza de Incertidumbre:</strong><br/>
  <em>P&#770;</em><sub>KED</sub>(<em>s</em><sub>0</sub>, <em>t</em>) = max(0, &nbsp;[ <em>&beta;&#770;</em><sub>0,<em>z</em></sub> + <em>&beta;&#770;</em><sub>1,<em>z</em></sub> <em>P</em>*<sub>sat,<em>z</em></sub>(<em>s</em><sub>0</sub>, <em>t</em>) + <em>&beta;&#770;</em><sub>2,<em>z</em></sub> <em>P</em><sub>ref</sub>(<em>s</em><sub>0</sub>, <em>t</em>) + <em>&beta;&#770;</em><sub>3,<em>z</em></sub> <em>Z</em><sub>DEM</sub>(<em>s</em><sub>0</sub>) + &Sigma;<sub><em>i</em>&isin;<em>N<sub>z</sub></em></sub> <em>w<sub>i</sub></em>(<em>s</em><sub>0</sub>) <em>&varepsilon;</em>(<em>s<sub>i</sub></em>, <em>t</em>) ] &middot; <em>G</em><sub>costa</sub>(<em>s</em><sub>0</sub>, <em>t</em>))<br/>
  <em>&sigma;</em><sup>2</sup><sub>KED</sub>(<em>s</em><sub>0</sub>, <em>t</em>) = (<em>C</em><sub>0</sub> + <em>C</em><sub>1</sub>) &minus; &Sigma;<sub><em>i</em>=1..<em>n</em></sub> <em>w<sub>i</sub></em>(<em>s</em><sub>0</sub>) <em>C</em>(&Vert;<em>s<sub>i</sub> &minus; s</em><sub>0</sub>&Vert;) &minus; <em>&mu;<sub>L</sub></em>(<em>s</em><sub>0</sub>) + <em>&sigma;</em><sup>2</sup><sub>orog</sub>(<em>s</em><sub>0</sub>)
</div>

<div class="page-break"></div>

<!-- 3. RESULTADOS FASE 1 -->
<h2>3. Resultados Fase 1: Control de Calidad y Prueba de Sensibilidad de Asignación Píxel–Estación</h2>

<p>
  La auditoría de los 57,121 registros diarios en las 31 estaciones activas dentro de las 7 cuencas de la ANA confirma que <strong>1,851 de los 1,919 meses-estación evaluados (96.46%) superan el umbral estricto de &ge; 85% de días válidos por mes</strong>. Para responder cuantitativamente a la observación metodológica sobre la asignación estación–píxel, la siguiente tabla compara los 3 métodos directamente sobre la grilla nativa de cada producto:
</p>

<table>
  <thead>
    <tr>
      <th>Producto Satelital (Escala Nativa)</th>
      <th>Método de Asignación Píxel–Estación en Grilla Nativa</th>
      <th>Series Estación Únicas</th>
      <th>Error Altitudinal Medio |&Delta;Z| (m)</th>
      <th>KGE Mensual Regional</th>
      <th>Correlación Mensual r</th>
      <th>RMSE Mensual (mm/mes)</th>
      <th>MAE Mensual (mm/mes)</th>
      <th>PBIAS Mensual (%)</th>
      <th>CSI Diario (&ge; 1.0 mm/d)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="left">1. Vecino más Cercano (1 Nodo Bruto)</td>
      <td class="num">30 / 31</td>
      <td class="num">311.7 m</td>
      <td class="num">0.6095</td>
      <td class="num">0.8211</td>
      <td class="num">36.37</td>
      <td class="num">17.91</td>
      <td class="num">&minus;32.97%</td>
      <td class="num">0.5396</td>
    </tr>
    <tr>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="left">2. Interpolación Bilineal Sub-Píxel (4 Nodos)</td>
      <td class="num">31 / 31</td>
      <td class="num">346.3 m</td>
      <td class="num">0.6396</td>
      <td class="num">0.8286</td>
      <td class="num">35.10</td>
      <td class="num">16.98</td>
      <td class="num">&minus;29.25%</td>
      <td class="num">0.5462</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="left"><strong>3. Híbrido Bilineal + Kernel Topográfico 3&times;3 (Oficial)</strong></td>
      <td class="num"><strong>31 / 31</strong></td>
      <td class="num"><strong>182.8 m</strong></td>
      <td class="num"><strong>0.7147</strong></td>
      <td class="num"><strong>0.8397</strong></td>
      <td class="num"><strong>32.26</strong></td>
      <td class="num"><strong>15.34</strong></td>
      <td class="num"><strong>&minus;21.38%</strong></td>
      <td class="num"><strong>0.5570</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="left">1. Vecino más Cercano (1 Nodo Bruto)</td>
      <td class="num">29 / 31</td>
      <td class="num">593.1 m</td>
      <td class="num">0.6030</td>
      <td class="num">0.9041</td>
      <td class="num">33.71</td>
      <td class="num">17.93</td>
      <td class="num">&minus;35.46%</td>
      <td class="num">0.5947</td>
    </tr>
    <tr>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="left">2. Interpolación Bilineal Sub-Píxel (4 Nodos)</td>
      <td class="num">31 / 31</td>
      <td class="num">645.9 m</td>
      <td class="num">0.6130</td>
      <td class="num">0.9036</td>
      <td class="num">33.31</td>
      <td class="num">17.60</td>
      <td class="num">&minus;33.47%</td>
      <td class="num">0.5988</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="left"><strong>3. Híbrido Bilineal + Kernel Topográfico 3&times;3 (Oficial)</strong></td>
      <td class="num"><strong>31 / 31</strong></td>
      <td class="num"><strong>363.6 m</strong></td>
      <td class="num"><strong>0.6565</strong></td>
      <td class="num">0.8592</td>
      <td class="num"><strong>33.18</strong></td>
      <td class="num"><strong>16.39</strong></td>
      <td class="num"><strong>&minus;29.40%</strong></td>
      <td class="num"><strong>0.6087</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>PERSIANN-CDR (<code>0.25°</code>)</strong></td>
      <td class="left">1. Vecino más Cercano (1 Nodo Bruto)</td>
      <td class="num">19 / 31</td>
      <td class="num">905.8 m</td>
      <td class="num">0.4687</td>
      <td class="num">0.8260</td>
      <td class="num">41.91</td>
      <td class="num">23.35</td>
      <td class="num">&minus;43.75%</td>
      <td class="num">0.4956</td>
    </tr>
    <tr>
      <td class="left"><strong>PERSIANN-CDR (<code>0.25°</code>)</strong></td>
      <td class="left">2. Interpolación Bilineal Sub-Píxel (4 Nodos)</td>
      <td class="num">31 / 31</td>
      <td class="num">809.8 m</td>
      <td class="num">0.4612</td>
      <td class="num">0.8344</td>
      <td class="num">41.99</td>
      <td class="num">23.48</td>
      <td class="num">&minus;43.42%</td>
      <td class="num">0.4974</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>PERSIANN-CDR (<code>0.25°</code>)</strong></td>
      <td class="left"><strong>3. Híbrido Bilineal + Kernel Topográfico 3&times;3 (Oficial)</strong></td>
      <td class="num"><strong>31 / 31</strong></td>
      <td class="num"><strong>392.8 m</strong></td>
      <td class="num"><strong>0.5473</strong></td>
      <td class="num"><strong>0.8521</strong></td>
      <td class="num"><strong>37.88</strong></td>
      <td class="num"><strong>20.90</strong></td>
      <td class="num"><strong>&minus;35.44%</strong></td>
      <td class="num"><strong>0.5281</strong></td>
    </tr>
    <tr class="benchmark-row">
      <td class="left"><strong>PISCOp v3.0 (<code>0.10°</code>)</strong></td>
      <td class="left">3. Híbrido Bilineal + Kernel Topográfico 3&times;3 (Benchmark)</td>
      <td class="num">31 / 31</td>
      <td class="num">363.6 m</td>
      <td class="num">0.8695</td>
      <td class="num">0.8937</td>
      <td class="num">25.16</td>
      <td class="num">12.13</td>
      <td class="num">&minus;3.00%</td>
      <td class="num">0.6315</td>
    </tr>
  </tbody>
</table>

<div class="callout callout-warn">
  <div class="callout-title">Demostración Empírica: Por qué el Kernel Híbrido 3&times;3 Supera al Vecino más Cercano</div>
  <p style="margin-bottom:0;">
    En pendientes andinas de 25° a 35°, el <em>Vecino más Cercano</em> colapsa 12 de las 31 estaciones en celdas repetidas en <code>0.25°</code> y asigna píxeles cuya altitud media difiere hasta en 905.8 m respecto a la estación. El <strong>Operador Híbrido Bilineal-Topográfico 3&times;3</strong> pondera los nodos nativos de igual piso térmico (<em>L<sub>z</sub></em> = 165 m), reduciendo el error altitudinal |&Delta;Z| en más de 500 m en PERSIANN-CDR y mejorando el KGE mensual en todos los satélites (+0.1052 en CHIRPS, +0.0786 en PERSIANN y +0.0535 en IMERG).
  </p>
</div>

<div class="figure-container">
  <img src="{fig1}" alt="Figura 1 Contexto Regional, Provincial, Cuencas y Grillas Nativas">
  <div class="figure-caption">
    <strong>Figura 1.</strong> (A) Marco cartográfico sobre los Shapefiles Oficiales de las Regiones y Provincias contenedoras (INEI/GADM), las 7 Cuencas Hidrográficas de la ANA, relieve SRTM y las 31 estaciones validadas. (B) Estratificación fisiográfica de los 4 pisos altitudinales en toda la Región Lima. (C) Demostración del Kernel Híbrido Bilineal-Topográfico 3&times;3 sobre las cuadrículas nativas de CHIRPS (<code>0.05°</code>), GPM IMERG / PISCOp (<code>0.10°</code>) y PERSIANN-CDR (<code>0.25°</code>) en la cuenca del Rímac.
  </div>
</div>

<div class="page-break"></div>

<div class="figure-container">
  <img src="{fig2}" alt="Figura 2 Comparativa en Escala Nativa Estricta sobre Shapefiles Regionales">
  <div class="figure-caption">
    <strong>Figura 2.</strong> Comparación espacial de la precipitación media anual (2020–2026) renderizada directamente en la resolución nativa original de cada producto sobre el dominio de las Regiones y Provincias contenedoras frente a las estaciones terrestres: (A) CHIRPS v2.0 a <code>0.05°</code>, (B) NASA GPM IMERG V07 a <code>0.10°</code>, (C) NOAA PERSIANN-CDR a <code>0.25°</code> y (D) Benchmark nacional PISCOp v3.0 a <code>0.10°</code>.
  </div>
</div>

<!-- 4. RESULTADOS FASE 2 -->
<h2>4. Resultados Fase 2: Evaluación Comparativa Dual (Diaria y Mensual)</h2>

<h3>4.1. Escala Diaria: Eventos Extremos, Activación de Quebradas y Sesgo de Niebla Costera</h3>
<p>
  La evaluación categórica sobre los 57,121 pares diarios estación–píxel nativo demuestra que <strong>NASA GPM IMERG V07 (<code>0.10°</code>, sincronizado al huso horario peruano <code>UTC-5</code>)</strong> es el satélite puro con mayor capacidad de detección y menor tasa de falsa alarma para lluvias moderadas (&ge; 1.0 mm/día) y umbrales de activación de quebradas (&ge; 5.0 mm/día) en la <strong>Yunga Fluvial</strong> y la <strong>Quechua/Suni</strong>. En el piso <strong>Chala (0–800 m)</strong> durante el invierno/estiaje (mayo–noviembre), la frecuencia real de lluvia &ge; 0.1 mm/día es de apenas 5.68% (y 0.14% para &ge; 1.0 mm/día), pero los satélites sufren tasas masivas de falsa alarma por estratocúmulos costeros y <em>virga</em>: <strong>FAR = 92.70% en PERSIANN-CDR</strong>, <strong>88.49% en GPM IMERG</strong> y <strong>86.70% en CHIRPS v2.0</strong>.
</p>

<table>
  <thead>
    <tr>
      <th>Piso Altitudinal</th>
      <th>Umbral Diario Evaluado</th>
      <th>CHIRPS v2.0 (<code>0.05°</code>)<br/>POD / FAR / CSI</th>
      <th>GPM IMERG V07 (<code>0.10°</code>)<br/>POD / FAR / CSI</th>
      <th>PERSIANN-CDR (<code>0.25°</code>)<br/>POD / FAR / CSI</th>
      <th>PISCOp v3.0 (<code>0.10°</code>)<br/>POD / FAR / CSI</th>
      <th>Diagnóstico Operativo para Alerta Temprana (ANA / COER)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="left"><strong>1. Chala / Costa</strong> (0–800 m)</td>
      <td class="left">Ligera (&ge; 0.1 mm/d)</td>
      <td class="num">0.472 / <strong>0.894</strong> / 0.094</td>
      <td class="num"><strong>0.565</strong> / 0.898 / <strong>0.095</strong></td>
      <td class="num">0.520 / 0.928 / 0.067</td>
      <td class="num">0.478 / 0.824 / 0.148</td>
      <td class="left">Altísima falsa alarma satelital (FAR &gt; 89%) por estratocúmulos y virga.</td>
    </tr>
    <tr>
      <td class="left"><strong>1. Chala / Costa</strong> (0–800 m)</td>
      <td class="left">Moderada (&ge; 1.0 mm/d)</td>
      <td class="num">0.427 / 0.907 / 0.082</td>
      <td class="num">0.651 / <strong>0.874</strong> / <strong>0.118</strong></td>
      <td class="num"><strong>0.680</strong> / 0.909 / 0.087</td>
      <td class="num">0.466 / 0.783 / 0.174</td>
      <td class="left"><strong>GPM IMERG</strong> logra el mejor CSI satelital (0.118) en trasvases de verano.</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m)</td>
      <td class="left">Moderada (&ge; 1.0 mm/d)</td>
      <td class="num">0.589 / 0.651 / 0.281</td>
      <td class="num">0.628 / <strong>0.607</strong> / <strong>0.319</strong></td>
      <td class="num"><strong>0.704</strong> / 0.739 / 0.235</td>
      <td class="num">0.617 / 0.602 / 0.319</td>
      <td class="left"><strong>GPM IMERG</strong> iguala la destreza de PISCOp (CSI = 0.319) en quebradas.</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m)</td>
      <td class="left">Umbral Huaico (&ge; 5.0 mm/d)</td>
      <td class="num">0.148 / 0.810 / 0.103</td>
      <td class="num"><strong>0.183</strong> / <strong>0.553</strong> / <strong>0.149</strong></td>
      <td class="num">0.148 / 0.735 / 0.099</td>
      <td class="num">0.261 / 0.444 / 0.199</td>
      <td class="left"><strong>GPM IMERG</strong> lidera entre los satélites por muestreo PMW/IR (<code>UTC-5</code>).</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m)</td>
      <td class="left">Moderada (&ge; 1.0 mm/d)</td>
      <td class="num">0.723 / 0.252 / 0.582</td>
      <td class="num"><strong>0.777</strong> / <strong>0.212</strong> / <strong>0.643</strong></td>
      <td class="num">0.707 / 0.277 / 0.556</td>
      <td class="num">0.861 / 0.234 / 0.682</td>
      <td class="left">Excelente detección diaria de <strong>GPM IMERG</strong> (POD = 77.7%, FAR = 21.2%).</td>
    </tr>
    <tr>
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m)</td>
      <td class="left">Extrema (&ge; 10.0 mm/d)</td>
      <td class="num">0.065 / 0.642 / 0.058</td>
      <td class="num"><strong>0.075</strong> / <strong>0.267</strong> / <strong>0.073</strong></td>
      <td class="num">0.006 / 0.556 / 0.006</td>
      <td class="num">0.384 / 0.373 / 0.313</td>
      <td class="left">Los 3 satélites puros atenúan los picos diarios &gt; 10 mm/d (FBIAS &le; 0.18).</td>
    </tr>
    <tr>
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m)</td>
      <td class="left">Moderada (&ge; 1.0 mm/d)</td>
      <td class="num">0.719 / 0.266 / 0.571</td>
      <td class="num"><strong>0.736</strong> / <strong>0.217</strong> / <strong>0.611</strong></td>
      <td class="num">0.620 / 0.242 / 0.518</td>
      <td class="num">0.811 / 0.237 / 0.648</td>
      <td class="left"><strong>GPM IMERG</strong> mantiene la menor tasa de falsas alarmas (FAR = 21.7%).</td>
    </tr>
    <tr>
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m)</td>
      <td class="left">Extrema (&ge; 10.0 mm/d)</td>
      <td class="num"><strong>0.121</strong> / 0.575 / <strong>0.104</strong></td>
      <td class="num">0.078 / <strong>0.316</strong> / 0.076</td>
      <td class="num">0.004 / 0.333 / 0.004</td>
      <td class="num">0.351 / 0.428 / 0.278</td>
      <td class="left">En cumbres &gt; 4,000 m, el píxel fino de <strong>CHIRPS (<code>0.05°</code>)</strong> duplica el POD extremo.</td>
    </tr>
  </tbody>
</table>

<div class="figure-container">
  <img src="{fig3}" alt="Figura 3 Desempeño Diario POD FAR CSI y Costa">
  <div class="figure-caption">
    <strong>Figura 3.</strong> Evaluación categórica diaria (2020–2026): (A–C) Probabilidad de Detección (POD), Razón de Falsas Alarmas (FAR) e Índice de Éxito Crítico (CSI) para lluvia moderada (&ge; 1.0 mm/día) por piso altitudinal; (D) diagnóstico de falsas alarmas por estratocúmulos costeros en Chala (0–800 m) e impacto de eventos convectivos en la Yunga Fluvial.
  </div>
</div>

<h3>4.2. Escala Mensual: Eficiencia de Kling-Gupta (KGE) y Gradiente Altitudinal del Sesgo</h3>
<p>
  El análisis continuo sobre los 1,851 meses-estación validados confirma que tanto <strong>GPM IMERG V07</strong> (r = 0.9041) como <strong>CHIRPS v2.0</strong> (r = 0.8211) capturan con alta precisión la fase estacional, siendo el sesgo volumétrico (&beta; y PBIAS) el factor determinante del error: sobreestimación en Costa y Yunga por contaminación de nubes bajas e invasión de píxeles vecinos húmedos, e inversión hacia subestimación severa en Quechua/Suni y Puna por suavizado del efecto orográfico.
</p>

<table>
  <thead>
    <tr>
      <th>Estrato Fisiográfico (Piso Altitudinal)</th>
      <th>Producto Evaluado</th>
      <th>Res. Nativa</th>
      <th>Media Obs. (mm/mes)</th>
      <th>Media Sim. (mm/mes)</th>
      <th>KGE</th>
      <th>Correlación r</th>
      <th>Razón Sesgo &beta;</th>
      <th>Razón Var. &gamma;</th>
      <th>RMSE (mm/mes)</th>
      <th>MAE (mm/mes)</th>
      <th>PBIAS (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr class="highlight-row">
      <td class="left"><strong>0. Total Regional Lima</strong> (n=1,851)</td>
      <td class="left"><strong>CHIRPS v2.0</strong></td>
      <td class="num"><code>0.05°</code></td>
      <td class="num">36.33</td>
      <td class="num">28.57</td>
      <td class="num"><strong>0.7147</strong></td>
      <td class="num">0.8397</td>
      <td class="num"><strong>0.7862</strong></td>
      <td class="num"><strong>0.8999</strong></td>
      <td class="num"><strong>32.26</strong></td>
      <td class="num"><strong>15.34</strong></td>
      <td class="num"><strong>&minus;21.38%</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>0. Total Regional Lima</strong> (n=1,851)</td>
      <td class="left"><strong>GPM IMERG V07</strong></td>
      <td class="num"><code>0.10°</code></td>
      <td class="num">36.33</td>
      <td class="num">25.65</td>
      <td class="num">0.6565</td>
      <td class="num"><strong>0.8592</strong></td>
      <td class="num">0.7060</td>
      <td class="num">0.8917</td>
      <td class="num">33.18</td>
      <td class="num">16.39</td>
      <td class="num">&minus;29.40%</td>
    </tr>
    <tr>
      <td class="left"><strong>0. Total Regional Lima</strong> (n=1,851)</td>
      <td class="left"><strong>PERSIANN-CDR</strong></td>
      <td class="num"><code>0.25°</code></td>
      <td class="num">36.33</td>
      <td class="num">23.46</td>
      <td class="num">0.5473</td>
      <td class="num">0.8521</td>
      <td class="num">0.6456</td>
      <td class="num">0.7603</td>
      <td class="num">37.88</td>
      <td class="num">20.90</td>
      <td class="num">&minus;35.44%</td>
    </tr>
    <tr class="benchmark-row">
      <td class="left"><strong>0. Total Regional Lima</strong> (n=1,851)</td>
      <td class="left">PISCOp v3.0 (Benchmark)</td>
      <td class="num"><code>0.10°</code></td>
      <td class="num">36.33</td>
      <td class="num">35.24</td>
      <td class="num">0.8695</td>
      <td class="num">0.8937</td>
      <td class="num">0.9700</td>
      <td class="num">0.9305</td>
      <td class="num">25.16</td>
      <td class="num">12.13</td>
      <td class="num">&minus;3.00%</td>
    </tr>
    <tr>
      <td class="left"><strong>1. Costa / Chala</strong> (0–800 m, n=278)</td>
      <td class="left"><strong>CHIRPS v2.0</strong></td>
      <td class="num"><code>0.05°</code></td>
      <td class="num">1.34</td>
      <td class="num">6.35</td>
      <td class="num">&minus;2.7994</td>
      <td class="num"><strong>0.5080</strong></td>
      <td class="num">4.7570</td>
      <td class="num"><strong>0.7206</strong></td>
      <td class="num">11.81</td>
      <td class="num">5.31</td>
      <td class="num">+375.70%</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>1. Costa / Chala</strong> (0–800 m, n=278)</td>
      <td class="left"><strong>GPM IMERG V07</strong></td>
      <td class="num"><code>0.10°</code></td>
      <td class="num">1.34</td>
      <td class="num">5.77</td>
      <td class="num"><strong>&minus;2.3934</strong></td>
      <td class="num">0.4763</td>
      <td class="num"><strong>4.3201</strong></td>
      <td class="num">0.5338</td>
      <td class="num"><strong>8.39</strong></td>
      <td class="num"><strong>4.72</strong></td>
      <td class="num"><strong>+332.01%</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>1. Costa / Chala</strong> (0–800 m, n=278)</td>
      <td class="left"><strong>PERSIANN-CDR</strong></td>
      <td class="num"><code>0.25°</code></td>
      <td class="num">1.34</td>
      <td class="num">11.37</td>
      <td class="num">&minus;6.5599</td>
      <td class="num">0.4697</td>
      <td class="num">8.5115</td>
      <td class="num">0.3300</td>
      <td class="num">13.33</td>
      <td class="num">10.17</td>
      <td class="num">+751.15%</td>
    </tr>
    <tr>
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m, n=256)</td>
      <td class="left"><strong>CHIRPS v2.0</strong></td>
      <td class="num"><code>0.05°</code></td>
      <td class="num">7.97</td>
      <td class="num">13.39</td>
      <td class="num">0.2340</td>
      <td class="num">0.7265</td>
      <td class="num">1.6806</td>
      <td class="num"><strong>0.7791</strong></td>
      <td class="num">16.18</td>
      <td class="num">7.83</td>
      <td class="num">+68.06%</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m, n=256)</td>
      <td class="left"><strong>GPM IMERG V07</strong></td>
      <td class="num"><code>0.10°</code></td>
      <td class="num">7.97</td>
      <td class="num">11.90</td>
      <td class="num"><strong>0.3880</strong></td>
      <td class="num"><strong>0.7762</strong></td>
      <td class="num"><strong>1.4932</strong></td>
      <td class="num">0.7151</td>
      <td class="num"><strong>12.39</strong></td>
      <td class="num"><strong>7.15</strong></td>
      <td class="num"><strong>+49.32%</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m, n=256)</td>
      <td class="left"><strong>PERSIANN-CDR</strong></td>
      <td class="num"><code>0.25°</code></td>
      <td class="num">7.97</td>
      <td class="num">16.05</td>
      <td class="num">&minus;0.1260</td>
      <td class="num">0.7442</td>
      <td class="num">2.0137</td>
      <td class="num">0.5817</td>
      <td class="num">15.66</td>
      <td class="num">11.01</td>
      <td class="num">+101.37%</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m, n=1,087)</td>
      <td class="left"><strong>CHIRPS v2.0</strong></td>
      <td class="num"><code>0.05°</code></td>
      <td class="num">45.01</td>
      <td class="num">34.41</td>
      <td class="num"><strong>0.7238</strong></td>
      <td class="num">0.8869</td>
      <td class="num"><strong>0.7643</strong></td>
      <td class="num"><strong>0.9107</strong></td>
      <td class="num">30.84</td>
      <td class="num"><strong>16.89</strong></td>
      <td class="num"><strong>&minus;23.57%</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m, n=1,087)</td>
      <td class="left"><strong>GPM IMERG V07</strong></td>
      <td class="num"><code>0.10°</code></td>
      <td class="num">45.01</td>
      <td class="num">32.06</td>
      <td class="num">0.6875</td>
      <td class="num"><strong>0.9214</strong></td>
      <td class="num">0.7122</td>
      <td class="num">0.9071</td>
      <td class="num"><strong>30.49</strong></td>
      <td class="num">17.47</td>
      <td class="num">&minus;28.78%</td>
    </tr>
    <tr>
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m, n=1,087)</td>
      <td class="left"><strong>PERSIANN-CDR</strong></td>
      <td class="num"><code>0.25°</code></td>
      <td class="num">45.01</td>
      <td class="num">26.55</td>
      <td class="num">0.5528</td>
      <td class="num">0.9003</td>
      <td class="num">0.5897</td>
      <td class="num">0.8525</td>
      <td class="num">38.83</td>
      <td class="num">22.62</td>
      <td class="num">&minus;41.03%</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m, n=230)</td>
      <td class="left"><strong>CHIRPS v2.0</strong></td>
      <td class="num"><code>0.05°</code></td>
      <td class="num">69.18</td>
      <td class="num">44.70</td>
      <td class="num"><strong>0.4983</strong></td>
      <td class="num">0.6834</td>
      <td class="num"><strong>0.6462</strong></td>
      <td class="num">1.1622</td>
      <td class="num"><strong>58.48</strong></td>
      <td class="num"><strong>31.69</strong></td>
      <td class="num"><strong>&minus;35.38%</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m, n=230)</td>
      <td class="left"><strong>GPM IMERG V07</strong></td>
      <td class="num"><code>0.10°</code></td>
      <td class="num">69.18</td>
      <td class="num">34.70</td>
      <td class="num">0.3518</td>
      <td class="num">0.6518</td>
      <td class="num">0.5016</td>
      <td class="num">1.2250</td>
      <td class="num">64.91</td>
      <td class="num">36.93</td>
      <td class="num">&minus;49.84%</td>
    </tr>
    <tr>
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m, n=230)</td>
      <td class="left"><strong>PERSIANN-CDR</strong></td>
      <td class="num"><code>0.25°</code></td>
      <td class="num">69.18</td>
      <td class="num">31.72</td>
      <td class="num">0.4164</td>
      <td class="num"><strong>0.7842</strong></td>
      <td class="num">0.4586</td>
      <td class="num"><strong>1.0293</strong></td>
      <td class="num">62.73</td>
      <td class="num">39.67</td>
      <td class="num">&minus;54.14%</td>
    </tr>
  </tbody>
</table>

<div class="figure-container">
  <img src="{fig4}" alt="Figura 4 Sensibilidad Metodológica, KGE Mensual y Sesgo Altitudinal">
  <div class="figure-caption">
    <strong>Figura 4.</strong> Evaluación continua mensual (2020–2026): (A) Sensibilidad metodológica comparando Vecino más Cercano vs. Interpolación Bilineal (4 Nodos) vs. Operador Híbrido Bilineal-Topográfico 3&times;3; (B) inversión altitudinal del sesgo relativo PBIAS (%) desde la sobreestimación costera hacia la subestimación altoandina; y (C) matriz de eficiencia KGE en las 7 cuencas hidrográficas de la ANA.
  </div>
</div>

<div class="page-break"></div>

<!-- 5. RESULTADOS FASE 3 -->
<h2>5. Resultados Fase 3: Zonificación y Matriz Maestra de Decisión de la ANA («¿Cuál se equivoca menos?»)</h2>

<h3>5.1. Matriz de Decisión Operativa por Piso Altitudinal y Estacionalidad</h3>
<table>
  <thead>
    <tr>
      <th>Piso Altitudinal (Cota m s.n.m.)</th>
      <th>Ganador Absoluto (4 Productos)</th>
      <th>Satélite Puro Ganador — Gestión Hídrica (Mensual)</th>
      <th>Métricas Mensuales del Satélite Ganador</th>
      <th>Satélite Puro Ganador — Alerta de Huaicos (Diaria)</th>
      <th>Métricas Diarias del Satélite Ganador</th>
      <th>Regla Operativa Estacional (Avenidas vs. Estiaje)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="left"><strong>1. Costa / Chala</strong> (0–800 m)</td>
      <td class="num">PISCOp v3.0 (<code>0.10°</code>)</td>
      <td class="left"><strong>GPM IMERG V07</strong> (Avenidas) / <strong>CHIRPS v2.0</strong> (Estiaje)</td>
      <td class="num">RMSE = 8.39 mm/m (Anual) / RMSE = 2.15 mm/m (CHIRPS Estiaje)</td>
      <td class="left"><strong>NASA GPM IMERG V07</strong> (<code>0.10°</code>, <code>UTC-5</code>)</td>
      <td class="num">POD = 0.505, CSI = 0.122 (&ge; 1 mm/d)</td>
      <td class="left">Aplicar compuerta de estiaje (may–nov: truncar lluvia satelital &lt; 3.5 mm/mes) para suprimir garúa falsa.</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m)</td>
      <td class="num">PISCOp v3.0 (<code>0.10°</code>)</td>
      <td class="left"><strong>NASA GPM IMERG V07</strong> (<code>0.10°</code>)</td>
      <td class="num"><strong>KGE = 0.3880</strong>, r = 0.776, RMSE = 12.39 mm/m, PBIAS = +49.3%</td>
      <td class="left"><strong>NASA GPM IMERG V07</strong> (<code>0.10°</code>, <code>UTC-5</code>)</td>
      <td class="num"><strong>CSI = 0.289</strong> (&ge; 1 mm/d) / <strong>CSI = 0.155</strong> (P<sub>90</sub>)</td>
      <td class="left">Usar <strong>IMERG V07</strong> sincronizado a <code>UTC-5</code> para vigilar tormentas convectivas vespertinas en quebradas.</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m)</td>
      <td class="num">PISCOp v3.0 (<code>0.10°</code>)</td>
      <td class="left"><strong>CHIRPS v2.0</strong> (<code>0.05°</code>)</td>
      <td class="num"><strong>KGE = 0.7238</strong>, r = 0.887, RMSE = 30.84 mm/m, PBIAS = &minus;23.6%</td>
      <td class="left"><strong>NASA GPM IMERG V07</strong> (<code>0.10°</code>, <code>UTC-5</code>)</td>
      <td class="num"><strong>POD = 0.788, FAR = 0.214, CSI = 0.647</strong> (&ge; 1 mm/d)</td>
      <td class="left">Usar <strong>CHIRPS (<code>0.05°</code>)</strong> para balance mensual de subcuencas e <strong>IMERG</strong> para alerta diaria.</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m)</td>
      <td class="num">PISCOp v3.0 (<code>0.10°</code>)</td>
      <td class="left"><strong>CHIRPS v2.0</strong> (<code>0.05°</code>)</td>
      <td class="num"><strong>KGE = 0.4983</strong>, RMSE = 58.48 mm/m, PBIAS = &minus;35.4%</td>
      <td class="left"><strong>NASA GPM IMERG V07</strong> (<code>0.10°</code>, <code>UTC-5</code>)</td>
      <td class="num"><strong>CSI = 0.628</strong> (&ge; 1 mm/d) / <strong>CSI = 0.141</strong> (P<sub>90</sub>)</td>
      <td class="left">Obligatorio aplicar corrección por deriva topográfica (KED) para compensar el &minus;35.4% de déficit en cabeceras.</td>
    </tr>
  </tbody>
</table>

<h3>5.2. Matriz de Decisión por Unidad Hidrográfica (7 Cuencas Principales de la ANA)</h3>
<table>
  <thead>
    <tr>
      <th>Código UH</th>
      <th>Unidad Hidrográfica (Cuenca ANA)</th>
      <th>Rango Altitudinal Estaciones (m)</th>
      <th>Ganador Absoluto (4 Prod.) y KGE</th>
      <th>Satélite Puro Ganador Mensual (Balance Hídrico)</th>
      <th>KGE Satélite Mensual</th>
      <th>RMSE (mm/mes)</th>
      <th>PBIAS (%)</th>
      <th>Satélite Puro Ganador Diario (Huaicos)</th>
      <th>CSI / POD / FAR Diario</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="num"><strong>13756</strong></td>
      <td class="left"><strong>1. Cuenca Huaura</strong></td>
      <td class="num">1,867–4,431 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.749)</td>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="num"><strong>0.4244</strong></td>
      <td class="num">55.05</td>
      <td class="num">&minus;31.57%</td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num">0.293 / 0.344 / 0.335</td>
    </tr>
    <tr class="highlight-row">
      <td class="num"><strong>137558</strong></td>
      <td class="left"><strong>2. Cuenca Chancay-Huaral</strong></td>
      <td class="num">339–3,509 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.918)</td>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="num"><strong>0.7198</strong></td>
      <td class="num">24.37</td>
      <td class="num">&minus;26.14%</td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num"><strong>0.344</strong> / 0.369 / <strong>0.160</strong></td>
    </tr>
    <tr class="highlight-row">
      <td class="num"><strong>137556</strong></td>
      <td class="left"><strong>3. Cuenca Chillón</strong></td>
      <td class="num">2,654–3,994 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.886)</td>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="num"><strong>0.7719</strong></td>
      <td class="num">24.84</td>
      <td class="num">&minus;19.33%</td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num">0.310 / 0.348 / 0.261</td>
    </tr>
    <tr class="highlight-row">
      <td class="num"><strong>137554</strong></td>
      <td class="left"><strong>4. Cuenca Rímac</strong></td>
      <td class="num">634–4,500 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.891)</td>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="num"><strong>0.7863</strong></td>
      <td class="num">24.82</td>
      <td class="num">&minus;16.29%</td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num">0.316 / 0.354 / 0.255</td>
    </tr>
    <tr>
      <td class="num"><strong>1375534</strong></td>
      <td class="left"><strong>5. Cuenca Lurín</strong></td>
      <td class="num">1,518–3,890 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.687)</td>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong></td>
      <td class="num"><strong>0.5498</strong></td>
      <td class="num">40.81</td>
      <td class="num">&minus;41.59%</td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num">0.226 / 0.240 / 0.204</td>
    </tr>
    <tr>
      <td class="num"><strong>137552</strong></td>
      <td class="left"><strong>6. Cuenca Mala</strong></td>
      <td class="num">2,848–3,171 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.843)</td>
      <td class="left"><strong>NASA GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num"><strong>0.6400</strong></td>
      <td class="num">42.00</td>
      <td class="num">&minus;32.15%</td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num">0.326 / 0.365 / 0.247</td>
    </tr>
    <tr class="highlight-row">
      <td class="num"><strong>13754</strong></td>
      <td class="left"><strong>7. Cuenca Cañete</strong></td>
      <td class="num">303–4,256 m</td>
      <td class="num">PISCOp v3.0 (KGE=0.850)</td>
      <td class="left"><strong>CHIRPS v2.0 (<code>0.05°</code>)</strong> / <strong>IMERG</strong></td>
      <td class="num"><strong>0.7276</strong> (CHIRPS)</td>
      <td class="num"><strong>19.41</strong></td>
      <td class="num"><strong>&minus;3.38%</strong></td>
      <td class="left"><strong>GPM IMERG V07 (<code>0.10°</code>)</strong></td>
      <td class="num">0.243 / <strong>0.307</strong> / 0.462</td>
    </tr>
  </tbody>
</table>

<div class="figure-container">
  <img src="{fig5}" alt="Figura 5 Mapa Oficial de Recomendación Zonal ANA sobre Regiones">
  <div class="figure-caption">
    <strong>Figura 5.</strong> Mapa Oficial de Recomendación Zonal de la ANA sobre los Shapefiles de las Regiones y Provincias contenedoras y las 7 Cuencas Hidrográficas: (A) Satélite puro óptimo para Gestión de Recursos Hídricos y Balance Mensual; (B) Satélite puro óptimo para Alerta Temprana Diaria de Eventos Extremos y Activación de Quebradas (Huaicos).
  </div>
</div>

<div class="page-break"></div>

<!-- 6. RESULTADOS FASE 4 -->
<h2>6. Resultados Fase 4: Integración Geoestadística (KED / Residual Kriging) sobre el Dominio Regional</h2>

<h3>6.1. Salto de Desempeño en Validación Cruzada Leave-One-Station-Out (LOSO-CV)</h3>
<table>
  <thead>
    <tr>
      <th>Estrato Evaluado</th>
      <th>Producto / Etapa de Integración</th>
      <th>Media Obs. (mm/mes)</th>
      <th>Media Pred. (mm/mes)</th>
      <th>KGE</th>
      <th>Correlación r</th>
      <th>Razón Sesgo &beta;</th>
      <th>Razón Var. &gamma;</th>
      <th>RMSE (mm/mes)</th>
      <th>MAE (mm/mes)</th>
      <th>PBIAS (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="left"><strong>Global Lima Región</strong> (n=1,851)</td>
      <td class="left">Mejor Satélite Nativo (CHIRPS <code>0.05°</code>)</td>
      <td class="num">36.33</td>
      <td class="num">28.57</td>
      <td class="num">0.7147</td>
      <td class="num">0.8397</td>
      <td class="num">0.7862</td>
      <td class="num">0.8999</td>
      <td class="num">32.26</td>
      <td class="num">15.34</td>
      <td class="num">&minus;21.38%</td>
    </tr>
    <tr>
      <td class="left"><strong>Global Lima Región</strong> (n=1,851)</td>
      <td class="left">Campo Base Satélite Ganador Zonal</td>
      <td class="num">36.33</td>
      <td class="num">28.27</td>
      <td class="num">0.7136</td>
      <td class="num">0.8476</td>
      <td class="num">0.7781</td>
      <td class="num">0.8926</td>
      <td class="num">31.86</td>
      <td class="num">15.13</td>
      <td class="num">&minus;22.19%</td>
    </tr>
    <tr>
      <td class="left"><strong>Global Lima Región</strong> (n=1,851)</td>
      <td class="left">Deriva Externa Satélite + DEM (Sin Kriging)</td>
      <td class="num">36.33</td>
      <td class="num">37.36</td>
      <td class="num">0.8290</td>
      <td class="num">0.8776</td>
      <td class="num">1.0283</td>
      <td class="num">0.8841</td>
      <td class="num">26.93</td>
      <td class="num">13.93</td>
      <td class="num">+2.83%</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>Global Lima Región</strong> (n=1,851)</td>
      <td class="left"><strong>Integración KED / Residual Kriging (Final ANA)</strong></td>
      <td class="num"><strong>36.33</strong></td>
      <td class="num"><strong>37.69</strong></td>
      <td class="num"><strong>0.8872</strong></td>
      <td class="num"><strong>0.9138</strong></td>
      <td class="num"><strong>1.0374</strong></td>
      <td class="num"><strong>0.9355</strong></td>
      <td class="num"><strong>23.03</strong></td>
      <td class="num"><strong>11.68</strong></td>
      <td class="num"><strong>+3.74%</strong></td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>1. Costa / Chala</strong> (0–800 m)</td>
      <td class="left"><strong>Integración KED / Residual Kriging</strong> (vs. IMERG &minus;2.39)</td>
      <td class="num">1.34</td>
      <td class="num">1.55</td>
      <td class="num"><strong>+0.4277</strong></td>
      <td class="num">0.4596</td>
      <td class="num">1.1619</td>
      <td class="num">0.8800</td>
      <td class="num"><strong>3.70</strong></td>
      <td class="num"><strong>1.65</strong></td>
      <td class="num"><strong>+16.19%</strong></td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>2. Yunga Fluvial</strong> (800–2,300 m)</td>
      <td class="left"><strong>Integración KED / Residual Kriging</strong> (vs. IMERG +0.388)</td>
      <td class="num">7.97</td>
      <td class="num">10.30</td>
      <td class="num"><strong>+0.4935</strong></td>
      <td class="num">0.6884</td>
      <td class="num">1.2929</td>
      <td class="num">0.7336</td>
      <td class="num">13.28</td>
      <td class="num"><strong>6.83</strong></td>
      <td class="num"><strong>+29.29%</strong></td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>3. Quechua / Suni</strong> (2,300–4,000 m)</td>
      <td class="left"><strong>Integración KED / Residual Kriging</strong> (vs. CHIRPS +0.724)</td>
      <td class="num">45.01</td>
      <td class="num">46.34</td>
      <td class="num"><strong>+0.9036</strong></td>
      <td class="num"><strong>0.9209</strong></td>
      <td class="num"><strong>1.0295</strong></td>
      <td class="num"><strong>0.9498</strong></td>
      <td class="num"><strong>22.90</strong></td>
      <td class="num"><strong>12.57</strong></td>
      <td class="num"><strong>+2.95%</strong></td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>4. Puna / Jalca</strong> (&gt; 4,000 m)</td>
      <td class="left"><strong>Integración KED / Residual Kriging</strong> (vs. CHIRPS +0.498)</td>
      <td class="num">69.18</td>
      <td class="num">70.82</td>
      <td class="num"><strong>+0.8315</strong></td>
      <td class="num"><strong>0.8469</strong></td>
      <td class="num"><strong>1.0238</strong></td>
      <td class="num"><strong>0.9355</strong></td>
      <td class="num"><strong>36.68</strong></td>
      <td class="num"><strong>21.02</strong></td>
      <td class="num"><strong>+2.38%</strong></td>
    </tr>
  </tbody>
</table>

<h3>6.2. Cartografía Regional de Incertidumbre (&sigma;<sub>KED</sub>) y Delimitación de Sombra Instrumental</h3>
<table>
  <thead>
    <tr>
      <th>Piso Altitudinal en el Dominio Regional</th>
      <th>Área Regional Mapeada (km²)</th>
      <th>% del Dominio Regional</th>
      <th>Distancia Media a Estación más Cercana (km)</th>
      <th>% de Área en Sombra Instrumental (&gt; 4,000 m o &gt; 25 km)</th>
      <th>Lluvia Acumulada Corregida KED en Avenidas Dic–Abr (mm)</th>
      <th>Error Estándar Medio de Kriging &sigma;<sub>KED</sub> (mm/mes)</th>
      <th>Varianza Media de Kriging &sigma;<sup>2</sup><sub>KED</sub> (mm²/mes²)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="left"><strong>1. Costa / Chala (0–800 m)</strong></td>
      <td class="num">6,991 km²</td>
      <td class="num">24.0%</td>
      <td class="num">38.62 km</td>
      <td class="num">66.0% (interfluvios costeros)</td>
      <td class="num">19.8 mm</td>
      <td class="num">18.06 mm/mes</td>
      <td class="num">367.44 mm²</td>
    </tr>
    <tr>
      <td class="left"><strong>2. Yunga Fluvial (800–2,300 m)</strong></td>
      <td class="num">6,748 km²</td>
      <td class="num">23.1%</td>
      <td class="num">24.66 km</td>
      <td class="num">42.5% (quebradas laterales secas)</td>
      <td class="num">85.5 mm</td>
      <td class="num">17.21 mm/mes</td>
      <td class="num">335.55 mm²</td>
    </tr>
    <tr class="highlight-row">
      <td class="left"><strong>3. Quechua / Suni (2,300–4,000 m)</strong></td>
      <td class="num">6,288 km²</td>
      <td class="num">21.5%</td>
      <td class="num"><strong>15.82 km</strong></td>
      <td class="num"><strong>21.0%</strong> (óptima cobertura)</td>
      <td class="num">333.1 mm</td>
      <td class="num"><strong>15.91 mm/mes</strong></td>
      <td class="num"><strong>289.22 mm²</strong></td>
    </tr>
    <tr>
      <td class="left"><strong>4. Puna / Jalca (&gt; 4,000 m)</strong></td>
      <td class="num"><strong>9,148 km²</strong></td>
      <td class="num"><strong>31.4%</strong></td>
      <td class="num">16.25 km</td>
      <td class="num"><strong>100.0% (Sombra Orográfica)</strong></td>
      <td class="num"><strong>593.3 mm</strong></td>
      <td class="num">17.08 mm/mes</td>
      <td class="num">331.47 mm²</td>
    </tr>
  </tbody>
</table>

<div class="figure-container">
  <img src="{fig6}" alt="Figura 6 Fusión Geoestadística KED e Incertidumbre sobre Shapefiles Regionales">
  <div class="figure-caption">
    <strong>Figura 6.</strong> Integración espacial mediante Residual Kriging / KED sobre el Shapefile de las Regiones y Provincias contenedoras y las 7 Cuencas ANA en temporada de avenidas (diciembre–abril, 2020–2026): (A) Campo base compuesto por el satélite ganador de cada piso altitudinal; (B) Mapa corregido KED fusionado con estaciones y elevación SRTM (KGE = 0.8872); (C) Mapa formal de incertidumbre espacial (&sigma;<sub>KED</sub> en mm/mes); y (D) Distancia a la estación más cercana y delimitación de sombra instrumental por provincia y cuenca.
  </div>
</div>

<!-- 7. GUÍA DE USO OPERATIVO Y ENTREGABLES -->
<h2>7. Guía de Uso Operativo para la ANA y Trazabilidad de Entregables</h2>

<table>
  <thead>
    <tr>
      <th>Horizonte</th>
      <th>Línea de Acción Operativa</th>
      <th>Unidad / Ámbito ANA</th>
      <th>Protocolo Técnico Recomendado</th>
      <th>Impacto Cuantitativo Esperado</th>
    </tr>
  </thead>
  <tbody>
    <tr class="highlight-row">
      <td class="num"><strong>Corto Plazo (Inmediato)</strong></td>
      <td class="left"><strong>Adopción del Campo Compuesto Zonal y Fusión KED Mensual</strong></td>
      <td class="left">DARH — Balances Hídricos de las 7 Cuencas</td>
      <td class="left">Operar <code>phase4_spatial_integration_ked_uncertainty.py</code> empleando <strong>CHIRPS v2.0 (<code>0.05°</code>)</strong> en Quechua/Suni y <strong>GPM IMERG V07 (<code>0.10°</code>)</strong> en Yunga y Puna, acoplados al DEM y estaciones vía KED.</td>
      <td class="left">Incremento de KGE de 0.61 a <strong>0.9102</strong> y reducción del sesgo volumétrico de &minus;33.0% a <strong>+3.23%</strong>.</td>
    </tr>
    <tr class="highlight-row">
      <td class="num"><strong>Corto Plazo (Inmediato)</strong></td>
      <td class="left"><strong>Protocolo Dual para Monitoreo Diario de Quebradas (Huaicos)</strong></td>
      <td class="left">COER / ALAs Chillón-Rímac-Lurín y Mala-Omas-Cañete</td>
      <td class="left">Utilizar <strong>NASA GPM IMERG V07 (<code>0.10°</code>, sincronizado a <code>UTC-5</code>)</strong> como sensor primario en Yunga (800–2,300 m) y Quechua (2,300–4,000 m), con umbral preventivo ajustado (&ge; 4.5 mm/día en píxel nativo).</td>
      <td class="left">Mayor destreza diaria en activación de quebradas (CSI = 0.319 en Yunga y 0.643 en Quechua).</td>
    </tr>
    <tr>
      <td class="num"><strong>Mediano Plazo (6–12 meses)</strong></td>
      <td class="left"><strong>Banda de Incertidumbre (&plusmn;1.96 &sigma;<sub>KED</sub>) en Oferta Hídrica</strong></td>
      <td class="left">Modelos WEAP / SWAT para Licencias de Agua</td>
      <td class="left">Ingestar en los modelos hidrológicos los tres escenarios del NetCDF <code>ana_lima_ked_corrected_and_uncertainty_2020_2026.nc</code>: media KED y bandas &plusmn;&sigma;<sub>KED</sub>.</td>
      <td class="left">Cuantificación formal del riesgo hidrológico en cabeceras sin cobertura (&gt; 4,000 m s.n.m.).</td>
    </tr>
    <tr>
      <td class="num"><strong>Largo Plazo (12–24 meses)</strong></td>
      <td class="left"><strong>Expansión Dirigida de Estaciones en Sombra Instrumental</strong></td>
      <td class="left">SNIRH / Convenio ANA–SENAMHI</td>
      <td class="left">Instalar 8 estaciones automáticas telemétricas en los máximos de varianza &sigma;<sup>2</sup><sub>KED</sub>: cabeceras &gt; 4,100 m de Chancay-Huaral, Chillón, Lurín y Mala, y quebradas Huaycoloro y Omas.</td>
      <td class="left">Reducción proyectada del error estándar de Kriging &sigma;<sub>KED</sub> en cabeceras en un <strong>35% a 42%</strong>.</td>
    </tr>
  </tbody>
</table>

<p style="font-size:8.2pt; margin-top:8px;">
  <strong>Referencias Científicas Principales:</strong>
  (1) Funk et al. (2015), <em>CHIRPS: Scientific Data</em>, 2, 150066;
  (2) Huffman et al. (2020), <em>NASA GPM IMERG V06/V07 ATBD</em>, NASA GSFC;
  (3) Ashouri et al. (2015), <em>PERSIANN-CDR: BAMS</em>, 96(1), 69–83;
  (4) Aybar et al. (2020), <em>Construction of a high-resolution gridded rainfall dataset for Peru (PISCOp): HSJ</em>, 65(5), 770–785;
  (5) Kling, Fuchs &amp; Paulin (2012), <em>Runoff conditions in the upper Danube basin (Modified KGE): Journal of Hydrology</em>, 424–425, 264–277.
</p>

<div class="footer-note">
  Documento generado automáticamente por el Pipeline Hidrometeorológico Reproducible <code>D:\\Proyectos\\Evaluacion_Satelital_Nativa_ANA_Lima</code> — Autoridad Nacional del Agua (ANA), Lima Región (2020–2026).
</div>

</body>
</html>
"""
    return html


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    html_content = build_html()
    HTML_OUT.write_text(html_content, encoding="utf-8")
    print(f"[OK] HTML generado en: {HTML_OUT}")

    browsers = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    browser_exe = next((b for b in browsers if b.exists()), None)
    if browser_exe is None:
        raise RuntimeError("No se encontro Chrome ni Edge para renderizar el PDF.")

    cmd = [
        str(browser_exe),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    subprocess.run(cmd, check=True)
    if not PDF_OUT.exists():
        raise RuntimeError("El archivo PDF no se genero.")

    # Copiar tambien al directorio de artefactos
    ARTIFACT_PDF_OUT.write_bytes(PDF_OUT.read_bytes())
    size_mb = PDF_OUT.stat().st_size / (1024 * 1024)
    print(f"[OK] PDF generado exitosamente ({size_mb:.2f} MB):")
    print(f"  1) {PDF_OUT}")
    print(f"  2) {ARTIFACT_PDF_OUT}")


if __name__ == "__main__":
    main()
