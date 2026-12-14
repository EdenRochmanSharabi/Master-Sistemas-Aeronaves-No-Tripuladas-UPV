# Bitácora · Misión BRISA

## 2026-11-16
- Misión definida: perfiles de brisa marina 0 a 500 m en el Campus de Gandia.
- Primer plan (7 pág.) y listado de características (5 pág.) en LaTeX con estilo de presentación; revisados con agy.
- El autor pide estilo white paper científico y ningún dato sin resolver: investigación a fondo con dos agentes. CSV pasa de 107 a 326 filas.
- Hallazgos que cambian el diseño: autonomía real del CopterSonde (15 a 20 min, no 30), TRACER-UAS como análogo directo, el campus cae dentro de la zona UAS TMA Valencia de ENAIRE (sobre 305 m AGL), la brisa de Valencia queda bajo 400 m.
- Consultoría fable: base de diseño con dos tipos de vuelo (A y B), cambio de batería, límite de viento doble. Decisiones del autor delegadas: sodar obligatorio, cambio de batería, techo 500 m con 300 m degradado.
- Infraestructura construida por agentes: generador de tablas y figuras desde los CSV, bibliografía de 98 entradas con autores y DOI, siglas verificadas con fuente, texto largo compilado (22 páginas, versión intermedia).

## 2026-11-30
- Cambio de reglas de trabajo: los agentes de apoyo usan el modelo de mayor capacidad permitido para el trabajo con criterio y las auditorías.
- El autor presenta por partes y pide una versión más esquemática, con un poco de cada sección. Decisión: cuatro partes autocontenidas de 1 a 2 páginas, PDF conjunto y un PDF por parte, con las mismas cifras (macros) que el texto largo.
- En paralelo, integración en el texto largo de siglas, Meteodrone SSE con datos del fabricante (preprint de Lee et al. retirado), discrepancias entre fuentes y bibliografía abreviada.
- El autor encuentra el enunciado (PDF de la asignatura). Pide una aeronave certificada y una CS específica con estructura EASA, no una misión en categoría específica. Se para el agente de la versión esquemática. Decisiones del autor: escalar a aeronave certificada; me pasa los apuntes de las unidades didácticas 2 a 5 y la rúbrica; primero el documento y luego la presentación; el white paper actual queda como anexo.
- El autor deja la asignatura completa en `ConfiguracióndeAeronavesnoTripuladasUAS/`. Leídas UD0 a UD5: el curso es conceptual (misión y requisitos, morfologías, sistemas, clasificación abierta/específica/certificada, propulsión). Archivados en `previo/` la copia v1 y los restos de la versión esquemática. Las fechas de entrega no son asunto del asistente (indicación del autor).
- El autor pide que nada quede antiguo, sin actualizar ni sin revisar, sobre todo lo que vaya al white paper o a la presentación.
- Concepto aprobado por el autor: ala fija eléctrica convencional de unos 50 kg, categoría certificada, escenario aeropuerto (viento y cizalladura en aproximación). Terminan dos investigaciones: marco normativo (`cs/datos/normativa_cs.csv`, 103 filas) y alas fijas similares (`cs/datos/ala_fija_similares.csv`, 170 filas).

## 2026-12-13 (redacción de la CS)
- Plan de redacción y formato común de requisitos (`cs/plan_redaccion.md`, `cs/estilo_cs.tex`). Bibliografía con fecha de consulta corregida (13 de diciembre).
- Geometría y ráfagas hechas y verificadas: con VC operativa de 25 m/s el factor de carga límite es 3,93; con la VC mínima de CS-23 (44,1 m/s) sube a 6,16; carga última 1,5 veces la límite. Base del ejemplo trabajado de la CS.
- Redactadas la introducción a la CS y las Subpartes A, B, D a I (63 requisitos, 2 AMC y 1 GM con tabla de trazabilidad). Lanzadas la introducción y la misión (W1a) y la Subparte C con apéndices y mantenimiento (W3).
- Se borró un archivo temporal de 5 KB que un agente dejó fuera del scratchpad (`/tmp/err_unused.txt`).

## 2026-12-13 (incidente y dimensionado)
- Incidente: al pedir la pausa suave intercambié los identificadores de los dos agentes en marcha; el mensaje de pausa del dimensionado llegó al agente de bibliografía y viceversa. Detectado por el propio agente del dimensionado, que ya había terminado. Corregido con un mensaje al agente de bibliografía con el nombre de punto de control correcto. Lección: confirmar a qué tarea corresponde cada identificador antes de escribir.
- Dimensionado del ala fija terminado y verificado (código en `cs/scripts/`, 22 pruebas, 141 macros, 4 tablas). Resultados y decisiones en `state.md`.

## 2026-12-13 (herramientas 3D)
- El autor pide usar Fusion 360 y Blender (MCP) para el dron, animaciones 3D, transiciones y escenarios de la presentación. Comprobado: ningún MCP de Blender ni Fusion estaba conectado en este proyecto; Blender 5.2.3 está instalado con su sistema de piezas del máster; Fusion está instalado y su MCP existía solo en el proyecto «Diseño y fabricación». Con autorización del autor se registra `autodesk-fusion` en ámbito local de este proyecto (alta de servidor MCP), queda conectado. Blender: scripts por línea de comandos y MCP solo si hace falta retocar a mano.

## 2026-12-13 (decisión posterior)
- El autor confirma que hay que hacer también la presentación de 5 minutos. Se recupera en la rúbrica (criterios 15 y 16) y en `state.md`; se hará tras cerrar el paper.

## 2026-12-13 (resumen de la sesión)
- Migración hecha: `fuentes`, `latex` y `siglas` pasan a `cs/scripts/` con los md5 de las 8 salidas idénticos y 10 pruebas; el white paper del multirrotor, el plan y la configuración iniciales quedan en `previo/`. `design.json` actualizado a las rutas vigentes.
- Auditoría de la normativa: 61 filas auditadas, 51 verificadas, 7 corregidas, 3 dudosas; 16 filas nuevas de ráfagas. Hallazgos: la SC Light-UAS no tiene artículo de ráfaga, no hay requisito numérico de cizalladura para UAS (la FAA lo cubre con demostración en vuelo y limitaciones), y JARUS CS-LUAS no permite copiar texto.
- Lanzados el dimensionado y la bibliografía nueva.

## 2026-12-13
- Sesión retomada tras dos semanas. `state.md` estaba desfasado y se reescribe. Las señales del plugin marcan la regla del `design.json` como incumplida: pendiente de decidir con el autor.
- Decisiones del autor: instalar `design.json` con tres capas (núcleo, salida, entrada); ejemplo del aspecto más relevante: cargas por ráfaga y cizalladura; archivar el white paper del multirrotor y reutilizar sus datos; el trabajo es un paper y la presentación queda diferida. El autor aporta la rúbrica de otra asignatura (Certificación y Mantenimiento de UAS) como inspiración: `rubrica_propia.md` incorpora sus pesos (la CS el 50 %, apéndices con AMC y GM, mantenimiento con tabla de programa) y los factores multiplicativos de estructura, lenguaje y presentación. Reiterado por el autor: la aeronave es un ala fija.
- Agente de integración terminó: texto largo de 21 páginas sin errores; quedan abiertos la fila de humedad del CS3 de la ficha InterMet, obras duplicadas en la bibliografía y filas del CSV que citan el preprint retirado.
- Estudio de configuración terminado (cs/datos/base_optimizacion.md y diseno_conceptual.csv, 118 filas con URL, 98 localizadores de Raymer). Matriz de decisión: bibiga propulsora 3,80, tractora actual 3,65, propulsora en cola 3,50, ala volante y canard 2,90; la tractora recupera si el peso del aire limpio para sondas baja de 20 a 15. Decisión del autor: bibiga propulsora (ala alta, hélice entre dos botalones, cola en V invertida, sondas en el morro) y optimizador en anexo con resumen en el cuerpo. Los detalles del dron ya parametrizados (flaps, alerones, bodegas, antenas, luces) se adaptan a la nueva configuración; las sondas dejan los botalones de punta de ala y pasan al morro.
- B2 (bibliografía, 195 entradas) y B1 (optimizador NSGA-II, 62 pruebas, ejecución completa reproducible en 2,5 min) aceptados tras verificar pruebas y repetir el estudio. Abierto: la validación en ZDT1 con 200 generaciones da 0,9892 de hipervolumen (pide 0,99); con 1000 generaciones cumple (0,9906 y 4,5e-4). La fracción de batería no entra en ningún objetivo: se propone usar 1 menos el margen de energía.
- Borrador del paper ensamblado (B3): `cs/CS_BRISA.tex`, 56 páginas, 0 errores, 0 referencias indefinidas; PDF 0,9 MB y HTML autónomo 1,8 MB (versiones de borrador, con marca visible). La sección de diseño es un marcador y el texto describe aún la tractora: se rehará con la bibiga. Los rangos de citas dejan de comprimirse (regla de redacción).
- Optimizador cerrado (B1, ronda final, 63 pruebas): objetivo energía necesaria con margen mínimo 20 % como restricción y batería justa; masa de vuelo acoplada a la energía; restricción de flector en la raíz (holgura 0,74); fin del flap fijo en 0,60; 10 figuras y datos de animación (`animacion_nsga2.csv`). Diseño elegido: W/S 25 kg/m², alargamiento 12,5, estrechamiento 0,30, t/c 0,09, V 23,4 m/s, batería 7,5 kg, 768 Wh, envergadura 5,0 m. Límites declarados: t/c, estrechamiento y volúmenes de cola en cota sin razón física del modelo; calibración con un solo análogo.

## 2026-12-14
- G1: configuración bibiga aplicada a parámetros, código, tablas, tres vistas acotadas y CSV de dimensiones para Fusion (181 filas); el resultado del optimizador se reproduce exactamente (63 magnitudes); 70 pruebas. Hallazgos a decidir: la hélice cabe solo de 15 pulgadas con 23 cm de holgura y la cola apoyada (el rendimiento de hélice del modelo es optimista); el paracaídas no cabe en la góndola y va en un carenado dorsal sin resistencia en el modelo; el centro de masas del tren difiere unos 5 mm.
- W2: `03_diseno.tex` (diez subsecciones siguiendo a Raymer, 60 citas con localizador en el cuerpo y 106 localizadores cotejados con el libro) y `08_anexo_optimizador.tex` con las figuras del optimizador.
- W3: ocho textos de la CS llevados a la bibiga y al diseño elegido (requisitos 2100, 2105, 2120, 2135, 2140, 2150, 2160, 2305, 2325, 2350, 2376, 2400, 2405, 2445, 2512, 2530 y otros), apéndices de ráfagas y energía rehechos con macros, tabla de mantenimiento ajustada; corregidas cuatro afirmaciones que ya no eran ciertas. Hallazgo: la ráfaga se evalúa a MTOM pero a la masa de vuelo (39,2 kg) el factor de carga es mayor; declarado como límite y como criterio del AMC. Paper ensamblado completo: 79 páginas (PDF 1,1 MB, HTML 3,3 MB), con marca de borrador hasta la auditoría. La vista 3D se retira del paper hasta tener el modelo de Fusion nuevo.
