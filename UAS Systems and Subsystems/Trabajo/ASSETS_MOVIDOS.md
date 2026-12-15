# Assets movidos a Lenguaje Visual (15-12-2026)

Los assets reutilizables del tema campo ya no están en este trabajo. Se guardan solo en la biblioteca del lenguaje visual:

`Universidad de Valencia/Lenguaje Visual/Presentaciones/temas/campo/`

| Antes, en este trabajo | Ahora, en Lenguaje Visual |
|---|---|
| `presentacion/temas/campo/tema_campo.css`, `fondos.js`, `movimiento.js`, `tour.js` | `Presentaciones/temas/campo/` |
| `presentacion/figuras/3d/*` (17 piezas: PNG y MP4) | `Presentaciones/temas/campo/3d/imagenes/` |
| `presentacion/figuras/tour_general_3840.webp` | `Presentaciones/temas/campo/3d/imagenes/` |

El trabajo los enlaza con rutas relativas (`../../../Lenguaje Visual/...` desde `presentacion/` y `latex/`; `../../Lenguaje Visual/...` desde la raíz en `presentacion/3d/datos_3d.json`), así que funciona mientras las dos carpetas sigan juntas en `Universidad de Valencia/`. Archivos que apuntan allí: `presentacion/Grupo1_CasoD_presentacion.html`, `presentacion/valores_desde_latex.py`, `latex/portada.tex`, `presentacion/3d/datos_3d.json`, `presentacion/3d/blender/tour.py` y `presentacion/3d/tour_puntos.json`.

En una copia del repositorio sin la carpeta Lenguaje Visual al lado, `Grupo1_CasoD_presentacion.html` se abre sin el tema ni las piezas 3D. Para presentar o enviar se usan el PDF y `presentacion_autonoma.html` de `final/`, que llevan todo incrustado.

`presentacion/3d/` (generadores de Blender y cálculos) sigue aquí: es código del trabajo y escribe sus resultados directamente en Lenguaje Visual.
