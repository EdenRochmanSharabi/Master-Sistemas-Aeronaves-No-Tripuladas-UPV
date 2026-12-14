# Guía de estilo de las presentaciones del máster

Lenguaje visual de las presentaciones de Eden Rochman Sharabi para el Máster Universitario en Sistemas de Aeronaves no Tripuladas y Tecnologías Asociadas (UPV). Sale de la presentación del Seminario 2 de Seguridad Operacional (evaluación SORA 2.0) y se ha convertido en la plantilla de esta carpeta:

`/Users/edenrochman/Library/Mobile Documents/com~apple~CloudDocs/Universidad de Valencia/Lenguaje Visual/Presentaciones/`

El registro de todas las reglas, cada una con su porqué, está en `../Filosofia/REGLAS.md`. Los colores completos, en `../Colores/`. Los motivos SVG sueltos están en `../SVG/` (la fuente) y copiados en `assets/svg/` (la copia de trabajo que viaja con la plantilla); si se cambia un motivo, se cambia en `../SVG/` y se ejecuta `python3 sincronizar_svg.py`.

## 1. Principios

1. **Identidad UPV sobria y técnica.** Grises de la marca, un único acento rojo y estética de plano técnico: rejilla, cotas, dron en planta.
2. **Cada diapositiva responde a una pregunta.** El antetítulo dice el apartado de la guía del profesor y la pregunta; el título dice la conclusión.
3. **El hilo se ve.** Índice en forma de mapa, «viene de / lleva a» en el pie y notas del orador en todas.
4. **Nada sin explicar.** Toda abreviatura se desarrolla, todo color o marcador tiene leyenda y toda figura cita su fuente.
5. **Una sola fuente de datos.** Los números viven en `VALORES` y las figuras se leen de su carpeta, nunca copiadas.

## 2. Paleta

Colores de la *Guía de comunicación UPV* y los que se han añadido en el trabajo. La lista completa (69 colores con su uso) está en `../Colores/colores.json` y se ve en `../Colores/muestras.html`.

| Nombre (variable) | Código | Uso |
|---|---|---|
| gris (Pantone 431 C, color de la marca) | `#5B6770` | Texto secundario, flechas y texto del mapa, leyendas |
| grisosc (grey-UPV) | `#424A50` | Texto principal, recuadros oscuros, celda seleccionada, insignia |
| grisclaro (grey-light) | `#F1F1F1` | Fondo de la portada |
| grismed (grey-medium) | `#CFCFCF` | Líneas suaves, recuadros claros de esquema |
| fondo de diapositiva | `#F4F4F3` | Fondo de las diapositivas claras |
| rojo (red-dark) | `#D73333` | Acento único: antetítulo, punto separador, viñetas, regla, cota principal, resultado clave |
| rojoosc (red-darkest) | `#A40E0E` | Texto rojo sobre claro |
| rojoclaro (red) | `#E5554F` | Acento en diapositivas «noche» |
| cian | `#0098D0` | Cota secundaria (opuesta al rojo) |
| fg · cv · grb | `#2F68B0` · `#C9861A` · `#A8286A` | Tres capas anidadas (interior, intermedia, exterior) |
| fg · cv · grb sobre «noche» | `#6C9BD6` · `#E8A93F` · `#D05A93` | Las mismas capas en fondo oscuro |
| noche | `#131A21` | Fondo de las diapositivas oscuras |
| aviso · fondo · borde | `#92540C` · `#FFF1C2` · `#FAA500` | Marcas de pendiente |
| luces del dron | `#E5554F` · `#39B77A` · `#FFFFFF` | Babor (roja), estribor (verde) y popa (blancas) |

Reglas de color:

1. Un solo acento (rojo). El cian solo para la cota secundaria.
2. Las capas de color siempre con leyenda.
3. En «noche» se usan las variantes claras (rojoclaro y capas «noche»).
4. Los colores de la plantilla, de `estilo_figuras.py` y de `../Colores/` tienen que coincidir: `python3 ../Colores/generar.py comprobar`.

## 3. Tipografías y tamaños

- **Jost** (sustituto libre de Futura): títulos, texto corrido, cifras «sans».
- **Dosis** (la tipografía libre que cita la guía UPV): antetítulos, etiquetas en mayúsculas, tablas (cabecera), cifras técnicas, pie, rótulos de los SVG.
- Las dos están en `assets/fonts/` (woff2, licencia OFL); no hace falta conexión.

| Elemento | Tipografía | Tamaño y peso |
|---|---|---|
| Título de portada (h1) | Jost | 78 px, 500 |
| Título de diapositiva (h2) | Jost | 60 px, 500, interlineado 1,08 |
| Antetítulo: número y apartado | Dosis | 24 px, 600, mayúsculas, espaciado 0,14 em, rojo |
| Antetítulo: pregunta | Dosis | 26 px, 500, gris |
| Texto (p, li) | Jost | 27 px, interlineado 1,38 |
| Texto pequeño (`.peq`) | Jost | 23 px |
| Etiqueta (`.et`) | Dosis | 21 px, 600, mayúsculas, 0,12 em |
| Tabla: cabecera · celda | Dosis · Jost | 21 px mayúsculas · 24 px |
| Pie de figura | Jost | 20 px, gris; «Fuente:» en negrita |
| Pie de diapositiva | Dosis | 20 px |
| Cifra (`.cifra`) | Dosis | 76 a 124 px, 600 |
| Número grande (`.num-grande`) | Dosis o Jost (`.sans`) | 90 a 170 px |
| Rótulos en SVG · leyendas en SVG | Dosis | 19 a 23 px · 16 a 19 px, gris `#8A949B` |

Números con coma decimal y espacio fino de miles (1 234; 3,2·10⁻⁵). Unidades separadas por espacio (15 m, 56,7 %).

## 4. Rejilla y espaciado

- Diapositiva de **1920 × 1080 px** que se escala a la ventana.
- Márgenes laterales de **120 px**. Cabecera a 70 px del borde superior; cuerpo entre 238 px y 118 px del borde inferior; pie a 38 px del borde inferior, 40 px de alto.
- Separación entre columnas de 34 a 70 px; entre bloques verticales, de 26 a 64 px.
- Tarjetas: relleno 26 × 30 px, radio 6 px, borde de 1 px. Marco «papel» de figura: relleno 10 px, radio 4 px.
- Fondo: rejilla de 60 px a opacidad 0,06 y marcas de borde cada 120 px (más largas cada 600 px).
- Si sobra espacio, se agranda la figura o se separan los bloques; nunca se reduce la letra por debajo de 20 px.

## 5. Fondos y dron

`data-fondo` en cada diapositiva: `rejilla` y, como mucho, un motivo más.

| Valor | Motivo | Cuándo |
|---|---|---|
| `rejilla` | Rejilla técnica y marcas de borde | Siempre (salvo la portada) |
| `rosa` | Rosa de rumbos arriba a la derecha | Lugar, orientación, viento |
| `anillos`, `anillos2`, `anillos3` | Tres capas anidadas en tres posiciones | Volúmenes, zonas, conclusión |
| `trayectoria` | Trazos discontinuos de trayectoria | Diapositivas de vuelo o de tráfico, sobre todo «noche» |
| `ninguno` | Nada | Portada |
| `china` | Franja de grecas y filetes dorados abajo; quita las marcas de borde inferiores | Tema chino (`temas/china/`) |
| `montes` | Tres planos de montañas opacas, altas | Cierres, índices y diapositivas con poco contenido abajo |
| `lomas` | Los mismos planos, más bajos | Diapositivas con contenido hasta abajo |

Atributos adicionales de fondo (de atrás a delante en el orden de dibujo):

| Atributo | Formato | Qué dibuja |
|---|---|---|
| `data-olas` | `x y ancho alto` | Olas (青海波); con alto mayor de 600 px, muy suaves, por toda la diapositiva |
| `data-sol` | `x y radio` | Sol rojo con aro dorado, que puede asomar por detrás de una colina |
| `data-nube` | `x y escala giro` | Nube auspiciosa opaca; siempre arriba |
| `data-hz` | `carácter@x,y,tamaño` | Carácter enorme de fondo, cortado por el borde |
| `data-enjambre` | `x y` | Cinco drones en planta que vuelan por delante de las montañas |
| `data-sello` | `carácter carácter` | Sello rojo arriba a la derecha del antetítulo |

`data-dron="x y escala giro"` coloca el protagonista en planta como marca de agua (opacidad 0,12 en claro y 0,15 en «noche»). Por defecto es el dron, pero es un recurso adaptable y opcional: puede ser la aeronave del trabajo, otro objeto o ninguno (R67):

- Centro fuera o en el borde de la diapositiva, en una esquina o a media altura de un lateral, para que se vea recortado. Ejemplos: `1990 120 .8 40`, `-80 1040 .6 -20`, `1700 1100 1.25 -25`.
- Escala de 0,55 a 1,25; giro libre.
- En diapositivas consecutivas se alterna el lado.
- Nunca debajo del texto principal. Si molesta, se mueve.
- Las luces de navegación del dron se conservan siempre.

## 6. Componentes y cuándo usarlos

Todos están en `plantilla.html` con un ejemplo.

| Componente | Clase o atributo | Cuándo |
|---|---|---|
| Portada | `section.portada` | Siempre la primera. Marca UPV, máster, asignatura, título, subtítulo y autor. Sin fecha ni nombre de la actividad salvo que se pida |
| Índice-mapa | `#mapa` + objeto `MAPA` | Siempre la segunda. Recuadros por apartado con flechas de dependencia; cada recuadro enlaza con su diapositiva |
| Cabecera | `.cab > .kicker + h2` | En todas menos la portada. Número de la guía · pregunta, y título con la conclusión |
| Bloques con regla | `.regla` | Tres ideas paralelas en columnas |
| Tarjeta | `.tarjeta` (+ `.et.acento`) | Resultado con explicación; con `border-top` de color si se enlaza con una capa |
| Lista | `ul.lista` | Hasta cinco puntos cortos; la viñeta es una raya roja gráfica |
| Tabla | `table.t` (+ `td.sel`, `td.alt`, `.compacta`) | Datos tabulados o una tabla de la norma con la celda propia resaltada |
| Píldora | `.chip` (+ `.sw` muestra de color) | Leyenda compacta, cita de la tabla de origen |
| Recuadro de claves | `.claves` (+ `dt.propia`) | Abreviaturas de la diapositiva; las propias en rojo |
| Figura | `figure.fig > .papel > img` + `figcaption` | Figuras de matplotlib o imágenes, siempre con pie y «Fuente:» |
| Cifra | `.cifra` | Un número que hay que recordar, con unidad y fuente debajo |
| Número grande · insignia | `.num-grande` · `.badge` | Resultado final (ecuación de la conclusión) |
| Rejilla de estados | `.celdas > .c-M/.c-L/.c-O` | Muchos elementos con tres estados (p. ej. los 24 OSO) |
| Esquema SVG | `<svg>` dibujado en el script | Cadenas, perfiles, líneas de tiempo, dron con cotas |
| Galería | `.galeria` | Tres figuras por fila en un anexo, numeradas con letra (Fig. A-a) |
| Anexo de tarjetas | `.anx3` | Resumen de un documento largo en seis tarjetas |
| Referencias | `.refs` | Última diapositiva, en dos columnas por tipo de fuente |
| Pendiente | `data-pendiente` + `data-disparador` | Afirmación o figura que aún hay que confirmar |
| Valor | `<span data-valor="clave">` | Cualquier número que pueda cambiar |

### Diapositivas «noche»

`class="slide noche"`: fondo oscuro con degradado, texto claro y acento `#E5554F`. Para momentos clave: el objeto de la operación, el riesgo en el aire, la síntesis y la conclusión. No más de una de cada tres diapositivas y nunca dos seguidas salvo que cuenten una misma parte.

## 7. Figuras

- Se dibujan con `estilo_figuras.py` (copia del estilo del SORA): `aplicar_estilo()`, paleta `C` y `SERIE`, coma decimal y `guardar(fig, ruta)`, que comprueba los solapes de texto, cambia las rayas por guion corto y guarda a 200 ppp. Ejemplo completo en `figura_ejemplo.py`.
- `guardar()` imprime los solapes: textos que se pisan, fuera de la figura, fuera del eje o tapados por la leyenda. Hay que dejarlo en 0.
- Título dentro de la figura, en minúscula inicial y sin punto; si los datos son de ejemplo o provisionales, se dice en el título.
- Leyenda que explica **cada** color, marcador, línea, número y símbolo. Lo que no quepa en la leyenda va en el pie.
- En la diapositiva, la figura va en el marco «papel» (blanco con borde) y con pie: qué muestra, qué significa cada color o línea que no esté en la leyenda y **Fuente:** al final.
- Las figuras se enlazan desde su carpeta (`figuras/` o `../figuras/`), nunca se copian: así no se desactualizan.
- Figuras de anexo numeradas con la letra del anexo y una minúscula (Fig. A-a, A-b...).

## 8. Esquemas SVG

- Dibujados en el script de la plantilla con la función `el()`; texto en Dosis.
- Los motivos sueltos (dron, dron con cotas, flechas, fondos, iconos, nodos del mapa) están en `assets/svg/` con su índice (`assets/svg/INDICE.md`); se pueden usar como `<img src="assets/svg/dron.svg">` o copiar su contenido en un `<svg>`.
- Biblioteca de dibujos en `assets/svg/drones/` (19 drones reales), `assets/svg/sistemas/` (sistemas del UAS, personas, esquemas y espacio aéreo) y `assets/svg/aeronaves/` (tripuladas); cada carpeta con su `INDICE.md`. Drones y aeronaves están a escala real (1 unidad = 1 mm) con medidas publicadas; lo estimado se marca con «≈» (REGLAS.md, R45).
- Recuadros oscuros (`#424A50`) para inicio y final, claros (blanco con borde `#CFCFCF`) para los pasos intermedios.
- Flechas con las puntas `#flecha` (gris), `#flechaR` (roja), `#flechaT` (cian) y `#flechaN` (clara, sobre «noche»).
- **Cota principal en rojo y secundaria en cian**, más gruesa (2,4 px). Rótulos sobre líneas con halo del color del fondo (`paint-order: stroke`).
- Leyenda debajo o al lado, en Dosis de 16 a 19 px y gris `#8A949B`, que explique todo lo que se ve.

## 9. Navegación

| Tecla o gesto | Acción |
|---|---|
| → · espacio · AvPág · clic en los dos tercios derechos | Siguiente |
| ← · Mayús + espacio · RePág · clic en el tercio izquierdo | Anterior |
| Inicio · Fin | Primera · última |
| N | Notas del orador en pantalla |
| P | Panel de pendientes |
| G | Versión guion (diapositivas en pequeño con sus notas) |
| Esc | Cierra notas y panel |

URL: `#3` o `#identificador` para ir a una diapositiva; `?guion`, `?notas`, `?pendientes` y `?captura` (sin transiciones).

El pie de cada diapositiva lleva el logo reducido, «← viene de nn Nombre» y «lleva a nn Nombre →», y el contador «nn / total» del hilo principal o «Anexo A · nn».

## 10. Reglas de redacción y contenido

1. **Sin rayas ni dobles guiones.** Nunca «—», «–» ni «--» en los textos. El guion «-» solo va pegado entre dos palabras o términos: compuestos, identificadores oficiales (STS-01, ARC-b, UAS.STS-01.020) y rangos (10-33 m, P25-P75). Nunca como separador: ni « - » con espacios, ni al inicio de un texto, ni para introducir una explicación. Para separar se usan el punto medio «·», los dos puntos, la coma o el paréntesis. Las líneas gráficas (viñetas de lista, reglas, filetes) no son rayas y se conservan.
2. **Ninguna mención a las herramientas de redacción empleadas**, ni en las diapositivas ni en las notas ni en los metadatos.
3. **Nada que suene a texto generado:** sin frases hechas, sin «no es X, sino Y», sin dos puntos de efecto, sin listas simétricas de relleno ni adornos. Español técnico y llano, como lo escribe un estudiante de ingeniería.
4. **Abreviaturas desarrolladas en su primer uso:** nombre completo y abreviatura entre paréntesis, en la diapositiva y en las notas. Las etiquetas **propias** (criterios C1 a C3, versiones v1 a v3, casos...) se explican y se distinguen de las oficiales (recuadro de claves, «criterio propio», color rojo en las claves).
5. **Toda figura y todo esquema explican cada marcador, número, color o símbolo** en la leyenda o el pie.
6. **Ninguna figura muestra información desactualizada.** Si cambia un valor, se regeneran las figuras que lo muestran y se revisan títulos, leyendas y anotaciones.
7. **Antetítulos con la numeración de la guía del profesor** («1.3 · Modelo semántico»), aunque la guía se salte números. Los nodos del mapa llevan el mismo número.
8. **Un «lleva a» que construya la narrativa:** cada diapositiva dice a dónde lleva y su nota termina con la frase que enlaza con esa diapositiva.
9. **Notas del orador en cada diapositiva**, escritas para decirse en voz alta.
10. **Comprobar cada diapositiva con capturas:** sin desbordes, sin texto que invada el pie, sin errores de consola (`capturas.py`), y mirar las capturas una a una.
11. **Una única fuente de valores:** `VALORES` en el HTML, copiado del archivo de valores del proyecto si lo hay (p. ej. `datos/valores_vigentes.json`).
12. **Anexos con las mismas letras que el informe** si hay informe. Las discrepancias con la guía de clase van en el penúltimo anexo y las referencias, en el último. El cuerpo no menciona la guía: si la guía y la documentación oficial no coinciden, se sigue la oficial y la diferencia se anota en el anexo de discrepancias.
13. **Entregables en `final/` y `final/draft/`, y commit y push de cada versión** (REGLAS.md R60): PDF de la presentación, guion y HTML autónomo se copian a las dos carpetas después de cada exportación.
14. **Portada sin fecha ni nombre de la actividad** («Seminario 2») salvo que se pida (`CONFIG.fecha`).
15. **Autor:** Eden Rochman Sharabi. **Universidad:** Universitat Politècnica de València. **Máster:** Máster Universitario en Sistemas de Aeronaves no Tripuladas y Tecnologías Asociadas.
16. **El dron en planta no es fijo (R67):** la marca de agua del protagonista en planta se adapta al asunto de cada presentación o se omite. Si es una aeronave, a escala real y con sus luces de navegación.
17. **Nada interactivo (R68):** las animaciones y los modelos 3D se reproducen solos al entrar en la diapositiva (vídeo en bucle sin controles) y se navega solo con avanzar y retroceder; cada animación lleva su fotograma estático para el PDF.

## 11. Flujo de trabajo

1. **Copiar la plantilla** a la carpeta del trabajo, p. ej. `Asignatura/Trabajo/presentacion/`, y renombrar `plantilla.html` a `index.html`. Si las figuras del trabajo están en `Trabajo/figuras/`, se enlazan como `../figuras/nombre.png`.
2. **Editar:** `CONFIG` (portada), `VALORES` (números), `MAPA` (índice) y las diapositivas. Borrar las de ejemplo que no se usen y actualizar la cadena `data-viene`/`data-lleva`.
3. **Capturas y revisión:**
   ```
   ~/.venvs/sora-pdf/bin/python capturas.py            # todas; o con números: capturas.py 3 8
   ~/.venvs/sora-pdf/bin/python capturas.py panel notas guion
   ```
   Tiene que terminar con «sin errores de consola, sin desbordes...». Después se miran las capturas de `capturas/` una a una.
4. **Exportar PDF y guion:**
   ```
   ~/.venvs/sora-pdf/bin/python exportar_pdf.py        # presentacion.pdf y guion.pdf
   ~/.venvs/sora-pdf/bin/python exportar_pdf.py pendientes   # lista de pendientes en Markdown
   ```
5. **HTML autónomo** (un solo archivo para enviar):
   ```
   python3 generar_autonomo.py                         # presentacion_autonoma.html (figuras en WebP)
   python3 generar_autonomo.py png                     # con las PNG originales
   ```
6. **Copiar los entregables** a `final/` y `final/draft/` del trabajo.

Entornos: `~/.venvs/sora-pdf` tiene Playwright y Chromium (para `capturas.py` y `exportar_pdf.py`); `generar_autonomo.py` usa el `python3` del sistema con Pillow, y `figura_ejemplo.py` y `estilo_figuras.py`, el `python3` del sistema con matplotlib. Sin Playwright, el PDF se puede sacar desde Chrome: Imprimir, «Guardar como PDF», márgenes «Ninguno» y «Gráficos de fondo» activado (para el guion, abrir `index.html?guion`).

## 12. Lista de comprobación antes de entregar

- [ ] `capturas.py` sin problemas y capturas revisadas a ojo.
- [ ] Ningún valor ni afirmación pendiente (tecla P vacía) o, si queda alguno, a sabiendas.
- [ ] Todas las abreviaturas desarrolladas en su primer uso; claves del mapa al día.
- [ ] Figuras regeneradas con los valores vigentes y 0 solapes en `guardar()`.
- [ ] Antetítulos con la numeración de la guía; anexos con las letras del informe.
- [ ] Sin «—», «–», «--» ni guiones separadores; sin menciones a las herramientas de redacción.
- [ ] PDF, guion y HTML autónomo reexportados y copiados a `final/` y `final/draft/`.

## 13. Temas: adaptar el lenguaje a cada presentación

La plantilla genérica es el punto de partida, no el resultado. Cada trabajo nuevo se adapta a su asunto (REGLAS.md §7, R46 a R59):

1. **Elegir un tema** a partir del asunto: país, aeronave, infraestructura... Paleta propia (`../Colores/colores.json`, grupo del tema), motivos propios (`../SVG/<tema>/`) y, si procede, un alfabeto o símbolo del lugar.
2. **Guardarlo en `temas/<tema>/`:** `tema_<tema>.css` (variables y piel), `fondos.js` (los fondos que añade), herramientas y su `LEEME.md`. El primero es `temas/china/`.
3. **Variar el fondo** entre diapositivas seguidas (R48) y construir la profundidad por capas (R49): cada diapositiva con una composición distinta y revisada en captura.
4. **Probar y afinar en pantalla:** nada se pisa (R50), nubes arriba (R51), sin adornos sin sentido (R52).
5. **Mantener lo común:** cotas rojo y cian, hilo viene/lleva, notas, `VALORES`, anexos, referencias y reglas de redacción. El protagonista en planta (con luces si es una aeronave) se adapta al asunto o se omite (R67).

Ejemplo completo: `UAS Airspace Managment/04_Mis_seminarios/S3_China_UTM/presentacion/index.html`.

Temas hechos: `temas/china/` y `temas/espana/` (piel, motivos 2D y piezas 3D de Blender; ver su `LEEME.md`). Cada tema añade sus atributos `data-*` de fondo; el de España incluye `data-pieza` para apilar capas 3D.

**Longitud:** como máximo 10 diapositivas en total, con portada, índice y referencias (REGLAS.md R65). Un artículo, una pregunta o un indicador por diapositiva; si hay más, se agrupan.
