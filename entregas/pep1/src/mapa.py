"""Mapa de resultados: glaciaretes del Maipo alto coloreados por cambio de embedding.

Cumple la norma del curso: título, leyenda, escala, norte, fuente y CRS (EPSG:32719).

Uso:
    python src/mapa.py
    python src/mapa.py --lamina    # letra grande, para proyectar
Salida:
    figuras/mapa_cambio_embedding.png  (con --lamina: mapa_cambio_embedding_lamina.png)
"""
import argparse

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

import config as C


def barra_escala(ax, largo_m=5000, f=1.0):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x, y = x0 + 0.06 * (x1 - x0), y0 + 0.02 * (y1 - y0)
    ax.plot([x, x + largo_m], [y, y], color="black", lw=3, zorder=10)
    ax.text(x, y + 0.01 * (y1 - y0), f"{largo_m / 1000:.0f} km", ha="left", fontsize=9 * f, zorder=10)


def norte(ax, f=1.0):
    ax.annotate("N", xy=(0.94, 0.95), xytext=(0.94, 0.86), xycoords="axes fraction",
                ha="center", fontsize=11 * f, fontweight="bold",
                arrowprops=dict(facecolor="black", width=3, headwidth=9))


def marco(ax, fig, titulo, fuente, f=1.0):
    """Elementos comunes de los mapas: título, ejes, escala, norte, fuente y CRS.

    La leyenda va fuera del mapa (a la derecha) para no tapar glaciaretes ni la escala.
    f multiplica el tamaño de la letra (láminas).
    """
    y0, y1 = ax.get_ylim()
    ax.set_ylim(y0 - 0.04 * (y1 - y0), y1)   # franja libre abajo para la barra de escala
    fig.suptitle(titulo, fontsize=12 * f, y=0.99)
    ax.set_xlabel("Este (m)", fontsize=9 * f)
    ax.set_ylabel("Norte (m)", fontsize=9 * f)
    ax.ticklabel_format(style="plain", useOffset=False)
    ax.locator_params(axis="x", nbins=3 if f == 1 else 2)
    ax.tick_params(labelsize=8 * f)
    barra_escala(ax, 10000, f)
    norte(ax, f)
    fig.text(0.02, 0.01, f"Fuente: {fuente}\nCRS: {C.CRS_MEDIDA} (WGS84 / UTM 19S).", fontsize=8 * min(f, 1.3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anio-a", type=int, default=C.PAR_PRINCIPAL[0])
    ap.add_argument("--anio-b", type=int, default=C.PAR_PRINCIPAL[1])
    ap.add_argument("--lamina", action="store_true", help="letra grande para proyectar")
    a = ap.parse_args()
    f = 1.6 if a.lamina else 1.0
    col = f"cambio_emb_{a.anio_a}_{a.anio_b}"

    glac = gpd.read_file(C.INVENTARIO, layer=C.CAPA)
    t = pd.read_csv(C.RESULTADOS / "por_glaciar.csv", dtype={C.ID_COL: str})
    g = glac[[C.ID_COL, "geometry"]].merge(t[[C.ID_COL, col, "no_concluyente"]], on=C.ID_COL)
    # Los glaciaretes son chicos: se dibujan como puntos de tamaño fijo para que se vean
    p = g.copy()
    p["geometry"] = g.geometry.representative_point()

    fig, ax = plt.subplots(figsize=(6.6 if f == 1 else 8.4, 7))
    fig.subplots_adjust(left=0.02, right=0.72, top=0.9, bottom=0.15 if f == 1 else 0.2)
    p[~p.no_concluyente].plot(ax=ax, column=col, cmap="viridis", markersize=14, legend=True,
                              legend_kwds={"label": "Cambio (1 - coseno)" if a.lamina else
                                           f"Cambio de embedding {a.anio_a}-{a.anio_b} (1 - coseno)",
                                           "shrink": 0.6, "pad": 0.04})
    fig.axes[-1].tick_params(labelsize=10 * f)
    fig.axes[-1].yaxis.label.set_size(10 * f)
    p[p.no_concluyente].plot(ax=ax, color="dimgrey", markersize=14, marker="x", linewidth=0.9,
                             label=f"No concluyente (< {C.MIN_PIX_20M} píxeles de 20 m)")
    fig.legend(loc="lower right", bbox_to_anchor=(0.99, 0.075), fontsize=8 * min(f, 1.5), frameon=False)
    marco(ax, fig, f"Glaciaretes del Maipo alto (subcuenca {C.COD_SCUEN}):\n"
          f"cambio de embedding AlphaEarth {a.anio_a}-{a.anio_b}",
          "IPG2022 (DGA); Satellite Embedding V1 (Google). Script: src/mapa.py.", f)
    C.FIGURAS.mkdir(exist_ok=True)
    salida = "mapa_cambio_embedding" + ("_lamina" if a.lamina else "") + ".png"
    fig.savefig(C.FIGURAS / salida, dpi=200, bbox_inches="tight")
    print(f"Guardado: figuras/{salida}")


if __name__ == "__main__":
    main()
