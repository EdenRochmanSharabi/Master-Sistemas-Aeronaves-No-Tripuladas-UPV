# Tema «aire» (carta aeronáutica)

Piel y motivos para presentaciones sobre aeronaves, meteorología y espacio aéreo: el papel claro y frío de una carta aeronáutica, con retícula de cruces, marco con escala alterna, líneas de corriente, el perfil alar de la aeronave, curvas de nivel, la senda de aproximación con los niveles de medida, barbas de viento y la planta de la aeronave como marca de agua (R67). Primera aplicación: CS-BRISA (Configuración de Aeronaves no Tripuladas UAS).

Se conserva lo común de la plantilla: cotas rojo `#D73333` (principal) y cian `#0098D0` (secundaria), hilo viene/lleva, notas del orador, Jost y Dosis, gris UPV `#5B6770`. El azul `#2F68B0` queda para el avión (renders de Blender); ningún motivo del tema lo usa.

| Archivo | Qué es |
|:-|:-|
| `tema_aire.css` | Variables y piel: fondo de carta claro y noche, separador del antetítulo en triángulo (punto de notificación obligatorio), tarjetas con regla roja corta, colores de las curvas de nivel (`--iso1` a `--iso3`) |
| `fondos.js` | `fondosAire({s, svg, defs, i, el})`: dibuja los motivos de cada diapositiva a partir de sus atributos `data-*` |
| `motivos.json` | Todos los números de los dibujos (pasos, opacidades, trazos, coeficientes del perfil NACA de 4 cifras, símbolo de viento de la OMM). `datos/preparar_datos.py` lo copia a `datos/datos.js` como `MOTIVOS` (el navegador no lee JSON desde `file://`) |

Necesita en la página `VALORES` (para el perfil, los niveles y la ráfaga), `PLANTA` (planta de la aeronave: `viewBox`, trazados y luces, sacada del SVG de Blender) y `MOTIVOS`, y un `<defs id="simbolos">` donde crea el símbolo `#brisa`.

## Atributos

Capas de atrás a delante (R49): retícula y marco, corrientes, perfil, curvas de nivel, senda, rosa, barbas, planta.

| Atributo | Formato | Qué dibuja |
|:-|:-|:-|
| `data-fondo="carta"` | | Cruces de retícula cada 120 px y marco con escala alterna blanca y negra, como el borde de una carta. Sustituye a `rejilla` y a las marcas de borde de la plantilla |
| `data-corrientes` | `y alto n` | `n` líneas de corriente onduladas en una franja horizontal |
| `data-perfil` | `x y cuerda giro` | El perfil del ala (NACA de 4 cifras con la curvatura, su posición y el espesor de `VALORES`), opaco, con líneas de corriente que lo rodean y la cuerda discontinua |
| `data-isolineas` | `desplazamiento` | Tres planos opacos de curvas de nivel abajo, con curvas interiores punteadas (como `lomas`) |
| `data-senda` | `x y largo` | Perfil de aproximación: suelo, senda de 3 grados (escala vertical exagerada) y los niveles de medida rotulados desde `VALORES` |
| `data-rosa` | `x y radio` | Rosa de rumbos con aguja |
| `data-barbas` | `x y dir; ...` | Barbas de viento de la OMM con la ráfaga de diseño (`VALORES.RafagaVc`) en nudos |
| `data-brisa` | `x y escala giro` | Planta de la aeronave a escala (1 unidad = 1 mm) como marca de agua, con sus luces de navegación |

## Composiciones usadas en CS-BRISA (R48: cada diapositiva distinta)

Portada: panel noche con retícula, corrientes, rosa, planta con luces y el render héroe. Misión: carta y curvas de nivel con la planta pequeña. Aeronave: carta y rosa junto a la planta acotada. Optimización: carta y perfil alar con corrientes. CS: carta limpia. Ráfaga (noche): franja de corrientes arriba, barbas abajo y la transición de corrientes de Blender al entrar. Energía y mantenimiento: carta limpia. Cierre (noche): corrientes y planta grande con luces.

## Piezas 3D (Blender, `presentacion/blender/`)

Render héroe (estilos `upv`, `maqueta`, `cristal`), giro en bucle, aproximación animada con su volumen de medida, planta a escala con luces (`planta_BRISA.svg`) y tres transiciones (`cruce`, `corrientes`, `nubes`). En la presentación se usan el héroe `cristal` (portada y cierre), el giro, la aproximación y la transición `corrientes`.
