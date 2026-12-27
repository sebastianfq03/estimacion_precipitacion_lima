"""
FASE 2: EVALUACIÓN COMPARATIVA DUAL (DIARIA Y MENSUAL) EN ESCALA NATIVA
-----------------------------------------------------------------------
1. Escala Diaria (Orientada a Alerta Temprana y Huaicos):
   - Umbrales: Lluvia ligera (>= 0.1 mm/día), lluvia moderada (>= 1.0 mm/día),
     y eventos extremos/activación de quebradas (Percentil 90 local húmedo o >= 10.0 mm/día).
   - Métricas Categóricas:
     * Probabilidad de Detección: POD = H / (H + M)
     * Razón de Falsas Alarmas: FAR = F / (H + F)
     * Índice de Éxito Crítico: CSI = H / (H + M + F)
     * Bias de Frecuencia: FBIAS = (H + F) / (H + M)
   - Diagnóstico específico de la Costa (Chala 0-800 m): Identificación de la tasa de falsa alarma
     inducida por la niebla/estratocúmulos costeros en PERSIANN-CDR e IMERG.
2. Escala Mensual (Orientada a Balance Hídrico y Gestión de Cuencas):
   - Métricas Continuas:
     * Eficiencia de Kling-Gupta (KGE) y descomposición en correlación (r), sesgo relativo (beta) y variabilidad (gamma).
     * Coeficiente de Correlación de Pearson (r).
     * Raíz del Error Cuadrático Medio (RMSE) y Error Absoluto Medio (MAE).
     * Porcentaje de Sesgo Relativo: PBIAS = sum(Sim - Obs) / sum(Obs) * 100.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config.settings import (
    DATA_PROC_DIR,
    TABLES_DIR,
    NATIVE_RESOLUTIONS_DEG,
    PRODUCT_LABELS,
    ALTITUDINAL_ZONES,
    DAILY_THRESHOLDS_MM,
)


PRODUCTS = ["chirps_v2", "gpm_imerg", "persiann_cdr", "pisco_v3"]


def compute_categorical_metrics(sim: np.ndarray, obs: np.ndarray, threshold: float) -> dict[str, float]:
    """
    Calcula las métricas categóricas estándar de contingencia hidrometeorológica:
      - H (Hits): Sim >= T y Obs >= T
      - M (Misses): Sim < T y Obs >= T
      - F (False Alarms): Sim >= T y Obs < T
      - CN (Correct Negatives): Sim < T y Obs < T
      - POD = H / (H + M)
      - FAR = F / (H + F)
      - CSI = H / (H + M + F)
      - FBIAS = (H + F) / (H + M)
    """
    mask = (~np.isnan(sim)) & (~np.isnan(obs))
    s = sim[mask]
    o = obs[mask]

    if len(o) == 0:
        return {}

    hits = int(np.sum((s >= threshold) & (o >= threshold)))
    misses = int(np.sum((s < threshold) & (o >= threshold)))
    false_alarms = int(np.sum((s >= threshold) & (o < threshold)))
    correct_neg = int(np.sum((s < threshold) & (o < threshold)))

    pod = float(hits / (hits + misses)) if (hits + misses) > 0 else np.nan
    far = float(false_alarms / (hits + false_alarms)) if (hits + false_alarms) > 0 else 0.0
    csi = float(hits / (hits + misses + false_alarms)) if (hits + misses + false_alarms) > 0 else np.nan
    fbias = float((hits + false_alarms) / (hits + misses)) if (hits + misses) > 0 else np.nan

    return {
        "n_days": len(o),
        "hits_H": hits,
        "misses_M": misses,
        "false_alarms_F": false_alarms,
        "correct_neg_CN": correct_neg,
        "POD": round(pod, 4) if not np.isnan(pod) else np.nan,
        "FAR": round(far, 4) if not np.isnan(far) else np.nan,
        "CSI": round(csi, 4) if not np.isnan(csi) else np.nan,
        "FBIAS": round(fbias, 4) if not np.isnan(fbias) else np.nan,
    }


def compute_continuous_metrics(sim: np.ndarray, obs: np.ndarray) -> dict[str, float]:
    """
    Calcula las métricas continuas de evaluación hidrológica mensual/diaria:
      - KGE = 1 - sqrt((r - 1)^2 + (beta - 1)^2 + (gamma - 1)^2)
      - r: Correlación lineal de Pearson
      - beta = mu_sim / mu_obs (razón de sesgo)
      - gamma = (CV_sim) / (CV_obs) = (sigma_sim / mu_sim) / (sigma_obs / mu_obs)
      - RMSE, MAE y PBIAS (%) = 100 * sum(Sim - Obs) / sum(Obs)
    """
    mask = (~np.isnan(sim)) & (~np.isnan(obs))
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
    pbias = float(100.0 * np.sum(s - o) / sum_o) if sum_o > 1e-6 else 0.0

    r = float(np.corrcoef(s, o)[0, 1]) if (std_o > 1e-6 and std_s > 1e-6) else 0.0
    beta = float(mean_s / mean_o) if mean_o > 1e-6 else np.nan
    cv_o = std_o / mean_o if mean_o > 1e-6 else np.nan
    cv_s = std_s / mean_s if mean_s > 1e-6 else np.nan
    gamma = float(cv_s / cv_o) if (not np.isnan(cv_o) and cv_o > 1e-6 and not np.isnan(cv_s)) else np.nan

    if not np.isnan(beta) and not np.isnan(gamma):
        kge = float(1.0 - np.sqrt((r - 1.0) ** 2 + (beta - 1.0) ** 2 + (gamma - 1.0) ** 2))
    else:
        kge = np.nan

    return {
        "n_samples": len(o),
        "obs_mean_mm": round(mean_o, 2),
        "sim_mean_mm": round(mean_s, 2),
        "KGE": round(kge, 4) if not np.isnan(kge) else np.nan,
        "r_pearson": round(r, 4),
        "beta_bias_ratio": round(beta, 4) if not np.isnan(beta) else np.nan,
        "gamma_var_ratio": round(gamma, 4) if not np.isnan(gamma) else np.nan,
        "RMSE_mm": round(rmse, 2),
        "MAE_mm": round(mae, 2),
        "PBIAS_pct": round(pbias, 2),
    }


def evaluate_daily_categorical_and_coastal_fog(df_daily: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Evalúa el desempeño diario categórico (POD, FAR, CSI, FBIAS):
      1. Por Piso Altitudinal y Umbral (0.1 mm, 1.0 mm, 10.0 mm y Percentil 90 local).
      2. Por Cuenca Hidrográfica (7 cuencas ANA).
      3. Diagnóstico específico de la Costa (Chala, 0-800 m s.n.m.) diferenciando Avenidas vs. Invierno/Estiaje
         para cuantificar las falsas alarmas por nubosidad estratocumular en PERSIANN-CDR e IMERG.
    """
    print("=" * 78)
    print("FASE 2.1: EVALUACIÓN ESCALA DIARIA (POD, FAR, CSI, FBIAS Y DIAGNÓSTICO COSTERO)")
    print("=" * 78)

    # Calcular Percentil 90 de días húmedos (>= 1.0 mm) por piso altitudinal para eventos extremos relativos
    p90_by_zone = {}
    for z_id in sorted(ALTITUDINAL_ZONES.keys()):
        wet_z = df_daily[(df_daily["altitudinal_zone"] == z_id) & (df_daily["precip_obs_mm"] >= 1.0)]["precip_obs_mm"]
        p90_by_zone[z_id] = round(float(np.percentile(wet_z, 90)), 2) if len(wet_z) >= 10 else 5.0

    rows_zone_daily = []
    for z_id, z_info in ALTITUDINAL_ZONES.items():
        sub_z = df_daily[df_daily["altitudinal_zone"] == z_id]
        thresh_dict = {
            "1_Ligera (>=0.1 mm/d)": DAILY_THRESHOLDS_MM["ligera_0p1mm"],
            "2_Moderada (>=1.0 mm/d)": DAILY_THRESHOLDS_MM["moderada_1p0mm"],
            "3_Extrema (>=10.0 mm/d)": DAILY_THRESHOLDS_MM["extrema_10p0mm"],
            f"4_P90_Zonal (>={p90_by_zone[z_id]} mm/d)": p90_by_zone[z_id],
        }
        for t_label, t_val in thresh_dict.items():
            for prod in PRODUCTS:
                m_cat = compute_categorical_metrics(
                    sub_z[f"{prod}_mm"].values, sub_z["precip_obs_mm"].values, threshold=t_val
                )
                rows_zone_daily.append(
                    {
                        "altitudinal_zone_id": z_id,
                        "altitudinal_zone": z_info["name"],
                        "threshold_label": t_label,
                        "threshold_mm": t_val,
                        "product": prod,
                        "product_label": PRODUCT_LABELS[prod],
                        "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                        **m_cat,
                    }
                )

    df_daily_by_zone = pd.DataFrame(rows_zone_daily)
    df_daily_by_zone.to_csv(TABLES_DIR / "fase2_metricas_diarias_por_piso_y_umbral.csv", index=False)

    # Desempeño diario por Cuenca Hidrográfica en los 3 umbrales estándar
    rows_basin_daily = []
    for (b_code, b_name), sub_b in df_daily.groupby(["basin_code", "basin_name"]):
        for t_label, t_val in [
            ("Ligera (>=0.1 mm/d)", 0.1),
            ("Moderada (>=1.0 mm/d)", 1.0),
            ("Extrema_Huaico (>=10.0 mm/d)", 10.0),
        ]:
            for prod in PRODUCTS:
                m_cat = compute_categorical_metrics(
                    sub_b[f"{prod}_mm"].values, sub_b["precip_obs_mm"].values, threshold=t_val
                )
                rows_basin_daily.append(
                    {
                        "basin_code": int(b_code),
                        "basin_name": b_name,
                        "threshold_label": t_label,
                        "threshold_mm": t_val,
                        "product": prod,
                        "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                        **m_cat,
                    }
                )

    df_daily_by_basin = pd.DataFrame(rows_basin_daily)
    df_daily_by_basin.to_csv(TABLES_DIR / "fase2_metricas_diarias_por_cuenca.csv", index=False)

    # Diagnóstico específico de la Costa (Chala: 0-800 m s.n.m.) por temporada y umbral
    df_coast = df_daily[df_daily["altitudinal_zone"] == 1].copy()
    fog_rows = []
    for season_label, df_s in [
        ("ANUAL_COMPLETO", df_coast),
        ("INVIERNO_ESTRATOCUMULOS (May-Nov)", df_coast[df_coast["season"] == "ESTIAJE_MAY_NOV"]),
        ("VERANO_AVENIDAS (Dic-Abr)", df_coast[df_coast["season"] == "AVENIDAS_DIC_ABR"]),
    ]:
        for t_val in [0.1, 1.0]:
            for prod in PRODUCTS:
                m_c = compute_categorical_metrics(
                    df_s[f"{prod}_mm"].values, df_s["precip_obs_mm"].values, threshold=t_val
                )
                obs_wet_freq = 100.0 * (m_c["hits_H"] + m_c["misses_M"]) / max(m_c["n_days"], 1)
                sim_wet_freq = 100.0 * (m_c["hits_H"] + m_c["false_alarms_F"]) / max(m_c["n_days"], 1)
                fog_rows.append(
                    {
                        "period_regime": season_label,
                        "threshold_mm": t_val,
                        "product": prod,
                        "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                        "n_station_days": m_c["n_days"],
                        "obs_rainy_days_pct": round(obs_wet_freq, 2),
                        "sat_rainy_days_pct": round(sim_wet_freq, 2),
                        "false_alarms_count": m_c["false_alarms_F"],
                        "hits_count": m_c["hits_H"],
                        "POD": m_c["POD"],
                        "FAR": m_c["FAR"],
                        "CSI": m_c["CSI"],
                        "FBIAS": m_c["FBIAS"],
                    }
                )

    df_coastal_fog = pd.DataFrame(fog_rows)
    df_coastal_fog.to_csv(TABLES_DIR / "fase2_diagnostico_costa_falsa_alarma_estratocumulos.csv", index=False)

    print("\n--- DIAGNÓSTICO DE COSTA ÁRIDA (CHALA 0-800 m): FALSAS ALARMAS POR ESTRATOCÚMULOS (>=1.0 mm/día) ---")
    print(
        df_coastal_fog[df_coastal_fog["threshold_mm"] == 1.0][
            ["period_regime", "product", "obs_rainy_days_pct", "sat_rainy_days_pct", "POD", "FAR", "CSI", "FBIAS"]
        ].to_string(index=False)
    )

    return df_daily_by_zone, df_daily_by_basin, df_coastal_fog


def evaluate_monthly_continuous(df_monthly: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Evalúa el desempeño continuo a escala mensual (KGE con r, beta, gamma, RMSE, MAE, PBIAS):
      1. Global y por Piso Altitudinal (Chala, Yunga, Quechua/Suni, Puna).
      2. Por Cuenca Hidrográfica (7 cuencas ANA).
      3. Por Estacionalidad (Avenidas Dic-Abr vs. Estiaje May-Nov) y por Estación individual.
    """
    print("\n" + "=" * 78)
    print("FASE 2.2: EVALUACIÓN ESCALA MENSUAL (KGE, r, BETA, GAMMA, RMSE, MAE, PBIAS)")
    print("=" * 78)

    # 1. Por Piso Altitudinal + Global Regional
    zone_rows = []
    for prod in PRODUCTS:
        m_glob = compute_continuous_metrics(df_monthly[f"{prod}_mm"].values, df_monthly["obs_month_mm"].values)
        zone_rows.append(
            {
                "altitudinal_zone_id": 0,
                "altitudinal_zone": "0_Total_Regional_Lima (0->5,000 m)",
                "n_stations": df_monthly["station_code"].nunique(),
                "product": prod,
                "product_label": PRODUCT_LABELS[prod],
                "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                **m_glob,
            }
        )

    for z_id, z_info in ALTITUDINAL_ZONES.items():
        sub_z = df_monthly[df_monthly["altitudinal_zone"] == z_id]
        for prod in PRODUCTS:
            m_z = compute_continuous_metrics(sub_z[f"{prod}_mm"].values, sub_z["obs_month_mm"].values)
            zone_rows.append(
                {
                    "altitudinal_zone_id": z_id,
                    "altitudinal_zone": z_info["name"],
                    "n_stations": sub_z["station_code"].nunique(),
                    "product": prod,
                    "product_label": PRODUCT_LABELS[prod],
                    "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                    **m_z,
                }
            )

    df_monthly_by_zone = pd.DataFrame(zone_rows)
    df_monthly_by_zone.to_csv(TABLES_DIR / "fase2_metricas_mensuales_por_piso_altitudinal.csv", index=False)

    # 2. Por Cuenca Hidrográfica (7 Cuencas ANA)
    basin_rows = []
    for (b_code, b_name), sub_b in df_monthly.groupby(["basin_code", "basin_name"]):
        for prod in PRODUCTS:
            m_b = compute_continuous_metrics(sub_b[f"{prod}_mm"].values, sub_b["obs_month_mm"].values)
            basin_rows.append(
                {
                    "basin_code": int(b_code),
                    "basin_name": b_name,
                    "n_stations": sub_b["station_code"].nunique(),
                    "mean_elev_m": round(float(sub_b["elevation"].mean()), 1),
                    "product": prod,
                    "product_label": PRODUCT_LABELS[prod],
                    "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                    **m_b,
                }
            )

    df_monthly_by_basin = pd.DataFrame(basin_rows)
    df_monthly_by_basin.to_csv(TABLES_DIR / "fase2_metricas_mensuales_por_cuenca.csv", index=False)

    # 3. Por Estacionalidad (Avenidas Dic-Abr vs Estiaje May-Nov) y Piso Altitudinal
    season_rows = []
    for season_name, sub_s in df_monthly.groupby("season"):
        for z_id, z_info in ALTITUDINAL_ZONES.items():
            sub_sz = sub_s[sub_s["altitudinal_zone"] == z_id]
            for prod in PRODUCTS:
                m_sz = compute_continuous_metrics(sub_sz[f"{prod}_mm"].values, sub_sz["obs_month_mm"].values)
                season_rows.append(
                    {
                        "season": season_name,
                        "altitudinal_zone_id": z_id,
                        "altitudinal_zone": z_info["name"],
                        "product": prod,
                        "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                        **m_sz,
                    }
                )

    df_monthly_by_season = pd.DataFrame(season_rows)
    df_monthly_by_season.to_csv(TABLES_DIR / "fase2_metricas_mensuales_por_estacionalidad.csv", index=False)

    print("\n--- RESUMEN MENSUAL EN ESCALA NATIVA POR PISO ALTITUDINAL (2020-2026) ---")
    print(
        df_monthly_by_zone[
            ["altitudinal_zone", "product", "native_res_deg", "obs_mean_mm", "sim_mean_mm", "KGE", "r_pearson", "beta_bias_ratio", "gamma_var_ratio", "RMSE_mm", "PBIAS_pct"]
        ].to_string(index=False)
    )

    return df_monthly_by_zone, df_monthly_by_basin, df_monthly_by_season


def run_phase2() -> dict[str, pd.DataFrame]:
    df_daily = pd.read_csv(DATA_PROC_DIR / "native_daily_station_satellite_2020_2026.csv")
    df_monthly = pd.read_csv(DATA_PROC_DIR / "native_monthly_station_satellite_2020_2026.csv")

    df_d_zone, df_d_basin, df_fog = evaluate_daily_categorical_and_coastal_fog(df_daily)
    df_m_zone, df_m_basin, df_m_season = evaluate_monthly_continuous(df_monthly)

    return {
        "daily_by_zone": df_d_zone,
        "daily_by_basin": df_d_basin,
        "coastal_fog": df_fog,
        "monthly_by_zone": df_m_zone,
        "monthly_by_basin": df_m_basin,
        "monthly_by_season": df_m_season,
    }


if __name__ == "__main__":
    run_phase2()
