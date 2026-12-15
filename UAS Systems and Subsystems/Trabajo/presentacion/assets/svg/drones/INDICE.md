# Drones a escala

Dibujos técnicos propios de drones reales (y de tres genéricos) para las presentaciones del máster, en el mismo estilo que `../dron.svg`: trazo de línea con `currentColor`, rotores con el símbolo de `../rotor.svg` y luces de navegación. Están hechos a partir de las medidas publicadas por cada fabricante; no copian planos, fotos ni ilustraciones suyas y no llevan logotipos. Los nombres de producto solo identifican el modelo.

Todos los archivos salen de `generar_drones.py` (en esta carpeta): `python3 generar_drones.py` los escribe y `python3 generar_drones.py comprobar` mide la escala en los .svg escritos y la compara con la ficha (tolerancia del 2 %).

## Convenciones

- **Escala real: 1 unidad = 1 mm.** El dibujo se traslada para que el centro geométrico de su envolvente quede en (0, 0) y el viewBox es simétrico; dos dibujos con el mismo factor de ampliación se comparan directamente.
- **Planta:** proa arriba, estribor a la derecha. **Lateral:** vista desde babor, proa a la izquierda, suelo abajo.
- **Trazo:** `fill="none"`, `stroke="currentColor"` y `vector-effect="non-scaling-stroke"` en cada elemento. El color por defecto es el gris UPV `#5B6770` (atributo `color` del `<svg>`, que cualquier CSS de fuera sustituye); en fondo oscuro se usa `#9FB4C7`.
- **Rotores:** el símbolo `rotor` de `../rotor.svg` (disco a trazos, dos palas, buje y flecha de giro), escalado al diámetro real de la hélice. Un rotor que gira en sentido antihorario visto desde arriba es el mismo símbolo reflejado (la flecha cambia de sentido). En los cuadricópteros se usa la convención habitual en X (DJI y ArduPilot): delantero derecho y trasero izquierdo antihorarios, delantero izquierdo y trasero derecho horarios. Ningún fabricante de esta lista publica el sentido de cada motor en la ficha, así que el sentido es **estimado** con esa convención; en los hexacópteros se alternan.
- **Coaxiales (Agras T50):** símbolo `rotor_coax`: hélice superior continua con su flecha a la derecha, inferior a trazos, girada 90° y con la flecha a la izquierda, en sentido contrario.
- **Luces** (clase `luz`, REGLAS.md R28): roja a babor, verde a estribor, blancas atrás. Van en todos los dibujos aunque el equipo real no las lleve en esa posición; en las blancas se añade un contorno fino para que se vean sobre fondo claro.
- **Cotas** (`_cotas.svg`, en planta): principal roja `#D73333` con punta `flechaR`, más gruesa (2,6), igual a la **dimensión característica** del SORA 2.5: en multicópteros, la distancia máxima entre puntas de pala («maximum distance between blade tips»), que es la distancia entre ejes de dos motores opuestos más un diámetro de hélice; en alas fijas, la envergadura; en helicópteros, el diámetro del rotor principal. Secundaria cian `#0098D0` con `flechaT` (2,4): distancia entre ejes de motores opuestos, o la longitud en alas fijas y helicópteros. Las cotas van desplazadas fuera del dibujo con líneas de referencia finas, para que no pisen el dron ni las luces. El rótulo muestra el valor oficial cuando existe; si es estimado, lleva «≈» y se redondea.
- **Genéricos:** cuando no hay datos públicos suficientes se dibuja un modelo representativo de su tipo y se marca «genérico» en el nombre y en la leyenda.

## Archivos

| Miniatura | Dron | Archivos |
|---|---|---|
| ![](m350_planta.svg) | DJI Matrice 350 RTK | `m350_planta.svg`, `m350_lateral.svg`, `m350_cotas.svg` |
| ![](m30t_planta.svg) | DJI Matrice 30T | `m30t_planta.svg`, `m30t_lateral.svg`, `m30t_cotas.svg` |
| ![](m4t_planta.svg) | DJI Matrice 4T | `m4t_planta.svg`, `m4t_lateral.svg`, `m4t_cotas.svg` |
| ![](mavic3e_planta.svg) | DJI Mavic 3 Enterprise | `mavic3e_planta.svg`, `mavic3e_lateral.svg`, `mavic3e_cotas.svg` |
| ![](mini4pro_planta.svg) | DJI Mini 4 Pro | `mini4pro_planta.svg`, `mini4pro_lateral.svg`, `mini4pro_cotas.svg` |
| ![](agras_t50_planta.svg) | DJI Agras T50 | `agras_t50_planta.svg`, `agras_t50_lateral.svg`, `agras_t50_cotas.svg` |
| ![](astro_planta.svg) | Freefly Astro | `astro_planta.svg`, `astro_lateral.svg`, `astro_cotas.svg` |
| ![](anafi_usa_planta.svg) | Parrot ANAFI USA | `anafi_usa_planta.svg`, `anafi_usa_lateral.svg`, `anafi_usa_cotas.svg` |
| ![](skydio_x10_planta.svg) | Skydio X10 | `skydio_x10_planta.svg`, `skydio_x10_lateral.svg`, `skydio_x10_cotas.svg` |
| ![](if1200a_planta.svg) | Inspired Flight IF1200A (hexacóptero) | `if1200a_planta.svg`, `if1200a_lateral.svg`, `if1200a_cotas.svg` |
| ![](tarot650_planta.svg) | Tarot Ironman 650 (TL65B01; geometría del CAD, hélice MS1503 de 15" del dron real, del modelo de simulación) | `tarot650_planta.svg`, `tarot650_lateral.svg`, `tarot650_cotas.svg` |
| ![](cautivo_generico_planta.svg) | Dron cautivo genérico (hexacóptero tipo Elistair Orion, con cable) | `cautivo_generico_planta.svg`, `cautivo_generico_lateral.svg`, `cautivo_generico_cotas.svg` |
| ![](camcopter_s100_planta.svg) | Schiebel Camcopter S-100 (helicóptero) | `camcopter_s100_planta.svg`, `camcopter_s100_lateral.svg`, `camcopter_s100_cotas.svg` |
| ![](wingcopter_198_planta.svg) | Wingcopter 198 (VTOL de reparto) | `wingcopter_198_planta.svg`, `wingcopter_198_lateral.svg`, `wingcopter_198_cotas.svg` |
| ![](wingtraone_planta.svg) | Wingtra WingtraOne GEN II (VTOL de cola) | `wingtraone_planta.svg`, `wingtraone_lateral.svg`, `wingtraone_cotas.svg` |
| ![](ebee_x_planta.svg) | AgEagle (senseFly) eBee X | `ebee_x_planta.svg`, `ebee_x_lateral.svg`, `ebee_x_cotas.svg` |
| ![](ala_volante_generica_planta.svg) | Ala volante de cartografía genérica | `ala_volante_generica_planta.svg`, `ala_volante_generica_lateral.svg`, `ala_volante_generica_cotas.svg` |
| ![](scaneagle_planta.svg) | Insitu ScanEagle | `scaneagle_planta.svg`, `scaneagle_lateral.svg`, `scaneagle_cotas.svg`, `scaneagle_lanzador_lateral.svg` (lanzador neumático genérico, sin escala de referencia oficial) |
| ![](mq9a_planta.svg) | General Atomics MQ-9A (MALE) | `mq9a_planta.svg`, `mq9a_lateral.svg`, `mq9a_cotas.svg` |
| ![](rq4b_planta.svg) | Northrop Grumman RQ-4B Global Hawk (HALE) | `rq4b_planta.svg`, `rq4b_lateral.svg`, `rq4b_cotas.svg` |

Hojas de comparación (todos en planta y a la misma escala dentro de cada hoja, con barra de escala):

| Miniatura | Archivo | Contenido |
|---|---|---|
| ![](comparacion_tamanos.svg) | `comparacion_tamanos.svg` | Pequeños y medianos: Mini 4 Pro, ANAFI USA, Mavic 3E, Matrice 4T, X10, Matrice 30T, ala volante, eBee X, WingtraOne, Astro, M350 y cautivo. Barra de 500 mm |
| ![](comparacion_tamanos_grandes.svg) | `comparacion_tamanos_grandes.svg` | Grandes: M350 (referencia común con la hoja anterior), IF1200A, Wingcopter 198, ScanEagle, Agras T50 y Camcopter S-100. Barra de 1 m |
| ![](comparacion_tamanos_male_hale.svg) | `comparacion_tamanos_male_hale.svg` | MALE y HALE: ScanEagle y Camcopter S-100 (referencia común con la hoja de grandes), MQ-9A y RQ-4B. Barra de 10 m |

## Medidas, fuentes y dimensión característica

Consulta de todas las fuentes: 27/09/2026. «Estimado» quiere decir que el dato no se publica y se ha deducido de otras medidas oficiales o de proporciones razonables; «derivado», que sale por cálculo directo de dos datos oficiales.

| Dron | Medidas usadas | Estimadas | Fuente | Dimensión característica | Clase C | MTOM |
|---|---|---|---|---|---|---|
| DJI Matrice 350 RTK | 810 × 670 × 430 mm (sin hélices); diagonal 895 mm; hélice 2110s de 21 in (533,4 mm) | Geometría del cuerpo y posición de la carga (la de `../dron.svg`, en X cuadrado con motores a ±316 mm); sentido de giro | https://enterprise.dji.com/matrice-350-rtk/specs | 895 + 533,4 = 1428 mm (1,43 m) | C3 | 9,2 kg |
| DJI Matrice 30T | 470 × 585 × 215 mm (sin hélices); diagonal 668 mm; hélice 1671 (16 in, 406,4 mm) | Reparto de la diagonal entre largo y ancho (207 mm y 262,1 mm a cada eje, deducido del ancho de 585 mm); cuerpo, patas; sentido de giro | https://enterprise.dji.com/matrice-30/specs · diámetro de la 1671: https://advexure.com/products/dji-matrice-30-standard-propellers-1671 | 668 + 406,4 = 1074 mm (1,07 m) | C2 (con MTOM de 3998 g) | 4069 g |
| DJI Matrice 4T | 307 × 387,5 × 149,5 mm; diagonal 438,8 mm; hélice de 10,8 in (274,3 mm) | Reparto de la diagonal (136,2 mm y 172 mm); cuerpo y cámaras; sentido de giro | https://enterprise.dji.com/matrice-4-series/specs · clase: https://www.heliguy.com/blogs/knowledge-base/what-is-the-certification-level-of-dji-matrice-4-series-in-europe/ | 438,8 + 274,3 = 713,1 mm | C2 (según distribuidor; la ficha no lo dice) | 1420 g |
| DJI Mavic 3 Enterprise | 347,5 × 283 × 107,7 mm (sin hélices); diagonal 380,1 mm; hélice 9453F (9,4 in, 238,8 mm) | Reparto de la diagonal (146,6 mm y 121,3 mm); diámetro de hélice deducido del código 9453F; sentido de giro | https://enterprise.dji.com/mavic-3-enterprise/specs | 380,1 + 238,8 = 618,9 mm | C2 | 1050 g |
| DJI Mini 4 Pro | 298 × 373 × 101 mm (con hélices) | Hélice 6030F de 6 in (152,4 mm), por su código; diagonal ≈ 264 mm deducida del largo y el ancho con hélices; sentido de giro | https://www.dji.com/mini-4-pro/specs | ≈ 417 mm | C0 | < 249 g |
| DJI Agras T50 | 2800 × 3085 × 820 mm (brazos y hélices desplegados); diagonal máxima entre ejes 2200 mm; hélice 1371,6 mm (54 in); 8 motores y 8 hélices en 4 brazos, sistema coaxial de doble rotor | Reparto de la diagonal (704 mm y 845 mm, deducido de la proporción largo y ancho; con él la envolvente queda en 2780 × 3062 mm, un 0,7 % menos); cuerpo y depósito | https://ag.dji.com/t50/specs · coaxial: https://ag.dji.com/t50 | 2200 + 1371,6 = 3572 mm (3,57 m) | Sin clase C (categoría específica) | 92 kg pulverizando, 103 kg esparciendo (a nivel del mar) |
| Freefly Astro | Diámetro desplegado con hélices 1407 mm, sin hélices 930 mm; alto 359 mm; hélices de 22 × 7,0 in (558,8 mm); 4 motores | Distancia entre ejes 848 mm, derivada (1407 menos una hélice; si la cifra de 1407 mm es de la hélice antigua de 21 in, serían 874 mm); cuerpo; sentido de giro | https://freeflysystems.com/astro/specs | 1407 mm (1,41 m) | No publicada | 8,7 kg (según altitud) |
| Parrot ANAFI USA | 282 × 373 × 82 mm (desplegado) | Hélice ≈ 165 mm; se supone que la medida desplegada incluye las hélices; diagonal ≈ 239 mm; los discos delanteros y traseros se solapan en planta (las hélices traseras van más bajas) | https://www.parrot.com/en/drones/anafi-usa/technical-specifications | ≈ 404 mm | No publicada en la ficha | 644 g |
| Skydio X10 | 790 × 650 × 145 mm (desplegado, con hélices) | Hélice ≈ 305 mm (12 in); diagonal ≈ 595 mm; cuerpo y sensores | Hoja de datos X10 de Skydio (10/2023), copia en https://thecyberhawk.com/uploads/resource/file/Skydio-X10_Data-Sheet_Print_10_09_2023-1.pdf | ≈ 900 mm | No verificada | 2,49 kg |
| Inspired Flight IF1200A | Diagonal entre ejes 1025 mm; 1655 × 1540 × 765 mm (ancho × largo × alto, listo para volar); 6 motores | Hélice ≈ 630 mm, deducida del ancho (1655 menos 1025); con ella el largo queda en 1518 mm (un 1,5 % menos). Hélices alternas arriba y abajo del brazo (las de abajo, más claras); sentido de giro | https://www.inspiredflight.com/if1200-specs.php | 1655 mm (1,66 m), igual al ancho oficial | No aplica (EE. UU.) | 24,9 kg |
| Dron cautivo genérico | Genérico tipo Elistair Orion 2.2 TE (hexacóptero con cable de 100 m); Elistair no publica sus dimensiones | Todo: distancia entre ejes 1000 mm, hélice de 18 in (457,2 mm), alto 500 mm. En el lateral el cable baja a la estación y está cortado (no a escala) | Tipo y cable: https://elistair.com/wp-content/uploads/2021/02/ORION_2_Leaflet.pdf | ≈ 1,46 m | No aplica | No publicada |
| Schiebel Camcopter S-100 | Largo 3110 mm, alto 1120 mm, ancho 1240 mm; rotor principal 3400 mm | Posición del mástil, rotor de cola (≈ 560 mm), forma del fuselaje y patines; sentido de giro del rotor (antihorario, estimado); dos palas | https://schiebel.net/products/camcopter-s-100-system-2/ | 3400 mm (3,40 m, diámetro del rotor) | No aplica | 200 kg |
| Wingcopter 198 | Envergadura 1980 mm; 65 × 198 × 152 cm (alto × ancho × largo); 8 rotores, 4 basculantes | Disposición de los rotores (4 vigas con 2 rotores cada una), hélice ≈ 400 mm; fuselaje y cola | https://www.sisirl.com/wp-content/uploads/2018/01/Specsheet_Wingcopter-198.pdf (hoja técnica de Wingcopter, versión 04-2021) | ≈ 2,34 m entre puntas de pala en diagonal (mayor que la envergadura; con la geometría estimada) | No publicada | 25 kg |
| Wingtra WingtraOne GEN II | Envergadura 125 cm; 125 × 68 × 12 cm (sin soporte central); 2 hélices; VTOL de cola | Hélice ≈ 330 mm y su posición; derivas; el alto de 12 cm es el espesor del cuerpo (en el lateral la hélice se ve de canto y mide más) | https://wingtra.com/mapping-drone-wingtraone/technical-specifications/ · medidas: https://gtt.com.sa/wp-content/uploads/2020/05/Wingtra-Technical-Specifications-gen-II.pdf | 1,25 m (envergadura) | No publicada | 4,8 kg (la hoja PDF antigua dice 4,5 kg) |
| AgEagle eBee X | Envergadura 116 cm | Longitud ≈ 600 mm, flecha del ala, hélice propulsora ≈ 200 mm; alto ≈ 200 mm | https://eaglenxt.com/products/drones/ebee-series/ebee-x/ | 1,16 m | C6 | 1,6 kg (masa de 1,3 a 1,6 kg según cámara y batería) |
| Ala volante genérica | Genérica | Todo: envergadura 1000 mm, longitud 480 mm, hélice propulsora 230 mm | Ninguna (genérica) | 1,00 m | No aplica | No aplica |
| Insitu ScanEagle | Envergadura 3,1 m; longitud 1,71 m; lanzamiento con catapulta de raíl y recogida con Skyhook | Hélice ≈ 460 mm, alto ≈ 460 mm, flecha del ala. Lanzador: genérico, sin medidas oficiales | https://www.insitu.com/products/scaneagle | 3,11 m | No aplica | 28 kg |
| General Atomics MQ-9A | Envergadura 20,1 m (66 ft); longitud 11 m (36 ft); alto 3,8 m (12,5 ft) | Hélice ≈ 2,6 m (tres palas, dibujada de canto); forma del fuselaje, cola en Y y tren | Hoja informativa de la USAF, https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104470/mq-9-reaper/ (el acceso directo devolvió 403; valores tomados del resumen del buscador de esa hoja y de sus copias en las webs de las alas de la Guardia Nacional Aérea, dominio af.mil) | 20,1 m | No aplica | 4760 kg |
| Northrop Grumman RQ-4B | Envergadura 39,9 m (130,9 ft); longitud 14,5 m (47,6 ft); alto 4,7 m (15,3 ft), sin verificar en la fuente | Forma del fuselaje, góndola del motor, cola en V y tren | Hoja informativa de la USAF, https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104516/rq-4-global-hawk/ (acceso directo 403) · contraste: http://www.designation-systems.net/dusrm/app2/q-4.html | 39,9 m | No aplica | 14 628 kg |

Notas:

- La posición exacta de cámaras, antenas, patas y baterías no se publica en ninguno: es estimada en todos los dibujos y solo busca que la silueta se reconozca.
- Las fichas de DJI dan las medidas desplegadas sin hélices (salvo la Mini 4 Pro y la T50); el largo y el ancho del dibujo incluyen las hélices, por eso son mayores.
- El RQ-4B no tiene hélices: su dimensión característica es solo la envergadura.
- `../dron.svg` (el de la plantilla) dibuja los cuatro rotores del M350 con el mismo sentido de giro. No se ha tocado para no romper la plantilla; `m350_planta.svg` es el mismo dibujo con los sentidos alternos.

## Comprobación de escala

Medido en los propios .svg (`python3 generar_drones.py comprobar` lee los centros y radios de los rotores y el contorno del ala; las alturas y longitudes laterales se midieron con `getBBox()` en Chromium). Tolerancia: 2 %.

| Dron | Medida | Oficial | En el SVG | Error |
|---|---|---|---|---|
| M350 | diagonal entre ejes | 895 mm | 893,8 mm | −0,14 % |
| M350 | hélice | 533,4 mm | 532 mm | −0,26 % |
| M350 | alto (lateral) | 430 mm | 430 mm | 0 % |
| M30T | diagonal | 668 mm | 668 mm | 0 % |
| M30T | alto | 215 mm | 215,5 mm | 0,2 % |
| Matrice 4T | diagonal | 438,8 mm | 438,8 mm | 0 % |
| Matrice 4T | alto | 149,5 mm | 149,7 mm | 0,1 % |
| Mavic 3E | diagonal | 380,1 mm | 380 mm | 0 % |
| Mavic 3E | alto | 107,7 mm | 107,8 mm | 0,1 % |
| Mini 4 Pro | largo × ancho con hélices | 298 × 373 mm | 298 × 373 mm | 0 % |
| Mini 4 Pro | alto | 101 mm | 101,3 mm | 0,3 % |
| Agras T50 | diagonal | 2200 mm | 2199,7 mm | 0 % |
| Agras T50 | largo × ancho con hélices | 2800 × 3085 mm | 2780 × 3062 mm | −0,7 % y −0,8 % |
| Agras T50 | alto | 820 mm | 820,5 mm | 0,1 % |
| Astro | punta a punta | 1407 mm | 1407,1 mm | 0 % |
| Astro | alto | 359 mm | 358,6 mm | −0,1 % |
| ANAFI USA | largo × ancho | 282 × 373 mm | 282 × 373 mm | 0 % |
| ANAFI USA | alto | 82 mm | 81,8 mm | −0,2 % |
| Skydio X10 | largo × ancho | 790 × 650 mm | 790 × 650 mm | 0 % |
| Skydio X10 | alto | 145 mm | 145,3 mm | 0,2 % |
| IF1200A | diagonal | 1025 mm | 1025 mm | 0 % |
| IF1200A | ancho × largo | 1655 × 1540 mm | 1655 × 1518 mm | 0 % y −1,5 % |
| IF1200A | alto | 765 mm | 764,5 mm | −0,1 % |
| Camcopter S-100 | rotor principal | 3400 mm | 3400 mm | 0 % |
| Camcopter S-100 | longitud del fuselaje y alto | 3110 y 1120 mm | 3110 y 1120 mm | 0 % |
| Wingcopter 198 | envergadura, largo y alto | 1980, 1520 y 650 mm | 1980, 1520 y 649,5 mm | 0 % |
| WingtraOne | envergadura y largo | 1250 y 680 mm | 1250 y 680 mm | 0 % |
| eBee X | envergadura | 1160 mm | 1160 mm | 0 % |
| ScanEagle | envergadura y longitud | 3110 y 1710 mm | 3110 y 1710 mm | 0 % |
| MQ-9A | envergadura, longitud y alto | 20 100, 11 000 y 3800 mm | 20 100, 11 000 y 3800 mm | 0 % |
| RQ-4B | envergadura, longitud y alto | 39 900, 14 500 y 4700 mm | 39 900, 14 500 y 4700 mm | 0 % |

## Cómo usarlos

- Como imagen: `<img src="assets/svg/drones/m30t_planta.svg">` (gris por defecto).
- Para cambiar el color o ponerlo sobre «noche», copiar el contenido en un `<svg>` de la diapositiva y darle `style="color:#9FB4C7"`; el grosor del trazo no cambia al escalar.
- Para comparar tamaños en una diapositiva, usar la misma escala para todos (por ejemplo, `transform="scale(0.2)"` a cada uno) o una de las hojas de comparación.
