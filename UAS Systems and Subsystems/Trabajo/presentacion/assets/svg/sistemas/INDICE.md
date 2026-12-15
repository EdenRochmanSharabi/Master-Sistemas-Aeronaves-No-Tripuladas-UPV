# Sistemas UAS, operación y espacio aéreo

Dibujos técnicos propios de los elementos de un sistema de aeronave no tripulada (estación de tierra, enlaces, posicionamiento, seguridad, energía, cargas de pago, DAA, lanzamiento y recuperación), de las personas de la operación, de esquemas de tipos de operación y de pictogramas de espacio aéreo.

Convenciones:

- Rejilla de icono de 120 × 120 (viewBox `0 0 120 120`); los esquemas y las escenas con varios elementos usan 240 × 120 y las personas 60 × 120. No van a escala real: son iconos. Todas son genéricas (ningún modelo concreto), sin logotipos.
- Trazo `currentColor` con `vector-effect="non-scaling-stroke"`: el color se cambia con CSS (`svg { color: #9FB4C7 }`); el atributo `color="#424A50"` es el valor por defecto para `<img>`. Rellenos solo con `currentColor` a opacidad baja.
- Colores fijos solo donde significan algo: luces de navegación de los drones y aeronaves (clase `luz`: roja a babor, verde a estribor, blanca atrás), pulsador del FTS en rojo `#D73333` y capas FG, CV y GRB de `../../Colores/colores.json` (`fg`, `cv`, `grb`; la variante `_noche` usa `fgnoche`, `cvnoche` y `grbnoche`).
- Personas con la cabeza rellena y el cuerpo de trazo, como `../icono_persona.svg`.
- Rótulos en Dosis (con alternativas genéricas).
- Se regeneran todas con `python3 generar_sistemas.py`.

## Estación de control en tierra (GCS)

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](gcs_mando_portatil.svg) | `gcs_mando_portatil.svg` | Estación de control portátil: mando tipo radio con pantalla | alzado o frente | 120 × 120 | Piloto a distancia, C2 en VLOS, equipo de tripulación |
| ![](gcs_maleta.svg) | `gcs_maleta.svg` | Estación de control en maleta rugerizada con pantalla, teclado y antena | alzado o frente | 120 × 120 | Operaciones de campo, BVLOS con estación transportable |
| ![](gcs_mesa.svg) | `gcs_mesa.svg` | Estación de control fija de mesa: dos monitores, teclado y enlace | alzado o frente | 120 × 120 | Centro de operaciones, BVLOS y operaciones remotas desde puesto fijo |

## Enlace C2 y C3

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](antena_direccional.svg) | `antena_direccional.svg` | Antena directiva de panel sobre trípode con su lóbulo de radiación | alzado o frente | 120 × 120 | Enlace C2 de largo alcance, seguimiento de la aeronave |
| ![](antena_omni.svg) | `antena_omni.svg` | Antena omnidireccional con su diagrama de radiación en sección | alzado o frente | 120 × 120 | Enlace C2 de corto alcance, repetidores, estaciones de tierra |
| ![](repetidor.svg) | `repetidor.svg` | Repetidor en torre de celosía con dos antenas y ondas de enlace | alzado o frente | 120 × 120 | Extensión del alcance del enlace C2, BVLOS en terreno quebrado |
| ![](enlace_satelite.svg) | `enlace_satelite.svg` | Enlace por satélite: satélite, parábola en tierra y aeronave | alzado o frente | 240 × 120 | Enlace C2 más allá del horizonte radioeléctrico (BVLOS de largo alcance) |
| ![](ondas_enlace.svg) | `ondas_enlace.svg` | Ondas de enlace entre la estación y la aeronave (C2 bidireccional) | alzado o frente | 240 × 120 | Rótulo del enlace C2 o C3 en esquemas de arquitectura |
| ![](cono_cobertura.svg) | `cono_cobertura.svg` | Cono de cobertura de una antena en sección, con anillos de alcance | sección | 240 × 120 | Alcance del enlace C2, sombra radioeléctrica, planificación BVLOS |

## Posicionamiento

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](satelites_gnss.svg) | `satelites_gnss.svg` | Constelación GNSS: cuatro satélites y receptor | alzado o frente | 120 × 120 | Posicionamiento, precisión y pérdida de señal GNSS (amenaza en el SORA) |
| ![](rtk_base.svg) | `rtk_base.svg` | Estación base RTK sobre trípode: antena GNSS y radio de corrección | alzado o frente | 120 × 120 | Posicionamiento centimétrico, levantamientos e inspección |
| ![](rtk_enlace_correccion.svg) | `rtk_enlace_correccion.svg` | Enlace de corrección RTK: satélites, estación base y aeronave | alzado o frente | 240 × 120 | Explicar el RTK: la base calcula la corrección y la envía al dron |

## Identificación remota y ADS-B

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](remote_id_modulo.svg) | `remote_id_modulo.svg` | Módulo de identificación remota (Remote ID) con su emisión | alzado o frente | 120 × 120 | Identificación a distancia directa (Reglamento Delegado (UE) 2019/945) |
| ![](remote_id_emision.svg) | `remote_id_emision.svg` | Emisión de la identificación remota desde el dron y su recepción en un móvil | alzado o frente | 240 × 120 | Remote ID, zonas geográficas y control de la policía o del público |
| ![](receptor_adsb.svg) | `receptor_adsb.svg` | Receptor ADS-B en tierra (1090 MHz) con antena | alzado o frente | 120 × 120 | Vigilancia del tráfico tripulado cercano, mitigación táctica |

## Seguridad y contención

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](paracaidas_plegado.svg) | `paracaidas_plegado.svg` | Paracaídas plegado en su contenedor sobre el dron | alzado o frente | 120 × 120 | Mitigación M2 del SORA (reducción de la energía del impacto) |
| ![](paracaidas_desplegado.svg) | `paracaidas_desplegado.svg` | Paracaídas desplegado con el dron colgando | alzado o frente | 120 × 120 | Mitigación M2 del SORA, descenso controlado tras una pérdida de control |
| ![](fts_mando.svg) | `fts_mando.svg` | Sistema de terminación de vuelo (FTS): mando con pulsador protegido | alzado o frente | 120 × 120 | Contención, OSO y mitigaciones del SORA 2.5, operador FTS |
| ![](geocerca_planta.svg) | `geocerca_planta.svg` | Geocerca (geofence) en planta alrededor de la geografía de vuelo | planta | 120 × 120 | Contención técnica, volumen operacional y zona de amortiguación |
| ![](geocerca_alzado.svg) | `geocerca_alzado.svg` | Geocerca en alzado: límites laterales y techo de altura | sección | 120 × 120 | Límite de altura, volumen operacional en sección |
| ![](rth_trayectoria.svg) | `rth_trayectoria.svg` | Retorno a casa (RTH) en alzado: subida, vuelo de vuelta y descenso | sección | 240 × 120 | Procedimientos de contingencia, pérdida de enlace C2 |

## Energía

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](bateria_lipo.svg) | `bateria_lipo.svg` | Batería LiPo inteligente con indicador de carga | alzado o frente | 120 × 120 | Energía, autonomía y gestión de baterías (OSO de mantenimiento) |
| ![](cargador.svg) | `cargador.svg` | Cargador de baterías con dos baterías y cable | alzado o frente | 120 × 120 | Energía, logística en campo |
| ![](generador.svg) | `generador.svg` | Generador eléctrico portátil | alzado o frente | 120 × 120 | Energía en campo, carga de baterías lejos de la red |

## Estación de acoplamiento

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](dock_abierto.svg) | `dock_abierto.svg` | Estación de acoplamiento (dock) abierta con el dron en la plataforma | alzado o frente | 120 × 120 | Operaciones automáticas, BVLOS sin piloto en campo |
| ![](dock_cerrado.svg) | `dock_cerrado.svg` | Estación de acoplamiento (dock) cerrada | alzado o frente | 120 × 120 | Operaciones automáticas, protección del dron y carga |

## Meteorología

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](mastil_meteo.svg) | `mastil_meteo.svg` | Mástil telescópico con anemómetro de cazoletas y veleta | alzado o frente | 120 × 120 | Condiciones meteorológicas de la operación, límites de viento |
| ![](manga_viento.svg) | `manga_viento.svg` | Manga de viento en su mástil | alzado o frente | 120 × 120 | Viento en superficie, zona de despegue y aterrizaje |

## Cargas de pago

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](gimbal_eo_ir.svg) | `gimbal_eo_ir.svg` | Estabilizador (gimbal) de tres ejes con cámara EO/IR | alzado o frente | 120 × 120 | Carga de pago de inspección, vigilancia y búsqueda (SAR) |
| ![](lidar.svg) | `lidar.svg` | Sensor LiDAR con su abanico de barrido y puntos sobre el terreno | alzado o frente | 120 × 120 | Cartografía, modelos digitales del terreno e inspección |
| ![](camara_multiespectral.svg) | `camara_multiespectral.svg` | Cámara multiespectral de cinco bandas con sensor de irradiancia | alzado o frente | 120 × 120 | Agricultura de precisión, índices de vegetación |
| ![](pulverizador.svg) | `pulverizador.svg` | Dron agrícola con depósito y barra de pulverización | alzado o frente | 120 × 120 | Tratamientos agrícolas, operaciones con mercancías peligrosas |
| ![](gancho_carga.svg) | `gancho_carga.svg` | Gancho de carga con cable y paquete | alzado o frente | 120 × 120 | Transporte de carga suspendida, caída de objetos |

## Detectar y evitar (DAA)

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](radar_daa.svg) | `radar_daa.svg` | Radar de detección (panel de antenas) con su barrido | alzado o frente | 120 × 120 | Detectar y evitar (DAA), vigilancia del espacio aéreo en tierra |
| ![](cono_deteccion.svg) | `cono_deteccion.svg` | Cono de detección delante del dron con una aeronave tripulada dentro | planta | 120 × 120 | DAA, distancia de detección y tiempo de maniobra |
| ![](adsb_in.svg) | `adsb_in.svg` | Receptor ADS-B In a bordo: el dron recibe la posición de una aeronave tripulada | alzado o frente | 240 × 120 | Conciencia del tráfico, mitigación táctica del riesgo aéreo |

## Lanzamiento y recuperación

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](catapulta.svg) | `catapulta.svg` | Catapulta de raíl con UAS de ala fija | alzado o frente | 240 × 120 | Lanzamiento de ala fija sin pista |
| ![](red_recuperacion.svg) | `red_recuperacion.svg` | Red de recuperación entre dos mástiles con UAS de ala fija | alzado o frente | 240 × 120 | Recuperación sin pista (buques, zonas confinadas) |
| ![](paracaidas_ala_fija.svg) | `paracaidas_ala_fija.svg` | Paracaídas de recuperación de un UAS de ala fija | alzado o frente | 120 × 120 | Recuperación de ala fija, aterrizaje sin pista |

## Operación cautiva

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](cautivo_cabrestante.svg) | `cautivo_cabrestante.svg` | Operación cautiva: cabrestante con cable hasta el dron | alzado o frente | 120 × 120 | Dron cautivo (tethered), contención física y alimentación por cable |

## Personas y operación

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](persona_piloto.svg) | `persona_piloto.svg` | Piloto a distancia con el mando | alzado o frente | 60 × 120 | Tripulación: piloto a distancia (formación, OSO), VLOS |
| ![](persona_observador.svg) | `persona_observador.svg` | Observador (VLOS) con la mano de visera | alzado o frente | 60 × 120 | Observador del espacio aéreo o de la aeronave, EVLOS |
| ![](persona_operador_fts.svg) | `persona_operador_fts.svg` | Operador del sistema de terminación de vuelo con su pulsador | alzado o frente | 60 × 120 | Tripulación con función de terminación (FTS) |
| ![](persona_tierra_chaleco.svg) | `persona_tierra_chaleco.svg` | Personal de tierra con chaleco de alta visibilidad | alzado o frente | 60 × 120 | Personal de apoyo, control de acceso a la zona controlada |
| ![](valla_cordon.svg) | `valla_cordon.svg` | Valla o cordón de balizamiento entre postes | alzado o frente | 240 × 120 | Zona controlada en tierra, contención de terceros (GRB) |
| ![](senal_zona_controlada.svg) | `senal_zona_controlada.svg` | Señal de zona controlada: operación con drones | alzado o frente | 120 × 120 | Balizamiento de la zona controlada en tierra |

## Esquemas de operación

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](esquema_vlos.svg) | `esquema_vlos.svg` | Esquema VLOS: piloto, línea de visión directa y dron | alzado o frente | 240 × 120 | Tipos de operación (VLOS), categoría abierta y STS-01 |
| ![](esquema_evlos.svg) | `esquema_evlos.svg` | Esquema EVLOS: piloto, observador y dron fuera de la vista del piloto | alzado o frente | 240 × 120 | Tipos de operación (EVLOS), observadores del espacio aéreo |
| ![](esquema_bvlos.svg) | `esquema_bvlos.svg` | Esquema BVLOS: piloto en la estación y dron detrás del horizonte visual, con enlace C2 | alzado o frente | 240 × 120 | Tipos de operación (BVLOS), STS-02, SORA |
| ![](volumen_operacional.svg) | `volumen_operacional.svg` | Volumen operacional en sección: geografía de vuelo (FG), volumen de contingencia (CV) y zona de amortiguación (GRB) | sección | 240 × 120 | SORA: volumen operacional y área de riesgo en tierra, con leyenda de colores |
| ![](volumen_operacional_noche.svg) | `volumen_operacional_noche.svg` | Volumen operacional en sección: geografía de vuelo (FG), volumen de contingencia (CV) y zona de amortiguación (GRB) con los colores para fondo oscuro | sección | 240 × 120 | SORA: volumen operacional y área de riesgo en tierra, con leyenda de colores |

## Espacio aéreo

| Miniatura | Archivo | Qué representa | Vista | Rejilla | Uso sugerido en presentaciones |
|---|---|---|---|---|---|
| ![](espacio_seccion.svg) | `espacio_seccion.svg` | Sección de espacio aéreo por capas: CTR, TMA, ATZ y zona restringida | sección | 240 × 120 | Espacio aéreo, ARC inicial, coordinación con el ATS |
| ![](helipuerto.svg) | `helipuerto.svg` | Helipuerto en planta: área de aproximación final (FATO), círculo y letra H | planta | 120 × 120 | Obstáculos y tráfico de helicópteros (HEMS), zonas geográficas |
| ![](aerodromo.svg) | `aerodromo.svg` | Aeródromo en planta: pista con umbrales, eje y designadores | planta | 120 × 120 | Proximidad de aeródromos, ATZ y CTR, zonas geográficas |
| ![](zona_geografica_uas.svg) | `zona_geografica_uas.svg` | Zona geográfica UAS en planta con borde rayado y dron | planta | 120 × 120 | Zonas geográficas (Real Decreto 517/2024, ENAIRE Drones) |
| ![](notam.svg) | `notam.svg` | Aviso NOTAM: documento con zona circular y vigencia | alzado o frente | 120 × 120 | Información aeronáutica, reservas de espacio aéreo, planificación del vuelo |

Medidas y fuentes: no aplica (iconos genéricos en rejilla, sin modelo real).
