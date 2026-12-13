# Plan de redacción · CS-BRISA (el paper)

Documento: «CS-BRISA: especificación de certificación propuesta para un UAS de ala fija eléctrico, perfilador autónomo de viento y cizalladura bajo 500 m en aeropuerto». Autor: Eden Rochman Sharabi. Afiliación: Máster Universitario en Sistemas de Aeronaves no Tripuladas y Tecnologías Asociadas, Universitat Politècnica de València. Asignatura: Configuración de Aeronaves no Tripuladas UAS. Sin fecha. BRISA es el nombre propio de la aeronave.
Principal: `cs/CS_BRISA.tex` (lo ensambla el agente final). Secciones en `cs/texto/`. Medimos contra `rubrica_propia.md`.

## Convenciones comunes (innegociables)
- Cifras de diseño siempre por macro de `cs/tablas/valores.tex` (`\vNombre`), nunca tecleadas. Etiquetas: `\etiqR` requisito, `\etiqE` decisión de escenario, `\etiqD` derivado, `\etiqC` citado. Cifras de otros sistemas o de normas: con `\citep{clave}` y presentes en `sistemas_similares.csv`, `cs/datos/ala_fija_similares.csv` o `cs/datos/normativa_cs.csv`.
- Clave de cita = `r` + 8 primeros hex de sha1 de la URL del CSV (`cs/datos/refs_map.csv` mapea url a clave; `cs/datos/referencias.bib` es la bibliografía).
- Requisitos con `\requisito{numero}{titulo}{texto}{base}{accion}`, y `\amc{}{}{}{}` y `\gm{}{}{}{}` (definidos en `cs/estilo_cs.tex`). Numeración BRISA.2xxx siguiendo CS-23 enmienda 6. Texto propio y breve (hasta unas 100 palabras): se parafrasea y se cita, NUNCA se copia texto de las CS de EASA ni de JARUS (el PDF de CS-LUAS prohíbe copiar). `accion` es copia, adapta o crea, con la razón en la base.
- Reglas de redacción: sin «—», «–» ni «--» (rangos con guion simple pegado); sin mención a herramientas de generación de texto; español técnico y llano, sin frases hechas ni «no es X sino Y»; abreviaturas desarrolladas en su primer uso (siglas verificadas en `cs/datos/siglas.csv`) y recogidas en la lista de símbolos; coma decimal y `\,` antes de la unidad; porcentajes `\vXXX\,\%`; prohibido «no encontrado», «sin dato», «no publicado». Cada afirmación normativa dice de qué documento sale.
- Figuras y tablas con leyenda que explica cada símbolo, y pie «Fuente:». Etiquetas ya existentes: tablas `tab:ficha_diseno`, `tab:balance_energia`, `tab:validacion`, `tab:sensibilidad` (y las de geometría y ráfaga que cree el agente A3); figura `fig:vn`; las vistas de la aeronave vendrán de Fusion 360 (`cs/figuras/`).
- Datos de la misión: el estudio previo del multirrotor está archivado en `previo/` y NO se menciona en el cuerpo; solo se reutilizan los datos de entorno de `sistemas_similares.csv` si encajan.

## Estructura y reparto
| Archivo | Contenido | Criterios |
|---|---|---|
| `texto/00_simbolos.tex` | Lista de símbolos y siglas | 7 |
| `texto/01_introduccion.tex` | Objeto y alcance, cómo cumple el enunciado, documentos base globales, método y etiquetas, guía de lectura | 7, 12 |
| `texto/02_mision.tex` | Misión: perfilador de viento y cizalladura en la senda de aproximación; concepto de operación en aeropuerto; justificación de la categoría certificada (art. 40 del Reglamento 2019/947 y UD4); por qué ala fija (UD2: el relevamiento atmosférico es un uso del ala fija; no hace falta vuelo estacionario) y por qué eléctrica (UD5); análogos (ArcticShark en Pendleton, ALADINA en Braunschweig, Penguin BE) | 2, 11 |
| `texto/03_diseno.tex` | Ficha de diseño; geometría y tres vistas acotadas; dimensionado y energía con validación y sensibilidad; sistemas según UD3 (estructura y materiales, propulsión eléctrica y batería, aviónica y navegación, carga fija de sensores, enlace C2, estación de tierra, base automática, seguridad y DAA) con diagrama de bloques | 1, 3, 10, 11 |
| `texto/04_intro_cs.tex` | Estructura de la CS, subpartes A a I con su nomenclatura, cómo se lee un requisito y tabla apartado, documento, acción, razón | 3, 4 |
| `texto/05a_cs_ab.tex` | Subparte A General (aplicabilidad, definiciones, escenario, medios de cumplimiento) y B Flight (masa y CG, pérdida, controlabilidad, despegue y aterrizaje automáticos, vibración, limitaciones y la envolvente meteorológica certificada, que se CREA) | 4 |
| `texto/05b_cs_dhi.tex` | Subparte D Design and Construction, E Powerplant (eléctrica, baterías, energía y reserva), F Systems and Equipment (aviónica, C2, terminación de vuelo, sensores de carga útil), G Flight crew interface and other information, H enlace de mando y control, I detección y evitación y equipos auxiliares (base automática) | 4 |
| `texto/05c_cs_c.tex` | Subparte C Structures (factor de seguridad 1,5, envolvente V-n, ráfagas, cargas de aterrizaje e impacto, fatiga por ciclos de ráfaga); la escribe el agente de apéndices porque depende de los cálculos de ráfaga | 4, 5 |
| `texto/06_apendices.tex` | Apéndice A: instrucciones de aeronavegabilidad continuada. Apéndice B: AMC de cargas por ráfaga con el ejemplo trabajado de principio a fin (entradas, fórmula, resultado, criterio) y un GM de la envolvente meteorológica; AMC de energía y reserva | 5 |
| `texto/07_mantenimiento.tex` | Nota breve de mantenimiento: sistemas principales, baterías de ion litio, calibración de sensores, inspección tras ráfaga extrema, y tabla de programa (tarea, intervalo, referencia) | 6 |

Cifras tecleadas en un requisito (por ejemplo «no inferior a 15 m/s»): solo si son de otra fuente con `\citep` o derivan de macros; si es una decisión de la CS sin macro, se expresa como límite que el solicitante debe declarar, con el valor de referencia del análogo citado.

## Datos y orígenes
- Normativa: `cs/datos/normativa_cs.csv` (filas P01 a P09 son la propuesta de subpartes con base y acción por apartado; G01 a G16, ráfagas; E, J, R, M, F, S, D) y su auditoría `cs/datos/auditoria_normativa.md`. Hallazgos a respetar: la SC Light-UAS no tiene artículo de ráfaga; para ráfagas la base es CS-23 enmienda 4 (aceptada como AMC2 por la enmienda 6), CS-VLA 341 en SI y el AMC de CS-LUAS.341 de JARUS; no hay requisito numérico de cizalladura para UAS (la FAA lo cubre con demostración en vuelo y limitaciones en el manual): de ahí que BRISA cree una envolvente meteorológica certificada.
- Aeronave: `cs/tablas/valores.tex` y tablas generadas; datos de similares en `cs/datos/ala_fija_similares.csv`.
