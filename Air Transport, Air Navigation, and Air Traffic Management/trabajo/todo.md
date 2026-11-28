# Lo que me queda del trabajo TNyCA (ruta LEMD → LLBG)

Entrega: **22-dic-2026** en PoliformaT (no se prorroga). Examen 2 (13-ene-2027) incluye el trabajo.

## Lo importante: comprobar el en-ruta fuera de España y Francia
Los AIP de Italia (ENAV, con login), Grecia (HASP, 403) y Chipre (403) no son públicos. Israel sí lo es, pero PIKOG y ZUKKO están en el FIR de Nicosia. Hay que entrar en EUROCONTROL EAD Basic (registro gratuito con mi correo).

- [ ] Italia / Grecia / Chipre (ENR 3 y ENR 4): comprobar que existen y sus coordenadas:
  IBREP, ADEXI, OLLEK, NEVIK, PLH, TIPUS, OTREX, AMAXI, SIT, VANZA, PIKOG.
- [ ] Comprobar las aerovías UL144, UM978 y L609 (PIKOG–ZUKKO) y los espacios de ruta libre.
- [ ] Rellenar sus límites en `matlab/data/enroute_limits.csv` y volver a ejecutar los cuatro `main_*`, `memoria/xlsx2csv.m`, `gen_tablas.py` y `latexmk`.
- [ ] Guardar los extractos ENR en `cartas/ENR/`.
- [ ] Si algo no existe o cambia de nombre (SimBrief iba con AIRAC 2503), rehacer ese tramo.

## Cartas
- [x] Extractos ENR de España, Francia e Israel en `cartas/ENR/`; el cruce de FIR España-Francia es SOTAX (meridiano 004°40'E).
- [x] AIRAC del 26-nov-2026: SID 7, TRANS, STAR, ILS 21 y RNP Y 21 son idénticas a las usadas. El siguiente ciclo (24-dic) es posterior a la entrega.
- [x] Frustrada marcada en la carta ILS 21.
- [ ] Mirar la carta RNP Y 21 marcada: tiene un error real de unos 0,5 mm. Revisar que el arco RF cae bien.

## Memoria (PDF, 46 páginas)
- [ ] Releerla entera una última vez.
- [ ] D2.4 (ANOZA → TOPPU) sigue pidiendo empuje bajo ralentí (aerofrenos): está justificado como práctica normal; decidir si basta.
- [ ] Opcional: virajes de paso con puntos auxiliares (fly-by) en los fijos con giro grande; perfil vertical de la RNP Y.

## Preguntas
- [ ] Preguntar al profesor si el tiempo con viento va con d/TAS (3:52:35) o d/GS (3:38:39). Si no contesta, se queda d/TAS (lectura literal del enunciado), que es lo que ya pone la memoria.

## Entrega
- [ ] Juntar y comprobar: PDF de la memoria, cartas marcadas, `.kml`, programas Matlab y tablas Excel.
- [ ] Comprobar que el código corre desde cero (BADA 3.14 va aparte, no se entrega con el código).
- [ ] Subir a PoliformaT antes del 22-dic.
