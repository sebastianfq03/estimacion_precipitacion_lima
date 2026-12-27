"""
Script de Preparación y Generación de Figuras de Alta Calidad para el Artículo Científico UNI
Genera todas las figuras individuales y compuestas requeridas en la Tabla B1.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import xarray as xr
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap, BoundaryNorm
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))
from config.settings import (
    FIGURES_DIR,
    REGIONES_CONTENEDORAS_GPKG,
    PROVINCIAS_CONTENEDORAS_GPKG,
    CUENCAS_7UH_GPKG,
    RASTERS_DIR,
    TABLES_DIR,
)
from src.phase5_generate_cartography_and_report import _plot_regional_backdrop_and_borders

OUT_DIR = PROJECT_ROOT / "reports" / "paper_figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def prepare_all():
    print("Iniciando preparación de figuras para el artículo...")

    # 1. Fig 1 Completa
    im1 = Image.open(FIGURES_DIR / "fig01_contexto_cuencas_dem_estaciones_nativas.png")
    im1.save(OUT_DIR / "fig01_complete.png")
    print("1. Fig 01 Completa guardada.")

    # 2. Fig 2 Completa
    im2 = Image.open(FIGURES_DIR / "fig02_comparativa_escala_nativa_vs_estaciones.png")
    im2.save(OUT_DIR / "fig02_complete.png")
    print("2. Fig 02 Completa guardada.")

    # 3. Fig 3 Completa
    im3 = Image.open(FIGURES_DIR / "fig03_desempeno_diario_pod_far_csi_costa.png")
    im3.save(OUT_DIR / "fig03_complete.png")
    print("3. Fig 03 Completa guardada.")

    # 4. Generación Vectorial Dedicada de Fig 4 (Paneles A, B y C individuales e impecables)
    df_method_comp = pd.read_csv(TABLES_DIR / "fase1_comparativa_metodos_asignacion_pixel_estacion.csv")
    df_monthly_zone = pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_piso_altitudinal.csv")
    df_monthly_basin = pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_cuenca.csv")

    colors_prod = {
        "chirps_v2": "#1f77b4",
        "gpm_imerg": "#2ca02c",
        "persiann_cdr": "#d62728",
        "pisco_v3": "#7f7f7f",
    }
    labels_short = {
        "chirps_v2": "CHIRPS v2.0 (0.05°)",
        "gpm_imerg": "GPM IMERG V07 (0.10°)",
        "persiann_cdr": "PERSIANN-CDR (0.25°)",
        "pisco_v3": "PISCOp v3.0 (0.10°)",
    }

    # Panel 4A: Sensibilidad de asignación
    fig, ax = plt.subplots(figsize=(6.2, 4.4), constrained_layout=True)
    prods_order = ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]
    x_m = np.arange(len(prods_order))
    w_m = 0.25
    method_styles = [
        ("1_Vecino_Mas_Cercano (Nearest Neighbor)", "Vecino más Cercano (1 Nodo)", "#95a5a6"),
        ("2_Interpolacion_Bilineal (4 Nodos Nativos)", "Bilineal Sub-Píxel (4 Nodos)", "#3498db"),
        ("3_Hibrido_Bilineal_Topografico (Kernel 3x3 DEM - Oficial)", "Híbrido Bilineal-Topográfico (Oficial)", "#2ecc71"),
    ]
    for idx_m, (m_code, m_lbl, m_col) in enumerate(method_styles):
        sub_mc = df_method_comp[df_method_comp["extraction_method_code"] == m_code].set_index("product").loc[prods_order]
        bars = ax.bar(x_m + (idx_m - 1) * w_m, sub_mc["monthly_KGE"], width=w_m, color=m_col, edgecolor="black", lw=0.6, label=m_lbl)
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.2f}", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x_m)
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(0.10°)"], fontweight="bold", fontsize=8.5)
    ax.set_ylim(0.35, 0.98)
    ax.set_ylabel("Eficiencia Mensual Regional (KGE)", fontweight="bold", fontsize=9.2)
    ax.set_title("Sensibilidad de Asignación: KGE Mensual por Método", fontweight="bold", fontsize=10.2)
    ax.legend(loc="upper left", fontsize=7.8, frameon=True)
    ax.grid(axis="y", alpha=0.3)
    fig.savefig(OUT_DIR / "fig04_panel_a.png", dpi=300)
    plt.close(fig)

    # Panel 4B: Inversión del sesgo altitudinal
    fig, ax = plt.subplots(figsize=(6.2, 4.4), constrained_layout=True)
    sub_z = df_monthly_zone[df_monthly_zone["altitudinal_zone_id"] > 0]
    elev_mid = [400, 1550, 3150, 4450]
    for prod in ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]:
        pbias_vals = [
            sub_z[(sub_z["altitudinal_zone_id"] == z) & (sub_z["product"] == prod)]["PBIAS_pct"].values[0]
            for z in [1, 2, 3, 4]
        ]
        ax.plot(elev_mid, pbias_vals, marker="o", linewidth=2.0, markersize=6.5, color=colors_prod[prod], label=labels_short[prod])
    ax.axhline(0.0, color="black", linestyle="--", linewidth=1.1)
    ax.axhspan(-15, 15, color="#2ecc71", alpha=0.12, label="Banda Óptima (±15% PBIAS)")
    ax.set_xticks(elev_mid)
    ax.set_xticklabels(["Chala\n(~400m)", "Yunga\n(~1550m)", "Quechua\n(~3150m)", "Puna\n(~4450m)"], fontweight="bold", fontsize=8.5)
    ax.set_ylabel("Porcentaje de Sesgo Relativo PBIAS (%)", fontweight="bold", fontsize=9.2)
    ax.set_title("Inversión del Sesgo Satelital con la Altitud", fontweight="bold", fontsize=10.2)
    ax.legend(loc="upper right", fontsize=7.8, frameon=True)
    ax.grid(True, alpha=0.3)
    fig.savefig(OUT_DIR / "fig04_panel_b.png", dpi=300)
    plt.close(fig)

    # Panel 4C: Matriz de calor de KGE por Cuenca
    fig, ax = plt.subplots(figsize=(6.2, 4.4), constrained_layout=True)
    piv_kge = df_monthly_basin.pivot(index="basin_code", columns="product", values="KGE")[
        ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]
    ].sort_index()
    basin_labels = [
        df_monthly_basin[df_monthly_basin["basin_code"] == bc]["basin_name"].iloc[0].replace("Cuenca ", "")
        for bc in piv_kge.index
    ]
    im = ax.imshow(piv_kge.values, cmap="RdYlGn", vmin=0.10, vmax=0.92, aspect="auto")
    ax.set_xticks(range(4))
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(0.10°)"], fontweight="bold", fontsize=8.5)
    ax.set_yticks(range(len(basin_labels)))
    ax.set_yticklabels(basin_labels, fontweight="bold", fontsize=8.5)
    for i in range(len(basin_labels)):
        for j in range(4):
            val = piv_kge.values[i, j]
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontweight="bold",
                    color="white" if val < 0.35 or val > 0.82 else "black", fontsize=8.5)
    cbar = plt.colorbar(im, ax=ax, shrink=0.88)
    cbar.set_label("KGE Mensual", fontsize=8.5, fontweight="bold")
    ax.set_title("Matriz de Eficiencia KGE por Cuenca Hidrográfica", fontweight="bold", fontsize=10.2)
    fig.savefig(OUT_DIR / "fig04_panel_c.png", dpi=300)
    plt.close(fig)
    print("4. Fig 04 Paneles A, B y C individuales generados con éxito.")

    # 5. Fig 5: Generar versión corregida (CHIRPS en Puna)
    gdf_reg = gpd.read_file(REGIONES_CONTENEDORAS_GPKG)
    gdf_prov = gpd.read_file(PROVINCIAS_CONTENEDORAS_GPKG)
    gdf_basins = gpd.read_file(CUENCAS_7UH_GPKG)
    ds_ked = xr.open_dataset(RASTERS_DIR / "ana_lima_ked_corrected_and_uncertainty_2020_2026.nc")
    df_master_basin = pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_por_cuenca_ana.csv")

    fig, axes = plt.subplots(1, 2, figsize=(16.0, 6.8), constrained_layout=True)
    cmap_win = ListedColormap(["#1f77b4", "#2ca02c"])
    norm_win = BoundaryNorm([0.5, 1.5, 2.5], cmap_win.N)

    # Panel A
    ax = axes[0]
    _plot_regional_backdrop_and_borders(ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True)
    ds_ked["winner_satellite_code"].plot(ax=ax, cmap=cmap_win, norm=norm_win, add_colorbar=False, zorder=2)
    for _, r in gdf_basins.iterrows():
        c = r.geometry.centroid
        b_code = int(r["basin_code"])
        row_b = df_master_basin[df_master_basin["basin_code"] == b_code].iloc[0]
        win_sat = row_b["satelite_ganador_mensual"].upper().replace("_V2", "").replace("GPM_", "")
        kge_sat = row_b["satelite_kge_mensual"]
        ax.text(c.x, c.y, f"{r['basin_name'].replace('Cuenca ', '')}\n[{win_sat}: KGE={kge_sat:.2f}]",
                fontsize=7.8, fontweight="bold", ha="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.86, ec="black", lw=0.6))
    patches_a = [
        mpatches.Patch(color="#1f77b4", label="CHIRPS v2.0 (0.05°) — Ganador en Quechua/Suni, Puna (>4,000m) y Cuencas Centrales"),
        mpatches.Patch(color="#2ca02c", label="NASA GPM IMERG V07 (0.10°) — Ganador en Yunga Fluvial (800–2,300m)"),
        mpatches.Patch(edgecolor="#0f172a", facecolor="none", lw=1.3, label="7 Cuencas Hidrográficas ANA"),
        mpatches.Patch(edgecolor="#475569", facecolor="none", ls=":", lw=1.0, label="Provincias de Lima y Regiones"),
    ]
    ax.legend(handles=patches_a, loc="lower left", fontsize=8.0, frameon=True, title="Satélite Recomendado (Mensual)")
    ax.set_title("A) Zonificación Regional del Satélite Ganador — Balance Hídrico (Mensual)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel B
    ax = axes[1]
    _plot_regional_backdrop_and_borders(ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True)
    daily_win_grid = np.where(
        np.isin(ds_ked["altitudinal_zone"].values, [2.0, 3.0]), 2.0,
        np.where(~np.isnan(ds_ked["altitudinal_zone"].values), 1.0, np.nan)
    )
    da_daily_win = xr.DataArray(daily_win_grid, coords={"lat": ds_ked.lat, "lon": ds_ked.lon}, dims=("lat", "lon"))
    da_daily_win.plot(ax=ax, cmap=cmap_win, norm=norm_win, add_colorbar=False, zorder=2)
    for _, r in gdf_basins.iterrows():
        c = r.geometry.centroid
        b_code = int(r["basin_code"])
        row_b = df_master_basin[df_master_basin["basin_code"] == b_code].iloc[0]
        win_d = row_b["satelite_ganador_diario_huaicos"].upper().replace("_V2", "").replace("GPM_", "")
        csi_d = row_b["satelite_csi_diario"]
        ax.text(c.x, c.y, f"{r['basin_name'].replace('Cuenca ', '')}\n[{win_d}: CSI={csi_d:.2f}]",
                fontsize=7.8, fontweight="bold", ha="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.86, ec="black", lw=0.6))
    patches_b = [
        mpatches.Patch(color="#2ca02c", label="GPM IMERG V07 (0.10° UTC-5) — Máxima Detección en Yunga y Quechua"),
        mpatches.Patch(color="#1f77b4", label="CHIRPS v2.0 (0.05°) — Menor Falsa Alarma en Estiaje Costero y Puna >4,000m"),
        mpatches.Patch(edgecolor="#0f172a", facecolor="none", lw=1.3, label="7 Cuencas Hidrográficas ANA"),
    ]
    ax.legend(handles=patches_b, loc="lower left", fontsize=8.0, frameon=True, title="Satélite Recomendado (Diario/Huaicos)")
    ax.set_title("B) Zonificación Regional del Satélite Ganador — Alerta de Huaicos (Diaria)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    fig.suptitle("Mapa Oficial de Recomendación Zonal de la ANA sobre las Regiones, Provincias y 7 Cuencas Hidrográficas",
                 fontsize=13.2, fontweight="bold")

    out_p5 = OUT_DIR / "fig05_complete.png"
    fig.savefig(out_p5, dpi=300)
    plt.close(fig)
    print("5. Fig 05 Completa Corregida guardada.")

    # 6. Fig 6: Paneles A-B y C-D
    im6 = Image.open(FIGURES_DIR / "fig06_integracion_ked_precipitacion_e_incertidumbre.png")
    w6, h6 = im6.size
    p6_ab = im6.crop((0, 80, w6, 1930))
    p6_ab.save(OUT_DIR / "fig06_panels_ab.png")
    p6_cd = im6.crop((0, 1930, w6, h6 - 20))
    p6_cd.save(OUT_DIR / "fig06_panels_cd.png")
    print("6. Fig 06 Paneles A-B y C-D guardados.")
    print("¡Todas las figuras preparadas exitosamente en:", OUT_DIR)

if __name__ == "__main__":
    prepare_all()
