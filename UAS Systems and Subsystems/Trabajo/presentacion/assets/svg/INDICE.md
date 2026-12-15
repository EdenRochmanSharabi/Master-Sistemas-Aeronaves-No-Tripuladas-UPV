# Motivos SVG

La fuente de estos archivos es `Lenguaje Visual/SVG/`. `Lenguaje Visual/Presentaciones/assets/svg/` es una copia de trabajo para que cada presentación nueva los tenga a mano; se actualiza con `python3 Presentaciones/sincronizar_svg.py`. Las rutas relativas de este índice (`../Presentaciones/`, `../Colores/`) se refieren a la carpeta fuente.

Motivos gráficos de la presentación SORA 2.0 (Seminario 2, `presentacion/index.html`) como archivos .svg independientes y válidos. En la plantilla (`../Presentaciones/plantilla.html`) el dron, el rotor y las flechas son símbolos del bloque `<defs>` del principio, y los fondos se dibujan en el script según `data-fondo` y `data-dron`. Colores: `../Colores/`.

Los archivos que usan el dron llevan dentro los símbolos `rotor` y `dron`. Unidades del dron: milímetros, con el centro en (0, 0). Todos los textos en Dosis (con alternativas genéricas).

**Drones reales a escala** (planta, lateral y cotas en mm, más hojas de comparación de tamaños): ver [`drones/INDICE.md`](drones/INDICE.md).

**Sistemas del UAS** (estación de control, enlace C2 y C3, GNSS y RTK, Remote ID, ADS-B, paracaídas y FTS, energía, dock, meteorología, cargas de pago, DAA, lanzamiento y recuperación, personas, esquemas VLOS, EVLOS y BVLOS, volumen operacional y pictogramas de espacio aéreo): ver [`sistemas/INDICE.md`](sistemas/INDICE.md).

**Aeronaves tripuladas a escala** (avionetas, regionales, comerciales, helicópteros HEMS y SAR, planeador, ultraligero, parapente, paramotor, globo, reactor militar y Canadair, con hojas de comparación): ver [`aeronaves/INDICE.md`](aeronaves/INDICE.md).

**Tema chino** (nubes, grecas, olas, montañas de tinta, sol, enjambre de drones, torre 5G, ciudad, sellos y caracteres convertidos a trazados): ver [`china/INDICE.md`](china/INDICE.md).

| Miniatura | Archivo | viewBox | Uso | Dónde aparece en la presentación del SORA |
|---|---|---|---|---|
| ![](dron.svg) | `dron.svg` | -640 -640 1280 1280 | Dron cuadricóptero en planta (DJI M350), trazo gris `#5B6770`, luces de navegación roja (babor), verde (estribor) y blancas (popa). Marca de agua de fondo | Todas las diapositivas claras, recortado en un borde (`data-dron`, opacidad 0,12) |
| ![](dron_noche.svg) | `dron_noche.svg` | -640 -640 1280 1280 | El mismo dron con trazo `#9FB4C7` para fondo oscuro (aquí con fondo «noche» de muestra) | Diapositivas «noche» (3, 8, 9 y 17), opacidad 0,15 |
| ![](dron_portada.svg) | `dron_portada.svg` | -640 -640 1280 1280 | El mismo dron con trazo `#C9D6E2` | Portada, panel derecho, opacidad 0,6 |
| ![](dron_cotas.svg) | `dron_cotas.svg` | 0 0 560 600 | Dron técnico con cota principal roja (de punta a punta de hélice) y secundaria cian (entre ejes de motores) y su leyenda | Diapositiva 5 (dron y tripulación): dimensión característica 1,43 m y 895 mm |
| ![](rotor.svg) | `rotor.svg` | -310 -310 620 620 | Rotor: disco de hélice, pala doble, buje y flecha de giro. Pieza del dron | Dentro del dron (cuatro rotores girados) |
| ![](flechas.svg) | `flechas.svg` | 0 0 640 200 | Las cuatro puntas de flecha con su uso | Mapa (2), cadena del GRC (7), ARC (8), perfil (9), dron técnico (5) |
| ![](flecha.svg) | `flecha.svg` | 0 0 10 10 | Punta gris `#5B6770` (`marker#flecha`): flujo, «alimenta a» | Aristas del mapa y de la cadena del GRC |
| ![](flechaR.svg) | `flechaR.svg` | 0 0 10 10 | Punta roja `#D73333` (`marker#flechaR`): cota principal, cambio de estado, bucle | Bucle de rediseño del mapa, ARC-c a ARC-b, descenso ante tráfico, cota roja |
| ![](flechaT.svg) | `flechaT.svg` | 0 0 10 10 | Punta cian `#0098D0` (`marker#flechaT`): cota secundaria | Cota entre ejes de motores (5) |
| ![](flechaN.svg) | `flechaN.svg` | 0 0 10 10 | Punta clara `#A9B5BF` (`marker#flechaN`): flujo sobre «noche» | Reservada para esquemas en diapositivas oscuras |
| ![](punto_separador.svg) | `punto_separador.svg` | 0 0 8 8 | Punto rojo del antetítulo (número · pregunta). En la plantilla es CSS (`.kicker .sep`) | Todas las cabeceras |
| ![](fondo_rejilla.svg) | `fondo_rejilla.svg` | 0 0 1920 1080 | Rejilla técnica de 60 px (opacidad 0,06) y marcas de borde cada 120 px, más largas cada 600 px | Todas menos la portada (`data-fondo="rejilla"`) |
| ![](fondo_rosa_rumbos.svg) | `fondo_rosa_rumbos.svg` | 0 0 200 200 | Rosa de rumbos con marcas cada 10°, 30° y 90° y el norte. En la diapositiva, centro en (1800, 150) | Diapositiva 4, el lugar (`rosa`) |
| ![](fondo_anillos.svg) | `fondo_anillos.svg` | 0 0 680 260 | Tres capas anidadas: interior azul (FG), intermedia ámbar (CV) y exterior magenta (GRB), sobre claro | Diapositivas 6 y 13 (`anillos`, `anillos2`) |
| ![](fondo_anillos_noche.svg) | `fondo_anillos_noche.svg` | 0 0 680 260 | Las mismas capas con los colores para «noche» | Conclusión (`anillos3`) y portada |
| ![](fondo_trayectoria.svg) | `fondo_trayectoria.svg` | 0 0 1920 1080 | Trayectorias discontinuas: una en el color de acento y otra gris (aquí sobre «noche») | Diapositivas 3, 8 y 14 (`trayectoria`) |
| ![](portada_panel.svg) | `portada_panel.svg` | 0 0 840 1080 | Panel derecho de la portada: degradado oscuro, rejilla de 48 px, tres capas con el edificio y la pasada de inspección, y el dron | Portada (1) |
| ![](nodos_mapa.svg) | `nodos_mapa.svg` | 0 0 700 300 | Los seis tipos de recuadro del índice-mapa: paso, otro carril, resultado clave, evidencia propia, documento y bucle | Índice-mapa (2) |
| ![](icono_helicoptero.svg) | `icono_helicoptero.svg` | 0 0 170 80 | Helicóptero de perfil (aeronave tripulada) con su luz roja | Perfil de la mitigación táctica (9) |
| ![](icono_persona.svg) | `icono_persona.svg` | 0 0 40 46 | Persona de perfil (piloto u observador) | Perfil de la mitigación táctica (9) |
| ![](icono_sector.svg) | `icono_sector.svg` | 0 0 48 48 | Persona de tierra en su sector (círculo con la orientación, aquí «NE») | Esquema de la tripulación (5) |
| ![](icono_referencias.svg) | `icono_referencias.svg` | 0 0 52 24 | Puntos de una escala: rojo (referencia externa) y azul (origen) | Escala de distancias aeronáuticas (4) |
| ![](logos/marca_UPV_principal_color.svg) | `logos/marca_UPV_principal_color.svg` | del archivo oficial | Marca principal de la UPV | Portada |
| ![](logos/marca_UPV_espacio_reducido.svg) | `logos/marca_UPV_espacio_reducido.svg` | del archivo oficial | Marca reducida de la UPV (en «noche» se pinta en blanco con un filtro CSS) | Pie de todas las diapositivas |

Notas:

- Los logos son los archivos oficiales de la UPV (`archivos_MARCA_UPV.zip`); no se modifican.
- Las luces de navegación del dron se conservan en todas las variantes.
- Si se cambia el dibujo del dron, hay que cambiarlo en el `<symbol id="dron">` de `plantilla.html` y en estos archivos.

**Catálogo visual:** abre [`catalogo.html`](catalogo.html) en el navegador para ver todos los dibujos con su nombre de archivo.
