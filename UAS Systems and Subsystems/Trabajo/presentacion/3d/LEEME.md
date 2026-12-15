# Piezas 3D de la presentación (caso D)

Renders de Blender (Cycles) y física calculada en Python, sin nada interactivo (R68 del lenguaje visual): cada pieza es un PNG y, si se mueve, un MP4 en bucle (H.264, sin audio, 1920×1080, 25 fps) con su fotograma estático para el PDF. Resultados en la biblioteca Lenguaje Visual: `Presentaciones/temas/campo/3d/imagenes/` (ruta relativa en `datos_3d.json`).

## Estado (14-12-2026, 21:30)

| Pieza | Estado |
|---|---|
| `portada_avion.png`, `avion_planta.png` | Listas (B1 vigente: 13,6 m, paso variable) |
| `portada.mp4` | Listo (6 s, 4,4 MB; versión corregida de las 22:40) |
| `tour_general.png` (5760×3240) y `tour_puntos.json` | Listos |
| `giro_estatico.png` (salto de 15 franjas, 270 m, giro a 20 m) | Listo |
| `giro.mp4` | Listo (8 s) |
| `bateria_estatico.png`, `bateria.mp4` | Listos |
| `patron_estatico.png`, `patron.mp4` (saltos de 15 y 14 franjas, giros a 20 m) | Listos |
| `fresnel_envolvente.png`, `fresnel_central.png`, `fresnel_envolvente_detalle.png` | Listos |
| `fresnel.mp4` | No renderizado (cancelado por tiempo); `generar.py fresnel video` |
| `deriva_estatico.png`, `deriva.mp4`, `deriva3d_estatico.png`, `deriva3d.mp4` | Hechos, pero no van en la presentación (la memoria no trata la deriva) |
| `presentacion/figuras/b2/b2_geovalla`, `b2_bombilla_saltos`, `b2_casillas`, `b2_evasion` (`.mp4` y `_estatico.png`) | Listos (15-12-2026), diapositivas 10 a 13 |
| `presentacion/figuras/b3/fresnel.mp4` y `fresnel_estatico.png` (three.js, pieza 17; sustituye a la pieza 9) | Listos (15-12-2026), 0,8 MB, diapositiva 18 |

## Cómo se regenera

Desde la raíz del proyecto, con el entorno del proyecto:

```
.venv/bin/python presentacion/3d/generar.py portada        # portada_avion.png
.venv/bin/python presentacion/3d/generar.py portada video  # portada.mp4 (bucle de 6 s con fundido)
.venv/bin/python presentacion/3d/generar.py planta         # avion_planta.png (transparente)
.venv/bin/python presentacion/3d/generar.py deriva         # deriva_estatico.png
.venv/bin/python presentacion/3d/generar.py deriva video   # deriva.mp4 (6 s)
.venv/bin/python presentacion/3d/generar.py patron         # patron_estatico.png
.venv/bin/python presentacion/3d/generar.py patron video   # patron.mp4 (8 s)
.venv/bin/python presentacion/3d/generar.py fresnel        # fresnel_envolvente.png, fresnel_central.png, fresnel_envolvente_detalle.png
.venv/bin/python presentacion/3d/generar.py tour           # tour_general.png (5760×3240) y tour_puntos.json
.venv/bin/python presentacion/3d/generar.py giro           # giro_estatico.png
.venv/bin/python presentacion/3d/generar.py giro video     # giro.mp4 (8 s)
.venv/bin/python presentacion/3d/generar.py bateria        # bateria_estatico.png
.venv/bin/python presentacion/3d/generar.py bateria video  # bateria.mp4 (8 s, se abre y se vuelve a cerrar)
.venv/bin/python presentacion/3d/generar.py fresnel video  # fresnel.mp4 (6 s, caso de 2,5 km)
.venv/bin/python presentacion/3d/generar.py deriva3d       # deriva3d_estatico.png (three.js grabado con Playwright)
.venv/bin/python presentacion/3d/generar.py deriva3d video # deriva3d.mp4 (6 s)
.venv/bin/python presentacion/3d/generar.py b2anim         # las cuatro piezas de B2 en planta (mp4 y estático), presentacion/figuras/b2/
.venv/bin/python presentacion/3d/generar.py guiado         # presentacion/figuras/b2/guiado_l1_tecs.png (dos paneles + composición)
.venv/bin/python presentacion/3d/generar.py avion_glb      # generado/avion.glb (el avión de blender/avion.py en glTF, sin Cycles)
.venv/bin/python presentacion/3d/generar.py guiado3d       # presentacion/figuras/b2/guiado_l1_tecs_estatico.png (three.js)
.venv/bin/python presentacion/3d/generar.py guiado3d video # y guiado_l1_tecs.mp4 (8 s, bucle)
.venv/bin/python presentacion/3d/generar.py fresnel3d       # presentacion/figuras/b3/fresnel_estatico.png (three.js)
.venv/bin/python presentacion/3d/generar.py fresnel3d video # y fresnel.mp4 (6 s, bucle, 1920×880)
```

Cada orden ejecuta antes `calculos_3d.py` (escribe `generado/escena_3d.json`) y `test_calculos_3d.py`. Los fotogramas temporales van a `fotogramas/` y se borran al montar el vídeo. Tiempos medidos en un M1 Pro: portada fija unos 100 s; vídeos de 5 s (deriva) a 30 s (portada) por fotograma.

| Fichero | Qué hace |
|---|---|
| `datos_3d.json` | Entradas propias de las piezas, cada una con valor, unidad y fuente; colores, cámaras y ajustes de render |
| `calculos_3d.py` | Lee B1, B2 y B3, calcula la geometría del avión, la caída de las gotas, el patrón de pasadas y la zona de Fresnel |
| `virajes_3d.py` | Giros de cabecera en U con subida a 20 m: el giro del clip y el orden de pasadas de la parcela |
| `test_calculos_3d.py` | Límite de Stokes, cierre del giro en U y su perfil de altura, orden de pasadas, radio de Fresnel y perfil de B3 |
| `grabar_deriva3d.py`, `web/deriva3d.html`, `vendor/three/` | Pieza three.js de la deriva y su grabación con Playwright |
| `planta_b2.py`, `grabar_b2anim.py`, `web/b2anim.html` | Piezas three.js de B2 en planta: geometría (geovalla, bombilla, casillas, evasión), grabación y página |
| `generar.py` | Orquesta cálculo, Blender y ffmpeg |
| `blender/comun.py`, `blender/avion.py` | Utilidades y el avión de B1 a escala real |
| `blender/portada.py`, `deriva.py`, `patron.py`, `fresnel.py` | Una escena por pieza |
| `blender/guiado.py`, `componer_guiado.py` | Paneles L1 y TECS (render y posición en píxeles de puntas, ejes, trayectoria y árbol) y su composición con matplotlib |
| `blender/avion_glb.py`, `grabar_guiado3d.py`, `web/guiado.html` | El avión exportado a glTF y la versión animada de L1 y TECS en three.js (GLTFLoader en `vendor/three/examples/`) |
| `grabar_fresnel3d.py`, `web/fresnel.html` | Zona de Fresnel de B3 animada en three.js (pieza 17) y su grabación |

Las cifras de B1 y B2 se leen en cada ejecución de `latex/generado/valores_B1.tex` y `valores_B2.tex`: si B1 cambia (envergadura, cuerda), basta con regenerar.

## Datos y fuentes

- **Avión** (R45): envergadura y cuerda media de `valores_B1.tex` (`\vSpan`, `\vChord`); hélices tripala de paso variable de 1,3 m y 4 motores de `B1/datos_B1.json` (el cubo y los manguitos se dibujan, su tamaño es escenario); régimen en pasada `\vRpmCruise`; depósito de 300 L (`tank_volume`), dibujado como cilindro de 0,8 m de diámetro y la longitud que dan los 300 L. Estimado (≈): longitud ≈7,08 m, cola horizontal ≈3,7 m² y vertical ≈2,7 m², brazo ≈3,7 m (`Respuesta_B1_a_B2.tex`, Raymer); alargamientos de cola 4 y 1,5 (Raymer, tabla 4.3); sección del fuselaje, posición de las hélices, barra (80 % de la envergadura) y tren: escenario de dibujo.
- **Deriva**: gotas de 150, 300 y 600 µm (clases fina, media y muy gruesa de ASABE S572.3), soltadas a 3 m (`spray_height`) con la velocidad de pasada (`spray_speed`, 120 km/h) y viento lateral de 3 m/s (escenario del plan). Aire de día caluroso de B1 (`\vRhoHot`, 35 °C) con viscosidad de Sutherland (ISO 2533); densidad de la gota la del UAN-32 (`fertilizer_density`). Arrastre de esfera de Schiller y Naumann hasta Re 1000 y 0,44 por encima (Clift, Grace y Weber, 1978). Integración de punto medio con paso de 0,5 ms. No incluye evaporación, turbulencia ni la estela ni los torbellinos del avión, que en la realidad aumentan la deriva.
- **Patrón y giros** (`virajes_3d.py`): parcela de 1500 × 540 m y envolvente de B3 (`datos.json`), pasadas de 18 m (`swath_width`), radio de viraje de B2 (`\vBdosTurnRadius`, 113 m) y salto de B2 (`\vBdosSkipPasses`, 15 franjas). Cada giro de cabecera es una U: cuarto de vuelta, tramo recto y cuarto de vuelta (la bombilla queda como alternativa descartada). Con 30 pasadas el orden salta 15 franjas (270 m) hacia un lado y vuelve 14 (252 m): 0, 15, 1, 16, …, 14, 29, y cubre cada pasada una sola vez. Altura en el giro: sube de 3 m (`spray_height`) a `\vTurnHeight` (20 m) durante el primer cuarto de vuelta, se mantiene y baja durante el último (B1: «la subida cabe en el primer tramo del viraje»); perfil lineal, estimado.
- **Fresnel**: datos de B3 (`datos.json`, `resumen.json`): 2,437 GHz, mástil de 15 m, avión a 3 m sobre un cultivo de 1 m, lomo triangular de 1 m centrado al 85 % del vano y semiancho del 10 %. El borde inferior del 0,6 r1 coincide con `perfil_fresnel.csv` de B3 (diferencia 0,0 m). Tierra plana (a 2,5 km la flecha de la Tierra es de unos 0,09 m).

## Piezas y pie propuesto

**1. `portada_avion.png` (1920×1080, también es el fotograma estático del vídeo) y `portada.mp4` (6 s).** El avión de B1 en pasada a 3 m sobre un cultivo en surcos, con luz de tarde; en el vídeo las hélices giran a las rpm de pasada de B1, la nube se mueve y la cámara hace un travelling lento alrededor del avión (periódico, el bucle cierra con un fundido de 1 s).
Pie: «Pulverizador del caso D en pasada: ala alta de 13,6 m, cuatro motores eléctricos con hélices tripala de paso variable de 1,3 m (cubo gris con los manguitos de pala) y barra de boquillas tras el borde de salida, a 3 m sobre el cultivo. El corte del costado deja ver el depósito de 300 L. La nube blanca es la pulverización que cae detrás de la barra; la franja más oscura del cultivo, la ya tratada, de 18 m de ancho. Luces de navegación: roja a babor, verde a estribor y blanca en la cola. Longitud y cola estimadas (≈). Fuente: elaboración propia con los datos de B1.»
(La envergadura del pie es la de `\vSpan` en el momento de regenerar.)

**2. `avion_planta.png` (2400×1249, transparente).** Planta ortográfica a escala para la marca de agua (`data-dron`).
Pie: no lleva; si se usa como figura, «Planta del avión de B1 a escala real. Fuente: elaboración propia con los datos de B1».

**3. `deriva_estatico.png` y `deriva.mp4` (6 s).** Trayectorias calculadas de una gota de cada tamaño, soltadas desde la boquilla central.
Pie: «Deriva de las gotas al salir de la barra a 3 m, a 120 km/h y con 3 m/s de viento lateral. Rojo: 150 µm, cae en 5,2 s y deriva 15,7 m; cian: 300 µm, 2,3 s y 6,7 m; gris oscuro: 600 µm, 1,4 s y 3,8 m. Las gotas finas se quedan más tiempo en el aire y el viento las lleva más lejos. Flechas grises: sentido de vuelo y del viento. Cuadrícula de 1 m y líneas gruesas cada 5 m. Trayectorias integradas con arrastre de esfera; las bolas están ampliadas. No incluye evaporación ni la estela del avión. Fuente: elaboración propia; clases de gota de ASABE S572.3.»

**4. `patron_estatico.png` y `patron.mp4` (8 s, tiempo comprimido).** Las 30 pasadas de la parcela con salto de pasadas y giros de cabecera a 20 m.
Pie: «Recorrido completo de la parcela de 1500 × 540 m en 30 pasadas de 18 m a 3 m sobre el cultivo (rojo, pulverizando). En cada cabecera el avión cierra las boquillas, sube a 20 m, vira a 45° con 113 m de radio y baja a la pasada que está 15 o 14 franjas más allá (gris), así nunca necesita un giro en bombilla. Los giros se alejan 113 m del borde, dentro de los 250 m de margen de la envolvente de B3 (rectángulo discontinuo cian). Alturas y avión ampliados seis veces; tiempo comprimido. Fuente: elaboración propia con los datos de B1, B2 y B3.»

**5. `fresnel_envolvente.png`, `fresnel_central.png` y `fresnel_envolvente_detalle.png` (transparentes).** Primera zona de Fresnel entre el mástil de 15 m y el avión a 3 m sobre el cultivo.
Pie (2,5 km): «Primera zona de Fresnel (jaula cian) y su 0,6 r1 (rojo) a 2,5 km y 2,437 GHz; radio máximo de 8,8 m. El lomo de 1 m al 85 % del vano entra 0,11 m en el 0,6 r1. Alturas y radios exagerados 25 veces; distancias reales. Avión ampliado diez veces. Fuente: elaboración propia con los datos de B3.»
Pie (1,30 km, estación lateral central): «A 1,30 km el radio máximo es de 6,3 m y el 0,6 r1 queda 0,94 m por encima del lomo; la primera zona completa sí toca el cultivo. Misma exageración. Fuente: elaboración propia con los datos de B3.»

**6. Tour por el avión: `tour_general.png` (5760×3240) y `tour_puntos.json`.** El avión entero de B1 en pasada sobre el cultivo, con la misma luz de tarde y materiales que la portada, visto de tres cuartos desde arriba. El costado de estribor del fuselaje está cortado sobre el depósito (fertilizante amarillo) y los 4 packs (azules); las góndolas son translúcidas para ver motor (metal) e inversor (ámbar). Colores de los equipos: Pixhawk y baliza rojos, GNSS ámbar, radar altímetro, alerones, flaps, timones y EMA granate, bomba y módem cian, radio GrooveA azul, LiDAR gris oscuro. `tour_puntos.json` da, en píxeles de esa imagen (origen arriba a la izquierda), la caja (`x0`, `y0`, `x1`, `y1`) y el centro de cada grupo, y en `piezas` la caja ajustada de cada objeto del grupo (cada hélice, cada pack, cada antena): `deposito`, `baterias_bms`, `motores_inversores`, `helices`, `superficies_ema`, `barra_bomba`, `pixhawk`, `gnss_um982`, `radar_altimetro`, `lidar`, `pitot`, `radio_groovea`, `modem_868`, `baliza_rid`. Las cajas se calculan proyectando con la cámara del render, así que coinciden con la imagen aunque cambie la geometría. Tamaños de los equipos de sus fichas (B2 `datos_B2.json`, B3); su posición en el avión es una disposición estimada (`datos_3d.json`, sección `tour`), igual que los contornos de alerones, flaps y timones y los actuadores EMA.
Pie de la vista general: «El pulverizador del caso D con el costado del fuselaje abierto y las góndolas translúcidas: depósito de 300 L sobre el centro de gravedad, cuatro packs de batería a proa y popa del depósito, cuatro motores EMRAX 188 con su inversor y hélices tripala de paso variable, barra de boquillas tras el borde de salida y la aviónica de B2 y B3. Posición de los equipos estimada. Fuente: elaboración propia con los datos de B1, B2 y B3.»

**7. `giro_estatico.png` y `giro.mp4` (8 s, tiempo comprimido unas 2,5 veces).** Giro de cabecera saltando pasadas, a escala real.
Pie: «Giro de cabecera de B2: al terminar la pasada a 3 m (rojo) el avión cierra las boquillas, sube a 20 m, vira a 45° con 113 m de radio y baja a 3 m para entrar en la pasada que está 15 franjas más allá (270 m). Gris: tramo sin pulverizar; las líneas verticales marcan la altura sobre el suelo y la sombra de la estela la confirma. Franjas del cultivo de 18 m. Escala real; tiempo comprimido unas 2,5 veces. Fuente: elaboración propia con los datos de B1 y B2.»
Datos: radio `\vBdosTurnRadius`, salto `\vBdosSkipPasses` (15 franjas, 270 m; la vuelta del patrón salta 14, 252 m), altura `\vTurnHeight`, alabeo `turn_bank_angle`. La subida ocupa el primer cuarto de vuelta (≈177 m) y la bajada el último, como dice B1 («la subida cabe en el primer tramo del viraje», con potencia y reducción de velocidad); la entrada en alabeo dura ≈30 m (escenario). Longitud del giro dibujado 396 m; B2 da 391 m de media entre la ida de 15 franjas y la vuelta de 14 (`\vBdosSkipLength`).

**8. `bateria_estatico.png` y `bateria.mp4` (8 s: se abre en 4 s y se vuelve a cerrar).** La batería explotada.
Pie: «Batería de B1, 96S24P: 2304 celdas Molicel P45B (21700) en cuatro packs en paralelo; cada pack son ocho módulos de 12S6P en serie (96S6P). Los packs salen del fuselaje, se abren en sus módulos y los módulos en sus celdas, dibujadas a tamaño real. Carcasas y disposición de los módulos (2 × 4 por pack) estimadas. Fuente: elaboración propia con los datos de B1.»
Datos: celdas, módulos y packs de `valores_B1.tex` (`\vCells`, `\vModulesPack`, `\vCellsModule`, `\vNP`) y `datos_B1.json` (`series_cells`, `cells_per_module_series`, `parallel_packs`, `cell_diameter`, `cell_length`). Con esa disposición cada pack dibujado ocupa ≈37 L, algo más que los 29 L de B1 (`\vPackVolumeEach`), por los huecos entre módulos.

**9. `fresnel.mp4` (6 s, transparente montado sobre el fondo claro).** La escena de la pieza 5 a 2,5 km con ondas que salen del mástil y llegan al avión; cada anillo tiene el radio de la primera zona de Fresnel donde está, y las dos zonas laten una vez por bucle. Estático: `fresnel_envolvente.png`.
Pie: «Enlace de B3 a 2,5 km: los anillos grises recorren la línea de vista del mástil de 15 m al avión con el radio de la primera zona de Fresnel en cada punto (jaula cian); en rojo, el 0,6 r1 que debe quedar libre. El lomo de 1 m entra 0,11 m en él. Alturas y radios exagerados 25 veces; el latido y las ondas son ilustrativos. Fuente: elaboración propia con los datos de B3.»

**10. `deriva3d_estatico.png` y `deriva3d.mp4` (6 s, three.js).** Chorro continuo de 3300 gotas desde las 22 boquillas de la barra, visto en el sistema del avión: las gotas salen a 120 km/h, frenan, caen y el viento de 3 m/s las lleva de lado. Doce clases de 150 a 700 µm, cada una con su trayectoria integrada en `calculos_3d.py` (misma física que la pieza 3); el bucle es periódico (6 s, más que la caída más larga, 5,2 s). Página `web/deriva3d.html` con three.js r170 en `vendor/three/` (MIT, `PROVENANCE.md`), grabada fotograma a fotograma con `grabar_deriva3d.py`.
Pie: «Deriva detrás de la barra con 3 m/s de viento lateral: rojo, gotas finas (hasta 200 µm); cian, medias (hasta 400 µm); gris oscuro, gruesas. Las gruesas llegan al cultivo a ≈40 m detrás del avión; las finas siguen en el aire más de 150 m y el viento las aparta hasta ≈16 m. Cuadrícula de 5 m; gotas ampliadas. Fuente: elaboración propia; clases de ASABE S572.3.»

**11. `presentacion/figuras/b2/guiado_l1_tecs.png` (1800×1100, diapositiva 14).** Sustituye la figura de Lucas `guiado_alabeo_cabeceo.jpg`. Dos paneles renderizados con el avión, el cultivo, el cielo y la luz de la portada (`blender/guiado.py`); `componer_guiado.py` dibuja encima trayectoria (cian), ángulos (rojo) y rótulos. Alabeo φ = `\vPassBankMax` (17°, límite en pasada de B1); cabeceo θ = asin(`\vPullUpRate` / velocidad de pasada) = 4,1°, el ángulo de la trayectoria de la subida de B1 (sin el ángulo de ataque). Esquemáticos (sección `guiado_escena` de `datos_3d.json`): la línea de pasada a 7 m, la curva de captura, el árbol (detrás del plano de vuelo, no a escala) y la forma de la subida.
Pie: «Los dos lazos del guiado con el avión de B1. Izquierda, L1: para volver a la línea de pasada (discontinua gris) el avión se alabea hasta φ = 17°, el máximo en pasada a 3 m, con la punta del ala a 1 m del cultivo, y sigue la curva cian. Derecha, TECS: ante un obstáculo el avión cabecea θ ≈ 4° (subida de 2,4 m/s a 120 km/h) y reparte potencia y velocidad para pasar por encima y volver a la altura de pasada. Trayectorias y obstáculo esquemáticos, no a escala. Fuente: render propio con los datos de B1.»

**12 a 15. Guiado de B2 en planta (three.js, 1600×1050, 25 fps, diapositivas 10 a 13).** Sustituyen las cuatro fotos aéreas de Lucas. `planta_b2.py` calcula la geometría con `virajes_3d.py` (giros en U y orden de pasadas; `Turns.bulb`, la bombilla de tres arcos de `calculos_B2.py`) y con la envolvente y la parcela de B3; `grabar_b2anim.py` graba `web/b2anim.html` con Playwright y `generar.py b2anim` monta los MP4 (CRF 18, rechaza más de 3 MB). El avión es `avion_planta.png` como plano texturizado, con las luces de navegación. Escenario (sección `b2anim` de `datos_3d.json`): la zona excluida (edificaciones en la esquina noreste de la envolvente), el camino, la casilla de una franja, el árbol de 10 m, su margen de 5 m y el tramo tras el obstáculo. La bombilla dibujada usa el radio redondeado (113 m) y sale 303,2 m; el rótulo da el valor de B2, `\vBdosBulbOverrun` (304 m).

**12. `b2_geovalla.mp4` (8 s) y `b2_geovalla_estatico.png`, diapositiva 10.** Las 30 pasadas en el orden de B2 dentro de la geovalla, de Inicio a Fin.
Pie: «Recorrido completo de la parcela de 1500 × 540 m en 30 pasadas de 18 m: el avión pulveriza a 3 m (rojo) y en cada cabecera sube a 20 m y vira con 113 m de radio hacia la pasada que está 15 o 14 franjas más allá (gris). Todo el recorrido queda dentro de la geovalla (verde), la envolvente de B3 con 250 m de margen: los giros salen 113 m de la parcela. La zona excluida (rojo rayado) es un ejemplo. Avión ampliado ocho veces; tiempo comprimido. Fuente: elaboración propia con los datos de B1, B2 y B3.»

**13. `b2_bombilla_saltos.mp4` (9 s) y `b2_bombilla_saltos_estatico.png`, diapositiva 11.** Dos paneles a la misma escala y velocidad con las cuatro primeras pasadas.
Pie: «Las cuatro primeras pasadas de la parcela, a escala. Arriba, bombilla: para entrar en la pasada contigua, a 18 m, con 113 m de radio, el avión da una vuelta de tres arcos que sale 304 m de la parcela y rebasa los 250 m de margen de la geovalla. Abajo, con saltos: salta 15 franjas (270 m) y vuelve 14, con giros en U que salen 113 m y quedan dentro del margen. Los dos aviones vuelan a la misma velocidad y el de los saltos termina antes. Avión ampliado ocho veces; tiempo comprimido. Fuente: elaboración propia con los datos de B1, B2 y B3.»

**14. `b2_casillas.mp4` (8 s) y `b2_casillas_estatico.png`, diapositiva 12.** Esquina noreste a escala real: el avión llega del giro y entra en la última pasada; se convierte en un punto, la zona prohibida crece b/2 y aparecen las casillas.
Pie: «Esquina noreste de la parcela a escala real. Para tratar el avión como un punto, la zona prohibida se ensancha la semienvergadura, b/2 = 6,8 m: la geovalla se estrecha y la zona excluida crece con las esquinas redondeadas (dilatación de Minkowski; franjas rojas). Después el espacio se divide en casillas de 18 m, una franja, y se marcan en rojo las que tocan la zona prohibida. Tamaño de casilla y zona excluida de ejemplo. Fuente: elaboración propia con los datos de B1, B2 y B3.»

**15. `b2_evasion.mp4` (10 s) y `b2_evasion_estatico.png`, diapositiva 13.** Vista oblicua de una pasada con un árbol que no está en el mapa.
Pie: «El avión pulveriza a 3 m sobre su pasada (rojo) y el LiDAR, con un campo de 70,4° y 190 m de alcance para blancos del 10 %, detecta un árbol que no estaba en el mapa. Como el ala fija no puede frenar, sube a 2,5 m/s hasta 15 m, 5 m por encima del árbol, y termina la subida 160 m después de detectarlo, antes de llegar a él. Cruza sin pulverizar (gris) y baja a la pasada con la misma pendiente. Alturas ampliadas tres veces y avión cuatro veces; tiempo comprimido unas 1,6 veces; árbol y margen de ejemplo. Fuente: elaboración propia con los datos de B1, B2 y B3.»

**16. `presentacion/figuras/b2/guiado_l1_tecs.mp4` (8 s, 1800×1100, 25 fps, bucle) y `guiado_l1_tecs_estatico.png`, diapositiva 14.** Versión animada de la pieza 11 en three.js, con el avión de `blender/avion.py` exportado a `generado/avion.glb` (`generar.py avion_glb`; sin depósito) y las mismas cámaras, árbol y línea de pasada (`guiado_escena`). Izquierda, L1: el avión vuela nivelado, se alabea hasta φ (`guidance.bank_deg` de `escena_3d.json`, 17°) siguiendo la curva cian, que es su trayectoria futura, y vuelve a nivel sobre la línea; la cámara le sigue de lado, así que el cultivo se desplaza y la línea vieja se funde con la siguiente al cerrar el bucle. El desvío es el de `pass_offset` redondeado a surcos enteros (6,75 m) para que el cultivo cierre el bucle sin salto. Derecha, TECS: el avión entra por la izquierda a la altura de pasada, cabecea hasta θ (`guidance.pitch_deg`, 4,1°) en la subida, pasa sobre el árbol, baja y sale por la derecha; cámara fija. Los arcos y los valores de φ y θ crecen con el ángulo. Hélices a las rpm de pasada redondeadas a un número entero de tercios de vuelta por bucle, con un disco translúcido; luces de navegación con halo. El estático es el instante de máximo alabeo y máximo cabeceo (t = 3 s). Escenario (sección `guiado3d` de `datos_3d.json`): tiempos, velocidad de dibujo de la trayectoria y de cruce, longitud de la subida y la bajada, colores del cielo y luces. `grabar_guiado3d.py` rechaza un MP4 de más de 3 MB.
Pie: el de la pieza 11, añadiendo «Animación: tiempo y trayectorias esquemáticos».

**17. `presentacion/figuras/b3/fresnel.mp4` (6 s, 1920×880, 25 fps, bucle) y `fresnel_estatico.png`, diapositiva 18.** La pieza 9 hecha en three.js (`generar.py fresnel3d video` → `web/fresnel.html` + `grabar_fresnel3d.py`), porque en Cycles tardaba demasiado. Misma escena que `fresnel_envolvente.png`: caso de 2,5 km de `escena_3d.json` (`fresnel.cases.envolvente`), exageración de alturas y radios de `vertical_exaggeration` (25), cámara, objetivo, mástil, ancho del lomo, transparencias y escala del avión de `fresnel_escena` (el mismo encuadre horizontal; el alto se recorta a 880), sol a 40° y −30°, colores de `colores` sobre `fondo_claro` opaco. El avión es `generado/avion.glb`, con las hélices girando a las rpm de pasada redondeadas a tercios de vuelta por bucle. Ocho anillos grises recorren la línea de vista del mástil al avión con el radio r1 donde están; la jaula cian y el 0,6 r1 rojo laten una vez por bucle (intensidad ×(1 ± 0,35), como en `blender/fresnel.py`); el punto peor del lomo (`clearance_x`, 2125 m, entra 0,11 m en el 0,6 r1) se enciende en rojo con borde blanco cada vez que pasa un anillo. Todo es periódico en 6 s, sin salto. El estático es un instante con un anillo sobre el lomo y el latido cerca de su valor medio (t = 2,85 s). Escenario (sección `fresnel3d` de `datos_3d.json`): número y grosor de anillos, grosor de la jaula, luces ajustadas para que el cultivo tenga el color de la figura fija, tamaño y alcance del marcador. `grabar_fresnel3d.py` rechaza un MP4 de más de 3 MB.
Pie: «Enlace de B3 a 2,5 km: los anillos grises recorren la línea de vista con el radio de la primera zona de Fresnel (jaula cian); el lomo de 1 m entra 0,11 m en el 0,6 r1 (rojo) y se marca al pasar cada anillo. Alturas y radios ×25; latido y ondas ilustrativos. Fuente: elaboración propia con los datos de B3.»
