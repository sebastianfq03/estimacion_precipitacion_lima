# Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)

[![Ámbito](https://img.shields.io/badge/Ámbito-Región%20Lima%20(7%20Cuencas)-green.svg)](#1-contexto-territorial-y-alcance)
[![Periodo](https://img.shields.io/badge/Periodo-2020--2026-orange.svg)](#2-datos-y-productos-evaluados)
[![Resolución](https://img.shields.io/badge/Escala-Nativa%20Estricta-red.svg)](#2-datos-y-productos-evaluados)
[![Modelo](https://img.shields.io/badge/Fusión-KED%20%2F%20Residual%20Kriging-purple.svg)](#4-resumen-de-resultados-verificados)
[![Informe](https://img.shields.io/badge/Informe-PDF%2019%20págs.-blue.svg)](reports/Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima_2020_2026.pdf)

Evaluación comparativa en **escala nativa estricta** de tres productos satelitales de precipitación (**CHIRPS v2.0**, **GPM IMERG V07** y **PERSIANN-CDR**) junto con **PISCOp v3.0** como referencia nacional no independiente, frente a **31 estaciones terrestres** de la red SENAMHI en las siete cuencas hidrográficas del Pacífico Central en la Región Lima (**2020–2026**), e integración espacial mediante **Kriging con Deriva Externa (KED)** con cartografía formal de incertidumbre ($\sigma_{\text{KED}}$) y sombra instrumental.

---

## 1. Contexto Territorial y Alcance

* **Ámbito hidrográfico:** 7 unidades hidrográficas de la vertiente del Pacífico Central (**Huaura, Chancay-Huaral, Chillón, Rímac, Lurín, Mala y Cañete**), con un área acumulada de **23,145.4 km²**.
* **Dominio político-administrativo:** shapefiles oficiales INEI/GADM de regiones y provincias contenedoras (Lima Región — 9 provincias: `92.08%`; Lima Metropolitana: `7.61%`; Callao: `0.20%`; traslapes de divisoria en Junín, Pasco, Huancavelica e Ica: `0.11%`). El mapeo continuo KED (`0.01°`) cubre **29,175 km²**.
* **Desafío hidroclimático:** en menos de `110 km` lineales el relieve asciende de `0` a `> 5,000 m s.n.m.`, combinando costa árida con inversión térmica y estratocúmulos invernales (`0–800 m`), valles/quebradas escarpadas (`800–2,300 m`) y alta montaña convectiva con escasa cobertura instrumental (`> 4,000 m`).
* **Enfoque:** estudio de consultoría técnica aplicada (instituciones como ANA, SENAMHI o gobiernos regionales se consideran usuarios potenciales; el análisis y los objetivos son independientes y transversales).

### Objetivos específicos
1. **OE1 — Evaluación base y asignación píxel–estación:** evaluar sesgo, error y detección de lluvia aplicando un operador híbrido bilineal–topográfico `3×3` DEM en escala nativa frente a vecino más cercano e interpolación bilineal.
2. **OE2 — Estratificación espacio-temporal:** analizar el desempeño según altitud, distancia al mar, cuenca, estación del año (`DEF`, `MAM`, `JJA`, `SON`) y escala temporal (diaria, pentadal, decadal y mensual).
3. **OE3 — Integración geoestadística:** desarrollar y validar **KED / Residual Kriging** con ablación transparente (**satelital puro sin PISCOp** vs. **completo con PISCOp**), validación espacial **LOSO** y **LOBO**, regresión sesgo–altitud y sensibilidad de completitud.
4. **OE4 — Incertidumbre y cobertura:** cartografiar el error estándar $\sigma_{\text{KED}}$, la sombra instrumental (`> 4,000 m` o `≥ 25 km`) y la climatología mensual `2020–2026`.

---

## 2. Datos y Productos Evaluados

**Regla de escala nativa estricta:** ningún producto se remuestrea a una resolución común antes de la evaluación.

| Producto | Fuente / Algoritmo | Resolución nativa | Grilla en Lima | Ventana diaria | Rol |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **CHIRPS v2.0** | IR térmico CCD + CHPclim + estaciones | `0.05°` (~5.5 km) | `66 × 54` (3,564 px) | Día calendario UTC | Satélite (alta resolución) |
| **GPM IMERG V07** | PMW + radar DPR + IR Kalmán | `0.10°` (~11.1 km) | `33 × 27` (891 px) | Sincronizado a `UTC−5` (48 escenas, `+5 h`) | Satélite (subdiario) |
| **PERSIANN-CDR** | Red neuronal IR GridSat-B1 + GPCP | `0.25°` (~27.8 km) | `13 × 11` (143 px) | Día calendario (`2021-07-08` = `NaN`) | Satélite (escala gruesa) |
| **PISCOp v3.0** | Fusión CHIRPS + red SENAMHI | `0.10°` (~11.1 km) | `33 × 27` (891 px) | Día pluviométrico `07:00–07:00 HL` | Referencia (no independiente) |

* **Estaciones terrestres:** `31` estaciones activas (`4` Costa, `4` Yunga, `19` Quechua/Suni, `4` Puna), `57,121` días-estación (`55,076` días comunes a los cuatro productos) entre enero 2020 y octubre 2026.
* **Control de calidad:** `1,851` de `1,919` estación-mes (`96.46%`) cumplen completitud diaria `≥ 85%`.

---

## 3. Flujo Metodológico

```mermaid
flowchart LR
    A["1. Datos y QC (OE1)<br/>31 estaciones · 4 grillas nativas<br/>Operador híbrido 3×3 DEM"] --> B["2. Evaluación Dual (OE2)<br/>Escalas 1d/5d/10d/mensual<br/>Altitud, dist. mar, DEF–SON, cuencas"]
    B --> C["3. Integración KED (OE3)<br/>Ablación con/sin PISCOp<br/>LOSO-CV y LOBO-CV"]
    C --> D["4. Incertidumbre (OE4)<br/>Error estándar σ_KED<br/>Sombra instrumental · 12 meses"]
```

---

## 4. Resumen de Resultados Verificados

*(Fuente única de verdad: tablas CSV en `outputs/tables/`)*

### 4.1. Operador híbrido bilineal–topográfico (`3×3` DEM) vs. vecino más cercano
* Elimina el colapso de estaciones (`19/31` → `31/31` series únicas en PERSIANN-CDR; `29/31` → `31/31` en IMERG; `30/31` → `31/31` en CHIRPS).
* Reduce el error altitudinal medio `|ΔZ|` entre **`−38.7%` y `−56.6%`**: CHIRPS `311.7 → 182.8 m`, IMERG `593.1 → 363.6 m`, PERSIANN-CDR `905.8 → 392.8 m`.
* Eleva el `KGE` mensual en todos los satélites: **CHIRPS** `0.6095 → 0.7147`, **IMERG** `0.6030 → 0.6565`, **PERSIANN-CDR** `0.4687 → 0.5473`.

### 4.2. Desempeño por escala temporal y detección diaria
* **Escalas temporales (`mm/d`, días comunes):**
  * **Diaria:** lidera **GPM IMERG V07** (`KGE = 0.5526`, `RMSE = 2.213 mm/d`, `r = 0.717`).
  * **Pentadal (`5 d`), decadal (`10 d`) y mensual:** lidera **CHIRPS v2.0** (`KGE = 0.6729`, `0.7205`, `0.7145`; `RMSE` mensual `1.083 mm/d`).
* **Detección diaria reconciliada (`≥ 1.0 mm/d`):** **IMERG (`UTC−5`)** logra el mayor `CSI` y `HSS` a escala regional (`CSI = 0.609`, `HSS = 0.689`) y en los cuatro pisos: Costa `0.122`, Yunga `0.331`, Quechua `0.650`, Puna `0.630`. En eventos fuertes (`≥ 10 mm/d`), la detección cae (`POD ≤ 0.134` regional), destacando CHIRPS en Puna (`CSI = 0.168`).
* **Falsa alarma costera invernal (`mayo–noviembre`, `≥ 0.1 mm/d`):** frente a `5.74%` de días con lluvia real, `FAR` alcanza `86.5%` (CHIRPS), `89.0%` (IMERG) y `93.9%` (PERSIANN-CDR).

### 4.3. Estratificaciones mensuales (`mm/mes`, `n = 1,851`)
* **Por piso altitudinal:** sobreestimación en Costa (`PBIAS +332%` a `+751%`, media `1.34 mm/mes`) y Yunga (lidera **IMERG**, `KGE = 0.3880`); subestimación en Quechua/Suni y Puna (lidera **CHIRPS**, `KGE = 0.7238` y `0.4983`).
* **Por distancia al mar:** **PERSIANN-CDR** se degrada cerca del mar (`< 55 km`: `KGE = 0.3328`); la franja `55–77 km` logra los mejores valores (`CHIRPS KGE = 0.7379`, `IMERG = 0.7180`).
* **Por trimestre:** `JJA` tiene `KGE` negativos por denominador mínimo (`0.84 mm/mes`); `DEF` concentra el mayor `RMSE` (`49.9–58.0 mm/mes`); `MAM` y `SON` destacan para CHIRPS (`KGE = 0.695` y `0.694`).
* **Por cuenca:** CHIRPS lidera el balance mensual en Huaura, Chancay-Huaral, Chillón, Rímac y Lurín; IMERG en Mala y Cañete (por menor `RMSE = 19.41 mm/mes`). IMERG lidera la detección diaria en las 7 cuencas.

### 4.4. Ablación KED (`LOSO-CV` y `LOBO-CV`) y gradiente sesgo–altitud

| Modelo / Etapa | LOSO R² | LOSO RMSE (mm/mes) | LOSO KGE | LOSO PBIAS | LOBO RMSE | LOBO KGE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| CHIRPS v2.0 (`0.05°`, nativo) | `0.6684` | `32.26` | `0.7147` | `−21.38%` | — | — |
| GPM IMERG V07 (`0.10°`, nativo) | `0.6491` | `33.18` | `0.6565` | `−29.40%` | — | — |
| PERSIANN-CDR (`0.25°`, nativo) | `0.5428` | `37.88` | `0.5473` | `−35.44%` | — | — |
| PISCOp v3.0 (`0.10°`, referencia) | `0.7983` | `25.16` | `0.8695` | `−3.00%` | — | — |
| **KED satelital puro (sin PISCOp)** | **`0.6948`** | **`30.95`** | **`0.8071`** | **`+10.55%`** | **`35.07`** | **`0.6854`** |
| **KED completo (+ PISCOp + DEM)** | **`0.8310`** | **`23.03`** | **`0.8872`** | **`+3.74%`** | **`25.60`** | **`0.7926`** |

* **Gradiente sesgo vs. altitud (`n = 31` estaciones):** satélites crudos entre `−7.86` y `−13.01 mm/mes·km` (`p < 0.001`); **KED satelital puro** (`+2.43 mm/mes·km`, `p = 0.463`) y **KED completo** (`+0.20 mm/mes·km`, `p = 0.910`) eliminan estadísticamente la tendencia.
* **Recomendación piso × temporada (regla mejora `RMSE ≥ 5%`):** KED completo en **5/8** combinaciones (Costa húmeda/seca, Quechua húmeda/seca y Puna húmeda); satélite crudo en **3/8** (Yunga húmeda: IMERG; Yunga seca y Puna seca: CHIRPS).
* **Sensibilidad de completitud mensual:** estable entre `≥ 50%`, `≥ 85%` y `≥ 25 días` (`ΔKGE < 0.003`).

### 4.5. Incertidumbre espacial ($\sigma_{\text{KED}}$) y sombra instrumental
* **Asimetría de la red:** `61.3%` de las estaciones en Quechua/Suni (`21.6%` del área); solo `4` estaciones (`12.9%`) en Puna (`31.4%` del área, `593.3 mm` en `Dic–Abr`).
* **Sombra instrumental:** **`100.0%` de la Puna** (`> 4,000 m`) y **`66.0%` de la Costa** árida (`≥ 25 km`).
* **Climatología 2020–2026:** pico húmedo en enero–marzo (`63.9–77.7 mm/mes` en KED); mínimo en junio–agosto (`7.8–8.4 mm/mes`); $\sigma_{\text{KED}}$ máximo en febrero (`26.1 mm/mes`) y mínimo en mayo (`3.2 mm/mes`).

---

## 5. Estructura del Repositorio

```text
Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima/
├── config/settings.py                         # Rutas, parámetros, pisos altitudinales y cuencas
├── data/
│   ├── processed/                             # Series diarias/mensuales nativas y predicciones KED/ablación
│   └── raw/vectors/                           # Shapefiles oficiales INEI/GADM (regiones y provincias)
├── outputs/
│   ├── rasters/                               # ana_lima_ked_corrected_and_uncertainty_2020_2026.nc (12×330×270)
│   └── tables/                                # Tablas fase1–fase4 + extra_*.csv (fuente única de verdad)
├── reports/
│   ├── Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima_2020_2026.pdf  # Informe final (19 págs.)
│   ├── Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima_2020_2026.md   # Versión Markdown
│   └── figures/                               # 10 figuras editoriales (fig01 a fig10)
├── src/
│   ├── phase1_ingest_qc_native_extraction.py
│   ├── phase2_dual_evaluation_metrics.py
│   ├── phase3_zonification_decision_matrix.py
│   ├── phase4_spatial_integration_ked_uncertainty.py
│   ├── extra_analyses_consultoria.py          # Reconciliación diaria, escalas, dist. mar, DEF-SON, LOBO, ablación
│   ├── generate_new_report_figures.py         # Genera fig01–fig10 en reports/figures/
│   └── build_final_report.py                  # Compila MD + PDF (Chrome headless) desde outputs/tables/
└── README.md
```

---

## 6. Reproducción

```powershell
# 1. Crear entorno virtual e instalar dependencias
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$py = ".\.venv\Scripts\python.exe"

# 2. Análisis complementarios y reconciliación (requiere los datos locales en data/)
& $py src/extra_analyses_consultoria.py

# 3. Regenerar las 10 figuras editoriales y compilar el informe MD + PDF:
& $py src/generate_new_report_figures.py
& $py src/build_final_report.py
```

---

## 7. Referencias principales

1. Portuguez-Maurtua, M. et al. (2022). *Water*, 14(11), 1799.
2. Aybar, C. et al. (2020). *Hydrological Sciences Journal*, 65(5), 770–785 (PISCOp).
3. Llauca, H. et al. (2021). *Remote Sensing*, 13(4), 826.
4. Arias Baltazar, L. et al. (2023). *Journal of South American Earth Sciences*.
5. Fernandez-Palomino, C. A. et al. (2022). *Journal of Hydrometeorology*, 23(3), 309–336 (RAIN4PE).
6. Funk, C. et al. (2015). *Scientific Data*, 2, 150066 (CHIRPS).
7. Huffman, G. J. et al. (2023). *NASA GPM IMERG V07 ATBD*.
8. Ashouri, H. et al. (2015). *BAMS*, 96(1), 69–83 (PERSIANN-CDR).
9. Kling, H. et al. (2012). *Journal of Hydrology*, 424–425, 264–277 (KGE).
10. Hengl, T. et al. (2007). *Computers & Geosciences*, 33(10), 1301–1315 (Regression-Kriging / KED).
