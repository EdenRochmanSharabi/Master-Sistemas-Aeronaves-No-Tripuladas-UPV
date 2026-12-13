# Recursos 3D de la presentación de CS-BRISA (Blender)

Renders, vídeos en bucle y transiciones de la presentación, hechos con Blender 5.2 en línea de órdenes (motor EEVEE) a partir del modelo de Fusion (`cs/modelo3d/ala_fija_BRISA.stl`) y de las macros del dimensionado (`cs/tablas/valores.tex`). Las salidas van a `presentacion/assets/3d/`.

## Cómo se reproduce

Desde esta carpeta, con el Python del sistema (solo biblioteca estándar), Blender y ffmpeg en el PATH:

```
python3 producir.py todo
```

o una salida suelta: `python3 producir.py verificar | heroe | silueta | giro | aproximacion | cruce | corrientes | nubes`. Cada salida lanza Blender en segundo plano con `nice` y escribe una línea JSON con la orden exacta de Blender y los segundos que tardó. Las animaciones se montan después con ffmpeg en MP4 (H.264, sin audio, sobre el fondo claro de las diapositivas) y WebM (VP9 con canal alfa, sin audio).

## Archivos

| Archivo | Qué hace |
|:-|:-|
| `estilos.json` | Todos los números y colores: paleta del máster, estilos `upv`, `maqueta` y `cristal`, cámaras, resoluciones, escena del aeropuerto, transiciones, vídeo. Ningún guion lleva cifras de datos ni colores |
| `comun.py` | Lee la configuración y las macros (`\newcommand{\vNombre}{1{,}515}`), importa el STL (escala 0,001, de mm a m), lo separa por islas y nombra cada cuerpo por su caja; materiales, luz, cámara y render |
| `dron.py` | `verificar` (caja del modelo frente a las macros, sale con error si no cuadra), `heroe <estilo>`, `giro <estilo>` y `silueta` |
| `aproximacion.py` | Aeropuerto esquemático, senda, volumen de medida, marcas de nivel y trayectoria de la misión: `animacion`, `fija` y `planta` |
| `transiciones.py` | `cruce`, `corrientes` y `nubes` |
| `producir.py` | Orquesta lo anterior, ffmpeg y los fotogramas fijos |

## Separación del modelo

El STL trae siete islas sueltas, que se reparten sin ambigüedad en los seis cuerpos de Fusion: la de mayor anchura es el ala, la más larga el fuselaje, la más adelantada la hélice, la más alta la deriva, la siguiente más ancha el estabilizador horizontal y las dos restantes el tren (delantero y principal). Ala, fuselaje y cola en gris UPV; hélice y tren en el rojo de acento.

## Salidas y diapositiva de cada una

| Diapositiva | Vídeo en bucle (autoplay) | Imagen fija para el PDF |
|:-|:-|:-|
| El dron (portada o diseño) | `giro.mp4`, `giro.webm` (96 fotogramas, 1280 × 800, 4 s) | `dron_heroe.png` (2400 × 1500, alfa); en oscuro `dron_heroe_cristal.png`; en claro de maqueta `dron_heroe_maqueta.png`; `giro_fija.png` es el primer fotograma del giro |
| Misión y volumen de medida | `aproximacion.mp4`, `aproximacion.webm` (1920 × 1080, 13 s) | `aproximacion_fija.png` (trayectoria completa); `aproximacion_planta.png` (vista cenital) |
| Marca de agua del dron | | `planta_BRISA.png` (silueta en un solo tono, alfa), `planta_BRISA.svg` (a escala, en mm, relleno `currentColor`, luces como círculos `#luz_babor`, `#luz_estribor`, `#luz_cola`), `planta_BRISA_luces.png` (solo las luces, mismo encuadre) |
| Transiciones | `transicion_cruce.webm`, `transicion_corrientes.webm`, `transicion_nubes.webm` (con alfa) y sus MP4 | `transicion_*_fija.png` (fotograma central) |

Las secuencias PNG con alfa están en `giro/`, `aproximacion/` y `transiciones/<nombre>/` (`frame_0001.png` en adelante).

## Decisiones de la escena de aproximación

* Exageración vertical × 3 (`exageracion_vertical`): con la altura real, los 500 m del volumen quedan en una franja fina frente a los 5 km de los tramos. Los rótulos dan la altura real (100, 250, 400 y 500 m, de las macros).
* Separación lateral × 2 (`exageracion_lateral`): las idas y vueltas van a ± 2 × \vRadioViraje del eje y los virajes de 180 grados tienen ese radio exagerado, para que se distingan desde la cámara oblicua.
* Dron × 70 (`escala_dron`): a escala real no se vería.
* Trayectoria: despegue desde la pista hacia la aproximación; ascenso en perfil a \vVelocidadVertical m/s y \vVelocidadCrucero m/s (pendiente 0,1) hasta \vTecho m; luego, por nivel de mayor a menor (400, 250 y 100 m), una vuelta y una ida de \vLongitudTramo km con virajes de 180 grados; el cambio de nivel se hace en el viraje del extremo lejano. Al final, aproximación por la senda de 3 grados desde 100 m, aterrizaje y rodadura hasta el punto de despegue. El modelo de energía cuenta un descenso en perfil desde el techo; la animación baja desde el nivel inferior, que es como acaba el vuelo real del patrón dibujado.
* Compresión de tiempo: el recorrido dibujado a \vVelocidadCrucero m/s dura 1932 s reales (32,2 min) y se muestra en 12 s, factor 161. El último segundo del vídeo cierra el bucle: la estela se borra y el dron gira en tierra al rumbo de despegue, de modo que el último fotograma enlaza con el primero.
* Volumen de medida: caja de aristas rojas (un solo acento), con el largo de los tramos más los virajes y el ancho de las idas y vueltas por 1,5.

## Tiempos de render (Mac, EEVEE, 32 muestras)

Medidos con `python3 producir.py todo` el 13 de diciembre de 2026; los de Blender incluyen el arranque, que ronda 1 s.

| Salida | Blender | ffmpeg (MP4 y WebM) |
|:-|:-|:-|
| verificar | 0,8 s | |
| heroe (tres estilos, 2400 × 1500) | 4,4 s en total, unos 1,5 s cada uno | |
| silueta (PNG, PNG de luces y SVG) | 2,0 s | |
| giro (96 fotogramas, 1280 × 800) | 28,4 s, unos 0,3 s por fotograma | 0,7 s y 3,2 s |
| aproximacion: fija y planta (1920 × 1080) | 2,0 s cada una | |
| aproximacion: animación (312 fotogramas, 1920 × 1080) | 301,5 s, cerca de 1 s por fotograma | 2,3 s y 14,9 s |
| cruce, corrientes, nubes (30 fotogramas, 1920 × 1080) | 11,5 s, 11,0 s y 18,8 s | menos de 2,5 s cada una |

Todo junto: unos 7 minutos.

## Límites

* El aeropuerto es esquemático (pista, calle de rodaje, plataforma, edificios y la base del dron en rojo): sus medidas son de escenario y están en `estilos.json`.
* Los rótulos de la escena usan la tipografía por defecto de Blender; si la diapositiva lleva sus propios rótulos HTML, conviene la `aproximacion_planta.png` o rehacer la fija sin rótulos.
