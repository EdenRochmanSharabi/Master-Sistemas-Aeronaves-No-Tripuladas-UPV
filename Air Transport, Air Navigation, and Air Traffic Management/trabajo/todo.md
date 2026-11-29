# Lo que me queda del trabajo TNyCA (ruta LEMD → LLBG)

Entrega: **22-dic-2026** en PoliformaT (no se prorroga). Examen 2 (13-ene-2027) incluye el trabajo.

## Hecho
- [x] En-ruta verificado entero con los AIP oficiales (ENAIRE, Francia, e Italia, Malta, Grecia y Chipre por EAD Basic); extractos en `cartas/ENR/`.
- [x] Límites de altitud de todos los tramos en `matlab/data/enroute_limits.csv`; el perfil los cumple en los 44 fijos (PIKOG cruzado a FL205 por NICFRA).
- [x] Cartas comprobadas con el AIRAC del 26-nov-2026 (sin cambios); frustrada marcada en la ILS 21.

## Cartas
- [ ] Mirar la carta RNP Y 21 marcada: tiene un error real de unos 0,5 mm. Revisar que el arco RF cae bien.

## Memoria (PDF, 46 páginas)
- [ ] Releerla entera una última vez.
- [ ] D4.3 (PIKOG → ZUKKO) y D2.4 (ANOZA → TOPPU) piden empuje un poco bajo ralentí: justificados con aerofrenos porque los dos extremos son límites de carta. Decidir si basta.
- [ ] Opcional: virajes de paso con puntos auxiliares (fly-by) en los fijos con giro grande; perfil vertical de la RNP Y.

## Preguntas
- [ ] Preguntar al profesor si el tiempo con viento va con d/TAS (3:52:35) o d/GS (3:38:39). Si no contesta, se queda d/TAS, que es lo que ya pone la memoria.

## Entrega
- [ ] Juntar y comprobar: PDF de la memoria, cartas marcadas, `.kml`, programas Matlab y tablas Excel.
- [ ] Comprobar que el código corre desde cero (BADA 3.14 va aparte, no se entrega con el código).
- [ ] Subir a PoliformaT antes del 22-dic.
