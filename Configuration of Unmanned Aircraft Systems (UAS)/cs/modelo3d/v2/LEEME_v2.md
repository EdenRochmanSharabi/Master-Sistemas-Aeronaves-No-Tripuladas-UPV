# Modelo 3D v2 de la bibiga propulsora BRISA (Fusion)

Documento de Fusion «ala_fija_BRISA_v2» (sin guardar en la nube), construido por guiones de la interfaz de programación de Fusion a partir de `cs/modelo3d/dimensiones_fusion.csv`. No sustituye al modelo de la tractora (`../ala_fija_BRISA.*`).

## Convenio de ejes
Documento con Z hacia arriba (preferencia de Fusion para documentos nuevos). Fusion (X, Y, Z) en cm = 100 · (x, y, z − cota_suelo), con los ejes del CSV: x hacia atrás desde el morro de la góndola, y hacia el ala derecha, z hacia arriba; cota_suelo = −0,385 m. El suelo es el plano XY (Z = 0) y las tres ruedas lo tocan. El avión queda entero por encima: la Z mínima de los sólidos es 0,000 cm (caja orientada de cada sólido; la caja de la raíz incluye los bocetos ocultos y no sirve para esta comprobación).

## Qué se modeló
- Componente Exterior (46 cuerpos):
  - Góndola de revolución, con morro elíptico truncado y cierre cosenoidal (fórmula de `core/geometria.py`), piel de 3 mm (E), capuchón azul del morro y compuertas de batería, carga útil y aviónica con junta de 2 mm (E).
  - Ala NACA 2409 (curvatura 2 % al 40 %, espesor 9,0 %, del CSV) con 1° de diedro. Lleva flaps interior y exterior a cada lado del botalón, alerones con charnela y puntas azules desde el 95 % de la semienvergadura (E).
  - Botalones de tubo de 40 × 1,5 mm.
  - Cola en V invertida NACA 0012 con un timón por panel (40 % de la cuerda y 90 % de la envergadura del panel).
  - Mástil de morro con sonda cónica de cinco orificios y cápsula de temperatura y humedad relativa.
  - Carenado del motor, pilón, toma de refrigeración, ojiva y hélice bipala.
  - Tren triciclo con patas carenadas, ruedas y carenados de rueda.
  - Carenado dorsal con compuerta de paracaídas.
  - Antenas GNSS, de enlace de mando y control (superior e inferior) y ADS-B.
  - Luces: roja a la izquierda, verde a la derecha, blanca en cola y anticolisión.
- Componente Interior (6 cuerpos): Bateria, Carga_util_perfilador, Avionica, Paracaidas, Motor y Controlador.
- Masas: cada grupo de masa del CSV tiene un material propio (BRISA_<grupo>) con densidad igual a la masa del CSV entre el volumen del grupo. Fusion calcula así masa, centro de masas e inercias. Las sondas van en carga útil (son los sensores del perfilador); antenas y luces, en aviónica; mástil, compuertas y carenados, en fuselaje.
- Apariencias:
  - blanco en góndola, ala, cola y carenados;
  - azul #2F68B0 en mandos, compuertas, botalones, morro, puntas y mástil;
  - gris oscuro en hélice, ojiva, patas y antenas;
  - LED rojo, verde y blanco en las luces;
  - interior con un color por equipo.

## Masas y centro de masas: Fusion frente al CSV (m, kg)
| Grupo | masa CSV | masa Fusion | x CSV | x Fusion | Δx mm | z CSV | z Fusion | Δz mm |
|:-|-:|-:|-:|-:|-:|-:|-:|-:|
| ala | 9,920 | 9,920 | 0,836 | 0,846 | +10 | 0,148 | 0,170 | +22 |
| colas | 0,400 | 0,400 | 2,865 | 2,909 | +43 | 0,282 | 0,271 | −11 |
| botalones | 1,538 | 1,538 | 1,818 | 1,818 | 0 | 0,111 | 0,111 | 0 |
| fuselaje | 0,991 | 0,991 | 0,630 | 0,782 | +152 | 0,000 | 0,069 | +69 |
| tren | 5,807 | 5,807 | 0,770 | 0,670 | −100 | −0,220 | −0,304 | −84 |
| motor | 0,417 | 0,417 | 1,400 | 1,374 | −26 | 0,148 | 0,148 | 0 |
| controlador | 0,630 | 0,630 | 1,400 | 1,295 | −105 | 0,148 | 0,148 | 0 |
| hélice | 0,630 | 0,630 | 1,400 | 1,426 | +26 | 0,148 | 0,148 | 0 |
| aviónica | 3,150 | 3,150 | 0,560 | 0,602 | +42 | 0,060 | 0,073 | +13 |
| paracaídas | 2,232 | 2,232 | 1,050 | 1,050 | 0 | 0,186 | 0,186 | 0 |
| batería | 7,499 | 7,499 | 0,383 | 0,383 | 0 | −0,013 | −0,013 | 0 |
| carga útil | 6,000 | 6,000 | 0,630 | 0,612 | −18 | −0,013 | −0,013 | 0 |
| **Conjunto** | **39,214** | **39,214** | **0,7762** | **0,7674** | **−8,8** | **0,0292** | **0,0251** | **−4,1** |

- La masa de cada grupo coincide con el CSV (0,00 %). El total de 39,21 kg es masa_vuelo. Frente a la MTOM de 50 kg falta un 21,6 %: es holgura_masa (10,79 kg), que el CSV define como margen de crecimiento sin cuerpo.
- El CG del CSV es la media ponderada de sus masas con la batería en su sitio. Coincide con el punto medio de las esquinas «con carga» (0,7723 y 0,7800 m).
- Fusion da x_CG = 0,7674 m, −8,8 mm: −2,0 % de la CMA y −1,1 % del valor. El margen estático pasa de 15,5 % a 17,5 %.
- Inercias en el CG (kg·m², ejes del avión): Ixx 13,40; Iyy 8,97; Izz 20,27; |Ixz| 1,06. Principales: 13,24; 8,97; 20,43. El CSV no da inercias.

## Cotas principales del modelo frente al CSV
| Cota | Modelo | CSV | Error |
|:-|-:|-:|-:|
| Envergadura del ala | 4,9973 m | 4,9973 m | 0,00 % |
| Longitud total (sonda a borde de salida de la cola) | 3,9599 m | 3,9599 m | 0,00 % |
| Altura del suelo a la línea de cuerdas del vértice de la cola | 0,8818 m | 0,8818 m | 0,00 % (por construcción) |
| Altura de la caja de sólidos | 0,9010 m | — | +19 mm: medio espesor del vértice (9 mm) y luz anticolisión (10 mm) |
| Vía | 0,8244 m | 0,8244 m | 0,00 % |
| Diámetro de hélice | 0,3810 m | 0,3810 m | 0,00 % |

## Hallazgos
1. El contenedor del paracaídas (eje en z = 0,186 m, Ø 0,132 m, x de 0,875 a 1,225 m) atraviesa la sección central del ala (de z ≈ 0,12 a 0,175 m). Se modeló con un vaciado en la raíz del ala, justo donde iría el larguero. Es un conflicto de diseño del CSV, por resolver.
2. Desviaciones del CG por grupo mayores del 2 %. Vienen de que el CSV concentra cada masa en un punto, no de la geometría:
   - fuselaje: +15 cm, porque el carenado dorsal, el pilón y el carenado del motor están detrás de 0,63 m;
   - tren: −10 cm y −8 cm; con rueda delantera en 0,14 m y principales en 0,92 m, el CG geométrico queda en 0,67 m y no en 0,77 m;
   - controlador: −10,5 cm; el CSV lo pone en el plano de la hélice, donde no cabe;
   - colas, aviónica, ala y carga útil: de 1 a 4 cm.
   No se movió nada: el CSV fija todas las posiciones.
3. Con densidad uniforme por grupo, los carenados de rueda pesan 0,95 kg cada uno y la ojiva 0,50 kg. Es un reparto por volumen dentro de su grupo, no un dato.
4. Sin datos en el CSV y no modelados: larguero cajón, cuadernas y cableado; los cinco orificios de la sonda; el alabeo de las palas (la hélice es una placa elíptica).
5. Valores (E) del modelo:
   - pieles de 3 mm;
   - juntas de 2 mm;
   - pared del carenado del motor 2,5 mm;
   - pilón de 30 mm;
   - palas de 10 mm;
   - controlador de 70 × 50 × 30 mm;
   - patas de 12 mm de espesor;
   - carenado de rueda cortado 40 mm sobre el eje inferior;
   - monopolos de Ø 4 mm;
   - luces de Ø 20 mm;
   - punta azul desde el 95 %;
   - morro azul de 0,10 m;
   - redondeo dorsal de 30 mm.
6. Los botalones empiezan en el cuarto de cuerda del ala y terminan en el de la cola (longitud_botalon del CSV): su extremo delantero se ve bajo el ala.
7. Una astilla de 0,5 cm³ del borde de salida que quedó suelta tras el vaciado del paracaídas se eliminó.

## Archivos
- `ala_fija_BRISA_v2_exterior.step` y `ala_fija_BRISA_v2_exterior.stl`: exterior. El STEP en cm; el STL binario en mm, refinamiento alto.
- `ala_fija_BRISA_v2_conjunto.step`: exterior e interior.
- `ala_fija_BRISA_v2_propiedades.json`: masa, volumen y CG por cuerpo y por grupo, total, inercias y cotas, tal como salen de Fusion.
- `vistas/`, en PNG de 3200 × 1800 con fondo transparente:
  - tres cuartos delantero y trasero, planta, alzado, frontal e inferior;
  - corte longitudinal y corte en tres cuartos: el exterior cortado por el plano de simetría, con el interior coloreado por equipo;
  - `render_ambiental.png`, render local de Fusion.
