# -*- coding: utf-8 -*-
"""
Generador de figuras editoriales limpias (tono de consultoría técnica) para el informe:
"Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)"

Guarda todas las figuras en reports/figures/ sin etiquetas heredadas ("ANA") y corrigiendo
la leyenda de Puna en el mapa de recomendación zonal (CHIRPS v2.0 para balance mensual).
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap, BoundaryNorm
from shapely import contains_xy
from scipy import stats

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import (
    DATA_PROC_DIR,
    TABLES_DIR,
    RASTERS_DIR,
    REPORTS_DIR,
    COVARIATES_1KM_NC,
    CUENCAS_7UH_GPKG,
    REGIONES_CONTENEDORAS_SHP,
    PROVINCIAS_CONTENEDORAS_SHP,
)
from src.phase1_ingest_qc_native_extraction import build_strictly_native_satellite_grids

OUT_FIGS = REPORTS_DIR / "figures"
OUT_FIGS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.2,
    "axes.titlesize": 10.2,
    "axes.titleweight": "bold",
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.7,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 220,
})

PROD_COLORS = {
    "chirps_v2": "#1d4ed8",
    "gpm_imerg": "#15803d",
    "persiann_cdr": "#c2410c",
    "pisco_v3": "#64748b",
}
PROD_LABELS = {
    "chirps_v2": "CHIRPS v2.0 (0.05°)",
    "gpm_imerg": "GPM IMERG V07 (0.10°)",
    "persiann_cdr": "PERSIANN-CDR (0.25°)",
    "pisco_v3": "PISCOp v3.0 (ref.)",
}
PROD_SHORT = {
    "chirps_v2": "CHIRPS",
    "gpm_imerg": "IMERG",
    "persiann_cdr": "PERSIANN",
    "pisco_v3": "PISCOp",
}


def plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_color="#0f172a", basin_lw=1.0, show_labels=False):
    neighbors = gdf_reg[gdf_reg["core_lima"] == 0]
    if len(neighbors) > 0:
        neighbors.plot(ax=ax, facecolor="#f1f5f9", edgecolor="#94a3b8", linewidth=0.5, zorder=1)
    core = gdf_reg[gdf_reg["core_lima"] == 1]
    if len(core) > 0:
        core.plot(ax=ax, facecolor="none", edgecolor="#334155", linewidth=0.9, zorder=4)
    gdf_prov.plot(ax=ax, facecolor="none", edgecolor="#64748b", linestyle=":", linewidth=0.55, zorder=4)
    gdf_basins.plot(ax=ax, facecolor="none", edgecolor=basin_color, linewidth=basin_lw, zorder=5)
    if show_labels:
        acc = {"Huaura": "Huaura", "Chancay-Huaral": "Chancay-Huaral", "Chillon": "Chillón",
               "Rimac": "Rímac", "Lurin": "Lurín", "Mala": "Mala", "Canete": "Cañete"}
        offsets = {"Chillon": (-0.28, 0.02), "Rimac": (-0.18, -0.02), "Lurin": (-0.22, -0.04)}
        for _, r in gdf_basins.iterrows():
            c = r.geometry.centroid
            raw = str(r["basin_name"]).replace("Cuenca ", "")
            name = acc.get(raw, raw)
            dx, dy = offsets.get(raw, (0.0, 0.0))
            ax.text(c.x + dx, c.y + dy, name, fontsize=6.6, fontweight="bold", ha="center", va="center",
                    color="#0f172a", zorder=10,
                    bbox=dict(boxstyle="round,pad=0.14", fc="white", alpha=0.82, ec="#94a3b8", lw=0.4))
    ax.set_xlim(-78.05, -75.45)
    ax.set_ylim(-13.40, -10.22)
    ax.grid(True, linestyle="--", alpha=0.22, color="#94a3b8")
    ax.tick_params(labelsize=7.6)


def make_fig01_context(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_st):
    fig, axes = plt.subplots(1, 3, figsize=(16.8, 5.4), constrained_layout=True)

    # Panel A: Relieve DEM + 7 cuencas + 31 estaciones
    ax = axes[0]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, show_labels=True)
    im = ds_ked["elevation_m"].plot(ax=ax, cmap="terrain", vmin=0, vmax=5200, add_colorbar=False, zorder=2)
    sc = ax.scatter(df_st["lon"], df_st["lat"], c="#dc2626", s=34, edgecolors="white", linewidths=0.7, zorder=8,
                    label=f"Estaciones ({len(df_st)})")
    cbar = plt.colorbar(im, ax=ax, shrink=0.80, pad=0.02)
    cbar.set_label("Elevación SRTM (m s.n.m.)", fontsize=8)
    ax.set_title("A) Relieve, cuencas y red de estaciones")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")
    ax.legend(loc="lower left", fontsize=7.8, frameon=True)

    # Panel B: 4 pisos altitudinales
    ax = axes[1]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.85)
    cmap_z = ListedColormap(["#fde68a", "#86efac", "#38bdf8", "#a78bfa"])
    norm_z = BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5], cmap_z.N)
    ds_ked["altitudinal_zone"].plot(ax=ax, cmap=cmap_z, norm=norm_z, add_colorbar=False, zorder=2)
    ax.scatter(df_st["lon"], df_st["lat"], c="#0f172a", s=24, edgecolors="white", linewidths=0.5, zorder=8)
    patches = [
        mpatches.Patch(color="#fde68a", label="Costa / Chala (0–800 m)"),
        mpatches.Patch(color="#86efac", label="Yunga Fluvial (800–2,300 m)"),
        mpatches.Patch(color="#38bdf8", label="Quechua / Suni (2,300–4,000 m)"),
        mpatches.Patch(color="#a78bfa", label="Puna / Jalca (>4,000 m)"),
    ]
    ax.legend(handles=patches, loc="lower left", fontsize=7.3, frameon=True, title="Piso altitudinal", title_fontsize=7.6)
    ax.set_title("B) Estratificación por pisos altitudinales")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("")

    # Panel C: Representación de la cobertura (área % vs estaciones %)
    ax = axes[2]
    df_cov = pd.read_csv(TABLES_DIR / "extra_cobertura_estaciones_piso.csv")
    labels_z = ["Costa\n(0–800 m)", "Yunga\n(800–2,300 m)", "Quechua\n(2,300–4,000 m)", "Puna\n(>4,000 m)"]
    x = np.arange(4)
    w = 0.36
    b1 = ax.bar(x - w / 2, df_cov["pct_area"], width=w, color="#1e3a8a", edgecolor="white", label="% del área regional")
    b2 = ax.bar(x + w / 2, df_cov["pct_stations"], width=w, color="#f59e0b", edgecolor="white", label="% de estaciones (n=31)")
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels_z, fontsize=8.1)
    ax.set_ylim(0, 75)
    ax.set_ylabel("Participación (%)")
    ax.set_title("C) Asimetría espacial de la red de monitoreo")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="upper left", fontsize=8, frameon=True)

    fig.suptitle("Área de estudio, pisos altitudinales y cobertura de estaciones en la Región Lima (2020–2026)",
                 fontsize=12.4, fontweight="bold")
    p = OUT_FIGS / "fig01_contexto_regional_y_cobertura.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig02_native_spatial(gdf_reg, gdf_prov, gdf_basins, df_monthly):
    native_grids = build_strictly_native_satellite_grids()
    fig, axes = plt.subplots(1, 4, figsize=(18.0, 4.9), constrained_layout=True)

    st_ann = df_monthly.groupby(["station_code", "lat", "lon"], as_index=False)["obs_month_mm"].mean()
    st_ann["obs_annual_mm"] = st_ann["obs_month_mm"] * 12.0
    core_geom = gdf_reg[gdf_reg["core_lima"] == 1].union_all().union(gdf_basins.union_all())

    panels = [
        ("chirps_v2", "A) CHIRPS v2.0 (0.05° / ~5.5 km)"),
        ("gpm_imerg", "B) GPM IMERG V07 (0.10° / ~11.1 km)"),
        ("persiann_cdr", "C) PERSIANN-CDR (0.25° / ~27.8 km)"),
        ("pisco_v3", "D) PISCOp v3.0 (0.10°, ref.)"),
    ]
    vmax = 950.0
    for ax, (pk, title) in zip(axes, panels):
        plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.75)
        ds_n = native_grids[pk]
        res_deg = float(ds_n.attrs["native_resolution_deg"])
        ann_native = ds_n["precip"].mean(dim="time", skipna=True) * 365.25
        lon2d, lat2d = np.meshgrid(ds_n.lon.values, ds_n.lat.values)
        in_reg = contains_xy(core_geom.buffer(0.45 * res_deg), lon2d, lat2d)
        ann_native = ann_native.where((~np.isnan(ds_n["elevation"])) & in_reg)
        im = ann_native.plot(ax=ax, cmap="YlGnBu", vmin=0, vmax=vmax, add_colorbar=False, zorder=2)
        ax.scatter(st_ann["lon"], st_ann["lat"], c=st_ann["obs_annual_mm"],
                   cmap="YlGnBu", vmin=0, vmax=vmax, s=36, edgecolors="#dc2626", linewidths=0.8, zorder=7,
                   label="Estaciones (obs.)")
        ax.set_title(title, fontsize=9.4)
        ax.set_xlabel("Longitud (°)")
        ax.set_ylabel("Latitud (°)" if pk == "chirps_v2" else "")
        if pk == "chirps_v2":
            ax.legend(loc="lower left", fontsize=7.5, frameon=True)

    cbar = fig.colorbar(im, ax=axes, orientation="vertical", fraction=0.015, pad=0.015)
    cbar.set_label("Precipitación media anual 2020–2026 (mm/año)", fontsize=8.8, fontweight="bold")
    fig.suptitle("Precipitación media anual en la escala nativa original de cada producto frente a las estaciones",
                 fontsize=12.4, fontweight="bold")
    p = OUT_FIGS / "fig02_comparativa_escala_nativa.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig03_assignment_sensitivity():
    df_mc = pd.read_csv(TABLES_DIR / "fase1_comparativa_metodos_asignacion_pixel_estacion.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.8), constrained_layout=True)

    prods = ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]
    methods = [
        ("1_Vecino_Mas_Cercano (Nearest Neighbor)", "Vecino más cercano (1 nodo)", "#94a3b8"),
        ("2_Interpolacion_Bilineal (4 Nodos Nativos)", "Bilineal (4 nodos)", "#3b82f6"),
        ("3_Hibrido_Bilineal_Topografico (Kernel 3x3 DEM - Oficial)", "Híbrido bilineal–topográfico 3×3", "#10b981"),
    ]
    x = np.arange(len(prods))
    w = 0.25

    ax = axes[0]
    for i, (mc, lbl, col) in enumerate(methods):
        vals = df_mc[df_mc["extraction_method_code"] == mc].set_index("product").loc[prods]["monthly_KGE"].values
        bars = ax.bar(x + (i - 1) * w, vals, width=w, color=col, edgecolor="#1e293b", lw=0.45, label=lbl)
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 0.012, f"{h:.2f}", ha="center", fontsize=7.0, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(0.10°)"], fontweight="bold")
    ax.set_ylim(0.35, 0.98)
    ax.set_ylabel("KGE mensual regional")
    ax.set_title("A) Eficiencia mensual KGE por método de extracción")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="upper left", fontsize=7.6, frameon=True)

    ax = axes[1]
    for i, (mc, lbl, col) in enumerate(methods):
        vals = df_mc[df_mc["extraction_method_code"] == mc].set_index("product").loc[prods]["mean_abs_elev_error_m"].values
        bars = ax.bar(x + (i - 1) * w, vals, width=w, color=col, edgecolor="#1e293b", lw=0.45, label=lbl)
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 15, f"{h:.0f}", ha="center", fontsize=7.0, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(0.10°)"], fontweight="bold")
    ax.set_ylim(0, 1050)
    ax.set_ylabel("Desajuste altitudinal medio |ΔZ| (m)")
    ax.set_title("B) Error altitudinal estación–soporte |ΔZ|")
    ax.grid(axis="y", alpha=0.3)

    fig.suptitle("Sensibilidad del método de asignación píxel–estación en escala nativa (n = 31 estaciones)",
                 fontsize=12.0, fontweight="bold")
    p = OUT_FIGS / "fig03_sensibilidad_asignacion.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig04_temporal_and_daily():
    df_ts = pd.read_csv(TABLES_DIR / "extra_escalas_temporales.csv")
    df_d = pd.read_csv(TABLES_DIR / "extra_metricas_diarias_reconciliadas.csv")
    df_fog = pd.read_csv(TABLES_DIR / "fase2_diagnostico_costa_falsa_alarma_estratocumulos.csv")

    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.6), constrained_layout=True)
    scales = ["Diaria", "Pentadal (5 d)", "Decadal (10 d)", "Mensual (QC >= 85%)"]
    scale_lbls = ["Diaria", "Pentadal\n(5 d)", "Decadal\n(10 d)", "Mensual"]
    sx = np.arange(len(scales))

    # Row 1: Escalas temporales (KGE, PBIAS, RMSE)
    for col_idx, (metric, ylabel, title) in enumerate([
        ("KGE", "KGE", "A) KGE por escala temporal"),
        ("PBIAS_pct", "Sesgo relativo PBIAS (%)", "B) Sesgo relativo por escala temporal"),
        ("RMSE_mm_d", "RMSE (mm/día)", "C) RMSE por escala temporal"),
    ]):
        ax = axes[0, col_idx]
        for prod in ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]:
            sub = df_ts[df_ts["product"] == prod].set_index("scale").loc[scales]
            ax.plot(sx, sub[metric].values, marker="o", linewidth=2.0, markersize=6,
                    color=PROD_COLORS[prod], label=PROD_LABELS[prod])
        if metric == "PBIAS_pct":
            ax.axhline(0, color="#0f172a", ls="--", lw=0.9)
        ax.set_xticks(sx)
        ax.set_xticklabels(scale_lbls, fontweight="bold")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        if col_idx == 0:
            ax.legend(fontsize=7.3, frameon=True, loc="lower right")

    # Row 2: Detección diaria >=1.0 mm/d por piso (POD, FAR, CSI) + Niebla costera
    sub_mod = df_d[(df_d["altitudinal_zone_id"] > 0) & (df_d["threshold_mm"] == 1.0)]
    z_lbls = ["Costa\n(0–800 m)", "Yunga\n(800–2,300 m)", "Quechua\n(2,300–4,000 m)", "Puna\n(>4,000 m)"]
    zx = np.arange(4)
    w = 0.19

    ax = axes[1, 0]
    for i, prod in enumerate(["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]):
        vals = [sub_mod[(sub_mod["altitudinal_zone_id"] == z) & (sub_mod["product"] == prod)]["CSI"].values[0] for z in [1, 2, 3, 4]]
        ax.bar(zx + (i - 1.5) * w, vals, width=w, color=PROD_COLORS[prod], edgecolor="#1e293b", lw=0.4, label=PROD_SHORT[prod])
    ax.set_xticks(zx)
    ax.set_xticklabels(z_lbls, fontsize=8.0, fontweight="bold")
    ax.set_ylim(0, 0.82)
    ax.set_ylabel("CSI (≥ 1.0 mm/día)")
    ax.set_title("D) Índice de éxito crítico (CSI) diario")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.3, frameon=True, ncol=2, loc="upper left")

    ax = axes[1, 1]
    sub_reg = df_d[(df_d["altitudinal_zone_id"] == 0) & (df_d["threshold_mm"].isin([0.1, 1.0, 5.0, 10.0]))]
    tx = np.arange(4)
    for i, prod in enumerate(["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]):
        vals = [sub_reg[(sub_reg["threshold_mm"] == t) & (sub_reg["product"] == prod)]["POD"].values[0] for t in [0.1, 1.0, 5.0, 10.0]]
        ax.plot(tx, vals, marker="s", linewidth=2.0, markersize=6, color=PROD_COLORS[prod], label=PROD_SHORT[prod])
    ax.set_xticks(tx)
    ax.set_xticklabels(["≥ 0.1", "≥ 1.0", "≥ 5.0", "≥ 10.0"], fontweight="bold")
    ax.set_xlabel("Umbral diario (mm/día)")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("POD regional")
    ax.set_title("E) Caída de detección (POD) según umbral")
    ax.grid(True, alpha=0.3)

    ax = axes[1, 2]
    sub_f = df_fog[(df_fog["period_regime"].str.startswith("INVIERNO")) & (df_fog["threshold_mm"] == 0.1)].set_index("product").loc[["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]]
    px = np.arange(4)
    b_far = ax.bar(px - 0.17, sub_f["FAR"] * 100.0, width=0.34, color="#dc2626", edgecolor="#1e293b", lw=0.45, label="FAR (%)")
    ax.bar(px + 0.17, sub_f["sat_rainy_days_pct"], width=0.34, color="#3b82f6", edgecolor="#1e293b", lw=0.45, label="% días satélite ≥0.1 mm")
    obs_f = float(sub_f["obs_rainy_days_pct"].iloc[0])
    ax.axhline(obs_f, color="#0f172a", ls="--", lw=1.2, label=f"Frecuencia real ({obs_f:.1f}%)")
    for b in b_far:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.5, f"{h:.0f}%", ha="center", fontsize=7.2, fontweight="bold")
    ax.set_xticks(px)
    ax.set_xticklabels([PROD_SHORT[p] for p in ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]], fontweight="bold")
    ax.set_ylim(0, 112)
    ax.set_ylabel("Porcentaje (%)")
    ax.set_title("F) Falsa alarma costera invernal (May–Nov)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=6.9, frameon=True, loc="upper left")

    fig.suptitle("Desempeño por escala temporal y evaluación categórica diaria de detección de precipitación",
                 fontsize=12.4, fontweight="bold")
    p = OUT_FIGS / "fig04_escalas_temporales_y_deteccion.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig05_stratifications():
    df_z = pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_piso_altitudinal.csv")
    df_z = df_z[df_z["altitudinal_zone_id"] > 0]
    df_dist = pd.read_csv(TABLES_DIR / "extra_metricas_distancia_mar.csv")
    df_sea = pd.read_csv(TABLES_DIR / "extra_metricas_estaciones_anio.csv")
    df_bas = pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_cuenca.csv")

    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.2), constrained_layout=True)
    prods = ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]

    # A) PBIAS vs Piso Altitudinal
    ax = axes[0, 0]
    zx = np.arange(4)
    for prod in prods:
        vals = [df_z[(df_z["altitudinal_zone_id"] == z) & (df_z["product"] == prod)]["PBIAS_pct"].values[0] for z in [1, 2, 3, 4]]
        ax.plot(zx, vals, marker="o", lw=2.0, markersize=6, color=PROD_COLORS[prod], label=PROD_LABELS[prod])
    ax.axhline(0, color="#0f172a", ls="--", lw=1.0)
    ax.axhspan(-15, 15, color="#10b981", alpha=0.12, label="Banda ±15%")
    ax.set_xticks(zx)
    ax.set_xticklabels(["Costa\n(0–800 m)", "Yunga\n(800–2,300 m)", "Quechua\n(2,300–4,000 m)", "Puna\n(>4,000 m)"], fontweight="bold")
    ax.set_ylabel("Sesgo relativo PBIAS (%)")
    ax.set_title("A) Inversión del sesgo relativo por piso altitudinal")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7.4, frameon=True, loc="upper right")

    # B) KGE por distancia al mar
    ax = axes[0, 1]
    d_classes = ["< 55 km", "55–77 km", "> 77 km"]
    dx = np.arange(3)
    w = 0.19
    for i, prod in enumerate(prods):
        vals = [df_dist[(df_dist["dist_class"] == dc) & (df_dist["product"] == prod)]["KGE"].values[0] for dc in d_classes]
        bars = ax.bar(dx + (i - 1.5) * w, vals, width=w, color=PROD_COLORS[prod], edgecolor="#1e293b", lw=0.4, label=PROD_SHORT[prod])
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.2f}", ha="center", fontsize=6.7, fontweight="bold")
    ax.set_xticks(dx)
    ax.set_xticklabels(d_classes, fontweight="bold")
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("KGE mensual")
    ax.set_title("B) Eficiencia KGE según distancia al mar")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.4, frameon=True, ncol=2, loc="upper left")

    # C) RMSE por estación del año (DEF, MAM, JJA, SON)
    ax = axes[1, 0]
    seas = ["DEF", "MAM", "JJA", "SON"]
    sx = np.arange(4)
    for i, prod in enumerate(prods):
        vals = [df_sea[(df_sea["season_trim"] == s) & (df_sea["product"] == prod)]["RMSE_mm_mes"].values[0] for s in seas]
        bars = ax.bar(sx + (i - 1.5) * w, vals, width=w, color=PROD_COLORS[prod], edgecolor="#1e293b", lw=0.4, label=PROD_SHORT[prod])
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 1.0, f"{h:.1f}", ha="center", fontsize=6.4, fontweight="bold")
    ax.set_xticks(sx)
    ax.set_xticklabels(["DEF\n(verano)", "MAM\n(transición)", "JJA\n(seca)", "SON\n(inicio lluvias)"], fontweight="bold")
    ax.set_ylim(0, 68)
    ax.set_ylabel("RMSE mensual (mm/mes)")
    ax.set_title("C) Error RMSE por trimestre estacional")
    ax.grid(axis="y", alpha=0.3)

    # D) Heatmap KGE por cuenca
    ax = axes[1, 1]
    piv = df_bas.pivot(index="basin_code", columns="product", values="KGE")[prods].sort_index()
    b_labels = [df_bas[df_bas["basin_code"] == bc]["basin_name"].iloc[0].replace("Cuenca ", "") for bc in piv.index]
    im = ax.imshow(piv.values, cmap="RdYlGn", vmin=0.25, vmax=0.92, aspect="auto")
    ax.set_xticks(range(4))
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(ref.)"], fontweight="bold")
    ax.set_yticks(range(len(b_labels)))
    ax.set_yticklabels(b_labels, fontweight="bold")
    for i in range(len(b_labels)):
        for j in range(4):
            val = piv.values[i, j]
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontweight="bold",
                    color="white" if val < 0.42 or val > 0.84 else "#0f172a", fontsize=8.8)
    plt.colorbar(im, ax=ax, shrink=0.86, label="KGE mensual")
    ax.set_title("D) Matriz de eficiencia KGE por cuenca hidrográfica")

    fig.suptitle("Desempeño mensual estratificado por altitud, distancia al mar, estación del año y cuenca",
                 fontsize=12.4, fontweight="bold")
    p = OUT_FIGS / "fig05_estratificaciones_espacio_temporales.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig06_bias_vs_altitude():
    df_ab = pd.read_csv(DATA_PROC_DIR / "extra_ked_ablation_predictions.csv")
    specs = [
        ("A) CHIRPS v2.0 (0.05°)", "chirps_v2_mm", PROD_COLORS["chirps_v2"]),
        ("B) GPM IMERG V07 (0.10°)", "gpm_imerg_mm", PROD_COLORS["gpm_imerg"]),
        ("C) PERSIANN-CDR (0.25°)", "persiann_cdr_mm", PROD_COLORS["persiann_cdr"]),
        ("D) KED satelital puro (sin PISCOp)", "pred_ked_pure", "#7c3aed"),
        ("E) KED completo (+PISCOp)", "pred_ked_full", "#0f766e"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(15.4, 8.6), constrained_layout=True)
    ax_list = axes.flatten()

    for ax, (title, col, color) in zip(ax_list[:5], specs):
        grp = df_ab.groupby("station_code").agg(
            elev_km=("elevation", lambda x: x.iloc[0] / 1000.0),
            bias=("obs_month_mm", lambda s: float(np.mean(df_ab.loc[s.index, col].values - s.values))),
        ).reset_index()
        x = grp["elev_km"].values
        y = grp["bias"].values
        res = stats.linregress(x, y)
        ax.scatter(x, y, color=color, s=46, edgecolors="white", linewidths=0.7, alpha=0.92, zorder=4)
        xs = np.linspace(0, 4.8, 100)
        ax.plot(xs, res.intercept + res.slope * xs, color="#0f172a", lw=1.6, ls="-", zorder=5)
        ax.axhline(0, color="#64748b", ls="--", lw=0.9)
        p_txt = "p < 0.001" if res.pvalue < 0.001 else f"p = {res.pvalue:.3f}"
        ax.text(0.04, 0.06, f"Pendiente = {res.slope:+.1f} mm/mes·km\nr = {res.rvalue:.2f} | {p_txt}",
                transform=ax.transAxes, fontsize=7.8, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="#f8fafc", ec="#cbd5e1", lw=0.7))
        ax.set_ylim(-68, 32)
        ax.set_xlim(0, 4.9)
        ax.set_xlabel("Altitud de estación (km s.n.m.)")
        ax.set_ylabel("Sesgo medio (sim − obs, mm/mes)")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)

    # Panel F: Scatter observado vs KED completo y puro (LOSO-CV)
    ax = ax_list[5]
    obs = df_ab["obs_month_mm"].values
    pred_f = df_ab["pred_ked_full"].values
    pred_c = df_ab["chirps_v2_mm"].values
    ax.scatter(obs, pred_c, s=9, alpha=0.25, color=PROD_COLORS["chirps_v2"], label="CHIRPS crudo (KGE = 0.71)")
    ax.scatter(obs, pred_f, s=11, alpha=0.35, color="#0f766e", label="KED completo LOSO (KGE = 0.89)")
    mx = max(np.max(obs), np.max(pred_f)) * 1.02
    ax.plot([0, mx], [0, mx], color="#0f172a", ls="--", lw=1.2, label="Relación 1:1")
    ax.set_xlim(0, mx)
    ax.set_ylim(0, mx)
    ax.set_xlabel("Precipitación mensual observada (mm/mes)")
    ax.set_ylabel("Precipitación mensual estimada (mm/mes)")
    ax.set_title("F) Dispersión observada vs. estimada")
    ax.legend(fontsize=7.3, frameon=True, loc="upper left")
    ax.grid(True, alpha=0.3)

    fig.suptitle("Relación del sesgo por estación con la altitud y ajuste global en validación LOSO-CV (n = 31 estaciones)",
                 fontsize=12.4, fontweight="bold")
    p = OUT_FIGS / "fig06_sesgo_altitud_y_dispersion.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig07_zonal_recommendation_fixed(gdf_reg, gdf_prov, gdf_basins, ds_ked):
    """Mapa de recomendación zonal con la LEYENDA DE PUNA CORREGIDA (CHIRPS v2.0 para balance mensual)."""
    df_mb = pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_por_cuenca_ana.csv")
    fig, axes = plt.subplots(1, 2, figsize=(14.4, 6.2), constrained_layout=True)
    cmap_win = ListedColormap(["#1d4ed8", "#15803d"])
    norm_win = BoundaryNorm([0.5, 1.5, 2.5], cmap_win.N)

    # Panel A: Balance mensual — CHIRPS ganador en Quechua (3) y Puna (4); IMERG en Costa (1) y Yunga (2)
    ax = axes[0]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=1.1)
    z_vals = ds_ked["altitudinal_zone"].values
    monthly_win = np.where(np.isin(z_vals, [3.0, 4.0]), 1.0, np.where(np.isin(z_vals, [1.0, 2.0]), 2.0, np.nan))
    xr.DataArray(monthly_win, coords={"lat": ds_ked.lat, "lon": ds_ked.lon}, dims=("lat", "lon")).plot(
        ax=ax, cmap=cmap_win, norm=norm_win, add_colorbar=False, zorder=2
    )
    basin_accents = {
        "Huaura": "Huaura", "Chancay-Huaral": "Chancay-Huaral", "Chillon": "Chillón",
        "Rimac": "Rímac", "Lurin": "Lurín", "Mala": "Mala", "Canete": "Cañete",
    }
    for _, r in gdf_basins.iterrows():
        c = r.geometry.centroid
        row_b = df_mb[df_mb["basin_code"] == int(r["basin_code"])].iloc[0]
        raw_n = r['basin_name'].replace('Cuenca ', '')
        lbl_n = basin_accents.get(raw_n, raw_n)
        win_s = "CHIRPS" if "chirps" in row_b["satelite_ganador_mensual"] else "IMERG"
        ax.text(c.x, c.y, f"{lbl_n}\n{win_s} (KGE={row_b['satelite_kge_mensual']:.2f})",
                fontsize=7.0, fontweight="bold", ha="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", alpha=0.86, ec="#334155", lw=0.5))
    patches_a = [
        mpatches.Patch(color="#1d4ed8", label="CHIRPS v2.0 (0.05°) — Quechua/Suni y Puna (>2,300 m)"),
        mpatches.Patch(color="#15803d", label="GPM IMERG V07 (0.10°) — Costa (avenidas) y Yunga (≤2,300 m)"),
    ]
    ax.legend(handles=patches_a, loc="lower left", fontsize=7.6, frameon=True, title="Satélite puro recomendado (mensual)")
    ax.set_title("A) Recomendación zonal — balance mensual")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel B: Alerta diaria — IMERG lidera en las 7 cuencas y 4 pisos para >=1.0 mm/d; nota en Puna extremos
    ax = axes[1]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=1.1)
    daily_win = np.where(~np.isnan(z_vals), 2.0, np.nan)
    xr.DataArray(daily_win, coords={"lat": ds_ked.lat, "lon": ds_ked.lon}, dims=("lat", "lon")).plot(
        ax=ax, cmap=cmap_win, norm=norm_win, add_colorbar=False, zorder=2
    )
    for _, r in gdf_basins.iterrows():
        c = r.geometry.centroid
        row_b = df_mb[df_mb["basin_code"] == int(r["basin_code"])].iloc[0]
        raw_n = r['basin_name'].replace('Cuenca ', '')
        lbl_n = basin_accents.get(raw_n, raw_n)
        ax.text(c.x, c.y, f"{lbl_n}\nIMERG (CSI={row_b['satelite_csi_diario']:.2f})",
                fontsize=7.0, fontweight="bold", ha="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", alpha=0.86, ec="#334155", lw=0.5))
    patches_b = [
        mpatches.Patch(color="#15803d", label="GPM IMERG V07 (0.10°, UTC-5) — Líder diario (≥1 mm/d) en 4 pisos"),
    ]
    ax.legend(handles=patches_b, loc="lower left", fontsize=7.6, frameon=True,
              title="Satélite puro recomendado (diario)")
    ax.set_title("B) Recomendación zonal — detección diaria (≥ 1.0 mm/d)")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("")

    fig.suptitle("Zonificación del producto satelital puro recomendado por piso altitudinal y cuenca",
                 fontsize=12.2, fontweight="bold")
    p = OUT_FIGS / "fig07_recomendacion_zonal.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig08_ked_and_uncertainty(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_st):
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 11.2), constrained_layout=True)

    # A) Base satelital (Dic-Abr)
    ax = axes[0, 0]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.9)
    wet_base = ds_ked["sat_base_monthly_mm"].isel(month=[11, 0, 1, 2, 3]).sum(dim="month", skipna=True).where(~np.isnan(ds_ked["elevation_m"]))
    wet_base.plot(ax=ax, cmap="YlGnBu", vmin=0, vmax=750, add_colorbar=True, zorder=2,
                  cbar_kwargs={"label": "Precipitación base (mm, Dic–Abr)", "shrink": 0.84})
    ax.set_title("A) Campo base del satélite ganador zonal (Dic–Abr)")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # B) KED corregido (Dic-Abr)
    ax = axes[0, 1]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.9)
    ds_ked["precip_wet_season_dec_apr_mm"].plot(ax=ax, cmap="YlGnBu", vmin=0, vmax=750, add_colorbar=True, zorder=2,
                                                cbar_kwargs={"label": "Precipitación KED (mm, Dic–Abr)", "shrink": 0.84})
    ax.scatter(df_st["lon"], df_st["lat"], c="#dc2626", s=24, edgecolors="white", lw=0.5, zorder=7, label="Estaciones (n=31)")
    ax.legend(loc="lower left", fontsize=7.8, frameon=True)
    ax.set_title("B) Estimación integrada KED / Residual Kriging (Dic–Abr)")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("")

    # C) Incertidumbre sigma_KED
    ax = axes[1, 0]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_color="#e2e8f0", basin_lw=0.85)
    ds_ked["uncertainty_wet_season_std_mm"].plot(ax=ax, cmap="magma_r", vmin=4, vmax=28, add_colorbar=True, zorder=2,
                                                 cbar_kwargs={"label": "Error estándar σ_KED (mm/mes)", "shrink": 0.84})
    ax.scatter(df_st["lon"], df_st["lat"], c="#22c55e", marker="^", s=30, edgecolors="#0f172a", lw=0.5, zorder=7, label="Estaciones")
    ax.legend(loc="lower left", fontsize=7.8, frameon=True)
    ax.set_title("C) Incertidumbre espacial σ_KED en temporada húmeda")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # D) Distancia a estación más cercana y sombra instrumental
    ax = axes[1, 1]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.9)
    ds_ked["distance_to_nearest_station_km"].plot(ax=ax, cmap="OrRd", vmin=0, vmax=65, add_colorbar=True, zorder=2,
                                                  cbar_kwargs={"label": "Distancia a estación más cercana (km)", "shrink": 0.84})
    # Contorno sombra instrumental (>4,000 m o >25 km)
    shad = ds_ked["instrumental_shadow_zone_mask"].values
    lon_g, lat_g = np.meshgrid(ds_ked.lon.values, ds_ked.lat.values)
    ax.contourf(lon_g, lat_g, np.where(shad > 0.5, 1.0, np.nan), levels=[0.5, 1.5],
                colors=["none"], hatches=["///"], zorder=3)
    ax.scatter(df_st["lon"], df_st["lat"], c="#0f172a", s=22, edgecolors="white", lw=0.5, zorder=7)
    ax.legend(handles=[mpatches.Patch(facecolor="none", edgecolor="#334155", hatch="///",
                                      label="Sombra instrumental (>4,000 m o ≥25 km)")],
              loc="lower left", fontsize=7.5, frameon=True)
    ax.set_title("D) Distancia a estaciones y sombra instrumental")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("")

    fig.suptitle("Integración geoestadística KED, incertidumbre espacial (σ_KED) y sombra instrumental",
                 fontsize=12.6, fontweight="bold")
    p = OUT_FIGS / "fig08_ked_integracion_e_incertidumbre.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig09_monthly_climatology_12(gdf_reg, gdf_prov, gdf_basins, ds_ked):
    months = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
              "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
    fig, axes = plt.subplots(3, 4, figsize=(15.0, 10.6), constrained_layout=True)
    vmax = 240.0
    for idx, (ax, m_name) in enumerate(zip(axes.flatten(), months)):
        plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.55)
        da = ds_ked["precip_ked_corrected_monthly_mm"].isel(month=idx).where(~np.isnan(ds_ked["elevation_m"]))
        im = da.plot(ax=ax, cmap="YlGnBu", vmin=0, vmax=vmax, add_colorbar=False, zorder=2)
        m_val = float(da.mean(skipna=True).values)
        ax.set_title(f"{m_name} (media: {m_val:.1f} mm)", fontsize=9.0)
        ax.set_xlabel("")
        ax.set_ylabel("")
        ax.set_xticks([])
        ax.set_yticks([])

    cbar = fig.colorbar(im, ax=axes, orientation="horizontal", fraction=0.028, pad=0.025, shrink=0.55)
    cbar.set_label("Precipitación mensual estimada KED (mm/mes)", fontsize=9.2, fontweight="bold")
    fig.suptitle("Climatología mensual corregida mediante KED (promedio 2020–2026, mm/mes)",
                 fontsize=12.6, fontweight="bold")
    p = OUT_FIGS / "fig09_climatologia_mensual_ked_12m.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_fig10_monthly_sigma_and_diff(gdf_reg, gdf_prov, gdf_basins, ds_ked):
    months = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Set", "Oct", "Nov", "Dic"]
    df_clim = pd.read_csv(TABLES_DIR / "extra_climatologia_mensual_grilla.csv")
    fig, axes = plt.subplots(1, 3, figsize=(15.4, 4.9), constrained_layout=True)

    # Panel A: Ciclo anual regional (Sat Base vs KED + banda +/- sigma)
    ax = axes[0]
    mx = np.arange(1, 13)
    ax.plot(mx, df_clim["sat_base_mm_mes"], marker="s", lw=2.0, color=PROD_COLORS["chirps_v2"], label="Satélite base zonal")
    ax.plot(mx, df_clim["ked_mm_mes"], marker="o", lw=2.2, color="#0f766e", label="KED corregido")
    lo = np.maximum(0, df_clim["ked_mm_mes"] - df_clim["sigma_ked_mm_mes"])
    hi = df_clim["ked_mm_mes"] + df_clim["sigma_ked_mm_mes"]
    ax.fill_between(mx, lo, hi, color="#0f766e", alpha=0.18, label="Banda ±1 σ_KED")
    ax.set_xticks(mx)
    ax.set_xticklabels(months, fontsize=8.0)
    ax.set_ylabel("Precipitación media regional (mm/mes)")
    ax.set_title("A) Ciclo anual: base satelital vs. KED (±σ)")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7.6, frameon=True, loc="upper right")

    # Panel B: Diferencia KED - Satélite Base (Marzo, pico húmedo)
    ax = axes[1]
    plot_borders(ax, gdf_reg, gdf_prov, gdf_basins, basin_lw=0.8)
    diff_mar = (ds_ked["precip_ked_corrected_monthly_mm"].isel(month=2) - ds_ked["sat_base_monthly_mm"].isel(month=2)).where(~np.isnan(ds_ked["elevation_m"]))
    diff_mar.plot(ax=ax, cmap="RdBu", vmin=-60, vmax=120, add_colorbar=True, zorder=2,
                  cbar_kwargs={"label": "KED − Base (mm/mes)", "shrink": 0.84})
    ax.set_title("B) Corrección aplicada en marzo (pico húmedo)")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel C: Error estándar σ_KED en marzo vs julio (barras)
    ax = axes[2]
    ax.bar(mx, df_clim["sigma_ked_mm_mes"], color="#7c3aed", alpha=0.85, edgecolor="#1e293b", lw=0.4)
    for x_i, val in zip(mx, df_clim["sigma_ked_mm_mes"]):
        ax.text(x_i, val + 0.5, f"{val:.1f}", ha="center", fontsize=6.6, fontweight="bold")
    ax.set_xticks(mx)
    ax.set_xticklabels(months, fontsize=8.0)
    ax.set_ylim(0, 31)
    ax.set_ylabel("Error estándar medio σ_KED (mm/mes)")
    ax.set_title("C) Estacionalidad de la incertidumbre σ_KED")
    ax.grid(axis="y", alpha=0.3)

    fig.suptitle("Ciclo anual corregido, ajuste espacial respecto al satélite base e incertidumbre mensual",
                 fontsize=12.2, fontweight="bold")
    p = OUT_FIGS / "fig10_ciclo_anual_e_incertidumbre.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def main():
    gdf_reg = gpd.read_file(REGIONES_CONTENEDORAS_SHP).to_crs("EPSG:4326")
    gdf_prov = gpd.read_file(PROVINCIAS_CONTENEDORAS_SHP).to_crs("EPSG:4326")
    gdf_basins = gpd.read_file(CUENCAS_7UH_GPKG).to_crs("EPSG:4326")
    ds_ked = xr.open_dataset(RASTERS_DIR / "ana_lima_ked_corrected_and_uncertainty_2020_2026.nc")
    df_monthly = pd.read_csv(DATA_PROC_DIR / "native_monthly_station_satellite_2020_2026.csv")
    df_st = df_monthly[["station_code", "station_name", "lat", "lon", "elevation", "altitudinal_zone"]].drop_duplicates("station_code")

    fns = [
        ("fig01", lambda: make_fig01_context(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_st)),
        ("fig02", lambda: make_fig02_native_spatial(gdf_reg, gdf_prov, gdf_basins, df_monthly)),
        ("fig03", make_fig03_assignment_sensitivity),
        ("fig04", make_fig04_temporal_and_daily),
        ("fig05", make_fig05_stratifications),
        ("fig06", make_fig06_bias_vs_altitude),
        ("fig07", lambda: make_fig07_zonal_recommendation_fixed(gdf_reg, gdf_prov, gdf_basins, ds_ked)),
        ("fig08", lambda: make_fig08_ked_and_uncertainty(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_st)),
        ("fig09", lambda: make_fig09_monthly_climatology_12(gdf_reg, gdf_prov, gdf_basins, ds_ked)),
        ("fig10", lambda: make_fig10_monthly_sigma_and_diff(gdf_reg, gdf_prov, gdf_basins, ds_ked)),
    ]
    for name, fn in fns:
        out = fn()
        print(f"[OK] {name}: {out.name} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
