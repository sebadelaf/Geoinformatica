"""Mapa de validación: glaciaretes del Maipo alto frente a Ugalde et al. (2026).

Clasifica cada glaciarete según el estudio publicado y la señal NDSI
(área mínima 2022-2024 con NDSI >= 0,4 igual a cero):
  - desaparecido según Ugalde et al. (2026)              -> verdadero positivo del NDSI
  - falso positivo del NDSI con señal en 2020             -> candidato a revisar (44)
  - falso positivo del NDSI ya sin señal en 2020          -> desaparecido antes, hielo sucio o muy chico (97)
  - con señal en los tres veranos 2022-2024               -> verdadero negativo

Área mínima cero significa cero en AL MENOS un verano de la ventana, no en los tres:
ver python src/revisar.py candidatos.

Cumple la norma del curso: título, leyenda, escala, norte, fuente y CRS (EPSG:32719).

Uso:
    python src/mapa_validacion.py
    python src/mapa_validacion.py --lamina    # letra grande, para proyectar
Requiere (salidas de src/validar_ugalde.py):
    resultados/validacion_ugalde.csv, resultados/validacion_falsos_positivos_ndsi.csv
Salida:
    figuras/mapa_validacion.png  (con --lamina: mapa_validacion_lamina.png)
"""
import argparse

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

import config as C
from mapa import marco

CLASES = [
    # (etiqueta, color, marcador, tamaño)
    ("Con señal en los tres\nveranos 2022-2024", "#9ecae1", "o", 12),
    ("Falso positivo del NDSI:\nya sin señal en 2020", "#bdbdbd", "o", 14),
    ("Falso positivo del NDSI:\ncon señal en 2020 y cero\nen algún verano 2022-2024\n(candidato a revisar)", "#fd8d3c", "o", 24),
    ("Desaparecido según\nUgalde et al. (2026)", "#d7301f", "^", 42),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lamina", action="store_true", help="letra grande para proyectar")
    f = 1.6 if ap.parse_args().lamina else 1.0

    glac = gpd.read_file(C.INVENTARIO, layer=C.CAPA)[[C.ID_COL, "geometry"]]
    ug = pd.read_csv(C.RESULTADOS / "validacion_ugalde.csv", dtype={C.ID_COL: str})
    fp = pd.read_csv(C.RESULTADOS / "validacion_falsos_positivos_ndsi.csv", dtype={C.ID_COL: str})

    candidatos = set(fp.loc[fp["area_min_inicial_m2"].fillna(0) > 0, C.ID_COL])
    otros_fp = set(fp[C.ID_COL]) - candidatos
    desaparecidos = set(ug[C.ID_COL])

    def clase(i):
        if i in desaparecidos:
            return 3
        if i in candidatos:
            return 2
        if i in otros_fp:
            return 1
        return 0

    p = glac.copy()
    p["geometry"] = glac.geometry.representative_point()
    p["clase"] = p[C.ID_COL].map(clase)

    fig, ax = plt.subplots(figsize=(6.6 if f == 1 else 8.8, 7))
    fig.subplots_adjust(left=0.02, right=0.72, top=0.9, bottom=0.15 if f == 1 else 0.2)
    for k, (etiqueta, color, marcador, tam) in enumerate(CLASES):
        sub = p[p.clase == k]
        sub.plot(ax=ax, color=color, marker=marcador, markersize=tam * f, edgecolor="black",
                 linewidth=0.3, label=f"{etiqueta}\nn = {len(sub)}", zorder=2 + k)
    fig.legend(loc="center left", bbox_to_anchor=(0.6 if f == 1 else 0.53, 0.53),
               fontsize=9 * f, frameon=False, labelspacing=1.4 if f == 1 else 0.8)
    marco(ax, fig, f"Glaciaretes del Maipo alto (subcuenca {C.COD_SCUEN}):\n"
          "señal NDSI frente a Ugalde et al. (2026)",
          "IPG2022 (DGA); Sentinel-2 L2A (Copernicus); Ugalde et al. (2026). Script: src/mapa_validacion.py.", f)
    C.FIGURAS.mkdir(exist_ok=True)
    salida = "mapa_validacion" + ("_lamina" if f != 1 else "") + ".png"
    fig.savefig(C.FIGURAS / salida, dpi=200, bbox_inches="tight")
    print("Clases:", p.clase.map(lambda k: CLASES[k][0].replace("\n", " ")).value_counts().to_dict())
    print(f"Guardado: figuras/{salida}")


if __name__ == "__main__":
    main()
