# CODEMAP

Estructura decidida en `design.json`: capa `calculo` (B1/, B2/, B3/) y capa `presentacion` (presentacion/). Intérprete: `.venv/bin/python` (`requirements.txt`).

## B1/
- `datos_B1.json`: every input of the B1 sizing (value, unit, source). Read by `calculos_B1.py`.
- `calculos_B1.py`: sizing script. Writes `latex/generado/valores_B1.tex` (LaTeX macros `\vName`) and `latex/generado/curva_potencia.csv`.
  - `Params`: named access to the JSON values.
  - `Atmosphere`: hot-day density and sound speed, EAS to TAS.
  - `Aerodynamics`: wing loading from stall, parabolic polar (Raymer CD0, Oswald), ground effect.
  - `Propellers`: actuator-disk efficiency and thrust, tip-Mach rpm limit.
  - `Mission`: phase powers and mission shaft energy (sizing and nominal).
  - `ElectricPlant`, `PistonPlant`: variable mass of each energy source.
  - `Sizer`: MTOW mass closure with the Pelican 2 empty fraction.
  - `BatteryDesign`: series/parallel, packs, modules, currents.
  - `Performance`: take-off roll, climb rates, motor torques.
  - `size_aircraft()`: builds all macros; `write_outputs()` writes the files.
- `virajes_B1.py`: headland turns flown at altitude (climb to turn height, 45° turn, descent); climb energy per turn and turn count.
- `referencia_B1.py`: empty-mass fraction from the Pelican 2 and energy check over its 35 + 10 min.
- `dosis_B1.py`: application rate (L/ha, kg N/ha) for the mission and typical doses.
- `combustion_B1.py`: `PistonPlant` (single and twin piston variants) for the comparison.
- `test_calculos_B1.py`: checks mass closure, battery energy, Pelican 2 energy match, current/torque/tip limits.

## B2/
- `datos_B2.json`: sensor datasheet figures (mass, dimensions, price, power) with source URLs; null where not published; airframe inertias and tail from `Respuesta_B1_a_B2.tex`.
- `calculos_B2.py`: reads B1 and B2 data (and the B3 plot size); writes `latex/generado/valores_B2.tex` (`\vBdos...`).
  - `TurnGeometry`: turn radius, bulb (Dubins) turn, alternating skip pattern (`skip_order`, `min_jump`, `bulb_overrun`), lengths, times and turn share of the plot.
  - `envelope_margin`: B3 envelope margin around the plot (from `B3/datos.json`); `pattern_macros`: macros of the alternating 15/14 skip pattern.
  - `sensor_power`, `sensor_totals`, `sensor_macros`: datasheet table and totals (null → `\pendiente`).
  - `guidance_macros`: LiDAR warning time, climb in that time, blade-pass frequency, tank inertia contribution (`TankInertia`), plot area.
  - `euro_prices`: sourced GBP/USD prices to EUR at the ECB rates of `B3/datos.json`, with and without VAT.
  - `tikz_macros`: drawing dimensions for the cover planform and turn figures.
- `test_calculos_B2.py`: checks turn radius against B1, Dubins length, sensor totals, `check_prices`; `check_pattern`: each pass flown once, jumps ≥ 2R, overrun within the B3 margin.

## B3/ (código de Alejandro Martínez Herrero, constantes con nombre, misma aritmética)
- `datos.json`, `calcular_b3.py`: link budget, Fresnel clearance, two-ray reflection, traffic occupancy, hardware budget → `B3/resultados/` (CSV and `resumen.json`).
- `macros_B3.py`: reads `resultados/resumen.json` (+ B1/B2 data for the avionics share) → `latex/generado/valores_B3.tex` (`\vBtres...`); `backup_macros` (868 MHz RFD868x backup link budget and duty cycle), `plot_distance_macros` (station to plot distances).

## latex/
- `memoria.tex`: preamble and order (portada, encuesta, resumen, índice, B1, B2, B3, conclusiones, referencias, anexo).
- `portada.tex` (+ `planta.tex`, to-scale planform; uses `portada_avion.png` from Lenguaje Visual `Presentaciones/temas/campo/3d/imagenes/` if present), `encuesta.tex`, `resumen.tex`, `B1.tex`, `B2.tex`, `B3.tex`, `conclusiones.tex`, `anexo.tex` (code listings).
- `referencias.bib` (unsrt, order of appearance), `figuras/` (B3 figures), `generado/` (script output, do not edit).
- Build: `cd latex && latexmk -pdf memoria.tex`.

## presentacion/ (plantilla del lenguaje visual del autor, tema `campo`)
- `Grupo1_CasoD_presentacion.html` (antes index.html): 20 diapositivas (B2 de Lucas en 11, 06-16) + 15 anexos (A-O); lo que se lee en negrita y el apoyo en `.apoyo`; animaciones de entrada con la clase `.anima` (una vez al entrar; estáticas en captura, impresión y reduced-motion; helpers `animar` y `grupo`): `svgFusion` (08), cadena (07), `svgCascada` (15), `svgPasadaB2` (16); la 06 usa el vídeo de la portada (`img.video-portada`); figuras de B2 en `figuras/b2/` (10-13: vídeos `b2_{geovalla,bombilla_saltos,casillas,evasion}.mp4` + `_estatico.png`, de `3d/generar.py b2anim`; 14: `guiado_l1_tecs.png`, de `3d/generar.py guiado`); carga `valores.js` (VALORES, CURVA, TOUR) y el tema campo (`tema_campo.css`, `fondos.js`, `movimiento.js`, `tour.js`) desde Lenguaje Visual `Presentaciones/temas/campo/`, con rutas relativas `../../../Lenguaje Visual/...` (ver `ASSETS_MOVIDOS.md`).
- `guion_corto.html`: guion hablado corto en lenguaje llano (~6,5 min) → `final/guion_corto.pdf`.
- `preguntas_publico.html`: diez preguntas para el público, en lenguaje llano → `final/preguntas_publico.pdf`.
- `preguntas_respuestas.html`: las mismas diez preguntas con respuesta corta en lenguaje llano → `final/preguntas_respuestas.pdf`.
- `sonido.js` (+ datos en `config/sonido_datos.js`, `SONIDO_DATOS`): banda sonora procedural con Web Audio (motor `Banda`): carácter por bloque, cambio al compás, «bufff» del avión cuantizado al pulso al cambiar de diapositiva y en el tour; teclas M, +, -; sin audio en captura/guion/impresión; si falla, un `console.warn` y se desactiva sin afectar a la presentación.
- `valores_desde_latex.py`: macros de `latex/generado/valores_B*.tex` + JSON de B1, B3 y 3D (incl. `3d/tour_planta.json`) → `valores.js` (generado, no versionado: ejecutarlo antes de abrir la presentación).
- `contar_notas.py`: palabras y tiempo leído de cada nota (límite 10 min).
- `correspondencia.py`: macros citadas en la memoria frente a `data-valor` del HTML, en los dos sentidos; sale con 1 si la presentación muestra algo que la memoria no dice.
- `capturas.py`, `exportar_pdf.py` (`bloque=b1` → `guion_B1.pdf`), `generar_autonomo.py`, `estilo_figuras.py`: copias de la plantilla, adaptadas, con constantes con nombre.
- `3d/`: generadores de las piezas (Blender en `3d/blender/`, three.js en `3d/web/` con `vendor/`), `calculos_3d.py` (deriva de gotas, patrón de giros), `tour_puntos.json` (cajas del tour sobre el render), `tour_planta.json` (cajas sobre la planta SVG); resultados en Lenguaje Visual `Presentaciones/temas/campo/3d/imagenes/` (`rutas.figuras` de `datos_3d.json`: portada.mp4, giro.mp4, bateria.mp4, patron.mp4 y estáticos). Ver `3d/LEEME.md`.
  - Piezas de B2 (salida en `presentacion/figuras/b2/`): `generar.py b2anim` → `web/b2anim.html` + `grabar_b2anim.py` + `planta_b2.py` (geovalla, bombilla frente a saltos, casillas b/2, evasión; `virajes_3d.Turns.bulb`); `generar.py guiado` → `blender/guiado.py` + `componer_guiado.py` (L1/TECS fijo); `generar.py avion_glb` → `blender/avion_glb.py` (`generado/avion.glb`); `generar.py guiado3d video` → `web/guiado.html` + `grabar_guiado3d.py` (L1/TECS animado, GLTFLoader vendorizado); `generar.py fresnel3d video` → `web/fresnel.html` + `grabar_fresnel3d.py` (Fresnel animado de la 18, salida en `presentacion/figuras/b3/`). `calculos_3d.guidance_angles`: φ y θ de B1. Tests: `test_bulb`, `test_buffer`.
- Entregables: `final/` y `final/draft/` (memoria, presentación PDF, guion, guion de B1, HTML autónomo).

## Otros
- `archivos_compañeros/`: material original de los compañeros (B2.tex de Lucas, B3 de Alejandro, presentaciones) (solo lectura; el código extraído de B3 no se versiona, solo su zip).
- `Respuesta_B1_a_B2.tex`: datos de B1 que pidió B2 (cola, inercias, CG).
