# -*- coding: utf-8 -*-
"""
Análisis complementarios y reconciliación integral de métricas para el informe:
"Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)"

Calcula directamente desde los datos procesados en escala nativa estricta (sin requerir GEE):
1. Reconciliación de métricas categóricas diarias (POD, FAR, CSI, FBIAS, HSS) desde la serie diaria oficial.
2. Evaluación en cuatro escalas temporales: diaria, pentadal (5 d), decadal (10 d) y mensual (en mm/día).
3. Estratificación mensual por distancia al mar (<55, 55–77, >77 km) y por estación del año (DEF, MAM, JJA, SON).
4. Regresión lineal del sesgo por estación vs. altitud (pendiente, r, valor p) para satélites, PISCOp y KED.
5. Ablación de KED y validación cruzada espacial doble: LOSO-CV y LOBO-CV (con y sin PISCOp como deriva).
6. Prueba de sensibilidad de completitud mensual (>=50%, >=85% oficial, >=25 días válidos).
7. Matriz de recomendación por piso altitudinal y temporada (avenidas vs. estiaje).
8. Resumen de climatología mensual sobre la grilla KED (12 meses, mm/mes) y cobertura de estaciones por piso.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
from scipy import stats

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import DATA_PROC_DIR, TABLES_DIR, RASTERS_DIR, ALTITUDINAL_ZONES
from src.phase2_dual_evaluation_metrics import compute_continuous_metrics
from src.phase4_spatial_integration_ked_uncertainty import solve_ordinary_kriging

PRODUCTS = ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]
PRODUCT_SHORT = {
    "chirps_v2": "CHIRPS v2.0",
    "gpm_imerg": "GPM IMERG V07",
    "persiann_cdr": "PERSIANN-CDR",
    "pisco_v3": "PISCOp v3.0",
}
ZONE_NAMES = {
    1: "Costa / Chala (0–800 m)",
    2: "Yunga Fluvial (800–2,300 m)",
    3: "Quechua / Suni (2,300–4,000 m)",
    4: "Puna / Jalca (>4,000 m)",
}


def compute_continuous_hd(sim: np.ndarray, obs: np.ndarray) -> dict[str, float]:
    """Métricas continuas con 4 decimales para evitar redondeo excesivo en mm/día."""
    mask = np.isfinite(sim) & np.isfinite(obs)
    s = np.asarray(sim[mask], dtype=np.float64)
    o = np.asarray(obs[mask], dtype=np.float64)
    if len(o) < 5:
        return {}
    mean_o = float(np.mean(o))
    mean_s = float(np.mean(s))
    std_o = float(np.std(o, ddof=1))
    std_s = float(np.std(s, ddof=1))
    rmse = float(np.sqrt(np.mean((s - o) ** 2)))
    mae = float(np.mean(np.abs(s - o)))
    sum_o = float(np.sum(o))
    pbias = float(100.0 * np.sum(s - o) / sum_o) if sum_o > 1e-9 else 0.0
    r = float(np.corrcoef(s, o)[0, 1]) if (std_o > 1e-9 and std_s > 1e-9) else 0.0
    beta = float(mean_s / mean_o) if mean_o > 1e-9 else np.nan
    gamma = float((std_s / mean_s) / (std_o / mean_o)) if (mean_o > 1e-9 and mean_s > 1e-9 and std_o > 1e-9) else np.nan
    kge = float(1.0 - np.sqrt((r - 1.0) ** 2 + (beta - 1.0) ** 2 + (gamma - 1.0) ** 2)) if (np.isfinite(beta) and np.isfinite(gamma)) else np.nan
    return {
        "n_samples": len(o),
        "obs_mean_mm": round(mean_o, 4),
        "sim_mean_mm": round(mean_s, 4),
        "KGE": round(kge, 4) if np.isfinite(kge) else np.nan,
        "r_pearson": round(r, 4),
        "beta_bias_ratio": round(beta, 4) if np.isfinite(beta) else np.nan,
        "gamma_var_ratio": round(gamma, 4) if np.isfinite(gamma) else np.nan,
        "RMSE_mm": round(rmse, 4),
        "MAE_mm": round(mae, 4),
        "PBIAS_pct": round(pbias, 2),
    }


def compute_categorical_extended(sim: np.ndarray, obs: np.ndarray, threshold: float) -> dict:
    mask = np.isfinite(sim) & np.isfinite(obs)
    s = sim[mask] >= threshold
    o = obs[mask] >= threshold
    H = int(np.sum(s & o))
    M = int(np.sum((~s) & o))
    F = int(np.sum(s & (~o)))
    CN = int(np.sum((~s) & (~o)))
    n = H + M + F + CN

    POD = H / (H + M) if (H + M) > 0 else np.nan
    FAR = F / (H + F) if (H + F) > 0 else np.nan
    CSI = H / (H + M + F) if (H + M + F) > 0 else np.nan
    FBIAS = (H + F) / (H + M) if (H + M) > 0 else np.nan
    denom_hss = (H + M) * (M + CN) + (H + F) * (F + CN)
    HSS = (2.0 * (H * CN - M * F) / denom_hss) if denom_hss > 0 else np.nan

    return {
        "n_days": n,
        "H": H, "M": M, "F": F, "CN": CN,
        "POD": round(POD, 4) if np.isfinite(POD) else np.nan,
        "FAR": round(FAR, 4) if np.isfinite(FAR) else np.nan,
        "CSI": round(CSI, 4) if np.isfinite(CSI) else np.nan,
        "FBIAS": round(FBIAS, 4) if np.isfinite(FBIAS) else np.nan,
        "HSS": round(HSS, 4) if np.isfinite(HSS) else np.nan,
    }


def run_daily_reconciled(df_daily: pd.DataFrame) -> pd.DataFrame:
    rows = []
    # Global + by zone
    for z_id in [0, 1, 2, 3, 4]:
        sub = df_daily if z_id == 0 else df_daily[df_daily["altitudinal_zone"] == z_id]
        z_name = "Total Regional" if z_id == 0 else ZONE_NAMES[z_id]
        thresholds = [0.1, 1.0, 5.0, 10.0]
        if z_id > 0:
            wet = sub.loc[sub["precip_obs_mm"] >= 0.1, "precip_obs_mm"]
            if len(wet) > 10:
                thresholds.append(round(float(np.percentile(wet, 90)), 2))
        for i, thr in enumerate(thresholds):
            thr_lbl = f"P90 ({thr:.2f} mm/d)" if (z_id > 0 and i == 4) else f">= {thr:.1f} mm/d"
            for prod in PRODUCTS:
                cat = compute_categorical_extended(
                    sub[f"{prod}_mm"].values, sub["precip_obs_mm"].values, thr
                )
                rows.append({
                    "altitudinal_zone_id": z_id,
                    "altitudinal_zone": z_name,
                    "threshold_label": thr_lbl,
                    "threshold_mm": thr,
                    "product": prod,
                    "product_label": PRODUCT_SHORT[prod],
                    **cat,
                })
    out = pd.DataFrame(rows)
    out.to_csv(TABLES_DIR / "extra_metricas_diarias_reconciliadas.csv", index=False)
    print(f"[OK] extra_metricas_diarias_reconciliadas.csv ({len(out)} filas)")
    return out


def run_temporal_scales(df_daily: pd.DataFrame, df_monthly: pd.DataFrame) -> pd.DataFrame:
    # Common valid days across obs and all 4 products for fair cross-scale comparison
    cols_req = ["precip_obs_mm"] + [f"{p}_mm" for p in PRODUCTS]
    dc = df_daily.dropna(subset=cols_req).copy()
    dc["date"] = pd.to_datetime(dc["date"])
    rows = []

    # 1. Daily
    for prod in PRODUCTS:
        m = compute_continuous_hd(dc[f"{prod}_mm"].values, dc["precip_obs_mm"].values)
        rows.append({
            "scale": "Diaria",
            "product": prod,
            "product_label": PRODUCT_SHORT[prod],
            "n_obs": m["n_samples"],
            "obs_mean_mm_d": m["obs_mean_mm"],
            "sim_mean_mm_d": m["sim_mean_mm"],
            "PBIAS_pct": m["PBIAS_pct"],
            "MAE_mm_d": m["MAE_mm"],
            "RMSE_mm_d": m["RMSE_mm"],
            "r_pearson": m["r_pearson"],
            "KGE": m["KGE"],
            "beta": m["beta_bias_ratio"],
            "gamma": m["gamma_var_ratio"],
        })

    # 2. Pentadal (5-day blocks within each station) & 3. Decadal (10-day blocks)
    d_origin = dc["date"].min()
    for lbl, blk_days, min_valid in [("Pentadal (5 d)", 5, 3), ("Decadal (10 d)", 10, 6)]:
        dc["_blk"] = ((dc["date"] - d_origin).dt.days // blk_days)
        agg = dc.groupby(["station_code", "_blk"], as_index=False).agg(
            n_d=("precip_obs_mm", "size"),
            obs=("precip_obs_mm", "mean"),
            chirps_v2=("chirps_v2_mm", "mean"),
            gpm_imerg=("gpm_imerg_mm", "mean"),
            persiann_cdr=("persiann_cdr_mm", "mean"),
            pisco_v3=("pisco_v3_mm", "mean"),
        )
        agg = agg[agg["n_d"] >= min_valid]
        for prod in PRODUCTS:
            m = compute_continuous_hd(agg[prod].values, agg["obs"].values)
            rows.append({
                "scale": lbl,
                "product": prod,
                "product_label": PRODUCT_SHORT[prod],
                "n_obs": m["n_samples"],
                "obs_mean_mm_d": m["obs_mean_mm"],
                "sim_mean_mm_d": m["sim_mean_mm"],
                "PBIAS_pct": m["PBIAS_pct"],
                "MAE_mm_d": m["MAE_mm"],
                "RMSE_mm_d": m["RMSE_mm"],
                "r_pearson": m["r_pearson"],
                "KGE": m["KGE"],
                "beta": m["beta_bias_ratio"],
                "gamma": m["gamma_var_ratio"],
            })

    # 4. Monthly (official QC >= 85%, expressed in mm/day using n_valid_days)
    dm = df_monthly.copy()
    dm["obs_d"] = dm["obs_month_mm"] / dm["n_valid_days"]
    for prod in PRODUCTS:
        dm[f"{prod}_d"] = dm[f"{prod}_mm"] / dm["n_valid_days"]
        m = compute_continuous_hd(dm[f"{prod}_d"].values, dm["obs_d"].values)
        rows.append({
            "scale": "Mensual (QC >= 85%)",
            "product": prod,
            "product_label": PRODUCT_SHORT[prod],
            "n_obs": m["n_samples"],
            "obs_mean_mm_d": m["obs_mean_mm"],
            "sim_mean_mm_d": m["sim_mean_mm"],
            "PBIAS_pct": m["PBIAS_pct"],
            "MAE_mm_d": m["MAE_mm"],
            "RMSE_mm_d": m["RMSE_mm"],
            "r_pearson": m["r_pearson"],
            "KGE": m["KGE"],
            "beta": m["beta_bias_ratio"],
            "gamma": m["gamma_var_ratio"],
        })

    out = pd.DataFrame(rows)
    out.to_csv(TABLES_DIR / "extra_escalas_temporales.csv", index=False)
    print(f"[OK] extra_escalas_temporales.csv ({len(out)} filas)")
    return out


def run_stratifications_dist_and_season(df_monthly: pd.DataFrame, df_daily: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    dm = df_monthly.copy()
    dm["obs_d"] = dm["obs_month_mm"] / dm["n_valid_days"]
    for p in PRODUCTS:
        dm[f"{p}_d"] = dm[f"{p}_mm"] / dm["n_valid_days"]

    # Distance to coast classes (<55 km, 55-77 km, >77 km — same cuts as Consultoria)
    bins = [-1, 55, 77, 1000]
    labels = ["< 55 km", "55–77 km", "> 77 km"]
    dm["dist_class"] = pd.cut(dm["dist_coast_km"], bins=bins, labels=labels)

    rows_dist = []
    for dcls in labels:
        sub = dm[dm["dist_class"] == dcls]
        n_st = int(sub["station_code"].nunique())
        for prod in PRODUCTS:
            mm = compute_continuous_hd(sub[f"{prod}_mm"].values, sub["obs_month_mm"].values)
            md = compute_continuous_hd(sub[f"{prod}_d"].values, sub["obs_d"].values)
            rows_dist.append({
                "dist_class": dcls,
                "n_stations": n_st,
                "n_months": mm["n_samples"],
                "product": prod,
                "product_label": PRODUCT_SHORT[prod],
                "obs_mean_mm_mes": round(mm["obs_mean_mm"], 2),
                "sim_mean_mm_mes": round(mm["sim_mean_mm"], 2),
                "RMSE_mm_mes": round(mm["RMSE_mm"], 2),
                "MAE_mm_mes": round(mm["MAE_mm"], 2),
                "RMSE_mm_d": md["RMSE_mm"],
                "MAE_mm_d": md["MAE_mm"],
                "r_pearson": mm["r_pearson"],
                "KGE": mm["KGE"],
                "PBIAS_pct": mm["PBIAS_pct"],
            })
    df_dist = pd.DataFrame(rows_dist)
    df_dist.to_csv(TABLES_DIR / "extra_metricas_distancia_mar.csv", index=False)

    # Also daily categorical by distance class (>=1.0 mm/d)
    dd = df_daily.copy()
    dd["dist_class"] = pd.cut(dd["dist_coast_km"], bins=bins, labels=labels)
    rows_dist_d = []
    for dcls in labels:
        sub = dd[dd["dist_class"] == dcls]
        for prod in PRODUCTS:
            cat = compute_categorical_extended(sub[f"{prod}_mm"].values, sub["precip_obs_mm"].values, 1.0)
            rows_dist_d.append({"dist_class": dcls, "product": prod, "product_label": PRODUCT_SHORT[prod], **cat})
    pd.DataFrame(rows_dist_d).to_csv(TABLES_DIR / "extra_metricas_diarias_distancia_mar.csv", index=False)

    # 4 astronomical/climatological seasons: DEF, MAM, JJA, SON
    season_map = {12: "DEF", 1: "DEF", 2: "DEF", 3: "MAM", 4: "MAM", 5: "MAM",
                  6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"}
    dm["tri_season"] = dm["month"].map(season_map)
    dd["tri_season"] = dd["month"].map(season_map)
    rows_seas = []
    for sea in ["DEF", "MAM", "JJA", "SON"]:
        sub = dm[dm["tri_season"] == sea]
        for prod in PRODUCTS:
            mm = compute_continuous_hd(sub[f"{prod}_mm"].values, sub["obs_month_mm"].values)
            md = compute_continuous_hd(sub[f"{prod}_d"].values, sub["obs_d"].values)
            rows_seas.append({
                "season_trim": sea,
                "n_months": mm["n_samples"],
                "product": prod,
                "product_label": PRODUCT_SHORT[prod],
                "obs_mean_mm_mes": round(mm["obs_mean_mm"], 2),
                "sim_mean_mm_mes": round(mm["sim_mean_mm"], 2),
                "RMSE_mm_mes": round(mm["RMSE_mm"], 2),
                "MAE_mm_mes": round(mm["MAE_mm"], 2),
                "RMSE_mm_d": md["RMSE_mm"],
                "MAE_mm_d": md["MAE_mm"],
                "r_pearson": mm["r_pearson"],
                "KGE": mm["KGE"],
                "PBIAS_pct": mm["PBIAS_pct"],
            })
    df_seas = pd.DataFrame(rows_seas)
    df_seas.to_csv(TABLES_DIR / "extra_metricas_estaciones_anio.csv", index=False)

    rows_seas_d = []
    for sea in ["DEF", "MAM", "JJA", "SON"]:
        sub = dd[dd["tri_season"] == sea]
        for prod in PRODUCTS:
            cat = compute_categorical_extended(sub[f"{prod}_mm"].values, sub["precip_obs_mm"].values, 1.0)
            rows_seas_d.append({"season_trim": sea, "product": prod, "product_label": PRODUCT_SHORT[prod], **cat})
    pd.DataFrame(rows_seas_d).to_csv(TABLES_DIR / "extra_metricas_diarias_estaciones_anio.csv", index=False)

    print(f"[OK] extra_metricas_distancia_mar.csv & extra_metricas_estaciones_anio.csv")
    return df_dist, df_seas


def fit_ked_cv(
    df_monthly: pd.DataFrame,
    winner_sat_map: dict[int, str],
    use_pisco_drift: bool,
    group_col: str,
) -> pd.DataFrame:
    """
    Reproduce fielmente el esquema KED/Residual Kriging de la Fase 4 con dos opciones:
      - use_pisco_drift=True  : deriva [1, sat_winner, pisco_v3, elev_km] (KED completo oficial)
      - use_pisco_drift=False : deriva [1, sat_winner, elev_km] (KED satelital puro, independiente de PISCOp)
    Y permite validación cruzada espacial tanto por estación (LOSO-CV, group_col='station_code')
    como por cuenca completa (LOBO-CV, group_col='basin_code').
    """
    df = df_monthly.copy().reset_index(drop=True)
    df["winner_sat_name"] = df["altitudinal_zone"].map(winner_sat_map)
    df["sat_winner_mm"] = 0.0
    for z_id, sat_name in winner_sat_map.items():
        mask_z = df["altitudinal_zone"] == z_id
        df.loc[mask_z, "sat_winner_mm"] = df.loc[mask_z, f"{sat_name}_mm"]

    df["x_km"] = (df["lon"] - (-78.0)) * 108.5
    df["y_km"] = (df["lat"] - (-13.5)) * 110.6
    df["elev_km"] = df["elevation"] / 1000.0
    df["pred_drift"] = np.nan
    df["pred_ked"] = np.nan
    df["ked_std"] = np.nan

    def build_X(sub: pd.DataFrame) -> np.ndarray:
        cols = [np.ones(len(sub)), sub["sat_winner_mm"].values]
        if use_pisco_drift:
            cols.append(sub["pisco_v3_mm"].values)
        cols.append(sub["elev_km"].values)
        return np.column_stack(cols)

    groups = sorted(df[group_col].unique())
    for g_val in groups:
        te_mask = df[group_col] == g_val
        tr_mask = ~te_mask
        df_tr = df[tr_mask].copy()
        df_te = df[te_mask].copy()

        drift_tr = np.zeros(len(df_tr), dtype=np.float64)
        drift_te = np.zeros(len(df_te), dtype=np.float64)

        for z_id in [1, 2, 3, 4]:
            idx_tr_z = df_tr["altitudinal_zone"].values == z_id
            idx_te_z = df_te["altitudinal_zone"].values == z_id
            if np.sum(idx_tr_z) < 10:
                idx_tr_z = np.ones(len(df_tr), dtype=bool)
            X_tr_z = build_X(df_tr.loc[idx_tr_z])
            y_tr_z = df_tr.loc[idx_tr_z, "obs_month_mm"].values
            beta_z, _, _, _ = np.linalg.lstsq(X_tr_z, y_tr_z, rcond=None)
            drift_tr[idx_tr_z] = np.maximum(0.0, X_tr_z @ beta_z)
            if np.any(idx_te_z):
                X_te_z = build_X(df_te.loc[idx_te_z])
                drift_te[idx_te_z] = np.maximum(0.0, X_te_z @ beta_z)

        df_tr["res_drift"] = df_tr["obs_month_mm"].values - drift_tr
        pred_ked_te = np.copy(drift_te)
        std_ked_te = np.zeros(len(df_te), dtype=np.float64)

        for ym, te_ym in df_te.groupby("year_month"):
            local_idx = df_te.index.get_indexer(te_ym.index)
            tr_ym_all = df_tr[df_tr["year_month"] == ym]
            # Handle multiple zones in one basin during LOBO
            for st_c, te_st in te_ym.groupby("station_code"):
                st_idx = df_te.index.get_indexer(te_st.index)
                te_zone = int(te_st["altitudinal_zone"].iloc[0])
                if te_zone <= 2:
                    tr_ym = tr_ym_all[tr_ym_all["altitudinal_zone"] <= 2]
                    rng_k = 28.0
                else:
                    tr_ym = tr_ym_all[tr_ym_all["altitudinal_zone"] >= 3]
                    rng_k = 42.0
                if len(tr_ym) < 3:
                    tr_ym = tr_ym_all
                if len(tr_ym) < 3:
                    std_ked_te[st_idx] = 12.0
                    continue
                coords_tr = tr_ym[["x_km", "y_km"]].values
                coords_te = te_st[["x_km", "y_km"]].values
                res_vals = tr_ym["res_drift"].values
                var_emp = float(max(np.var(res_vals), 4.0))
                rk_hat, rk_var = solve_ordinary_kriging(
                    coords_tr, res_vals, coords_te,
                    nugget=0.25 * var_emp, sill=0.75 * var_emp, range_km=rng_k
                )
                is_dry_coast = (te_st["altitudinal_zone"].values == 1) & (
                    te_st["month"].isin([5, 6, 7, 8, 9, 10]).values
                )
                gate = np.where(is_dry_coast & (te_st["sat_winner_mm"].values < 3.5), 0.0, 1.0)
                pred_ked_te[st_idx] = np.maximum(0.0, (drift_te[st_idx] + rk_hat) * gate)
                std_ked_te[st_idx] = np.sqrt(rk_var)

        df.loc[te_mask, "pred_drift"] = drift_te
        df.loc[te_mask, "pred_ked"] = pred_ked_te
        df.loc[te_mask, "ked_std"] = std_ked_te

    return df


def compute_r2(sim: np.ndarray, obs: np.ndarray) -> float:
    mask = np.isfinite(sim) & np.isfinite(obs)
    s, o = sim[mask], obs[mask]
    ss_res = np.sum((o - s) ** 2)
    ss_tot = np.sum((o - np.mean(o)) ** 2)
    return float(1.0 - ss_res / ss_tot) if ss_tot > 0 else np.nan


def run_ked_ablation_and_lobo(df_monthly: pd.DataFrame, df_master_zone: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    winner_sat_map = dict(
        zip(df_master_zone["altitudinal_zone_id"], df_master_zone["ganador_mensual_satelite_puro"])
    )

    loso_full = fit_ked_cv(df_monthly, winner_sat_map, use_pisco_drift=True, group_col="station_code")
    lobo_full = fit_ked_cv(df_monthly, winner_sat_map, use_pisco_drift=True, group_col="basin_code")
    loso_pure = fit_ked_cv(df_monthly, winner_sat_map, use_pisco_drift=False, group_col="station_code")
    lobo_pure = fit_ked_cv(df_monthly, winner_sat_map, use_pisco_drift=False, group_col="basin_code")

    # Save pure KED LOSO predictions for bias-altitude analysis & plotting
    df_merged = loso_full.copy()
    df_merged["pred_drift_full"] = loso_full["pred_drift"]
    df_merged["pred_ked_full"] = loso_full["pred_ked"]
    df_merged["ked_std_full"] = loso_full["ked_std"]
    df_merged["pred_drift_pure"] = loso_pure["pred_drift"]
    df_merged["pred_ked_pure"] = loso_pure["pred_ked"]
    df_merged["ked_std_pure"] = loso_pure["ked_std"]
    df_merged["pred_ked_full_lobo"] = lobo_full["pred_ked"]
    df_merged["pred_ked_pure_lobo"] = lobo_pure["pred_ked"]
    df_merged.to_csv(DATA_PROC_DIR / "extra_ked_ablation_predictions.csv", index=False)

    # Summary table
    obs = df_merged["obs_month_mm"].values
    obs_d = (df_merged["obs_month_mm"] / df_merged["n_valid_days"]).values

    specs = [
        ("CHIRPS v2.0 (0.05°, nativo)", df_merged["chirps_v2_mm"].values, None),
        ("GPM IMERG V07 (0.10°, nativo)", df_merged["gpm_imerg_mm"].values, None),
        ("PERSIANN-CDR (0.25°, nativo)", df_merged["persiann_cdr_mm"].values, None),
        ("PISCOp v3.0 (0.10°, referencia)", df_merged["pisco_v3_mm"].values, None),
        ("Campo base satélite ganador zonal", df_merged["sat_winner_mm"].values, None),
        ("Deriva satélite puro + DEM (sin kriging)", df_merged["pred_drift_pure"].values, lobo_pure["pred_drift"].values),
        ("KED satelital puro (sin PISCOp)", df_merged["pred_ked_pure"].values, df_merged["pred_ked_pure_lobo"].values),
        ("Deriva satélite + PISCOp + DEM (sin kriging)", df_merged["pred_drift_full"].values, lobo_full["pred_drift"].values),
        ("KED completo (satélite + PISCOp + DEM)", df_merged["pred_ked_full"].values, df_merged["pred_ked_full_lobo"].values),
    ]
    rows = []
    for name, s_loso, s_lobo in specs:
        ml = compute_continuous_hd(s_loso, obs)
        mld = compute_continuous_hd(s_loso / df_merged["n_valid_days"].values, obs_d)
        row = {
            "model": name,
            "LOSO_R2": round(compute_r2(s_loso, obs), 4),
            "LOSO_RMSE_mm_mes": round(ml["RMSE_mm"], 2),
            "LOSO_MAE_mm_mes": round(ml["MAE_mm"], 2),
            "LOSO_RMSE_mm_d": mld["RMSE_mm"],
            "LOSO_r": ml["r_pearson"],
            "LOSO_KGE": ml["KGE"],
            "LOSO_PBIAS_pct": ml["PBIAS_pct"],
        }
        if s_lobo is not None:
            mb = compute_continuous_hd(s_lobo, obs)
            row["LOBO_R2"] = round(compute_r2(s_lobo, obs), 4)
            row["LOBO_RMSE_mm_mes"] = round(mb["RMSE_mm"], 2)
            row["LOBO_KGE"] = mb["KGE"]
            row["LOBO_PBIAS_pct"] = mb["PBIAS_pct"]
        else:
            row["LOBO_R2"] = np.nan
            row["LOBO_RMSE_mm_mes"] = np.nan
            row["LOBO_KGE"] = np.nan
            row["LOBO_PBIAS_pct"] = np.nan
        rows.append(row)
    df_ablation = pd.DataFrame(rows)
    df_ablation.to_csv(TABLES_DIR / "extra_ked_ablacion_loso_lobo.csv", index=False)

    # Basin-by-basin LOBO vs LOSO vs best raw satellite
    basin_rows = []
    for b_code, sub in df_merged.groupby("basin_code"):
        b_name = sub["basin_name"].iloc[0]
        n_st = int(sub["station_code"].nunique())
        best_raw_name, best_raw_rmse = None, 1e9
        for p in ["chirps_v2", "gpm_imerg", "persiann_cdr"]:
            mp = compute_continuous_metrics(sub[f"{p}_mm"].values, sub["obs_month_mm"].values)
            if mp["RMSE_mm"] < best_raw_rmse:
                best_raw_rmse = mp["RMSE_mm"]
                best_raw_name = PRODUCT_SHORT[p]
        m_pisco = compute_continuous_metrics(sub["pisco_v3_mm"].values, sub["obs_month_mm"].values)
        m_kp_loso = compute_continuous_metrics(sub["pred_ked_pure"].values, sub["obs_month_mm"].values)
        m_kp_lobo = compute_continuous_metrics(sub["pred_ked_pure_lobo"].values, sub["obs_month_mm"].values)
        m_kf_loso = compute_continuous_metrics(sub["pred_ked_full"].values, sub["obs_month_mm"].values)
        m_kf_lobo = compute_continuous_metrics(sub["pred_ked_full_lobo"].values, sub["obs_month_mm"].values)
        basin_rows.append({
            "basin_code": int(b_code),
            "basin_name": b_name,
            "n_stations": n_st,
            "n_months": len(sub),
            "best_raw_sat": best_raw_name,
            "best_raw_RMSE": best_raw_rmse,
            "PISCO_RMSE": m_pisco["RMSE_mm"],
            "PISCO_KGE": m_pisco["KGE"],
            "KED_puro_LOSO_RMSE": m_kp_loso["RMSE_mm"],
            "KED_puro_LOSO_KGE": m_kp_loso["KGE"],
            "KED_puro_LOBO_RMSE": m_kp_lobo["RMSE_mm"],
            "KED_puro_LOBO_KGE": m_kp_lobo["KGE"],
            "KED_full_LOSO_RMSE": m_kf_loso["RMSE_mm"],
            "KED_full_LOSO_KGE": m_kf_loso["KGE"],
            "KED_full_LOBO_RMSE": m_kf_lobo["RMSE_mm"],
            "KED_full_LOBO_KGE": m_kf_lobo["KGE"],
            "mejora_KED_full_vs_raw_pct": round(100.0 * (best_raw_rmse - m_kf_loso["RMSE_mm"]) / best_raw_rmse, 1),
            "mejora_KED_puro_vs_raw_pct": round(100.0 * (best_raw_rmse - m_kp_loso["RMSE_mm"]) / best_raw_rmse, 1),
        })
    df_lobo_basin = pd.DataFrame(basin_rows)
    df_lobo_basin.to_csv(TABLES_DIR / "extra_ked_lobo_por_cuenca.csv", index=False)

    # Recommendation by floor x season (Húmeda Dic-Abr vs Seca May-Nov)
    rec_rows = []
    for z_id in [1, 2, 3, 4]:
        for s_code, s_lbl in [("AVENIDAS_DIC_ABR", "Húmeda (Dic–Abr)"), ("ESTIAJE_MAY_NOV", "Seca (May–Nov)")]:
            sub = df_merged[(df_merged["altitudinal_zone"] == z_id) & (df_merged["season"] == s_code)]
            if len(sub) < 10:
                continue
            best_raw, best_rmse, best_kge = None, 1e9, np.nan
            for p in ["chirps_v2", "gpm_imerg", "persiann_cdr"]:
                mp = compute_continuous_metrics(sub[f"{p}_mm"].values, sub["obs_month_mm"].values)
                if mp["RMSE_mm"] < best_rmse:
                    best_rmse = mp["RMSE_mm"]
                    best_kge = mp["KGE"]
                    best_raw = PRODUCT_SHORT[p]
            m_kp = compute_continuous_metrics(sub["pred_ked_pure"].values, sub["obs_month_mm"].values)
            m_kf = compute_continuous_metrics(sub["pred_ked_full"].values, sub["obs_month_mm"].values)
            mejora_kf = 100.0 * (best_rmse - m_kf["RMSE_mm"]) / best_rmse if best_rmse > 0 else 0.0
            mejora_kp = 100.0 * (best_rmse - m_kp["RMSE_mm"]) / best_rmse if best_rmse > 0 else 0.0
            rec_rows.append({
                "altitudinal_zone_id": z_id,
                "altitudinal_zone": ZONE_NAMES[z_id],
                "season": s_lbl,
                "n_months": len(sub),
                "n_stations": int(sub["station_code"].nunique()),
                "best_raw_sat": best_raw,
                "best_raw_RMSE": best_rmse,
                "best_raw_KGE": best_kge,
                "KED_puro_RMSE": m_kp["RMSE_mm"],
                "KED_puro_KGE": m_kp["KGE"],
                "mejora_KED_puro_pct": round(mejora_kp, 1),
                "KED_full_RMSE": m_kf["RMSE_mm"],
                "KED_full_KGE": m_kf["KGE"],
                "mejora_KED_full_pct": round(mejora_kf, 1),
                "recomendacion_5pct": "KED completo" if mejora_kf >= 5.0 else f"{best_raw} crudo",
            })
    df_rec = pd.DataFrame(rec_rows)
    df_rec.to_csv(TABLES_DIR / "extra_recomendacion_piso_temporada.csv", index=False)

    print("[OK] extra_ked_ablacion_loso_lobo.csv, extra_ked_lobo_por_cuenca.csv, extra_recomendacion_piso_temporada.csv")
    return df_merged, df_ablation, df_lobo_basin


def run_bias_vs_altitude(df_merged: pd.DataFrame) -> pd.DataFrame:
    # Per-station mean bias (sim - obs) vs elevation (km)
    st_rows = []
    model_cols = [
        ("CHIRPS v2.0", "chirps_v2_mm"),
        ("GPM IMERG V07", "gpm_imerg_mm"),
        ("PERSIANN-CDR", "persiann_cdr_mm"),
        ("PISCOp v3.0", "pisco_v3_mm"),
        ("KED satelital puro", "pred_ked_pure"),
        ("KED completo", "pred_ked_full"),
    ]
    rows = []
    for label, col in model_cols:
        grp = df_merged.groupby("station_code").agg(
            elev_km=("elevation", lambda x: x.iloc[0] / 1000.0),
            bias_mm_mes=(col, lambda s: float(np.mean(s.values - df_merged.loc[s.index, "obs_month_mm"].values))),
            bias_mm_d=(col, lambda s: float(np.mean((s.values - df_merged.loc[s.index, "obs_month_mm"].values) / df_merged.loc[s.index, "n_valid_days"].values))),
        ).reset_index()
        res_m = stats.linregress(grp["elev_km"].values, grp["bias_mm_mes"].values)
        res_d = stats.linregress(grp["elev_km"].values, grp["bias_mm_d"].values)
        rows.append({
            "model": label,
            "n_stations": len(grp),
            "slope_mm_mes_per_km": round(res_m.slope, 3),
            "slope_mm_d_per_km": round(res_d.slope, 4),
            "r_pearson": round(res_m.rvalue, 4),
            "p_value": round(res_m.pvalue, 5),
            "mean_bias_mm_mes": round(grp["bias_mm_mes"].mean(), 3),
            "mean_bias_mm_d": round(grp["bias_mm_d"].mean(), 4),
        })
    out = pd.DataFrame(rows)
    out.to_csv(TABLES_DIR / "extra_pendiente_sesgo_altitud.csv", index=False)
    print("[OK] extra_pendiente_sesgo_altitud.csv")
    return out


def run_completeness_sensitivity(df_daily: pd.DataFrame, winner_sat_map: dict[int, str]) -> pd.DataFrame:
    d = df_daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    d["days_in_month"] = d["date"].dt.days_in_month
    agg = d.groupby(
        ["station_code", "station_name", "basin_code", "basin_name", "altitudinal_zone",
         "lat", "lon", "elevation", "year", "month", "days_in_month", "season"],
        as_index=False,
    ).agg(
        n_valid_days=("precip_obs_mm", "count"),
        obs_month_mm=("precip_obs_mm", "sum"),
        chirps_v2_mm=("chirps_v2_mm", "sum"),
        gpm_imerg_mm=("gpm_imerg_mm", "sum"),
        persiann_cdr_mm=("persiann_cdr_mm", "sum"),
        pisco_v3_mm=("pisco_v3_mm", "sum"),
    )
    agg["completeness"] = agg["n_valid_days"] / agg["days_in_month"]
    agg["year_month"] = agg["year"].astype(str) + "-" + agg["month"].astype(str).str.zfill(2)

    rows = []
    for lbl, mask in [
        (">= 50% días válidos", agg["completeness"] >= 0.50),
        (">= 85% días válidos (oficial)", agg["completeness"] >= 0.85),
        (">= 25 días válidos", agg["n_valid_days"] >= 25),
    ]:
        sub = agg[mask].copy().reset_index(drop=True)
        # Drop any row with NaN in pisco/sat
        sub = sub.dropna(subset=["obs_month_mm", "chirps_v2_mm", "gpm_imerg_mm", "persiann_cdr_mm", "pisco_v3_mm"])
        ked_f = fit_ked_cv(sub, winner_sat_map, use_pisco_drift=True, group_col="station_code")
        ked_p = fit_ked_cv(sub, winner_sat_map, use_pisco_drift=False, group_col="station_code")
        mc = compute_continuous_metrics(sub["chirps_v2_mm"].values, sub["obs_month_mm"].values)
        mkf = compute_continuous_metrics(ked_f["pred_ked"].values, ked_f["obs_month_mm"].values)
        mkp = compute_continuous_metrics(ked_p["pred_ked"].values, ked_p["obs_month_mm"].values)
        rows.append({
            "criterio": lbl,
            "n_station_months": len(sub),
            "CHIRPS_KGE": mc["KGE"],
            "CHIRPS_RMSE": mc["RMSE_mm"],
            "KED_puro_KGE": mkp["KGE"],
            "KED_puro_RMSE": mkp["RMSE_mm"],
            "KED_full_KGE": mkf["KGE"],
            "KED_full_RMSE": mkf["RMSE_mm"],
        })
    out = pd.DataFrame(rows)
    out.to_csv(TABLES_DIR / "extra_sensibilidad_completitud.csv", index=False)
    print("[OK] extra_sensibilidad_completitud.csv")
    return out


def run_grid_climatology_and_coverage(df_monthly: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ds = xr.open_dataset(RASTERS_DIR / "ana_lima_ked_corrected_and_uncertainty_2020_2026.nc")
    months = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Set", "Oct", "Nov", "Dic"]
    rows_c = []
    for i, m_name in enumerate(months):
        base = float(ds["sat_base_monthly_mm"].isel(month=i).mean(skipna=True).values)
        ked = float(ds["precip_ked_corrected_monthly_mm"].isel(month=i).mean(skipna=True).values)
        sig = float(ds["kriging_std_error_monthly_mm"].isel(month=i).mean(skipna=True).values)
        rows_c.append({
            "month": i + 1,
            "month_name": m_name,
            "sat_base_mm_mes": round(base, 2),
            "ked_mm_mes": round(ked, 2),
            "diff_ked_minus_base_mm_mes": round(ked - base, 2),
            "sigma_ked_mm_mes": round(sig, 2),
        })
    df_clim = pd.DataFrame(rows_c)
    df_clim.to_csv(TABLES_DIR / "extra_climatologia_mensual_grilla.csv", index=False)

    # Station coverage by floor using exact raster domain
    zone_arr = ds["altitudinal_zone"].values
    dist_arr = ds["distance_to_nearest_station_km"].values
    shad_arr = ds["instrumental_shadow_zone_mask"].values
    valid = ~np.isnan(zone_arr)
    # Approximate pixel area in km2 at latitude ~ -12 deg
    dlat_km = abs(float(ds.lat.values[1] - ds.lat.values[0])) * 110.6
    dlon_km = abs(float(ds.lon.values[1] - ds.lon.values[0])) * 111.3 * np.cos(np.deg2rad(-12.0))
    px_area = dlat_km * dlon_km
    total_area = float(np.sum(valid)) * px_area
    st_meta = df_monthly[["station_code", "altitudinal_zone"]].drop_duplicates("station_code")
    total_st = len(st_meta)

    cov_rows = []
    for z_id in [1, 2, 3, 4]:
        mz = zone_arr == z_id
        area_z = float(np.sum(mz)) * px_area
        n_st_z = int(np.sum(st_meta["altitudinal_zone"] == z_id))
        d_vals = dist_arr[mz & np.isfinite(dist_arr)]
        s_vals = shad_arr[mz & np.isfinite(shad_arr)]
        cov_rows.append({
            "altitudinal_zone_id": z_id,
            "altitudinal_zone": ZONE_NAMES[z_id],
            "area_km2": round(area_z, 0),
            "pct_area": round(100.0 * area_z / total_area, 1),
            "n_stations": n_st_z,
            "pct_stations": round(100.0 * n_st_z / total_st, 1),
            "stations_per_1000km2": round(1000.0 * n_st_z / area_z, 2) if area_z > 0 else 0.0,
            "mean_dist_km": round(float(np.mean(d_vals)), 2),
            "pct_gt_25km": round(100.0 * float(np.mean(d_vals >= 25.0)), 1),
            "pct_gt_50km": round(100.0 * float(np.mean(d_vals >= 50.0)), 1),
            "pct_shadow": round(100.0 * float(np.mean(s_vals > 0.5)), 1),
        })
    df_cov = pd.DataFrame(cov_rows)
    df_cov.to_csv(TABLES_DIR / "extra_cobertura_estaciones_piso.csv", index=False)
    print("[OK] extra_climatologia_mensual_grilla.csv & extra_cobertura_estaciones_piso.csv")
    return df_clim, df_cov


def main() -> None:
    df_daily = pd.read_csv(DATA_PROC_DIR / "native_daily_station_satellite_2020_2026.csv")
    df_monthly = pd.read_csv(DATA_PROC_DIR / "native_monthly_station_satellite_2020_2026.csv")
    df_master_zone = pd.read_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_piso_altitudinal.csv")
    winner_sat_map = dict(
        zip(df_master_zone["altitudinal_zone_id"], df_master_zone["ganador_mensual_satelite_puro"])
    )

    print("1. Reconciliando métricas categóricas diarias...")
    run_daily_reconciled(df_daily)

    print("2. Calculando desempeño por escala temporal (diaria, pentadal, decadal, mensual)...")
    ts = run_temporal_scales(df_daily, df_monthly)
    print(ts.to_string(index=False))

    print("\n3. Calculando estratificación por distancia al mar y estación del año (DEF/MAM/JJA/SON)...")
    df_dist, df_seas = run_stratifications_dist_and_season(df_monthly, df_daily)
    print("\n--- Distancia al mar (mensual) ---")
    print(df_dist[["dist_class", "n_stations", "n_months", "product_label", "KGE", "RMSE_mm_mes", "PBIAS_pct"]].to_string(index=False))
    print("\n--- Estación del año (mensual) ---")
    print(df_seas[["season_trim", "n_months", "product_label", "KGE", "RMSE_mm_mes", "PBIAS_pct"]].to_string(index=False))

    print("\n4. Ejecutando ablación KED y validación cruzada LOSO-CV / LOBO-CV...")
    df_merged, df_ablation, df_lobo_basin = run_ked_ablation_and_lobo(df_monthly, df_master_zone)
    print("\n--- Ablación KED (LOSO y LOBO) ---")
    print(df_ablation.to_string(index=False))
    print("\n--- LOBO por cuenca ---")
    print(df_lobo_basin[["basin_name", "n_stations", "best_raw_sat", "best_raw_RMSE", "KED_puro_LOSO_RMSE", "KED_puro_LOBO_RMSE", "KED_full_LOSO_RMSE", "KED_full_LOBO_RMSE"]].to_string(index=False))

    print("\n5. Calculando pendiente del sesgo vs. altitud...")
    df_slope = run_bias_vs_altitude(df_merged)
    print(df_slope.to_string(index=False))

    print("\n6. Ejecutando prueba de sensibilidad de completitud mensual...")
    df_sens = run_completeness_sensitivity(df_daily, winner_sat_map)
    print(df_sens.to_string(index=False))

    print("\n7. Resumiendo climatología mensual en grilla KED y cobertura por piso...")
    df_clim, df_cov = run_grid_climatology_and_coverage(df_monthly)
    print("\n--- Cobertura ---")
    print(df_cov.to_string(index=False))
    print("\n--- Climatología ---")
    print(df_clim.to_string(index=False))
    print("\nALL EXTRA ANALYSES COMPLETED!")


if __name__ == "__main__":
    main()
