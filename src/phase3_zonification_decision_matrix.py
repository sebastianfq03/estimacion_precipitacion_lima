"""
FASE 3: ZONIFICACIÓN Y MATRIZ DE DECISIÓN («¿CUÁL SE EQUIVOCA MENOS?»)
-----------------------------------------------------------------------
1. Estratificación Fisiográfica Integral:
   - Por Piso Altitudinal (Costa/Chala 0-800m, Yunga Fluvial 800-2300m, Quechua/Suni 2300-4000m, Puna/Jalca >4000m).
   - Por Cuenca Hidrográfica (7 cuencas principales de la ANA).
   - Por Estacionalidad (Temporada de Avenidas Dic-Abr vs. Temporada de Estiaje May-Nov).
2. Construcción de la Tabla Maestra de Recomendación de la ANA:
   - Rankea los 4 productos (CHIRPS v2.0, GPM IMERG V07, PERSIANN-CDR y PISCOp v3.0) y también
     define explícitamente el Mejor Satélite Puro (excluyendo PISCOp si la operación es en tiempo casi real)
     y el Mejor Producto Absoluto (incluyendo PISCOp) para:
     * Gestión de Recursos Hídricos (Escala Mensual: score compuesto de KGE, RMSE y |PBIAS|).
     * Monitoreo de Eventos Extremos y Huaicos (Escala Diaria: score compuesto de CSI, POD y 1-FAR).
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
    BASINS_ANA_INFO,
)
from src.phase2_dual_evaluation_metrics import (
    PRODUCTS,
    compute_categorical_metrics,
    compute_continuous_metrics,
)


SATELLITE_ONLY = ["chirps_v2", "gpm_imerg", "persiann_cdr"]


def build_ana_master_recommendation_table(
    df_daily: pd.DataFrame,
    df_monthly: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Construye:
      1. Ranking detallado de los 4 productos por Piso Altitudinal y por Cuenca Hidrográfica.
      2. Tabla Maestra de Recomendación de la ANA por Piso Altitudinal (Mensual vs. Diaria).
      3. Matriz Cruzada Cuenca x Piso Altitudinal con el producto ganador en cada unidad operativa.
    """
    print("=" * 78)
    print("FASE 3: ZONIFICACIÓN Y CONSTRUCCIÓN DE LA TABLA MAESTRA DE RECOMENDACIÓN ANA")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 1. RANKING MULTICRITERIO POR PISO ALTITUDINAL (4 PRODUCTOS)
    # -------------------------------------------------------------------------
    rank_zone_rows = []
    master_zone_summary = []

    for z_id, z_info in ALTITUDINAL_ZONES.items():
        sub_m = df_monthly[df_monthly["altitudinal_zone"] == z_id]
        sub_d = df_daily[df_daily["altitudinal_zone"] == z_id]

        # Umbral de evento crítico diario según régimen pluvial del piso
        ext_thresh_d = 1.0 if z_id == 1 else (5.0 if z_id == 2 else 10.0)

        z_candidates = []
        for prod in PRODUCTS:
            m_cont = compute_continuous_metrics(sub_m[f"{prod}_mm"].values, sub_m["obs_month_mm"].values)
            m_cat_mod = compute_categorical_metrics(sub_d[f"{prod}_mm"].values, sub_d["precip_obs_mm"].values, threshold=1.0)
            m_cat_ext = compute_categorical_metrics(sub_d[f"{prod}_mm"].values, sub_d["precip_obs_mm"].values, threshold=ext_thresh_d)

            # Índice compuesto mensual (mayor es mejor): prioriza KGE (75%), correlación r (15%) y bajo RMSE relativo (10%)
            kge_val = m_cont.get("KGE", -1.0)
            r_val = m_cont.get("r_pearson", 0.0)
            rmse_norm = m_cont["RMSE_mm"] / max(m_cont["obs_mean_mm"], 1.0)
            monthly_score = 0.75 * kge_val + 0.15 * r_val - 0.10 * min(rmse_norm, 3.0)

            # Índice compuesto diario de alerta temprana/huaicos (mayor es mejor):
            # En Costa (Chala, z_id==1) penaliza severamente la tasa de falsa alarma (FAR) por estratocúmulos
            csi_ext = m_cat_ext.get("CSI", 0.0) if not np.isnan(m_cat_ext.get("CSI", np.nan)) else 0.0
            pod_ext = m_cat_ext.get("POD", 0.0) if not np.isnan(m_cat_ext.get("POD", np.nan)) else 0.0
            far_ext = m_cat_ext.get("FAR", 1.0) if not np.isnan(m_cat_ext.get("FAR", np.nan)) else 1.0
            if z_id == 1:
                daily_score = 0.45 * csi_ext + 0.40 * (1.0 - far_ext) + 0.15 * pod_ext
            else:
                daily_score = 0.55 * csi_ext + 0.30 * pod_ext + 0.15 * (1.0 - far_ext)

            z_candidates.append(
                {
                    "altitudinal_zone_id": z_id,
                    "altitudinal_zone": z_info["name"],
                    "product": prod,
                    "product_label": PRODUCT_LABELS[prod],
                    "is_pure_satellite": prod in SATELLITE_ONLY,
                    "native_res_deg": NATIVE_RESOLUTIONS_DEG[prod],
                    "monthly_KGE": m_cont["KGE"],
                    "monthly_r": m_cont["r_pearson"],
                    "monthly_RMSE_mm": m_cont["RMSE_mm"],
                    "monthly_MAE_mm": m_cont["MAE_mm"],
                    "monthly_PBIAS_pct": m_cont["PBIAS_pct"],
                    "monthly_score": round(float(monthly_score), 4),
                    "daily_thresh_ext_mm": ext_thresh_d,
                    "daily_POD_1mm": m_cat_mod["POD"],
                    "daily_FAR_1mm": m_cat_mod["FAR"],
                    "daily_CSI_1mm": m_cat_mod["CSI"],
                    "daily_POD_ext": m_cat_ext["POD"],
                    "daily_FAR_ext": m_cat_ext["FAR"],
                    "daily_CSI_ext": m_cat_ext["CSI"],
                    "daily_FBIAS_ext": m_cat_ext["FBIAS"],
                    "daily_score": round(float(daily_score), 4),
                }
            )

        df_zc = pd.DataFrame(z_candidates)
        df_zc["rank_monthly_all4"] = df_zc["monthly_score"].rank(ascending=False, method="min").astype(int)
        df_zc["rank_daily_all4"] = df_zc["daily_score"].rank(ascending=False, method="min").astype(int)
        rank_zone_rows.append(df_zc)

        # Identificar ganadores formales (Entre todos los 4 y entre los 3 satélites puros)
        win_m_all = df_zc.sort_values("monthly_score", ascending=False).iloc[0]
        win_m_sat = df_zc[df_zc["is_pure_satellite"]].sort_values("monthly_score", ascending=False).iloc[0]
        win_d_all = df_zc.sort_values("daily_score", ascending=False).iloc[0]
        win_d_sat = df_zc[df_zc["is_pure_satellite"]].sort_values("daily_score", ascending=False).iloc[0]

        master_zone_summary.append(
            {
                "altitudinal_zone_id": z_id,
                "altitudinal_zone": z_info["name"],
                "ganador_mensual_absoluto_4prod": win_m_all["product"],
                "kge_mensual_absoluto": win_m_all["monthly_KGE"],
                "ganador_mensual_satelite_puro": win_m_sat["product"],
                "res_nativa_mensual_sat_deg": win_m_sat["native_res_deg"],
                "kge_mensual_satelite": win_m_sat["monthly_KGE"],
                "rmse_mensual_satelite_mm": win_m_sat["monthly_RMSE_mm"],
                "pbias_mensual_satelite_pct": win_m_sat["monthly_PBIAS_pct"],
                "ganador_diario_huaicos_4prod": win_d_all["product"],
                "csi_diario_absoluto": win_d_all["daily_CSI_ext"],
                "ganador_diario_satelite_puro": win_d_sat["product"],
                "res_nativa_diaria_sat_deg": win_d_sat["native_res_deg"],
                "csi_diario_satelite": win_d_sat["daily_CSI_ext"],
                "pod_diario_satelite": win_d_sat["daily_POD_ext"],
                "far_diario_satelite": win_d_sat["daily_FAR_ext"],
            }
        )

    df_rank_by_zone = pd.concat(rank_zone_rows, ignore_index=True)
    df_rank_by_zone.to_csv(TABLES_DIR / "fase3_ranking_4productos_por_piso_altitudinal.csv", index=False)

    df_master_zone = pd.DataFrame(master_zone_summary)
    df_master_zone.to_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_piso_altitudinal.csv", index=False)

    # -------------------------------------------------------------------------
    # 2. RANKING Y RECOMENDACIÓN POR CUENCA HIDROGRÁFICA (7 CUENCAS ANA)
    # -------------------------------------------------------------------------
    master_basin_rows = []
    for b_code, b_info in sorted(BASINS_ANA_INFO.items()):
        sub_m = df_monthly[df_monthly["basin_code"] == b_code]
        sub_d = df_daily[df_daily["basin_code"] == b_code]

        b_cands = []
        for prod in PRODUCTS:
            m_cont = compute_continuous_metrics(sub_m[f"{prod}_mm"].values, sub_m["obs_month_mm"].values)
            m_cat = compute_categorical_metrics(sub_d[f"{prod}_mm"].values, sub_d["precip_obs_mm"].values, threshold=5.0)

            kge_v = m_cont.get("KGE", -1.0)
            r_v = m_cont.get("r_pearson", 0.0)
            rmse_n = m_cont["RMSE_mm"] / max(m_cont["obs_mean_mm"], 1.0)
            m_score = 0.55 * kge_v + 0.25 * r_v - 0.20 * min(rmse_n, 3.0)

            csi_v = m_cat.get("CSI", 0.0) if not np.isnan(m_cat.get("CSI", np.nan)) else 0.0
            pod_v = m_cat.get("POD", 0.0) if not np.isnan(m_cat.get("POD", np.nan)) else 0.0
            far_v = m_cat.get("FAR", 1.0) if not np.isnan(m_cat.get("FAR", np.nan)) else 1.0
            d_score = 0.50 * csi_v + 0.30 * pod_v + 0.20 * (1.0 - far_v)

            b_cands.append(
                {
                    "product": prod,
                    "is_sat": prod in SATELLITE_ONLY,
                    "KGE": m_cont["KGE"],
                    "RMSE": m_cont["RMSE_mm"],
                    "PBIAS": m_cont["PBIAS_pct"],
                    "CSI_5mm": m_cat["CSI"],
                    "POD_5mm": m_cat["POD"],
                    "FAR_5mm": m_cat["FAR"],
                    "m_score": m_score,
                    "d_score": d_score,
                }
            )

        df_bc = pd.DataFrame(b_cands)
        w_m_all = df_bc.sort_values("m_score", ascending=False).iloc[0]
        w_m_sat = df_bc[df_bc["is_sat"]].sort_values("m_score", ascending=False).iloc[0]
        w_d_sat = df_bc[df_bc["is_sat"]].sort_values("d_score", ascending=False).iloc[0]

        master_basin_rows.append(
            {
                "basin_code": b_code,
                "uh_code": b_info["uh_code"],
                "basin_name": b_info["name"],
                "n_stations": sub_m["station_code"].nunique(),
                "elev_range_m": f"{int(sub_m['elevation'].min())}-{int(sub_m['elevation'].max())}",
                "ganador_mensual_4prod": w_m_all["product"],
                "kge_4prod": w_m_all["KGE"],
                "satelite_ganador_mensual": w_m_sat["product"],
                "satelite_kge_mensual": w_m_sat["KGE"],
                "satelite_rmse_mm": w_m_sat["RMSE"],
                "satelite_pbias_pct": w_m_sat["PBIAS"],
                "satelite_ganador_diario_huaicos": w_d_sat["product"],
                "satelite_csi_diario": w_d_sat["CSI_5mm"],
                "satelite_pod_diario": w_d_sat["POD_5mm"],
                "satelite_far_diario": w_d_sat["FAR_5mm"],
            }
        )

    df_master_basin = pd.DataFrame(master_basin_rows)
    df_master_basin.to_csv(TABLES_DIR / "fase3_tabla_maestra_recomendacion_por_cuenca_ana.csv", index=False)

    print("\n--- TABLA MAESTRA DE RECOMENDACIÓN ANA POR PISO ALTITUDINAL ---")
    print(df_master_zone.to_string(index=False))

    print("\n--- TABLA MAESTRA DE RECOMENDACIÓN ANA POR CUENCA HIDROGRÁFICA (7 UH) ---")
    print(df_master_basin.to_string(index=False))

    return df_rank_by_zone, df_master_zone, df_master_basin


def run_phase3() -> dict[str, pd.DataFrame]:
    df_daily = pd.read_csv(DATA_PROC_DIR / "native_daily_station_satellite_2020_2026.csv")
    df_monthly = pd.read_csv(DATA_PROC_DIR / "native_monthly_station_satellite_2020_2026.csv")
    df_rank_zone, df_master_zone, df_master_basin = build_ana_master_recommendation_table(
        df_daily, df_monthly
    )
    return {
        "rank_by_zone": df_rank_zone,
        "master_zone": df_master_zone,
        "master_basin": df_master_basin,
    }


if __name__ == "__main__":
    run_phase3()
