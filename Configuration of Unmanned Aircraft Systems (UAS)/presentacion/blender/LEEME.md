# Recursos 3D de la presentación de CS-BRISA (Blender)

Renders, vídeos en bucle y transiciones de la presentación, y los dos renders del paper, hechos con Blender 5.2 en línea de órdenes a partir del modelo de Fusion v2 de la bibiga propulsora (`cs/modelo3d/v2/ala_fija_BRISA_v2_exterior.stl`), de sus propiedades (`ala_fija_BRISA_v2_propiedades.json`), de las cotas (`cs/modelo3d/dimensiones_fusion.csv`) y de las macros del dimensionado (`cs/tablas/valores.tex`). Las salidas de la presentación van a `presentacion/assets/3d/`; las del paper, a `cs/modelo3d/v2/vistas/`.

## Cómo se reproduce

Desde esta carpeta, con el Python del sistema (solo biblioteca estándar), Blender y ffmpeg en el PATH:

```
python3 producir.py todo
```

o una salida suelta: `python3 producir.py verificar | heroe | silueta | giro | aproximacion | cruce | corrientes | nubes | papel | webp`. Cada salida lanza Blender en segundo plano con `nice` y escribe una línea JSON con la orden exacta de Blender y los segundos que tardó; `webp` escribe además el peso en bytes de cada recurso ligero y su suma. Las animaciones se montan con ffmpeg a 1280 px de ancho en MP4 (H.264, sin audio, sobre el fondo claro de las diapositivas) y WebM (VP9 con canal alfa, sin audio).

## Archivos

| Archivo | Qué hace |
|:-|:-|
| `estilos.json` | Todos los números y colores: paleta, materiales y piezas del avión, zonas de color, luces, estilos de luz `upv`, `maqueta`, `cristal` y `escena`, cámaras, resoluciones, escena del aeropuerto, transiciones, vídeo y renders del paper. Ningún guion lleva cifras de datos ni colores |
| `comun.py` | Lee la configuración, las macros, las cotas del CSV y los centros de masas de Fusion; importa el STL en metros y ejes del CSV, nombra cada isla por su cuerpo de Fusion, la pinta, añade el brillo de las luces; luz, cámara y render (EEVEE o Cycles) |
| `dron.py` | `verificar` (envergadura y longitud frente a las macros, sale con error si no cuadran), `heroe <estilo>`, `giro <estilo>`, `silueta`, `papel tres_cuartos`, `papel corte` y `webp <png...>` |
| `aproximacion.py` | Aeropuerto esquemático, senda, volumen de medida, marcas de nivel y trayectoria de la misión: `animacion`, `fija` y `planta` |
| `transiciones.py` | `cruce`, `corrientes` y `nubes` |
| `producir.py` | Orquesta lo anterior, ffmpeg, los fotogramas fijos y las copias WebP |

## El avión: del STL de Fusion a piezas con material

El STL del exterior es un solo sólido sin colores con 39 islas sueltas para 46 cuerpos de Fusion. Cada isla toma el nombre del cuerpo cuyo centro de masas (`propiedades.json`) queda más cerca del centro de su caja, por emparejamiento voraz de menor a mayor distancia (la peor, 0,206 m, es la isla de las dos patas principales, que vienen unidas). Siete cuerpos llegan fundidos con otro y se pintan por caras (`comun.zona`):

* puntas del ala, en azul desde `fin_aleron` (0,95 de la semienvergadura);
* compuerta del paracaídas, la tapa plana del carenado dorsal sobre el contenedor (`abscisa_paracaidas`, `longitud_contenedor`, `diametro_contenedor`);
* morro azul de la góndola, los primeros 0,10 m (valor E de `LEEME_v2.md`);
* ojiva, detrás de `abscisa_helice`, en gris oscuro como en Fusion.

Colores, como en las vistas de Fusion: blanco de pintura brillante (con barniz) en góndola, ala, cola en V, carenado dorsal, carenado del motor, pilón y carenados de rueda; azul `#2F68B0` en flaps, alerones, timones, botalones, mástil, morro, puntas y compuertas; gris oscuro en hélice, ojiva, patas, toma y antenas; neumáticos casi negros; sondas en gris metálico. Luces que emiten: roja a babor (izquierda), verde a estribor (derecha), blanca en cola y anticolisión roja sobre el vértice de la V; cada una con una esfera de brillo para que se vea a tamaño de diapositiva (`dron.luces`).

Corte del paper: se quita la mitad de babor de cada cuerpo (las piezas finas del plano de simetría se dejan enteras) y las pieles abiertas se ven grises por dentro. Los equipos interiores van en su centro de masas de Fusion con las medidas del CSV: batería amarilla, carga útil verde, aviónica morada, paracaídas naranja, controlador rojo (70 × 50 × 30 mm, E de `LEEME_v2.md`) y motor cobre.

## Salidas y diapositiva de cada una

| Diapositiva | Vídeo en bucle (autoplay) | Imagen fija para el PDF |
|:-|:-|:-|
| El dron (portada o diseño) | `giro.mp4`, `giro.webm` (96 fotogramas, 1280 × 800, 4 s) | `dron_heroe.png` (2400 × 1500, alfa); en oscuro `dron_heroe_cristal.png`; en luz suave `dron_heroe_maqueta.png`; `giro_fija.png` es el primer fotograma del giro |
| Misión y volumen de medida | `aproximacion.mp4`, `aproximacion.webm` (render 1920 × 1080, vídeo 1280 × 720, 13 s) | `aproximacion_fija.png` (trayectoria completa); `aproximacion_planta.png` (vista cenital) |
| Marca de agua del dron (R67) | | `planta_BRISA.png` (silueta en un solo tono, alfa), `planta_BRISA.svg` (a escala, en mm, relleno `currentColor`, luces como círculos `#luz_babor`, `#luz_estribor`, `#luz_cola`), `planta_BRISA_luces.png` (solo las luces, mismo encuadre) |
| Transiciones | `transicion_cruce.webm`, `transicion_corrientes.webm`, `transicion_nubes.webm` (con alfa) y sus MP4, a 1280 × 720 | `transicion_*_fija.png` (fotograma central) |

Cada PNG de `presentacion/assets/3d/` tiene su copia `.webp` (calidad 82, con alfa) para la versión ligera. La versión ligera son los `.mp4`, `.webm`, `.webp` y el `.svg`; los PNG son la versión completa.

Renders del paper (Cycles, 96 muestras con eliminación de ruido, fondo transparente con sombra suave sobre un captador de sombras, 2400 × 1350): `cs/modelo3d/v2/vistas/blender_tres_cuartos.png` y `blender_corte.png`.

Las secuencias PNG con alfa están en `giro/`, `aproximacion/` y `transiciones/<nombre>/` (`frame_0001.png` en adelante); no se versionan y se regeneran.

## Decisiones de la escena de aproximación

* Exageración vertical × 3 (`exageracion_vertical`): con la altura real, los 500 m del volumen quedan en una franja fina frente a los 5 km de los tramos. Los rótulos dan la altura real (100, 250, 400 y 500 m, de las macros).
* Separación lateral × 2 (`exageracion_lateral`): las idas y vueltas van a ± 2 × \vRadioViraje del eje y los virajes de 180 grados tienen ese radio exagerado, para que se distingan desde la cámara oblicua.
* Dron × 70 (`escala_dron`): a escala real no se vería.
* Trayectoria: despegue desde la pista hacia la aproximación; ascenso en perfil a \vVelocidadVertical m/s y \vVelocidadCrucero m/s hasta \vTecho m; luego, por nivel de mayor a menor (400, 250 y 100 m), una vuelta y una ida de \vLongitudTramo km con virajes de 180 grados; el cambio de nivel se hace en el viraje del extremo lejano. Al final, aproximación por la senda de 3 grados desde 100 m, aterrizaje y rodadura hasta el punto de despegue.
* Compresión de tiempo: el recorrido se muestra en 12 s; el último segundo cierra el bucle (la estela se borra y el dron gira en tierra al rumbo de despegue).
* Volumen de medida: caja de aristas rojas (un solo acento), con el largo de los tramos más los virajes y el ancho de las idas y vueltas por 1,5.
* Luz de la escena: estilo `escena` (el sol fuerte con el que se ajustaron suelo, pista y edificios); el estilo `maqueta` es ahora una luz suave de estudio para el héroe.

## Tiempos de render (Mac, EEVEE 32 muestras; paper en Cycles con GPU Metal)

Medidos con `python3 producir.py todo` el 14 de diciembre de 2026 (597 s en total, unos 10 minutos); los de Blender incluyen el arranque, que ronda 1 s.

| Salida | Blender | ffmpeg (MP4 y WebM) |
|:-|:-|:-|
| verificar | 1,0 s | |
| heroe (tres estilos, 2400 × 1500) | 5,2 s en total | |
| silueta (PNG, PNG de luces y SVG) | 2,1 s | |
| giro (96 fotogramas, 1280 × 800) | 43,3 s | 0,4 s y 3,3 s |
| aproximacion: fija y planta (1920 × 1080) | 2,5 s y 2,6 s | |
| aproximacion: animación (312 fotogramas, 1920 × 1080) | 390,2 s | unos 5 s |
| cruce, corrientes, nubes (30 fotogramas, 1920 × 1080) | 16,0 s, 11,1 s y 19,3 s | menos de 2,5 s cada una |
| papel: tres cuartos y corte (Cycles, 2400 × 1350) | 43,1 s y 39,8 s | |
| webp (11 copias) | 4,0 s | |

## Límites

* El aeropuerto es esquemático (pista, calle de rodaje, plataforma, edificios y la base del dron en rojo): sus medidas son de escenario y están en `estilos.json`.
* Los rótulos de la escena usan la tipografía por defecto de Blender.
* Las juntas de 2 mm entre ala y mandos se ven en la silueta en planta como trazos finos: son las charnelas reales del modelo.
* La hélice está quieta en todas las salidas (una hélice girando a 24 fotogramas por segundo parpadea).
* Las macros con notación científica (`5{,}2E-7`) no se leen; ningún guion las usa.
