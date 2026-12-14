# Modelo 3D v2 de la bibiga propulsora BRISA (Fusion)

Documento de Fusion «ala_fija_BRISA_v2» (sin guardar en la nube). Se construye con guiones de la interfaz de programación de Fusion a partir de `cs/modelo3d/dimensiones_fusion.csv`; esta versión es la del diseño recalibrado, regenerada el 14-dic. No sustituye al modelo de la tractora (`../ala_fija_BRISA.*`).

## Convenio de ejes
- Documento con Z hacia arriba.
- Fusion (X, Y, Z) en cm = 100 · (x, y, z − cota_suelo), con los ejes del CSV: x hacia atrás desde el morro de la góndola, y hacia el ala derecha y z hacia arriba. cota_suelo = −0,385 m.
- El suelo es el plano XY (Z = 0) y las tres ruedas son tangentes a él.
- Z mínima de los sólidos: 0,000 cm, medida con la caja orientada de cada sólido. La caja de la raíz no sirve para esta comprobación porque incluye los bocetos ocultos.

## Qué se modeló
- **Exterior** (46 cuerpos):
  - Góndola de revolución: morro elíptico truncado y cierre cosenoidal, según `core/geometria.py`. Piel de 3 mm (E), capuchón azul del morro y compuertas de batería, carga útil y aviónica con junta de 2 mm (E).
  - Ala NACA 2409 (curvatura del 2 % al 40 %, espesor del 9,0 %) con 1° de diedro. Lleva flaps interior y exterior a cada lado del botalón, alerones con charnela y puntas azules desde el 95 % de la semienvergadura (E).
  - Botalones de tubo de 40 × 1,5 mm.
  - Cola en V invertida NACA 0012, con un timón por panel (40 % de la cuerda y 90 % de la envergadura del panel).
  - Mástil de morro con la sonda cónica de cinco orificios y la cápsula de temperatura y humedad relativa.
  - Carenado del motor, pilón, toma de refrigeración, ojiva y hélice bipala.
  - Tren triciclo con patas carenadas, ruedas y carenados de rueda.
  - Carenado dorsal con compuerta de paracaídas.
  - Antenas GNSS, de enlace de mando y control (superior e inferior) y ADS-B.
  - Luces: roja a la izquierda, verde a la derecha, blanca en cola y anticolisión.
- **Interior** (6 cuerpos): Bateria, Carga_util_perfilador, Avionica, Paracaidas, Motor y Controlador.
- **Masas:** cada grupo de masa del CSV tiene un material propio, BRISA_<grupo>, con densidad = masa del CSV / volumen del grupo. Fusion calcula así la masa, el centro de masas y las inercias. Reparto:
  - las sondas van con la carga útil (son los sensores del perfilador);
  - antenas y luces, con la aviónica;
  - mástil, compuertas, pilón y carenados, con el fuselaje.
- **Apariencias:**
  - blanco: góndola, ala, cola y carenados;
  - azul #2F68B0: mandos, compuertas, botalones, morro, puntas y mástil;
  - gris oscuro: hélice, ojiva, patas y antenas;
  - LED rojo, verde y blanco: luces;
  - interior: un color por equipo.

## Masas y centro de masas: Fusion frente al CSV (m, kg)
| Grupo | masa CSV = Fusion | x CSV | x Fusion | Δx mm | z CSV | z Fusion | Δz mm |
|:-|-:|-:|-:|-:|-:|-:|-:|
| ala | 9,918 | 0,836 | 0,846 | +10 | 0,148 | 0,170 | +22 |
| colas | 0,386 | 2,953 | 2,995 | +42 | 0,279 | 0,268 | −11 |
| botalones | 1,601 | 1,861 | 1,861 | 0 | 0,111 | 0,111 | 0 |
| fuselaje | 0,995 | 0,630 | 0,774 | +144 | 0,000 | 0,067 | +67 |
| tren | 5,805 | 0,770 | 0,670 | −100 | −0,220 | −0,304 | −84 |
| motor | 0,430 | 1,400 | 1,373 | −27 | 0,148 | 0,148 | 0 |
| controlador | 0,630 | 1,400 | 1,295 | −105 | 0,148 | 0,148 | 0 |
| hélice | 0,630 | 1,400 | 1,427 | +27 | 0,148 | 0,148 | 0 |
| aviónica | 3,150 | 0,560 | 0,605 | +45 | 0,059 | 0,072 | +13 |
| paracaídas | 2,232 | 1,050 | 1,050 | 0 | 0,186 | 0,186 | 0 |
| batería | 8,289 | 0,405 | 0,405 | 0 | −0,010 | −0,010 | 0 |
| carga útil | 6,000 | 0,630 | 0,611 | −19 | −0,012 | −0,012 | 0 |
| **Conjunto** | **40,067** | **0,7766** | **0,7678** | **−8,8** | **0,0291** | **0,0251** | **−4,0** |

- **Masa:** la de cada grupo coincide con el CSV (el total difiere un 0,001 %). El total es masa_vuelo, 40,07 kg. Frente a la MTOM de 50 kg queda un −19,9 %: es holgura_masa (9,93 kg), que el CSV define como margen de crecimiento sin cuerpo.
- **CG del CSV:** es la media ponderada de sus masas con la batería en su sitio. Coincide con el punto medio de las esquinas «con carga» (0,7724 y 0,7807 m).
- **CG de Fusion:** x = 0,7678 m, es decir −8,8 mm (−2,0 % de la CMA y −1,1 % relativo). Con el punto neutro en 0,8443 m, el margen estático nominal pasa del 15,4 % (CSV) al 17,4 % (Fusion).
- **Inercias en el CG** (kg·m², ejes del avión): Ixx 13,39; Iyy 9,36; Izz 20,66; |Ixz| 1,07. Principales: 13,23; 9,36; 20,81. El CSV no da inercias.

## Cotas principales del modelo frente al CSV
| Cota | Modelo | CSV | Error |
|:-|-:|-:|-:|
| Envergadura del ala | 4,9987 m | 4,9987 m | 0,00 % |
| Longitud total (sonda a borde de salida de la cola) | 4,0427 m | 4,0427 m | 0,00 % |
| Altura del suelo a la línea de cuerdas del vértice de la cola | 0,8737 m | 0,8737 m | 0,00 % (por construcción) |
| Altura de la caja de sólidos | 0,8927 m | — | +19 mm: medio espesor del vértice (9 mm) más la luz anticolisión (10 mm) |
| Vía | 0,8230 m | 0,8230 m | 0,00 % |
| Diámetro de hélice | 0,3810 m | 0,3810 m | 0,00 % |

## Hallazgos
1. **El contenedor del paracaídas no cabe con el larguero.** El contenedor (eje en z = 0,186 m, Ø 0,132 m, x de 0,875 a 1,225 m) sigue atravesando la sección central del ala, que va de z ≈ 0,12 a 0,175 m. Se modeló con un vaciado en la raíz del ala, justo donde iría el larguero. Es un conflicto de diseño del CSV, por resolver.
2. **Holguras mínimas de las bodegas a la piel interior** (con pared de 3 mm, E). Caben, pero muy justas:

   | Bodega | Holgura mínima | Dónde |
   |:-|-:|:-|
   | Batería | 0,8 mm | esquina delantera |
   | Carga útil | 0,3 mm | esquina trasera |
   | Aviónica | 0,7 mm | esquina trasera |

3. **Carenado del motor contra el contenedor:** el cono de entrada del carenado del motor (E) invadía el contenedor del paracaídas. Se recortó, y la comprobación de interferencias quedó sin ninguna entre interior y exterior.
4. **CG por grupo con desviaciones mayores del 2 %.** El CSV concentra cada masa en un punto:
   - fuselaje: +14 cm, porque el carenado dorsal, el pilón y el carenado del motor están detrás de 0,63 m;
   - tren: −10 cm y −8 cm; con ruedas en 0,14 y 0,92 m el CG geométrico queda en 0,67 m;
   - controlador: −10,5 cm; el CSV lo pone en el plano de la hélice, donde no cabe;
   - colas, aviónica, ala y carga útil: de 1 a 4,5 cm.

   No se movió nada: el CSV fija las posiciones.
5. **Reparto dentro de cada grupo:** con densidad uniforme, cada carenado de rueda pesa 0,95 kg y la ojiva 0,50 kg. Es el reparto por volumen dentro de su grupo, no un dato.
6. **No modelado, por falta de datos en el CSV:** larguero cajón, cuadernas y cableado; los cinco orificios de la sonda; el alabeo de las palas.
7. **Valores (E) usados:**
   - piel de 3 mm;
   - juntas de 2 mm;
   - pared del carenado del motor de 2,5 mm;
   - pilón de 30 mm;
   - palas de 10 mm;
   - controlador de 70 × 50 × 30 mm;
   - patas de 12 mm;
   - carenado de rueda cortado 40 mm sobre el suelo;
   - monopolos de Ø 4 mm;
   - luces de Ø 20 mm;
   - punta azul desde el 95 %;
   - morro azul de 0,10 m;
   - redondeo dorsal de 30 mm.
8. **Botalones:** van del cuarto de cuerda del ala al de la cola (longitud_botalon), así que su extremo delantero se ve bajo el ala.

## Archivos
- `ala_fija_BRISA_v2_exterior.step`: exterior, en cm.
- `ala_fija_BRISA_v2_exterior.stl`: exterior, binario en mm, refinamiento alto (para Blender).
- `ala_fija_BRISA_v2_conjunto.step`: exterior e interior.
- `ala_fija_BRISA_v2_propiedades.json`: masa, volumen y CG por cuerpo y por grupo, total, inercias y cotas, tal como salen de Fusion.
- `vistas/`: PNG de 3200 × 1800 con fondo transparente:
  - tres cuartos delantero y trasero, planta, alzado, frontal e inferior;
  - corte longitudinal y corte en tres cuartos (exterior cortado por el plano de simetría, interior coloreado por equipo);
  - `render_ambiental.png`: render local de Fusion.
