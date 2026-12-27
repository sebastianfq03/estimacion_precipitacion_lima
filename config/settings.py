"""
Configuración Maestra del Proyecto:
EVALUACIÓN COMPARATIVA EN ESCALA NATIVA DE PRECIPITACIÓN SATELITAL VS. ESTACIONES TERRESTRES EN LIMA REGIÓN (2020–2026)
Cliente: Autoridad Nacional del Agua (ANA) — Dirección de Recursos Hídricos.
"""
from __future__ import annotations
from pathlib import Path

# Directorios del proyecto
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROC_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
FIGURES_DIR = OUTPUTS_DIR / "figures"
RASTERS_DIR = OUTPUTS_DIR / "rasters"
REPORTS_DIR = PROJECT_ROOT / "reports"

for _d in [DATA_RAW_DIR, DATA_PROC_DIR, TABLES_DIR, FIGURES_DIR, RASTERS_DIR, REPORTS_DIR]:
    _d.mkdir(parents=True, exist_ok=True)

# Repositorio local de insumos primarios en Evaluacion_Satelital_Nativa_ANA_Lima\Precipitacion
SOURCE_REPO = PROJECT_ROOT / "Precipitacion"
SRC_RAW_DIR = SOURCE_REPO / "data" / "raw"
SRC_PROC_DIR = SOURCE_REPO / "data" / "processed"

# Archivos de entrada principales
STATIONS_GPKG = SRC_RAW_DIR / "stations" / "senamhi_stations_lima.gpkg"
STATIONS_META_CSV = SRC_RAW_DIR / "stations" / "senamhi_stations_lima_metadata.csv"
GARUA_DAILY_CSV = SRC_PROC_DIR / "senamhi_garua_daily_2020_2026.csv"
CUENCAS_7UH_GPKG = SRC_RAW_DIR / "vectors" / "cuencas_lima_7uh.gpkg"
SUBCUENCAS_GPKG = SRC_RAW_DIR / "vectors" / "subcuencas_lima_detalle.gpkg"
QUEBRADAS_GPKG = SRC_RAW_DIR / "vectors" / "quebradas_activacion_lima.gpkg"

# Shapefiles oficiales de Regiones y Provincias que contienen a las 7 cuencas (GADM 4.1 / INEI)
VECTORS_RAW_DIR = DATA_RAW_DIR / "vectors"
VECTORS_RAW_DIR.mkdir(parents=True, exist_ok=True)
GADM_PERU_GPKG = VECTORS_RAW_DIR / "gadm41_PER.gpkg"
REGIONES_CONTENEDORAS_SHP = VECTORS_RAW_DIR / "regiones_contenedoras_cuencas_lima.shp"
REGIONES_CONTENEDORAS_GPKG = VECTORS_RAW_DIR / "regiones_contenedoras_cuencas_lima.gpkg"
PROVINCIAS_CONTENEDORAS_SHP = VECTORS_RAW_DIR / "provincias_contenedoras_cuencas_lima.shp"
PROVINCIAS_CONTENEDORAS_GPKG = VECTORS_RAW_DIR / "provincias_contenedoras_cuencas_lima.gpkg"

COVARIATES_1KM_NC = SRC_PROC_DIR / "covariates_lima_1km.nc"
PISCO_DAILY_2020_2025_NC = SRC_PROC_DIR / "pisco_daily_lima_2020_2025.nc"
PISCO_ANCHOR_1KM_NC = SRC_PROC_DIR / "pisco_climate_anchor_1km.nc"
NASA_GPM_2020_2026_NC = SRC_RAW_DIR / "satellites" / "nasa_gpm_power_daily_lima_2020_2026.nc"
CHIRPS_WET_005_NC = SRC_RAW_DIR / "satellites" / "chirps_v2_daily_lima_wet_seasons.nc"
ALIGNED_CUBE_2020_2025_NC = SRC_PROC_DIR / "satellite_pisco_daily_cube_2020_2025.nc"

# Ventana temporal oficial de estudio
START_DATE = "2020-01-01"
END_DATE = "2026-10-15"

# Regla de completitud temporal para aceptar acumulado mensual (>= 85% de días válidos)
MIN_MONTHLY_COMPLETENESS = 0.85

# Sincronización horaria IMERG a huso horario peruano (UTC-5: +5h offset)
UTC_OFFSET_HOURS = 5

# Resoluciones Nativas Estrictas (Prohibido remuestrear antes de comparar)
NATIVE_RESOLUTIONS_DEG = {
    "chirps_v2": 0.05,     # ~5.5 km
    "gpm_imerg": 0.10,     # ~11.1 km
    "persiann_cdr": 0.25,  # ~27.8 km
    "pisco_v3": 0.10,      # ~11.1 km (Benchmark Nacional SENAMHI)
}

NATIVE_RESOLUTIONS_KM = {
    "chirps_v2": 5.55,
    "gpm_imerg": 11.11,
    "persiann_cdr": 27.78,
    "pisco_v3": 11.11,
}

PRODUCT_LABELS = {
    "chirps_v2": "CHIRPS v2.0 (0.05° / 5.5 km)",
    "gpm_imerg": "NASA GPM IMERG V07 (0.10° / 11.1 km)",
    "persiann_cdr": "NOAA PERSIANN-CDR (0.25° / 27.8 km)",
    "pisco_v3": "PISCOp v3.0 SENAMHI (0.10° / 11.1 km)",
}

# 7 Unidades Hidrográficas Principales de la Vertiente del Pacífico Central (ANA)
BASINS_ANA_INFO = {
    1: {"uh_code": "13756", "name": "Cuenca Huaura"},
    2: {"uh_code": "137558", "name": "Cuenca Chancay-Huaral"},
    3: {"uh_code": "137556", "name": "Cuenca Chillón"},
    4: {"uh_code": "137554", "name": "Cuenca Rímac"},
    5: {"uh_code": "1375534", "name": "Cuenca Lurín"},
    6: {"uh_code": "137552", "name": "Cuenca Mala"},
    7: {"uh_code": "13754", "name": "Cuenca Cañete"},
}

# 4 Pisos Altitudinales Fisiográficos
ALTITUDINAL_ZONES = {
    1: {"name": "Costa / Chala (0-800 m)", "min_m": 0, "max_m": 800},
    2: {"name": "Yunga Fluvial (800-2,300 m)", "min_m": 800, "max_m": 2300},
    3: {"name": "Quechua / Suni (2,300-4,000 m)", "min_m": 2300, "max_m": 4000},
    4: {"name": "Puna / Jalca (>4,000 m)", "min_m": 4000, "max_m": 6800},
}

# Umbrales diarios (mm/día) para evaluación categórica (Alerta Temprana y Huaicos)
DAILY_THRESHOLDS_MM = {
    "ligera_0p1mm": 0.1,
    "moderada_1p0mm": 1.0,
    "extrema_10p0mm": 10.0,
}

# Provincias de Lima Región (9 provincias)
PROVINCIAS_LIMA_REGION = [
    "Barranca", "Cajatambo", "Canta", "Cañete",
    "Huaral", "Huarochirí", "Huaura", "Oyón", "Yauyos"
]
