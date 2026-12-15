# Bitácora

## 2026-12-02
- El usuario indica que su grupo tiene la misión D (pulverizador agrícola).
- B1 escrito: datos con fuentes en `B1/datos_B1.json`, cálculo en `B1/calculos_B1.py`, memoria en `latex/`.
- Aeronave de referencia: Pyka Pelican 2 (300 kg, 635 kg MTOW, eléctrica). El modelo reproduce su energía con un error del 5 %.
- Resultado: MTOW 905 kg, batería 31,1 kWh (96S20P, 4 packs, Molicel P45B), 4 EMRAX 188, hélices de 1,3 m.
- Decisión: eléctrica frente a combustión (610 kg) por redundancia de 4 motores y operación con baterías intercambiables.

## 2026-12-08
- Pedido de B2: B1 alineado a "UAS civil" (3 cambios de texto: Tamaño, Tabla 7, DC/DC del radar altímetro). Copia en B1_alineado_B2/ (el original no se ha tocado). El pedido de datos de B2 se respondió aparte; sin datos de inercias, cola, derivadas, EMA, inversor ni CG en B1.

## 2026-12-14
- Llegan B2 (diapositivas) y B3 (memoria, código y presentación) de los compañeros; se guardan en `archivos_compañeros/`.
- Fichas de sensores de B2 con fuente en `B2/datos_B2.json`. Corrección detectada: PX4 usa NPFG (sucesor de L1) para el guiado lateral de ala fija desde la v1.14.
- Se instala Playwright, Pillow y matplotlib en el `.venv` del proyecto (`requirements.txt`) porque la regla de un solo entorno rechaza el entorno de capturas de la plantilla.
- Encargo de la memoria conjunta y, después, de la presentación (planes en `planes/`).
- Proyecto convertido en repositorio git privado (EdenRochmanSharabi/uas-pulverizador-agricola) con `design.json` (capas calculo y presentacion).
- Memoria conjunta terminada (54 páginas): B2 escrito a partir de las diapositivas y ampliado (`B2/calculos_B2.py`: radio de viraje 113 m, giros en bombilla frente a saltar pasadas, aviso del LiDAR); B3 integrado con macros desde su `resumen.json`, cautelas agrupadas en una tabla de verificaciones y consumo comparado con los 400 W de B1. Demos d-20261214T190814-d299, -d875, -64fe, d-20261214T190815-3b63.
- Incidencia: `resumen.json` de B3 difiere de la entrega original en el último dígito de un flotante; ocurre también con su script sin tocar (Python 3.15 en macOS frente a Windows). Aceptado.
- Revisión técnica independiente de la memoria (`planes/revision_memoria.md`): 4 fallos graves (cifras de la Pelican 2, hélice de paso fijo incompatible con las rpm por fase, viraje a 45° a 3 m con la punta en el cultivo, dosis de 3,7 L/ha sin sentido agronómico) y 17 medios o menores.
- Decisiones para corregirlos (`planes/correcciones_memoria.md`): hélice de paso variable, giros de cabecera en altura con alabeo limitado en pasada, EMRAX 188 en variante y bobinado coherentes con ascenso con un motor parado en régimen continuo, enlace de respaldo en 868 MHz en B3, requisitos de B3 con cifra, clasificación TUAS y BVLOS con SORA 2.5.
- Correcciones aplicadas (demos d-20261214T194157-897b, -4e57, -51a3, d-20261214T194158-3670, -256f, -186b). MTOW 905 → 971 kg, batería 96S24P 37,3 kWh, ala 20,5 m² y 13,6 m, paso variable, virajes de cabecera a 20 m (alabeo en pasada ≤17°), EMRAX 188 MV CC 7,6 kg, ascenso con un motor parado 1,5 m/s a par continuo, bimotor de combustión 711 kg (260 kg menos), SAIL IV sin mitigaciones (SORA 2.5), BVLOS, respaldo RFD868x en B3. Memoria de 64 páginas. Tres afirmaciones del revisor corregidas al comprobarlas (art. 4(1)(f), SAIL IV y no III, ascenso OEI ya era a par continuo).
- Indicación del autor: el trabajo final no muestra correcciones ni discrepancias del material de los compañeros (se quita el anexo F de la presentación); más animación (transiciones, Blender, three.js) y ningún solape ni hueco.
- Patrón de pasadas unificado: saltos alternos de 15 y 14 franjas, sin bombillas (la bombilla final salía 304 m, por encima de los 250 m de margen de B3); 20 % del tiempo en virajes, salida máxima 113 m. Demos d-20261214T204625-d473 y -c19a. Autor de B2: Lucas E. Carrizo Ruggeri; participación 33,3 % y 25 h por autor.
- Indicación del autor: la memoria solo recoge de B2 y B3 lo que entregaron los compañeros, con los fallos corregidos; la presentación sí lo cuenta todo, ampliado. Grupo 1.
- Memoria: B2 (4 p.) y B3 (5 p.) reducidos a lo entregado por los compañeros con los fallos corregidos; 49 páginas. Demos d-20261214T210551-7407, d-20261214T210552-a5f1, -3332, -d97c, d-20261214T210553-ee8a, -26cb. El listado de `B3/datos.json` del anexo omite el bloque de respaldo, que la memoria no usa.
- Llega la memoria de B2 de Lucas (`archivos_compañeros/B2.tex`, ≈7300 palabras). B2 de la memoria se rehace a partir de ella, corregida (`planes/b2_lucas.md`): cifras de B1 vigentes, paso variable, virajes en altura, NPFG como implementación de L1 en PX4, figuras redibujadas.
- B2 de la memoria rehecho desde el texto de Lucas: 91 % de las frases son suyas (ratio ≥ 0,8); cambian solo correcciones (cifras de B1 vigentes, paso variable, virajes a 20 m, NPFG, radar en TECS como desarrollo propio, Pixhawk 74 g, precios con fuente al tipo del BCE). Demos d-20261214T215513-7828, -041d, -f30f, d-20261214T215514-401f, -9a0a, -aef5. Parámetros de flotantes en `memoria.tex` para evitar páginas medio vacías: 60 páginas.
- Código de la presentación versionado: constantes con nombre; las cajas del avión en planta pasan a `presentacion/3d/tour_planta.json`; `valores.js` se genera y no se versiona.
- Vídeo de portada terminado (6 s en bucle, demo de valores d-20261214T224118-e106). Presentación reexportada: 27 páginas, guion, guion de B1 y HTML autónomo con los vídeos incrustados; todo copiado a `final/` y `final/draft/`. Trabajo terminado.
- 15-12: los assets del tema campo (CSS, 3 JS, 17 piezas 3D y el WebP del tour) se guardan solo en Lenguaje Visual `Presentaciones/temas/campo/`; el trabajo los enlaza con rutas relativas (`ASSETS_MOVIDOS.md`). Sin reexportar `final/`. Capturas sin errores (demo d-20261215T195246-d74c), valores.js solo cambia rutas (demo d-20261215T195140-7d60), LaTeX resuelve la ruta con espacios.

## 2026-12-15 (noche)
- B2 nuevo de Lucas (11 diapositivas) integrado con su texto en negrita y apoyo de la memoria; negrita/apoyo en todo el hilo.
- Clasificación: clase TUAS por masa y alcance, de uso civil (memoria, diapositiva y nota).
- Figuras propias animadas: 06 (vídeo), 07/15/16 (dibujo al entrar), 08 (fusión), 10-13 (three.js), 14 (L1/TECS, Blender + three.js), 18 (Fresnel three.js).
- Presentación renombrada a Grupo1_CasoD_presentacion.html; memoria sin anexo de código (39 p.); guion corto y guion B1+B3.
- Incidente: generar_autonomo.py no incrustaba rutas JS con espacios (tras mover assets a Lenguaje Visual); corregido.
