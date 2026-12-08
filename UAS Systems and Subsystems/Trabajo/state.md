# Estado (2026-12-02)

- Trabajo UAS, caso D (pulverizador agrícola, 300 L, >100 km/h, 30 min). Entrega y oral: 16-12-2026.
- Hecho: bloque B1 en `latex/B1.tex`, compila en `latex/memoria.pdf`.
- Decisión del B1: ala fija eléctrica, 4 motores EMRAX 188, batería 96S20P (4 packs). La combustión sale ~295 kg más ligera; se eligió eléctrica por redundancia y operación (revisable).
- Pendiente: B2 (control de vuelo), B3 (comunicaciones), conclusiones/ODS, portada, encuesta, resumen e índice según plantilla, anexo de código.
- Siguiente paso: B2.

Regenerar cifras y PDF:
`.venv/bin/python B1/calculos_B1.py && .venv/bin/python B1/test_calculos_B1.py && (cd latex && latexmk -pdf memoria.tex)`
