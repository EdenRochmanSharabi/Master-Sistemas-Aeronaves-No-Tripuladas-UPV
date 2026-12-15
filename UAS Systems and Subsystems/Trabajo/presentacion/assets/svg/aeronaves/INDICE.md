# Aeronaves tripuladas

Dibujos técnicos propios de aeronaves tripuladas en planta y de perfil (y de frente en parapente y paramotor), para las presentaciones del máster: espacio aéreo, riesgo aéreo (ARC), mitigación táctica, comparación de tamaños con los drones.

Convenciones:

- Escala real: 1 unidad = 1 mm, viewBox centrado en (0, 0). Se pueden poner varias piezas a la misma escala copiando su contenido o con `<img>` y el mismo factor de tamaño.
- Planta con la proa arriba y babor a la izquierda (como `../dron.svg`). Perfil visto desde babor, con la proa a la izquierda. Frontal visto desde delante.
- Trazo `currentColor` con `vector-effect="non-scaling-stroke"`: el color se cambia con CSS (`svg { color: #9FB4C7 }`); el atributo `color="#424A50"` del svg es solo el valor por defecto para `<img>`. Rellenos únicamente en las cabinas, con `currentColor` a opacidad baja.
- Luces de navegación con la clase `luz`: roja a babor, verde a estribor, blanca atrás y anticolisión roja (baliza). El parapente, el paramotor y el globo no llevan.
- Las líneas ocultas se quitan con máscaras (`mask`) cuyos identificadores llevan el nombre del archivo, para que no choquen si se insertan varias piezas en la misma página.
- Medidas principales (envergadura o diámetro del rotor, longitud y altura) oficiales del fabricante. El resto de proporciones son aproximadas: son dibujos propios, sin calcar planos ni fotos y sin logotipos. Los nombres de modelo solo identifican el tipo.
- En los helicópteros la longitud es con los rotores girando (valor D) y la anchura en planta es el diámetro del rotor principal.
- Se regeneran todas con `python3 generar_aeronaves.py` (medidas en el diccionario `MEDIDAS`).

## Piezas

| Miniatura | Archivo | Qué representa | Vista | Escala | Medidas usadas | Fuente (consulta) | Genérico | Uso sugerido |
|---|---|---|---|---|---|---|---|---|
| ![](cessna172_planta.svg) | `cessna172_planta.svg` | Avioneta de ala alta tipo Cessna 172 (Skyhawk) | planta | 1 unidad = 1 mm | Envergadura 11,00 m · longitud 8,28 m · altura 2,72 m · hélice 1,93 m | <https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/skyhawk_product_card.ashx> (27/09/2026) | no | Aviación general, tráfico VFR a baja altura, ARC y mitigación táctica |
| ![](cessna172_lateral.svg) | `cessna172_lateral.svg` | Avioneta de ala alta tipo Cessna 172 (Skyhawk) | lateral | 1 unidad = 1 mm | Envergadura 11,00 m · longitud 8,28 m · altura 2,72 m · hélice 1,93 m | <https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/skyhawk_product_card.ashx> (27/09/2026) | no | Aviación general, tráfico VFR a baja altura, ARC y mitigación táctica |
| ![](piper_pa28_planta.svg) | `piper_pa28_planta.svg` | Avioneta de ala baja tipo Piper PA-28 (Archer) | planta | 1 unidad = 1 mm | Envergadura 10,82 m · longitud 7,32 m · altura 2,21 m (35 ft 6 in, 24 ft, 7 ft 3 in) | <https://www.piper.com/wp-content/uploads/2023/01/2023_Archer-TX-Single-Spec-Sheet_no-pricing.pdf> (27/09/2026) | no | Aviación general, escuelas de vuelo, encuentros con tráfico tripulado |
| ![](piper_pa28_lateral.svg) | `piper_pa28_lateral.svg` | Avioneta de ala baja tipo Piper PA-28 (Archer) | lateral | 1 unidad = 1 mm | Envergadura 10,82 m · longitud 7,32 m · altura 2,21 m (35 ft 6 in, 24 ft, 7 ft 3 in) | <https://www.piper.com/wp-content/uploads/2023/01/2023_Archer-TX-Single-Spec-Sheet_no-pricing.pdf> (27/09/2026) | no | Aviación general, escuelas de vuelo, encuentros con tráfico tripulado |
| ![](ultraligero_planta.svg) | `ultraligero_planta.svg` | Ultraligero de ala alta con tren triciclo | planta | 1 unidad = 1 mm | Envergadura 9,60 m · longitud 6,40 m · altura 2,40 m | Sin fuente | sí | Aviación deportiva y ligera, aeródromos de ultraligeros |
| ![](ultraligero_lateral.svg) | `ultraligero_lateral.svg` | Ultraligero de ala alta con tren triciclo | lateral | 1 unidad = 1 mm | Envergadura 9,60 m · longitud 6,40 m · altura 2,40 m | Sin fuente | sí | Aviación deportiva y ligera, aeródromos de ultraligeros |
| ![](planeador_planta.svg) | `planeador_planta.svg` | Planeador de clase estándar de 15 m | planta | 1 unidad = 1 mm | Envergadura 15,00 m · longitud 6,70 m · altura 1,40 m | Sin fuente (envergadura de la clase estándar) | sí | Vuelo sin motor, tráfico no cooperativo (sin transpondedor) |
| ![](planeador_lateral.svg) | `planeador_lateral.svg` | Planeador de clase estándar de 15 m | lateral | 1 unidad = 1 mm | Envergadura 15,00 m · longitud 6,70 m · altura 1,40 m | Sin fuente (envergadura de la clase estándar) | sí | Vuelo sin motor, tráfico no cooperativo (sin transpondedor) |
| ![](atr72_planta.svg) | `atr72_planta.svg` | Turbohélice regional tipo ATR 72-600 | planta | 1 unidad = 1 mm | Envergadura 27,05 m · longitud 27,17 m · altura 7,65 m · hélices 3,93 m · ejes de motor a 8,10 m | <https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf> (27/09/2026) | no | Tráfico comercial regional, aproximaciones a aeródromos, CTR |
| ![](atr72_lateral.svg) | `atr72_lateral.svg` | Turbohélice regional tipo ATR 72-600 | lateral | 1 unidad = 1 mm | Envergadura 27,05 m · longitud 27,17 m · altura 7,65 m · hélices 3,93 m · ejes de motor a 8,10 m | <https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf> (27/09/2026) | no | Tráfico comercial regional, aproximaciones a aeródromos, CTR |
| ![](a320_planta.svg) | `a320_planta.svg` | Avión comercial de fuselaje estrecho tipo Airbus A320neo | planta | 1 unidad = 1 mm | Envergadura 35,80 m · longitud 37,57 m · altura 11,76 m · fuselaje 3,95 m | <https://www.aircraft.airbus.com/en/aircraft/a320-family/a320neo> (27/09/2026) | no | Tráfico comercial, entornos de aeropuerto, TMA |
| ![](a320_lateral.svg) | `a320_lateral.svg` | Avión comercial de fuselaje estrecho tipo Airbus A320neo | lateral | 1 unidad = 1 mm | Envergadura 35,80 m · longitud 37,57 m · altura 11,76 m · fuselaje 3,95 m | <https://www.aircraft.airbus.com/en/aircraft/a320-family/a320neo> (27/09/2026) | no | Tráfico comercial, entornos de aeropuerto, TMA |
| ![](b787_planta.svg) | `b787_planta.svg` | Avión de fuselaje ancho tipo Boeing 787-9 | planta | 1 unidad = 1 mm | Envergadura 60,12 m · longitud 62,81 m · altura 17,02 m · fuselaje 5,77 m · estabilizador 19,81 m · motores a 19,62 m | <https://www.boeing.com/content/dam/boeing/v2/airports/acaps/787_Rev_P.pdf> (27/09/2026) (D6-58333 Rev P, §2.2.2) | no | Tráfico comercial de largo radio, comparación de escalas |
| ![](b787_lateral.svg) | `b787_lateral.svg` | Avión de fuselaje ancho tipo Boeing 787-9 | lateral | 1 unidad = 1 mm | Envergadura 60,12 m · longitud 62,81 m · altura 17,02 m · fuselaje 5,77 m · estabilizador 19,81 m · motores a 19,62 m | <https://www.boeing.com/content/dam/boeing/v2/airports/acaps/787_Rev_P.pdf> (27/09/2026) (D6-58333 Rev P, §2.2.2) | no | Tráfico comercial de largo radio, comparación de escalas |
| ![](canadair_planta.svg) | `canadair_planta.svg` | Avión anfibio de extinción tipo Canadair CL-415 (DHC-515) | planta | 1 unidad = 1 mm | Envergadura 28,60 m · longitud 19,80 m · altura 9,02 m · estabilizador 10,97 m · hélices 3,97 m | <https://dehavilland.com/wp-content/uploads/2025/01/DHC-515_Spec_Sheet_v14_DIGITAL.pdf> (27/09/2026) (hoja del DHC-515, derivado del CL-415) | no | Incendios forestales, espacio aéreo reservado para extinción, prohibición de volar drones |
| ![](canadair_lateral.svg) | `canadair_lateral.svg` | Avión anfibio de extinción tipo Canadair CL-415 (DHC-515) | lateral | 1 unidad = 1 mm | Envergadura 28,60 m · longitud 19,80 m · altura 9,02 m · estabilizador 10,97 m · hélices 3,97 m | <https://dehavilland.com/wp-content/uploads/2025/01/DHC-515_Spec_Sheet_v14_DIGITAL.pdf> (27/09/2026) (hoja del DHC-515, derivado del CL-415) | no | Incendios forestales, espacio aéreo reservado para extinción, prohibición de volar drones |
| ![](reactor_militar_planta.svg) | `reactor_militar_planta.svg` | Reactor militar monoplaza bimotor | planta | 1 unidad = 1 mm | Envergadura 10,00 m · longitud 15,00 m · altura 4,80 m | Sin fuente | sí | Zonas militares, vuelos a baja cota, espacio aéreo segregado |
| ![](reactor_militar_lateral.svg) | `reactor_militar_lateral.svg` | Reactor militar monoplaza bimotor | lateral | 1 unidad = 1 mm | Envergadura 10,00 m · longitud 15,00 m · altura 4,80 m | Sin fuente | sí | Zonas militares, vuelos a baja cota, espacio aéreo segregado |
| ![](h135_planta.svg) | `h135_planta.svg` | Helicóptero ligero HEMS tipo Airbus H135 | planta | 1 unidad = 1 mm | Rotor 10,40 m · longitud con rotores girando 12,26 m · altura 3,90 m | <https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h135/h135-technical-information> (27/09/2026) | no | Emergencias médicas (HEMS), helipuertos de hospital, mitigación táctica |
| ![](h135_lateral.svg) | `h135_lateral.svg` | Helicóptero ligero HEMS tipo Airbus H135 | lateral | 1 unidad = 1 mm | Rotor 10,40 m · longitud con rotores girando 12,26 m · altura 3,90 m | <https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h135/h135-technical-information> (27/09/2026) | no | Emergencias médicas (HEMS), helipuertos de hospital, mitigación táctica |
| ![](h145_planta.svg) | `h145_planta.svg` | Helicóptero medio tipo Airbus H145 (D3, cinco palas) | planta | 1 unidad = 1 mm | Rotor 10,80 m · longitud con rotores girando 13,54 m · altura 3,98 m · fuselaje 11,69 m | <https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h145/h145-technical-information> (27/09/2026); altura y fuselaje: <https://www.globalair.com/aircraft-for-sale/specifications?specid=1591> (27/09/2026) | no | HEMS, policía, trabajos aéreos |
| ![](h145_lateral.svg) | `h145_lateral.svg` | Helicóptero medio tipo Airbus H145 (D3, cinco palas) | lateral | 1 unidad = 1 mm | Rotor 10,80 m · longitud con rotores girando 13,54 m · altura 3,98 m · fuselaje 11,69 m | <https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h145/h145-technical-information> (27/09/2026); altura y fuselaje: <https://www.globalair.com/aircraft-for-sale/specifications?specid=1591> (27/09/2026) | no | HEMS, policía, trabajos aéreos |
| ![](aw139_planta.svg) | `aw139_planta.svg` | Helicóptero de salvamento (SAR) tipo Leonardo AW139, con grúa, foco y torreta EO/IR | planta | 1 unidad = 1 mm | Rotor 13,80 m · longitud con rotores girando 16,66 m · altura 4,98 m · anchura 2,26 m · rotor de cola 2,7 m (aprox.) | <https://hevilift.com/wp-content/uploads/2020/02/AW139.pdf> (27/09/2026) (hoja técnica del operador) | no | Salvamento (SAR), búsqueda, operaciones en costa y montaña |
| ![](aw139_lateral.svg) | `aw139_lateral.svg` | Helicóptero de salvamento (SAR) tipo Leonardo AW139, con grúa, foco y torreta EO/IR | lateral | 1 unidad = 1 mm | Rotor 13,80 m · longitud con rotores girando 16,66 m · altura 4,98 m · anchura 2,26 m · rotor de cola 2,7 m (aprox.) | <https://hevilift.com/wp-content/uploads/2020/02/AW139.pdf> (27/09/2026) (hoja técnica del operador) | no | Salvamento (SAR), búsqueda, operaciones en costa y montaña |
| ![](parapente_planta.svg) | `parapente_planta.svg` | Parapente con piloto sentado | planta | 1 unidad = 1 mm | Envergadura plana 11,3 m · proyectada 9,0 m · cuerda central 2,8 m · altura 7,6 m | Sin fuente | sí | Vuelo libre, tráfico no cooperativo, zonas de despegue de parapente |
| ![](parapente_lateral.svg) | `parapente_lateral.svg` | Parapente con piloto sentado | lateral | 1 unidad = 1 mm | Envergadura plana 11,3 m · proyectada 9,0 m · cuerda central 2,8 m · altura 7,6 m | Sin fuente | sí | Vuelo libre, tráfico no cooperativo, zonas de despegue de parapente |
| ![](parapente_frontal.svg) | `parapente_frontal.svg` | Parapente con piloto sentado | frontal | 1 unidad = 1 mm | Envergadura plana 11,3 m · proyectada 9,0 m · cuerda central 2,8 m · altura 7,6 m | Sin fuente | sí | Vuelo libre, tráfico no cooperativo, zonas de despegue de parapente |
| ![](paramotor_lateral.svg) | `paramotor_lateral.svg` | Paramotor de mochila (la planta coincide con la del parapente) | lateral | 1 unidad = 1 mm | Ala como el parapente · jaula de 1,3 m · altura 7,6 m | Sin fuente | sí | Vuelo ligero motorizado a baja altura |
| ![](paramotor_frontal.svg) | `paramotor_frontal.svg` | Paramotor de mochila (la planta coincide con la del parapente) | frontal | 1 unidad = 1 mm | Ala como el parapente · jaula de 1,3 m · altura 7,6 m | Sin fuente | sí | Vuelo ligero motorizado a baja altura |
| ![](globo_planta.svg) | `globo_planta.svg` | Globo aerostático de aire caliente de unos 3 000 m³ | planta | 1 unidad = 1 mm | Diámetro 17,5 m · altura total 23,4 m con la barquilla | Sin fuente | sí | Globos turísticos a baja altura, tráfico lento y sin maniobra lateral |
| ![](globo_lateral.svg) | `globo_lateral.svg` | Globo aerostático de aire caliente de unos 3 000 m³ | lateral | 1 unidad = 1 mm | Diámetro 17,5 m · altura total 23,4 m con la barquilla | Sin fuente | sí | Globos turísticos a baja altura, tráfico lento y sin maniobra lateral |
| ![](comparacion_ligeras_helicopteros.svg) | `comparacion_ligeras_helicopteros.svg` | Hoja de comparación en planta: planeador, Cessna 172, PA-28, ultraligero, parapente, AW139, H145, H135 y el dron M350 de `../dron.svg` | planta | misma escala, 1 unidad = 1 mm, escala gráfica de 0 a 20 m | Las de cada pieza | Las de cada pieza | en parte | Tamaño del dron frente a la aviación ligera y los helicópteros |
| ![](comparacion_comerciales.svg) | `comparacion_comerciales.svg` | Hoja de comparación en planta: Boeing 787-9, A320neo, Canadair, ATR 72, Cessna 172 y H135 | planta | misma escala, 1 unidad = 1 mm, escala gráfica de 0 a 40 m | Las de cada pieza | Las de cada pieza | no | Tamaños de la aviación comercial y de extinción |
| ![](pulverizador_caso_d_planta.svg) | `pulverizador_caso_d_planta.svg` | Pulverizador agrícola eléctrico no tripulado de ala alta con cuatro hélices tripala en el ala (caso D del trabajo UAS de Sistemas y Subsistemas). Dibujo a mano, fuera de `generar_aeronaves.py` | planta | 1 unidad = 1 mm | Envergadura 13,57 m · cuerda media 1,51 m · hélices 1,30 m · longitud ≈7,08 m · cola horizontal ≈3,85 × 0,96 m · brazo de cola ≈3,7 m · fuselaje ≈1,0 m · hélices a ≈1,6 y ≈3,3 m del eje · barra del 80 % de la envergadura | Memoria del trabajo UAS (B1, `valores_B1.tex` y `datos_B1.json`); lo estimado, de `Respuesta_B1_a_B2.tex` (Raymer) y de `presentacion/3d/datos_3d.json` (escenario de dibujo) | no | Marca de agua `data-dron` del tema campo, aplicación agrícola |

## Comprobación de escala

Medida en el navegador (`getBBox()` del grupo `data-medir="estructura"`, sin luces) frente a la medida oficial; tolerancia del 2 %.

| Archivo | Medida horizontal (SVG / oficial) | Medida vertical (SVG / oficial) |
|---|---|---|
| `a320_planta.svg` | envergadura 35,80 / 35,80 m (+0,0 %) | longitud 37,65 / 37,57 m (+0,2 %) |
| `atr72_planta.svg` | envergadura 27,05 / 27,05 m (+0,0 %) | longitud 27,21 / 27,17 m (+0,2 %) |
| `aw139_planta.svg` | envergadura 13,80 / 13,80 m (+0,0 %) | longitud 16,70 / 16,66 m (+0,2 %) |
| `b787_planta.svg` | envergadura 60,12 / 60,12 m (+0,0 %) | longitud 62,81 / 62,81 m (+0,0 %) |
| `canadair_planta.svg` | envergadura 28,60 / 28,60 m (+0,0 %) | longitud 19,97 / 19,80 m (+0,8 %) |
| `cessna172_planta.svg` | envergadura 11,00 / 11,00 m (+0,0 %) | longitud 8,28 / 8,28 m (+0,0 %) |
| `globo_planta.svg` | envergadura 17,50 / 17,50 m (+0,0 %) | longitud 17,50 / 17,50 m (+0,0 %) |
| `h135_planta.svg` | envergadura 10,40 / 10,40 m (+0,0 %) | longitud 12,32 / 12,26 m (+0,5 %) |
| `h145_planta.svg` | envergadura 10,80 / 10,80 m (+0,0 %) | longitud 13,61 / 13,54 m (+0,5 %) |
| `parapente_planta.svg` | envergadura 9,07 / 9,00 m (+0,8 %) | longitud 2,80 / 2,80 m (+0,0 %) |
| `piper_pa28_planta.svg` | envergadura 10,82 / 10,82 m (+0,0 %) | longitud 7,33 / 7,32 m (+0,1 %) |
| `planeador_planta.svg` | envergadura 15,00 / 15,00 m (+0,0 %) | longitud 6,70 / 6,70 m (+0,0 %) |
| `reactor_militar_planta.svg` | envergadura 10,00 / 10,00 m (+0,0 %) | longitud 15,01 / 15,00 m (+0,1 %) |
| `ultraligero_planta.svg` | envergadura 9,60 / 9,60 m (+0,0 %) | longitud 6,40 / 6,40 m (+0,0 %) |
| `a320_lateral.svg` | longitud 37,70 / 37,57 m (+0,3 %) | altura 11,76 / 11,76 m (+0,0 %) |
| `atr72_lateral.svg` | longitud 27,24 / 27,17 m (+0,3 %) | altura 7,65 / 7,65 m (+0,0 %) |
| `aw139_lateral.svg` | longitud 16,66 / 16,66 m (+0,0 %) | altura 4,98 / 4,98 m (+0,0 %) |
| `b787_lateral.svg` | longitud 62,81 / 62,81 m (+0,0 %) | altura 17,02 / 17,02 m (+0,0 %) |
| `canadair_lateral.svg` | longitud 19,80 / 19,80 m (+0,0 %) | altura 9,02 / 9,02 m (+0,0 %) |
| `cessna172_lateral.svg` | longitud 8,28 / 8,28 m (+0,0 %) | altura 2,72 / 2,72 m (+0,0 %) |
| `globo_lateral.svg` | longitud 17,51 / 17,50 m (+0,1 %) | altura 23,40 / 23,40 m (+0,0 %) |
| `h135_lateral.svg` | longitud 12,26 / 12,26 m (+0,0 %) | altura 3,91 / 3,90 m (+0,3 %) |
| `h145_lateral.svg` | longitud 13,54 / 13,54 m (+0,0 %) | altura 3,99 / 3,98 m (+0,3 %) |
| `paramotor_lateral.svg` | longitud 2,80 / 2,80 m (+0,2 %) | altura 7,60 / 7,60 m (+0,0 %) |
| `parapente_lateral.svg` | longitud 2,80 / 2,80 m (+0,2 %) | altura 7,60 / 7,60 m (+0,0 %) |
| `piper_pa28_lateral.svg` | longitud 7,32 / 7,32 m (+0,0 %) | altura 2,21 / 2,21 m (+0,0 %) |
| `planeador_lateral.svg` | longitud 6,71 / 6,70 m (+0,2 %) | altura 1,40 / 1,40 m (+0,0 %) |
| `reactor_militar_lateral.svg` | longitud 15,00 / 15,00 m (+0,0 %) | altura 4,80 / 4,80 m (+0,0 %) |
| `ultraligero_lateral.svg` | longitud 6,40 / 6,40 m (+0,0 %) | altura 2,40 / 2,40 m (+0,0 %) |
| `paramotor_frontal.svg` | envergadura 9,05 / 9,00 m (+0,6 %) | altura 7,60 / 7,60 m (+0,0 %) |
| `parapente_frontal.svg` | envergadura 9,05 / 9,00 m (+0,6 %) | altura 7,60 / 7,60 m (+0,0 %) |

Todas dentro del 2 %. Las pequeñas diferencias en la longitud vienen del redondeo de las curvas de proa y del contorno de las palas en planta.
