r"""
FASE 5: PRODUCTOS CARTOGRÁFICOS EN ALTA RESOLUCIÓN (300 DPI) SOBRE SHAPEFILES REGIONALES
----------------------------------------------------------------------------------------
Genera las 6 figuras científicas y operativas requeridas por la Autoridad Nacional del Agua (ANA),
utilizando explícitamente los Shapefiles Oficiales de las Regiones y Provincias que contienen a las
7 cuencas hidrográficas (`regiones_contenedoras_cuencas_lima.shp` y `provincias_contenedoras_cuencas_lima.shp`)
en superposición con las 7 Unidades Hidrográficas (`cuencas_lima_7uh.gpkg`):

  1. `fig01_contexto_cuencas_dem_estaciones_nativas.png`:
     Mapa hipsométrico sobre las Regiones y Provincias contenedoras (Lima Región [9 provincias],
     Lima Metropolitana, Callao y cabeceras en Junín/Pasco), 7 Cuencas ANA, 4 pisos altitudinales y
     demostración del Kernel Híbrido Bilineal-Topográfico 3x3 frente a Vecino más Cercano en escalas nativas.
  2. `fig02_comparativa_escala_nativa_vs_estaciones.png`:
     Mapas comparativos en resolución nativa estricta (CHIRPS 0.05°, IMERG 0.10°, PERSIANN 0.25°, PISCOp 0.10°)
     recortados al dominio regional de los shapefiles y superpuestos con observaciones terrestres.
  3. `fig03_desempeno_diario_pod_far_csi_costa.png`:
     Evaluación categórica diaria (POD, FAR, CSI, FBIAS) por piso altitudinal y diagnóstico del falso
     positivo por estratocúmulos costeros en la Chala (0-800 m).
  4. `fig04_desempeno_mensual_kge_sesgo_altitudinal.png`:
     Comparativa de sensibilidad metodológica (Vecino Cercano vs. Bilineal vs. Híbrido Topográfico),
     Eficiencia de Kling-Gupta (KGE), curva de sesgo altitudinal (PBIAS %) y matriz por cuenca.
  5. `fig05_mapa_recomendacion_zonal_ana.png`:
     Mapa oficial de recomendación zonal sobre el dominio regional y las 7 cuencas ANA: Satélite óptimo
     para Gestión Hídrica (Mensual) y Alerta de Huaicos (Diaria).
  6. `fig06_integracion_ked_precipitacion_e_incertidumbre.png`:
     Mapa de precipitación corregida mediante Residual Kriging / KED en toda la Región junto con el
     mapa de incertidumbre espacial ($\sigma_{\text{KED}}$) y zonas de sombra instrumental (>4,000 m).
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import xarray as xr
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
import matplotlib.patches as mpatches
from shapely import contains_xy

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import (
    DATA_PROC_DIR,
    TABLES_DIR,
    FIGURES_DIR,
    RASTERS_DIR,
    CUENCAS_7UH_GPKG,
    REGIONES_CONTENEDORAS_SHP,
    PROVINCIAS_CONTENEDORAS_SHP,
)
from src.phase1_ingest_qc_native_extraction import build_strictly_native_satellite_grids

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.size"] = 10


def _plot_regional_backdrop_and_borders(
    ax: plt.Axes,
    gdf_reg: gpd.GeoDataFrame,
    gdf_prov: gpd.GeoDataFrame,
    gdf_basins: gpd.GeoDataFrame,
    show_prov_labels: bool = False,
    show_neighbor_labels: bool = True,
    basin_edge_color: str = "#0f172a",
    basin_lw: float = 1.25,
) -> None:
    """
    Dibuja sobre cualquier eje cartográfico:
      1. Las regiones vecinas (Áncash, Huánuco, Pasco, Junín, Huancavelica, Ica) como fondo de contexto.
      2. Las divisiones provinciales de Lima Región (9 provincias), Lima Metropolitana y Callao.
      3. El contorno exterior de las Regiones contenedoras y las 7 Cuencas Hidrográficas de la ANA.
    """
    neighbors = gdf_reg[gdf_reg["core_lima"] == 0]
    core_reg = gdf_reg[gdf_reg["core_lima"] == 1]
    lima_provs = gdf_prov[gdf_prov["lima_dom"] == 1]

    # Fondo suave de regiones limítrofes
    neighbors.plot(ax=ax, facecolor="#f1f5f9", edgecolor="#94a3b8", linewidth=0.7, linestyle="--", zorder=1)
    # Divisiones provinciales internas de la Región Lima
    lima_provs.boundary.plot(ax=ax, color="#475569", linewidth=0.65, linestyle=":", alpha=0.85, zorder=3)
    # Contorno exterior de la Región Lima + Callao
    core_reg.boundary.plot(ax=ax, color="#1e293b", linewidth=1.35, zorder=4)
    # Contorno de las 7 Cuencas Hidrográficas de la ANA
    gdf_basins.boundary.plot(ax=ax, color=basin_edge_color, linewidth=basin_lw, zorder=5)

    if show_neighbor_labels:
        neighbor_positions = {
            "Ancash": (-77.45, -10.33, "REG. ÁNCASH"),
            "Huánuco": (-76.45, -10.28, "REG. HUÁNUCO"),
            "Pasco": (-75.88, -10.58, "REG. PASCO"),
            "Junín": (-75.62, -11.55, "REG. JUNÍN"),
            "Huancavelica": (-75.48, -12.82, "REG. HUANCAVELICA"),
            "Ica": (-75.88, -13.38, "REG. ICA"),
        }
        for k_name, (lx, ly, txt) in neighbor_positions.items():
            ax.text(
                lx, ly, txt, fontsize=6.8, color="#475569", fontweight="bold",
                ha="center", va="center", alpha=0.85, zorder=2
            )

    if show_prov_labels:
        for _, pr in lima_provs.iterrows():
            c = pr.geometry.representative_point()
            pname = str(pr["NAME_2"])
            ax.text(
                c.x, c.y, pname, fontsize=6.8, color="#1e293b", fontweight="bold",
                ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", alpha=0.68, ec="none")
            )

    ax.set_xlim(-77.95, -75.35)
    ax.set_ylim(-13.45, -10.22)


def plot_fig01_context_and_native_footprints(
    gdf_reg: gpd.GeoDataFrame,
    gdf_prov: gpd.GeoDataFrame,
    gdf_basins: gpd.GeoDataFrame,
    ds_ked: xr.Dataset,
    df_qc: pd.DataFrame,
) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(19.2, 6.5), constrained_layout=True)

    # Panel A: Relieve SRTM sobre las Regiones/Provincias Contenedoras y las 7 Cuencas ANA
    ax = axes[0]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=True, show_neighbor_labels=True
    )
    ds_ked["elevation_m"].plot(
        ax=ax, cmap="terrain", vmin=0, vmax=5200, add_colorbar=True, zorder=2,
        cbar_kwargs={"label": "Elevación SRTM (m s.n.m.)", "shrink": 0.84}
    )
    ax.scatter(
        df_qc["lon"], df_qc["lat"], c=df_qc["mean_monthly_precip_mm"],
        cmap="YlGnBu", s=52, edgecolors="black", linewidth=0.8, zorder=7,
        label=f"Estaciones QC Validadas (n={len(df_qc)})"
    )
    for _, r in gdf_basins.iterrows():
        c = r.geometry.centroid
        ax.text(
            c.x, c.y, r["basin_name"].replace("Cuenca ", "UH "), fontsize=7.6, fontweight="bold",
            color="#0f172a", ha="center", zorder=8,
            bbox=dict(boxstyle="round,pad=0.15", fc="#e0f2fe", alpha=0.85, ec="#0369a1", lw=0.6)
        )
    ax.set_title("A) Regiones/Provincias Contenedoras, 7 Cuencas ANA y DEM", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")
    ax.legend(loc="lower left", fontsize=8.2, frameon=True)

    # Panel B: Estratificación Fisiográfica (4 Pisos Altitudinales) en toda la Región Lima y Cuencas
    ax = axes[1]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True
    )
    cmap_zones = ListedColormap(["#f4d03f", "#e67e22", "#27ae60", "#2980b9"])
    norm_zones = BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5], cmap_zones.N)
    ds_ked["altitudinal_zone"].plot(
        ax=ax, cmap=cmap_zones, norm=norm_zones, add_colorbar=False, zorder=2
    )
    ax.scatter(df_qc["lon"], df_qc["lat"], color="red", marker="^", s=38, edgecolors="white", lw=0.6, zorder=7)
    patches = [
        mpatches.Patch(color="#f4d03f", label="1. Chala / Costa (0–800 m)"),
        mpatches.Patch(color="#e67e22", label="2. Yunga Fluvial (800–2,300 m)"),
        mpatches.Patch(color="#27ae60", label="3. Quechua / Suni (2,300–4,000 m)"),
        mpatches.Patch(color="#2980b9", label="4. Puna / Jalca (>4,000 m)"),
        mpatches.Patch(edgecolor="#0f172a", facecolor="none", lw=1.3, label="Límite 7 Cuencas ANA"),
        mpatches.Patch(edgecolor="#475569", facecolor="none", ls=":", lw=1.0, label="Límites Provinciales (INEI/GADM)"),
    ]
    ax.legend(handles=patches, loc="lower left", fontsize=7.8, frameon=True, title="Zonificación Regional y Cuencas")
    ax.set_title("B) Pisos Altitudinales en la Región Lima y Cuencas Contenidas", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel C: Asignación Píxel-a-Estación Híbrida (Bilineal + Kernel Topográfico 3x3 en Grillas Nativas)
    ax = axes[2]
    ax.set_xlim(-77.15, -76.05)
    ax.set_ylim(-12.25, -11.35)
    ds_ked["elevation_m"].sel(lon=slice(-77.15, -76.05), lat=slice(-12.25, -11.35)).plot(
        ax=ax, cmap="terrain", alpha=0.42, add_colorbar=False
    )
    gdf_prov.boundary.plot(ax=ax, color="#475569", linewidth=0.9, linestyle=":")
    gdf_basins.boundary.plot(ax=ax, color="#0f172a", linewidth=1.4)

    for x in np.arange(-77.25, -76.0, 0.25):
        ax.axvline(x, color="#c0392b", linestyle="--", linewidth=1.15, alpha=0.8)
    for y in np.arange(-12.25, -11.25, 0.25):
        ax.axhline(y, color="#c0392b", linestyle="--", linewidth=1.15, alpha=0.8)

    for x in np.arange(-77.20, -76.0, 0.10):
        ax.axvline(x, color="#2980b9", linestyle=":", linewidth=0.9, alpha=0.7)
    for y in np.arange(-12.20, -11.30, 0.10):
        ax.axhline(y, color="#2980b9", linestyle=":", linewidth=0.9, alpha=0.7)

    for x in np.arange(-77.15, -76.0, 0.05):
        ax.axvline(x, color="#27ae60", linestyle="-", linewidth=0.35, alpha=0.45)
    for y in np.arange(-12.25, -11.35, 0.05):
        ax.axhline(y, color="#27ae60", linestyle="-", linewidth=0.35, alpha=0.45)

    sub_st = df_qc[
        (df_qc["lon"] >= -77.15) & (df_qc["lon"] <= -76.05)
        & (df_qc["lat"] >= -12.25) & (df_qc["lat"] <= -11.35)
    ]
    # Dibujar huella de soporte del Kernel Bilineal-Topográfico alrededor de las estaciones
    for _, sr in sub_st.iterrows():
        circ = plt.Circle(
            (sr["lon"], sr["lat"]), 0.055, edgecolor="#f39c12", facecolor="#f1c40f",
            alpha=0.22, lw=1.1, zorder=5
        )
        ax.add_patch(circ)
        ax.text(sr["lon"] + 0.015, sr["lat"] + 0.01, sr["station_name"][:10], fontsize=7.2, fontweight="bold", zorder=8)

    ax.scatter(sub_st["lon"], sub_st["lat"], color="gold", edgecolors="black", s=65, zorder=7, label="Estación Terrestre")
    grid_handles = [
        mpatches.Patch(edgecolor="#27ae60", facecolor="none", label="CHIRPS Nativo 0.05° (~5.5 km)"),
        mpatches.Patch(edgecolor="#2980b9", facecolor="none", label="IMERG / PISCO Nativo 0.10° (~11.1 km)"),
        mpatches.Patch(edgecolor="#c0392b", facecolor="none", label="PERSIANN Nativo 0.25° (~27.8 km)"),
        mpatches.Patch(edgecolor="#f39c12", facecolor="#f1c40f", alpha=0.35, label="Kernel Híbrido Bilineal-DEM (3x3)"),
    ]
    ax.legend(handles=grid_handles, loc="lower left", fontsize=7.8, frameon=True, title="Soporte Nativo y Kernel")
    ax.set_title("C) Asignación Bilineal-Topográfica en Grillas Nativas (Zoom Rímac)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    fig.suptitle(
        "Marco Cartográfico por Regiones y Provincias Contenedoras (INEI/GADM), 7 Cuencas ANA y Grillas Nativas (2020–2026)",
        fontsize=13.2, fontweight="bold"
    )
    out_path = FIGURES_DIR / "fig01_contexto_cuencas_dem_estaciones_nativas.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_fig02_native_grids_vs_stations(
    gdf_reg: gpd.GeoDataFrame,
    gdf_prov: gpd.GeoDataFrame,
    gdf_basins: gpd.GeoDataFrame,
    native_grids: dict[str, xr.Dataset],
    df_monthly: pd.DataFrame,
) -> Path:
    """
    Grafica los 4 productos estrictamente en su resolución espacial nativa (0.05°, 0.10°, 0.25°, 0.10°)
    recortados al polígono de las Regiones que contienen a las 7 cuencas (Lima Región + Lima Metropolitana
    + Callao + cabeceras divisorias), superponiendo límites provinciales, cuencas y estaciones.
    """
    fig, axes = plt.subplots(1, 4, figsize=(20.2, 6.0), constrained_layout=True)

    st_ann = (
        df_monthly.groupby(["station_code", "station_name", "lat", "lon"], as_index=False)["obs_month_mm"]
        .mean()
    )
    st_ann["obs_annual_mm"] = st_ann["obs_month_mm"] * 12.0

    # Polígono de las Regiones contenedoras para recortar cada grilla nativa en su propia escala
    core_geom = gdf_reg[gdf_reg["core_lima"] == 1].union_all().union(gdf_basins.union_all())

    panels = [
        ("chirps_v2", "A) CHIRPS v2.0 Nativo\n(0.05° / ~5.5 km — Grilla Original)"),
        ("gpm_imerg", "B) NASA GPM IMERG V07 Nativo\n(0.10° / ~11.1 km — Grilla Original)"),
        ("persiann_cdr", "C) NOAA PERSIANN-CDR Nativo\n(0.25° / ~27.8 km — Grilla Original)"),
        ("pisco_v3", "D) PISCOp v3.0 SENAMHI Nativo\n(0.10° / ~11.1 km — Benchmark)"),
    ]

    vmax = 950.0
    for ax, (prod_key, title) in zip(axes, panels):
        _plot_regional_backdrop_and_borders(
            ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True
        )
        ds_n = native_grids[prod_key]
        res_deg = float(ds_n.attrs["native_resolution_deg"])
        ann_native = ds_n["precip"].mean(dim="time", skipna=True) * 365.25

        # Recortar en la propia grilla nativa usando el polígono regional con tolerancia de medio píxel
        lon2d, lat2d = np.meshgrid(ds_n.lon.values, ds_n.lat.values)
        in_reg_nat = contains_xy(core_geom.buffer(0.45 * res_deg), lon2d, lat2d)
        ann_native = ann_native.where((~np.isnan(ds_n["elevation"])) & in_reg_nat)

        im = ann_native.plot(
            ax=ax, cmap="YlGnBu", vmin=0, vmax=vmax, add_colorbar=False, zorder=2
        )
        ax.scatter(
            st_ann["lon"], st_ann["lat"], c=st_ann["obs_annual_mm"],
            cmap="YlGnBu", vmin=0, vmax=vmax, s=50, edgecolors="red", linewidth=0.9, zorder=7,
            label="Estación Terrestre (Obs)"
        )
        ax.set_title(title, fontsize=10.2, fontweight="bold")
        ax.set_xlabel("Longitud (°)")
        ax.set_ylabel("Latitud (°)")
        ax.legend(loc="lower left", fontsize=7.8, frameon=True)

    cbar = fig.colorbar(im, ax=axes, orientation="vertical", fraction=0.018, pad=0.015)
    cbar.set_label("Precipitación Media Anual 2020–2026 (mm/año)", fontweight="bold")

    fig.suptitle(
        "Comparativa Espacial en Escala Nativa Estricta sobre las Regiones y Provincias Contenedoras vs. Estaciones Terrestres",
        fontsize=13.2, fontweight="bold"
    )
    out_path = FIGURES_DIR / "fig02_comparativa_escala_nativa_vs_estaciones.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_fig03_daily_categorical_and_coastal_fog(
    df_daily_zone: pd.DataFrame,
    df_coastal_fog: pd.DataFrame,
) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.8), constrained_layout=True)
    colors = {
        "chirps_v2": "#1f77b4",
        "gpm_imerg": "#2ca02c",
        "persiann_cdr": "#d62728",
        "pisco_v3": "#7f7f7f",
    }
    labels_short = {
        "chirps_v2": "CHIRPS (0.05°)",
        "gpm_imerg": "IMERG (0.10°)",
        "persiann_cdr": "PERSIANN (0.25°)",
        "pisco_v3": "PISCOp (0.10°)",
    }

    # Panel A: CSI en Lluvia Moderada (>= 1.0 mm/día) por Piso Altitudinal
    ax = axes[0]
    sub_mod = df_daily_zone[df_daily_zone["threshold_mm"] == 1.0]
    zones_short = ["Chala\n(0-800m)", "Yunga\n(800-2300m)", "Quechua\n(2300-4000m)", "Puna\n(>4000m)"]
    x = np.arange(4)
    w = 0.19
    for i, prod in enumerate(["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]):
        vals = [
            sub_mod[(sub_mod["altitudinal_zone_id"] == z) & (sub_mod["product"] == prod)]["CSI"].values[0]
            for z in [1, 2, 3, 4]
        ]
        ax.bar(x + (i - 1.5) * w, vals, width=w, color=colors[prod], label=labels_short[prod], edgecolor="black", lw=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(zones_short, fontweight="bold")
    ax.set_ylabel("Índice de Éxito Crítico (CSI)")
    ax.set_ylim(0, 0.85)
    ax.set_title("A) Desempeño Diario CSI (Umbral >= 1.0 mm/día)", fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=True, fontsize=8.5)

    # Panel B: POD vs FAR en Eventos Extremos / Activación de Quebradas (P90 Zonal)
    ax = axes[1]
    sub_p90 = df_daily_zone[df_daily_zone["threshold_label"].str.startswith("4_P90")]
    markers_z = {1: "o", 2: "s", 3: "^", 4: "D"}
    for _, row in sub_p90.iterrows():
        prod = row["product"]
        z_id = int(row["altitudinal_zone_id"])
        sr = 1.0 - row["FAR"]
        pod = row["POD"]
        ax.scatter(
            sr, pod, color=colors[prod], marker=markers_z[z_id], s=95,
            edgecolors="black", linewidth=0.8, zorder=4
        )
    sr_grid = np.linspace(0.05, 1.0, 100)
    pod_grid = np.linspace(0.05, 1.0, 100)
    SR, POD = np.meshgrid(sr_grid, pod_grid)
    CSI_grid = 1.0 / (1.0 / SR + 1.0 / POD - 1.0)
    cs = ax.contour(SR, POD, CSI_grid, levels=[0.2, 0.4, 0.6, 0.8], colors="grey", linestyles="--", linewidths=0.8)
    ax.clabel(cs, inline=True, fontsize=7.5, fmt="CSI=%.1f")
    ax.plot([0, 1], [0, 1], "k:", alpha=0.5, label="Sin Sesgo (FBIAS=1)")
    ax.set_xlim(0.0, 1.02)
    ax.set_ylim(0.0, 1.02)
    ax.set_xlabel("Razón de Éxito (1 - FAR)")
    ax.set_ylabel("Probabilidad de Detección (POD)")
    ax.set_title("B) Diagrama de Roebber en Eventos Extremos (P90)", fontweight="bold")
    ax.grid(True, alpha=0.25)

    z_handles = [
        plt.Line2D([0], [0], marker=markers_z[z], color="w", markerfacecolor="black", markersize=7, label=f"Piso {z}")
        for z in [1, 2, 3, 4]
    ]
    ax.legend(handles=z_handles, loc="lower left", fontsize=8, title="Piso Altitudinal", frameon=True)

    # Panel C: Diagnóstico Costero de Falsa Alarma por Estratocúmulos (Chala 0-800 m en Invierno)
    ax = axes[2]
    sub_fog = df_coastal_fog[
        (df_coastal_fog["period_regime"].str.startswith("INVIERNO"))
        & (df_coastal_fog["threshold_mm"] == 0.1)
    ].set_index("product").loc[["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]]

    x_p = np.arange(4)
    bars_far = ax.bar(x_p - 0.17, sub_fog["FAR"] * 100.0, width=0.34, color="#e74c3c", edgecolor="black", label="Tasa de Falsa Alarma FAR (%)")
    bars_freq = ax.bar(x_p + 0.17, sub_fog["sat_rainy_days_pct"], width=0.34, color="#3498db", edgecolor="black", label="% Días con Lluvia Satelital (>=0.1 mm)")
    obs_freq = float(sub_fog["obs_rainy_days_pct"].iloc[0])
    ax.axhline(obs_freq, color="black", linestyle="--", linewidth=1.4, label=f"Frecuencia Real Estaciones ({obs_freq:.1f}%)")

    for b in bars_far:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.5, f"{h:.1f}%", ha="center", fontsize=8, fontweight="bold")

    ax.set_xticks(x_p)
    ax.set_xticklabels([labels_short[p] for p in ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]], fontweight="bold", rotation=12)
    ax.set_ylabel("Porcentaje (%)")
    ax.set_ylim(0, 108)
    ax.set_title("C) Falsa Alarma por Estratocúmulos en Costa (May–Nov)", fontweight="bold")
    ax.legend(loc="upper left", fontsize=8, frameon=True)
    ax.grid(axis="y", alpha=0.3)

    fig.suptitle(
        "Evaluación Categórica Diaria (POD, FAR, CSI) y Diagnóstico del Sesgo Costero por Nubosidad Estratocumular",
        fontsize=13.5, fontweight="bold"
    )
    out_path = FIGURES_DIR / "fig03_desempeno_diario_pod_far_csi_costa.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_fig04_monthly_kge_and_altitudinal_bias(
    df_monthly_zone: pd.DataFrame,
    df_monthly_basin: pd.DataFrame,
    df_method_comp: pd.DataFrame,
) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(19.0, 5.8), constrained_layout=True)
    colors = {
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

    # Panel A: Sensibilidad Metodológica — Vecino Cercano vs. Bilineal vs. Híbrido Bilineal-Topográfico
    ax = axes[0]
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
            ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.2f}", ha="center", fontsize=7.3, fontweight="bold")
    ax.set_xticks(x_m)
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(0.10°)"], fontweight="bold")
    ax.set_ylim(0.35, 0.98)
    ax.set_ylabel("Eficiencia Mensual Regional (KGE)")
    ax.set_title("A) Mejora por Asignación Bilineal-Topográfica vs. Vecino Cercano", fontweight="bold")
    ax.legend(loc="upper left", fontsize=8, frameon=True)
    ax.grid(axis="y", alpha=0.3)

    # Panel B: Curva de Sesgo Relativo (PBIAS %) vs Piso Altitudinal
    ax = axes[1]
    sub_z = df_monthly_zone[df_monthly_zone["altitudinal_zone_id"] > 0]
    elev_mid = [400, 1550, 3150, 4450]
    for prod in ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]:
        pbias_vals = [
            sub_z[(sub_z["altitudinal_zone_id"] == z) & (sub_z["product"] == prod)]["PBIAS_pct"].values[0]
            for z in [1, 2, 3, 4]
        ]
        ax.plot(elev_mid, pbias_vals, marker="o", linewidth=2.2, markersize=7, color=colors[prod], label=labels_short[prod])
    ax.axhline(0.0, color="black", linestyle="--", linewidth=1.2)
    ax.axhspan(-15, 15, color="#2ecc71", alpha=0.12, label="Banda Óptima (±15% PBIAS)")
    ax.set_xticks(elev_mid)
    ax.set_xticklabels(["Chala\n(~400m)", "Yunga\n(~1550m)", "Quechua\n(~3150m)", "Puna\n(~4450m)"], fontweight="bold")
    ax.set_ylabel("Porcentaje de Sesgo Relativo PBIAS (%)")
    ax.set_title("B) Inversión del Sesgo Satelital con la Altitud", fontweight="bold")
    ax.legend(loc="upper right", fontsize=8, frameon=True)
    ax.grid(True, alpha=0.3)

    # Panel C: Mapa de Calor de KGE Mensual en las 7 Cuencas Hidrográficas ANA
    ax = axes[2]
    piv_kge = df_monthly_basin.pivot(index="basin_code", columns="product", values="KGE")[
        ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]
    ].sort_index()
    basin_labels = [
        df_monthly_basin[df_monthly_basin["basin_code"] == bc]["basin_name"].iloc[0].replace("Cuenca ", "")
        for bc in piv_kge.index
    ]

    im = ax.imshow(piv_kge.values, cmap="RdYlGn", vmin=0.10, vmax=0.92, aspect="auto")
    ax.set_xticks(range(4))
    ax.set_xticklabels(["CHIRPS\n(0.05°)", "IMERG\n(0.10°)", "PERSIANN\n(0.25°)", "PISCOp\n(0.10°)"], fontweight="bold")
    ax.set_yticks(range(len(basin_labels)))
    ax.set_yticklabels(basin_labels, fontweight="bold")
    for i in range(len(basin_labels)):
        for j in range(4):
            val = piv_kge.values[i, j]
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontweight="bold",
                    color="white" if val < 0.35 or val > 0.82 else "black", fontsize=9.5)
    plt.colorbar(im, ax=ax, shrink=0.84, label="KGE Mensual")
    ax.set_title("C) Matriz de Eficiencia KGE por Cuenca Hidrográfica", fontweight="bold")

    fig.suptitle(
        "Sensibilidad de Asignación Píxel–Estación, Sesgo Altitudinal y Eficiencia Mensual KGE en Escala Nativa (2020–2026)",
        fontsize=13.2, fontweight="bold"
    )
    out_path = FIGURES_DIR / "fig04_desempeno_mensual_kge_sesgo_altitudinal.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_fig05_zonal_recommendation_map(
    gdf_reg: gpd.GeoDataFrame,
    gdf_prov: gpd.GeoDataFrame,
    gdf_basins: gpd.GeoDataFrame,
    ds_ked: xr.Dataset,
    df_master_zone: pd.DataFrame,
    df_master_basin: pd.DataFrame,
) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(16.0, 6.8), constrained_layout=True)

    cmap_win = ListedColormap(["#1f77b4", "#2ca02c"])
    norm_win = BoundaryNorm([0.5, 1.5, 2.5], cmap_win.N)

    # Panel A: Mapa de Satélite Puro Ganador por Zona Fisiográfica y Cuenca (Escala Mensual)
    ax = axes[0]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True
    )
    ds_ked["winner_satellite_code"].plot(ax=ax, cmap=cmap_win, norm=norm_win, add_colorbar=False, zorder=2)

    for _, r in gdf_basins.iterrows():
        c = r.geometry.centroid
        b_code = int(r["basin_code"])
        row_b = df_master_basin[df_master_basin["basin_code"] == b_code].iloc[0]
        win_sat = row_b["satelite_ganador_mensual"].upper().replace("_V2", "").replace("GPM_", "")
        kge_sat = row_b["satelite_kge_mensual"]
        ax.text(
            c.x, c.y, f"{r['basin_name'].replace('Cuenca ', '')}\n[{win_sat}: KGE={kge_sat:.2f}]",
            fontsize=7.8, fontweight="bold", ha="center", zorder=8,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.86, ec="black", lw=0.6)
        )

    patches_a = [
        mpatches.Patch(color="#1f77b4", label="CHIRPS v2.0 (0.05°) — Ganador en Quechua/Suni y Cuencas Centrales"),
        mpatches.Patch(color="#2ca02c", label="NASA GPM IMERG V07 (0.10°) — Ganador en Yunga Fluvial y Puna"),
        mpatches.Patch(edgecolor="#0f172a", facecolor="none", lw=1.3, label="7 Cuencas Hidrográficas ANA"),
        mpatches.Patch(edgecolor="#475569", facecolor="none", ls=":", lw=1.0, label="Provincias de Lima y Regiones"),
    ]
    ax.legend(handles=patches_a, loc="lower left", fontsize=8.0, frameon=True, title="Satélite Recomendado (Mensual)")
    ax.set_title("A) Zonificación Regional del Satélite Ganador — Balance Hídrico (Mensual)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel B: Mapa de Satélite Recomendado para Alerta Temprana de Huaicos (Escala Diaria)
    ax = axes[1]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True
    )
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
        ax.text(
            c.x, c.y, f"{r['basin_name'].replace('Cuenca ', '')}\n[{win_d}: CSI={csi_d:.2f}]",
            fontsize=7.8, fontweight="bold", ha="center", zorder=8,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.86, ec="black", lw=0.6)
        )

    patches_b = [
        mpatches.Patch(color="#2ca02c", label="GPM IMERG V07 (0.10° UTC-5) — Máxima Detección en Yunga y Quechua"),
        mpatches.Patch(color="#1f77b4", label="CHIRPS v2.0 (0.05°) — Menor Falsa Alarma en Estiaje Costero y Puna >4,000m"),
        mpatches.Patch(edgecolor="#0f172a", facecolor="none", lw=1.3, label="7 Cuencas Hidrográficas ANA"),
    ]
    ax.legend(handles=patches_b, loc="lower left", fontsize=8.0, frameon=True, title="Satélite Recomendado (Diario/Huaicos)")
    ax.set_title("B) Zonificación Regional del Satélite Ganador — Alerta de Huaicos (Diaria)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    fig.suptitle(
        "Mapa Oficial de Recomendación Zonal de la ANA sobre las Regiones, Provincias y 7 Cuencas Hidrográficas",
        fontsize=13.2, fontweight="bold"
    )
    out_path = FIGURES_DIR / "fig05_mapa_recomendacion_zonal_ana.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_fig06_ked_corrected_and_uncertainty_maps(
    gdf_reg: gpd.GeoDataFrame,
    gdf_prov: gpd.GeoDataFrame,
    gdf_basins: gpd.GeoDataFrame,
    ds_ked: xr.Dataset,
    df_qc: pd.DataFrame,
) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(16.0, 12.6), constrained_layout=True)

    # Panel A: Campo Base Satelital Ganador en Temporada de Avenidas (Dic-Abr, mm)
    ax = axes[0, 0]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True
    )
    wet_base = ds_ked["sat_base_monthly_mm"].isel(month=[11, 0, 1, 2, 3]).sum(dim="month", skipna=True)
    wet_base = wet_base.where(~np.isnan(ds_ked["elevation_m"]))
    wet_base.plot(
        ax=ax, cmap="YlGnBu", vmin=0, vmax=750, add_colorbar=True, zorder=2,
        cbar_kwargs={"label": "Precipitación Base Satelital (mm / Dic–Abr)", "shrink": 0.84}
    )
    ax.set_title("A) Campo Base del Satélite Ganador Zonal en la Región (Dic–Abr)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel B: Mapa Corregido mediante Integración Geoestadística KED / Residual Kriging (Dic-Abr, mm)
    ax = axes[0, 1]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True
    )
    ds_ked["precip_wet_season_dec_apr_mm"].plot(
        ax=ax, cmap="YlGnBu", vmin=0, vmax=750, add_colorbar=True, zorder=2,
        cbar_kwargs={"label": "Precipitación Corregida KED (mm / Dic–Abr)", "shrink": 0.84}
    )
    ax.scatter(df_qc["lon"], df_qc["lat"], color="red", s=30, edgecolors="white", lw=0.6, zorder=7, label="Estaciones de Anclaje KED")
    ax.legend(loc="lower left", fontsize=8.5, frameon=True)
    ax.set_title("B) Mapa Regional Integrado Satélite + DEM + Estaciones (Residual Kriging)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel C: Mapa de Error Estándar de Predicción del Kriging (mm/mes)
    ax = axes[1, 0]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=False, show_neighbor_labels=True,
        basin_edge_color="cyan", basin_lw=1.0
    )
    ds_ked["uncertainty_wet_season_std_mm"].plot(
        ax=ax, cmap="magma_r", vmin=4, vmax=28, add_colorbar=True, zorder=2,
        cbar_kwargs={"label": "Error Estándar de Predicción σ_KED (mm/mes)", "shrink": 0.84}
    )
    ax.scatter(df_qc["lon"], df_qc["lat"], color="lime", marker="^", s=36, edgecolors="black", lw=0.6, zorder=7, label="Estaciones (Mínima Varianza)")
    ax.legend(loc="lower left", fontsize=8.5, frameon=True)
    ax.set_title("C) Mapa Regional de Incertidumbre Espacial (Error Estándar σ_KED)", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    # Panel D: Distancia a la Estación más Cercana y Zonas de Sombra Instrumental (>4,000 m o >25 km)
    ax = axes[1, 1]
    _plot_regional_backdrop_and_borders(
        ax, gdf_reg, gdf_prov, gdf_basins, show_prov_labels=True, show_neighbor_labels=True
    )
    ds_ked["distance_to_nearest_station_km"].plot(
        ax=ax, cmap="OrRd", vmin=0, vmax=55, add_colorbar=True, zorder=2,
        cbar_kwargs={"label": "Distancia a la Estación más Cercana (km)", "shrink": 0.84}
    )
    shadow = ds_ked["instrumental_shadow_zone_mask"].fillna(0.0)
    ax.contour(
        ds_ked.lon, ds_ked.lat, shadow.values, levels=[0.5],
        colors=["#8e44ad"], linewidths=1.5, linestyles="--", zorder=6
    )
    ax.scatter(df_qc["lon"], df_qc["lat"], color="cyan", edgecolors="black", s=34, zorder=7, label="Estaciones SENAMHI/ANA")
    shadow_patch = mpatches.Patch(edgecolor="#8e44ad", facecolor="none", linestyle="--", lw=1.6, label="Sombra Instrumental (>4,000m o >25km)")
    ax.legend(handles=[shadow_patch], loc="lower left", fontsize=8.2, frameon=True)
    ax.set_title("D) Vacíos de Cobertura y Sombra Instrumental por Provincia y Cuenca", fontweight="bold")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")

    fig.suptitle(
        "Fusión Geoestadística (Residual Kriging / KED) y Cartografía de Incertidumbre sobre las Regiones y Cuencas de Lima",
        fontsize=13.6, fontweight="bold"
    )
    out_path = FIGURES_DIR / "fig06_integracion_ked_precipitacion_e_incertidumbre.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def run_phase5_figures() -> list[Path]:
    print("=" * 78)
    print("FASE 5: GENERACIÓN DE PRODUCTOS CARTOGRÁFICOS SOBRE SHAPEFILES REGIONALES (300 DPI)")
    print("=" * 78)

    gdf_reg = gpd.read_file(REGIONES_CONTENEDORAS_SHP).to_crs("EPSG:4326")
    gdf_prov = gpd.read_file(PROVINCIAS_CONTENEDORAS_SHP).to_crs("EPSG:4326")
    gdf_basins = gpd.read_file(CUENCAS_7UH_GPKG).to_crs("EPSG:4326")

    ds_ked = xr.open_dataset(RASTERS_DIR / "ana_lima_ked_corrected_and_uncertainty_2020_2026.nc")
    df_qc = pd.read_csv(TABLES_DIR / "fase1_auditoria_qc_estaciones_2020_2026.csv")
    df_monthly = pd.read_csv(DATA_PROC_DIR / "native_monthly_station_satellite_2020_2026.csv")
    df_daily_zone = pd.read_csv(TABLES_DIR / "fase2_metricas_diarias_por_piso_y_umbral.csv")
    df_coastal_fog = pd.read_csv(TABLES_DIR / "fase2_diagnostico_costa_falsa_alarma_estratocumulos.csv")
    df_monthly_zone = pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_piso_altitudinal.csv")
    df_monthly_basin = pd.read_csv(TABLES_DIR / "fase2_metricas_mensuales_por_cuenca.csv")
    df_method_comp = pd.read_csv(TABLES_DIR / "fase1_comparativa_metodos_asignacion_pixel_estacion.csv")
    df_master_zone = pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_piso_altitudinal.csv")
    df_master_basin = pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_por_cuenca_ana.csv")

    native_grids = build_strictly_native_satellite_grids()

    f1 = plot_fig01_context_and_native_footprints(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_qc)
    print(f"  -> Generada Figura 1: {f1.name}")
    f2 = plot_fig02_native_grids_vs_stations(gdf_reg, gdf_prov, gdf_basins, native_grids, df_monthly)
    print(f"  -> Generada Figura 2: {f2.name}")
    f3 = plot_fig03_daily_categorical_and_coastal_fog(df_daily_zone, df_coastal_fog)
    print(f"  -> Generada Figura 3: {f3.name}")
    f4 = plot_fig04_monthly_kge_and_altitudinal_bias(df_monthly_zone, df_monthly_basin, df_method_comp)
    print(f"  -> Generada Figura 4: {f4.name}")
    f5 = plot_fig05_zonal_recommendation_map(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_master_zone, df_master_basin)
    print(f"  -> Generada Figura 5: {f5.name}")
    f6 = plot_fig06_ked_corrected_and_uncertainty_maps(gdf_reg, gdf_prov, gdf_basins, ds_ked, df_qc)
    print(f"  -> Generada Figura 6: {f6.name}")

    return [f1, f2, f3, f4, f5, f6]


if __name__ == "__main__":
    run_phase5_figures()
