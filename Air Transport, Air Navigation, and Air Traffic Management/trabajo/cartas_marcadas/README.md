# Cartas AIP con la ruta marcada (LEMD 36R -> LLBG 21, B738)

Copias en PDF de la página 1 de cada carta oficial (vector, sin alterar) con la ruta
calculada por el código de `matlab/` dibujada encima en rojo (línea 1,2 pt, un círculo
por fijo). Las coordenadas se leen directamente de `matlab/out/*.xlsx`: la línea pasa por
todas las filas de la tabla, incluidos los puntos auxiliares de los virajes de paso
(`FIJO-k`/`FIJO+k`, cada 5°: SID MD048, MD049, MD922; llegada KONFO, VETEK, BAGAG, PITAT, DIVLA; ILS 21 HADAS; RNP Y VATAT),
el arco RF (ARC1-ARC5) y el viraje de la frustrada (MAT1-MATEND). Los círculos solo van en
los fijos (no en los auxiliares); en un viraje de paso el círculo se dibuja en la posición
del fijo publicado (`fijo de carta` de la descripción), no en el punto medio del arco, por
lo que la línea roja corta la esquina junto al símbolo de la carta.

Cada PDF lleva una segunda página: la tabla de codificación de la carta original (sin
alterar) con las filas que usa el trabajo en amarillo semitransparente y una etiqueta roja
junto al título de la sección:

| PDF | Página 2 (página de la carta original) | Filas marcadas |
|---|---|---|
| `SID_7_NANDO3R_marcada.pdf` | SID 7, p. 4 | NANDO3R 001-007 |
| `LLBG_STAR_AMMOS1B_marcada.pdf` | STAR 21-26, p. 2 | AMMOS1B STAR: ZUKKO ... TADOV (8 filas) |
| `LLBG_IAC_ILS21_marcada.pdf` | IAC 21-4, p. 2 | ILS RWY 21 (from TADOV): TADOV ... THR21; frustrada: CA y DF GEMDA |
| `LLBG_IAC_RNPY21_marcada.pdf` | IAC RNPY21, p. 2 | RNP Y RWY 21 (FROM TADOV): TADOV ... THR21 (incluida la fila RF de BG216); frustrada: CA y DF GEMDA |

La fila HM GEMDA (espera) no se marca: la ruta del trabajo termina en GEMDA. La frustrada
de la RNP Y es la misma que la de la ILS 21 (CA 1000 ft, DF GEMDA) y se comprueba con
`FRUSTRADA-ILS21.xlsx`. Las filas se localizan sin coordenadas a mano (`marcar_tablas.m`):
el título de la sección y la primera columna de cada fila salen de `pdftotext -bbox-layout`;
los límites de cada fila, de las rayas horizontales de la tabla en el render a 200 dpi; se
toman filas mientras sigan contiguas (o hasta el máximo indicado, 2 en las frustradas). El
build se detiene si una fila marcada no contiene un fijo de la ruta (`matlab/out/*.xlsx`) o
si un fijo de la ruta no queda en ninguna fila marcada; `build/calibracion.txt` lista el
texto de cada fila marcada.

| PDF | Carta original | Qué se marca (página 1) |
|---|---|---|
| `SID_7_NANDO3R_marcada.pdf` | `cartas/LEMD/SID_7.pdf` | SID NANDO3R: DER 36R, CA2500 (punto calculado, etiqueta "CA 2500 ft"), MD047, MD048, MD049, MD824, MD922, NANDO; también en el recuadro de detalle "NANDO3R, PINAR4R, RBO4R, VTB2R" (DER 36R, CA2500, MD047, MD048, MD049 y el tramo hacia MD824) |
| `LLBG_STAR_AMMOS1B_marcada.pdf` | `cartas/LLBG/LL_AD_2_LLBG_STAR-21-26-1_V2_en.pdf` | STAR AMMOS1B completa (`LLEGADA-AMMOS1B.xlsx`, todas las filas): ZUKKO, KONFO, AMMOS, VETEK, BAGAG, PITAT, DIVLA, TADOV (IAF) |
| `LLBG_IAC_ILS21_marcada.pdf` | `cartas/LLBG/LL_AD_2_LLBG_IAC_21-4_V3_en.pdf` | ILS 21 desde TADOV (`APR-ILS21.xlsx`, todas las filas): TADOV -> BETYO -> HADAS (viraje de paso) -> GALGA -> BG074 -> THR21; frustrada (`FRUSTRADA-ILS21.xlsx`): THR21 -> CA1000 ("CA 1000 ft", cae sobre la marca "1 000" de la carta) -> viraje izq. -> GEMDA. La carta dibuja el viraje más abierto (esquemático) |
| `LLBG_IAC_RNPY21_marcada.pdf` | `cartas/LLBG/LL_AD_2_LLBG_IAC_RNPY21_en.pdf` | RNP Y 21 desde TADOV (`APR-RNPY21.xlsx`, todas las filas): TADOV -> VATAT (viraje de paso) -> NAMIM -> BG217 -> arco RF (centro BG999, r = 2,55 NM; puntos ARC1-ARC5 cada 5° de `APR-RNPY21.xlsx`) -> BG216 -> THR21 |

## Método de calibración (las cartas no tienen georreferencia)

1. `pdftoppm` renderiza la página a 200 dpi y `pdftotext -bbox-layout` da la posición de
   las etiquetas de la retícula (dd°mm'). En la SID el texto de las etiquetas sale
   corrupto, así que sus posiciones están medidas a mano en `calibrar_marcar.m`.
2. MATLAB detecta cada línea de la retícula en la imagen (perfil transversal promediado por
   segmentos de 20 bp, filtro de línea fina, ajuste polinómico robusto) y calcula las
   intersecciones meridiano x paralelo.
3. Con esas intersecciones se ajusta por mínimos cuadrados un polinomio de 2.º orden
   lat/lon -> (x, y) de página (recoge la convergencia de meridianos y la curvatura de los
   paralelos de la proyección cónica; en la SID, A3 a 1:1 000 000, un afín simple se
   desviaría ~2 mm).
4. Recuadro de la SID ("NANDO3R, PINAR4R, RBO4R, VTB2R", ~1:500 000, otra escala y origen dentro de la misma página): no tiene retícula, así que se calibra con los símbolos de sus fijos MD047, MD048 y MD049. `calibrar_marcar.m` afina el centro de cada símbolo sobre la imagen (máximo de oscuridad sobre el anillo) y ajusta una semejanza (traslación, giro, escala; 6 ecuaciones, 4 parámetros); residuo 0,01-0,03 mm. La ruta se dibuja ahí recortada al recuadro.
5. TikZ dibuja la ruta sobre la carta incluida como PDF vectorial (`pdflatex`).

RMS del ajuste en las intersecciones de la retícula (1 bp = 0,353 mm); `calibracion.txt`
tiene el detalle por línea:

| Carta | Líneas usadas | Intersecciones | RMS ajuste | RMS leave-one-out |
|---|---|---|---|---|
| SID 7 | 8 meridianos x 5 paralelos (incluye las de 30' sin etiqueta) | 40 | 0,01 mm (máx 0,02) | 0,01 mm |
| STAR 21-26 | 2 paralelos x 4 meridianos | 8 | 0,02 mm (máx 0,04) | 0,06 mm |
| IAC ILS 21 | 5 x 3 | 15 | 0,16 mm (máx 0,49) | 0,28 mm |
| IAC RNP Y 21 | 6 x 5 (solo 2 líneas dibujadas, ver abajo) | 30 | 0,16 mm (máx 0,33) | 0,23 mm |

Verificación visual (renders a 200-300 dpi): en las cuatro cartas los círculos rojos caen
sobre los símbolos de los fijos y la línea roja se superpone a la traza publicada del
procedimiento.

## Limitaciones

- **RNP Y 21:** la carta solo dibuja las líneas de 32°00'N y 35°00'E; las demás posiciones
  de 5' son marcas del borde. Para ellas se usa la recta entre las dos etiquetas del marco.
  En las otras cartas la diferencia entre la línea detectada y el centro de su etiqueta es
  de 1-1,7 bp (std), así que la precisión real de esta carta es ~0,5 mm, no los 0,16 mm del
  RMS de ajuste. Visualmente los fijos coinciden.
- **STAR 21-26:** el relieve y la textura del mar ocultan la mayoría de líneas; solo se
  detectaron con fiabilidad los paralelos 32°00' y 32°30'N y los meridianos 34°00', 34°30',
  35°00' y 35°30'E. Encierran toda la AMMOS1B salvo ZUKKO (32°33,7'N, 3,7' al norte del
  último paralelo: extrapolación corta). Los nuevos fijos (AMMOS, VETEK, BAGAG, PITAT, DIVLA,
  TADOV) se comprobaron sobre el render: los círculos caen en sus símbolos.
- TADOV está dentro del plano de las dos cartas IAC (esquina superior izquierda, no en un
  recuadro). En la ILS 21 la línea de 32°15'N se descarta y TADOV (32°15,25'N) se extrapola
  desde 32°10'; el círculo cae sobre el símbolo.
- En el recuadro de la SID, la marca "2500" de la carta es esquemática: CA2500 (posición calculada, 1,5 NM tras el extremo de pista) cae ~0,9 NM más allá de ella.
- Cartas en ruta: no marcadas (no están descargadas; pendiente).
- Las etiquetas de los fijos no se repiten (ya están en la carta); solo se añaden las de
  los puntos que la carta no tiene (CA2500, CA1000) y la leyenda.

## Regenerar

`./build.sh` (necesita poppler, MATLAB R2026b y pdflatex con tikz). Crea `build/` con los
renders de todas las páginas, el texto con posiciones (`<id>.html` p. 1, `<id>-todas.html`),
el `.tex` de cada carta y `calibracion.txt`, y deja los PDF finales aquí. No
modifica `cartas/` ni `matlab/`.
