# Procedencia de la plantilla vendorizada

reach-ok: copia de la plantilla del máster vendorizada en presentacion/ según la skill presentacion-master-upv

- **Origen:** carpeta del lenguaje visual del autor, `Universidad de Valencia/Lenguaje Visual/Presentaciones/` (iCloud, sin repositorio en esta copia).
- **Fecha de la copia:** 14 de diciembre de 2026. `plantilla.html` de origen con fecha del 9 de noviembre de 2026.
- **Huellas MD5 del origen:** `plantilla.html` 26c802f11bd267d2c03385f891c2be0c · `capturas.py` b22dc4f53279964d579422fc73747322 · `exportar_pdf.py` f5531a5d11d737decf2bc881281b1b95 · `generar_autonomo.py` 3ed8212e7534b9010ef70612bacd7ac4.
- **Licencia:** obra propia del autor (Eden Rochman Sharabi). Tipografías Jost y Dosis con SIL Open Font License (`assets/fonts/OFL-*.txt`). Marca UPV según la *Guía de comunicación UPV*.

## Qué se copió

`plantilla.html` (como `index.html`), `capturas.py`, `exportar_pdf.py`, `generar_autonomo.py`, `GUIA_ESTILO.md`, `assets/fonts/` (cuatro woff2 y dos licencias) y dos logos de `assets/logos/` (`marca_UPV_principal_color.svg`, `marca_UPV_espacio_reducido.svg`). No se copiaron `assets/svg/`, `figuras/`, `estilo_figuras.py`, `figura_ejemplo.py`, `sincronizar_svg.py`, `temas/china/`, `temas/espana/`, las capturas ni los ejemplos.

## Qué se cambió

- `index.html`: reescrito con las 8 diapositivas de CS-BRISA sobre la estructura de la plantilla (CSS base, cabecera, pie viene/lleva, notas, guion, navegación). Quitados el índice-mapa, el panel de pendientes, el dron cuadricóptero y los motivos chinos; `VALORES` sale de `datos/datos.js` en lugar de escribirse en el HTML; fondos con el tema `temas/aire/`; vídeos, transición y animación del NSGA-II que se reproducen solos al entrar (R68) con imagen fija en captura, PDF y guion.
- `generar_autonomo.py`: incrusta también las hojas de estilo `<link rel="stylesheet">` locales; comprueba que no quede ningún `href` local; opción `completa` (PNG de `assets/3d/` en lugar de WebP y vídeos de `final/completa/medios/`); `salida=` admite subcarpetas.
- `capturas.py`: opción `salida=CARPETA` para dejar las capturas fuera del proyecto.
- `exportar_pdf.py` y `GUIA_ESTILO.md`: sin cambios.

## Añadido para esta presentación

- `temas/aire/`: tema nuevo (ver su `LEEME.md`).
- `datos/preparar_datos.py` y `datos/claves.json`: escriben `datos/datos.js` desde `cs/tablas/valores.tex`, `cs/datos/resultado_optimizacion.csv`, `cs/datos/animacion_nsga2.csv`, `cs/figuras/vn.tex`, los recuadros de requisito de `cs/texto/05*.tex` y `06_apendices.tex`, `assets/3d/planta_BRISA.svg` y `temas/aire/motivos.json`.
- `presentacion/blender/` y `presentacion/assets/3d/`: sin archivos nuevos; se volvieron a generar el héroe, la silueta, el giro y las copias WebP con `python3 producir.py verificar heroe silueta giro webp` porque el modelo de Fusion v2 había cambiado (brazo de cola y longitud recalibrados). La aproximación y las transiciones no se regeneraron.

## Cómo se regenera y se exporta

Desde `presentacion/` (Python del sistema para los datos y el HTML autónomo; el entorno de Playwright de la plantilla, `~/.venvs/sora-pdf`, para capturas y PDF):

```
python3 datos/preparar_datos.py
~/.venvs/sora-pdf/bin/python capturas.py index.html salida=/ruta/temporal/capturas
python3 generar_autonomo.py index.html salida=final/CS_BRISA_presentacion.html
python3 generar_autonomo.py index.html completa png salida=final/completa/CS_BRISA_presentacion_completa.html
~/.venvs/sora-pdf/bin/python exportar_pdf.py final/CS_BRISA_presentacion.html nombre=CS_BRISA_presentacion
~/.venvs/sora-pdf/bin/python exportar_pdf.py final/completa/CS_BRISA_presentacion_completa.html nombre=CS_BRISA_presentacion_completa
mv final/CS_BRISA_presentacion_guion.pdf final/completa/
```

Vídeos de la versión completa (en `final/completa/medios/`, desde las secuencias PNG de Blender, 24 fotogramas por segundo):

```
ffmpeg -y -framerate 24 -i assets/3d/giro/frame_%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 18 -an final/completa/medios/giro.webm
ffmpeg -y -framerate 24 -i assets/3d/giro/frame_%04d.png -filter_complex "color=c=0xF4F4F3:s=1280x800:r=24[f];[f][0:v]overlay=shortest=1,format=yuv420p" -c:v libx264 -crf 14 -movflags +faststart -an final/completa/medios/giro.mp4
ffmpeg -y -framerate 24 -i assets/3d/aproximacion/frame_%04d.png -filter_complex "color=c=0xF4F4F3:s=1920x1080:r=24[f];[f][0:v]overlay=shortest=1,format=yuv420p" -c:v libx264 -crf 16 -movflags +faststart -an final/completa/medios/aproximacion.mp4
ffmpeg -y -framerate 24 -i assets/3d/transiciones/corrientes/frame_%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 20 -an final/completa/medios/transicion_corrientes.webm
```

La versión ligera (`final/`) usa los MP4, WebM y WebP de `assets/3d/` (1280 px); la completa (`final/completa/`, fuera del control de versiones) usa los PNG originales y los vídeos anteriores.
