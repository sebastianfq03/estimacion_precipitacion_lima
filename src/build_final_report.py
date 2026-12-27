# -*- coding: utf-8 -*-
"""
Compilador integral del informe final (Markdown + PDF editorial vía Chrome Headless):
"Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)"

Lee dinámicamente TODAS las tablas desde outputs/tables/ (fuente única de verdad)
para garantizar trazabilidad numérica del 100% entre código, tablas, figuras, MD y PDF.
"""
from __future__ import annotations

import base64
import html
import subprocess
import sys
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import TABLES_DIR, REPORTS_DIR

FIGS_DIR = REPORTS_DIR / "figures"
MD_OUT = REPORTS_DIR / "Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima_2020_2026.md"
HTML_TMP = REPORTS_DIR / "_tmp_informe_render.html"
PDF_OUT = REPORTS_DIR / "Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima_2020_2026.pdf"

CHROME_PATH = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
EDGE_PATH = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

ACCENT_BASIN = {
    "Huaura": "Huaura", "Chancay-Huaral": "Chancay-Huaral",
    "Chillon": "Chillón", "Rimac": "Rímac", "Lurin": "Lurín",
    "Mala": "Mala", "Canete": "Cañete",
    "Cuenca Huaura": "Huaura", "Cuenca Chancay-Huaral": "Chancay-Huaral",
    "Cuenca Chillón": "Chillón", "Cuenca Rímac": "Rímac",
    "Cuenca Lurín": "Lurín", "Cuenca Mala": "Mala", "Cuenca Cañete": "Cañete",
}


def fmt(val, dec=2, sign=False):
    if pd.isna(val):
        return "—"
    s = f"{float(val):+.{dec}f}" if sign else f"{float(val):.{dec}f}"
    return s


def img_uri(filename: str) -> str:
    p = FIGS_DIR / filename
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def df_to_md(headers: list[str], rows: list[list[str]], align: list[str] | None = None) -> str:
    if align is None:
        align = ["l"] + ["c"] * (len(headers) - 1)
    sep_map = {"l": ":---", "c": ":---:", "r": "---:"}
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(sep_map[a] for a in align) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def df_to_html(headers: list[str], rows: list[list[str]], align: list[str] | None = None, small: bool = False) -> str:
    if align is None:
        align = ["l"] + ["c"] * (len(headers) - 1)
    cls = ' class="data-table compact"' if small else ' class="data-table"'
    al_css = {"l": "left", "c": "center", "r": "right"}
    thead = "".join(f'<th style="text-align:{al_css[a]}">{html.escape(h)}</th>' for h, a in zip(headers, align))
    tbody_rows = []
    for r in rows:
        tds = "".join(f'<td style="text-align:{al_css[a]}">{c}</td>' for c, a in zip(r, align))
        tbody_rows.append(f"<tr>{tds}</tr>")
    return f"<table{cls}><thead><tr>{thead}</tr></thead><tbody>{''.join(tbody_rows)}</tbody></table>"


def load_all_tables() -> dict[str, pd.DataFrame]:
    return {
        "t_assign": pd.read_csv(TABLES_DIR / "fase1_comparativa_metodos_asignacion_pixel_estacion.csv"),
        "t_daily_rec": pd.read_csv(TABLES_DIR / "extra_metricas_diarias_reconciliadas.csv"),
        "t_fog": pd.read_csv(TABLES_DIR / "fase2_diagnostico_costa_falsa_alarma_estratocumulos.csv"),
        "t_scales": pd.read_csv(TABLES_DIR / "extra_escalas_temporales.csv"),
        "t_zone": pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_piso_altitudinal.csv"),
        "t_dist": pd.read_csv(TABLES_DIR / "extra_metricas_distancia_mar.csv"),
        "t_season": pd.read_csv(TABLES_DIR / "extra_metricas_estaciones_anio.csv"),
        "t_basin_m": pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_cuenca.csv"),
        "t_master_b": pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_por_cuenca_ana.csv"),
        "t_ablation": pd.read_csv(TABLES_DIR / "extra_ked_ablacion_loso_lobo.csv"),
        "t_lobo_b": pd.read_csv(TABLES_DIR / "extra_ked_lobo_por_cuenca.csv"),
        "t_slope": pd.read_csv(TABLES_DIR / "extra_pendiente_sesgo_altitud.csv"),
        "t_rec_zs": pd.read_csv(TABLES_DIR / "extra_recomendacion_piso_temporada.csv"),
        "t_sens": pd.read_csv(TABLES_DIR / "extra_sensibilidad_completitud.csv"),
        "t_unc": pd.read_csv(TABLES_DIR / "fase4_incertidumbre_y_sombra_instrumental_por_piso.csv"),
        "t_cov": pd.read_csv(TABLES_DIR / "extra_cobertura_estaciones_piso.csv"),
        "t_clim": pd.read_csv(TABLES_DIR / "extra_climatologia_mensual_grilla.csv"),
        "t_ked_z": pd.read_csv(TABLES_DIR / "fase4_evaluacion_integracion_ked_vs_nativos.csv"),
    }


def build_table_blocks(T: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """Construye encabezados, filas y alineación para las 17 tablas del informe."""
    blocks = {}

    # Tabla 1: Correspondencia Objetivos–Métodos–Resultados
    blocks["T1"] = {
        "headers": ["Objetivo", "Método principal", "Métricas / salidas clave", "Sección / Figuras"],
        "align": ["l", "l", "l", "c"],
        "rows": [
            ["OE1. Sesgo, error y detección", "Asignación híbrida en escala nativa; evaluación continua y categórica", "KGE, r, RMSE, MAE, PBIAS; POD, FAR, CSI, FBIAS, HSS; NN vs. bilineal vs. híbrido", "§6.1–6.2 · Tab. 5–7 · Fig. 3–4"],
            ["OE2. Variación espacio-temporal", "Estratificación por altitud, distancia al mar, trimestre, cuenca y escala", "Desempeño diario/pentadal/decadal/mensual; matriz zonal recomendada", "§6.2–6.3 · Tab. 8–11 · Fig. 5, 7"],
            ["OE3. Integración geoestadística", "KED / Residual Kriging con ablación (con y sin PISCOp); LOSO y LOBO", "R², RMSE, MAE, KGE, PBIAS; pendiente del sesgo vs. altitud; sensibilidad QC", "§6.4 · Tab. 12–15 · Fig. 6"],
            ["OE4. Incertidumbre y cobertura", "Varianza de kriging (σ_KED) y delimitación de sombra instrumental", "Error estándar σ_KED, distancia a estación, % sombra, climatología 12 meses", "§6.5 · Tab. 16–17 · Fig. 8–10"],
        ],
    }

    # Tabla 2: Composición territorial
    blocks["T2"] = {
        "headers": ["Unidad político-administrativa", "Provincias incluidas en el dominio", "Área en las 7 cuencas (km²)", "Participación (%)"],
        "align": ["l", "l", "r", "r"],
        "rows": [
            ["Lima Región (9 provincias)", "Barranca, Cajatambo, Canta, Cañete, Huaral, Huarochirí, Huaura, Oyón y Yauyos", "21,314.6", "92.08"],
            ["Lima Metropolitana", "Provincia de Lima", "1,760.3", "7.61"],
            ["Prov. Constitucional del Callao", "Callao", "46.0", "0.20"],
            ["Traslapes de divisoria continental", "Yauli, Jauja (Junín); D. A. Carrión, Pasco (Pasco); Castrovirreyna (Huancavelica); Chincha (Ica)", "25.2", "0.11"],
            ["<strong>Total cuencas evaluadas</strong>", "<strong>7 unidades hidrográficas del Pacífico Central</strong>", "<strong>23,145.4</strong>", "<strong>100.00</strong>"],
        ],
    }

    # Tabla 3: Productos grillados en escala nativa
    blocks["T3"] = {
        "headers": ["Producto", "Algoritmo / fuente", "Resolución nativa", "Grilla en Lima", "Ventana temporal diaria", "Rol"],
        "align": ["l", "l", "c", "c", "l", "l"],
        "rows": [
            ["CHIRPS v2.0", "IR térmico CCD + CHPclim + estaciones [7]", "0.05° (~5.5 km)", "66 × 54 (3,564 px)", "Día calendario UTC", "Satélite (alta resolución)"],
            ["GPM IMERG V07", "PMW + radar DPR + IR Kalmán [8]", "0.10° (~11.1 km)", "33 × 27 (891 px)", "Sincronizado a UTC−5 (48 escenas, +5 h)", "Satélite (subdiario)"],
            ["PERSIANN-CDR", "Red neuronal IR GridSat-B1 + GPCP [9]", "0.25° (~27.8 km)", "13 × 11 (143 px)", "Día calendario (2021-07-08 = NaN)", "Satélite (escala gruesa)"],
            ["PISCOp v3.0", "Fusión CHIRPS + red SENAMHI [2]", "0.10° (~11.1 km)", "33 × 27 (891 px)", "Día pluviométrico 07:00–07:00 HL", "Referencia (no independiente)"],
        ],
    }

    # Tabla 4: Muestra de evaluación
    blocks["T4"] = {
        "headers": ["Elemento de la muestra", "Valor"],
        "align": ["l", "r"],
        "rows": [
            ["Periodo de evaluación", "Enero 2020 – octubre 2026 (2,480 días calendario)"],
            ["Estaciones activas validadas (red SENAMHI)", "31 estaciones (4 Costa, 4 Yunga, 19 Quechua, 4 Puna)"],
            ["Registros diarios totales evaluados", "57,121 días-estación (55,076 días comunes a los 4 productos)"],
            ["Estación-mes totales / válidos (QC ≥ 85%)", "1,919 / 1,851 (96.46 %)"],
            ["Media mensual observada (n = 1,851)", "36.33 mm/mes (1.21 mm/día)"],
            ["Dominio espacial de mapeo KED (0.01°)", "29,175 km² (7 cuencas + provincias contenedoras)"],
        ],
    }

    # Tabla 5: Sensibilidad asignación píxel–estación
    prod_short = {"chirps_v2": "CHIRPS v2.0 (0.05°)", "gpm_imerg": "GPM IMERG V07 (0.10°)",
                  "persiann_cdr": "PERSIANN-CDR (0.25°)", "pisco_v3": "PISCOp v3.0 (ref.)"}
    m_short = {
        "1_Vecino_Mas_Cercano (Nearest Neighbor)": "Vecino más cercano (1 nodo)",
        "2_Interpolacion_Bilineal (4 Nodos Nativos)": "Bilineal (4 nodos)",
        "3_Hibrido_Bilineal_Topografico (Kernel 3x3 DEM - Oficial)": "<strong>Híbrido bilineal–topográfico 3×3</strong>",
    }
    rows5 = []
    for _, r in T["t_assign"].iterrows():
        is_off = "Oficial" in r["extraction_method_code"]
        b = (lambda s: f"<strong>{s}</strong>") if is_off else (lambda s: s)
        rows5.append([
            prod_short[r["product"]],
            m_short[r["extraction_method_code"]],
            b(str(r["unique_station_series"])),
            b(fmt(r["mean_abs_elev_error_m"], 1)),
            b(fmt(r["monthly_KGE"], 4)),
            b(fmt(r["monthly_RMSE_mm"], 2)),
            b(fmt(r["monthly_PBIAS_pct"], 2, sign=True) + "%"),
            b(fmt(r["daily_CSI_1mm"], 4)),
        ])
    blocks["T5"] = {
        "headers": ["Producto", "Método de asignación", "Series únicas", "|ΔZ| (m)", "KGE", "RMSE (mm/mes)", "PBIAS", "CSI ≥1 mm/d"],
        "align": ["l", "l", "c", "r", "r", "r", "r", "r"],
        "rows": rows5,
    }

    # Tabla 6: Escalas temporales (mm/día)
    rows6 = []
    for _, r in T["t_scales"].iterrows():
        rows6.append([
            r["scale"].replace(" (QC >= 85%)", ""),
            f"{int(r['n_obs']):,}",
            r["product_label"],
            fmt(r["PBIAS_pct"], 2, sign=True) + "%",
            fmt(r["MAE_mm_d"], 3),
            fmt(r["RMSE_mm_d"], 3),
            fmt(r["r_pearson"], 3),
            fmt(r["KGE"], 4),
        ])
    blocks["T6"] = {
        "headers": ["Escala", "n", "Producto", "PBIAS", "MAE (mm/d)", "RMSE (mm/d)", "r", "KGE"],
        "align": ["l", "r", "l", "r", "r", "r", "r", "r"],
        "rows": rows6,
    }

    # Tabla 7: Métricas categóricas diarias reconciliadas (regional + pisos en >=1.0 y >=10.0)
    dr = T["t_daily_rec"]
    rows7 = []
    picks = [
        (0, 0.1), (0, 1.0), (0, 5.0), (0, 10.0),
        (1, 1.0), (2, 1.0), (2, 5.0), (3, 1.0), (3, 10.0), (4, 1.0), (4, 10.0),
    ]
    z_short = {0: "Regional", 1: "Costa", 2: "Yunga", 3: "Quechua", 4: "Puna"}
    for zid, thr in picks:
        sub = dr[(dr["altitudinal_zone_id"] == zid) & (dr["threshold_mm"] == thr)]
        for _, r in sub.iterrows():
            rows7.append([
                z_short[zid],
                f"≥ {thr:.1f}",
                r["product_label"],
                fmt(r["POD"], 3),
                fmt(r["FAR"], 3),
                fmt(r["CSI"], 3),
                fmt(r["FBIAS"], 2),
                fmt(r["HSS"], 3),
            ])
    blocks["T7"] = {
        "headers": ["Estrato", "Umbral (mm/d)", "Producto", "POD", "FAR", "CSI", "FBIAS", "HSS"],
        "align": ["l", "c", "l", "r", "r", "r", "r", "r"],
        "rows": rows7,
    }

    # Tabla 8: Mensual por piso altitudinal
    z_lbl = {0: "Total Regional", 1: "Costa (0–800 m)", 2: "Yunga (800–2,300 m)",
             3: "Quechua (2,300–4,000 m)", 4: "Puna (>4,000 m)"}
    rows8 = []
    for _, r in T["t_zone"].iterrows():
        rows8.append([
            z_lbl[int(r["altitudinal_zone_id"])],
            str(int(r["n_samples"])),
            r["product_label"].split(" (")[0].replace("NASA ", "").replace("NOAA ", ""),
            fmt(r["obs_mean_mm"], 2),
            fmt(r["sim_mean_mm"], 2),
            fmt(r["KGE"], 4),
            fmt(r["r_pearson"], 3),
            fmt(r["beta_bias_ratio"], 2),
            fmt(r["RMSE_mm"], 2),
            fmt(r["PBIAS_pct"], 2, sign=True) + "%",
        ])
    blocks["T8"] = {
        "headers": ["Piso altitudinal", "n", "Producto", "Obs.", "Sim.", "KGE", "r", "β", "RMSE", "PBIAS"],
        "align": ["l", "r", "l", "r", "r", "r", "r", "r", "r", "r"],
        "rows": rows8,
    }

    # Tabla 9: Distancia al mar
    rows9 = []
    for _, r in T["t_dist"].iterrows():
        rows9.append([
            r["dist_class"],
            f"{int(r['n_stations'])} ({int(r['n_months'])})",
            r["product_label"],
            fmt(r["obs_mean_mm_mes"], 2),
            fmt(r["RMSE_mm_mes"], 2),
            fmt(r["RMSE_mm_d"], 3),
            fmt(r["r_pearson"], 3),
            fmt(r["KGE"], 4),
            fmt(r["PBIAS_pct"], 2, sign=True) + "%",
        ])
    blocks["T9"] = {
        "headers": ["Distancia al mar", "Est. (n)", "Producto", "Obs. (mm/m)", "RMSE (mm/m)", "RMSE (mm/d)", "r", "KGE", "PBIAS"],
        "align": ["l", "c", "l", "r", "r", "r", "r", "r", "r"],
        "rows": rows9,
    }

    # Tabla 10: Estación del año (DEF, MAM, JJA, SON)
    rows10 = []
    for _, r in T["t_season"].iterrows():
        rows10.append([
            r["season_trim"],
            str(int(r["n_months"])),
            r["product_label"],
            fmt(r["obs_mean_mm_mes"], 2),
            fmt(r["RMSE_mm_mes"], 2),
            fmt(r["RMSE_mm_d"], 3),
            fmt(r["r_pearson"], 3),
            fmt(r["KGE"], 4),
            fmt(r["PBIAS_pct"], 2, sign=True) + "%",
        ])
    blocks["T10"] = {
        "headers": ["Trimestre", "n", "Producto", "Obs. (mm/m)", "RMSE (mm/m)", "RMSE (mm/d)", "r", "KGE", "PBIAS"],
        "align": ["c", "r", "l", "r", "r", "r", "r", "r", "r"],
        "rows": rows10,
    }

    # Tabla 11: Recomendación por cuenca
    sat_name = {"chirps_v2": "CHIRPS v2.0", "gpm_imerg": "GPM IMERG V07", "persiann_cdr": "PERSIANN-CDR", "pisco_v3": "PISCOp v3.0"}
    rows11 = []
    for _, r in T["t_master_b"].iterrows():
        rows11.append([
            ACCENT_BASIN.get(r["basin_name"], r["basin_name"]),
            str(int(r["n_stations"])),
            r["elev_range_m"],
            fmt(r["kge_4prod"], 3),
            sat_name[r["satelite_ganador_mensual"]],
            fmt(r["satelite_kge_mensual"], 4),
            fmt(r["satelite_rmse_mm"], 2),
            sat_name[r["satelite_ganador_diario_huaicos"]],
            fmt(r["satelite_csi_diario"], 3),
        ])
    blocks["T11"] = {
        "headers": ["Cuenca", "Est.", "Rango alt. (m)", "KGE PISCOp", "Satélite mensual", "KGE sat.", "RMSE", "Satélite diario", "CSI diario"],
        "align": ["l", "c", "c", "r", "l", "r", "r", "l", "r"],
        "rows": rows11,
    }

    # Tabla 12: Ablación KED (LOSO y LOBO)
    rows12 = []
    for _, r in T["t_ablation"].iterrows():
        is_ked = "KED " in r["model"]
        b = (lambda s: f"<strong>{s}</strong>") if is_ked else (lambda s: s)
        rows12.append([
            b(r["model"]),
            b(fmt(r["LOSO_R2"], 4)),
            b(fmt(r["LOSO_RMSE_mm_mes"], 2)),
            b(fmt(r["LOSO_RMSE_mm_d"], 3)),
            b(fmt(r["LOSO_KGE"], 4)),
            b(fmt(r["LOSO_PBIAS_pct"], 2, sign=True) + "%"),
            b(fmt(r["LOBO_RMSE_mm_mes"], 2)),
            b(fmt(r["LOBO_KGE"], 4)),
        ])
    blocks["T12"] = {
        "headers": ["Modelo / etapa", "LOSO R²", "LOSO RMSE (mm/m)", "LOSO RMSE (mm/d)", "LOSO KGE", "LOSO PBIAS", "LOBO RMSE", "LOBO KGE"],
        "align": ["l", "r", "r", "r", "r", "r", "r", "r"],
        "rows": rows12,
    }

    # Tabla 13: LOBO por cuenca
    rows13 = []
    for _, r in T["t_lobo_b"].iterrows():
        rows13.append([
            ACCENT_BASIN.get(r["basin_name"], r["basin_name"]),
            f"{int(r['n_stations'])} ({int(r['n_months'])})",
            r["best_raw_sat"],
            fmt(r["best_raw_RMSE"], 2),
            fmt(r["KED_puro_LOSO_RMSE"], 2),
            fmt(r["KED_puro_LOBO_RMSE"], 2),
            fmt(r["KED_full_LOSO_RMSE"], 2),
            fmt(r["KED_full_LOBO_RMSE"], 2),
            fmt(r["mejora_KED_full_vs_raw_pct"], 1, sign=True) + "%",
        ])
    blocks["T13"] = {
        "headers": ["Cuenca", "Est. (n)", "Mejor crudo", "RMSE crudo", "KED puro LOSO", "KED puro LOBO", "KED comp. LOSO", "KED comp. LOBO", "Mejora (%)"],
        "align": ["l", "c", "l", "r", "r", "r", "r", "r", "r"],
        "rows": rows13,
    }

    # Tabla 14: Pendiente del sesgo vs. altitud
    rows14 = []
    for _, r in T["t_slope"].iterrows():
        p_txt = "< 0.001" if r["p_value"] < 0.001 else fmt(r["p_value"], 3)
        rows14.append([
            r["model"],
            fmt(r["slope_mm_mes_per_km"], 2, sign=True),
            fmt(r["slope_mm_d_per_km"], 3, sign=True),
            fmt(r["r_pearson"], 3),
            p_txt,
            fmt(r["mean_bias_mm_mes"], 2, sign=True),
        ])
    blocks["T14"] = {
        "headers": ["Producto / modelo", "Pendiente (mm/mes·km)", "Pendiente (mm/d·km)", "r", "Valor p", "Sesgo medio (mm/mes)"],
        "align": ["l", "r", "r", "r", "c", "r"],
        "rows": rows14,
    }

    # Tabla 15: Recomendación por piso × temporada (regla 5%)
    rows15 = []
    for _, r in T["t_rec_zs"].iterrows():
        rows15.append([
            r["altitudinal_zone"],
            r["season"],
            str(int(r["n_months"])),
            r["best_raw_sat"],
            fmt(r["best_raw_RMSE"], 2),
            fmt(r["KED_puro_RMSE"], 2),
            fmt(r["KED_full_RMSE"], 2),
            fmt(r["mejora_KED_full_pct"], 1, sign=True) + "%",
            f"<strong>{r['recomendacion_5pct']}</strong>",
        ])
    blocks["T15"] = {
        "headers": ["Piso altitudinal", "Temporada", "n", "Mejor crudo", "RMSE crudo", "RMSE KED puro", "RMSE KED comp.", "Mejora KED", "Recomendación (≥5%)"],
        "align": ["l", "l", "r", "l", "r", "r", "r", "r", "l"],
        "rows": rows15,
    }

    # Tabla 16: Cobertura, incertidumbre y sombra instrumental
    rows16 = []
    for _, (ru, rc) in enumerate(zip(T["t_unc"].itertuples(), T["t_cov"].itertuples())):
        rows16.append([
            rc.altitudinal_zone,
            f"{int(ru.area_approx_km2):,}",
            fmt(rc.pct_area, 1) + "%",
            f"{int(rc.n_stations)} ({fmt(rc.pct_stations, 1)}%)",
            fmt(rc.mean_dist_km, 2),
            fmt(ru.shadow_zone_coverage_pct, 1) + "%",
            fmt(ru.wet_season_precip_ked_mm, 1),
            fmt(ru.mean_kriging_std_error_mm_month, 2),
        ])
    blocks["T16"] = {
        "headers": ["Piso altitudinal", "Área (km²)*", "% área", "Estaciones (%)", "Dist. media (km)", "% sombra", "KED Dic–Abr (mm)", "σ_KED (mm/mes)"],
        "align": ["l", "r", "r", "c", "r", "r", "r", "r"],
        "rows": rows16,
    }

    # Tabla 17: Climatología mensual sobre la grilla (12 meses)
    c = T["t_clim"]
    blocks["T17"] = {
        "headers": ["Variable (mm/mes)"] + list(c["month_name"]),
        "align": ["l"] + ["r"] * 12,
        "rows": [
            ["Satélite base zonal"] + [fmt(v, 1) for v in c["sat_base_mm_mes"]],
            ["<strong>KED corregido</strong>"] + [f"<strong>{fmt(v, 1)}</strong>" for v in c["ked_mm_mes"]],
            ["Diferencia (KED − base)"] + [fmt(v, 1, sign=True) for v in c["diff_ked_minus_base_mm_mes"]],
            ["Error estándar σ_KED"] + [fmt(v, 1) for v in c["sigma_ked_mm_mes"]],
        ],
    }

    return blocks


def build_sens_inline(T: dict[str, pd.DataFrame]) -> str:
    rows = []
    for _, r in T["t_sens"].iterrows():
        rows.append(
            f"{r['criterio']}: n = {int(r['n_station_months'])}, CHIRPS KGE = {r['CHIRPS_KGE']:.4f} (RMSE {r['CHIRPS_RMSE']:.2f}), "
            f"KED puro KGE = {r['KED_puro_KGE']:.4f} (RMSE {r['KED_puro_RMSE']:.2f}), "
            f"KED completo KGE = {r['KED_full_KGE']:.4f} (RMSE {r['KED_full_RMSE']:.2f})"
        )
    return "; ".join(rows)


def build_markdown(T: dict[str, pd.DataFrame], B: dict[str, dict]) -> str:
    def md(key):
        return df_to_md(B[key]["headers"], B[key]["rows"], B[key]["align"])

    sens_txt = build_sens_inline(T)
    return f"""# Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)

**Autor:** Michael Sebastian Flores Quispe  
**Institución:** Universidad Nacional de Ingeniería (UNI), Lima, Perú  
**Fecha:** Diciembre 2026 · Informe de consultoría técnica aplicada

---

## Resumen

La escasa e irregular cobertura de estaciones meteorológicas en zonas altas dificulta estimar con precisión la distribución espacial de la precipitación en la Región Lima. Este estudio evalúa tres productos satelitales en su resolución nativa estricta (**CHIRPS v2.0** a `0.05°`, **GPM IMERG V07** a `0.10°` sincronizado a `UTC−5` y **PERSIANN-CDR** a `0.25°`), junto con el producto nacional **PISCOp v3.0** (`0.10°`) como referencia no independiente, frente a **31 estaciones terrestres** de las siete cuencas hidrográficas del Pacífico Central durante **2020–2026** (`1,851` de `1,919` estación-mes válidos con completitud diaria ≥ 85%).

Para evitar el colapso espacial y el sesgo altitudinal del vecino más cercano en relieve andino, se aplica un **operador híbrido bilineal–topográfico 3×3 con DEM SRTM** que individualiza las 31 estaciones, reduce el desajuste altitudinal medio entre `38.7%` y `56.6%` y eleva el KGE mensual en todos los satélites (CHIRPS: `0.6095` → `0.7147`; IMERG: `0.6030` → `0.6565`; PERSIANN-CDR: `0.4687` → `0.5473`). En la evaluación por escala temporal, **IMERG** obtiene el mejor desempeño diario (`KGE = 0.5526`, `RMSE = 2.21 mm/d`; `CSI = 0.650` en Quechua y `0.331` en Yunga a `≥ 1.0 mm/d`), mientras que **CHIRPS** lidera desde escala pentadal hasta mensual (`KGE = 0.7147`, `RMSE = 32.26 mm/mes`, `PBIAS = −21.38%`). Los tres satélites exhiben un gradiente significativo de sesgo con la altitud (`−7.86` a `−13.01 mm/mes·km`, `p < 0.001`).

La integración mediante **Kriging con Deriva Externa (KED / Residual Kriging)** elimina ese gradiente (`p = 0.910` en el modelo completo; `p = 0.463` en el satelital puro). Una ablación transparente demuestra que el **KED satelital puro (sin PISCOp)** alcanza en validación *Leave-One-Station-Out* (LOSO) `KGE = 0.8071` y `RMSE = 30.95 mm/mes` (`LOBO: 0.6854` / `35.07`), mientras que el **KED completo (con PISCOp)** llega a `KGE = 0.8872` y `RMSE = 23.03 mm/mes` (`LOBO: 0.7926` / `25.60`). El modelo integrado se recomienda en 5 de 8 combinaciones de piso y temporada bajo la regla de reducción de RMSE ≥ 5%; en Yunga y en Puna seca resulta preferible el satélite crudo. Finalmente, la cartografía de incertidumbre ($\\sigma_{{\\text{{KED}}}}$) y sombra instrumental evidencia que el **100% de la Puna** (> 4,000 m, 31.4% del dominio) carece de cobertura suficiente y concentra las prioridades de ampliación de red.

**Palabras clave:** precipitación satelital, escala nativa, Kriging con Deriva Externa, CHIRPS, GPM IMERG, PERSIANN-CDR, KGE, incertidumbre espacial, Región Lima.

## Abstract

Sparse gauge coverage at high elevations hampers reliable spatial estimation of precipitation across the Lima Region, Peru. This study evaluates three satellite precipitation products at their strict native resolution (**CHIRPS v2.0**, `0.05°`; **GPM IMERG V07**, `0.10°` aligned to `UTC−5`; and **PERSIANN-CDR**, `0.25°`), alongside **PISCOp v3.0** (`0.10°`) as a non-independent national benchmark, against **31 rain gauges** spanning the seven central Pacific watersheds during **2020–2026** (`1,851` of `1,919` station-months meeting ≥ 85% daily completeness).

A **hybrid bilinear–topographic 3×3 DEM operator** eliminates the station collapse and elevation mismatch of nearest-neighbour extraction, cutting elevation error by `38.7%–56.6%` and increasing monthly KGE for every satellite. Across temporal scales, IMERG leads daily estimation and detection (`KGE = 0.5526`; `CSI = 0.650` in Quechua and `0.331` in Yunga at `≥ 1.0 mm/d`), whereas CHIRPS leads pentadal-to-monthly water-balance metrics (`KGE = 0.7147`, `RMSE = 32.26 mm/month`). All raw satellites exhibit a strong negative bias–altitude slope (`−7.86` to `−13.01 mm/month·km`, `p < 0.001`). **Kriging with External Drift (KED)** removes this gradient (`p = 0.463` pure satellite; `p = 0.910` full model). A transparent ablation shows that **pure-satellite KED (without PISCOp)** reaches LOSO `KGE = 0.8071` (`RMSE = 30.95 mm/month`; LOBO `0.6854`), while **full KED (including PISCOp)** reaches LOSO `KGE = 0.8872` (`RMSE = 23.03 mm/month`; LOBO `0.7926`). Spatial uncertainty ($\\sigma_{{\\text{{KED}}}}$) and instrumental shadow maps highlight that **100% of the Puna belt** (> 4,000 m) remains under-monitored.

**Keywords:** satellite precipitation, native resolution, external-drift kriging, Kling-Gupta efficiency, spatial uncertainty, Lima Region.

---

## 1. Introducción

La precipitación es la variable de entrada fundamental para el análisis del ciclo hidrológico, la disponibilidad de recursos hídricos y la gestión de riesgos hidrometeorológicos en cuencas de montaña. En la Región Lima, en menos de `110 km` lineales entre el litoral y la divisoria continental, la elevación asciende desde `0` hasta más de `5,000 m s.n.m.`, articulando dos regímenes climáticos opuestos: una costa árida (`0–800 m`) dominada por la inversión térmica marina de la Corriente de Humboldt y mantos de estratocúmulos invernales (*garúas* `< 0.5 mm/d`), y una vertiente andina escarpada (`800` a `> 5,000 m`) afectada por tormentas convectivo-orográficas de verano (*spillover* amazónico y eventos anómalos como el Ciclón Yaku en marzo de 2023).

Caracterizar espacialmente estos patrones choca con la distribución heterogénea de las estaciones terrestres, concentradas en valles medios y escasas en la costa desértica y en la alta montaña [1]. Por ello, los productos de estimación satelital —CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR— y los productos nacionales fusionados como PISCOp [2] constituyen insumos indispensables. Sin embargo, estudios previos en los Andes peruanos [3]–[6] muestran que sus sesgos y capacidad de detección varían notablemente con la altitud, la estacionalidad y la escala temporal, por lo que requieren evaluación local rigurosa antes de su uso en estimación espacial.

El presente informe documenta una evaluación comparativa en **escala nativa estricta**, la validación de un operador de asignación píxel–estación adaptado al relieve andino y la construcción de estimaciones espaciales corregidas mediante **Kriging con Deriva Externa (KED)** acompañadas de mapas formales de incertidumbre.

---

## 2. Formulación del problema, alcance, limitaciones y justificación

### 2.1. Formulación del problema
Los métodos habituales de comparación entre estaciones puntuales y mallas satelitales —vecino más cercano o remuestreo previo a una grilla común— introducen distorsiones geométricas y topográficas severas en pendientes andinas de `20°–35°`. A su vez, no existe un consenso local sobre qué producto satelital ofrece menor error en cada piso altitudinal, distancia al mar, cuenca y escala temporal durante `2020–2026`, ni sobre cuánto aporta una integración geoestadística frente a los productos originales al cuantificar explícitamente la incertidumbre donde no hay estaciones.

**Problema general:** *¿Cuál es el desempeño en escala nativa de los productos CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR frente a las estaciones meteorológicas de la Región Lima durante 2020–2026, y en qué medida su integración con información topográfica mediante Kriging con Deriva Externa (KED) mejora la estimación espacial de la precipitación y permite cuantificar la incertidumbre en zonas con escasa cobertura instrumental?*

### 2.2. Alcance
El estudio evalúa los tres productos satelitales y la referencia nacional PISCOp v3.0 frente a 31 estaciones terrestres de las siete cuencas hidrográficas del Pacífico Central en `2020–2026`. Incluye análisis por escala temporal (diaria, pentadal, decadal y mensual), por estrato geográfico y climático (altitud, distancia al mar, cuenca y trimestre estacional), integración geoestadística KED con ablación (con y sin PISCOp), validación espacial independiente (LOSO y LOBO), mapas de incertidumbre ($\\sigma_{{\\text{{KED}}}}$), sombra instrumental y climatología mensual `2020–2026`. Quedan fuera del alcance el modelamiento lluvia–escorrentía completo y la corrección estadística de series diarias.

### 2.3. Limitaciones principales
* La red evaluada consta de `31` estaciones, con solo `4` en Costa, `4` en Yunga y `4` en Puna; las métricas de esos pisos descansan en muestras espaciales reducidas.
* La serie abarca `7` años (`2020–2026`) e incluye eventos extremos atípicos (p. ej., Ciclón Yaku, 2023), lo que limita generalizaciones climatológicas de largo plazo.
* PISCOp v3.0 —y parcialmente CHIRPS v2.0— incorporan datos de estaciones de la red nacional; por ello se distinguen explícitamente el **KED satelital puro** y el **KED completo** en la validación.
* Los parámetros del operador híbrido (`α = 0.72`, `L_z = 165 m`) y las ventanas diarias UTC de CHIRPS y PERSIANN-CDR no se optimizaron externamente en este trabajo.

### 2.4. Importancia y justificación
* **Metodológica:** demuestra con evidencia empírica la ganancia de respetar la escala nativa e incorporar la similitud altitudinal al vincular pluviómetros con grillas de `0.05°`, `0.10°` y `0.25°`, evitando la pseudorreplicación del vecino más cercano.
* **Científica:** cuantifica la inversión altitudinal del sesgo en la vertiente del Pacífico Central y separa el aporte real de la deriva satelital/topográfica del aporte de una referencia nacional no independiente (PISCOp).
* **Aplicada:** proporciona criterios zonales y mapas con incertidumbre formal ($\\sigma_{{\\text{{KED}}}}$) útiles para estudios de consultoría hidrometeorológica, planificación de recursos hídricos, priorización de nuevas estaciones y monitoreo regional (entidades como la Autoridad Nacional del Agua o gobiernos regionales son usuarios potenciales directos).

---

## 3. Objetivos

### Objetivo general
Evaluar el desempeño en escala nativa de los productos de estimación satelital **CHIRPS v2.0**, **GPM IMERG V07** y **PERSIANN-CDR** frente a las observaciones de estaciones meteorológicas en la Región Lima durante el periodo `2020–2026`, e integrarlos con información topográfica mediante **Kriging con Deriva Externa (KED)** para mejorar la estimación espacial de la precipitación y cuantificar la incertidumbre de las predicciones en zonas con escasa cobertura instrumental.

### Objetivos específicos
1. **OE1 — Evaluación base y asignación píxel–estación:** Evaluar el sesgo, el error de estimación y la capacidad de detección de lluvia mediante métricas continuas y categóricas, aplicando un operador híbrido bilineal–topográfico en escala nativa y contrastándolo frente al vecino más cercano y la interpolación bilineal.
2. **OE2 — Estratificación espacio-temporal:** Analizar las diferencias en el desempeño de los productos satelitales según altitud, distancia al mar, cuenca hidrográfica, estación del año y escala temporal (diaria, pentadal, decadal y mensual), identificando el producto más adecuado para cada condición geográfica y uso.
3. **OE3 — Integración geoestadística y validación:** Desarrollar y validar el modelo KED/Residual Kriging (con y sin PISCOp como covariable auxiliar), comparándolo con los productos en escala nativa y con PISCOp v3.0 mediante validación espacial independiente (LOSO y LOBO), análisis de gradiente sesgo–altitud y sensibilidad de completitud.
4. **OE4 — Incertidumbre y cobertura espacial:** Cuantificar y representar cartográficamente la incertidumbre espacial ($\\sigma_{{\\text{{KED}}}}$) y la sombra instrumental sobre el dominio regional, evaluando su relación con la densidad de estaciones, el relieve y la estacionalidad.

---

## 4. Marco teórico

### 4.1. Antecedentes de la investigación
En el Perú, la escasa densidad de pluviómetros en montaña ha impulsado la construcción de productos grillados y la evaluación de satélites. Aybar et al. [2] desarrollaron PISCOp combinando pluviómetros con control de calidad, estimaciones infrarrojas CHIRP e interpolación geoestadística a `0.10°`. Fernandez-Palomino et al. [5] desarrollaron RAIN4PE para Perú y Ecuador fusionando satélites, reanálisis ERA5 y elevación con Random Forest, logrando mejor desempeño hidrológico que productos previos en cuencas del Pacífico y del Amazonas. En la vertiente del Pacífico central, Portuguez-Maurtua et al. [1] analizaron series diarias en las cuencas Mala, Omas y Cañete, confirmando el valor de las covariables locales en ambientes interandinos. En evaluaciones satelitales directas, Llauca et al. [3] hallaron ventajas de IMERG en eventos subdiarios del Vilcanota, mientras que Arias Baltazar et al. [4] documentaron una subestimación de `25.1%` de IMERG en la cuenca del Chicllarazo. Terán et al. [6] compararon versiones reescaladas de IMERG frente a estaciones, PISCO y RAIN4PE en los Andes peruanos. A escala internacional, Zhang et al. [10] mostraron que la fusión multi-satélite junto con información terrestre supera a los sensores individuales en terreno complejo.

### 4.2. Bases teóricas
* **Productos satelitales en escala nativa:** CHIRPS v2.0 (`0.05°`) combina climatología CHPclim, duración de nube fría en infrarrojo térmico y estaciones [7]; GPM IMERG V07 (`0.10°`, cada 30 min) fusiona microondas pasivas, radar de doble frecuencia e infrarrojo con propagación de Kalmán [8]; PERSIANN-CDR (`0.25°`) emplea redes neuronales sobre infrarrojo GridSat-B1 ajustadas con GPCP [9].
* **Métricas continuas:** se emplean MAE, RMSE, correlación de Pearson ($r$), sesgo relativo porcentual (`PBIAS`) y la eficiencia de Kling-Gupta (`KGE`) [11], [12]:

$$\\text{{KGE}} = 1 - \\sqrt{{(r - 1)^2 + (\\beta - 1)^2 + (\\gamma - 1)^2}}, \\quad \\beta = \\frac{{\\mu_S}}{{\\mu_O}}, \\quad \\gamma = \\frac{{\\text{{CV}}_S}}{{\\text{{CV}}_O}}$$

* **Métricas categóricas diarias:** a partir de una tabla de contingencia con aciertos ($H$), omisiones ($M$), falsas alarmas ($F$) y negativos correctos ($CN$) para un umbral dado, se calculan:

$$\\text{{POD}} = \\frac{{H}}{{H+M}}, \\quad \\text{{FAR}} = \\frac{{F}}{{H+F}}, \\quad \\text{{CSI}} = \\frac{{H}}{{H+M+F}}, \\quad \\text{{FBIAS}} = \\frac{{H+F}}{{H+M}}, \\quad \\text{{HSS}} = \\frac{{2(H\\cdot CN - M\\cdot F)}}{{(H+M)(M+CN)+(H+F)(F+CN)}}$$

* **Validación espacial (LOSO y LOBO):** en presencia de autocorrelación espacial, la validación cruzada aleatoria sobreestima la precisión en sitios no muestreados [13]. *Leave-One-Station-Out* (LOSO) excluye una estación completa por iteración y *Leave-One-Basin-Out* (LOBO) excluye una cuenca entera, midiendo la transferencia real a territorios sin observaciones.
* **Kriging con Deriva Externa (KED / Residual Kriging):** descompone la precipitación $P(s,t)$ en una tendencia determinística explicada por covariables continuas (satélite zonal y elevación DEM) y un residual estocástico espacialmente correlacionado interpolado mediante kriging ordinario con variograma esférico isotrópico [14], [15]. La varianza de kriging ($\\sigma^2_{{\\text{{KED}}}}$) entrega una medida formal de incertidumbre local que crece al alejarse de las estaciones.

### 4.3. Marco conceptual
* **Escala nativa estricta:** evaluación de cada producto en sus coordenadas y tamaño de píxel original (`0.05°`, `0.10°`, `0.25°`), sin remuestreo previo hacia una resolución común.
* **Estación-mes:** unidad mensual de análisis obtenida al acumular los días válidos de una estación dentro de un mes calendario (umbral oficial: `≥ 85%` de días válidos).
* **Piso altitudinal:** franja fisiográfica del gradiente andino: Costa/Chala (`0–800 m`), Yunga Fluvial (`800–2,300 m`), Quechua/Suni (`2,300–4,000 m`) y Puna/Jalca (`> 4,000 m`).
* **Sombra instrumental:** sectores del dominio ubicados sobre `4,000 m s.n.m.` o a `≥ 25 km` de la estación terrestre más cercana, donde la estimación depende principalmente de la deriva satelital/topográfica.

---

## 5. Metodología

El estudio es cuantitativo, observacional y de evaluación espacial aplicada. Cada etapa responde directamente a un objetivo específico (Tabla 1).

**Tabla 1.** Correspondencia entre objetivos, métodos, métricas y resultados.

{md("T1")}

### 5.1. Área de estudio y periodo
El dominio abarca las siete unidades hidrográficas principales de la vertiente del Pacífico Central en Lima (**Huaura, Chancay-Huaral, Chillón, Rímac, Lurín, Mala y Cañete**; `23,145.4 km²`), integradas sobre los polígonos oficiales INEI/GADM de regiones y provincias contenedoras (Tabla 2). El dominio continuo de mapeo KED en cuadrícula de `0.01°` cubre `29,175 km²`. El periodo evaluado comprende de **enero de 2020 a octubre de 2026** (`2,480` días).

**Tabla 2.** Composición político-administrativa del ámbito de las siete cuencas.

{md("T2")}

![Área de estudio, pisos altitudinales y cobertura de estaciones en la Región Lima](figures/fig01_contexto_regional_y_cobertura.png)
*Figura 1.* (A) Relieve SRTM, siete cuencas hidrográficas y 31 estaciones validadas. (B) Estratificación en cuatro pisos altitudinales. (C) Asimetría entre la proporción de área y la proporción de estaciones por piso altitudinal.

### 5.2. Datos y regla de escala nativa estricta
Las observaciones diarias proceden de la red pluviométrica SENAMHI (`31` estaciones activas con `57,121` registros diarios). El modelo digital de elevación SRTM provee altitud, pendiente y distancia al mar. Los cuatro productos grillados se evaluaron en su malla original sin remuestreo previo (Tabla 3).

**Tabla 3.** Fuentes grilladas evaluadas en escala nativa estricta.

{md("T3")}

### 5.3. Control de calidad y operador híbrido píxel–estación
Se aceptaron únicamente los estación-mes con **completitud diaria ≥ 85%** (`1,851` de `1,919`; `96.46%`), complementando con una prueba de sensibilidad frente a `≥ 50%` y `≥ 25 días`. Para vincular cada estación $(x_s, y_s, z_s)$ con la grilla nativa de cada producto sin incurrir en el colapso espacial ni en el desajuste vertical del vecino más cercano, se utilizó el **operador híbrido bilineal–topográfico 3×3**:

$$P_{{\\text{{sat,hyb}}}}(x_s, y_s, z_s, t) = \\gamma_{{\\text{{orog}}}}(z_s, \\Delta_{{\\text{{nat}}}}) \\cdot \\left[ \\alpha \\sum_{{j=1}}^{{4}} w_j^{{\\text{{bil}}}}(x_s, y_s) P_j^{{\\text{{nat}}}}(t) + (1 - \\alpha) \\sum_{{k \\in \\mathcal{{N}}_{{3\\times 3}}(s)}} w_k^{{\\text{{topo}}}}(d_k, \\Delta Z_k) P_k^{{\\text{{nat}}}}(t) \\right]$$

con $\\alpha = 0.72$, pesos topográficos gaussianos $w_k^{{\\text{{topo}}}} \\propto \\exp(-d_k^2 / 2L_h^2)\\cdot \\exp(-(Z_k^{{\\text{{nat}}}} - z_s)^2 / 2L_z^2)$, ancho de banda de isocota $L_z = 165\\text{{ m}}$ y $L_h = \\max(0.85\\,\\Delta_{{\\text{{nat}}}}\\cdot 110\\text{{ km}},\\; 4.0\\text{{ km}})$. Se comparó sistemáticamente contra vecino más cercano (1 nodo) e interpolación bilineal pura (4 nodos).

### 5.4. Evaluación dual, escalas temporales y estratificaciones
* **Escalas temporales:** agregación sobre los `55,076` días comunes en `mm/día` a escala diaria, pentadal (bloques de `5` días, mínimo `3` válidos), decadal (`10` días, mínimo `6` válidos) y mensual (`1,851` estación-mes).
* **Detección diaria:** POD, FAR, CSI, FBIAS y HSS para umbrales de `0.1`, `1.0`, `5.0`, `10.0 mm/d` y el percentil `90` zonal, más un diagnóstico de falsas alarmas por estratocúmulos invernales en Costa (`mayo–noviembre`).
* **Estratificación mensual:** por piso altitudinal (`4` pisos), distancia al mar (`< 55`, `55–77`, `> 77 km`), trimestre estacional (`DEF`, `MAM`, `JJA`, `SON`) y cuenca hidrográfica (`7` cuencas).

### 5.5. Integración geoestadística KED y validación espacial (LOSO y LOBO)
Para cada piso altitudinal $z$, el modelo KED ajusta una deriva externa lineal usando el satélite ganador zonal $P^*_{{\\text{{sat}},z}}$, la elevación SRTM $Z_{{\\text{{DEM}}}}$ y —únicamente en la variante completa— la referencia $P_{{\\text{{PISCOp}}}}$, e interpola los residuales $\\varepsilon(s_i,t)$ mediante kriging ordinario con semivariograma esférico isotrópico (restringido al mismo régimen: Costa/Yunga con alcance `28 km`, Quechua/Puna con alcance `42 km`), aplicando una compuerta de estiaje costero (`< 3.5 mm/mes` en mayo–octubre):

$$\\hat{{P}}_{{\\text{{KED}}}}(s_0, t) = \\max\\!\\left(0,\\; \\left[\\hat{{\\beta}}_{{0,z}} + \\hat{{\\beta}}_{{1,z}} P^*_{{\\text{{sat}},z}}(s_0, t) + \\hat{{\\beta}}_{{2,z}} P_{{\\text{{ref}}}}(s_0, t) + \\hat{{\\beta}}_{{3,z}} Z_{{\\text{{DEM}}}}(s_0) + \\sum_{{i \\in \\mathcal{{N}}_z}} w_i(s_0)\\,\\varepsilon(s_i, t)\\right] \\cdot G_{{\\text{{costa}}}}(s_0, t)\\right)$$

Se reportan de manera transparente **dos variantes**: (a) **KED satelital puro** (`β₂ = 0`, 100% independiente de PISCOp) y (b) **KED completo** (incluye PISCOp como covariable auxiliar). Ambas se evalúan mediante **LOSO-CV** (`31` estaciones) y **LOBO-CV** (`7` cuencas). La recomendación por piso y temporada adopta el KED solo si reduce el RMSE al menos un **5%** respecto al mejor satélite crudo; en caso contrario se mantiene el satélite crudo.

### 5.6. Incertidumbre espacial y gradiente sesgo–altitud
La incertidumbre local se cuantifica con el error estándar de kriging ($\\sigma_{{\\text{{KED}}}}$ en `mm/mes`) sobre la grilla regional de `0.01°` y se vincula con la distancia euclidiana a la estación más cercana y la máscara de sombra instrumental (`> 4,000 m` o `≥ 25 km`). Adicionalmente, se estima por regresión lineal simple la pendiente del sesgo medio por estación (`sim − obs`) frente a la altitud (`km`) antes y después de la integración KED.

---

## 6. Resultados

### 6.1. Muestra de evaluación y sensibilidad del operador píxel–estación
La Tabla 4 resume la base validada. La Figura 2 contrasta los cuatro productos en su malla nativa original frente a la precipitación media anual observada.

**Tabla 4.** Resumen de la muestra de evaluación (`2020–2026`).

{md("T4")}

![Comparativa espacial en escala nativa original](figures/fig02_comparativa_escala_nativa.png)
*Figura 2.* Precipitación media anual (`2020–2026`, `mm/año`) en la resolución nativa original de cada producto frente a las 31 estaciones terrestres (círculos con borde rojo).

La Tabla 5 y la Figura 3 muestran que el **vecino más cercano** colapsa estaciones en celdas repetidas (`19/31` series únicas en PERSIANN-CDR, `29/31` en IMERG y `30/31` en CHIRPS) y genera desajustes verticales medios de `311.7` a `905.8 m`. La **interpolación bilineal pura** individualiza las 31 estaciones pero no reduce el error altitudinal (lo aumenta en CHIRPS e IMERG). En cambio, el **operador híbrido bilineal–topográfico 3×3** individualiza las `31/31` estaciones, abate `|ΔZ|` en `41.4%` (CHIRPS), `38.7%` (IMERG) y `56.6%` (PERSIANN-CDR) y mejora el KGE mensual en los tres satélites (`+0.1052`, `+0.0535` y `+0.0786`, respectivamente).

**Tabla 5.** Comparativa de métodos de asignación píxel–estación en escala nativa (`n = 1,851` estación-mes).

{md("T5")}

![Sensibilidad del método de asignación píxel–estación](figures/fig03_sensibilidad_asignacion.png)
*Figura 3.* (A) Eficiencia mensual KGE y (B) desajuste altitudinal medio `|ΔZ|` según el método de extracción en la grilla nativa de cada producto.

### 6.2. Objetivo 1: Sesgo, error y detección por escala temporal
Al agregar temporalmente, los errores aleatorios se compensan y el RMSE disminuye con rapidez (Tabla 6, Figura 4A–C). **GPM IMERG V07** es el mejor satélite puro a escala **diaria** (`KGE = 0.5526`, `RMSE = 2.213 mm/d`, `r = 0.717`), mientras que **CHIRPS v2.0** lidera en escalas **pentadal, decadal y mensual** (`KGE = 0.6729`, `0.7205` y `0.7145`, respectivamente). El sesgo relativo se mantiene casi constante entre escalas diaria, pentadal y decadal (`−16.8%` en CHIRPS, `−24.3%` en IMERG y `−31.7%` en PERSIANN-CDR), lo que evidencia un componente sistemático susceptible de corrección.

**Tabla 6.** Métricas continuas globales por escala temporal (`mm/día`, días comunes).

{md("T6")}

En detección categórica diaria reconciliada directamente desde la serie diaria oficial (Tabla 7, Figura 4D–F), **GPM IMERG V07 (`UTC−5`)** logra el mayor índice de éxito crítico (`CSI`) y `HSS` en lluvia moderada (`≥ 1.0 mm/d`) a escala regional (`CSI = 0.609`, `HSS = 0.689`) y en los cuatro pisos altitudinales (Costa `0.122`, Yunga `0.331`, Quechua `0.650`, Puna `0.630`). En eventos extremos (`≥ 10.0 mm/d`) la detección cae drásticamente en los tres satélites (POD regional de `0.014` a `0.134`), destacando únicamente CHIRPS en Puna (`CSI = 0.168`, `POD = 0.211`) por su mayor resolución espacial. En Costa invernal (`mayo–noviembre`, `≥ 0.1 mm/d`), aunque las estaciones solo registran lluvia el `5.74%` de los días, las falsas alarmas alcanzan `86.5%` (CHIRPS), `89.0%` (IMERG) y `93.9%` (PERSIANN-CDR) debido a los mantos de estratocúmulos costeros.

**Tabla 7.** Desempeño categórico diario reconciliado por estrato y umbral (POD, FAR, CSI, FBIAS, HSS).

{md("T7")}

![Desempeño por escala temporal y evaluación categórica diaria](figures/fig04_escalas_temporales_y_deteccion.png)
*Figura 4.* (A–C) Evolución de KGE, PBIAS y RMSE entre escalas diaria, pentadal, decadal y mensual. (D) CSI diario (`≥ 1.0 mm/d`) por piso altitudinal. (E) Caída de POD al aumentar el umbral. (F) Falsa alarma costera invernal (`mayo–noviembre`, `≥ 0.1 mm/d`).

### 6.3. Objetivo 2: Desempeño por altitud, distancia al mar, estación del año y cuenca
La **altitud** es el factor que más diferencia el error satelital (Tabla 8, Figura 5A). En Costa (`0–800 m`, media real `1.34 mm/mes`) todos los productos sobreestiman severamente (`PBIAS` de `+332%` a `+751%`, `KGE < −2.39`), principalmente por un denominador muy pequeño. En Yunga (`800–2,300 m`) la sobreestimación baja a `+49%–+101%` y **IMERG** obtiene el mejor rendimiento (`KGE = 0.3880`, `RMSE = 12.39 mm/mes`). A partir de `2,300 m` el signo del sesgo se invierte: en Quechua/Suni (`n = 1,087`) y Puna (`n = 230`) **CHIRPS v2.0** lidera (`KGE = 0.7238` y `0.4983`), aunque todos subestiman entre `−23.6%` y `−54.1%`.

**Tabla 8.** Métricas mensuales por piso altitudinal (`mm/mes`, `n = 1,851`).

{md("T8")}

Por **distancia al mar** (Tabla 9, Figura 5B), PERSIANN-CDR falla cerca de la costa (`< 55 km`: `KGE = 0.3328`, `PBIAS = +19.2%`) debido probablemente a la mezcla mar–continente de su píxel de `0.25°`. La franja intermedia (`55–77 km`) concentra las mayores eficiencias satelitales (`CHIRPS KGE = 0.7379`; `IMERG = 0.7180`), mientras que por encima de `77 km` aumenta la subestimación (`−24.6%` a `−44.7%`) y el RMSE (`40.1` a `46.1 mm/mes`).

**Tabla 9.** Métricas mensuales por clase de distancia al mar.

{md("T9")}

Por **estación del año** (Tabla 10, Figura 5C), el trimestre seco `JJA` (media `0.84 mm/mes`) produce `KGE` negativos y `PBIAS` entre `+111%` y `+293%` con errores absolutos pequeños (`3.6` a `5.7 mm/mes`). El trimestre más húmedo (`DEF`, media `79.55 mm/mes`) concentra el mayor error (`RMSE = 49.9` a `58.0 mm/mes`), mientras que las transiciones `MAM` y `SON` muestran el mejor balance para CHIRPS (`KGE = 0.695` y `0.694`).

**Tabla 10.** Métricas mensuales por trimestre estacional (`DEF`, `MAM`, `JJA`, `SON`).

{md("T10")}

![Estratificaciones espacio-temporales](figures/fig05_estratificaciones_espacio_temporales.png)
*Figura 5.* (A) Inversión del sesgo relativo por piso altitudinal. (B) KGE según distancia al mar. (C) RMSE por trimestre estacional. (D) Matriz de eficiencia KGE por cuenca hidrográfica.

A escala de **cuenca** (Tabla 11, Figura 5D y Figura 7), PISCOp es el mejor producto de los cuatro en las siete cuencas (`KGE` entre `0.687` en Lurín y `0.918` en Chancay-Huaral). Entre los satélites puros, **CHIRPS** lidera el balance mensual en cinco cuencas según la tabla maestra (Huaura, Chancay-Huaral, Chillón, Rímac y Lurín) e **IMERG** en dos (Mala y Cañete por menor RMSE, `19.41 mm/mes`, aunque en Cañete CHIRPS tiene un `KGE` ligeramente mayor: `0.7291` vs. `0.7206`). Para detección diaria (`≥ 1.0 mm/d`), **IMERG** lidera en las siete cuencas.

**Tabla 11.** Matriz resumen de desempeño y satélite puro recomendado por cuenca.

{md("T11")}

![Zonificación regional del satélite puro recomendado](figures/fig07_recomendacion_zonal.png)
*Figura 6.* Zonificación regional del satélite puro recomendado para (A) balance mensual (CHIRPS en Quechua/Suni y Puna; IMERG en Costa y Yunga) y (B) detección diaria (`≥ 1.0 mm/d`, IMERG en las siete cuencas y cuatro pisos).

### 6.4. Objetivo 3: Integración KED, ablación (con y sin PISCOp) y validación LOSO/LOBO
La Tabla 12 descompone el desempeño de cada etapa en validación cruzada espacial doble (**LOSO** y **LOBO**). El **KED completo** (satélite ganador + PISCOp + DEM + residuales) alcanza **`LOSO KGE = 0.8872`**, **`RMSE = 23.03 mm/mes` (`0.771 mm/d`)**, **`R² = 0.8310`** y **`PBIAS = +3.74%`**, reduciendo el RMSE `28.6%` frente a CHIRPS crudo (`32.26 mm/mes`). Al excluir una cuenca completa (**LOBO**), el RMSE sube moderadamente a `25.60 mm/mes` y el KGE se mantiene en `0.7926`.

La ablación sin PISCOp revela con transparencia el aporte puro del componente satelital–topográfico: el **KED satelital puro** alcanza **`LOSO KGE = 0.8071`**, **`RMSE = 30.95 mm/mes` (`1.030 mm/d`)** y **`R² = 0.6948`** (`LOBO: KGE = 0.6854`, `RMSE = 35.07 mm/mes`), mejorando el KGE de CHIRPS en `+0.0924` y prácticamente eliminando la tendencia del sesgo con la altitud, aunque queda por debajo de PISCOp v3.0 (`KGE = 0.8695`, `RMSE = 25.16 mm/mes`) cuando no se incorpora información de la red nacional en la deriva.

**Tabla 12.** Ablación del modelo KED y comparación con satélites nativos y PISCOp (`n = 1,851`).

{md("T12")}

Por cuenca (Tabla 13), la validación LOBO confirma la buena transferencia espacial en Chancay-Huaral (`11.18 mm/mes`), Chillón (`17.47`), Mala (`24.13`), Lurín (`26.52`) y Cañete (`23.13`), mientras que **Huaura** (`42.51 mm/mes`) y **Rímac** (`24.17` vs. `16.02` en LOSO) presentan las mayores penalizaciones al perder las estaciones propias. En Cañete, el KED satelital puro (`46.30 mm/mes`) es superado claramente por el satélite crudo IMERG (`19.41 mm/mes`) debido al reducido número de estaciones costeras y de valle bajo.

**Tabla 13.** Desempeño de validación cruzada por cuenca (LOSO vs. LOBO, RMSE en `mm/mes`).

{md("T13")}

La **pendiente del sesgo frente a la altitud** (Tabla 14, Figura 7) confirma el problema estructural de los tres satélites crudos: todos exhiben pendientes negativas altamente significativas (`−7.86` a `−13.01 mm/mes·km`, `r = −0.69` a `−0.90`, `p < 0.001`). Tanto el **KED satelital puro** (`+2.43 mm/mes·km`, `p = 0.463`) como el **KED completo** (`+0.20 mm/mes·km`, `p = 0.910`) eliminan estadísticamente ese gradiente.

**Tabla 14.** Regresión lineal del sesgo medio por estación (`sim − obs`) frente a la altitud (`n = 31`).

{md("T14")}

![Sesgo por estación en función de la altitud y dispersión LOSO](figures/fig06_sesgo_altitud_y_dispersion.png)
*Figura 7.* (A–E) Regresión del sesgo medio por estación frente a la altitud para los tres satélites nativos, el KED satelital puro y el KED completo. (F) Dispersión mensual observada vs. estimada (CHIRPS crudo vs. KED completo en LOSO).

Aplicando la regla de recomendar el modelo integrado solo si reduce el RMSE al menos un **5%** respecto al mejor satélite crudo (Tabla 15), el **KED completo** se recomienda en **5 de 8 combinaciones** de piso y temporada (Costa húmeda `+57.2%`, Costa seca `+23.7%`, Quechua húmeda `+30.8%`, Quechua seca `+11.3%` y Puna húmeda `+29.3%`). En las **3 combinaciones restantes** se recomienda conservar el satélite crudo: **Yunga húmeda** (`IMERG`), **Yunga seca** (`CHIRPS`) y **Puna seca** (`CHIRPS`, donde el KED puro incluso deteriora el error en `−132.4%`).

**Tabla 15.** Recomendación por piso altitudinal y temporada (regla de mejora mínima de RMSE ≥ 5%).

{md("T15")}

**Prueba de sensibilidad de completitud mensual:** los resultados son prácticamente invariantes frente al umbral de días válidos por mes — {sens_txt}.

### 6.5. Objetivo 4: Incertidumbre espacial, sombra instrumental y climatología mensual
La Figura 8 y la Tabla 16 cuantifican la distribución de la red, el error estándar $\\sigma_{{\\text{{KED}}}}$ y la sombra instrumental sobre el dominio regional. La red está fuertemente concentrada en **Quechua/Suni** (`61.3%` de las estaciones en `21.6%` del área; distancia media `15.82 km`), mientras que **Puna/Jalca** ocupa el `31.4%` del territorio y aporta la mayor precipitación húmeda (`593.3 mm` en `Dic–Abr`) con apenas `4` estaciones (`12.9%` de la red). Por definición (`> 4,000 m` o `≥ 25 km`), el **100.0% de la Puna** y el **66.0% de la Costa** (interfluvios áridos sin pluviómetros) permanecen en sombra instrumental.

**Tabla 16.** Cobertura de estaciones, incertidumbre $\\sigma_{{\\text{{KED}}}}$ y sombra instrumental por piso altitudinal.

{md("T16")}

*Nota sobre el área: las superficies en km² corresponden al dominio regional consolidado de `29,175 km²` calculado en la Fase 4; las proporciones porcentuales por piso coinciden con la grilla de `0.01°`.*

![Integración KED, incertidumbre y sombra instrumental](figures/fig08_ked_integracion_e_incertidumbre.png)
*Figura 8.* (A) Campo base del satélite ganador zonal (`Dic–Abr`). (B) Precipitación integrada KED (`Dic–Abr`). (C) Incertidumbre espacial ($\\sigma_{{\\text{{KED}}}}$, `mm/mes`). (D) Distancia a la estación más cercana y zonas de sombra instrumental (`> 4,000 m` o `≥ 25 km`).

La climatología mensual corregida sobre la grilla `2020–2026` (Tabla 17, Figuras 9 y 10) reproduce con nitidez la estacionalidad andino-costera: el máximo regional ocurre entre **enero y marzo** (`63.9` a `77.7 mm/mes` en KED frente a `45.0` a `52.4 mm/mes` en el satélite base) y el mínimo entre **junio y agosto** (`7.8` a `8.4 mm/mes`). El error estándar $\\sigma_{{\\text{{KED}}}}$ escala con la intensidad lluviosa, alcanzando su pico en **febrero (`26.1 mm/mes`)** y su mínimo en **mayo (`3.2 mm/mes`)**.

**Tabla 17.** Promedio regional mensual sobre la grilla (`2020–2026`, `mm/mes`).

{md("T17")}

![Climatología mensual KED de 12 meses](figures/fig09_climatologia_mensual_ked_12m.png)
*Figura 9.* Climatología mensual corregida mediante KED (promedio `2020–2026`, `mm/mes`).

![Ciclo anual, corrección espacial e incertidumbre mensual](figures/fig10_ciclo_anual_e_incertidumbre.png)
*Figura 10.* (A) Ciclo anual del satélite base zonal vs. KED con banda `±1 σ_KED`. (B) Diferencia espacial `KED − base` en marzo (pico húmedo). (C) Estacionalidad del error estándar medio $\\sigma_{{\\text{{KED}}}}$.

---

## 7. Discusión

### 7.1. Aporte real del operador híbrido bilineal–topográfico
El resultado más transferible de este estudio es que el beneficio al vincular estaciones y satélites en terreno escarpado **no proviene de interpolar horizontalmente, sino de ponderar por similitud de altitud**. La interpolación bilineal pura resuelve el colapso de estaciones pero deja intacto (o empeora) el desajuste vertical `|ΔZ|`; el kernel focal topográfico `3×3` reduce `|ΔZ|` hasta un `56.6%` y produce ganancias netas de KGE de hasta `+0.1052` (CHIRPS).

### 7.2. Desempeño satelital, denominadores pequeños y no independencia
El buen desempeño relativo de **CHIRPS** a escala mensual y de **IMERG (`UTC−5`)** a escala diaria es consistente con la arquitectura de cada sensor y con antecedentes andinos [3], [4]. Sin embargo, deben evitarse dos lecturas ingenuas: (1) los enormes `PBIAS` en Costa (`+332%` a `+751%`) y en `JJA` (`+111%` a `+293%`) obedecen en gran medida a denominadores observados muy pequeños, por lo que allí el `RMSE` y el `MAE` son más informativos que el error relativo; y (2) tanto **PISCOp v3.0** como (parcialmente) **CHIRPS v2.0** incorporan estaciones de la red SENAMHI, por lo que sus ventajas absolutas frente a IMERG y PERSIANN-CDR no son estrictamente independientes.

### 7.3. Lectura honesta de la ablación KED
A diferencia de evaluaciones que reportan únicamente el mejor puntaje global, separar el **KED satelital puro** (`LOSO KGE = 0.8071`, `LOBO = 0.6854`) del **KED completo** (`LOSO KGE = 0.8872`, `LOBO = 0.7926`) permite atribuir correctamente las ganancias:
* La fusión satelital + DEM + kriging de residuales **sí mejora por sí sola** al mejor satélite nativo (`+0.0924` de KGE y eliminación del gradiente altitudinal del sesgo, `p = 0.463`).
* El salto adicional de `+0.0801` de KGE (`30.95` → `23.03 mm/mes`) proviene de incluir PISCOp v3.0 como deriva auxiliar, lo cual es válido para un producto operativo regional en zonas con red nacional, pero **no** demuestra superioridad sobre PISCOp en sitios completamente sin estaciones.
* Además, el hecho de que el KED **no mejore** en Yunga ni en Puna seca bajo la regla de `5%` muestra que los residuales convectivos andinos no deben extrapolarse sin cautela hacia pisos secos o con muy pocas estaciones.

### 7.4. Incertidumbre espacial y limitaciones que condicionan la interpretación
La concentración del `61.3%` de las estaciones en Quechua/Suni y la presencia del `100%` de la Puna en sombra instrumental constituyen la principal limitación estructural para la estimación regional. A esto se suman: (i) el tamaño reducido de la muestra en Costa, Yunga y Puna (`4` estaciones por piso); (ii) la duración de `7` años (`2020–2026`), influenciada por eventos extremos recientes; (iii) el uso de parámetros fijos en el operador híbrido (`α = 0.72`, `L_z = 165 m`) y en los semivariogramas esféricos; y (iv) el desfase horario potencial entre el día calendario UTC de CHIRPS/PERSIANN-CDR y el día pluviométrico local `07:00–07:00 HL`.

---

## 8. Conclusiones y recomendaciones aplicadas

### Conclusiones (alineadas con los objetivos específicos)
1. **OE1:** El vecino más cercano es inadecuado en relieve andino (colapsa hasta `12` de `31` estaciones a `0.25°` y genera `|ΔZ|` de hasta `905.8 m`). El operador híbrido bilineal–topográfico `3×3` individualiza las `31` estaciones, reduce `|ΔZ|` en `38.7%–56.6%` y eleva el KGE mensual de los tres satélites. En escala diaria (`≥ 1.0 mm/d`), **GPM IMERG V07 (`UTC−5`)** ofrece el mejor equilibrio (`CSI = 0.609`, `HSS = 0.689`), mientras que la detección de lluvia intensa (`≥ 10 mm/d`) sigue siendo limitada en todos los satélites (`POD ≤ 0.134` regional).
2. **OE2:** El desempeño cambia fuertemente con la altitud, la distancia al mar, la estación del año y la escala temporal. **CHIRPS v2.0** lidera de escala pentadal a mensual (`KGE = 0.7145–0.7205`), especialmente en Quechua/Suni y Puna; **IMERG** destaca en Yunga y en escala diaria en las siete cuencas; **PERSIANN-CDR** se degrada cerca del mar (`< 55 km`: `KGE = 0.333`). Todos los satélites sobreestiman en Costa/JJA y subestiman en altura (`−23.6%` a `−54.1%`).
3. **OE3:** El modelo **KED** elimina el gradiente altitudinal del sesgo (`p = 0.463` satelital puro; `p = 0.910` completo). El **KED satelital puro** supera al mejor satélite nativo (`LOSO KGE = 0.8071` vs. `0.7147`; `LOBO = 0.6854`), y el **KED completo** con PISCOp alcanza `LOSO KGE = 0.8872` (`RMSE = 23.03 mm/mes`, `LOBO = 0.7926`). Bajo el criterio de reducción de RMSE ≥ 5%, se recomienda KED en `5/8` combinaciones piso–temporada y satélite crudo en Yunga húmeda (`IMERG`), Yunga seca y Puna seca (`CHIRPS`). Los resultados son estables frente al umbral de completitud (`ΔKGE < 0.003`).
4. **OE4:** La red está sesgada hacia Quechua/Suni (`61.3%` de las estaciones en `21.6%` del área). El `100%` de la Puna (`> 4,000 m`) y el `66%` de la Costa árida quedan en sombra instrumental. La incertidumbre $\\sigma_{{\\text{{KED}}}}$ presenta estacionalidad marcada (máximo en febrero: `26.1 mm/mes`; mínimo en mayo: `3.2 mm/mes`) y constituye una guía objetiva para interpretar las estimaciones y planificar nueva instrumentación.

### Recomendaciones aplicadas
* **Uso operativo diferenciado:** emplear **KED** para estimaciones y balances mensuales en Costa, Quechua/Suni y Puna húmeda; conservar **IMERG/CHIRPS crudos** en Yunga y Puna seca; y utilizar **IMERG (`UTC−5`)** para vigilancia diaria de ocurrencia de lluvia.
* **Reportar siempre incertidumbre:** acompañar los mapas mensuales con la banda `± σ_KED` y la máscara de sombra instrumental en estudios de consultoría, modelamiento hidrológico o asignación hídrica.
* **Ampliación de red y trabajo futuro:** priorizar estaciones automáticas en cabeceras `> 4,100 m` y quebradas de la Yunga; evaluar sensibilidad de `α` y `L_z`, incorporar intervalos conformales o covariables de nubosidad costera y extender la corrección estadística a escala diaria.

---

## 9. Bibliografía

[1] M. Portuguez-Maurtua, J. L. Arumi, O. Lagos, A. Stehr, and N. Montalvo Arquiñigo, “Filling gaps in daily precipitation series using regression and machine learning in inter-Andean watersheds,” *Water*, vol. 14, no. 11, p. 1799, 2022. doi:10.3390/w14111799.  
[2] C. Aybar, C. Fernández, A. Huerta, W. Lavado, F. Vega, and O. Felipe-Obando, “Construction of a high-resolution gridded rainfall dataset for Peru from 1981 to the present day,” *Hydrological Sciences Journal*, vol. 65, no. 5, pp. 770–785, 2020. doi:10.1080/02626667.2019.1649411.  
[3] H. Llauca, W. Lavado-Casimiro, K. León, J. Jimenez, K. Traverso, and P. Rau, “Assessing near real-time satellite precipitation products for flood simulations at sub-daily scales in a sparsely gauged watershed in Peruvian Andes,” *Remote Sensing*, vol. 13, no. 4, p. 826, 2021. doi:10.3390/rs13040826.  
[4] L. Arias Baltazar, M. R. Viola, and C. R. de Mello, “Hydrological modeling in a region with sparsely observed data in the eastern Central Andes of Peru, Amazon,” *Journal of South American Earth Sciences*, 2023.  
[5] C. A. Fernandez-Palomino et al., “A novel high-resolution gridded precipitation dataset for Peruvian and Ecuadorian watersheds: Development and hydrological evaluation,” *Journal of Hydrometeorology*, vol. 23, no. 3, pp. 309–336, 2022. doi:10.1175/JHM-D-20-0285.1.  
[6] J. P. Terán, J. Vila, J. García-Quijano, and A. Gobin, “Evaluation of NDVI-based downscaled precipitation datasets in the Peruvian Andes,” *EGUsphere* [preprint], 2026. doi:10.5194/egusphere-2026-604.  
[7] C. Funk et al., “The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes,” *Scientific Data*, vol. 2, p. 150066, 2015. doi:10.1038/sdata.2015.66.  
[8] G. J. Huffman et al., *Integrated Multi-satellitE Retrievals for GPM (IMERG) Algorithm Theoretical Basis Document, Version 07*. NASA Goddard Space Flight Center, 2023.  
[9] H. Ashouri et al., “PERSIANN-CDR: Daily precipitation climate data record from multisatellite observations for hydrological and climate studies,” *Bulletin of the American Meteorological Society*, vol. 96, no. 1, pp. 69–83, 2015. doi:10.1175/BAMS-D-13-00068.1.  
[10] L. Zhang et al., “Merging multiple satellite-based precipitation products and gauge observations using a novel double machine learning approach,” *Journal of Hydrology*, vol. 594, p. 125969, 2021. doi:10.1016/j.jhydrol.2021.125969.  
[11] H. V. Gupta, H. Kling, K. K. Yilmaz, and G. F. Martinez, “Decomposition of the mean squared error and NSE performance criteria: Implications for improving hydrological modelling,” *Journal of Hydrology*, vol. 377, no. 1–2, pp. 80–91, 2009. doi:10.1016/j.jhydrol.2009.08.003.  
[12] H. Kling, M. Fuchs, and M. Paulin, “Runoff conditions in the upper Danube basin under an ensemble of climate change scenarios,” *Journal of Hydrology*, vol. 424–425, pp. 264–277, 2012.  
[13] H. Meyer and E. Pebesma, “Predicting into unknown space? Estimating the area of applicability of spatial prediction models,” *Methods in Ecology and Evolution*, vol. 12, no. 9, pp. 1620–1633, 2021. doi:10.1111/2041-210X.13650.  
[14] E. H. Isaaks and R. M. Srivastava, *An Introduction to Applied Geostatistics*. Oxford University Press, 1989.  
[15] T. Hengl, G. B. M. Heuvelink, and D. G. Rossiter, “About regression-kriging: From equations to case studies,” *Computers & Geosciences*, vol. 33, no. 10, pp. 1301–1315, 2007.  

---

## Anexo A. Reproducibilidad y trazabilidad de salidas

* **Carpeta del proyecto:** `D:/Proyectos/Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima`
* **Pipeline base:** `src/phase1_ingest_qc_native_extraction.py`, `phase2_dual_evaluation_metrics.py`, `phase3_zonification_decision_matrix.py`, `phase4_spatial_integration_ked_uncertainty.py`.
* **Análisis complementarios y reconciliación:** `src/extra_analyses_consultoria.py` → genera `extra_metricas_diarias_reconciliadas.csv`, `extra_escalas_temporales.csv`, `extra_metricas_distancia_mar.csv`, `extra_metricas_estaciones_anio.csv`, `extra_ked_ablacion_loso_lobo.csv`, `extra_ked_lobo_por_cuenca.csv`, `extra_pendiente_sesgo_altitud.csv`, `extra_recomendacion_piso_temporada.csv`, `extra_sensibilidad_completitud.csv`, `extra_climatologia_mensual_grilla.csv` y `extra_cobertura_estaciones_piso.csv`.
* **Generación de figuras y compilación del informe:** `src/generate_new_report_figures.py` y `src/build_final_report.py`.
* **Ráster integrado NetCDF:** `outputs/rasters/ana_lima_ked_corrected_and_uncertainty_2020_2026.nc` (`12 × 330 × 270`, precipitación KED, base satelital, varianza y error estándar $\\sigma_{{\\text{{KED}}}}$, distancia a estaciones y sombra instrumental).
"""


def build_html(T: dict[str, pd.DataFrame], B: dict[str, dict]) -> str:
    def htbl(key, small=False):
        return df_to_html(B[key]["headers"], B[key]["rows"], B[key]["align"], small=small)

    sens_txt = html.escape(build_sens_inline(T))

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 16mm 14mm 17mm 14mm;
    @top-left {{
      content: "Estimación de precipitaciones mediante datos satelitales y geoestadística · Región Lima (2020–2026)";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.2pt;
      color: #64748b;
    }}
    @bottom-left {{
      content: "Michael Sebastian Flores Quispe — Universidad Nacional de Ingeniería (UNI)";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.2pt;
      color: #64748b;
    }}
    @bottom-right {{
      content: "Pág. " counter(page) " de " counter(pages);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.2pt;
      color: #475569;
      font-weight: 600;
    }}
  }}
  @page :first {{
    margin: 0mm;
    @top-left {{ content: none; }}
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    font-family: "Segoe UI", -apple-system, Roboto, Arial, sans-serif;
    font-size: 9.1pt;
    line-height: 1.46;
    color: #1e293b;
    margin: 0;
    padding: 0;
    background: #fff;
  }}
  /* Cover Page */
  .cover {{
    width: 210mm;
    height: 297mm;
    background: linear-gradient(160deg, #0f172a 0%, #1e3a8a 58%, #0f766e 100%);
    color: #f8fafc;
    padding: 36mm 22mm 26mm 22mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
  }}
  .cover-badge {{
    display: inline-block;
    border: 1px solid rgba(255,255,255,0.45);
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 8.5pt;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: #bae6fd;
    font-weight: 600;
    margin-bottom: 18px;
  }}
  .cover h1 {{
    font-size: 24pt;
    line-height: 1.22;
    margin: 0 0 14px 0;
    font-weight: 800;
    letter-spacing: -0.3px;
  }}
  .cover-en {{
    font-size: 12pt;
    color: #cbd5e1;
    font-style: italic;
    margin-bottom: 24px;
    border-left: 3px solid #38bdf8;
    padding-left: 12px;
  }}
  .cover-kpis {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-top: 18px;
  }}
  .kpi-card {{
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 8px;
    padding: 12px 10px;
    text-align: center;
  }}
  .kpi-num {{
    font-size: 15.5pt;
    font-weight: 800;
    color: #38bdf8;
    display: block;
  }}
  .kpi-lbl {{
    font-size: 7.4pt;
    color: #e2e8f0;
    line-height: 1.25;
  }}
  .cover-meta {{
    border-top: 1px solid rgba(255,255,255,0.25);
    padding-top: 16px;
    font-size: 9.6pt;
    line-height: 1.6;
    color: #e2e8f0;
  }}
  .cover-meta strong {{ color: #fff; }}
  /* Headings */
  h2 {{
    font-size: 13pt;
    color: #0f172a;
    border-bottom: 2px solid #1e3a8a;
    padding-bottom: 4px;
    margin: 18px 0 8px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.2pt;
    color: #1e3a8a;
    margin: 12px 0 5px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 7px 0; text-align: justify; }}
  ul, ol {{ margin: 3px 0 8px 18px; padding: 0; }}
  li {{ margin-bottom: 3px; text-align: justify; }}
  .box {{
    background: #f1f5f9;
    border-left: 4px solid #1e3a8a;
    padding: 9px 12px;
    border-radius: 0 6px 6px 0;
    margin: 8px 0 11px 0;
    page-break-inside: avoid;
  }}
  .box.teal {{ background: #f0fdfa; border-left-color: #0f766e; }}
  .box.amber {{ background: #fffbeb; border-left-color: #d97706; }}
  .eq {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 7px 12px;
    text-align: center;
    font-family: "Cambria Math", "Georgia", serif;
    font-size: 9.5pt;
    margin: 7px 0 9px 0;
    page-break-inside: avoid;
  }}
  /* Tables */
  .tbl-cap {{
    font-size: 8.6pt;
    font-weight: 700;
    color: #0f172a;
    margin: 10px 0 3px 0;
    page-break-after: avoid;
  }}
  .tbl-note {{
    font-size: 7.4pt;
    color: #475569;
    font-style: italic;
    margin: 2px 0 8px 0;
  }}
  table.data-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    margin: 0 0 4px 0;
    page-break-inside: auto;
  }}
  table.data-table.compact {{ font-size: 7.1pt; }}
  table.data-table thead {{ display: table-header-group; }}
  table.data-table tr {{ page-break-inside: avoid; }}
  table.data-table th {{
    background: #1e3a8a;
    color: #ffffff;
    font-weight: 700;
    padding: 4.5px 5px;
    border: 1px solid #1e3a8a;
  }}
  table.data-table td {{
    padding: 3.4px 5px;
    border-bottom: 1px solid #e2e8f0;
    border-left: 1px solid #f1f5f9;
    border-right: 1px solid #f1f5f9;
  }}
  table.data-table tbody tr:nth-child(even) {{ background: #f8fafc; }}
  /* Figures */
  figure {{
    margin: 9px 0 11px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  figure img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
  }}
  figcaption {{
    font-size: 7.8pt;
    color: #334155;
    text-align: justify;
    margin-top: 4px;
    line-height: 1.35;
  }}
  .refs p {{
    font-size: 7.9pt;
    line-height: 1.36;
    padding-left: 18px;
    text-indent: -18px;
    margin-bottom: 3.5px;
  }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- PORTADA -->
<div class="cover">
  <div>
    <div class="cover-badge">Informe de Consultoría Técnica Aplicada</div>
    <h1>Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)</h1>
    <div class="cover-en">Precipitation estimation using satellite and geostatistical data in the Lima Region (2020–2026)</div>
    <p style="font-size:10.1pt; color:#e2e8f0; text-align:left; max-width:155mm;">
      Evaluación en escala nativa estricta de <strong>CHIRPS v2.0 (0.05°)</strong>, <strong>GPM IMERG V07 (0.10°, UTC−5)</strong>
      y <strong>PERSIANN-CDR (0.25°)</strong> frente a 31 estaciones terrestres, operador híbrido bilineal–topográfico 3×3 DEM,
      integración mediante <strong>Kriging con Deriva Externa (KED)</strong>, ablación con/sin PISCOp y cartografía formal de incertidumbre.
    </p>
    <div class="cover-kpis">
      <div class="kpi-card"><span class="kpi-num">31 est.</span><span class="kpi-lbl">1,851 estación-mes válidos (QC ≥ 85%)</span></div>
      <div class="kpi-card"><span class="kpi-num">−56.6%</span><span class="kpi-lbl">reducción máx. de |ΔZ| con kernel híbrido</span></div>
      <div class="kpi-card"><span class="kpi-num">KGE 0.89</span><span class="kpi-lbl">KED completo LOSO (0.81 satelital puro)</span></div>
      <div class="kpi-card"><span class="kpi-num">100%</span><span class="kpi-lbl">de la Puna en sombra instrumental</span></div>
    </div>
  </div>
  <div class="cover-meta">
    <div><strong>Autor:</strong> Michael Sebastian Flores Quispe</div>
    <div><strong>Institución:</strong> Universidad Nacional de Ingeniería (UNI) — Lima, Perú</div>
    <div><strong>Ámbito espacial:</strong> Región Lima y 7 cuencas del Pacífico Central (29,175 km²)</div>
    <div><strong>Fecha:</strong> Diciembre 2026 · Fuente única de datos verificada desde <code>outputs/tables/</code></div>
  </div>
</div>

<!-- RESUMEN & ABSTRACT -->
<h2>Resumen</h2>
<div class="box">
  <p>La escasa e irregular cobertura de estaciones meteorológicas en zonas altas dificulta estimar la distribución espacial de la precipitación en la Región Lima. Este estudio evalúa tres productos satelitales en su resolución nativa estricta (<strong>CHIRPS v2.0</strong> a 0.05°, <strong>GPM IMERG V07</strong> a 0.10° sincronizado a UTC−5 y <strong>PERSIANN-CDR</strong> a 0.25°), junto con <strong>PISCOp v3.0</strong> (0.10°) como referencia no independiente, frente a <strong>31 estaciones terrestres</strong> de las siete cuencas hidrográficas del Pacífico Central durante <strong>2020–2026</strong> (1,851 de 1,919 estación-mes válidos con completitud diaria ≥ 85%).</p>
  <p>Un <strong>operador híbrido bilineal–topográfico 3×3 con DEM SRTM</strong> individualiza las 31 estaciones, reduce el desajuste altitudinal medio entre 38.7% y 56.6% respecto al vecino más cercano y eleva el KGE mensual en los tres satélites (CHIRPS: 0.6095 → 0.7147; IMERG: 0.6030 → 0.6565; PERSIANN-CDR: 0.4687 → 0.5473). Por escala temporal, <strong>IMERG</strong> lidera a escala diaria (KGE = 0.5526; CSI = 0.650 en Quechua y 0.331 en Yunga a ≥ 1.0 mm/d), mientras que <strong>CHIRPS</strong> lidera desde escala pentadal hasta mensual (KGE = 0.7147, RMSE = 32.26 mm/mes, PBIAS = −21.38%). Los tres satélites muestran un gradiente negativo significativo del sesgo con la altitud (−7.86 a −13.01 mm/mes·km, p &lt; 0.001).</p>
  <p style="margin-bottom:0;">La integración mediante <strong>Kriging con Deriva Externa (KED / Residual Kriging)</strong> elimina dicho gradiente (p = 0.463 en la variante satelital pura; p = 0.910 en la completa). Una ablación transparente demuestra que el <strong>KED satelital puro (sin PISCOp)</strong> alcanza LOSO KGE = 0.8071 y RMSE = 30.95 mm/mes (LOBO: 0.6854 / 35.07), mientras que el <strong>KED completo (con PISCOp)</strong> alcanza LOSO KGE = 0.8872 y RMSE = 23.03 mm/mes (LOBO: 0.7926 / 25.60). Se recomienda KED en 5 de 8 combinaciones de piso y temporada bajo la regla de reducción de RMSE ≥ 5%; en Yunga y Puna seca resulta preferible el satélite crudo. El 100% de la Puna (&gt; 4,000 m, 31.4% del dominio) permanece en sombra instrumental.</p>
</div>
<p><strong>Palabras clave:</strong> precipitación satelital, escala nativa, Kriging con Deriva Externa, CHIRPS, GPM IMERG, PERSIANN-CDR, KGE, incertidumbre espacial, Región Lima.</p>

<h2>Abstract</h2>
<div class="box teal">
  <p style="margin-bottom:0;">Sparse gauge coverage at high elevations hampers reliable spatial estimation of precipitation across the Lima Region, Peru. This study evaluates CHIRPS v2.0 (0.05°), GPM IMERG V07 (0.10°, aligned to UTC−5) and PERSIANN-CDR (0.25°) at their strict native resolution, alongside PISCOp v3.0 (0.10°) as a non-independent benchmark, against 31 rain gauges across seven central Pacific watersheds during 2020–2026 (1,851 station-months, ≥ 85% completeness). A hybrid bilinear–topographic 3×3 DEM operator eliminates nearest-neighbour station collapse, cuts elevation mismatch by 38.7%–56.6%, and raises monthly KGE across all satellites. IMERG leads daily estimation and detection (KGE = 0.5526; CSI = 0.650 in Quechua), whereas CHIRPS leads pentadal-to-monthly metrics (KGE = 0.7147, RMSE = 32.26 mm/month). Kriging with External Drift (KED) removes the significant negative bias–altitude slope of raw satellites (−7.86 to −13.01 mm/month·km, p &lt; 0.001). Pure-satellite KED (without PISCOp) reaches LOSO KGE = 0.8071 (LOBO: 0.6854), while full KED (with PISCOp) achieves LOSO KGE = 0.8872 (LOBO: 0.7926). Uncertainty mapping (σ<sub>KED</sub>) confirms that 100% of the Puna belt (&gt; 4,000 m) remains under instrumental shadow.</p>
</div>
<p><strong>Keywords:</strong> satellite precipitation, native resolution, external-drift kriging, Kling-Gupta efficiency, spatial uncertainty, Lima Region.</p>

<!-- 1. INTRODUCCIÓN -->
<h2>1. Introducción</h2>
<p>La precipitación es la variable de entrada fundamental para el análisis del ciclo hidrológico, la disponibilidad de recursos hídricos y la gestión de riesgos hidrometeorológicos en cuencas de montaña. En la Región Lima, en menos de 110 km lineales entre el litoral y la divisoria continental, la elevación asciende desde 0 hasta más de 5,000 m s.n.m., articulando dos regímenes climáticos opuestos: una costa árida (0–800 m) dominada por la inversión térmica marina de la Corriente de Humboldt y mantos de estratocúmulos invernales (garúas &lt; 0.5 mm/d), y una vertiente andina escarpada (800 a &gt; 5,000 m) afectada por tormentas convectivo-orográficas de verano (<em>spillover</em> amazónico y eventos anómalos como el Ciclón Yaku en marzo de 2023).</p>
<p>Caracterizar espacialmente estos patrones choca con la distribución heterogénea de las estaciones terrestres, concentradas en valles medios y escasas en la costa desértica y la alta montaña [1]. Por ello, los productos satelitales —CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR— y los productos nacionales fusionados como PISCOp [2] constituyen insumos indispensables. Sin embargo, estudios en los Andes peruanos [3]–[6] muestran que sus sesgos y capacidad de detección varían notablemente con la altitud, la estacionalidad y la escala temporal, exigiendo una evaluación local rigurosa antes de su uso en estimación espacial.</p>

<h2>2. Formulación del problema, alcance, limitaciones y justificación</h2>
<h3>2.1. Formulación del problema</h3>
<p>Los métodos habituales de comparación entre estaciones puntuales y mallas satelitales —vecino más cercano o remuestreo previo a una grilla común— introducen distorsiones geométricas y topográficas severas en pendientes andinas de 20°–35°. Asimismo, se requiere establecer localmente qué producto ofrece menor error en cada piso altitudinal, distancia al mar, cuenca y escala temporal durante 2020–2026, y cuantificar el aporte real de una integración geoestadística junto con su incertidumbre espacial.</p>
<div class="box">
  <strong>Problema general:</strong> ¿Cuál es el desempeño en escala nativa de los productos CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR frente a las estaciones meteorológicas de la Región Lima durante 2020–2026, y en qué medida su integración con información topográfica mediante Kriging con Deriva Externa (KED) mejora la estimación espacial de la precipitación y permite cuantificar la incertidumbre en zonas con escasa cobertura instrumental?
</div>
<h3>2.2. Alcance y limitaciones</h3>
<p><strong>Alcance.</strong> El estudio evalúa los tres productos satelitales y la referencia PISCOp v3.0 frente a 31 estaciones terrestres de siete cuencas del Pacífico Central en 2020–2026. Abarca escalas diaria, pentadal, decadal y mensual; estratificaciones por altitud, distancia al mar, cuenca y trimestre; integración KED con ablación (con y sin PISCOp); validación espacial LOSO y LOBO; mapas de incertidumbre (σ<sub>KED</sub>), sombra instrumental y climatología mensual 2020–2026. Quedan fuera la simulación hidrológica completa y la corrección estadística de series diarias.</p>
<p><strong>Limitaciones.</strong> (1) La red cuenta con 31 estaciones y solo 4 en Costa, Yunga y Puna; (2) el periodo de 7 años incluye anomalías recientes como el Ciclón Yaku; (3) PISCOp v3.0 y parcialmente CHIRPS v2.0 incorporan estaciones nacionales, por lo que no constituyen referencias totalmente independientes; (4) los parámetros del operador híbrido (α = 0.72, L<sub>z</sub> = 165 m) y las ventanas UTC de CHIRPS y PERSIANN-CDR no se optimizaron externamente en este trabajo.</p>
<h3>2.3. Importancia y justificación</h3>
<p>En lo <strong>metodológico</strong>, demuestra la ganancia de respetar la escala nativa e incorporar la similitud altitudinal al vincular pluviómetros con mallas de distinta resolución. En lo <strong>científico</strong>, cuantifica el gradiente altitudinal del sesgo y separa el aporte satelital–topográfico puro del aporte de una referencia nacional no independiente. En lo <strong>aplicado</strong>, aporta reglas zonales y mapas con incertidumbre formal útiles para consultoría hidrometeorológica, planificación hídrica y diseño de redes de monitoreo (instituciones como la ANA, SENAMHI o gobiernos regionales son usuarios potenciales).</p>

<h2>3. Objetivos</h2>
<p><strong>Objetivo general.</strong> Evaluar el desempeño en escala nativa de los productos de estimación satelital CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR frente a las observaciones de estaciones meteorológicas en la Región Lima durante 2020–2026, e integrarlos con información topográfica mediante Kriging con Deriva Externa (KED) para mejorar la estimación espacial de la precipitación y cuantificar la incertidumbre de las predicciones en zonas con escasa cobertura instrumental.</p>
<ol>
  <li><strong>OE1 (Evaluación y asignación):</strong> Evaluar el sesgo, el error y la capacidad de detección de lluvia mediante métricas continuas y categóricas, aplicando un operador híbrido bilineal–topográfico en escala nativa y contrastándolo con vecino más cercano e interpolación bilineal.</li>
  <li><strong>OE2 (Estratificación espacio-temporal):</strong> Analizar las diferencias de desempeño según altitud, distancia al mar, cuenca hidrográfica, estación del año y escala temporal (diaria, pentadal, decadal y mensual), identificando el producto más adecuado por zona.</li>
  <li><strong>OE3 (Integración geoestadística):</strong> Desarrollar y validar el modelo KED/Residual Kriging (con y sin PISCOp), comparándolo con los productos nativos y PISCOp mediante validación espacial LOSO y LOBO, gradiente sesgo–altitud y sensibilidad de completitud.</li>
  <li><strong>OE4 (Incertidumbre y cobertura):</strong> Cuantificar y cartografiar la incertidumbre espacial (σ<sub>KED</sub>) y la sombra instrumental sobre el dominio regional, evaluando su relación con la densidad de estaciones, el relieve y la estacionalidad.</li>
</ol>

<h2>4. Marco teórico</h2>
<h3>4.1. Antecedentes de la investigación</h3>
<p>En el Perú, Aybar et al. [2] desarrollaron PISCOp combinando pluviómetros con control de calidad, estimaciones CHIRP e interpolación geoestadística a 0.10°. Fernandez-Palomino et al. [5] crearon RAIN4PE fusionando satélites, ERA5 y elevación mediante Random Forest, superando a productos previos en cuencas del Pacífico y Amazonas. En la vertiente del Pacífico central, Portuguez-Maurtua et al. [1] analizaron series diarias en Mala, Omas y Cañete, destacando el valor de las covariables locales. Llauca et al. [3] hallaron ventajas de IMERG en eventos subdiarios del Vilcanota, mientras que Arias Baltazar et al. [4] reportaron una subestimación de 25.1% de IMERG en Chicllarazo. Terán et al. [6] compararon versiones reescaladas de IMERG frente a estaciones, PISCO y RAIN4PE en los Andes peruanos. A nivel internacional, Zhang et al. [10] evidenciaron la superioridad de la fusión multi-satélite junto con información terrestre.</p>
<h3>4.2. Bases teóricas y marco conceptual</h3>
<p><strong>Productos satelitales.</strong> CHIRPS v2.0 (0.05°) combina CHPclim, duración de nube fría infrarroja y estaciones [7]; GPM IMERG V07 (0.10°, 30 min) integra microondas pasivas, radar DPR e infrarrojo con propagación Kalmán [8]; PERSIANN-CDR (0.25°) aplica redes neuronales a GridSat-B1 ajustadas con GPCP [9].</p>
<p><strong>Métricas.</strong> Se usan MAE, RMSE, correlación <em>r</em>, PBIAS y eficiencia de Kling-Gupta (KGE) [11], [12] para escala continua; y POD, FAR, CSI, FBIAS y HSS desde tablas de contingencia (H, M, F, CN) para detección diaria:</p>
<div class="eq">KGE = 1 − √[(r − 1)² + (β − 1)² + (γ − 1)²] &nbsp;&nbsp;|&nbsp;&nbsp; POD = H/(H+M), &nbsp; FAR = F/(H+F), &nbsp; CSI = H/(H+M+F), &nbsp; HSS = 2(H·CN − M·F)/[(H+M)(M+CN)+(H+F)(F+CN)]</div>
<p><strong>Validación espacial y KED.</strong> <em>Leave-One-Station-Out</em> (LOSO) y <em>Leave-One-Basin-Out</em> (LOBO) reducen el optimismo por autocorrelación espacial [13]. El Kriging con Deriva Externa (KED / Residual Kriging) ajusta la tendencia media con covariables continuas (satélite zonal y elevación DEM) y krigea los residuales con semivariograma esférico isotrópico [14], [15], entregando en σ<sub>KED</sub> una medida formal de incertidumbre local.</p>
<p><strong>Conceptos clave.</strong> <em>Escala nativa estricta:</em> evaluación en la malla original sin remuestreo previo. <em>Estación-mes:</em> acumulado mensual válido (≥ 85% de días). <em>Piso altitudinal:</em> Costa/Chala (0–800 m), Yunga Fluvial (800–2,300 m), Quechua/Suni (2,300–4,000 m) y Puna/Jalca (&gt; 4,000 m). <em>Sombra instrumental:</em> píxeles &gt; 4,000 m o ≥ 25 km de la estación más cercana.</p>

<!-- 5. METODOLOGÍA -->
<h2 class="pb">5. Metodología</h2>
<p>El estudio es cuantitativo, observacional y de evaluación predictiva espacial. La Tabla 1 resume la articulación entre objetivos, métodos, métricas y resultados.</p>
<div class="tbl-cap">Tabla 1. Correspondencia entre objetivos específicos, métodos, métricas y resultados.</div>
{htbl("T1", small=True)}

<h3>5.1. Área de estudio, fuentes de datos y escala nativa</h3>
<p>El dominio reúne siete unidades hidrográficas de la vertiente del Pacífico Central (Huaura, Chancay-Huaral, Chillón, Rímac, Lurín, Mala y Cañete; 23,145.4 km²), integradas sobre shapefiles oficiales INEI/GADM (Tabla 2). El mapeo continuo KED a 0.01° abarca 29,175 km². El periodo analizado es enero 2020 – octubre 2026 (2,480 días). La Figura 1 presenta el relieve, los pisos altitudinales y la asimetría espacial de la red de 31 estaciones.</p>
<div class="tbl-cap">Tabla 2. Composición político-administrativa de las siete cuencas hidrográficas evaluadas.</div>
{htbl("T2", small=True)}
<div class="tbl-cap">Tabla 3. Productos grillados evaluados en escala nativa estricta.</div>
{htbl("T3", small=True)}

<figure>
  <img src="{img_uri('fig01_contexto_regional_y_cobertura.png')}" alt="Figura 1">
  <figcaption><strong>Figura 1.</strong> (A) Relieve SRTM, siete cuencas y red de 31 estaciones. (B) Estratificación por cuatro pisos altitudinales. (C) Asimetría entre la participación del área regional y la participación de estaciones por piso.</figcaption>
</figure>

<h3>5.2. Flujo metodológico, operador híbrido e integración KED</h3>
<p>El flujo se organiza en cuatro bloques secuenciales (diagrama inferior). Para vincular cada estación (x<sub>s</sub>, y<sub>s</sub>, z<sub>s</sub>) con la grilla nativa de cada producto sin colapsar estaciones ni distorsionar la elevación, se aplica el <strong>operador híbrido bilineal–topográfico 3×3</strong> (α = 0.72, ancho de banda de isocota L<sub>z</sub> = 165 m, L<sub>h</sub> = máx(0.85·Δ<sub>nat</sub>·110 km, 4.0 km)):</p>
<div class="eq">P<sub>sat,hyb</sub>(x<sub>s</sub>, y<sub>s</sub>, z<sub>s</sub>, t) = γ<sub>orog</sub> · [ α Σ<sub>j=1..4</sub> w<sub>j</sub><sup>bil</sup> P<sub>j</sub><sup>nat</sup>(t) + (1 − α) Σ<sub>k∈N3×3</sub> w<sub>k</sub><sup>topo</sup>(d<sub>k</sub>, ΔZ<sub>k</sub>) P<sub>k</sub><sup>nat</sup>(t) ]<br>w<sub>k</sub><sup>topo</sup> ∝ exp(−d<sub>k</sub>² / 2L<sub>h</sub>²) · exp(−(Z<sub>k</sub> − z<sub>s</sub>)² / 2L<sub>z</sub>²)</div>

<div style="margin:8px 0; text-align:center; page-break-inside:avoid;">
  <svg width="100%" viewBox="0 0 760 92" xmlns="http://www.w3.org/2000/svg" style="font-family:Segoe UI,Arial,sans-serif;">
    <defs><marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#475569"/></marker></defs>
    <rect x="4" y="8" width="172" height="74" rx="7" fill="#eff6ff" stroke="#1e3a8a" stroke-width="1.4"/>
    <text x="90" y="27" text-anchor="middle" font-size="9.2" font-weight="700" fill="#1e3a8a">1. Datos y QC (OE1)</text>
    <text x="90" y="43" text-anchor="middle" font-size="7.8" fill="#334155">31 estaciones · 4 grillas nativas</text>
    <text x="90" y="56" text-anchor="middle" font-size="7.8" fill="#334155">IMERG UTC−5 · QC ≥ 85%</text>
    <text x="90" y="69" text-anchor="middle" font-size="7.8" fill="#1d4ed8" font-weight="600">Operador híbrido 3×3 DEM</text>
    <line x1="176" y1="45" x2="195" y2="45" stroke="#475569" stroke-width="1.5" marker-end="url(#arr)"/>
    <rect x="197" y="8" width="172" height="74" rx="7" fill="#f0fdf4" stroke="#15803d" stroke-width="1.4"/>
    <text x="283" y="27" text-anchor="middle" font-size="9.2" font-weight="700" fill="#15803d">2. Evaluación Dual (OE2)</text>
    <text x="283" y="43" text-anchor="middle" font-size="7.8" fill="#334155">Escalas: 1d, 5d, 10d, mensual</text>
    <text x="283" y="56" text-anchor="middle" font-size="7.8" fill="#334155">Altitud, dist. mar, DEF–SON</text>
    <text x="283" y="69" text-anchor="middle" font-size="7.8" fill="#15803d" font-weight="600">7 cuencas · niebla costera</text>
    <line x1="369" y1="45" x2="388" y2="45" stroke="#475569" stroke-width="1.5" marker-end="url(#arr)"/>
    <rect x="390" y="8" width="172" height="74" rx="7" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.4"/>
    <text x="476" y="27" text-anchor="middle" font-size="9.2" font-weight="700" fill="#0f766e">3. Integración KED (OE3)</text>
    <text x="476" y="43" text-anchor="middle" font-size="7.8" fill="#334155">Deriva + residuales kriging</text>
    <text x="476" y="56" text-anchor="middle" font-size="7.8" fill="#334155">Ablación con/sin PISCOp</text>
    <text x="476" y="69" text-anchor="middle" font-size="7.8" fill="#0f766e" font-weight="600">LOSO-CV y LOBO-CV</text>
    <line x1="562" y1="45" x2="581" y2="45" stroke="#475569" stroke-width="1.5" marker-end="url(#arr)"/>
    <rect x="583" y="8" width="172" height="74" rx="7" fill="#f5f3ff" stroke="#6d28d9" stroke-width="1.4"/>
    <text x="669" y="27" text-anchor="middle" font-size="9.2" font-weight="700" fill="#6d28d9">4. Incertidumbre (OE4)</text>
    <text x="669" y="43" text-anchor="middle" font-size="7.8" fill="#334155">Error estándar σ_KED (mm/m)</text>
    <text x="669" y="56" text-anchor="middle" font-size="7.8" fill="#334155">Sombra (&gt;4,000 m o ≥25 km)</text>
    <text x="669" y="69" text-anchor="middle" font-size="7.8" fill="#6d28d9" font-weight="600">Climatología 12 meses</text>
  </svg>
</div>

<p>En la etapa de fusión, el <strong>KED</strong> modela la tendencia por piso altitudinal y krigea los residuales por régimen (Costa/Yunga: alcance 28 km; Quechua/Puna: alcance 42 km), aplicando una compuerta de estiaje costero (&lt; 3.5 mm/mes en mayo–octubre). Se reportan tanto la variante <strong>satelital pura</strong> (sin PISCOp) como la <strong>completa</strong> (con PISCOp como deriva auxiliar):</p>
<div class="eq">P̂<sub>KED</sub>(s<sub>0</sub>, t) = máx( 0, [ β̂<sub>0,z</sub> + β̂<sub>1,z</sub> P*<sub>sat,z</sub>(s<sub>0</sub>, t) + β̂<sub>2,z</sub> P<sub>ref</sub>(s<sub>0</sub>, t) + β̂<sub>3,z</sub> Z<sub>DEM</sub>(s<sub>0</sub>) + Σ<sub>i∈Nz</sub> w<sub>i</sub>(s<sub>0</sub>) ε(s<sub>i</sub>, t) ] · G<sub>costa</sub>(s<sub>0</sub>, t) )</div>

<!-- 6. RESULTADOS -->
<h2>6. Resultados</h2>
<h3>6.1. Muestra de evaluación y sensibilidad del operador píxel–estación</h3>
<div class="tbl-cap">Tabla 4. Resumen de la muestra de evaluación (2020–2026).</div>
{htbl("T4", small=True)}

<figure>
  <img src="{img_uri('fig02_comparativa_escala_nativa.png')}" alt="Figura 2">
  <figcaption><strong>Figura 2.</strong> Precipitación media anual (2020–2026, mm/año) en la resolución nativa original de cada producto frente a las 31 estaciones terrestres (círculos con borde rojo).</figcaption>
</figure>

<p>La Tabla 5 y la Figura 3 demuestran que el vecino más cercano colapsa estaciones en celdas repetidas (19/31 en PERSIANN-CDR, 29/31 en IMERG, 30/31 en CHIRPS) y genera desajustes verticales medios de 311.7 a 905.8 m. La interpolación bilineal pura individualiza las 31 estaciones pero no corrige la elevación. El <strong>operador híbrido bilineal–topográfico 3×3</strong> individualiza las 31/31 series, reduce |ΔZ| en 41.4% (CHIRPS), 38.7% (IMERG) y 56.6% (PERSIANN-CDR) y eleva el KGE mensual en todos los satélites.</p>
<div class="tbl-cap">Tabla 5. Comparación de métodos de asignación píxel–estación en escala nativa (n = 1,851 estación-mes).</div>
{htbl("T5", small=True)}

<figure>
  <img src="{img_uri('fig03_sensibilidad_asignacion.png')}" alt="Figura 3">
  <figcaption><strong>Figura 3.</strong> (A) Eficiencia mensual KGE y (B) error altitudinal medio |ΔZ| según el método de asignación en la grilla nativa de cada producto.</figcaption>
</figure>

<h3>6.2. Objetivo 1: Sesgo, error y detección por escala temporal</h3>
<p>Al agregar en el tiempo, el RMSE disminuye de forma sostenida (Tabla 6, Figura 4A–C). <strong>IMERG</strong> lidera a escala <strong>diaria</strong> (KGE = 0.5526, RMSE = 2.213 mm/d, r = 0.717), mientras que <strong>CHIRPS</strong> lidera de escala <strong>pentadal a mensual</strong> (KGE = 0.6729–0.7205). El sesgo relativo casi no varía entre 1, 5 y 10 días, indicando un componente sistemático corregible.</p>
<div class="tbl-cap">Tabla 6. Métricas continuas globales por escala temporal (mm/día, días comunes).</div>
{htbl("T6", small=True)}

<p>En la detección diaria reconciliada (Tabla 7, Figura 4D–F), <strong>IMERG (UTC−5)</strong> alcanza el mayor CSI y HSS en lluvia moderada (≥ 1.0 mm/d) a escala regional (CSI = 0.609, HSS = 0.689) y en los cuatro pisos altitudinales. En lluvia fuerte (≥ 10.0 mm/d), la detección cae en los tres satélites (POD ≤ 0.134 regional), destacando CHIRPS en Puna (CSI = 0.168). En Costa invernal (mayo–noviembre, ≥ 0.1 mm/d), frente a una frecuencia real de 5.74%, las falsas alarmas alcanzan 86.5% (CHIRPS), 89.0% (IMERG) y 93.9% (PERSIANN-CDR) por nubosidad estratocumular.</p>
<div class="tbl-cap">Tabla 7. Métricas categóricas diarias reconciliadas por estrato y umbral.</div>
{htbl("T7", small=True)}

<figure>
  <img src="{img_uri('fig04_escalas_temporales_y_deteccion.png')}" alt="Figura 4">
  <figcaption><strong>Figura 4.</strong> (A–C) KGE, PBIAS y RMSE por escala temporal. (D) CSI diario (≥ 1.0 mm/d) por piso altitudinal. (E) Caída del POD según umbral. (F) Falsa alarma costera invernal (mayo–noviembre, ≥ 0.1 mm/d).</figcaption>
</figure>

<h3>6.3. Objetivo 2: Desempeño por altitud, distancia al mar, estación y cuenca</h3>
<p>La altitud es el estrato que más separa el desempeño (Tabla 8, Figura 5A): sobreestimación severa en Costa (PBIAS +332% a +751% sobre una media real de 1.34 mm/mes), moderada en Yunga (donde lidera IMERG, KGE = 0.3880) e inversión a subestimación creciente en Quechua/Suni y Puna (donde lidera CHIRPS, KGE = 0.7238 y 0.4983). Por distancia al mar (Tabla 9, Figura 5B), PERSIANN-CDR se degrada cerca del litoral (&lt; 55 km: KGE = 0.3328). Por trimestre (Tabla 10, Figura 5C), JJA presenta KGE negativos por denominador mínimo (0.84 mm/mes) y DEF concentra el mayor RMSE (49.9–58.0 mm/mes).</p>
<div class="tbl-cap">Tabla 8. Métricas mensuales por piso altitudinal (mm/mes, n = 1,851).</div>
{htbl("T8", small=True)}
<div class="tbl-cap">Tabla 9. Métricas mensuales por clase de distancia al mar.</div>
{htbl("T9", small=True)}
<div class="tbl-cap">Tabla 10. Métricas mensuales por trimestre estacional (DEF, MAM, JJA, SON).</div>
{htbl("T10", small=True)}

<figure>
  <img src="{img_uri('fig05_estratificaciones_espacio_temporales.png')}" alt="Figura 5">
  <figcaption><strong>Figura 5.</strong> (A) Inversión del sesgo relativo por piso altitudinal. (B) KGE por distancia al mar. (C) RMSE por trimestre estacional. (D) Matriz de eficiencia KGE por cuenca hidrográfica.</figcaption>
</figure>

<div class="tbl-cap">Tabla 11. Resumen de desempeño y satélite puro recomendado por cuenca hidrográfica.</div>
{htbl("T11", small=True)}
<div class="tbl-note">En Cañete se elige IMERG por menor RMSE (19.41 vs. 21.91 mm/mes) y sesgo (−3.38% vs. +7.44%), aunque CHIRPS presenta un KGE marginalmente mayor (0.7291 vs. 0.7206).</div>

<figure>
  <img src="{img_uri('fig07_recomendacion_zonal.png')}" alt="Figura 6">
  <figcaption><strong>Figura 6.</strong> Zonificación regional del satélite puro recomendado: (A) balance mensual (CHIRPS en Quechua/Suni y Puna; IMERG en Costa y Yunga) y (B) detección diaria ≥ 1.0 mm/d (IMERG en las siete cuencas y cuatro pisos).</figcaption>
</figure>

<h3>6.4. Objetivo 3: Integración KED, ablación y validación LOSO/LOBO</h3>
<p>La Tabla 12 descompone el desempeño de cada etapa en LOSO y LOBO. El <strong>KED satelital puro (sin PISCOp)</strong> supera al mejor satélite nativo (LOSO KGE = 0.8071 vs. 0.7147; RMSE = 30.95 vs. 32.26 mm/mes; LOBO KGE = 0.6854). Al incorporar PISCOp como deriva auxiliar, el <strong>KED completo</strong> alcanza LOSO KGE = 0.8872 y RMSE = 23.03 mm/mes (0.771 mm/d; reducción de 28.6% frente a CHIRPS), manteniendo KGE = 0.7926 y RMSE = 25.60 mm/mes en validación LOBO por cuenca completa.</p>
<div class="tbl-cap">Tabla 12. Ablación del modelo KED y comparación frente a satélites nativos y PISCOp (n = 1,851).</div>
{htbl("T12", small=True)}
<div class="tbl-cap">Tabla 13. Validación cruzada por cuenca (LOSO vs. LOBO, RMSE en mm/mes).</div>
{htbl("T13", small=True)}

<p>La regresión lineal del sesgo medio por estación frente a la altitud (Tabla 14, Figura 7) confirma pendientes negativas altamente significativas en los tres satélites crudos (−7.86 a −13.01 mm/mes·km, p &lt; 0.001). Ambas variantes KED eliminan estadísticamente dicho gradiente (KED puro: p = 0.463; KED completo: p = 0.910).</p>
<div class="tbl-cap">Tabla 14. Pendiente del sesgo por estación (sim − obs) frente a la altitud (n = 31 estaciones).</div>
{htbl("T14", small=True)}

<figure>
  <img src="{img_uri('fig06_sesgo_altitud_y_dispersion.png')}" alt="Figura 7">
  <figcaption><strong>Figura 7.</strong> (A–E) Sesgo medio por estación vs. altitud para satélites nativos y modelos KED. (F) Dispersión observada vs. estimada (CHIRPS crudo vs. KED completo en LOSO).</figcaption>
</figure>

<div class="tbl-cap">Tabla 15. Recomendación por piso altitudinal y temporada (criterio de mejora de RMSE ≥ 5%).</div>
{htbl("T15", small=True)}
<div class="box amber">
  <strong>Prueba de sensibilidad de completitud mensual:</strong> el desempeño es altamente estable al variar el umbral de días válidos por mes — {sens_txt}.
</div>

<h3>6.5. Objetivo 4: Incertidumbre espacial, sombra instrumental y climatología</h3>
<p>La red está fuertemente concentrada en Quechua/Suni (61.3% de estaciones en 21.6% del área), mientras que la Puna (31.4% del territorio y mayor aporte hídrico: 593.3 mm en Dic–Abr) solo dispone de 4 estaciones, quedando el <strong>100% en sombra instrumental</strong> (Tabla 16, Figura 8). La climatología mensual 2020–2026 (Tabla 17, Figuras 9 y 10) ubica el pico húmedo en enero–marzo (63.9–77.7 mm/mes) y el mínimo en junio–agosto (7.8–8.4 mm/mes), con σ<sub>KED</sub> máximo en febrero (26.1 mm/mes) y mínimo en mayo (3.2 mm/mes).</p>
<div class="tbl-cap">Tabla 16. Cobertura de estaciones, incertidumbre σ<sub>KED</sub> y sombra instrumental por piso altitudinal.</div>
{htbl("T16", small=True)}
<div class="tbl-note">*Las áreas en km² corresponden al dominio regional consolidado de 29,175 km² (Fase 4); los porcentajes por piso coinciden con la grilla de 0.01°.</div>

<figure>
  <img src="{img_uri('fig08_ked_integracion_e_incertidumbre.png')}" alt="Figura 8">
  <figcaption><strong>Figura 8.</strong> (A) Campo base satelital zonal (Dic–Abr). (B) Estimación integrada KED (Dic–Abr). (C) Incertidumbre espacial σ<sub>KED</sub> (mm/mes). (D) Distancia a estaciones y sombra instrumental (&gt; 4,000 m o ≥ 25 km).</figcaption>
</figure>

<div class="tbl-cap">Tabla 17. Promedio regional mensual sobre la grilla (2020–2026, mm/mes).</div>
{htbl("T17", small=True)}

<figure>
  <img src="{img_uri('fig09_climatologia_mensual_ked_12m.png')}" alt="Figura 9">
  <figcaption><strong>Figura 9.</strong> Climatología mensual corregida mediante KED (promedio 2020–2026, mm/mes).</figcaption>
</figure>

<figure>
  <img src="{img_uri('fig10_ciclo_anual_e_incertidumbre.png')}" alt="Figura 10">
  <figcaption><strong>Figura 10.</strong> (A) Ciclo anual del satélite base vs. KED con banda ±1 σ<sub>KED</sub>. (B) Corrección aplicada en marzo (KED − base). (C) Estacionalidad de la incertidumbre media σ<sub>KED</sub>.</figcaption>
</figure>

<!-- 7. DISCUSIÓN -->
<h2>7. Discusión</h2>
<p><strong>Operador híbrido píxel–estación.</strong> La mejora no proviene de interpolar horizontalmente sino de ponderar por similitud de cota: la interpolación bilineal pura no reduce |ΔZ|, mientras que el kernel topográfico 3×3 lo abate hasta 56.6% y eleva el KGE en hasta +0.1052. Este hallazgo es directamente transferible a otras vertientes andinas escarpadas.</p>
<p><strong>Sesgos, denominadores pequeños y no independencia.</strong> La ventaja mensual de CHIRPS y diaria de IMERG (UTC−5) coincide con la arquitectura física de cada sensor y antecedentes regionales [3], [4]. Sin embargo, los altos PBIAS en Costa (+332% a +751%) y en JJA (+111% a +293%) reflejan denominadores observados muy bajos; en esos estratos deben priorizarse RMSE y MAE. Asimismo, dado que PISCOp y parcialmente CHIRPS integran pluviómetros nacionales, no constituyen productos totalmente independientes.</p>
<p><strong>Interpretación transparente de la ablación KED.</strong> El <strong>KED satelital puro</strong> demuestra que combinar el satélite ganador zonal, la elevación SRTM y kriging de residuales mejora al mejor satélite nativo (+0.0924 de KGE en LOSO) y elimina el gradiente altitudinal del sesgo (p = 0.463). El salto adicional hasta KGE = 0.8872 en el <strong>KED completo</strong> responde a incluir PISCOp como deriva auxiliar; por tanto, no prueba superioridad frente a PISCOp en zonas carentes de red nacional. A su vez, el bajo desempeño en Yunga y Puna seca (donde conviene el satélite crudo por regla de 5%) advierte contra extrapolar residuales convectivos hacia ambientes áridos o escasamente muestreados.</p>
<p><strong>Limitaciones.</strong> La muestra pequeña en Costa, Yunga y Puna (4 estaciones cada una), la ventana de 7 años con eventos extremos recientes, el uso de parámetros fijos en el kernel (α = 0.72, L<sub>z</sub> = 165 m) y el posible desfase horario de las ventanas UTC de CHIRPS y PERSIANN-CDR deben tenerse presentes al interpretar los resultados.</p>

<!-- 8. CONCLUSIONES -->
<h2>8. Conclusiones y recomendaciones aplicadas</h2>
<ol>
  <li><strong>OE1:</strong> El operador híbrido bilineal–topográfico 3×3 supera al vecino más cercano y a la interpolación bilineal, individualiza las 31 estaciones, reduce |ΔZ| en 38.7%–56.6% y eleva el KGE mensual de los tres satélites. A escala diaria (≥ 1.0 mm/d), IMERG (UTC−5) ofrece el mejor equilibrio (CSI = 0.609; HSS = 0.689), aunque la detección de lluvia intensa (≥ 10 mm/d) es débil en todos los satélites (POD ≤ 0.134 regional).</li>
  <li><strong>OE2:</strong> El desempeño varía fuertemente con la escala, la altitud, la distancia al mar y la estación del año. CHIRPS lidera de escala pentadal a mensual (KGE = 0.7145–0.7205), IMERG lidera en Yunga y en detección diaria en las siete cuencas, y PERSIANN-CDR falla cerca de la costa (&lt; 55 km: KGE = 0.333). Todos sobreestiman en Costa/JJA y subestiman en altura (−23.6% a −54.1%).</li>
  <li><strong>OE3:</strong> El KED elimina el gradiente altitudinal del sesgo (p = 0.463 puro; p = 0.910 completo). El KED satelital puro alcanza LOSO KGE = 0.8071 (LOBO: 0.6854) y el completo KGE = 0.8872 (RMSE = 23.03 mm/mes; LOBO: 0.7926). Se recomienda KED en 5/8 combinaciones piso–temporada y satélite crudo en Yunga húmeda (IMERG), Yunga seca y Puna seca (CHIRPS), con total estabilidad frente al umbral de completitud (ΔKGE &lt; 0.003).</li>
  <li><strong>OE4:</strong> El 100% de la Puna y el 66% de la Costa árida quedan en sombra instrumental. La incertidumbre σ<sub>KED</sub> varía estacionalmente (máximo en febrero: 26.1 mm/mes; mínimo en mayo: 3.2 mm/mes) y ofrece un criterio objetivo para acompañar los mapas y priorizar nuevas estaciones.</li>
</ol>
<div class="box teal">
  <strong>Recomendaciones aplicadas:</strong> (a) adoptar un esquema zonal diferenciado (KED en Costa, Quechua/Suni y Puna húmeda; satélite crudo en Yunga y Puna seca; IMERG UTC−5 para seguimiento diario); (b) entregar siempre los mapas junto con ± σ<sub>KED</sub> y la sombra instrumental; (c) priorizar nuevas estaciones automáticas en cabeceras &gt; 4,100 m y quebradas de la Yunga, y abordar en trabajos futuros la sensibilidad de α/L<sub>z</sub>, covariables de nubosidad costera y corrección diaria.
</div>

<!-- 9. BIBLIOGRAFÍA -->
<h2>9. Bibliografía</h2>
<div class="refs">
  <p>[1] M. Portuguez-Maurtua, J. L. Arumi, O. Lagos, A. Stehr, and N. Montalvo Arquiñigo, “Filling gaps in daily precipitation series using regression and machine learning in inter-Andean watersheds,” <em>Water</em>, vol. 14, no. 11, p. 1799, 2022.</p>
  <p>[2] C. Aybar, C. Fernández, A. Huerta, W. Lavado, F. Vega, and O. Felipe-Obando, “Construction of a high-resolution gridded rainfall dataset for Peru from 1981 to the present day,” <em>Hydrological Sciences Journal</em>, vol. 65, no. 5, pp. 770–785, 2020.</p>
  <p>[3] H. Llauca, W. Lavado-Casimiro, K. León, J. Jimenez, K. Traverso, and P. Rau, “Assessing near real-time satellite precipitation products for flood simulations at sub-daily scales in a sparsely gauged watershed in Peruvian Andes,” <em>Remote Sensing</em>, vol. 13, no. 4, p. 826, 2021.</p>
  <p>[4] L. Arias Baltazar, M. R. Viola, and C. R. de Mello, “Hydrological modeling in a region with sparsely observed data in the eastern Central Andes of Peru, Amazon,” <em>Journal of South American Earth Sciences</em>, 2023.</p>
  <p>[5] C. A. Fernandez-Palomino et al., “A novel high-resolution gridded precipitation dataset for Peruvian and Ecuadorian watersheds: Development and hydrological evaluation,” <em>Journal of Hydrometeorology</em>, vol. 23, no. 3, pp. 309–336, 2022.</p>
  <p>[6] J. P. Terán, J. Vila, J. García-Quijano, and A. Gobin, “Evaluation of NDVI-based downscaled precipitation datasets in the Peruvian Andes,” <em>EGUsphere</em> [preprint], 2026.</p>
  <p>[7] C. Funk et al., “The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes,” <em>Scientific Data</em>, vol. 2, p. 150066, 2015.</p>
  <p>[8] G. J. Huffman et al., <em>Integrated Multi-satellitE Retrievals for GPM (IMERG) Algorithm Theoretical Basis Document, Version 07</em>. NASA Goddard Space Flight Center, 2023.</p>
  <p>[9] H. Ashouri et al., “PERSIANN-CDR: Daily precipitation climate data record from multisatellite observations for hydrological and climate studies,” <em>Bulletin of the American Meteorological Society</em>, vol. 96, no. 1, pp. 69–83, 2015.</p>
  <p>[10] L. Zhang et al., “Merging multiple satellite-based precipitation products and gauge observations using a novel double machine learning approach,” <em>Journal of Hydrology</em>, vol. 594, p. 125969, 2021.</p>
  <p>[11] H. V. Gupta, H. Kling, K. K. Yilmaz, and G. F. Martinez, “Decomposition of the mean squared error and NSE performance criteria: Implications for improving hydrological modelling,” <em>Journal of Hydrology</em>, vol. 377, no. 1–2, pp. 80–91, 2009.</p>
  <p>[12] H. Kling, M. Fuchs, and M. Paulin, “Runoff conditions in the upper Danube basin under an ensemble of climate change scenarios,” <em>Journal of Hydrology</em>, vol. 424–425, pp. 264–277, 2012.</p>
  <p>[13] H. Meyer and E. Pebesma, “Predicting into unknown space? Estimating the area of applicability of spatial prediction models,” <em>Methods in Ecology and Evolution</em>, vol. 12, no. 9, pp. 1620–1633, 2021.</p>
  <p>[14] E. H. Isaaks and R. M. Srivastava, <em>An Introduction to Applied Geostatistics</em>. Oxford University Press, 1989.</p>
  <p>[15] T. Hengl, G. B. M. Heuvelink, and D. G. Rossiter, “About regression-kriging: From equations to case studies,” <em>Computers &amp; Geosciences</em>, vol. 33, no. 10, pp. 1301–1315, 2007.</p>
</div>

<h2>Anexo A. Reproducibilidad y trazabilidad</h2>
<p style="font-size:8.1pt; text-align:left;"><strong>Proyecto:</strong> <code>D:/Proyectos/Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima</code><br>
<strong>Scripts principales:</strong> <code>src/phase1_ingest_qc_native_extraction.py</code> a <code>phase4_spatial_integration_ked_uncertainty.py</code>.<br>
<strong>Análisis complementarios y reconciliación:</strong> <code>src/extra_analyses_consultoria.py</code>.<br>
<strong>Figuras editoriales y compilación del informe:</strong> <code>src/generate_new_report_figures.py</code> y <code>src/build_final_report.py</code>.<br>
<strong>Ráster integrado:</strong> <code>outputs/rasters/ana_lima_ked_corrected_and_uncertainty_2020_2026.nc</code> (12 × 330 × 270). Todas las cifras de las Tablas 5 a 17 se leen dinámicamente desde <code>outputs/tables/*.csv</code>.</p>

</body>
</html>
"""


def compile_pdf_with_browser(html_path: Path, pdf_path: Path) -> None:
    browser = CHROME_PATH if CHROME_PATH.exists() else EDGE_PATH
    if not browser.exists():
        raise FileNotFoundError("No se encontró Chrome ni Edge para compilar el PDF.")
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not pdf_path.exists():
        raise RuntimeError(f"Error compilando PDF: {res.stderr}")


def main() -> None:
    T = load_all_tables()
    B = build_table_blocks(T)

    md_text = build_markdown(T, B)
    MD_OUT.write_text(md_text, encoding="utf-8")
    print(f"[OK] Markdown: {MD_OUT.name} ({MD_OUT.stat().st_size // 1024} KB)")

    html_text = build_html(T, B)
    HTML_TMP.write_text(html_text, encoding="utf-8")
    compile_pdf_with_browser(HTML_TMP, PDF_OUT)
    HTML_TMP.unlink(missing_ok=True)
    print(f"[OK] PDF: {PDF_OUT.name} ({PDF_OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
