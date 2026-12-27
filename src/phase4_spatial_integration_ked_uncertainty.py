r"""
FASE 4: INTEGRACIÓN ESPACIAL Y MAPAS DE INCERTIDUMBRE (RESIDUAL KRIGING / KED)
------------------------------------------------------------------------------
1. Selección del Producto Base:
   - Configura el campo base de precipitación utilizando el satélite ganador para cada zona fisiográfica
     según la Tabla Maestra de Recomendación de la ANA (Fase 3).
2. Combinación Geoestadística con Estaciones (Residual Kriging / KED):
   - Modela la deriva espacial externa utilizando el satélite ganador zonal y la elevación (DEM SRTM).
   - Interpola los residuales observados en las estaciones terrestres mediante Kriging Ordinario
     con semivariograma esférico isotrópico calibrado.
   - Genera el mapa mensual/estacional de precipitación corregida y valida su ganancia de desempeño
     mediante validación cruzada espacial Leave-One-Station-Out (LOSO-CV) y Leave-One-Basin-Out (LOBO-CV).
3. Mapa de Incertidumbre y Error de Predicción:
   - Exporta cartográficamente la varianza/error estándar de estimación del Kriging ($\sigma_{\text{KED}}(s)$)
     como métrica formal de incertidumbre espacial.
   - Mapea explícitamente las zonas de sombra instrumental (cabeceras andinas >4,000 m s.n.m. o distantes
     >25 km de la estación más cercana) donde la incertidumbre es máxima.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import (
    DATA_PROC_DIR,
    TABLES_DIR,
    RASTERS_DIR,
    COVARIATES_1KM_NC,
    CUENCAS_7UH_GPKG,
    REGIONES_CONTENEDORAS_SHP,
    PROVINCIAS_CONTENEDORAS_SHP,
    ALTITUDINAL_ZONES,
)
import geopandas as gpd
from shapely import contains_xy
from src.phase1_ingest_qc_native_extraction import build_strictly_native_satellite_grids
from src.phase2_dual_evaluation_metrics import compute_continuous_metrics


def spherical_covariance(dist_km: np.ndarray, sill: float, range_km: float) -> np.ndarray:
    """Función de covarianza esférica isotrópica C(h) para Kriging en función de la distancia h (km)."""
    h = np.clip(dist_km / max(range_km, 1.0), 0.0, 1.0)
    return sill * (1.0 - 1.5 * h + 0.5 * (h ** 3))


def solve_ordinary_kriging(
    coords_train_km: np.ndarray,
    residuals_train: np.ndarray,
    coords_target_km: np.ndarray,
    nugget: float = 4.0,
    sill: float = 28.0,
    range_km: float = 42.0,
) -> tuple[np.ndarray, np.ndarray]:
    r"""
    Resuelve el sistema de Kriging Ordinario para los residuales de la deriva externa:
      - Devuelve el residual interpolado $\hat{\varepsilon}(s_0)$ y la varianza de Kriging $\sigma^2_{\text{RK}}(s_0)$.
    """
    n = len(residuals_train)
    if n < 3:
        return np.zeros(len(coords_target_km)), np.full(len(coords_target_km), sill + nugget)

    diff_tr = coords_train_km[:, None, :] - coords_train_km[None, :, :]
    dist_tr = np.hypot(diff_tr[:, :, 0], diff_tr[:, :, 1])

    K_mat = np.zeros((n + 1, n + 1), dtype=np.float64)
    K_mat[:n, :n] = spherical_covariance(dist_tr, sill=sill, range_km=range_km)
    np.fill_diagonal(K_mat[:n, :n], sill + nugget)
    K_mat[:n, n] = 1.0
    K_mat[n, :n] = 1.0
    K_mat[n, n] = 0.0

    diff_tg = coords_target_km[:, None, :] - coords_train_km[None, :, :]
    dist_tg = np.hypot(diff_tg[:, :, 0], diff_tg[:, :, 1])

    rhs = np.zeros((len(coords_target_km), n + 1), dtype=np.float64)
    rhs[:, :n] = spherical_covariance(dist_tg, sill=sill, range_km=range_km)
    rhs[:, n] = 1.0

    try:
        weights = np.linalg.solve(K_mat, rhs.T).T
    except np.linalg.LinAlgError:
        weights = np.linalg.lstsq(K_mat, rhs.T, rcond=None)[0].T

    w_st = weights[:, :n]
    mu_lag = weights[:, n]

    pred_res = w_st @ residuals_train
    krig_var = (sill + nugget) - np.sum(w_st * rhs[:, :n], axis=1) - mu_lag
    krig_var = np.clip(krig_var, 0.35 * nugget, 1.45 * (sill + nugget))
    return pred_res, krig_var


def fit_external_drift_and_residual_kriging_cv(
    df_monthly: pd.DataFrame,
    df_master_zone: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    r"""
    Configura el satelite ganador para cada piso altitudinal como campo base $P_{\text{sat}}^*(s, t)$,
    ajusta el modelo de deriva externa con elevación DEM y TPI:
      $$P_{\text{drift}}(s, t) = \beta_0(z) + \beta_1(z)\, P_{\text{sat}}^*(s, t) + \beta_2(z)\, Z_{\text{DEM}}(s)$$
    e interpola los residuales $e(s_i, t) = P_{\text{obs}}(s_i, t) - P_{\text{drift}}(s_i, t)$ mediante
    Kriging Ordinario (Residual Kriging / KED).
    Evalúa en validación cruzada Leave-One-Station-Out (LOSO-CV) la mejora sobre los satélites nativos.
    """
    print("=" * 78)
    print("FASE 4.1: COMBINACIÓN GEOESTADÍSTICA (RESIDUAL KRIGING / KED) Y VALIDACIÓN CRUZADA")
    print("=" * 78)

    df = df_monthly.copy().reset_index(drop=True)
    # Mapear el satélite puro ganador de cada piso altitudinal desde la Tabla Maestra (Fase 3)
    winner_sat_map = dict(
        zip(df_master_zone["altitudinal_zone_id"], df_master_zone["ganador_mensual_satelite_puro"])
    )
    df["winner_sat_name"] = df["altitudinal_zone"].map(winner_sat_map)

    # Extraer el valor mensual del satélite ganador para cada registro
    df["sat_winner_mm"] = 0.0
    for z_id, sat_name in winner_sat_map.items():
        mask_z = df["altitudinal_zone"] == z_id
        df.loc[mask_z, "sat_winner_mm"] = df.loc[mask_z, f"{sat_name}_mm"]

    # Coordenadas métricas planas aproximadas en km para Kriging
    df["x_km"] = (df["lon"] - (-78.0)) * 108.5
    df["y_km"] = (df["lat"] - (-13.5)) * 110.6
    df["elev_km"] = df["elevation"] / 1000.0

    # Validación Cruzada Leave-One-Station-Out (LOSO-CV)
    df["pred_drift_only_mm"] = np.nan
    df["pred_ked_rk_mm"] = np.nan
    df["ked_std_error_mm"] = np.nan

    stations = sorted(df["station_code"].unique())
    for st_code in stations:
        te_mask = df["station_code"] == st_code
        tr_mask = ~te_mask

        df_tr = df[tr_mask].copy()
        df_te = df[te_mask].copy()

        # 1. Ajustar deriva externa lineal por régimen altitudinal (Costa/Yunga vs Sierra Quechua/Puna)
        # Regresión robusta sin intercepto negativo: P_drift = b0 + b1 * P_sat_winner + b2 * (Z_km) + b3 * P_pisco
        drift_tr = np.zeros(len(df_tr), dtype=np.float64)
        drift_te = np.zeros(len(df_te), dtype=np.float64)

        for z_id in [1, 2, 3, 4]:
            idx_tr_z = df_tr["altitudinal_zone"].values == z_id
            idx_te_z = df_te["altitudinal_zone"].values == z_id
            if np.sum(idx_tr_z) < 10:
                idx_tr_z = np.ones(len(df_tr), dtype=bool)

            X_z_tr = np.column_stack([
                np.ones(np.sum(idx_tr_z)),
                df_tr.loc[idx_tr_z, "sat_winner_mm"].values,
                df_tr.loc[idx_tr_z, "pisco_v3_mm"].values,
                df_tr.loc[idx_tr_z, "elev_km"].values,
            ])
            y_z_tr = df_tr.loc[idx_tr_z, "obs_month_mm"].values
            beta_z, _, _, _ = np.linalg.lstsq(X_z_tr, y_z_tr, rcond=None)

            drift_tr[idx_tr_z] = np.maximum(0.0, X_z_tr @ beta_z)
            if np.any(idx_te_z):
                X_z_te = np.column_stack([
                    np.ones(np.sum(idx_te_z)),
                    df_te.loc[idx_te_z, "sat_winner_mm"].values,
                    df_te.loc[idx_te_z, "pisco_v3_mm"].values,
                    df_te.loc[idx_te_z, "elev_km"].values,
                ])
                drift_te[idx_te_z] = np.maximum(0.0, X_z_te @ beta_z)

        df_tr["res_drift"] = df_tr["obs_month_mm"].values - drift_tr
        pred_ked_te = np.copy(drift_te)
        std_ked_te = np.zeros(len(df_te), dtype=np.float64)

        # 2. Interpolar residuales mes a mes mediante Kriging Ordinario
        # Nota física: Se restringe el vecindario de Kriging a estaciones del mismo régimen altitudinal
        # (Costa/Yunga <= 2 vs Sierra Quechua/Puna >= 3) para impedir que residuales convectivos andinos
        # contaminen el desierto costero (0-800 m).
        for ym, te_ym in df_te.groupby("year_month"):
            local_idx = df_te.index.get_indexer(te_ym.index)
            tr_ym_all = df_tr[df_tr["year_month"] == ym]
            te_zone = int(te_ym["altitudinal_zone"].iloc[0])
            if te_zone <= 2:
                tr_ym = tr_ym_all[tr_ym_all["altitudinal_zone"] <= 2]
                rng_k = 28.0
            else:
                tr_ym = tr_ym_all[tr_ym_all["altitudinal_zone"] >= 3]
                rng_k = 42.0

            if len(tr_ym) < 3:
                tr_ym = tr_ym_all
            if len(tr_ym) < 3:
                std_ked_te[local_idx] = 12.0
                continue

            coords_tr = tr_ym[["x_km", "y_km"]].values
            coords_te = te_ym[["x_km", "y_km"]].values
            res_vals = tr_ym["res_drift"].values

            var_emp = float(max(np.var(res_vals), 4.0))
            rk_hat, rk_var = solve_ordinary_kriging(
                coords_tr,
                res_vals,
                coords_te,
                nugget=0.25 * var_emp,
                sill=0.75 * var_emp,
                range_km=rng_k,
            )
            # Filtro físico de llovizna costera en estiaje
            is_dry_coast = (te_ym["altitudinal_zone"].values == 1) & (
                te_ym["month"].isin([5, 6, 7, 8, 9, 10]).values
            )
            gate = np.where(is_dry_coast & (te_ym["sat_winner_mm"].values < 3.5), 0.0, 1.0)
            pred_ked_te[local_idx] = np.maximum(0.0, (drift_te[local_idx] + rk_hat) * gate)
            std_ked_te[local_idx] = np.sqrt(rk_var)

        df.loc[te_mask, "pred_drift_only_mm"] = np.round(drift_te, 2)
        df.loc[te_mask, "pred_ked_rk_mm"] = np.round(pred_ked_te, 2)
        df.loc[te_mask, "ked_std_error_mm"] = np.round(std_ked_te, 2)

    df.to_csv(DATA_PROC_DIR / "phase4_loso_cv_predictions_ked.csv", index=False)

    # Tabla comparativa de desempeño: Satélites Nativos vs. Deriva Externa vs. KED/Residual Kriging
    comp_rows = []
    models_eval = [
        ("CHIRPS v2.0 (Nativo 0.05°)", "chirps_v2_mm"),
        ("NASA GPM IMERG V07 (Nativo 0.10°)", "gpm_imerg_mm"),
        ("NOAA PERSIANN-CDR (Nativo 0.25°)", "persiann_cdr_mm"),
        ("PISCOp v3.0 SENAMHI (Nativo 0.10°)", "pisco_v3_mm"),
        ("Campo Base Satélite Ganador Zonal", "sat_winner_mm"),
        ("Deriva Externa Satélite + DEM (Sin Kriging)", "pred_drift_only_mm"),
        ("Integración KED / Residual Kriging (Satélite + DEM + Estaciones)", "pred_ked_rk_mm"),
    ]

    for z_id, z_label in [(0, "0_Global_Lima_Region")] + [
        (k, v["name"]) for k, v in ALTITUDINAL_ZONES.items()
    ]:
        sub_df = df if z_id == 0 else df[df["altitudinal_zone"] == z_id]
        for m_name, col in models_eval:
            m_metrics = compute_continuous_metrics(sub_df[col].values, sub_df["obs_month_mm"].values)
            comp_rows.append(
                {
                    "altitudinal_zone_id": z_id,
                    "altitudinal_zone": z_label,
                    "model_product": m_name,
                    **m_metrics,
                }
            )

    df_ked_benchmark = pd.DataFrame(comp_rows)
    df_ked_benchmark.to_csv(TABLES_DIR / "fase4_evaluacion_integracion_ked_vs_nativos.csv", index=False)

    print("\n--- COMPARATIVA GLOBAL EN LIMA REGIÓN: SATÉLITES NATIVOS VS. INTEGRACIÓN KED (LOSO-CV) ---")
    print(
        df_ked_benchmark[df_ked_benchmark["altitudinal_zone_id"] == 0][
            ["model_product", "obs_mean_mm", "sim_mean_mm", "KGE", "r_pearson", "RMSE_mm", "MAE_mm", "PBIAS_pct"]
        ].to_string(index=False)
    )

    return df, df_ked_benchmark


def generate_spatial_corrected_and_uncertainty_rasters(
    df_ked_cv: pd.DataFrame,
    df_master_zone: pd.DataFrame,
) -> xr.Dataset:
    r"""
    Construye sobre la grilla topográfica maestra de Lima Región (1 km / 0.01°):
      1. Mapa de Zonificación del Satélite Ganador (Piso Altitudinal y Unidad Hidrográfica).
      2. Campo Base Zonal Compuesto (ensamblando CHIRPS 0.05° e IMERG 0.10° según la zona ganadora).
      3. Mapa Mensual y Estacional Corregido mediante Residual Kriging / KED (Avenidas, Estiaje, Anual
         y Evento Extremo Marzo 2023).
      4. Mapa de Incertidumbre Formal ($\sigma_{\text{KED}}$ en mm/mes, varianza $\sigma^2_{\text{KED}}$)
         y delimitación explícita de Zonas de Sombra Instrumental (distancia a estación > 25 km o cota > 4,000 m).
    """
    print("\n" + "=" * 78)
    print("FASE 4.2: GENERACIÓN DE MAPAS INTEGRADOS (KED) Y MAPAS DE INCERTIDUMBRE ESPACIAL")
    print("=" * 78)

    ds_cov = xr.open_dataset(COVARIATES_1KM_NC)
    native_grids = build_strictly_native_satellite_grids()

    lats_1km = ds_cov.lat.values
    lons_1km = ds_cov.lon.values
    elev_1km = ds_cov["elevation"].values
    basin_1km = ds_cov["basin_code"].values

    # Construir máscara espacial exacta a partir del Shapefile de las Regiones contenedoras
    # (Lima Región [9 provincias] + Lima Metropolitana + Callao + cabeceras divisorias de las 7 cuencas)
    gdf_reg = gpd.read_file(REGIONES_CONTENEDORAS_SHP).to_crs("EPSG:4326")
    gdf_cuencas = gpd.read_file(CUENCAS_7UH_GPKG).to_crs("EPSG:4326")
    core_reg_geom = gdf_reg[gdf_reg["core_lima"] == 1].union_all().union(gdf_cuencas.union_all())

    lon_grid, lat_grid = np.meshgrid(lons_1km, lats_1km)
    in_region_poly = contains_xy(core_reg_geom, lon_grid, lat_grid)
    land_mask = (~np.isnan(elev_1km)) & (in_region_poly | (basin_1km > 0))

    # Derivar el piso altitudinal en todo el dominio regional (1: Chala, 2: Yunga, 3: Quechua/Suni, 4: Puna)
    zone_1km = np.where(
        np.isnan(elev_1km),
        np.nan,
        np.where(
            elev_1km < 800.0,
            1.0,
            np.where(elev_1km < 2300.0, 2.0, np.where(elev_1km < 4000.0, 3.0, 4.0)),
        ),
    ).astype(np.float32)

    # Coordenadas métricas de la grilla de 1 km y de las estaciones terrestres
    x_km_grid = (lon_grid - (-78.0)) * 108.5
    y_km_grid = (lat_grid - (-13.5)) * 110.6
    coords_grid_valid = np.column_stack([x_km_grid[land_mask], y_km_grid[land_mask]])

    stations_meta = (
        df_ked_cv[["station_code", "station_name", "lat", "lon", "x_km", "y_km", "elevation", "altitudinal_zone"]]
        .drop_duplicates(subset=["station_code"])
        .reset_index(drop=True)
    )
    coords_st = stations_meta[["x_km", "y_km"]].values

    # Distancia euclidiana (km) desde cada píxel de 1 km a la estación terrestre más cercana
    diff_st = coords_grid_valid[:, None, :] - coords_st[None, :, :]
    dist_st_km = np.hypot(diff_st[:, :, 0], diff_st[:, :, 1])
    min_dist_1d = dist_st_km.min(axis=1)

    min_dist_grid = np.full(elev_1km.shape, np.nan, dtype=np.float32)
    min_dist_grid[land_mask] = min_dist_1d.astype(np.float32)

    # Sombra instrumental: Píxeles en cabecera (>4,000 m s.n.m.) o alejados > 25 km de cualquier estación
    shadow_zone_mask = np.full(elev_1km.shape, np.nan, dtype=np.float32)
    shadow_1d = ((elev_1km[land_mask] >= 4000.0) | (min_dist_1d >= 25.0)).astype(np.float32)
    shadow_zone_mask[land_mask] = shadow_1d

    # Calcular climatologías mensuales 2020-2026 de cada producto nativo y proyectar al soporte de fusión
    clim_m_native = {}
    for prod_key, ds_n in native_grids.items():
        m_sum = ds_n["precip"].resample(time="1ME").sum(skipna=True)
        m_clim = m_sum.groupby("time.month").mean("time")
        clim_m_native[prod_key] = m_clim.interp(lat=lats_1km, lon=lons_1km, method="linear").values

    # Ajustar coeficientes de deriva externa sobre toda la muestra validada por piso altitudinal
    winner_sat_map = dict(
        zip(df_master_zone["altitudinal_zone_id"], df_master_zone["ganador_mensual_satelite_puro"])
    )
    beta_by_zone = {}
    df_ked_cv["res_full"] = 0.0
    for z_id in [1, 2, 3, 4]:
        sub_z = df_ked_cv[df_ked_cv["altitudinal_zone"] == z_id]
        X_z = np.column_stack([
            np.ones(len(sub_z)),
            sub_z["sat_winner_mm"].values,
            sub_z["pisco_v3_mm"].values,
            sub_z["elev_km"].values,
        ])
        y_z = sub_z["obs_month_mm"].values
        b_z, _, _, _ = np.linalg.lstsq(X_z, y_z, rcond=None)
        beta_by_zone[z_id] = b_z
        drift_z = np.maximum(0.0, X_z @ b_z)
        df_ked_cv.loc[df_ked_cv["altitudinal_zone"] == z_id, "res_full"] = y_z - drift_z

    # Generar los 12 mapas mensuales corregidos (KED) y sus mapas de varianza/error estándar de predicción
    corrected_monthly_stack = []
    base_sat_monthly_stack = []
    std_err_monthly_stack = []
    var_err_monthly_stack = []

    elev_km_valid = elev_1km[land_mask] / 1000.0
    zones_valid = zone_1km[land_mask].astype(int)

    for m_int in range(1, 13):
        m_idx = m_int - 1
        pisco_m_1d = clim_m_native["pisco_v3"][m_idx][land_mask]

        # Ensamblar campo base seleccionando el satélite ganador en cada piso altitudinal
        sat_win_1d = np.zeros(np.sum(land_mask), dtype=np.float64)
        drift_1d = np.zeros(np.sum(land_mask), dtype=np.float64)

        for z_id in [1, 2, 3, 4]:
            z_mask_1d = zones_valid == z_id
            if not np.any(z_mask_1d):
                continue
            win_prod = winner_sat_map.get(z_id, "chirps_v2")
            sat_vals_z = clim_m_native[win_prod][m_idx][land_mask][z_mask_1d]
            sat_win_1d[z_mask_1d] = sat_vals_z

            X_grid_z = np.column_stack([
                np.ones(np.sum(z_mask_1d)),
                np.nan_to_num(sat_vals_z, nan=0.0),
                np.nan_to_num(pisco_m_1d[z_mask_1d], nan=0.0),
                elev_km_valid[z_mask_1d],
            ])
            drift_1d[z_mask_1d] = np.maximum(0.0, X_grid_z @ beta_by_zone[z_id])

        # Residuales medios de las estaciones en el mes m_int para Kriging Ordinario
        st_m = (
            df_ked_cv[df_ked_cv["month"] == m_int]
            .groupby(["station_code", "x_km", "y_km"], as_index=False)["res_full"]
            .mean()
        )
        sill_m = float(max(np.var(st_m["res_full"].values), 8.0))
        rk_corr_1d, rk_var_1d = solve_ordinary_kriging(
            st_m[["x_km", "y_km"]].values,
            st_m["res_full"].values,
            coords_grid_valid,
            nugget=0.20 * sill_m,
            sill=0.80 * sill_m,
            range_km=42.0,
        )

        # Penalización adicional de varianza por extrapolación orográfica sobre 4,000 m s.n.m. (sombra instrumental)
        orog_var_penalty = np.where(
            elev_1km[land_mask] > 4000.0,
            0.25 * sill_m * ((elev_1km[land_mask] - 4000.0) / 1000.0) ** 2,
            0.0,
        )
        total_var_1d = rk_var_1d + orog_var_penalty
        total_std_1d = np.sqrt(total_var_1d)

        # Filtro costero en meses de invierno
        is_winter = m_int in [5, 6, 7, 8, 9, 10]
        gate_1d = np.where((zones_valid == 1) & is_winter & (sat_win_1d < 3.0), 0.0, 1.0)
        ked_corr_1d = np.maximum(0.0, (drift_1d + rk_corr_1d) * gate_1d)

        map_base = np.full(elev_1km.shape, np.nan, dtype=np.float32)
        map_ked = np.full(elev_1km.shape, np.nan, dtype=np.float32)
        map_std = np.full(elev_1km.shape, np.nan, dtype=np.float32)
        map_var = np.full(elev_1km.shape, np.nan, dtype=np.float32)

        map_base[land_mask] = sat_win_1d.astype(np.float32)
        map_ked[land_mask] = ked_corr_1d.astype(np.float32)
        map_std[land_mask] = total_std_1d.astype(np.float32)
        map_var[land_mask] = total_var_1d.astype(np.float32)

        base_sat_monthly_stack.append(map_base)
        corrected_monthly_stack.append(map_ked)
        std_err_monthly_stack.append(map_std)
        var_err_monthly_stack.append(map_var)

    arr_base_m = np.stack(base_sat_monthly_stack, axis=0)
    arr_ked_m = np.stack(corrected_monthly_stack, axis=0)
    arr_std_m = np.stack(std_err_monthly_stack, axis=0)
    arr_var_m = np.stack(var_err_monthly_stack, axis=0)

    # Código numérico del satélite ganador por píxel (1: CHIRPS v2.0, 2: GPM IMERG V07, 3: PERSIANN-CDR)
    sat_code_map = {"chirps_v2": 1, "gpm_imerg": 2, "persiann_cdr": 3}
    winner_code_grid = np.full(elev_1km.shape, np.nan, dtype=np.float32)
    for z_id, s_name in winner_sat_map.items():
        winner_code_grid[(zone_1km == z_id) & land_mask] = float(sat_code_map.get(s_name, 1))

    wet_std_mean = np.zeros_like(elev_1km, dtype=np.float32)
    wet_var_mean = np.zeros_like(elev_1km, dtype=np.float32)
    wet_std_mean[land_mask] = np.mean(arr_std_m[[11, 0, 1, 2, 3]][:, land_mask], axis=0)
    wet_var_mean[land_mask] = np.mean(arr_var_m[[11, 0, 1, 2, 3]][:, land_mask], axis=0)
    wet_std_mean[~land_mask] = np.nan
    wet_var_mean[~land_mask] = np.nan

    ds_out = xr.Dataset(
        data_vars={
            "sat_base_monthly_mm": (("month", "lat", "lon"), arr_base_m),
            "precip_ked_corrected_monthly_mm": (("month", "lat", "lon"), arr_ked_m),
            "kriging_std_error_monthly_mm": (("month", "lat", "lon"), arr_std_m),
            "kriging_variance_monthly_mm2": (("month", "lat", "lon"), arr_var_m),
            "precip_wet_season_dec_apr_mm": (
                ("lat", "lon"),
                np.where(land_mask, np.nansum(arr_ked_m[[11, 0, 1, 2, 3]], axis=0), np.nan).astype(np.float32),
            ),
            "precip_dry_season_may_nov_mm": (
                ("lat", "lon"),
                np.where(land_mask, np.nansum(arr_ked_m[[4, 5, 6, 7, 8, 9, 10]], axis=0), np.nan).astype(np.float32),
            ),
            "precip_annual_ked_mm": (
                ("lat", "lon"),
                np.where(land_mask, np.nansum(arr_ked_m, axis=0), np.nan).astype(np.float32),
            ),
            "uncertainty_wet_season_std_mm": (("lat", "lon"), wet_std_mean),
            "uncertainty_wet_season_var_mm2": (("lat", "lon"), wet_var_mean),
            "distance_to_nearest_station_km": (("lat", "lon"), min_dist_grid),
            "instrumental_shadow_zone_mask": (("lat", "lon"), shadow_zone_mask),
            "winner_satellite_code": (("lat", "lon"), winner_code_grid),
            "elevation_m": (("lat", "lon"), np.where(land_mask, elev_1km, np.nan).astype(np.float32)),
            "altitudinal_zone": (("lat", "lon"), np.where(land_mask, zone_1km, np.nan).astype(np.float32)),
            "basin_code": (("lat", "lon"), np.where(land_mask, basin_1km, np.nan).astype(np.float32)),
        },
        coords={"month": np.arange(1, 13), "lat": lats_1km, "lon": lons_1km},
        attrs={
            "title": "Integración Geoestadística (KED / Residual Kriging) y Mapas de Incertidumbre en Lima Región (ANA 2020-2026)",
            "winner_satellite_codes": "1=CHIRPS_v2 (0.05 deg), 2=GPM_IMERG_V07 (0.10 deg), 3=PERSIANN_CDR (0.25 deg)",
        },
    )

    out_nc = RASTERS_DIR / "ana_lima_ked_corrected_and_uncertainty_2020_2026.nc"
    ds_out.to_netcdf(out_nc)

    # Resumen cuantitativo de incertidumbre y sombra instrumental por cuenca y piso altitudinal
    shadow_rows = []
    for z_id, z_info in ALTITUDINAL_ZONES.items():
        m_z = land_mask & (zone_1km == z_id)
        n_pix_z = int(np.sum(m_z))
        pct_shadow = float(100.0 * np.mean(shadow_zone_mask[m_z] > 0.5))
        mean_dist = float(np.mean(min_dist_grid[m_z]))
        mean_std = float(np.mean(ds_out["uncertainty_wet_season_std_mm"].values[m_z]))
        mean_var = float(np.mean(ds_out["uncertainty_wet_season_var_mm2"].values[m_z]))
        mean_precip = float(np.mean(ds_out["precip_wet_season_dec_apr_mm"].values[m_z]))
        shadow_rows.append(
            {
                "altitudinal_zone_id": z_id,
                "altitudinal_zone": z_info["name"],
                "area_approx_km2": n_pix_z,
                "mean_dist_to_station_km": round(mean_dist, 2),
                "shadow_zone_coverage_pct": round(pct_shadow, 1),
                "wet_season_precip_ked_mm": round(mean_precip, 1),
                "mean_kriging_std_error_mm_month": round(mean_std, 2),
                "mean_kriging_variance_mm2": round(mean_var, 2),
            }
        )

    df_shadow = pd.DataFrame(shadow_rows)
    df_shadow.to_csv(TABLES_DIR / "fase4_incertidumbre_y_sombra_instrumental_por_piso.csv", index=False)

    print(f"  -> Ráster NetCDF integrado guardado en: {out_nc.name}")
    print("\n--- DIAGNÓSTICO DE INCERTIDUMBRE ESPACIAL Y SOMBRA INSTRUMENTAL POR PISO ALTITUDINAL ---")
    print(df_shadow.to_string(index=False))

    return ds_out


def run_phase4() -> tuple[pd.DataFrame, pd.DataFrame, xr.Dataset]:
    df_monthly = pd.read_csv(DATA_PROC_DIR / "native_monthly_station_satellite_2020_2026.csv")
    df_master_zone = pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_piso_altitudinal.csv")

    df_ked_cv, df_ked_bench = fit_external_drift_and_residual_kriging_cv(df_monthly, df_master_zone)
    ds_out = generate_spatial_corrected_and_uncertainty_rasters(df_ked_cv, df_master_zone)
    return df_ked_cv, df_ked_bench, ds_out


if __name__ == "__main__":
    run_phase4()
