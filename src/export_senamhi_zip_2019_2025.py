"""
Exportador de Datos de Estaciones SENAMHI (2019–2025)
Cliente: Autoridad Nacional del Agua (ANA) — Dirección de Recursos Hídricos
Ámbito: 7 Cuencas Principales del Pacífico Central en Lima Región
"""
from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd

# Rutas de entrada
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
ARTIFACT_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\3531325c-aba1-4556-a1ff-53dfc3b428ce")

DATA_2019_2025_DIR = PROJECT_ROOT / "Precipitacion" / "reports" / "data_precipitacion_grillada_2019_2025" / "03_estaciones"
META_PATH = DATA_2019_2025_DIR / "senamhi_stations_lima_metadata.csv"
PANEL_PATH = DATA_2019_2025_DIR / "station_satellite_monthly_panel_2019_2025.csv"
GARUA_DAILY_PATH = DATA_2019_2025_DIR / "senamhi_garua_daily_2020_2026.csv"
GPKG_PATH = DATA_2019_2025_DIR / "senamhi_stations_lima.gpkg"
QC_PATH = TABLES_DIR / "fase1_auditoria_qc_estaciones_2020_2026.csv"

# Directorio temporal de preparación
BUNDLE_DIR = OUTPUTS_DIR / "estaciones_senamhi_2019_2025"
BUNDLE_DIR.mkdir(parents=True, exist_ok=True)

ZONE_LABELS = {
    1: "Costa / Chala (0-800 m)",
    2: "Yunga Fluvial (800-2,300 m)",
    3: "Quechua / Suni (2,300-4,000 m)",
    4: "Puna / Jalca (>4,000 m)",
}

print("=" * 70)
print("INICIANDO EXTRACCIÓN Y EMPAQUETADO DE ESTACIONES SENAMHI (2019–2025)")
print("=" * 70)

# 1. Cargar metadatos y QC de 31 estaciones
df_meta = pd.read_csv(META_PATH)
df_qc = pd.read_csv(QC_PATH) if QC_PATH.exists() else None
core_codes = set(df_qc["station_code"].unique()) if df_qc is not None else set()

df_meta["piso_altitudinal_nombre"] = df_meta["altitudinal_zone"].map(ZONE_LABELS)
df_meta["en_7_cuencas_lima"] = df_meta["basin_name"] != "Fuera_7UH_Lima"
df_meta["estacion_validacion_diaria_31"] = df_meta["station_code"].isin(core_codes)

meta_clean = df_meta[[
    "station_code", "station_code_old", "station_name", "category",
    "station_type", "transmission_mode", "lat", "lon", "elevation",
    "basin_code", "basin_name", "subbasin_name", "altitudinal_zone",
    "piso_altitudinal_nombre", "dist_coast_km", "slope_deg",
    "tpi_3km", "tpi_11km", "en_7_cuencas_lima", "estacion_validacion_diaria_31"
]].copy()

meta_clean.rename(columns={
    "station_code": "codigo_estacion",
    "station_code_old": "codigo_antiguo",
    "station_name": "nombre_estacion",
    "category": "categoria",
    "station_type": "tipo_estacion",
    "transmission_mode": "transmision",
    "lat": "latitud",
    "lon": "longitud",
    "elevation": "altitud_msnm",
    "basin_code": "codigo_cuenca_uh",
    "basin_name": "cuenca",
    "subbasin_name": "subcuenca",
    "altitudinal_zone": "piso_altitudinal_id",
    "dist_coast_km": "distancia_costa_km",
    "slope_deg": "pendiente_grados",
    "tpi_3km": "tpi_3km_m",
    "tpi_11km": "tpi_11km_m",
}, inplace=True)

out_meta_path = BUNDLE_DIR / "01_catalogo_metadatos_estaciones_senamhi.csv"
meta_clean.to_csv(out_meta_path, index=False, encoding="utf-8-sig")
print(f"-> Catálogo de metadatos guardado: {out_meta_path.name} ({len(meta_clean)} estaciones)")

# 2. Serie Mensual 2019-2025 (84 meses x 99 estaciones en cuencas)
df_panel = pd.read_csv(PANEL_PATH)
df_panel = df_panel[(df_panel["year"] >= 2019) & (df_panel["year"] <= 2025)].copy()
df_panel["piso_altitudinal_nombre"] = df_panel["altitudinal_zone"].map(ZONE_LABELS)
df_panel["estacion_validacion_diaria_31"] = df_panel["station_code"].isin(core_codes)

panel_clean = df_panel[[
    "date", "year", "month", "season", "station_code", "station_name",
    "basin_code", "basin_name", "subbasin_name", "altitudinal_zone",
    "piso_altitudinal_nombre", "lat", "lon", "elevation",
    "obs_mm", "obs_source", "max_daily_obs_mm", "wet_days_ge_1mm",
    "chirps_mm", "gpm_imerg_mm", "persiann_mm", "pisco_mm",
    "estacion_validacion_diaria_31"
]].copy()

panel_clean.rename(columns={
    "date": "fecha_mes",
    "year": "anio",
    "month": "mes",
    "season": "temporada",
    "station_code": "codigo_estacion",
    "station_name": "nombre_estacion",
    "basin_code": "codigo_cuenca_uh",
    "basin_name": "cuenca",
    "subbasin_name": "subcuenca",
    "altitudinal_zone": "piso_altitudinal_id",
    "lat": "latitud",
    "lon": "longitud",
    "elevation": "altitud_msnm",
    "obs_mm": "precipitacion_observada_mm",
    "obs_source": "fuente_observacion",
    "max_daily_obs_mm": "maxima_diaria_mes_mm",
    "wet_days_ge_1mm": "dias_lluvia_ge_1mm",
    "chirps_mm": "chirps_v2_mm",
    "gpm_imerg_mm": "gpm_imerg_v07_mm",
    "persiann_mm": "persiann_cdr_mm",
    "pisco_mm": "piscop_v3_mm",
}, inplace=True)

out_panel_path = BUNDLE_DIR / "02_precipitacion_mensual_estaciones_2019_2025.csv"
panel_clean.to_csv(out_panel_path, index=False, encoding="utf-8-sig")
print(f"-> Serie mensual 2019-2025 guardada: {out_panel_path.name} ({len(panel_clean)} registros, {panel_clean['codigo_estacion'].nunique()} estaciones)")

# 3. Serie Diaria Observada (2020-2025)
df_garua = pd.read_csv(GARUA_DAILY_PATH)
df_garua_filtered = df_garua[(df_garua["date"] >= "2019-01-01") & (df_garua["date"] <= "2025-12-31")].copy()

# Enriquecer con cuenca y piso altitudinal desde metadatos
station_basin_map = meta_clean.set_index("codigo_estacion")["cuenca"].to_dict()
station_zone_map = meta_clean.set_index("codigo_estacion")["piso_altitudinal_nombre"].to_dict()

df_garua_filtered["cuenca"] = df_garua_filtered["station_code"].map(station_basin_map)
df_garua_filtered["piso_altitudinal"] = df_garua_filtered["station_code"].map(station_zone_map)

garua_clean = df_garua_filtered[[
    "date", "station_code", "station_name", "cuenca", "piso_altitudinal",
    "lat", "lon", "altitude_senamhi", "category", "precip_obs_mm"
]].copy()

garua_clean.rename(columns={
    "date": "fecha",
    "station_code": "codigo_estacion",
    "station_name": "nombre_estacion",
    "lat": "latitud",
    "lon": "longitud",
    "altitude_senamhi": "altitud_msnm",
    "category": "categoria_senamhi",
    "precip_obs_mm": "precipitacion_diaria_mm"
}, inplace=True)

out_daily_path = BUNDLE_DIR / "03_precipitacion_diaria_in_situ_senamhi_2020_2025.csv"
garua_clean.to_csv(out_daily_path, index=False, encoding="utf-8-sig")
print(f"-> Serie diaria 2020-2025 guardada: {out_daily_path.name} ({len(garua_clean)} registros diarios, {garua_clean['codigo_estacion'].nunique()} estaciones)")

# 4. Tabla de Auditoría de Control de Calidad (QC)
if df_qc is not None:
    qc_clean = df_qc.copy()
    qc_clean.rename(columns={
        "station_code": "codigo_estacion",
        "station_name": "nombre_estacion",
        "basin_code": "codigo_cuenca_uh",
        "basin_name": "cuenca",
        "altitudinal_zone": "piso_altitudinal_id",
        "lat": "latitud",
        "lon": "longitud",
        "elevation": "altitud_msnm",
        "total_months_evaluated": "meses_totales_evaluados",
        "valid_months_ge_85pct": "meses_validos_ge_85pct",
        "mean_completeness_pct": "completitud_temporal_media_pct",
        "mean_monthly_precip_mm": "precipitacion_media_mensual_mm",
        "max_daily_recorded_mm": "maxima_precipitacion_diaria_mm",
        "zone_label": "piso_altitudinal_nombre"
    }, inplace=True)
    out_qc_path = BUNDLE_DIR / "04_auditoria_control_calidad_qc_estaciones_31.csv"
    qc_clean.to_csv(out_qc_path, index=False, encoding="utf-8-sig")
    print(f"-> Reporte QC guardado: {out_qc_path.name} ({len(qc_clean)} estaciones)")

# 5. Capas Espaciales GIS (GeoPackage y GeoJSON EPSG:4326)
if GPKG_PATH.exists():
    gdf_stations = gpd.read_file(GPKG_PATH)
    gdf_stations["piso_altitudinal_nombre"] = gdf_stations["altitudinal_zone"].map(ZONE_LABELS)
    gdf_stations["en_7_cuencas_lima"] = gdf_stations["basin_name"] != "Fuera_7UH_Lima"
    gdf_stations["estacion_validacion_diaria_31"] = gdf_stations["station_code"].isin(core_codes)
    
    out_gpkg = BUNDLE_DIR / "05_estaciones_senamhi_cuencas_lima.gpkg"
    out_geojson = BUNDLE_DIR / "06_estaciones_senamhi_cuencas_lima.geojson"
    
    gdf_stations.to_file(out_gpkg, driver="GPKG")
    gdf_stations.to_file(out_geojson, driver="GeoJSON")
    print(f"-> Capas GIS guardadas: {out_gpkg.name} y {out_geojson.name} (EPSG:4326)")

# 6. Documento de Metadatos y Guía de Uso (LEAME)
readme_text = f"""================================================================================
PAQUETE DE DATOS DE ESTACIONES METEOROLÓGICAS SENAMHI (2019–2025)
EVALUACIÓN COMPARATIVA EN ESCALA NATIVA DE PRECIPITACIÓN SATELITAL VS. ESTACIONES
AUTORIDAD NACIONAL DEL AGUA (ANA) — DIRECCIÓN DE RECURSOS HÍDRICOS
================================================================================

1. INFORMACIÓN GENERAL DEL PROYECTO
-----------------------------------
- Cliente: Autoridad Nacional del Agua (ANA) — Dirección de Recursos Hídricos.
- Ámbito Espacial: 7 Cuencas Hidrográficas Principales de la Vertiente del Pacífico en Lima Región:
  1. Cuenca Huaura (UH 13756)
  2. Cuenca Chancay-Huaral (UH 137558)
  3. Cuenca Chillón (UH 137556)
  4. Cuenca Rímac (UH 137554)
  5. Cuenca Lurín (UH 1375534)
  6. Cuenca Mala (UH 137552)
  7. Cuenca Cañete (UH 13754)
- Periodo Temporal Cubierto: 2019-01-01 a 2025-12-31 (7 años completos / 84 meses consecutivos).
- Sistema de Coordenadas Geográficas: WGS 84 (EPSG:4326), latitud y longitud en grados decimales.
- Altitudes: Metros sobre el nivel del mar (m s.n.m.) verificadas con DEM SRTM 30m.

2. CONTENIDO DEL PAQUETE
------------------------
El presente comprimido contiene 6 archivos estructurados para análisis estadístico, hidrológico y SIG:

1) 01_catalogo_metadatos_estaciones_senamhi.csv
   - 158 estaciones meteorológicas (99 dentro de las 7 cuencas y 59 en zona de amortiguamiento).
   - Atributos: Código SENAMHI, nombre, categoría (CP, CO, MAP, PLU), tipo, modo de transmisión,
     coordenadas, elevación, cuenca hidrográfica, subcuenca, piso altitudinal (Chala, Yunga,
     Quechua/Suni, Puna), distancia a la costa del Pacífico (km), pendiente topográfica (°),
     e Índices de Posición Topográfica (TPI a 3 km y 11 km).

2) 02_precipitacion_mensual_estaciones_2019_2025.csv
   - 8,316 registros mensuales correspondientes a 99 estaciones x 84 meses (Enero 2019 a Diciembre 2025).
   - Variables incluidas:
     * fecha_mes (AAAA-MM-DD del cierre de mes)
     * anio, mes, temporada (Avenidas: Dic-Abr, Estiaje: May-Nov)
     * codigo_estacion, nombre_estacion, cuenca, subcuenca, altitud_msnm, piso_altitudinal_nombre
     * precipitacion_observada_mm (acumulado mensual en mm)
     * fuente_observacion (GARUA_SENAMHI_IN_SITU o PISCO_D_LOCAL_ANCHOR)
     * maxima_diaria_mes_mm (máxima precipitación en 24h del mes)
     * dias_lluvia_ge_1mm (frecuencia de días con lluvia >= 1.0 mm)
     * chirps_v2_mm (estimación CHIRPS v2.0 nativa subpíxel 0.05°)
     * gpm_imerg_v07_mm (estimación NASA GPM IMERG V07 nativa subpíxel 0.10°)
     * persiann_cdr_mm (estimación NOAA PERSIANN-CDR nativa subpíxel 0.25°)
     * piscop_v3_mm (benchmark nacional SENAMHI PISCOp v3.0 nativo subpíxel 0.10°)

3) 03_precipitacion_diaria_in_situ_senamhi_2020_2025.csv
   - 48,750 registros diarios correspondientes a las 31 estaciones meteorológicas operativas validadas
     in-situ con el motor de ingesta Garúa (Enero 2020 a Diciembre 2025).
   - Variables: fecha, codigo_estacion, nombre_estacion, cuenca, piso_altitudinal, latitud,
     longitud, altitud_msnm, categoria_senamhi, precipitacion_diaria_mm.

4) 04_auditoria_control_calidad_qc_estaciones_31.csv
   - Reporte de auditoría y control de calidad (QC) de las 31 estaciones físicas de contraste:
     * Completitud temporal media (>= 85% de días válidos para aceptar acumulado mensual).
     * Meses totales y meses válidos evaluados.
     * Precipitación media mensual observada y máxima precipitación en 24 horas registrada.
     * Filtrado de ceros espurios y anomalías físicas.

5) 05_estaciones_senamhi_cuencas_lima.gpkg
   - Capa vectorial geográfica en formato estándar OGC GeoPackage (EPSG:4326).
   - Lista para abrir en QGIS, ArcGIS Pro o Python (GeoPandas) con geometría puntual y metadatos completos.

6) 06_estaciones_senamhi_cuencas_lima.geojson
   - Misma capa vectorial en formato GeoJSON para consumo directo en plataformas web (Leaflet, Mapbox, Deck.gl).

3. PISOS ALTITUDINALES FISIOGRÁFICOS
------------------------------------
- Zona 1: Costa / Chala (0 a 800 m s.n.m.) — Régimen árido, niebla y llovizna costera estratocumular.
- Zona 2: Yunga Fluvial (800 a 2,300 m s.n.m.) — Zona crítica de activación de quebradas y huaicos.
- Zona 3: Quechua / Suni (2,300 a 4,000 m s.n.m.) — Máximo pluviométrico orográfico andino.
- Zona 4: Puna / Jalca (>4,000 m s.n.m.) — Cabeceras de cuenca, precipitación convectiva, granizo y nieve.

4. CONTROL DE CALIDAD Y FILTROS APLICADOS
-----------------------------------------
1. Filtro de completitud temporal estricta: Se exigió un mínimo del 85% de registros diarios válidos
   en cada mes para calcular el acumulado mensual oficial.
2. Control de rangos físicos: Valores negativos eliminados y umbrales de lluvia máxima diaria auditados.
3. Tratamiento de ceros en estaciones automáticas para evitar confusión entre día seco y falla de sensor.

================================================================================
Desarrollado para el Proyecto Oficial de Evaluación Satelital ANA (Lima, Perú).
================================================================================
"""

readme_path = BUNDLE_DIR / "LEAME_ESTACIONES_SENAMHI_2019_2025.txt"
with open(readme_path, "w", encoding="utf-8") as f:
    f.write(readme_text)
print(f"-> Documentación LEAME guardada: {readme_path.name}")

# 7. Crear el archivo ZIP comprimido
zip_filename = "estaciones_senamhi_cuencas_lima_2019_2025.zip"
zip_out_path = OUTPUTS_DIR / zip_filename

print("-" * 70)
print(f"Generando archivo comprimido: {zip_out_path} ...")
with zipfile.ZipFile(zip_out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for f in sorted(BUNDLE_DIR.iterdir()):
        if f.is_file():
            zf.write(f, arcname=f.name)
            print(f"  + Agregado al ZIP: {f.name} ({f.stat().st_size / 1024:.1f} KB)")

zip_size_mb = zip_out_path.stat().st_size / (1024 * 1024)
print(f"ZIP creado exitosamente: {zip_size_mb:.2f} MB")

# 8. Copiar al directorio de artefactos para el usuario
artifact_zip_path = ARTIFACT_DIR / zip_filename
shutil.copy2(zip_out_path, artifact_zip_path)
print(f"ZIP copiado al directorio de artefactos: {artifact_zip_path}")
print("=" * 70)
print("PROCESO FINALIZADO CON ÉXITO")
print("=" * 70)
