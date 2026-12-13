# Informe PEP 1 en LaTeX (plantilla de tesis USACH)

## Compilar

- **Overleaf:** sube la carpeta completa (o un zip de ella). El compilador por defecto (pdfLaTeX con biber) funciona tal cual.
- **Local:** `latexmk -pdf main.tex`. Necesita TeX Live con `biblatex-apa`, `biber`, `siunitx`, `algorithm2e` y `stmaryrd`.

La compilación final está en `../informe_pep1.pdf`.

## Archivos

- `main.tex`: documento principal.
- `preliminares/`: cubierta y resumen. `secciones/`: un archivo por capítulo.
- `tesis-usach.cls`, `tesis-finales.sty`, `tesis-enumeracion.sty`, `images/LogoUsach.png`: plantilla USACH. Cambios a la clase: se usa la variante de pdfLaTeX con Helvetica que indica el README de la plantilla, y se quitó el paquete `units`, incompatible con `siunitx`.

## Figuras (carpeta `figuras/`)

Se generan en `entregas/pep1` y se copian desde `entregas/pep1/figuras/`.

| Archivo | Cómo se genera |
| --- | --- |
| `serie_ndsi.png` | `python src/figura_serie_ndsi.py` |
| `mapa_cambio_embedding_lamina.png` | `python src/mapa.py --lamina` |
| `mapa_validacion_lamina.png` | `python src/mapa_validacion.py --lamina` |
| `ubicacion.png` | Mapa hecho en QGIS (`proyectoQGIS.qgz`) |

## Extensión

La guía pide entre 10 y 15 páginas sin contar carátula, índice, bibliografía ni anexos. El informe tiene 14: el resumen y 13 de cuerpo. Los capítulos van seguidos, sin empezar en página nueva como en la plantilla.
