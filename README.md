# Geoinformática: glaciaretes del Maipo alto (PEP 1)

## Proyecto

- **Código del catálogo:** C1
- **Título:** Detección temprana de la desaparición de glaciaretes en los Andes centrales
- **Ruta:** científica
- **Integrantes:** Sebastián Delafuente, Diego Fernández, Josepha Gaete, Milovan Valenzuela y Álvaro Zamorano
- **Pregunta:** ¿Detectan los embeddings satelitales anuales AlphaEarth la desaparición de glaciaretes del Maipo alto antes que el índice de nieve NDSI de Sentinel-2? Google publicó en 2025 embeddings anuales de 10 m para todo el planeta (AlphaEarth), y Ugalde et al. (2025, 2026) identificaron los glaciaretes de los Andes de Chile que desaparecieron entre 2018 y 2023, así que hay una referencia independiente contra la cual comparar.
- **Respuesta preliminar (PEP 1):** no de forma confiable. Ninguno de los 306 glaciaretes medibles supera el ruido de fondo del embedding entre 2020 y 2023, pero en 2020 los 17 desaparecidos de la subcuenca ya no tenían señal NDSI. Antes de eso, el embedding marca como máximo a 6 de los 17 (2017–2018). El NDSI encuentra a los 17, con 141 falsas alarmas.
- **Qué hará el agente (PEP 2):** revisará uno a uno los glaciaretes que el NDSI marca como posible pérdida, empezando por 44 candidatos que tenían señal en 2020 y dan cero en algún verano de 2022–2024, y redactará una ficha por glaciarete con cifras, trazas de herramientas y advertencias. Diseño en [`entregas/pep1/AGENTE.md`](entregas/pep1/AGENTE.md).
- **Riesgo principal:** los glaciaretes más pequeños ocupan pocos píxeles. Bajo 10 píxeles de 20 m se marcan como «no concluyentes», sin clasificarlos como desaparecidos.

## Entregables de la PEP 1

| Entregable | Archivo |
| --- | --- |
| Informe | [`entregas/pep1/informe_pep1.pdf`](entregas/pep1/informe_pep1.pdf) (fuente LaTeX en `entregas/pep1/informe_latex/`) |
| Láminas | [`entregas/pep1/laminas_pep1.pdf`](entregas/pep1/laminas_pep1.pdf) |
| Código | [`entregas/pep1/src/`](entregas/pep1/src/), pruebas en [`entregas/pep1/tests/`](entregas/pep1/tests/) |
| Procedencia de los datos | [`entregas/pep1/PROCEDENCIA_DATOS.md`](entregas/pep1/PROCEDENCIA_DATOS.md) |
| Diseño del agente | [`entregas/pep1/AGENTE.md`](entregas/pep1/AGENTE.md) |
| Set de control | [`entregas/pep1/control/preguntas_control.csv`](entregas/pep1/control/preguntas_control.csv) |
| Proyecto QGIS del mapa de ubicación | `proyectoQGIS.qgz` |

## Área de estudio y CRS

**Cuenca:** Maipo alto, subcuenca BNA `0570` (campo `COD_SCUEN` del IPG2022), Región Metropolitana. Tiene 322 glaciaretes con 20,32 km² en total, que son 322 de los 327 glaciaretes de la región.

**Selección por código, no por caja.** La caja envolvente (oeste, sur, este, norte: −70,38; −34,30; −69,77; −33,05) también toma glaciares de cuencas vecinas: 438 glaciaretes en vez de 322.

**CRS de medición:** EPSG:32719 (WGS84 / UTM zona 19S). Las áreas se miden en m² y km²; el Maipo alto (≈ 70,4° O a 69,8° O) cae entero en la zona 19 (72° O a 66° O), y Sentinel-2 se distribuye en esas mismas teselas (19HCC, 19HCD, 19HDC, 19HDD), así que no hay que reproyectar las imágenes. Todas las decisiones espaciales están en `entregas/pep1/src/config.py`.

## Cómo ejecutar

Todos los comandos se corren dentro de `entregas/pep1`:

```bash
cd entregas/pep1
```

### 1. Entorno (≈ 5 min)

Con conda (recomendado; trae GDAL y rasterio ya compilados):

```bash
conda env create -f environment.yml
conda activate glaciaretes
pytest -q                          # 8 pruebas, sin red
```

Alternativa con pip y Python 3.10 o superior: `python -m venv .venv`, activar el entorno (`source .venv/bin/activate`; en Windows `.venv\Scripts\activate`) y `pip install -r requirements.txt`.

### 2. Ruta rápida: regenerar las cifras y figuras del informe sin red (≈ 1 min)

El repositorio trae el inventario filtrado (`datos/glaciaretes_maipo_32719.gpkg`) y las salidas de los pasos pesados en `resultados/`. Con eso, estos comandos regeneran las tablas, cifras y figuras del informe sin cuentas ni descargas:

| Comando | Produce | En el informe |
| --- | --- | --- |
| `python src/tabla.py` | `resultados/por_glaciar.csv`, `resultados/top10_perdida_ndsi.csv` | Tabla 4.3 |
| `python src/revisar.py ndsi` | (pantalla) | Tabla 4.2: área con NDSI ≥ 0,4 por verano |
| `python src/revisar.py umbral` | (pantalla) | 0 de 306 sobre el p95; 50 % y 43 % en los cambios de régimen de nieve |
| `python src/revisar.py correlacion` | (pantalla) | ρ de Spearman = 0,03 |
| `python src/revisar.py candidatos` | (pantalla) | Sección 4.3: en qué veranos dan cero los falsos positivos; 76 glaciaretes que suben entre 2020 y 2023 |
| `python src/revisar.py pares` | (pantalla) | Tabla 4.5: embedding de los 17 desaparecidos por par de años |
| `python src/herramientas.py ndsi_por_glaciar CL105706051@ 2023` | (pantalla) | Sección 6.3: ejemplo de traza |
| `python src/figura_serie_ndsi.py` | `figuras/serie_ndsi.png` | Figura 4.1 |
| `python src/mapa.py --lamina` | `figuras/mapa_cambio_embedding_lamina.png` | Figura 4.2 |
| `python src/mapa_validacion.py --lamina` | `figuras/mapa_validacion_lamina.png` | Figura 4.3 |
| `python src/verificar.py --solo-area` | `resultados/verificacion_area.csv` | Tabla 5.1: área UTM frente a geodésica y DGA |

La tabla de contingencia (Tabla 4.4) sale de `resultados/validacion_ugalde_resumen.csv`; regenerarla requiere el suplementario de Ugalde (ruta completa). El mapa de ubicación (Figura 3.1) se hizo en QGIS (`proyectoQGIS.qgz` en la raíz).

### 3. Ruta completa: desde los datos crudos

#### Datos que no van en el repositorio

1. **IPG2022:** bajar el shapefile desde https://dga.mop.gob.cl/inventario-publico-glaciares/ y dejarlo en `datos/crudos/IPG2022.shp`, junto con sus archivos `.dbf`, `.shx`, `.prj` y `.cpg` (este último, con el texto `UTF-8`, evita que se dañen las tildes).
2. **Ugalde et al. (2026):** bajar el material suplementario (`S0260305526100524sup001.xlsx`) desde la página del artículo, https://doi.org/10.1017/aog.2026.10052 (sección *Supplementary material*), y guardarlo como `datos/crudos/ugalde_2026_sup001.xlsx`.
3. **Earth Engine** (una vez por persona; las credenciales quedan en `~/.config/earthengine`, fuera del repositorio):

   ```bash
   earthengine authenticate
   export EE_PROJECT=<id-de-tu-proyecto-de-google-cloud>     # PowerShell: $env:EE_PROJECT="<id>"
   python src/revisar.py ee                                  # prueba la conexión
   ```

4. **Sentinel-2** se lee en línea desde Microsoft Planetary Computer, sin cuenta.

#### Pasos

| Paso | Comando | Produce | Tiempo aprox. |
| --- | --- | --- | --- |
| Inventario | `python src/inventario.py --ipg datos/crudos/IPG2022.shp --id-col COD_GLA` | `datos/glaciaretes_maipo_32719.gpkg`, `resultados/inventario_resumen.csv` | < 1 min |
| NDSI | `python src/ndsi.py` | `resultados/ndsi_por_glaciar.csv`, `resultados/ndsi_escenas.csv` | 10–40 min (según la red) |
| Embeddings | `python src/embeddings.py --fondo` | `resultados/embedding_por_glaciar.csv`, `resultados/embedding_fondo.csv` | 5–15 min |
| Tabla | `python src/tabla.py` | `resultados/por_glaciar.csv`, `resultados/top10_perdida_ndsi.csv` | < 1 min |
| Validación | `python src/validar_ugalde.py` | `resultados/validacion_ugalde.csv`, `resultados/validacion_ugalde_resumen.csv`, `resultados/validacion_falsos_positivos_ndsi.csv` | < 1 min |
| Figuras | `python src/figura_serie_ndsi.py`, `python src/mapa.py`, `python src/mapa_validacion.py` | `figuras/*.png` | < 1 min |
| Verificación | `python src/verificar.py --glaciar CL105706051@ --anio 2023` | `resultados/verificacion.csv` | 2–5 min |

El informe y las láminas 12 y 13 usan los mapas con letra grande (`--lamina`). Sin esa opción, los scripts generan los mismos mapas con letra normal.

Los 438 glaciaretes de la selección por caja se obtienen con `python src/revisar.py caja`, que necesita el IPG2022 completo.

`tabla.py`, `mapa.py` y `verificar.py` usan por defecto el par de años 2020–2023 de `config.py`. Para una prueba rápida del NDSI: `python src/ndsi.py --anios 2020 2023`.

## Datos

Todos los datos de los resultados son reales; el detalle (fuente, fecha, licencia y CRS) está en [`entregas/pep1/PROCEDENCIA_DATOS.md`](entregas/pep1/PROCEDENCIA_DATOS.md).

- [Inventario Público de Glaciares 2022, DGA](https://dga.mop.gob.cl/inventario-publico-glaciares/).
- [Satellite Embedding V1 / AlphaEarth, Google Earth Engine](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL).
- [Sentinel-2 L2A, Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a).
- [Ugalde et al. (2026), material suplementario](https://doi.org/10.1017/aog.2026.10052): dato de validación.
- [Ugalde et al. (2025)](https://doi.org/10.3389/feart.2025.1565290): estudio citado en la ficha del catálogo.
- Copernicus DEM GLO-30 (Planetary Computer): se usará en la PEP 2 para el contexto topográfico.
- MODIS NDSI: se descartó porque su píxel de 500 m es más grande que el glaciarete típico.
