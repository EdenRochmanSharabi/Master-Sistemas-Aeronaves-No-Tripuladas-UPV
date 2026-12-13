# Rúbrica propia para un 10 · Trabajo de Configuración de UAS

Origen: el enunciado, las unidades 1 a 5 del curso y la rúbrica de otra asignatura (Certificación y Mantenimiento de UAS, `UAS Certification and Maintenance/trabajo/rubrica_trabajo.pdf`), que no encaja del todo pero fija un patrón útil: el contenido de la CS pesa la mitad, y estructura, lenguaje y presentación multiplican la nota. La rúbrica oficial de esta asignatura se facilitará antes de la presentación: cuando llegue, se contrasta y se corrige esto.

Regla de uso: ningún criterio se da por cumplido sin evidencia comprobable. Cada tanda de trabajo se mide contra esta tabla. Antes de entregar, un agente distinto del que redactó puntúa cada criterio de 0 a 10 y se corrige hasta que ninguno baje de 9. Aeronave de la CS: ala fija eléctrica convencional (decisión del profesor y del autor); el multirrotor no aparece en el documento.

## A. Contenido (pesos orientativos tomados de la otra rúbrica)

| # | Peso | Criterio | Un 10 significa | Cómo se comprueba | Estado |
|---|---|---|---|---|---|
| 1 | 10 % | Diseño del UAS | Ficha en tabla con misión, tipo, MTOM, envergadura, superficie alar, alargamiento, propulsión, batería, altitud, carga útil, velocidades y autonomía. Unidades correctas, diseño propio y justificado con similares | Tabla única; cada cifra con fuente, (E) o fórmula (D); unidades revisadas | Pendiente |
| 2 | 10 % | Misión del UAS | Misión definida con claridad (perfilador autónomo de viento y cizalladura bajo 500 m en aproximación) y categoría certificada justificada con el artículo de 2019/947 y la UD4 | Sección con perfil de misión, ConOps y cita al articulado | Pendiente |
| 3 | 5 % | Introducción a la CS | Todas las subpartes presentadas con nomenclatura correcta, y dibujo de la aeronave completo y acotado (tres vistas) con todos los parámetros correctos | Índice de subpartes contra CS-23 y SC Light-UAS; dibujo con cotas | Pendiente |
| 4 | 50 % | Contenido de la CS | Todas las subpartes cumplimentadas con requisitos breves y justificación ligada a la misión; varios documentos existentes referenciados por apartado y adaptados o completados con contenido propio; tabla apartado, documento, acción (copia, adapta, crea) y razón | Cada apartado trazable; lectura cruzada con `cs/datos/normativa_cs.csv` | Pendiente |
| 5 | 10 % | Apéndices | Un AMC y un GM relevantes, justificados con fórmulas y su aplicación a la aeronave. El ejemplo del aspecto más relevante (cargas por ráfaga y cizalladura, envolvente V-n) es el AMC trabajado de principio a fin | Apéndice con entradas, fórmula, resultado y criterio de cumplimiento | Pendiente |
| 6 | 15 % | Mantenimiento | Nota suficiente que cubre los sistemas principales (estructura, propulsión eléctrica y baterías, aviónica, enlace de mando y control, sensores) más una tabla con el programa de mantenimiento propuesto (tarea, intervalo, referencia) | Nota con tabla, apoyada en el apéndice de aeronavegabilidad continuada | Pendiente |

## B. Factores que multiplican la nota

| # | Peso | Criterio | Un 10 significa | Cómo se comprueba | Estado |
|---|---|---|---|---|---|
| 7 | 40 % | Estructura | Portada, índice, lista de símbolos, introducción, cuerpo, apéndices y bibliografía, todos correctos | Lista de elementos presentes | Pendiente |
| 8 | 30 % | Lenguaje | Cero errores gramaticales y lenguaje técnicamente correcto; reglas de redacción del autor (sin rayas largas, abreviaturas desarrolladas, sin frases hechas) | Comprobaciones automáticas más lectura completa | Pendiente |
| 9 | 30 % | Presentación | Formato consistente, figuras y ecuaciones legibles, exportación correcta a PDF, sin restos de versiones previas | Revisión página a página con imágenes | Pendiente |

Nota final del documento = nota de la tabla A por la suma de los pesos de la tabla B.

## C. Criterios propios (los que separan un 9 de un 10)

| # | Criterio | Un 10 significa | Cómo se comprueba | Estado |
|---|---|---|---|---|
| 10 | Energía y forma | Balance de energía de la misión completa con reserva y dimensionado coherente (carga alar, velocidad de pérdida, crucero, aproximación), contrastado con similares reales | Tabla de dimensionado reproducible desde los datos; contraste con `cs/datos/ala_fija_similares.csv` | Pendiente |
| 11 | Coherencia con el curso | La aeronave se justifica con UD2 (por qué ala fija), UD3 (sistemas), UD4 (clasificación) y UD5 (propulsión eléctrica y baterías) | Cada unidad citada donde corresponde | Pendiente |
| 12 | Rigor de los datos | Toda cifra con fuente abierta, derivada con fórmula o parámetro de escenario etiquetado; contradicciones entre fuentes declaradas; sin plagio: el texto de las CS de EASA se cita y se adapta, no se copia | Revisión cruzada contra los CSV | Parcial |
| 13 | Nada antiguo ni sin revisar | Ningún resto de versiones previas, cifra desactualizada o texto sin contexto en el documento ni en la presentación | Lista de archivos vigentes; el multirrotor archivado en `previo/` | Pendiente |
| 14 | Entrega limpia | Solo el documento y la presentación, sin archivos de cálculos (lo pide el enunciado). La presentación se entrega en dos versiones, completa (sin tope) y ligera para subir: ningún archivo de la ligera pasa de 20 MB, que es el límite de subida del autor (objetivo 15 MB como máximo) | Carpeta de entrega con dos archivos; tamaño real de cada uno | Pendiente |
| 15 | Presentación de 5 minutos | Obligatoria (enunciado y autor). Entre 6 y 8 diapositivas con el lenguaje visual del máster, un mensaje por diapositiva, todos los apartados del paper representados, mismas cifras que el paper, ensayada dentro de 5 minutos. Incluye el dron en 3D (Fusion 360 para el modelo con las cotas del dimensionado, Blender para animaciones, transiciones y escenarios). Se hace después de cerrar el paper | Guion con tiempos que suma 5 minutos o menos; cifras cruzadas con el paper; revisión visual de cada diapositiva | Pendiente (tras el paper) |
| 16 | Preguntas del profesorado | Hoja con las diez preguntas más probables y su respuesta con cifra y fuente, fuera de la entrega. Se prepara al final con el paper terminado | Hoja de apoyo | Pendiente (tras el paper) |
| 17 | Revisión independiente | Un agente distinto puntúa todo contra esta tabla y ningún criterio queda por debajo de 9 | Informe de auditoría con la puntuación por criterio | Pendiente |

## Decisiones tomadas
Ejemplo del aspecto más relevante: cargas por ráfaga y cizalladura. White paper del multirrotor: archivado en `previo/`, sus datos útiles se reutilizan en la sección de misión. Estructura del código: `design.json` con las capas núcleo, salida y entrada.
