# Estimación de precipitaciones mediante datos satelitales y geoestadística en la Región Lima (2020–2026)

**Autor:** Michael Sebastian Flores Quispe  
**Institución:** Universidad Nacional de Ingeniería (UNI), Lima, Perú  
**Fecha:** Diciembre 2026 · Informe de consultoría técnica aplicada

---

## Resumen

La escasa e irregular cobertura de estaciones meteorológicas en zonas altas dificulta estimar con precisión la distribución espacial de la precipitación en la Región Lima. Este estudio evalúa tres productos satelitales en su resolución nativa estricta (**CHIRPS v2.0** a `0.05°`, **GPM IMERG V07** a `0.10°` sincronizado a `UTC−5` y **PERSIANN-CDR** a `0.25°`), junto con el producto nacional **PISCOp v3.0** (`0.10°`) como referencia no independiente, frente a **31 estaciones terrestres** de las siete cuencas hidrográficas del Pacífico Central durante **2020–2026** (`1,851` de `1,919` estación-mes válidos con completitud diaria ≥ 85%).

Para evitar el colapso espacial y el sesgo altitudinal del vecino más cercano en relieve andino, se aplica un **operador híbrido bilineal–topográfico 3×3 con DEM SRTM** que individualiza las 31 estaciones, reduce el desajuste altitudinal medio entre `38.7%` y `56.6%` y eleva el KGE mensual en todos los satélites (CHIRPS: `0.6095` → `0.7147`; IMERG: `0.6030` → `0.6565`; PERSIANN-CDR: `0.4687` → `0.5473`). En la evaluación por escala temporal, **IMERG** obtiene el mejor desempeño diario (`KGE = 0.5526`, `RMSE = 2.21 mm/d`; `CSI = 0.650` en Quechua y `0.331` en Yunga a `≥ 1.0 mm/d`), mientras que **CHIRPS** lidera desde escala pentadal hasta mensual (`KGE = 0.7147`, `RMSE = 32.26 mm/mes`, `PBIAS = −21.38%`). Los tres satélites exhiben un gradiente significativo de sesgo con la altitud (`−7.86` a `−13.01 mm/mes·km`, `p < 0.001`).

La integración mediante **Kriging con Deriva Externa (KED / Residual Kriging)** elimina ese gradiente (`p = 0.910` en el modelo completo; `p = 0.463` en el satelital puro). Una ablación transparente demuestra que el **KED satelital puro (sin PISCOp)** alcanza en validación *Leave-One-Station-Out* (LOSO) `KGE = 0.8071` y `RMSE = 30.95 mm/mes` (`LOBO: 0.6854` / `35.07`), mientras que el **KED completo (con PISCOp)** llega a `KGE = 0.8872` y `RMSE = 23.03 mm/mes` (`LOBO: 0.7926` / `25.60`). El modelo integrado se recomienda en 5 de 8 combinaciones de piso y temporada bajo la regla de reducción de RMSE ≥ 5%; en Yunga y en Puna seca resulta preferible el satélite crudo. Finalmente, la cartografía de incertidumbre ($\sigma_{\text{KED}}$) y sombra instrumental evidencia que el **100% de la Puna** (> 4,000 m, 31.4% del dominio) carece de cobertura suficiente y concentra las prioridades de ampliación de red.

**Palabras clave:** precipitación satelital, escala nativa, Kriging con Deriva Externa, CHIRPS, GPM IMERG, PERSIANN-CDR, KGE, incertidumbre espacial, Región Lima.

## Abstract

Sparse gauge coverage at high elevations hampers reliable spatial estimation of precipitation across the Lima Region, Peru. This study evaluates three satellite precipitation products at their strict native resolution (**CHIRPS v2.0**, `0.05°`; **GPM IMERG V07**, `0.10°` aligned to `UTC−5`; and **PERSIANN-CDR**, `0.25°`), alongside **PISCOp v3.0** (`0.10°`) as a non-independent national benchmark, against **31 rain gauges** spanning the seven central Pacific watersheds during **2020–2026** (`1,851` of `1,919` station-months meeting ≥ 85% daily completeness).

A **hybrid bilinear–topographic 3×3 DEM operator** eliminates the station collapse and elevation mismatch of nearest-neighbour extraction, cutting elevation error by `38.7%–56.6%` and increasing monthly KGE for every satellite. Across temporal scales, IMERG leads daily estimation and detection (`KGE = 0.5526`; `CSI = 0.650` in Quechua and `0.331` in Yunga at `≥ 1.0 mm/d`), whereas CHIRPS leads pentadal-to-monthly water-balance metrics (`KGE = 0.7147`, `RMSE = 32.26 mm/month`). All raw satellites exhibit a strong negative bias–altitude slope (`−7.86` to `−13.01 mm/month·km`, `p < 0.001`). **Kriging with External Drift (KED)** removes this gradient (`p = 0.463` pure satellite; `p = 0.910` full model). A transparent ablation shows that **pure-satellite KED (without PISCOp)** reaches LOSO `KGE = 0.8071` (`RMSE = 30.95 mm/month`; LOBO `0.6854`), while **full KED (including PISCOp)** reaches LOSO `KGE = 0.8872` (`RMSE = 23.03 mm/month`; LOBO `0.7926`). Spatial uncertainty ($\sigma_{\text{KED}}$) and instrumental shadow maps highlight that **100% of the Puna belt** (> 4,000 m) remains under-monitored.

**Keywords:** satellite precipitation, native resolution, external-drift kriging, Kling-Gupta efficiency, spatial uncertainty, Lima Region.

---

## 1. Introducción

La precipitación es la variable de entrada fundamental para el análisis del ciclo hidrológico, la disponibilidad de recursos hídricos y la gestión de riesgos hidrometeorológicos en cuencas de montaña. En la Región Lima, en menos de `110 km` lineales entre el litoral y la divisoria continental, la elevación asciende desde `0` hasta más de `5,000 m s.n.m.`, articulando dos regímenes climáticos opuestos: una costa árida (`0–800 m`) dominada por la inversión térmica marina de la Corriente de Humboldt y mantos de estratocúmulos invernales (*garúas* `< 0.5 mm/d`), y una vertiente andina escarpada (`800` a `> 5,000 m`) afectada por tormentas convectivo-orográficas de verano (*spillover* amazónico y eventos anómalos como el Ciclón Yaku en marzo de 2023).

Caracterizar espacialmente estos patrones choca con la distribución heterogénea de las estaciones terrestres, concentradas en valles medios y escasas en la costa desértica y en la alta montaña [1]. Por ello, los productos de estimación satelital —CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR— y los productos nacionales fusionados como PISCOp [2] constituyen insumos indispensables. Sin embargo, estudios previos en los Andes peruanos [3]–[6] muestran que sus sesgos y capacidad de detección varían notablemente con la altitud, la estacionalidad y la escala temporal, por lo que requieren evaluación local rigurosa antes de su uso en estimación espacial.

El presente informe documenta una evaluación comparativa en **escala nativa estricta**, la validación de un operador de asignación píxel–estación adaptado al relieve andino y la construcción de estimaciones espaciales corregidas mediante **Kriging con Deriva Externa (KED)** acompañadas de mapas formales de incertidumbre.

---

## 2. Formulación del problema, alcance, limitaciones y justificación

### 2.1. Formulación del problema
Los métodos habituales de comparación entre estaciones puntuales y mallas satelitales —vecino más cercano o remuestreo previo a una grilla común— introducen distorsiones geométricas y topográficas severas en pendientes andinas de `20°–35°`. A su vez, no existe un consenso local sobre qué producto satelital ofrece menor error en cada piso altitudinal, distancia al mar, cuenca y escala temporal durante `2020–2026`, ni sobre cuánto aporta una integración geoestadística frente a los productos originales al cuantificar explícitamente la incertidumbre donde no hay estaciones.

**Problema general:** *¿Cuál es el desempeño en escala nativa de los productos CHIRPS v2.0, GPM IMERG V07 y PERSIANN-CDR frente a las estaciones meteorológicas de la Región Lima durante 2020–2026, y en qué medida su integración con información topográfica mediante Kriging con Deriva Externa (KED) mejora la estimación espacial de la precipitación y permite cuantificar la incertidumbre en zonas con escasa cobertura instrumental?*

### 2.2. Alcance
El estudio evalúa los tres productos satelitales y la referencia nacional PISCOp v3.0 frente a 31 estaciones terrestres de las siete cuencas hidrográficas del Pacífico Central en `2020–2026`. Incluye análisis por escala temporal (diaria, pentadal, decadal y mensual), por estrato geográfico y climático (altitud, distancia al mar, cuenca y trimestre estacional), integración geoestadística KED con ablación (con y sin PISCOp), validación espacial independiente (LOSO y LOBO), mapas de incertidumbre ($\sigma_{\text{KED}}$), sombra instrumental y climatología mensual `2020–2026`. Quedan fuera del alcance el modelamiento lluvia–escorrentía completo y la corrección estadística de series diarias.

### 2.3. Limitaciones principales
* La red evaluada consta de `31` estaciones, con solo `4` en Costa, `4` en Yunga y `4` en Puna; las métricas de esos pisos descansan en muestras espaciales reducidas.
* La serie abarca `7` años (`2020–2026`) e incluye eventos extremos atípicos (p. ej., Ciclón Yaku, 2023), lo que limita generalizaciones climatológicas de largo plazo.
* PISCOp v3.0 —y parcialmente CHIRPS v2.0— incorporan datos de estaciones de la red nacional; por ello se distinguen explícitamente el **KED satelital puro** y el **KED completo** en la validación.
* Los parámetros del operador híbrido (`α = 0.72`, `L_z = 165 m`) y las ventanas diarias UTC de CHIRPS y PERSIANN-CDR no se optimizaron externamente en este trabajo.

### 2.4. Importancia y justificación
* **Metodológica:** demuestra con evidencia empírica la ganancia de respetar la escala nativa e incorporar la similitud altitudinal al vincular pluviómetros con grillas de `0.05°`, `0.10°` y `0.25°`, evitando la pseudorreplicación del vecino más cercano.
* **Científica:** cuantifica la inversión altitudinal del sesgo en la vertiente del Pacífico Central y separa el aporte real de la deriva satelital/topográfica del aporte de una referencia nacional no independiente (PISCOp).
* **Aplicada:** proporciona criterios zonales y mapas con incertidumbre formal ($\sigma_{\text{KED}}$) útiles para estudios de consultoría hidrometeorológica, planificación de recursos hídricos, priorización de nuevas estaciones y monitoreo regional (entidades como la Autoridad Nacional del Agua o gobiernos regionales son usuarios potenciales directos).

---

## 3. Objetivos

### Objetivo general
Evaluar el desempeño en escala nativa de los productos de estimación satelital **CHIRPS v2.0**, **GPM IMERG V07** y **PERSIANN-CDR** frente a las observaciones de estaciones meteorológicas en la Región Lima durante el periodo `2020–2026`, e integrarlos con información topográfica mediante **Kriging con Deriva Externa (KED)** para mejorar la estimación espacial de la precipitación y cuantificar la incertidumbre de las predicciones en zonas con escasa cobertura instrumental.

### Objetivos específicos
1. **OE1 — Evaluación base y asignación píxel–estación:** Evaluar el sesgo, el error de estimación y la capacidad de detección de lluvia mediante métricas continuas y categóricas, aplicando un operador híbrido bilineal–topográfico en escala nativa y contrastándolo frente al vecino más cercano y la interpolación bilineal.
2. **OE2 — Estratificación espacio-temporal:** Analizar las diferencias en el desempeño de los productos satelitales según altitud, distancia al mar, cuenca hidrográfica, estación del año y escala temporal (diaria, pentadal, decadal y mensual), identificando el producto más adecuado para cada condición geográfica y uso.
3. **OE3 — Integración geoestadística y validación:** Desarrollar y validar el modelo KED/Residual Kriging (con y sin PISCOp como covariable auxiliar), comparándolo con los productos en escala nativa y con PISCOp v3.0 mediante validación espacial independiente (LOSO y LOBO), análisis de gradiente sesgo–altitud y sensibilidad de completitud.
4. **OE4 — Incertidumbre y cobertura espacial:** Cuantificar y representar cartográficamente la incertidumbre espacial ($\sigma_{\text{KED}}$) y la sombra instrumental sobre el dominio regional, evaluando su relación con la densidad de estaciones, el relieve y la estacionalidad.

---

## 4. Marco teórico

### 4.1. Antecedentes de la investigación
En el Perú, la escasa densidad de pluviómetros en montaña ha impulsado la construcción de productos grillados y la evaluación de satélites. Aybar et al. [2] desarrollaron PISCOp combinando pluviómetros con control de calidad, estimaciones infrarrojas CHIRP e interpolación geoestadística a `0.10°`. Fernandez-Palomino et al. [5] desarrollaron RAIN4PE para Perú y Ecuador fusionando satélites, reanálisis ERA5 y elevación con Random Forest, logrando mejor desempeño hidrológico que productos previos en cuencas del Pacífico y del Amazonas. En la vertiente del Pacífico central, Portuguez-Maurtua et al. [1] analizaron series diarias en las cuencas Mala, Omas y Cañete, confirmando el valor de las covariables locales en ambientes interandinos. En evaluaciones satelitales directas, Llauca et al. [3] hallaron ventajas de IMERG en eventos subdiarios del Vilcanota, mientras que Arias Baltazar et al. [4] documentaron una subestimación de `25.1%` de IMERG en la cuenca del Chicllarazo. Terán et al. [6] compararon versiones reescaladas de IMERG frente a estaciones, PISCO y RAIN4PE en los Andes peruanos. A escala internacional, Zhang et al. [10] mostraron que la fusión multi-satélite junto con información terrestre supera a los sensores individuales en terreno complejo.

### 4.2. Bases teóricas
* **Productos satelitales en escala nativa:** CHIRPS v2.0 (`0.05°`) combina climatología CHPclim, duración de nube fría en infrarrojo térmico y estaciones [7]; GPM IMERG V07 (`0.10°`, cada 30 min) fusiona microondas pasivas, radar de doble frecuencia e infrarrojo con propagación de Kalmán [8]; PERSIANN-CDR (`0.25°`) emplea redes neuronales sobre infrarrojo GridSat-B1 ajustadas con GPCP [9].
* **Métricas continuas:** se emplean MAE, RMSE, correlación de Pearson ($r$), sesgo relativo porcentual (`PBIAS`) y la eficiencia de Kling-Gupta (`KGE`) [11], [12]:

$$\text{KGE} = 1 - \sqrt{(r - 1)^2 + (\beta - 1)^2 + (\gamma - 1)^2}, \quad \beta = \frac{\mu_S}{\mu_O}, \quad \gamma = \frac{\text{CV}_S}{\text{CV}_O}$$

* **Métricas categóricas diarias:** a partir de una tabla de contingencia con aciertos ($H$), omisiones ($M$), falsas alarmas ($F$) y negativos correctos ($CN$) para un umbral dado, se calculan:

$$\text{POD} = \frac{H}{H+M}, \quad \text{FAR} = \frac{F}{H+F}, \quad \text{CSI} = \frac{H}{H+M+F}, \quad \text{FBIAS} = \frac{H+F}{H+M}, \quad \text{HSS} = \frac{2(H\cdot CN - M\cdot F)}{(H+M)(M+CN)+(H+F)(F+CN)}$$

* **Validación espacial (LOSO y LOBO):** en presencia de autocorrelación espacial, la validación cruzada aleatoria sobreestima la precisión en sitios no muestreados [13]. *Leave-One-Station-Out* (LOSO) excluye una estación completa por iteración y *Leave-One-Basin-Out* (LOBO) excluye una cuenca entera, midiendo la transferencia real a territorios sin observaciones.
* **Kriging con Deriva Externa (KED / Residual Kriging):** descompone la precipitación $P(s,t)$ en una tendencia determinística explicada por covariables continuas (satélite zonal y elevación DEM) y un residual estocástico espacialmente correlacionado interpolado mediante kriging ordinario con variograma esférico isotrópico [14], [15]. La varianza de kriging ($\sigma^2_{\text{KED}}$) entrega una medida formal de incertidumbre local que crece al alejarse de las estaciones.

### 4.3. Marco conceptual
* **Escala nativa estricta:** evaluación de cada producto en sus coordenadas y tamaño de píxel original (`0.05°`, `0.10°`, `0.25°`), sin remuestreo previo hacia una resolución común.
* **Estación-mes:** unidad mensual de análisis obtenida al acumular los días válidos de una estación dentro de un mes calendario (umbral oficial: `≥ 85%` de días válidos).
* **Piso altitudinal:** franja fisiográfica del gradiente andino: Costa/Chala (`0–800 m`), Yunga Fluvial (`800–2,300 m`), Quechua/Suni (`2,300–4,000 m`) y Puna/Jalca (`> 4,000 m`).
* **Sombra instrumental:** sectores del dominio ubicados sobre `4,000 m s.n.m.` o a `≥ 25 km` de la estación terrestre más cercana, donde la estimación depende principalmente de la deriva satelital/topográfica.

---

## 5. Metodología

El estudio es cuantitativo, observacional y de evaluación espacial aplicada. Cada etapa responde directamente a un objetivo específico (Tabla 1).

**Tabla 1.** Correspondencia entre objetivos, métodos, métricas y resultados.

| Objetivo | Método principal | Métricas / salidas clave | Sección / Figuras |
| :--- | :--- | :--- | :---: |
| OE1. Sesgo, error y detección | Asignación híbrida en escala nativa; evaluación continua y categórica | KGE, r, RMSE, MAE, PBIAS; POD, FAR, CSI, FBIAS, HSS; NN vs. bilineal vs. híbrido | §6.1–6.2 · Tab. 5–7 · Fig. 3–4 |
| OE2. Variación espacio-temporal | Estratificación por altitud, distancia al mar, trimestre, cuenca y escala | Desempeño diario/pentadal/decadal/mensual; matriz zonal recomendada | §6.2–6.3 · Tab. 8–11 · Fig. 5, 7 |
| OE3. Integración geoestadística | KED / Residual Kriging con ablación (con y sin PISCOp); LOSO y LOBO | R², RMSE, MAE, KGE, PBIAS; pendiente del sesgo vs. altitud; sensibilidad QC | §6.4 · Tab. 12–15 · Fig. 6 |
| OE4. Incertidumbre y cobertura | Varianza de kriging (σ_KED) y delimitación de sombra instrumental | Error estándar σ_KED, distancia a estación, % sombra, climatología 12 meses | §6.5 · Tab. 16–17 · Fig. 8–10 |

### 5.1. Área de estudio y periodo
El dominio abarca las siete unidades hidrográficas principales de la vertiente del Pacífico Central en Lima (**Huaura, Chancay-Huaral, Chillón, Rímac, Lurín, Mala y Cañete**; `23,145.4 km²`), integradas sobre los polígonos oficiales INEI/GADM de regiones y provincias contenedoras (Tabla 2). El dominio continuo de mapeo KED en cuadrícula de `0.01°` cubre `29,175 km²`. El periodo evaluado comprende de **enero de 2020 a octubre de 2026** (`2,480` días).

**Tabla 2.** Composición político-administrativa del ámbito de las siete cuencas.

| Unidad político-administrativa | Provincias incluidas en el dominio | Área en las 7 cuencas (km²) | Participación (%) |
| :--- | :--- | ---: | ---: |
| Lima Región (9 provincias) | Barranca, Cajatambo, Canta, Cañete, Huaral, Huarochirí, Huaura, Oyón y Yauyos | 21,314.6 | 92.08 |
| Lima Metropolitana | Provincia de Lima | 1,760.3 | 7.61 |
| Prov. Constitucional del Callao | Callao | 46.0 | 0.20 |
| Traslapes de divisoria continental | Yauli, Jauja (Junín); D. A. Carrión, Pasco (Pasco); Castrovirreyna (Huancavelica); Chincha (Ica) | 25.2 | 0.11 |
| <strong>Total cuencas evaluadas</strong> | <strong>7 unidades hidrográficas del Pacífico Central</strong> | <strong>23,145.4</strong> | <strong>100.00</strong> |

![Área de estudio, pisos altitudinales y cobertura de estaciones en la Región Lima](figures/fig01_contexto_regional_y_cobertura.png)
*Figura 1.* (A) Relieve SRTM, siete cuencas hidrográficas y 31 estaciones validadas. (B) Estratificación en cuatro pisos altitudinales. (C) Asimetría entre la proporción de área y la proporción de estaciones por piso altitudinal.

### 5.2. Datos y regla de escala nativa estricta
Las observaciones diarias proceden de la red pluviométrica SENAMHI (`31` estaciones activas con `57,121` registros diarios). El modelo digital de elevación SRTM provee altitud, pendiente y distancia al mar. Los cuatro productos grillados se evaluaron en su malla original sin remuestreo previo (Tabla 3).

**Tabla 3.** Fuentes grilladas evaluadas en escala nativa estricta.

| Producto | Algoritmo / fuente | Resolución nativa | Grilla en Lima | Ventana temporal diaria | Rol |
| :--- | :--- | :---: | :---: | :--- | :--- |
| CHIRPS v2.0 | IR térmico CCD + CHPclim + estaciones [7] | 0.05° (~5.5 km) | 66 × 54 (3,564 px) | Día calendario UTC | Satélite (alta resolución) |
| GPM IMERG V07 | PMW + radar DPR + IR Kalmán [8] | 0.10° (~11.1 km) | 33 × 27 (891 px) | Sincronizado a UTC−5 (48 escenas, +5 h) | Satélite (subdiario) |
| PERSIANN-CDR | Red neuronal IR GridSat-B1 + GPCP [9] | 0.25° (~27.8 km) | 13 × 11 (143 px) | Día calendario (2021-07-08 = NaN) | Satélite (escala gruesa) |
| PISCOp v3.0 | Fusión CHIRPS + red SENAMHI [2] | 0.10° (~11.1 km) | 33 × 27 (891 px) | Día pluviométrico 07:00–07:00 HL | Referencia (no independiente) |

### 5.3. Control de calidad y operador híbrido píxel–estación
Se aceptaron únicamente los estación-mes con **completitud diaria ≥ 85%** (`1,851` de `1,919`; `96.46%`), complementando con una prueba de sensibilidad frente a `≥ 50%` y `≥ 25 días`. Para vincular cada estación $(x_s, y_s, z_s)$ con la grilla nativa de cada producto sin incurrir en el colapso espacial ni en el desajuste vertical del vecino más cercano, se utilizó el **operador híbrido bilineal–topográfico 3×3**:

$$P_{\text{sat,hyb}}(x_s, y_s, z_s, t) = \gamma_{\text{orog}}(z_s, \Delta_{\text{nat}}) \cdot \left[ \alpha \sum_{j=1}^{4} w_j^{\text{bil}}(x_s, y_s) P_j^{\text{nat}}(t) + (1 - \alpha) \sum_{k \in \mathcal{N}_{3\times 3}(s)} w_k^{\text{topo}}(d_k, \Delta Z_k) P_k^{\text{nat}}(t) \right]$$

con $\alpha = 0.72$, pesos topográficos gaussianos $w_k^{\text{topo}} \propto \exp(-d_k^2 / 2L_h^2)\cdot \exp(-(Z_k^{\text{nat}} - z_s)^2 / 2L_z^2)$, ancho de banda de isocota $L_z = 165\text{ m}$ y $L_h = \max(0.85\,\Delta_{\text{nat}}\cdot 110\text{ km},\; 4.0\text{ km})$. Se comparó sistemáticamente contra vecino más cercano (1 nodo) e interpolación bilineal pura (4 nodos).

### 5.4. Evaluación dual, escalas temporales y estratificaciones
* **Escalas temporales:** agregación sobre los `55,076` días comunes en `mm/día` a escala diaria, pentadal (bloques de `5` días, mínimo `3` válidos), decadal (`10` días, mínimo `6` válidos) y mensual (`1,851` estación-mes).
* **Detección diaria:** POD, FAR, CSI, FBIAS y HSS para umbrales de `0.1`, `1.0`, `5.0`, `10.0 mm/d` y el percentil `90` zonal, más un diagnóstico de falsas alarmas por estratocúmulos invernales en Costa (`mayo–noviembre`).
* **Estratificación mensual:** por piso altitudinal (`4` pisos), distancia al mar (`< 55`, `55–77`, `> 77 km`), trimestre estacional (`DEF`, `MAM`, `JJA`, `SON`) y cuenca hidrográfica (`7` cuencas).

### 5.5. Integración geoestadística KED y validación espacial (LOSO y LOBO)
Para cada piso altitudinal $z$, el modelo KED ajusta una deriva externa lineal usando el satélite ganador zonal $P^*_{\text{sat},z}$, la elevación SRTM $Z_{\text{DEM}}$ y —únicamente en la variante completa— la referencia $P_{\text{PISCOp}}$, e interpola los residuales $\varepsilon(s_i,t)$ mediante kriging ordinario con semivariograma esférico isotrópico (restringido al mismo régimen: Costa/Yunga con alcance `28 km`, Quechua/Puna con alcance `42 km`), aplicando una compuerta de estiaje costero (`< 3.5 mm/mes` en mayo–octubre):

$$\hat{P}_{\text{KED}}(s_0, t) = \max\!\left(0,\; \left[\hat{\beta}_{0,z} + \hat{\beta}_{1,z} P^*_{\text{sat},z}(s_0, t) + \hat{\beta}_{2,z} P_{\text{ref}}(s_0, t) + \hat{\beta}_{3,z} Z_{\text{DEM}}(s_0) + \sum_{i \in \mathcal{N}_z} w_i(s_0)\,\varepsilon(s_i, t)\right] \cdot G_{\text{costa}}(s_0, t)\right)$$

Se reportan de manera transparente **dos variantes**: (a) **KED satelital puro** (`β₂ = 0`, 100% independiente de PISCOp) y (b) **KED completo** (incluye PISCOp como covariable auxiliar). Ambas se evalúan mediante **LOSO-CV** (`31` estaciones) y **LOBO-CV** (`7` cuencas). La recomendación por piso y temporada adopta el KED solo si reduce el RMSE al menos un **5%** respecto al mejor satélite crudo; en caso contrario se mantiene el satélite crudo.

### 5.6. Incertidumbre espacial y gradiente sesgo–altitud
La incertidumbre local se cuantifica con el error estándar de kriging ($\sigma_{\text{KED}}$ en `mm/mes`) sobre la grilla regional de `0.01°` y se vincula con la distancia euclidiana a la estación más cercana y la máscara de sombra instrumental (`> 4,000 m` o `≥ 25 km`). Adicionalmente, se estima por regresión lineal simple la pendiente del sesgo medio por estación (`sim − obs`) frente a la altitud (`km`) antes y después de la integración KED.

---

## 6. Resultados

### 6.1. Muestra de evaluación y sensibilidad del operador píxel–estación
La Tabla 4 resume la base validada. La Figura 2 contrasta los cuatro productos en su malla nativa original frente a la precipitación media anual observada.

**Tabla 4.** Resumen de la muestra de evaluación (`2020–2026`).

| Elemento de la muestra | Valor |
| :--- | ---: |
| Periodo de evaluación | Enero 2020 – octubre 2026 (2,480 días calendario) |
| Estaciones activas validadas (red SENAMHI) | 31 estaciones (4 Costa, 4 Yunga, 19 Quechua, 4 Puna) |
| Registros diarios totales evaluados | 57,121 días-estación (55,076 días comunes a los 4 productos) |
| Estación-mes totales / válidos (QC ≥ 85%) | 1,919 / 1,851 (96.46 %) |
| Media mensual observada (n = 1,851) | 36.33 mm/mes (1.21 mm/día) |
| Dominio espacial de mapeo KED (0.01°) | 29,175 km² (7 cuencas + provincias contenedoras) |

![Comparativa espacial en escala nativa original](figures/fig02_comparativa_escala_nativa.png)
*Figura 2.* Precipitación media anual (`2020–2026`, `mm/año`) en la resolución nativa original de cada producto frente a las 31 estaciones terrestres (círculos con borde rojo).

La Tabla 5 y la Figura 3 muestran que el **vecino más cercano** colapsa estaciones en celdas repetidas (`19/31` series únicas en PERSIANN-CDR, `29/31` en IMERG y `30/31` en CHIRPS) y genera desajustes verticales medios de `311.7` a `905.8 m`. La **interpolación bilineal pura** individualiza las 31 estaciones pero no reduce el error altitudinal (lo aumenta en CHIRPS e IMERG). En cambio, el **operador híbrido bilineal–topográfico 3×3** individualiza las `31/31` estaciones, abate `|ΔZ|` en `41.4%` (CHIRPS), `38.7%` (IMERG) y `56.6%` (PERSIANN-CDR) y mejora el KGE mensual en los tres satélites (`+0.1052`, `+0.0535` y `+0.0786`, respectivamente).

**Tabla 5.** Comparativa de métodos de asignación píxel–estación en escala nativa (`n = 1,851` estación-mes).

| Producto | Método de asignación | Series únicas | |ΔZ| (m) | KGE | RMSE (mm/mes) | PBIAS | CSI ≥1 mm/d |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: |
| CHIRPS v2.0 (0.05°) | Vecino más cercano (1 nodo) | 30/31 | 311.7 | 0.6095 | 36.37 | -32.97% | 0.5396 |
| CHIRPS v2.0 (0.05°) | Bilineal (4 nodos) | 31/31 | 346.3 | 0.6396 | 35.10 | -29.25% | 0.5462 |
| CHIRPS v2.0 (0.05°) | <strong>Híbrido bilineal–topográfico 3×3</strong> | <strong>31/31</strong> | <strong>182.8</strong> | <strong>0.7147</strong> | <strong>32.26</strong> | <strong>-21.38%</strong> | <strong>0.5570</strong> |
| GPM IMERG V07 (0.10°) | Vecino más cercano (1 nodo) | 29/31 | 593.1 | 0.6030 | 33.71 | -35.46% | 0.5947 |
| GPM IMERG V07 (0.10°) | Bilineal (4 nodos) | 31/31 | 645.9 | 0.6130 | 33.31 | -33.47% | 0.5988 |
| GPM IMERG V07 (0.10°) | <strong>Híbrido bilineal–topográfico 3×3</strong> | <strong>31/31</strong> | <strong>363.6</strong> | <strong>0.6565</strong> | <strong>33.18</strong> | <strong>-29.40%</strong> | <strong>0.6087</strong> |
| PERSIANN-CDR (0.25°) | Vecino más cercano (1 nodo) | 19/31 | 905.8 | 0.4687 | 41.91 | -43.75% | 0.4956 |
| PERSIANN-CDR (0.25°) | Bilineal (4 nodos) | 31/31 | 809.8 | 0.4612 | 41.99 | -43.42% | 0.4974 |
| PERSIANN-CDR (0.25°) | <strong>Híbrido bilineal–topográfico 3×3</strong> | <strong>31/31</strong> | <strong>392.8</strong> | <strong>0.5473</strong> | <strong>37.88</strong> | <strong>-35.44%</strong> | <strong>0.5281</strong> |
| PISCOp v3.0 (ref.) | Vecino más cercano (1 nodo) | 29/31 | 593.1 | 0.8728 | 24.51 | -4.96% | 0.6422 |
| PISCOp v3.0 (ref.) | Bilineal (4 nodos) | 31/31 | 645.9 | 0.8658 | 24.66 | -1.56% | 0.6303 |
| PISCOp v3.0 (ref.) | <strong>Híbrido bilineal–topográfico 3×3</strong> | <strong>31/31</strong> | <strong>363.6</strong> | <strong>0.8695</strong> | <strong>25.16</strong> | <strong>-3.00%</strong> | <strong>0.6315</strong> |

![Sensibilidad del método de asignación píxel–estación](figures/fig03_sensibilidad_asignacion.png)
*Figura 3.* (A) Eficiencia mensual KGE y (B) desajuste altitudinal medio `|ΔZ|` según el método de extracción en la grilla nativa de cada producto.

### 6.2. Objetivo 1: Sesgo, error y detección por escala temporal
Al agregar temporalmente, los errores aleatorios se compensan y el RMSE disminuye con rapidez (Tabla 6, Figura 4A–C). **GPM IMERG V07** es el mejor satélite puro a escala **diaria** (`KGE = 0.5526`, `RMSE = 2.213 mm/d`, `r = 0.717`), mientras que **CHIRPS v2.0** lidera en escalas **pentadal, decadal y mensual** (`KGE = 0.6729`, `0.7205` y `0.7145`, respectivamente). El sesgo relativo se mantiene casi constante entre escalas diaria, pentadal y decadal (`−16.8%` en CHIRPS, `−24.3%` en IMERG y `−31.7%` en PERSIANN-CDR), lo que evidencia un componente sistemático susceptible de corrección.

**Tabla 6.** Métricas continuas globales por escala temporal (`mm/día`, días comunes).

| Escala | n | Producto | PBIAS | MAE (mm/d) | RMSE (mm/d) | r | KGE |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| Diaria | 55,076 | CHIRPS v2.0 | -16.85% | 0.973 | 2.516 | 0.587 | 0.5148 |
| Diaria | 55,076 | GPM IMERG V07 | -24.35% | 0.856 | 2.213 | 0.717 | 0.5526 |
| Diaria | 55,076 | PERSIANN-CDR | -31.74% | 1.030 | 2.509 | 0.626 | 0.3798 |
| Diaria | 55,076 | PISCOp v3.0 | -0.44% | 0.791 | 2.091 | 0.739 | 0.6839 |
| Pentadal (5 d) | 11,071 | CHIRPS v2.0 | -16.77% | 0.646 | 1.450 | 0.780 | 0.6729 |
| Pentadal (5 d) | 11,071 | GPM IMERG V07 | -24.30% | 0.617 | 1.374 | 0.837 | 0.6496 |
| Pentadal (5 d) | 11,071 | PERSIANN-CDR | -31.67% | 0.777 | 1.625 | 0.782 | 0.5050 |
| Pentadal (5 d) | 11,071 | PISCOp v3.0 | -0.34% | 0.542 | 1.237 | 0.840 | 0.8002 |
| Decadal (10 d) | 5,524 | CHIRPS v2.0 | -16.81% | 0.555 | 1.166 | 0.834 | 0.7205 |
| Decadal (10 d) | 5,524 | GPM IMERG V07 | -24.28% | 0.543 | 1.121 | 0.880 | 0.6838 |
| Decadal (10 d) | 5,524 | PERSIANN-CDR | -31.66% | 0.706 | 1.366 | 0.835 | 0.5463 |
| Decadal (10 d) | 5,524 | PISCOp v3.0 | -0.38% | 0.459 | 0.977 | 0.877 | 0.8464 |
| Mensual | 1,851 | CHIRPS v2.0 | -21.42% | 0.512 | 1.083 | 0.841 | 0.7145 |
| Mensual | 1,851 | GPM IMERG V07 | -29.39% | 0.546 | 1.113 | 0.860 | 0.6572 |
| Mensual | 1,851 | PERSIANN-CDR | -35.44% | 0.697 | 1.269 | 0.854 | 0.5494 |
| Mensual | 1,851 | PISCOp v3.0 | -3.04% | 0.405 | 0.847 | 0.894 | 0.8688 |

En detección categórica diaria reconciliada directamente desde la serie diaria oficial (Tabla 7, Figura 4D–F), **GPM IMERG V07 (`UTC−5`)** logra el mayor índice de éxito crítico (`CSI`) y `HSS` en lluvia moderada (`≥ 1.0 mm/d`) a escala regional (`CSI = 0.609`, `HSS = 0.689`) y en los cuatro pisos altitudinales (Costa `0.122`, Yunga `0.331`, Quechua `0.650`, Puna `0.630`). En eventos extremos (`≥ 10.0 mm/d`) la detección cae drásticamente en los tres satélites (POD regional de `0.014` a `0.134`), destacando únicamente CHIRPS en Puna (`CSI = 0.168`, `POD = 0.211`) por su mayor resolución espacial. En Costa invernal (`mayo–noviembre`, `≥ 0.1 mm/d`), aunque las estaciones solo registran lluvia el `5.74%` de los días, las falsas alarmas alcanzan `86.5%` (CHIRPS), `89.0%` (IMERG) y `93.9%` (PERSIANN-CDR) debido a los mantos de estratocúmulos costeros.

**Tabla 7.** Desempeño categórico diario reconciliado por estrato y umbral (POD, FAR, CSI, FBIAS, HSS).

| Estrato | Umbral (mm/d) | Producto | POD | FAR | CSI | FBIAS | HSS |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: |
| Regional | ≥ 0.1 | CHIRPS v2.0 | 0.886 | 0.499 | 0.471 | 1.77 | 0.471 |
| Regional | ≥ 0.1 | GPM IMERG V07 | 0.954 | 0.506 | 0.483 | 1.93 | 0.481 |
| Regional | ≥ 0.1 | PERSIANN-CDR | 0.966 | 0.589 | 0.406 | 2.35 | 0.345 |
| Regional | ≥ 0.1 | PISCOp v3.0 | 0.943 | 0.458 | 0.525 | 1.74 | 0.541 |
| Regional | ≥ 1.0 | CHIRPS v2.0 | 0.763 | 0.327 | 0.557 | 1.13 | 0.636 |
| Regional | ≥ 1.0 | GPM IMERG V07 | 0.810 | 0.290 | 0.609 | 1.14 | 0.689 |
| Regional | ≥ 1.0 | PERSIANN-CDR | 0.757 | 0.364 | 0.528 | 1.19 | 0.601 |
| Regional | ≥ 1.0 | PISCOp v3.0 | 0.857 | 0.294 | 0.631 | 1.21 | 0.707 |
| Regional | ≥ 5.0 | CHIRPS v2.0 | 0.353 | 0.430 | 0.279 | 0.62 | 0.397 |
| Regional | ≥ 5.0 | GPM IMERG V07 | 0.338 | 0.278 | 0.299 | 0.47 | 0.430 |
| Regional | ≥ 5.0 | PERSIANN-CDR | 0.143 | 0.330 | 0.134 | 0.21 | 0.211 |
| Regional | ≥ 5.0 | PISCOp v3.0 | 0.565 | 0.323 | 0.445 | 0.83 | 0.582 |
| Regional | ≥ 10.0 | CHIRPS v2.0 | 0.134 | 0.594 | 0.112 | 0.33 | 0.190 |
| Regional | ≥ 10.0 | GPM IMERG V07 | 0.117 | 0.275 | 0.112 | 0.16 | 0.195 |
| Regional | ≥ 10.0 | PERSIANN-CDR | 0.013 | 0.538 | 0.013 | 0.03 | 0.025 |
| Regional | ≥ 10.0 | PISCOp v3.0 | 0.350 | 0.376 | 0.289 | 0.56 | 0.436 |
| Costa | ≥ 1.0 | CHIRPS v2.0 | 0.427 | 0.899 | 0.089 | 4.23 | 0.147 |
| Costa | ≥ 1.0 | GPM IMERG V07 | 0.505 | 0.862 | 0.121 | 3.66 | 0.202 |
| Costa | ≥ 1.0 | PERSIANN-CDR | 0.660 | 0.920 | 0.077 | 8.28 | 0.124 |
| Costa | ≥ 1.0 | PISCOp v3.0 | 0.427 | 0.795 | 0.161 | 2.09 | 0.265 |
| Yunga | ≥ 1.0 | CHIRPS v2.0 | 0.622 | 0.659 | 0.282 | 1.83 | 0.387 |
| Yunga | ≥ 1.0 | GPM IMERG V07 | 0.680 | 0.608 | 0.331 | 1.73 | 0.451 |
| Yunga | ≥ 1.0 | PERSIANN-CDR | 0.780 | 0.697 | 0.279 | 2.57 | 0.377 |
| Yunga | ≥ 1.0 | PISCOp v3.0 | 0.676 | 0.611 | 0.328 | 1.74 | 0.447 |
| Yunga | ≥ 5.0 | CHIRPS v2.0 | 0.148 | 0.840 | 0.083 | 0.92 | 0.142 |
| Yunga | ≥ 5.0 | GPM IMERG V07 | 0.200 | 0.589 | 0.155 | 0.49 | 0.262 |
| Yunga | ≥ 5.0 | PERSIANN-CDR | 0.174 | 0.667 | 0.129 | 0.52 | 0.221 |
| Yunga | ≥ 5.0 | PISCOp v3.0 | 0.278 | 0.610 | 0.194 | 0.71 | 0.317 |
| Quechua | ≥ 1.0 | CHIRPS v2.0 | 0.776 | 0.274 | 0.600 | 1.07 | 0.655 |
| Quechua | ≥ 1.0 | GPM IMERG V07 | 0.822 | 0.243 | 0.650 | 1.09 | 0.707 |
| Quechua | ≥ 1.0 | PERSIANN-CDR | 0.774 | 0.286 | 0.590 | 1.08 | 0.644 |
| Quechua | ≥ 1.0 | PISCOp v3.0 | 0.878 | 0.260 | 0.671 | 1.19 | 0.723 |
| Quechua | ≥ 10.0 | CHIRPS v2.0 | 0.113 | 0.588 | 0.097 | 0.27 | 0.163 |
| Quechua | ≥ 10.0 | GPM IMERG V07 | 0.111 | 0.268 | 0.106 | 0.15 | 0.184 |
| Quechua | ≥ 10.0 | PERSIANN-CDR | 0.013 | 0.543 | 0.012 | 0.03 | 0.022 |
| Quechua | ≥ 10.0 | PISCOp v3.0 | 0.361 | 0.353 | 0.302 | 0.56 | 0.449 |
| Puna | ≥ 1.0 | CHIRPS v2.0 | 0.763 | 0.285 | 0.585 | 1.07 | 0.590 |
| Puna | ≥ 1.0 | GPM IMERG V07 | 0.805 | 0.256 | 0.630 | 1.08 | 0.652 |
| Puna | ≥ 1.0 | PERSIANN-CDR | 0.695 | 0.278 | 0.548 | 0.96 | 0.559 |
| Puna | ≥ 1.0 | PISCOp v3.0 | 0.836 | 0.275 | 0.634 | 1.15 | 0.645 |
| Puna | ≥ 10.0 | CHIRPS v2.0 | 0.211 | 0.546 | 0.168 | 0.46 | 0.253 |
| Puna | ≥ 10.0 | GPM IMERG V07 | 0.149 | 0.273 | 0.141 | 0.20 | 0.229 |
| Puna | ≥ 10.0 | PERSIANN-CDR | 0.017 | 0.467 | 0.017 | 0.03 | 0.029 |
| Puna | ≥ 10.0 | PISCOp v3.0 | 0.334 | 0.430 | 0.267 | 0.59 | 0.390 |

![Desempeño por escala temporal y evaluación categórica diaria](figures/fig04_escalas_temporales_y_deteccion.png)
*Figura 4.* (A–C) Evolución de KGE, PBIAS y RMSE entre escalas diaria, pentadal, decadal y mensual. (D) CSI diario (`≥ 1.0 mm/d`) por piso altitudinal. (E) Caída de POD al aumentar el umbral. (F) Falsa alarma costera invernal (`mayo–noviembre`, `≥ 0.1 mm/d`).

### 6.3. Objetivo 2: Desempeño por altitud, distancia al mar, estación del año y cuenca
La **altitud** es el factor que más diferencia el error satelital (Tabla 8, Figura 5A). En Costa (`0–800 m`, media real `1.34 mm/mes`) todos los productos sobreestiman severamente (`PBIAS` de `+332%` a `+751%`, `KGE < −2.39`), principalmente por un denominador muy pequeño. En Yunga (`800–2,300 m`) la sobreestimación baja a `+49%–+101%` y **IMERG** obtiene el mejor rendimiento (`KGE = 0.3880`, `RMSE = 12.39 mm/mes`). A partir de `2,300 m` el signo del sesgo se invierte: en Quechua/Suni (`n = 1,087`) y Puna (`n = 230`) **CHIRPS v2.0** lidera (`KGE = 0.7238` y `0.4983`), aunque todos subestiman entre `−23.6%` y `−54.1%`.

**Tabla 8.** Métricas mensuales por piso altitudinal (`mm/mes`, `n = 1,851`).

| Piso altitudinal | n | Producto | Obs. | Sim. | KGE | r | β | RMSE | PBIAS |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Total Regional | 1851 | CHIRPS v2.0 | 36.33 | 28.57 | 0.7147 | 0.840 | 0.79 | 32.26 | -21.38% |
| Total Regional | 1851 | GPM IMERG V07 | 36.33 | 25.65 | 0.6565 | 0.859 | 0.71 | 33.18 | -29.40% |
| Total Regional | 1851 | PERSIANN-CDR | 36.33 | 23.46 | 0.5473 | 0.852 | 0.65 | 37.88 | -35.44% |
| Total Regional | 1851 | PISCOp v3.0 SENAMHI | 36.33 | 35.24 | 0.8695 | 0.894 | 0.97 | 25.16 | -3.00% |
| Costa (0–800 m) | 278 | CHIRPS v2.0 | 1.34 | 6.35 | -2.7994 | 0.508 | 4.76 | 11.81 | +375.70% |
| Costa (0–800 m) | 278 | GPM IMERG V07 | 1.34 | 5.77 | -2.3934 | 0.476 | 4.32 | 8.39 | +332.01% |
| Costa (0–800 m) | 278 | PERSIANN-CDR | 1.34 | 11.37 | -6.5599 | 0.470 | 8.51 | 13.33 | +751.15% |
| Costa (0–800 m) | 278 | PISCOp v3.0 SENAMHI | 1.34 | 3.05 | -0.3776 | 0.539 | 2.28 | 5.59 | +128.08% |
| Yunga (800–2,300 m) | 256 | CHIRPS v2.0 | 7.97 | 13.39 | 0.2340 | 0.727 | 1.68 | 16.18 | +68.06% |
| Yunga (800–2,300 m) | 256 | GPM IMERG V07 | 7.97 | 11.90 | 0.3880 | 0.776 | 1.49 | 12.39 | +49.32% |
| Yunga (800–2,300 m) | 256 | PERSIANN-CDR | 7.97 | 16.05 | -0.1260 | 0.744 | 2.01 | 15.66 | +101.37% |
| Yunga (800–2,300 m) | 256 | PISCOp v3.0 SENAMHI | 7.97 | 11.61 | 0.4471 | 0.813 | 1.46 | 11.55 | +45.74% |
| Quechua (2,300–4,000 m) | 1087 | CHIRPS v2.0 | 45.01 | 34.41 | 0.7238 | 0.887 | 0.76 | 30.84 | -23.57% |
| Quechua (2,300–4,000 m) | 1087 | GPM IMERG V07 | 45.01 | 32.06 | 0.6875 | 0.921 | 0.71 | 30.49 | -28.78% |
| Quechua (2,300–4,000 m) | 1087 | PERSIANN-CDR | 45.01 | 26.55 | 0.5528 | 0.900 | 0.59 | 38.83 | -41.03% |
| Quechua (2,300–4,000 m) | 1087 | PISCOp v3.0 SENAMHI | 45.01 | 43.69 | 0.8835 | 0.901 | 0.97 | 25.23 | -2.95% |
| Puna (>4,000 m) | 230 | CHIRPS v2.0 | 69.18 | 44.70 | 0.4983 | 0.683 | 0.65 | 58.48 | -35.38% |
| Puna (>4,000 m) | 230 | GPM IMERG V07 | 69.18 | 34.70 | 0.3518 | 0.652 | 0.50 | 64.91 | -49.84% |
| Puna (>4,000 m) | 230 | PERSIANN-CDR | 69.18 | 31.72 | 0.4164 | 0.784 | 0.46 | 62.73 | -54.14% |
| Puna (>4,000 m) | 230 | PISCOp v3.0 SENAMHI | 69.18 | 60.55 | 0.7716 | 0.809 | 0.88 | 43.59 | -12.46% |

Por **distancia al mar** (Tabla 9, Figura 5B), PERSIANN-CDR falla cerca de la costa (`< 55 km`: `KGE = 0.3328`, `PBIAS = +19.2%`) debido probablemente a la mezcla mar–continente de su píxel de `0.25°`. La franja intermedia (`55–77 km`) concentra las mayores eficiencias satelitales (`CHIRPS KGE = 0.7379`; `IMERG = 0.7180`), mientras que por encima de `77 km` aumenta la subestimación (`−24.6%` a `−44.7%`) y el RMSE (`40.1` a `46.1 mm/mes`).

**Tabla 9.** Métricas mensuales por clase de distancia al mar.

| Distancia al mar | Est. (n) | Producto | Obs. (mm/m) | RMSE (mm/m) | RMSE (mm/d) | r | KGE | PBIAS |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| < 55 km | 9 (583) | CHIRPS v2.0 | 12.72 | 23.31 | 0.792 | 0.821 | 0.5642 | -6.93% |
| < 55 km | 9 (583) | GPM IMERG V07 | 12.72 | 22.63 | 0.769 | 0.867 | 0.5604 | -13.22% |
| < 55 km | 9 (583) | PERSIANN-CDR | 12.72 | 26.93 | 0.913 | 0.731 | 0.3328 | +19.21% |
| < 55 km | 9 (583) | PISCOp v3.0 | 12.72 | 17.39 | 0.593 | 0.915 | 0.7311 | -11.69% |
| 55–77 km | 9 (493) | CHIRPS v2.0 | 38.90 | 27.07 | 0.927 | 0.906 | 0.7379 | -20.15% |
| 55–77 km | 9 (493) | GPM IMERG V07 | 38.90 | 26.45 | 0.904 | 0.930 | 0.7180 | -24.21% |
| 55–77 km | 9 (493) | PERSIANN-CDR | 38.90 | 34.56 | 1.179 | 0.913 | 0.5710 | -36.94% |
| 55–77 km | 9 (493) | PISCOp v3.0 | 38.90 | 23.17 | 0.791 | 0.907 | 0.8649 | +4.56% |
| > 77 km | 13 (775) | CHIRPS v2.0 | 52.47 | 40.13 | 1.335 | 0.794 | 0.6789 | -24.60% |
| > 77 km | 13 (775) | GPM IMERG V07 | 52.47 | 42.42 | 1.411 | 0.805 | 0.6009 | -34.80% |
| > 77 km | 13 (775) | PERSIANN-CDR | 52.47 | 46.06 | 1.529 | 0.843 | 0.5177 | -44.69% |
| > 77 km | 13 (775) | PISCOp v3.0 | 52.47 | 30.71 | 1.024 | 0.872 | 0.8572 | -4.98% |

Por **estación del año** (Tabla 10, Figura 5C), el trimestre seco `JJA` (media `0.84 mm/mes`) produce `KGE` negativos y `PBIAS` entre `+111%` y `+293%` con errores absolutos pequeños (`3.6` a `5.7 mm/mes`). El trimestre más húmedo (`DEF`, media `79.55 mm/mes`) concentra el mayor error (`RMSE = 49.9` a `58.0 mm/mes`), mientras que las transiciones `MAM` y `SON` muestran el mejor balance para CHIRPS (`KGE = 0.695` y `0.694`).

**Tabla 10.** Métricas mensuales por trimestre estacional (`DEF`, `MAM`, `JJA`, `SON`).

| Trimestre | n | Producto | Obs. (mm/m) | RMSE (mm/m) | RMSE (mm/d) | r | KGE | PBIAS |
| :---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| DEF | 472 | CHIRPS v2.0 | 79.55 | 49.89 | 1.706 | 0.744 | 0.6254 | -22.58% |
| DEF | 472 | GPM IMERG V07 | 79.55 | 50.25 | 1.719 | 0.778 | 0.6148 | -28.85% |
| DEF | 472 | PERSIANN-CDR | 79.55 | 58.02 | 1.978 | 0.759 | 0.4710 | -37.26% |
| DEF | 472 | PISCOp v3.0 | 79.55 | 38.82 | 1.332 | 0.830 | 0.7977 | +0.27% |
| MAM | 466 | CHIRPS v2.0 | 44.65 | 35.74 | 1.162 | 0.800 | 0.6948 | -20.89% |
| MAM | 466 | GPM IMERG V07 | 44.65 | 37.65 | 1.223 | 0.835 | 0.6049 | -32.97% |
| MAM | 466 | PERSIANN-CDR | 44.65 | 41.95 | 1.365 | 0.840 | 0.4993 | -38.70% |
| MAM | 466 | PISCOp v3.0 | 44.65 | 28.23 | 0.918 | 0.874 | 0.8112 | -9.95% |
| JJA | 476 | CHIRPS v2.0 | 0.84 | 3.63 | 0.119 | 0.317 | -0.3705 | +111.11% |
| JJA | 476 | GPM IMERG V07 | 0.84 | 5.07 | 0.168 | 0.260 | -1.1049 | +193.05% |
| JJA | 476 | PERSIANN-CDR | 0.84 | 5.65 | 0.187 | 0.187 | -2.0907 | +293.29% |
| JJA | 476 | PISCOp v3.0 | 0.84 | 3.12 | 0.102 | 0.302 | 0.1152 | +43.23% |
| SON | 437 | CHIRPS v2.0 | 19.43 | 18.52 | 0.609 | 0.812 | 0.6938 | -23.50% |
| SON | 437 | GPM IMERG V07 | 19.43 | 19.94 | 0.655 | 0.822 | 0.5977 | -33.61% |
| SON | 437 | PERSIANN-CDR | 19.43 | 23.01 | 0.757 | 0.819 | 0.4260 | -34.90% |
| SON | 437 | PISCOp v3.0 | 19.43 | 13.89 | 0.457 | 0.890 | 0.8605 | -2.56% |

![Estratificaciones espacio-temporales](figures/fig05_estratificaciones_espacio_temporales.png)
*Figura 5.* (A) Inversión del sesgo relativo por piso altitudinal. (B) KGE según distancia al mar. (C) RMSE por trimestre estacional. (D) Matriz de eficiencia KGE por cuenca hidrográfica.

A escala de **cuenca** (Tabla 11, Figura 5D y Figura 7), PISCOp es el mejor producto de los cuatro en las siete cuencas (`KGE` entre `0.687` en Lurín y `0.918` en Chancay-Huaral). Entre los satélites puros, **CHIRPS** lidera el balance mensual en cinco cuencas según la tabla maestra (Huaura, Chancay-Huaral, Chillón, Rímac y Lurín) e **IMERG** en dos (Mala y Cañete por menor RMSE, `19.41 mm/mes`, aunque en Cañete CHIRPS tiene un `KGE` ligeramente mayor: `0.7291` vs. `0.7206`). Para detección diaria (`≥ 1.0 mm/d`), **IMERG** lidera en las siete cuencas.

**Tabla 11.** Matriz resumen de desempeño y satélite puro recomendado por cuenca.

| Cuenca | Est. | Rango alt. (m) | KGE PISCOp | Satélite mensual | KGE sat. | RMSE | Satélite diario | CSI diario |
| :--- | :---: | :---: | ---: | :--- | ---: | ---: | :--- | ---: |
| Huaura | 4 | 1867-4431 | 0.749 | CHIRPS v2.0 | 0.4244 | 55.05 | GPM IMERG V07 | 0.293 |
| Chancay-Huaral | 3 | 339-3509 | 0.918 | CHIRPS v2.0 | 0.7198 | 24.37 | GPM IMERG V07 | 0.344 |
| Chillón | 4 | 2654-3994 | 0.886 | CHIRPS v2.0 | 0.7719 | 24.84 | GPM IMERG V07 | 0.310 |
| Rímac | 10 | 634-4500 | 0.891 | CHIRPS v2.0 | 0.7863 | 24.82 | GPM IMERG V07 | 0.316 |
| Lurín | 3 | 1518-3890 | 0.686 | CHIRPS v2.0 | 0.5498 | 40.81 | GPM IMERG V07 | 0.226 |
| Mala | 2 | 2848-3171 | 0.843 | GPM IMERG V07 | 0.6400 | 42.00 | GPM IMERG V07 | 0.326 |
| Cañete | 5 | 303-4256 | 0.850 | GPM IMERG V07 | 0.7206 | 19.41 | GPM IMERG V07 | 0.243 |

![Zonificación regional del satélite puro recomendado](figures/fig07_recomendacion_zonal.png)
*Figura 6.* Zonificación regional del satélite puro recomendado para (A) balance mensual (CHIRPS en Quechua/Suni y Puna; IMERG en Costa y Yunga) y (B) detección diaria (`≥ 1.0 mm/d`, IMERG en las siete cuencas y cuatro pisos).

### 6.4. Objetivo 3: Integración KED, ablación (con y sin PISCOp) y validación LOSO/LOBO
La Tabla 12 descompone el desempeño de cada etapa en validación cruzada espacial doble (**LOSO** y **LOBO**). El **KED completo** (satélite ganador + PISCOp + DEM + residuales) alcanza **`LOSO KGE = 0.8872`**, **`RMSE = 23.03 mm/mes` (`0.771 mm/d`)**, **`R² = 0.8310`** y **`PBIAS = +3.74%`**, reduciendo el RMSE `28.6%` frente a CHIRPS crudo (`32.26 mm/mes`). Al excluir una cuenca completa (**LOBO**), el RMSE sube moderadamente a `25.60 mm/mes` y el KGE se mantiene en `0.7926`.

La ablación sin PISCOp revela con transparencia el aporte puro del componente satelital–topográfico: el **KED satelital puro** alcanza **`LOSO KGE = 0.8071`**, **`RMSE = 30.95 mm/mes` (`1.030 mm/d`)** y **`R² = 0.6948`** (`LOBO: KGE = 0.6854`, `RMSE = 35.07 mm/mes`), mejorando el KGE de CHIRPS en `+0.0924` y prácticamente eliminando la tendencia del sesgo con la altitud, aunque queda por debajo de PISCOp v3.0 (`KGE = 0.8695`, `RMSE = 25.16 mm/mes`) cuando no se incorpora información de la red nacional en la deriva.

**Tabla 12.** Ablación del modelo KED y comparación con satélites nativos y PISCOp (`n = 1,851`).

| Modelo / etapa | LOSO R² | LOSO RMSE (mm/m) | LOSO RMSE (mm/d) | LOSO KGE | LOSO PBIAS | LOBO RMSE | LOBO KGE |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CHIRPS v2.0 (0.05°, nativo) | 0.6684 | 32.26 | 1.083 | 0.7147 | -21.38% | — | — |
| GPM IMERG V07 (0.10°, nativo) | 0.6491 | 33.18 | 1.113 | 0.6565 | -29.40% | — | — |
| PERSIANN-CDR (0.25°, nativo) | 0.5428 | 37.88 | 1.269 | 0.5473 | -35.44% | — | — |
| PISCOp v3.0 (0.10°, referencia) | 0.7983 | 25.16 | 0.847 | 0.8695 | -3.00% | — | — |
| Campo base satélite ganador zonal | 0.6765 | 31.86 | 1.070 | 0.7136 | -22.19% | — | — |
| Deriva satélite puro + DEM (sin kriging) | 0.6191 | 34.57 | 1.153 | 0.7445 | +8.53% | 37.47 | 0.6446 |
| <strong>KED satelital puro (sin PISCOp)</strong> | <strong>0.6948</strong> | <strong>30.95</strong> | <strong>1.030</strong> | <strong>0.8071</strong> | <strong>+10.55%</strong> | <strong>35.07</strong> | <strong>0.6854</strong> |
| Deriva satélite + PISCOp + DEM (sin kriging) | 0.7688 | 26.93 | 0.905 | 0.8290 | +2.83% | 28.59 | 0.7483 |
| <strong>KED completo (satélite + PISCOp + DEM)</strong> | <strong>0.8310</strong> | <strong>23.03</strong> | <strong>0.771</strong> | <strong>0.8872</strong> | <strong>+3.74%</strong> | <strong>25.60</strong> | <strong>0.7926</strong> |

Por cuenca (Tabla 13), la validación LOBO confirma la buena transferencia espacial en Chancay-Huaral (`11.18 mm/mes`), Chillón (`17.47`), Mala (`24.13`), Lurín (`26.52`) y Cañete (`23.13`), mientras que **Huaura** (`42.51 mm/mes`) y **Rímac** (`24.17` vs. `16.02` en LOSO) presentan las mayores penalizaciones al perder las estaciones propias. En Cañete, el KED satelital puro (`46.30 mm/mes`) es superado claramente por el satélite crudo IMERG (`19.41 mm/mes`) debido al reducido número de estaciones costeras y de valle bajo.

**Tabla 13.** Desempeño de validación cruzada por cuenca (LOSO vs. LOBO, RMSE en `mm/mes`).

| Cuenca | Est. (n) | Mejor crudo | RMSE crudo | KED puro LOSO | KED puro LOBO | KED comp. LOSO | KED comp. LOBO | Mejora (%) |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Huaura | 4 (233) | PERSIANN-CDR | 54.72 | 50.30 | 52.17 | 42.05 | 42.51 | +23.2% |
| Chancay-Huaral | 3 (190) | CHIRPS v2.0 | 24.37 | 11.70 | 11.87 | 11.33 | 11.18 | +53.5% |
| Chillón | 4 (245) | CHIRPS v2.0 | 24.84 | 16.90 | 20.30 | 15.28 | 17.47 | +38.5% |
| Rímac | 10 (627) | CHIRPS v2.0 | 24.82 | 17.70 | 32.04 | 16.02 | 24.17 | +35.5% |
| Lurín | 3 (158) | GPM IMERG V07 | 40.76 | 29.25 | 26.49 | 26.48 | 26.52 | +35.0% |
| Mala | 2 (72) | GPM IMERG V07 | 42.00 | 28.04 | 28.27 | 24.19 | 24.13 | +42.4% |
| Cañete | 5 (326) | GPM IMERG V07 | 19.41 | 46.30 | 46.40 | 23.13 | 23.13 | -19.2% |

La **pendiente del sesgo frente a la altitud** (Tabla 14, Figura 7) confirma el problema estructural de los tres satélites crudos: todos exhiben pendientes negativas altamente significativas (`−7.86` a `−13.01 mm/mes·km`, `r = −0.69` a `−0.90`, `p < 0.001`). Tanto el **KED satelital puro** (`+2.43 mm/mes·km`, `p = 0.463`) como el **KED completo** (`+0.20 mm/mes·km`, `p = 0.910`) eliminan estadísticamente ese gradiente.

**Tabla 14.** Regresión lineal del sesgo medio por estación (`sim − obs`) frente a la altitud (`n = 31`).

| Producto / modelo | Pendiente (mm/mes·km) | Pendiente (mm/d·km) | r | Valor p | Sesgo medio (mm/mes) |
| :--- | ---: | ---: | ---: | :---: | ---: |
| CHIRPS v2.0 | -7.86 | -0.262 | -0.689 | < 0.001 | -8.44 |
| GPM IMERG V07 | -9.60 | -0.319 | -0.739 | < 0.001 | -11.48 |
| PERSIANN-CDR | -13.01 | -0.432 | -0.901 | < 0.001 | -14.01 |
| PISCOp v3.0 | -2.94 | -0.098 | -0.423 | 0.018 | -1.40 |
| KED satelital puro | +2.43 | +0.079 | 0.137 | 0.463 | +4.37 |
| KED completo | +0.20 | +0.006 | 0.021 | 0.910 | +1.62 |

![Sesgo por estación en función de la altitud y dispersión LOSO](figures/fig06_sesgo_altitud_y_dispersion.png)
*Figura 7.* (A–E) Regresión del sesgo medio por estación frente a la altitud para los tres satélites nativos, el KED satelital puro y el KED completo. (F) Dispersión mensual observada vs. estimada (CHIRPS crudo vs. KED completo en LOSO).

Aplicando la regla de recomendar el modelo integrado solo si reduce el RMSE al menos un **5%** respecto al mejor satélite crudo (Tabla 15), el **KED completo** se recomienda en **5 de 8 combinaciones** de piso y temporada (Costa húmeda `+57.2%`, Costa seca `+23.7%`, Quechua húmeda `+30.8%`, Quechua seca `+11.3%` y Puna húmeda `+29.3%`). En las **3 combinaciones restantes** se recomienda conservar el satélite crudo: **Yunga húmeda** (`IMERG`), **Yunga seca** (`CHIRPS`) y **Puna seca** (`CHIRPS`, donde el KED puro incluso deteriora el error en `−132.4%`).

**Tabla 15.** Recomendación por piso altitudinal y temporada (regla de mejora mínima de RMSE ≥ 5%).

| Piso altitudinal | Temporada | n | Mejor crudo | RMSE crudo | RMSE KED puro | RMSE KED comp. | Mejora KED | Recomendación (≥5%) |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| Costa / Chala (0–800 m) | Húmeda (Dic–Abr) | 119 | GPM IMERG V07 | 12.10 | 5.36 | 5.18 | +57.2% | <strong>KED completo</strong> |
| Costa / Chala (0–800 m) | Seca (May–Nov) | 159 | CHIRPS v2.0 | 2.19 | 1.66 | 1.67 | +23.7% | <strong>KED completo</strong> |
| Yunga Fluvial (800–2,300 m) | Húmeda (Dic–Abr) | 106 | GPM IMERG V07 | 18.46 | 18.59 | 18.81 | -1.9% | <strong>GPM IMERG V07 crudo</strong> |
| Yunga Fluvial (800–2,300 m) | Seca (May–Nov) | 150 | CHIRPS v2.0 | 3.71 | 6.97 | 5.53 | -49.1% | <strong>CHIRPS v2.0 crudo</strong> |
| Quechua / Suni (2,300–4,000 m) | Húmeda (Dic–Abr) | 463 | GPM IMERG V07 | 44.60 | 34.80 | 30.87 | +30.8% | <strong>KED completo</strong> |
| Quechua / Suni (2,300–4,000 m) | Seca (May–Nov) | 624 | CHIRPS v2.0 | 10.75 | 9.08 | 9.53 | +11.3% | <strong>KED completo</strong> |
| Puna / Jalca (>4,000 m) | Húmeda (Dic–Abr) | 92 | CHIRPS v2.0 | 86.80 | 81.31 | 61.36 | +29.3% | <strong>KED completo</strong> |
| Puna / Jalca (>4,000 m) | Seca (May–Nov) | 138 | CHIRPS v2.0 | 26.02 | 60.46 | 25.77 | +1.0% | <strong>CHIRPS v2.0 crudo</strong> |

**Prueba de sensibilidad de completitud mensual:** los resultados son prácticamente invariantes frente al umbral de días válidos por mes — >= 50% días válidos: n = 1883, CHIRPS KGE = 0.7158 (RMSE 32.02), KED puro KGE = 0.8103 (RMSE 30.67), KED completo KGE = 0.8898 (RMSE 22.81); >= 85% días válidos (oficial): n = 1851, CHIRPS KGE = 0.7147 (RMSE 32.26), KED puro KGE = 0.8071 (RMSE 30.95), KED completo KGE = 0.8872 (RMSE 23.03); >= 25 días válidos: n = 1865, CHIRPS KGE = 0.7152 (RMSE 32.14), KED puro KGE = 0.8084 (RMSE 30.83), KED completo KGE = 0.8886 (RMSE 22.94).

### 6.5. Objetivo 4: Incertidumbre espacial, sombra instrumental y climatología mensual
La Figura 8 y la Tabla 16 cuantifican la distribución de la red, el error estándar $\sigma_{\text{KED}}$ y la sombra instrumental sobre el dominio regional. La red está fuertemente concentrada en **Quechua/Suni** (`61.3%` de las estaciones en `21.6%` del área; distancia media `15.82 km`), mientras que **Puna/Jalca** ocupa el `31.4%` del territorio y aporta la mayor precipitación húmeda (`593.3 mm` en `Dic–Abr`) con apenas `4` estaciones (`12.9%` de la red). Por definición (`> 4,000 m` o `≥ 25 km`), el **100.0% de la Puna** y el **66.0% de la Costa** (interfluvios áridos sin pluviómetros) permanecen en sombra instrumental.

**Tabla 16.** Cobertura de estaciones, incertidumbre $\sigma_{\text{KED}}$ y sombra instrumental por piso altitudinal.

| Piso altitudinal | Área (km²)* | % área | Estaciones (%) | Dist. media (km) | % sombra | KED Dic–Abr (mm) | σ_KED (mm/mes) |
| :--- | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| Costa / Chala (0–800 m) | 6,991 | 24.0% | 4 (12.9%) | 38.62 | 66.0% | 19.8 | 18.06 |
| Yunga Fluvial (800–2,300 m) | 6,748 | 23.1% | 4 (12.9%) | 24.66 | 42.5% | 85.5 | 17.21 |
| Quechua / Suni (2,300–4,000 m) | 6,288 | 21.6% | 19 (61.3%) | 15.82 | 21.0% | 333.1 | 15.91 |
| Puna / Jalca (>4,000 m) | 9,148 | 31.4% | 4 (12.9%) | 16.25 | 100.0% | 593.3 | 17.08 |

*Nota sobre el área: las superficies en km² corresponden al dominio regional consolidado de `29,175 km²` calculado en la Fase 4; las proporciones porcentuales por piso coinciden con la grilla de `0.01°`.*

![Integración KED, incertidumbre y sombra instrumental](figures/fig08_ked_integracion_e_incertidumbre.png)
*Figura 8.* (A) Campo base del satélite ganador zonal (`Dic–Abr`). (B) Precipitación integrada KED (`Dic–Abr`). (C) Incertidumbre espacial ($\sigma_{\text{KED}}$, `mm/mes`). (D) Distancia a la estación más cercana y zonas de sombra instrumental (`> 4,000 m` o `≥ 25 km`).

La climatología mensual corregida sobre la grilla `2020–2026` (Tabla 17, Figuras 9 y 10) reproduce con nitidez la estacionalidad andino-costera: el máximo regional ocurre entre **enero y marzo** (`63.9` a `77.7 mm/mes` en KED frente a `45.0` a `52.4 mm/mes` en el satélite base) y el mínimo entre **junio y agosto** (`7.8` a `8.4 mm/mes`). El error estándar $\sigma_{\text{KED}}$ escala con la intensidad lluviosa, alcanzando su pico en **febrero (`26.1 mm/mes`)** y su mínimo en **mayo (`3.2 mm/mes`)**.

**Tabla 17.** Promedio regional mensual sobre la grilla (`2020–2026`, `mm/mes`).

| Variable (mm/mes) | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago | Set | Oct | Nov | Dic |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Satélite base zonal | 45.0 | 49.9 | 52.4 | 16.1 | 4.8 | 3.0 | 1.4 | 2.1 | 4.7 | 10.6 | 11.9 | 30.3 |
| <strong>KED corregido</strong> | <strong>63.9</strong> | <strong>70.7</strong> | <strong>77.7</strong> | <strong>25.8</strong> | <strong>11.4</strong> | <strong>7.9</strong> | <strong>7.8</strong> | <strong>8.4</strong> | <strong>12.2</strong> | <strong>22.4</strong> | <strong>21.9</strong> | <strong>44.3</strong> |
| Diferencia (KED − base) | +18.8 | +20.8 | +25.3 | +9.7 | +6.6 | +4.8 | +6.3 | +6.2 | +7.5 | +11.8 | +10.0 | +13.9 |
| Error estándar σ_KED | 17.1 | 26.1 | 20.7 | 10.1 | 3.2 | 4.5 | 5.1 | 5.7 | 5.0 | 8.9 | 8.5 | 11.4 |

![Climatología mensual KED de 12 meses](figures/fig09_climatologia_mensual_ked_12m.png)
*Figura 9.* Climatología mensual corregida mediante KED (promedio `2020–2026`, `mm/mes`).

![Ciclo anual, corrección espacial e incertidumbre mensual](figures/fig10_ciclo_anual_e_incertidumbre.png)
*Figura 10.* (A) Ciclo anual del satélite base zonal vs. KED con banda `±1 σ_KED`. (B) Diferencia espacial `KED − base` en marzo (pico húmedo). (C) Estacionalidad del error estándar medio $\sigma_{\text{KED}}$.

---

## 7. Discusión

### 7.1. Aporte real del operador híbrido bilineal–topográfico
El resultado más transferible de este estudio es que el beneficio al vincular estaciones y satélites en terreno escarpado **no proviene de interpolar horizontalmente, sino de ponderar por similitud de altitud**. La interpolación bilineal pura resuelve el colapso de estaciones pero deja intacto (o empeora) el desajuste vertical `|ΔZ|`; el kernel focal topográfico `3×3` reduce `|ΔZ|` hasta un `56.6%` y produce ganancias netas de KGE de hasta `+0.1052` (CHIRPS).

### 7.2. Desempeño satelital, denominadores pequeños y no independencia
El buen desempeño relativo de **CHIRPS** a escala mensual y de **IMERG (`UTC−5`)** a escala diaria es consistente con la arquitectura de cada sensor y con antecedentes andinos [3], [4]. Sin embargo, deben evitarse dos lecturas ingenuas: (1) los enormes `PBIAS` en Costa (`+332%` a `+751%`) y en `JJA` (`+111%` a `+293%`) obedecen en gran medida a denominadores observados muy pequeños, por lo que allí el `RMSE` y el `MAE` son más informativos que el error relativo; y (2) tanto **PISCOp v3.0** como (parcialmente) **CHIRPS v2.0** incorporan estaciones de la red SENAMHI, por lo que sus ventajas absolutas frente a IMERG y PERSIANN-CDR no son estrictamente independientes.

### 7.3. Lectura honesta de la ablación KED
A diferencia de evaluaciones que reportan únicamente el mejor puntaje global, separar el **KED satelital puro** (`LOSO KGE = 0.8071`, `LOBO = 0.6854`) del **KED completo** (`LOSO KGE = 0.8872`, `LOBO = 0.7926`) permite atribuir correctamente las ganancias:
* La fusión satelital + DEM + kriging de residuales **sí mejora por sí sola** al mejor satélite nativo (`+0.0924` de KGE y eliminación del gradiente altitudinal del sesgo, `p = 0.463`).
* El salto adicional de `+0.0801` de KGE (`30.95` → `23.03 mm/mes`) proviene de incluir PISCOp v3.0 como deriva auxiliar, lo cual es válido para un producto operativo regional en zonas con red nacional, pero **no** demuestra superioridad sobre PISCOp en sitios completamente sin estaciones.
* Además, el hecho de que el KED **no mejore** en Yunga ni en Puna seca bajo la regla de `5%` muestra que los residuales convectivos andinos no deben extrapolarse sin cautela hacia pisos secos o con muy pocas estaciones.

### 7.4. Incertidumbre espacial y limitaciones que condicionan la interpretación
La concentración del `61.3%` de las estaciones en Quechua/Suni y la presencia del `100%` de la Puna en sombra instrumental constituyen la principal limitación estructural para la estimación regional. A esto se suman: (i) el tamaño reducido de la muestra en Costa, Yunga y Puna (`4` estaciones por piso); (ii) la duración de `7` años (`2020–2026`), influenciada por eventos extremos recientes; (iii) el uso de parámetros fijos en el operador híbrido (`α = 0.72`, `L_z = 165 m`) y en los semivariogramas esféricos; y (iv) el desfase horario potencial entre el día calendario UTC de CHIRPS/PERSIANN-CDR y el día pluviométrico local `07:00–07:00 HL`.

---

## 8. Conclusiones y recomendaciones aplicadas

### Conclusiones (alineadas con los objetivos específicos)
1. **OE1:** El vecino más cercano es inadecuado en relieve andino (colapsa hasta `12` de `31` estaciones a `0.25°` y genera `|ΔZ|` de hasta `905.8 m`). El operador híbrido bilineal–topográfico `3×3` individualiza las `31` estaciones, reduce `|ΔZ|` en `38.7%–56.6%` y eleva el KGE mensual de los tres satélites. En escala diaria (`≥ 1.0 mm/d`), **GPM IMERG V07 (`UTC−5`)** ofrece el mejor equilibrio (`CSI = 0.609`, `HSS = 0.689`), mientras que la detección de lluvia intensa (`≥ 10 mm/d`) sigue siendo limitada en todos los satélites (`POD ≤ 0.134` regional).
2. **OE2:** El desempeño cambia fuertemente con la altitud, la distancia al mar, la estación del año y la escala temporal. **CHIRPS v2.0** lidera de escala pentadal a mensual (`KGE = 0.7145–0.7205`), especialmente en Quechua/Suni y Puna; **IMERG** destaca en Yunga y en escala diaria en las siete cuencas; **PERSIANN-CDR** se degrada cerca del mar (`< 55 km`: `KGE = 0.333`). Todos los satélites sobreestiman en Costa/JJA y subestiman en altura (`−23.6%` a `−54.1%`).
3. **OE3:** El modelo **KED** elimina el gradiente altitudinal del sesgo (`p = 0.463` satelital puro; `p = 0.910` completo). El **KED satelital puro** supera al mejor satélite nativo (`LOSO KGE = 0.8071` vs. `0.7147`; `LOBO = 0.6854`), y el **KED completo** con PISCOp alcanza `LOSO KGE = 0.8872` (`RMSE = 23.03 mm/mes`, `LOBO = 0.7926`). Bajo el criterio de reducción de RMSE ≥ 5%, se recomienda KED en `5/8` combinaciones piso–temporada y satélite crudo en Yunga húmeda (`IMERG`), Yunga seca y Puna seca (`CHIRPS`). Los resultados son estables frente al umbral de completitud (`ΔKGE < 0.003`).
4. **OE4:** La red está sesgada hacia Quechua/Suni (`61.3%` de las estaciones en `21.6%` del área). El `100%` de la Puna (`> 4,000 m`) y el `66%` de la Costa árida quedan en sombra instrumental. La incertidumbre $\sigma_{\text{KED}}$ presenta estacionalidad marcada (máximo en febrero: `26.1 mm/mes`; mínimo en mayo: `3.2 mm/mes`) y constituye una guía objetiva para interpretar las estimaciones y planificar nueva instrumentación.

### Recomendaciones aplicadas
* **Uso operativo diferenciado:** emplear **KED** para estimaciones y balances mensuales en Costa, Quechua/Suni y Puna húmeda; conservar **IMERG/CHIRPS crudos** en Yunga y Puna seca; y utilizar **IMERG (`UTC−5`)** para vigilancia diaria de ocurrencia de lluvia.
* **Reportar siempre incertidumbre:** acompañar los mapas mensuales con la banda `± σ_KED` y la máscara de sombra instrumental en estudios de consultoría, modelamiento hidrológico o asignación hídrica.
* **Ampliación de red y trabajo futuro:** priorizar estaciones automáticas en cabeceras `> 4,100 m` y quebradas de la Yunga; evaluar sensibilidad de `α` y `L_z`, incorporar intervalos conformales o covariables de nubosidad costera y extender la corrección estadística a escala diaria.

---

## 9. Bibliografía

[1] M. Portuguez-Maurtua, J. L. Arumi, O. Lagos, A. Stehr, and N. Montalvo Arquiñigo, “Filling gaps in daily precipitation series using regression and machine learning in inter-Andean watersheds,” *Water*, vol. 14, no. 11, p. 1799, 2022. doi:10.3390/w14111799.  
[2] C. Aybar, C. Fernández, A. Huerta, W. Lavado, F. Vega, and O. Felipe-Obando, “Construction of a high-resolution gridded rainfall dataset for Peru from 1981 to the present day,” *Hydrological Sciences Journal*, vol. 65, no. 5, pp. 770–785, 2020. doi:10.1080/02626667.2019.1649411.  
[3] H. Llauca, W. Lavado-Casimiro, K. León, J. Jimenez, K. Traverso, and P. Rau, “Assessing near real-time satellite precipitation products for flood simulations at sub-daily scales in a sparsely gauged watershed in Peruvian Andes,” *Remote Sensing*, vol. 13, no. 4, p. 826, 2021. doi:10.3390/rs13040826.  
[4] L. Arias Baltazar, M. R. Viola, and C. R. de Mello, “Hydrological modeling in a region with sparsely observed data in the eastern Central Andes of Peru, Amazon,” *Journal of South American Earth Sciences*, 2023.  
[5] C. A. Fernandez-Palomino et al., “A novel high-resolution gridded precipitation dataset for Peruvian and Ecuadorian watersheds: Development and hydrological evaluation,” *Journal of Hydrometeorology*, vol. 23, no. 3, pp. 309–336, 2022. doi:10.1175/JHM-D-20-0285.1.  
[6] J. P. Terán, J. Vila, J. García-Quijano, and A. Gobin, “Evaluation of NDVI-based downscaled precipitation datasets in the Peruvian Andes,” *EGUsphere* [preprint], 2026. doi:10.5194/egusphere-2026-604.  
[7] C. Funk et al., “The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes,” *Scientific Data*, vol. 2, p. 150066, 2015. doi:10.1038/sdata.2015.66.  
[8] G. J. Huffman et al., *Integrated Multi-satellitE Retrievals for GPM (IMERG) Algorithm Theoretical Basis Document, Version 07*. NASA Goddard Space Flight Center, 2023.  
[9] H. Ashouri et al., “PERSIANN-CDR: Daily precipitation climate data record from multisatellite observations for hydrological and climate studies,” *Bulletin of the American Meteorological Society*, vol. 96, no. 1, pp. 69–83, 2015. doi:10.1175/BAMS-D-13-00068.1.  
[10] L. Zhang et al., “Merging multiple satellite-based precipitation products and gauge observations using a novel double machine learning approach,” *Journal of Hydrology*, vol. 594, p. 125969, 2021. doi:10.1016/j.jhydrol.2021.125969.  
[11] H. V. Gupta, H. Kling, K. K. Yilmaz, and G. F. Martinez, “Decomposition of the mean squared error and NSE performance criteria: Implications for improving hydrological modelling,” *Journal of Hydrology*, vol. 377, no. 1–2, pp. 80–91, 2009. doi:10.1016/j.jhydrol.2009.08.003.  
[12] H. Kling, M. Fuchs, and M. Paulin, “Runoff conditions in the upper Danube basin under an ensemble of climate change scenarios,” *Journal of Hydrology*, vol. 424–425, pp. 264–277, 2012.  
[13] H. Meyer and E. Pebesma, “Predicting into unknown space? Estimating the area of applicability of spatial prediction models,” *Methods in Ecology and Evolution*, vol. 12, no. 9, pp. 1620–1633, 2021. doi:10.1111/2041-210X.13650.  
[14] E. H. Isaaks and R. M. Srivastava, *An Introduction to Applied Geostatistics*. Oxford University Press, 1989.  
[15] T. Hengl, G. B. M. Heuvelink, and D. G. Rossiter, “About regression-kriging: From equations to case studies,” *Computers & Geosciences*, vol. 33, no. 10, pp. 1301–1315, 2007.  

---

## Anexo A. Reproducibilidad y trazabilidad de salidas

* **Carpeta del proyecto:** `D:/Proyectos/Estimacion_Precipitaciones_Satelitales_Geoestadistica_Lima`
* **Pipeline base:** `src/phase1_ingest_qc_native_extraction.py`, `phase2_dual_evaluation_metrics.py`, `phase3_zonification_decision_matrix.py`, `phase4_spatial_integration_ked_uncertainty.py`.
* **Análisis complementarios y reconciliación:** `src/extra_analyses_consultoria.py` → genera `extra_metricas_diarias_reconciliadas.csv`, `extra_escalas_temporales.csv`, `extra_metricas_distancia_mar.csv`, `extra_metricas_estaciones_anio.csv`, `extra_ked_ablacion_loso_lobo.csv`, `extra_ked_lobo_por_cuenca.csv`, `extra_pendiente_sesgo_altitud.csv`, `extra_recomendacion_piso_temporada.csv`, `extra_sensibilidad_completitud.csv`, `extra_climatologia_mensual_grilla.csv` y `extra_cobertura_estaciones_piso.csv`.
* **Generación de figuras y compilación del informe:** `src/generate_new_report_figures.py` y `src/build_final_report.py`.
* **Ráster integrado NetCDF:** `outputs/rasters/ana_lima_ked_corrected_and_uncertainty_2020_2026.nc` (`12 × 330 × 270`, precipitación KED, base satelital, varianza y error estándar $\sigma_{\text{KED}}$, distancia a estaciones y sombra instrumental).
