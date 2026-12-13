"""Revisiones rápidas de los resultados, para no escribir comandos largos en la terminal.

Uso:
    python src/revisar.py ndsi         # resumen del NDSI por año
    python src/revisar.py perdida      # 5 glaciares con mayor pérdida de nieve/hielo (par principal)
    python src/revisar.py embeddings   # resumen del cambio de embedding por par de años
    python src/revisar.py umbral       # glaciares cuyo cambio supera el p95 del ruido de fondo
    python src/revisar.py correlacion  # ¿el embedding cambia más donde el NDSI pierde más? (Spearman)
    python src/revisar.py candidatos   # ¿en qué veranos dan cero los falsos positivos del NDSI?
    python src/revisar.py pares        # embedding de los 17 desaparecidos (Ugalde) en cada par de años
    python src/revisar.py caja         # selección por caja en vez de por código (requiere IPG2022.shp)
    python src/revisar.py ee           # prueba la conexión a Earth Engine
"""
import os
import sys
from math import comb

import pandas as pd

import config as C


def ndsi():
    d = pd.read_csv(C.RESULTADOS / "ndsi_por_glaciar.csv", dtype={C.ID_COL: str})
    print(f"Filas: {len(d)} (esperado: 322 x número de años)\n")
    r = d.groupby("anio").agg(
        frac_nieve_mediana=("frac_nieve", "median"),
        area_nieve_km2_total=("area_nieve_m2", lambda s: s.sum() / 1e6),
        pix_validos_mediana=("n_pix_validos", "median"),
        no_concluyentes=("no_concluyente", "sum"),
        fechas=("n_fechas", "first"),
    )
    print(r.round(3).to_string())


def perdida():
    a, b = C.PAR_PRINCIPAL
    d = pd.read_csv(C.RESULTADOS / "ndsi_por_glaciar.csv", dtype={C.ID_COL: str})
    d = d[~d.no_concluyente]
    w = d.pivot(index=C.ID_COL, columns="anio", values="area_nieve_m2")
    if a not in w or b not in w:
        sys.exit(f"Faltan los años {a} y {b} en ndsi_por_glaciar.csv")
    top = (w[a] - w[b]).sort_values(ascending=False).head(5).rename(f"perdida_m2_{a}_{b}")
    print(pd.concat([w.loc[top.index, [a, b]], top], axis=1).to_string())


def embeddings():
    d = pd.read_csv(C.RESULTADOS / "embedding_por_glaciar.csv", dtype={C.ID_COL: str})
    print(f"Filas: {len(d)}\n")
    r = d.groupby(["anio_a", "anio_b"]).agg(
        cambio_mediana=("cambio", "median"), cambio_max=("cambio", "max"),
        sin_dato=("cambio", lambda s: int(s.isna().sum())), no_concluyentes=("no_concluyente", "sum"))
    print(r.round(4).to_string())
    f = C.RESULTADOS / "embedding_fondo.csv"
    if f.exists():
        print("\nRuido de fondo (terreno sin glaciar):")
        print(pd.read_csv(f).round(4).to_string(index=False))


def umbral():
    d = pd.read_csv(C.RESULTADOS / "embedding_por_glaciar.csv", dtype={C.ID_COL: str})
    f = pd.read_csv(C.RESULTADOS / "embedding_fondo.csv")[["anio_a", "anio_b", "cambio_p95"]]
    d = d[~d.no_concluyente].merge(f, on=["anio_a", "anio_b"])
    d["supera_p95"] = d["cambio"] > d["cambio_p95"]
    r = d.groupby(["anio_a", "anio_b"]).agg(
        glaciares=("supera_p95", "size"), supera_p95=("supera_p95", "sum"),
        umbral_p95=("cambio_p95", "first"), cambio_mediana=("cambio", "median"))
    r["pct_supera"] = 100 * r["supera_p95"] / r["glaciares"]
    print("Glaciares concluyentes cuyo cambio de embedding supera el p95 del terreno sin glaciar:\n")
    print(r.round(4).to_string())


def correlacion():
    a, b = C.PAR_PRINCIPAL
    t = pd.read_csv(C.RESULTADOS / "por_glaciar.csv", dtype={C.ID_COL: str})
    t = t[~t.no_concluyente].copy()
    emb = f"cambio_emb_{a}_{b}"
    ini = f"area_nieve_m2_{a}"
    t["perdida_abs_m2"] = t[ini] - t[f"area_nieve_m2_{b}"]
    t["perdida_rel"] = t["perdida_abs_m2"] / t[ini].where(t[ini] > 0)
    print(f"Glaciares concluyentes: {len(t)}. Par {a}-{b}. Correlación de Spearman (Pearson sobre rangos) con {emb}:\n")
    for col in ["perdida_abs_m2", "perdida_rel", "perdida_min_m2", "area_km2"]:
        if col in t:
            sub = t[[col, emb]].dropna()
            print(f"  {col:16s} rho = {sub[col].rank().corr(sub[emb].rank()):+.3f}  (n = {len(sub)})")
    print("\nrho cerca de 0: el embedding no sigue la pérdida que mide el NDSI.")


def candidatos():
    """Los falsos positivos del NDSI tienen cero en AL MENOS un verano de 2022-2024, no en todos."""
    fp = pd.read_csv(C.RESULTADOS / "validacion_falsos_positivos_ndsi.csv", dtype={C.ID_COL: str})
    con_senal = fp["area_min_inicial_m2"].fillna(0) > 0
    for nombre, d in (("Con señal en 2018-2020 (candidatos)", fp[con_senal]), ("Sin señal en 2020", fp[~con_senal])):
        a = {y: d[f"area_nieve_m2_{y}"].fillna(0) for y in C.ANIOS_NDSI}
        print(f"{nombre}: {len(d)}")
        print("  área total con NDSI >= 0,4 (km²):", {y: round(float(s.sum()) / 1e6, 2) for y, s in a.items()})
        print("  glaciaretes con señal (> 0):     ", {y: int((s > 0).sum()) for y, s in a.items()})
        print(f"  cero en 2022 y también en 2023:   {int(((a[2022] == 0) & (a[2023] == 0)).sum())}")
        print(f"  cero en 2022, 2023 y 2024:        {int(((a[2022] == 0) & (a[2023] == 0) & (a[2024] == 0)).sum())}\n")
    a, b = C.PAR_PRINCIPAL
    t = pd.read_csv(C.RESULTADOS / "por_glaciar.csv", dtype={C.ID_COL: str})
    dif = t[f"area_nieve_m2_{b}"] - t[f"area_nieve_m2_{a}"]
    print(f"Los {len(t)} glaciaretes entre {a} y {b}: {int((dif < 0).sum())} bajan, {int((dif == 0).sum())} "
          f"quedan igual y {int((dif > 0).sum())} suben.")


def _fisher_mayor(a, b, c, d):
    """p de una cola (Fisher exacto) de que el primer grupo supere el umbral más que el segundo."""
    n, fila, col = a + b + c + d, a + b, a + c
    return sum(comb(col, i) * comb(n - col, fila - i) for i in range(a, min(fila, col) + 1)) / comb(n, fila)


def pares():
    """Cuántos superan el p95 del fondo en cada par: desaparecidos, el resto y el resto de tamaño similar."""
    d = pd.read_csv(C.RESULTADOS / "embedding_por_glaciar.csv", dtype={C.ID_COL: str})
    f = pd.read_csv(C.RESULTADOS / "embedding_fondo.csv")[["anio_a", "anio_b", "cambio_p95"]]
    t = pd.read_csv(C.RESULTADOS / "por_glaciar.csv", dtype={C.ID_COL: str})[[C.ID_COL, "area_km2"]]
    u = set(pd.read_csv(C.RESULTADOS / "validacion_ugalde.csv", dtype={C.ID_COL: str})[C.ID_COL])
    d = d.merge(f, on=["anio_a", "anio_b"]).merge(t, on=C.ID_COL)
    d["supera"] = d["cambio"] > d["cambio_p95"]
    d["ugalde"] = d[C.ID_COL].isin(u)
    tope = d.loc[d.ugalde, "area_km2"].max()   # "tamaño similar": no más grande que el mayor desaparecido
    filas = []
    for (a, b), x in d.groupby(["anio_a", "anio_b"]):
        des, resto = x[x.ugalde], x[~x.ugalde]
        chicos = resto[resto.area_km2 <= tope]
        vp = int(des.supera.sum())
        fila = {"par": f"{a}-{b}", "desaparecidos": f"{vp}/{len(des)}"}
        for nombre, r in (("resto", resto), ("resto_chicos", chicos)):
            fp = int(r.supera.sum())
            fila[nombre] = f"{fp}/{len(r)}"
            fila[f"p_{nombre}"] = round(_fisher_mayor(vp, len(des) - vp, fp, len(r) - fp), 4)
        filas.append(fila)
    print(f"Glaciaretes sobre el p95 del fondo. resto_chicos: no desaparecidos de hasta {tope:.4f} km².")
    print("p: Fisher exacto de una cola, sin corregir por las 13 comparaciones.\n")
    print(pd.DataFrame(filas).to_string(index=False))


def caja():
    import geopandas as gpd
    from shapely.geometry import box

    from inventario import normalizar_cod
    if not C.IPG_CRUDO.exists():
        sys.exit("Falta datos/crudos/IPG2022.shp (ver README, ruta completa).")
    ipg = gpd.read_file(C.IPG_CRUDO)
    g = ipg[ipg["CLASIFICA"].astype(str).str.strip().str.upper() == C.CLASE].to_crs(4326)
    marco = box(*C.CAJA)
    print(f"{C.CLASE} con COD_SCUEN = {C.COD_SCUEN}: {int((normalizar_cod(g['COD_SCUEN']) == C.COD_SCUEN).sum())}")
    print(f"{C.CLASE} que intersectan la caja {C.CAJA}: {int(g.intersects(marco).sum())}")
    print(f"{C.CLASE} completos dentro de la caja: {int(g.within(marco).sum())}")


def probar_ee():
    import ee
    proyecto = os.environ.get("EE_PROJECT")
    if not proyecto:
        sys.exit("Falta EE_PROJECT. En PowerShell:  $env:EE_PROJECT=\"tu-proyecto\"")
    ee.Initialize(project=proyecto)
    n = ee.ImageCollection(C.EMB_COLECCION).filterDate("2023-01-01", "2024-01-01").size().getInfo()
    print(f"Conexión OK con el proyecto {proyecto}. Teselas AlphaEarth 2023 en el mundo: {n}")


if __name__ == "__main__":
    ops = {"ndsi": ndsi, "perdida": perdida, "embeddings": embeddings, "umbral": umbral, "correlacion": correlacion,
           "candidatos": candidatos, "pares": pares, "caja": caja, "ee": probar_ee}
    if len(sys.argv) != 2 or sys.argv[1] not in ops:
        sys.exit(__doc__)
    ops[sys.argv[1]]()
