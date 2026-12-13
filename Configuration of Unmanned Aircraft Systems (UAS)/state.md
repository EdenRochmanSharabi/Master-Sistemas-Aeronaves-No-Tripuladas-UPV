# Estado · Configuración de UAS · CS de un ala fija certificada

## Qué se está haciendo
PAPER del enunciado (`ConfiguracióndeAeronavesnoTripuladasUAS/Pr_ctica/`): aeronave UAS certificada con misión, diseño, energía y una CS específica con estructura EASA, documentos por apartado, apéndices (AMC y GM con fórmulas), ejemplo de lo más relevante y nota de mantenimiento. Después la presentación de 5 minutos, con el dron en 3D (Fusion 360) y animaciones y escenarios (Blender). Calidad medida contra `rubrica_propia.md` (revisión final independiente, nada por debajo de 9).

Aeronave aprobada: ala fija eléctrica convencional, MTOM 50 kg, perfilador autónomo de viento y cizalladura bajo 500 m en la senda de aproximación de un aeropuerto. Ejemplo trabajado: cargas por ráfaga (V-n).

## Hecho (detalle en BITACORA.md)
- Datos, normativa auditada, bibliografía (175 URL), dimensionado, geometría y ráfagas (código en `cs/scripts/`, 35 pruebas, 211 macros).
- Texto escrito: `cs/texto/04_intro_cs.tex`, `05a_cs_ab.tex`, `05b_cs_dhi.tex`. Mapa en CODEMAP.md; plan y reparto en `cs/plan_redaccion.md`; formato de requisitos en `cs/estilo_cs.tex`.
- MCP de Fusion cargado y conectado. En Fusion hay un documento del autor, «learn», con cambios sin guardar: no se toca.

## Cada herramienta para lo que mejor hace
Fusion: sólido paramétrico, propiedades físicas (masa, centro de masas, inercia), disposición interior, cortes, STEP. Blender: render, luz, animación, transiciones y escenas, en vídeo y fotograma estático. LaTeX con TikZ y pgfplots: figuras técnicas vectoriales y tablas ligadas a los datos (planos 2D y simulación de Fusion están en «preview»).

## Diseño de la forma y optimización (decisión del autor, 13-dic)
1. Elegir primero la configuración MÁS ADECUADA A LA MISIÓN con una matriz de decisión justificada (tractora o propulsora, tipo de cola, ala, acceso a batería, aire limpio para las sondas, paracaídas, certificación); alternativas descartadas con su razón.
2. Después optimizar proporciones con un ALGORITMO EVOLUTIVO (NSGA-II en Python estándar, sin dependencias) sobre un modelo aerodinámico, de masas, de energía y de cargas con fuentes, y con restricciones de la CS. Debe haber una SECCIÓN DETALLADA en el paper: formulación, modelos, algoritmo, validación del optimizador, resultados (frente de Pareto, diseño elegido, sensibilidad), reproducibilidad y límites.
2b. La sección se divide en SUBSECCIONES que siguen el proceso de diseño del libro de Raymer, *Aircraft Design: A Conceptual Approach*, sexta edición (en la carpeta principal del máster; se cita por capítulo, página y ecuación, sin copiar su texto) y el temario de la asignatura de diseño de aeronaves del máster (guía de redacción, configuración eléctrica, polar, punto de diseño, carga de pago frente a alcance, estabilidad y centrado, diagrama de maniobra). El autor pide CITARLE MUCHO: cada subsección cita a Raymer con localizador (capítulo, página impresa del libro y número de ecuación, figura o tabla que se usa), varias veces por subsección, para cada fórmula, coeficiente típico y criterio de diseño que se aplique; su ficha de bibliografía se verifica en la editorial (AIAA). Capítulos clave: 2, 3 y 6 (dimensionamiento), 4 (perfil y geometría), 5 (potencia y carga alar), 7 y 8 (configuración), 12 (aerodinámica), 14 (estructuras y cargas), 15 (pesos), 16 (estabilidad), 17 (actuaciones), 19 (estudios de compromiso y optimización) y 20 (aviones eléctricos).
3. Colores del avión: azul y blanco (azul de la paleta del lenguaje visual `#2F68B0`; luces de navegación aparte).
4. Todo el paper y los modelos 3D se regeneran desde los parámetros del diseño elegido (macros). Los datos de detalle (A5) se mantienen y se ajustan a la configuración final.

## Configuración decidida (autor, 13-dic)
Bibiga propulsora (ala alta, hélice tras el ala entre dos botalones, cola en V invertida, sondas T/HR y 5 orificios en mástil de morro, paracaídas en compuerta superior, tren triciclo fijo carenado). Estudio: `cs/datos/base_optimizacion.md`, `diseno_conceptual.csv`. Optimizador NSGA-II: resumen en el cuerpo, detalle en anexo. Fuentes nuevas por añadir a la bibliografía (agente B2). Después: B1 código del optimizador, rehacer geometría y detalles, Fusion v2, Blender, `03_diseno.tex`.

## Por lanzar (en orden)
1. MODELO REAL del dron (el autor pide que sea el dron de verdad, no una simplificación): A5 registra como parámetros (E) los detalles (flaps y alerones, timones, mástil de sonda de aire y de T y HR, motor con ojiva, compuertas de batería y paracaídas, antenas C2, GNSS y ADS-B, luces de navegación, carenados del tren); luego Fusion 2 hace el modelo exterior detallado y el interior (batería, carga útil, motor, aviónica, paracaídas) con masas, centro de masas, inercias, margen de centrado y vista de corte; Blender rehace los renders con materiales reales; el dibujo acotado añade charnelas y equipos. Cada elemento ligado a un requisito de la CS. Pendiente de preguntar al autor qué más mejorar.
3. `03_diseno.tex`, `00_simbolos.tex` (siglas: añadir a `cs/datos/siglas.csv` las de los textos) y ensamblado `cs/CS_BRISA.tex`.
4. Auditoría independiente del paper contra la rúbrica y correcciones.
5. Presentación en HTML (se presenta) con PDF de respaldo y HTML autónomo; sin `.pptx` salvo que el autor lo pida (R42). Skill `presentacion-master-upv`, 6 a 8 diapositivas, máximo 10: y hoja de preguntas; entrega solo con paper y presentación. Debe hacer AVANZAR el lenguaje visual (R46 a R52): tema nuevo propio del asunto (carta aeronáutica: aire, viento, perfiles, volumen de medida) en `presentacion/temas/aire/`, fondos que varían, piezas 3D de Blender y Fusion, nada pisado. R66: lo que se dice va escrito en la diapositiva (título con la conclusión, subtítulo para leer, bloques cortos) y el PDF es lo que se presenta; las animaciones son extra del HTML. R67 (nueva): el protagonista en planta es adaptable (aquí la planta del ala fija, a escala y con luces) y opcional. La plantilla se vendoriza en `presentacion/` con `PROVENANCE.md`. Cadena 3D: Fusion (modelo y cotas) a Blender (renders, vídeos en bucle, transiciones y silueta en planta). R68 (nueva, del autor): nada interactivo; todo se mueve solo al entrar en la diapositiva y se navega con avanzar y retroceder; cada animación con su fotograma estático para el PDF. Sin three.js ni GLB. Al terminar, pedir permiso para publicar el tema en `Lenguaje Visual/` (R47).

## Límite de peso de la entrega (requisito duro del autor)
La plataforma no deja subir más de 20 MB. Por eso se generan DOS versiones de la presentación, HTML y PDF cada una (autor, 13-dic): COMPLETA, sin tope de peso (vídeos e imágenes en máxima calidad, se queda en local y no se versiona) y LIGERA para subir, con 15 MB como máximo por archivo (tope duro 20 MB): vídeos H.264 o WebM a 1280 px, imágenes fijas en WebP, tipografías en woff2 y sin secuencias de fotogramas dentro del HTML. El PDF del paper también debe quedar bajo ese tope. Cada exportación comprueba el tamaño real (`ls -l`) en su aceptación.

## Limpieza autorizada para el final
El autor autoriza (13-dic, «cuando terminemos») quitar la secuencia PNG de la misión de `presentacion/assets/3d/aproximacion/` (633 MB en iCloud). Se regenera con `producir.py aproximacion`. Se hará al cerrar la presentación, con los vídeos y fijas definitivos ya generados, moviéndola a la Papelera (recuperable) y no borrándola, y se avisa de lo hecho. Las secuencias de `giro/` y `transiciones/` solo si no las usa el HTML.

## Publicación (commits y push, regla R60 del autor)
Repositorio público del máster, carpeta de esta asignatura. La fuente de verdad es esta carpeta de iCloud; la copia de publicación es un clon reducido fuera de iCloud en `~/Documents/Offline_projects/sandbox/projects/master-uas-publicacion` (sus ganchos de commit activados). Procedimiento: sincronizar con rsync respetando `.gitignore`; pasar `.github/scripts/clean_up.py` y `revisar_datos_personales.py`; commits atómicos añadiendo por nombre; `git push origin main`; revisar con `gh run list`. El repositorio rechaza en cualquier archivo versionado o mensaje de commit una lista de términos de herramientas de generación de texto (la lista está en `.github/scripts/clean_up.py`, codificada) y datos personales; escribir sin esos términos, incluso en estas notas. No se publica: material de la asignatura (derechos de autor), `previo/` ni `.venv`. Los `.html` se publican en GitHub Pages.
Hecho: seis commits (seguimiento, datos, normativa y bibliografía, texto de la CS, modelo 3D, recursos de Blender). Pendiente de commit cuando terminen los agentes y las pruebas estén en verde: `cs/scripts`, `cs/tests`, `cs/tablas`, `cs/figuras` y parámetros y especificación de tablas.

## Avisos
- `design.py check` no revisa archivos sin git: tamaños e importaciones, a mano. Falta registrar el aviso al plugin con `general_rules.py ticket new`.
- El PDF de JARUS CS-LUAS prohíbe copiar: se cita y se parafrasea.
- Revisar: Wingcopter citado como 87 FR 15056 (el documento ocupa 15055 a 15067).
- Pendiente: `devlogs.py prove` y `strip` del código de `cs/scripts/` (commit aparte).
Esperando del autor: la rúbrica oficial cuando la den.
