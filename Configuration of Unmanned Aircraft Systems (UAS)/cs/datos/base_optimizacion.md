# Base del diseño conceptual y de la optimización · BRISA

Documento de trabajo para la sección «Diseño y optimización» del paper CS-BRISA. Sigue el proceso de diseño conceptual de Raymer y el temario de la asignatura de diseño de aeronaves del máster. Las cifras de terceros y los localizadores de Raymer están en `cs/datos/diseno_conceptual.csv` (una fila por localizador, con URL). Las cifras del diseño actual salen de `cs/tablas/valores.tex`. Los cálculos de comprobación de este documento son de primer orden y se rehacen con el modelo nuevo; ninguna cifra de aquí entra en el paper sin pasar por el generador de macros.

## 0. Fuentes y cómo se cita

**Raymer.** Daniel P. Raymer, *Aircraft Design: A Conceptual Approach*, sexta edición, AIAA Education Series, American Institute of Aeronautics and Astronautics, Reston (Virginia), 2018. ISBN 978-1-62410-490-9. DOI 10.2514/4.104909. Página de la editorial: https://arc.aiaa.org/doi/book/10.2514/4.104909 (el DOI redirige a esa página; el sitio de AIAA bloquea la descarga automática, así que la ficha se ha cotejado en Crossref, que da título «Aircraft Design: A Conceptual Approach, Sixth Edition», autor Daniel Raymer, editorial AIAA, fecha 2 de agosto de 2018 e ISBN 9781624104909, y en la página de créditos de la copia del autor: «Sixth Edition», LCCN 2018033769, ISBN 978-1624104909, copyright 2018). El capítulo 21 se titula «Vertical Flight-Jet and Prop» y empieza en la p. 763.

**Desfase de páginas.** En la copia del autor, página impresa = página del PDF menos 30. Comprobaciones: PDF 60 lleva la cabecera «30 Aircraft Design»; PDF 400 lleva «370»; PDF 1000 lleva «970»; además el capítulo 7 (p. 165 en el índice) abre en el PDF 195. Todas las páginas de este documento son impresas.

**Forma de cita en el paper.** `\citep[cap.~12, p.~422, ec.~(12.30)]{raymer2018}`. Varias por subsección: una por cada fórmula, coeficiente típico o criterio que se aplique. Nunca se copia su texto: se resume y se cita.

**Otras fuentes del método.** Nita y Scholz (2012), factor de Oswald (material de apoyo de la asignatura; https://www.dglr.de/publikationen/2012/281424.pdf, ec. (36) a (41) y tabla 3). Hepperle (2012), ya usado en el modelo. Deb, Pratap, Agarwal y Meyarivan (2002), NSGA-II, IEEE Trans. Evol. Comput. 6(2), 182-197, DOI 10.1109/4235.996017 (verificado en Crossref y por redirección del DOI a IEEE Xplore). Zitzler, Deb y Thiele (2000), funciones ZDT, Evolutionary Computation 8(2), 173-195, DOI 10.1162/106365600568202. Zitzler y Thiele (1999), hipervolumen, IEEE Trans. Evol. Comput. 3(4), 257-271, DOI 10.1109/4235.797969.

**Secuencia del temario que se sigue.** Tema 2 (arquitectura y configuración según misión), Tema 3 (configuraciones no convencionales: ala volante, canard), Tema 4 (dimensionamiento inicial, con Raymer cap. 3 y 6), Tema 5 (polar por componentes con Cf, FF y FI, y Oswald con el artículo DLRK 2012), Tema 6 (actuaciones y punto de diseño), Tema 7 (carga de pago frente a alcance, aquí carga útil frente a autonomía), Tema 8 (estabilidad, punto neutro y margen estático), Tema 10 (diagrama de maniobra). La guía de redacción del curso (García Tíscar 2021) pide estilo impersonal, razonar cada paso y figuras y tablas autoexplicativas. El documento «Configuracion_electrica_sostenibilidad.pdf» del curso (relato de Raymer sobre un avión eléctrico de pila de combustible, pp. 315-317) llega a una hélice propulsora tras el ala con cola en V invertida sobre botalones, con un estudio de compromiso pendiente frente a una U invertida: es un precedente directo de la elección de abajo.

## 1. Requisitos que gobiernan la configuración (Raymer cap. 2)

Raymer separa los requisitos del cliente, los legales y los de la propia empresa, y pide fijarlos con estudios de compromiso (cap. 2, p. 9-12); el proceso conceptual va de requisitos a boceto, dimensionado, análisis y optimización, en bucle (cap. 2, p. 13, fig. 2.2 y p. 18-19, fig. 2.4). Para BRISA los requisitos que deciden la forma son:

- R-M1 Medida: viento 3D, cizalladura y turbulencia con sonda de datos de aire, y T y HR, bajo 500 m en la senda de aproximación. La calidad de la medida es la razón de ser del avión.
- R-M2 Operación en aeropuerto con base automática de cambio de batería: aterrizaje en pista o franja, rodaje hasta la base y cambio sin intervención humana.
- R-M3 Categoría certificada (CS-BRISA basada en CS-23 y CS-LUAS): pérdida, controlabilidad, cargas por ráfaga, terminación de vuelo con paracaídas.
- R-M4 MTOM fija de 50 kg, carga útil de 6 kg, energía con reserva de 20 min (valores de `valores.tex`).

## 2. Configuración más adecuada a la misión

### 2.1 Candidatos

| Id | Candidato | Análogos con ficha |
|:-|:-|:-|
| A | Tractora convencional, ala alta, cola convencional, sondas en botalones de punta de ala (diseño actual) | Velis Electro y Alpha Electro (Raymer cap. 20, p. 737: ala alta y cola en T) |
| B | Propulsora en el extremo de cola (fuselaje largo, hélice detrás de la cola en V), sonda de morro | MASC-3 |
| C | Bibiga propulsora: góndola con hélice tras el ala, dos botalones y cola, sonda de morro | Aerosonde (NASA: motor trasero, ala alta, botalones con V invertida); Penguin B (Janes: hélice propulsora trasera, botalones y V invertida); Penguin BE (cola en V en botalón); ALADINA (propulsora con sensores en el morro y tren fijo) |
| D | Ala volante propulsora | ScanEagle (ala en flecha sin empenaje, hélice propulsora que libera el morro) |
| E | Canard propulsora | Raymer cap. 23, p. 843-845 (VariEze) |

Los análogos de medida atmosférica coinciden en una cosa: la sonda va en el morro y la hélice detrás (ALADINA, MASC-3, BOREAL, cuyo morro es la propia sonda de 5 agujeros). Ninguno de los aviones de medida de viento del conjunto es tractor.

### 2.2 Criterios y pesos

Escala de puntuación 1 a 5. Pesos sobre 100. Cada peso se justifica por el requisito que protege.

| Id | Criterio | Peso | Por qué pesa eso |
|:-|:-|:-|:-|
| C1 | Aire limpio para las sondas de morro y de punta de ala; estela de la hélice sobre sensores | 20 | Protege R-M1, la razón de ser. Raymer: con hélice tractora el avión vuela en la turbulencia de la estela (cap. 10, p. 313) y en un flujo con rotación, asimétrico (cap. 23, p. 847); la tabla 12.4 (cap. 12, p. 419) recorta el flujo laminar en la estela. MASC-3 puso la hélice detrás de la cola por esta razón |
| C2 | Acceso a la batería para el cambio automático | 10 | R-M2: compuerta inferior libre, cerca del CG, sin cruzar la hélice ni el tren. Penguin BE cambia su cartucho en menos de 1 min |
| C3 | Despegue y aterrizaje en pista o franja con tren o patín; holgura de hélice | 10 | R-M2. Raymer pide 23 cm de holgura en todas las actitudes y avisa de que la propulsora necesita tren más largo y sufre piedras del tren (cap. 10, p. 314; cap. 11, p. 340 y fig. 11.5, p. 342) |
| C4 | Riesgo de la hélice y de las líneas del paracaídas | 10 | R-M3 (terminación de vuelo): la hélice no debe poder cortar ni enredar las bridas al desplegar |
| C5 | Margen de pérdida y respuesta a ráfagas | 10 | R-M3 y R-M1 (el avión es la plataforma de medida en turbulencia) |
| C6 | Rango de centrado con carga útil y batería variables | 10 | R-M4 y R-M2: carga útil de 0 a 6 kg y packs que cambian; Raymer cap. 15, p. 567 (envolvente de CG) y cap. 16, p. 593 (margen estático) |
| C7 | Simplicidad de certificación y precedentes | 10 | R-M3: precedentes CS-23 o CS-LSA y métodos de cumplimiento conocidos |
| C8 | Facilidad de fabricación | 5 | Raymer cap. 8, p. 250 (la disposición condiciona el coste de producción) |
| C9 | Supervivencia ante fallo de motor | 5 | Con motor parado: planeo hasta la franja o paracaídas; Raymer cap. 8, p. 216 y cap. 12, p. 431 (resistencia de hélice parada) |
| C10 | Eficiencia aerodinámica y propulsiva (energía de la misión) | 10 | R-M4: área mojada (cap. 8, p. 214), fricción en la estela (cap. 13, p. 487, ec. (13.21)), pérdida de rendimiento de la propulsora del 2-5 % (cap. 13, p. 487) |

### 2.3 Puntuaciones razonadas

| Criterio | A tractora | B propulsora en cola | C bibiga propulsora | D ala volante | E canard |
|:-|:-|:-|:-|:-|:-|
| C1 (20) | 2: morro ocupado por el motor; las sondas pasan a botalones de punta de ala, fuera del disco (6,7 radios de hélice en el diseño actual) pero sobre un ala flexible: la flexión y la vibración del ala separan la sonda de la central inercial, que es lo que la medida de turbulencia necesita fijo | 5: sonda de morro a la máxima distancia de la hélice (MASC-3) | 5: sonda de morro delante de la góndola, hélice tras el ala (ALADINA, Aerosonde) | 5: morro libre (ScanEagle) | 4: morro libre pero con la estela y la deflexión del canard delante del ala |
| C2 (10) | 4: bodega bajo el fuselaje cerca del CG | 4: bodega en el fuselaje, pero el fuselaje largo y estrecho limita el pack | 5: góndola corta y ancha bajo el ala, compuerta inferior centrada (cartucho del Penguin) | 3: volumen interior del ala escaso para 12,5 kg de pack | 3: el CG adelantado aleja la bodega del ala |
| C3 (10) | 4: tren triciclo y holgura sencilla | 2: la hélice en la cola es lo primero que toca al rotar (cap. 10, p. 314) | 3: hélice cerca del tren principal y protegida por botalones y cola; necesita patín de cola | 2: sin tren en los análogos (lanzador y gancho) | 2: tren alto para la hélice trasera |
| C4 (10) | 4: hélice delante y bridas hacia arriba y atrás | 2: hélice al final, justo donde cuelgan las bridas al girar el avión bajo el dosel | 3: hélice entre botalones, por detrás y por debajo del contenedor; exige parada del motor antes de abrir | 3 | 2 |
| C5 (10) | 4: estela sobre la cola, buena autoridad a baja velocidad | 4: hélice detrás del CG, estabilizadora (cap. 16, p. 605) | 4: igual que B, con cola fuera de la estela | 2: CG crítico, amortiguamiento pobre (cap. 23, p. 836) | 4: el canard entra en pérdida antes (cap. 4, p. 104) |
| C6 (10) | 4: motor delante, antebrazo corto (cap. 10, p. 313) | 3: motor atrás obliga a más cola o lastre (cap. 10, p. 314; cap. 15, p. 581) | 4: motor justo tras el ala, cerca del CG | 1: rango de CG muy estrecho (Tema 3) | 2: CG muy adelantado y ala que no lleva su parte (cap. 4, p. 104) |
| C7 (10) | 5: disposición de la mayoría de certificados (Velis Electro con TC de EASA) | 3: precedentes sobre todo en UAS | 3: precedentes en UAS (Aerosonde, Penguin) | 1 | 2: precedentes de construcción amateur |
| C8 (5) | 5 | 3: motor y cableado en la cola | 3: botalones más pesados y uniones (cap. 4, p. 101) | 3 | 3 |
| C9 (5) | 4: hélice parada delante, cierre trasero limpio | 3: con la hélice parada el cierre trasero separa (cap. 8, p. 216) | 3: lo mismo, con cierre de góndola corto | 3 | 3 |
| C10 (10) | 3: fuselaje en la estela, sin flujo laminar útil y con fricción de estela (cap. 13, p. 487) | 4: sin fricción de estela; pérdida del 2-5 % | 3: sin fricción de estela pero con área mojada de botalones y hélice en la estela del ala (cap. 10, p. 315) | 4 | 3 |
| **Total ponderado** | **3,65** | 3,50 | **3,80** | 2,90 | 2,90 |

### 2.4 Sensibilidad a los pesos

Se multiplica cada peso por 0,75 y por 1,25 de uno en uno y se renormaliza (20 casos). C gana en 19. El único cambio es C1 a 0,75 (peso 15): empate exacto A = C = 3,74. El umbral está en C1 = 15: si la calidad de la medida pesa menos de 15 sobre 100, la tractora actual vuelve a ganar. Los demás criterios mueven los totales menos de 0,05. La decisión depende, por tanto, de una sola cosa: cuánto vale que la sonda esté en el morro y fuera de la estela. Para un perfilador cuyo producto es la medida, 20 es el valor defendible; además, las alternativas propulsoras B y C suman entre las dos el voto de todos los análogos de medida.

### 2.5 Subdecisiones para C

**Posición del ala** (pesos: holgura de hélice y tren 30, bodega inferior libre 25, estabilidad lateral y ráfagas 20, interferencia 15, contenedor del paracaídas 10): alta 4,60; media 3,50; baja 2,65. Ala alta por holgura de hélice y tren ligero (cap. 4, p. 89-90, fig. 4.26), interferencia despreciable Q = 1,0 (cap. 12, p. 425) y diedro de 0 a 2 grados (cap. 4, p. 89, tabla 4.2).

**Cola** (pesos: holgura con el suelo 25, protección de la hélice y patín 15, masa 15, resistencia de interferencia 15, control y acoplamiento 15, precedentes 15): V invertida 4,15; V normal 3,65; U con dos derivas 3,40; T doble 3,05; convencional baja en botalones 3,00. La V invertida tiene la misma área total que la pareja convencional (cap. 4, p. 100 y cap. 6, p. 160, diedro arctan raíz(SV/SH)), menor interferencia (Q = 1,03 frente a 1,04-1,05, cap. 12, p. 425), acoplamiento alabeo-guiñada favorable (cap. 4, p. 100), sus puntas hacen de patín que protege la hélice (la misma idea del Y, cap. 4, p. 101) y es la cola del Aerosonde y del Penguin B. La mezcla de mandos, que Raymer cuenta como penalización (cap. 4, p. 100), es trivial con control de vuelo automático. Alternativa a estudiar: U invertida, que Raymer deja abierta en su relato del avión eléctrico.

### 2.6 Diseño elegido y alternativas descartadas

**Elegida: C, bibiga propulsora eléctrica de ala alta, góndola con sonda de 5 agujeros y sensores de T y HR en un mástil de morro, hélice tras el ala entre dos botalones, cola en V invertida, tren triciclo fijo carenado (o patines con rueda delantera), bodega de batería con compuerta inferior bajo el ala y paracaídas en compuerta superior delante de la hélice.**

- A (tractora actual): descartada por C1. Las sondas en punta de ala quedan fuera del disco, pero lejos de la central inercial y sobre un ala que flexa; los análogos de medida de turbulencia ponen la sonda en el morro. Queda como diseño de referencia para la tabla de comparación.
- B (propulsora en la cola): descartada por holgura de hélice en rotación y riesgo con las bridas del paracaídas; es la mejor alternativa de reserva si la base exige fuselaje estrecho.
- D (ala volante): descartada por rango de centrado y por no tener precedentes de despegue en pista en su clase.
- E (canard): descartada por centrado y porque el canard ensucia el aire delante del ala y de la sonda.

**Diferencia con la configuración actual: sí.** La configuración del paper pasa de tractora con cola convencional y sondas en punta de ala a propulsora bibiga con cola en V invertida y sonda de morro. Partes que cambian:

1. `cs/datos/parametros_aeronave.csv`: `relacion_helice_envergadura` (hoy «hélice tractora»), `adelanto_sonda` y `diametro_botalon` (hoy botalones de punta de ala: pasa a mástil de morro), `fraccion_brazo_cola` (0,60 de hélice delantera a 0,45-0,50 de motor trasero, cap. 6, p. 160, o brazo de botalón), coeficientes de volumen y alargamientos de cola (V invertida), `radio_morro_relativo`, `relacion_longitud_ojiva` y `relacion_entrada_refrigeracion` (el motor deja el morro), `posicion_*` de batería, carga útil, aviónica y paracaídas, `holgura_suelo_helice`, tren, fracciones de masa de colas y fuselaje (más botalones).
2. Código `cs/scripts/core/` (`geometria.py`, `contornos.py`, `detalles.py`, `equipos.py`) y `output/tres_vistas.py`; tablas `sondas_motor.tex`, `cotas.tex`, `bodegas.tex`, `masas.tex`, `antenas_luces.tex`; el cálculo del ángulo inducido en la sonda (`vAnguloInducidoSonda`) se rehace para el morro (efecto de la góndola y del ala por delante del borde de ataque).
3. Modelo de Fusion, renders de Blender y tres vistas.
4. Texto: `02_mision.tex` (análogos y concepto), `03_diseno.tex` entero, y en la CS cualquier requisito que hable de hélice delantera, de la protección de la hélice en tierra, de la terminación de vuelo (corte de motor antes de abrir el paracaídas) o de la colocación de las sondas.
5. Modelo de energía: L/D por eficiencia deja de ser un dato (9) y sale de la polar y de la cadena de rendimientos con la penalización de propulsora.

## 3. Modelos para el optimizador

Cada submodelo lee sus entradas por nombre de `parametros_aeronave.csv` y deja sus coeficientes en un CSV con fuente; ningún número dentro del código. Unidades SI salvo donde Raymer exige unidades inglesas (ecuaciones de pesos), con conversión explícita.

### 3.a Aerodinámica (Raymer cap. 12; Tema 5; Nita y Scholz 2012)

1. Reynolds de cada componente: R = ρVℓ/μ, con ℓ = longitud de góndola o botalón, o cuerda media aerodinámica (cap. 12, p. 418, ec. (12.25)). Corte por rugosidad: Rcutoff = 38,21 (ℓ/k)^1,053 con k = 0,052e-5 m para compuesto moldeado liso (p. 421, ec. (12.28) y tabla 12.5); se usa el menor de los dos.
2. Fricción de placa plana: laminar Cf = 1,328/raíz(R) (p. 420, ec. (12.26)); turbulenta por la ec. (12.27) (p. 420; curva en fig. 12.22, p. 421). En la copia del autor la ec. (12.27) no es legible: se coteja con el libro impreso antes de programarla. Mezcla ponderada con la fracción laminar de la tabla 12.4 (p. 419): compuesto moldeado liso de aviación general, ala y colas 50 %, fuselaje 25 %, multiplicada por 0,8-0,9 en la zona bañada por la estela. En la propulsora la góndola y el ala no están en la estela; los botalones y la cola sí. Variable de escenario (E) con barrido 0-50 % porque la suciedad, la lluvia y los insectos de una operación diaria en aeropuerto reducen el laminar (p. 420).
3. Factores de forma: ala, colas y botalones de perfil por ec. (12.30) (p. 422) con (x/c)m = 0,3; fuselaje y góndola por la ec. (12.31) de la sexta edición, FF = 0,9 + 5/f^1,5 + f/400 (p. 422); góndola alternativa ec. (12.32); f = ℓ/d (p. 423, ec. (12.33)). Colas con timón de charnela: +10 % del incremento; cierre de góndola delante de una hélice propulsora: incremento reducido a la mitad mientras gira y doblado con ella parada (p. 423). Decisión (E): a Mach 0,07 el término 1,34 M^0,18 vale 0,84 y rebajaría el factor por debajo de su valor incompresible; se limita a 1, que es su valor a Mach 0,2. Se documenta como decisión conservadora.
4. Interferencia Q: ala alta 1,0; fuselaje 1,0; V 1,03; convencional 1,04-1,05; H 1,08; góndola a menos de un diámetro 1,3 (p. 425).
5. Áreas mojadas: superficies Swet = Sexp (1,977 + 0,52 t/c) (cap. 7, p. 204, ec. (7.12)); góndola por integración del contorno de `geometria.radio_fuselaje`.
6. Resistencias varias: tren por D/q referido al área frontal (rueda carenada 0,13; pata carenada 0,05; cap. 12, p. 429, tabla 12.6); fugas y protuberancias del 5-10 % del total para aviones de hélice (p. 431, tabla 12.8), más mástil de sonda, antenas y luces. Suma por la ec. (12.24) (p. 417). Control cruzado con la fricción equivalente CD0 = Cfe Swet/Sref, Cfe = 0,0055 de avión ligero monomotor (p. 416-417, ec. (12.23) y tabla 12.3).
7. Inducida y polar: CD = CD0 + K CL^2 (p. 396, ec. (12.4)), K = 1/(πAe) (p. 444, ec. (12.47)). El factor de Oswald de Raymer para ala recta (ec. (12.48)) no vale para alargamientos de velero (p. 444); a A = 13 da 0,68. Se usa Nita y Scholz (2012): e = e_theo ke,F ke,D0 ke,M, e_theo = 1/(1 + f(λ - Δλ) A), f(λ) = 0,0524λ^4 - 0,15λ^3 + 0,1659λ^2 - 0,0706λ + 0,0119, Δλ = -0,357 + 0,45 e^(0,0375 φ25), ke,F = 1 - 2(dF/b)^2, ke,D0 = 0,804 de aviación general (ec. (36) a (40) y tabla 3) y ke,M = 1 a este Mach. Con λ = 0,5, A = 13 y dF/b = 0,06 da e = 0,78. Validez: ala sin flecha y alargamiento de transporte y aviación general; a A > 15 se marca como extrapolación. Comparación alternativa por succión de borde de ataque (p. 447, ec. (12.57)).
8. Pendiente de sustentación (p. 399-400, ec. (12.6) a (12.8), η = 0,95; factor de fuselaje F = 1,07(1 + d/b)^2 con (Sexp/Sref)F ≤ 0,98, ec. (12.9)). Sustituye a la fórmula de `geometria._pendiente_ala_finita` y alimenta la ráfaga y la estabilidad.
9. CLmax: del perfil a CLmax = 0,9 clmax cos Λ0,25 (p. 405, ec. (12.15); cap. 5, p. 126, ec. (5.7)), con clmax del perfil al Reynolds de vuelo (6e5 en crucero, unos 4e5 en aproximación). Con flaps: ΔCLmax = 0,9 Δclmax (Sflapped/Sref) cos ΛHL (p. 415, ec. (12.21)), Δclmax = 0,9 para flap sencillo (tabla 12.2) y Sflapped según la fig. 12.21 (p. 416). Contraste: Penguin BE da CLmax 1,3 limpio y 1,7 con flap a 45 grados (hoy el CSV de parámetros dice que 1,8 no tiene análogo: este dato lo da).
10. Finura: L/D en cada régimen desde la polar; L/Dmax = 1/(2 raíz(CD0 K)) en CL = raíz(CD0/K) (cap. 17, p. 640, ec. (17.13) a (17.15)).

Encaje: sustituye `finura` (12, E) y el producto L/D por eficiencia de `Hepperle` (9 fijo) por una polar calculada; `Hepperle.potencia` sigue valiendo con L/D de la polar.

Orden de magnitud con la geometría actual (comprobación de primer orden, scratch): ala Re = 6,1e5, Cf mezcla 0,0041, FF 1,26, CD ala 0,0097; fuselaje f = 10, FF 1,08, CD 0,0041; colas 0,0034; suma 0,0172. Con 5 % de protuberancias y un incremento de tren y sondas de 0 a 0,008, CD0 queda entre 0,018 y 0,026, L/Dmax entre 21 y 17 y, con ηb2s ηp = 0,93 x 0,80 de Raymer, el producto L/D por eficiencia entre 15,5 y 12,9, frente a 9 que supone hoy el modelo y 10,6 del Penguin BE derivado en `valores.tex`. La diferencia con el Penguin indica que el modelo de resistencia de un UAS real debe calibrarse: el incremento de resistencias varias se ajusta para reproducir el producto del Penguin BE con su geometría y se arrastra como factor de calibración, igual que Raymer ajusta los pesos con factores calibrados (cap. 15, p. 579-580).

### 3.b Masas (Raymer cap. 15 y 20)

- Elección de ecuaciones. Las ecuaciones de aviación general (cap. 15, p. 575-576, ec. (15.46) a (15.59), unidades inglesas) son las más cercanas en velocidad y estructura; las de caza y transporte no aplican. Raymer advierte que los UAV difieren tanto que no cabe una ecuación única (p. 581) y que en las ecuaciones se usan 0,5-0,7 tripulantes para los sistemas que quedan (cap. 23, p. 863). A 50 kg las ecuaciones están fuera de su base estadística, así que se usan con calibración:
  - Ala, ec. (15.46); colas, ec. (15.47) y (15.48) (en V: suma de las dos con el área total); fuselaje (góndola), ec. (15.49); tren principal y de morro, ec. (15.50) y (15.51) menos 1,4 % de W0 por fijo (tabla 15.2, p. 568). Nz = 1,5 veces el mayor de maniobra y ráfaga del caso de cálculo (enlace con 3.e).
  - Botalones: Raymer los da por más pesados sin ecuación (cap. 4, p. 101); se modelan como tubos de carbono con masa por metro de catálogo (E) y dimensionados a flexión por la carga de cola.
  - Factores de compuesto avanzado: ala 0,85-0,90; colas 0,83-0,88; fuselaje 0,90-0,95; tren 0,95-1,0 (cap. 15, p. 580, tabla 15.4).
  - Calibración: un factor global kcal tal que el mismo modelo reproduzca la masa en vacío del Penguin BE con su geometría (14,9 kg con batería; sin el pack de 640 Wh a 145 Wh/kg quedan 10,5 kg para estructura y sistemas). Primera pasada: con la geometría del Penguin las ec. (15.46) a (15.49) dan 5,2 kg de estructura, coherente con el reparto. Con la geometría actual de BRISA dan ala 7,1 kg, colas 0,5 kg y fuselaje 2,2 kg (Nz = 5,9 del caso operativo), frente a 10,1 kg de ala del reparto por fracciones actual. El método aproximado de 12 kg/m2 de ala expuesta (cap. 15, p. 567) da 16,7 kg: es de avioneta tripulada y se descarta.
- Planta: motor por potencia específica del motor de referencia (T-MOTOR AT7215: 4400 W, 550 g), controlador y hélice por fracción (E) hasta tener componentes; aviónica, enlace, ADS-B, luces y paracaídas desde las listas existentes de `equipos.py` (masa conocida, no escalan).
- Control global: We/W0 de UAV pequeño de la tabla 3.1 (cap. 3, p. 31; 0,735 a 50 kg con la batería tratada como combustible, cap. 20, p. 760) por 0,95 de compuesto (cap. 3, p. 30), y crecimiento de masa en desarrollo del orden del 20 % (cap. 15, p. 582, fig. 15.4) como margen.
- Batería: mb = fbat m0; energía E = mb Esb con Esb de pack cualificado (160 Wh/kg, E; tabla 20.1, p. 748, da 100-265 Wh/kg para Li-ion con la advertencia de que son valores altos).
- Cierre de masas con MTOM fija: m_vacío(x) + mb + 6 kg ≤ 50 kg; la holgura es margen de crecimiento y se maximiza o se exige ≥ un mínimo. Es la forma de la ecuación de dimensionado eléctrico de Raymer (cap. 20, p. 759-760, ec. (20.10) y (20.11)) con W0 fijo en lugar de incógnita.

Encaje: sustituye `masa_vacio = MTOM - carga - batería` (masa por diferencia) y las `fraccion_masa_*` (E) de `masas.py` por masas calculadas; el reparto pasa a ser un resultado.

### 3.c Energía y propulsión eléctrica (Raymer cap. 20; Hepperle 2012)

- Potencia en vuelo nivelado: Pused ηp = m g V/(L/D) (cap. 20, p. 756, ec. (20.2)), idéntica a la ec. 6 de Hepperle ya programada.
- Cadena de rendimientos: ηb2s = controlador 0,98 x motor 0,95 = 0,93 (p. 756); ηp de 0,80 típico (p. 756) menos 2-5 % por hélice propulsora en la estela (cap. 13, p. 487). Producto resultante 0,71-0,73, coherente con el 0,75 de Hepperle (fig. 15) que usa hoy el modelo.
- Autonomía y alcance: E = 3,6 (L/D) Esb ηb2s ηp mb/(gVm) y R = 3,6 (L/D) Esb ηb2s ηp mb/(gm) (p. 756-757, ec. (20.3) y (20.4)); la autonomía es máxima por debajo de la velocidad de mejor L/D (p. 757; cap. 17, ec. (17.33)).
- Misión por segmentos con fracción de masa de batería: tiempo conocido (despegue, viraje, carga fija) por ec. (20.6) (p. 758); crucero y espera por ec. (20.7) y (20.8); ascenso por ec. (20.9) con L/D de subida 0,866 L/Dmax (p. 759); total como suma (no producto) de segmentos (p. 759). Encaja con `Mision` (mismos segmentos) y deja la energía de cada segmento en Wh.
- Pico de potencia: sobrepotencia breve típica +25 % (cap. 20, p. 739), que es el `factor_potencia_pico` de 1,25 ya elegido.
- Energía utilizable: E x profundidad de descarga 80 % (Biczyski, ya en el CSV); margen = 1 - E_necesaria/E_utilizable.

### 3.d Actuaciones (Raymer cap. 5 y 17; Tema 6)

- Pérdida: W/S = 0,5 ρ Vs^2 CLmax (cap. 5, p. 126, ec. (5.6)), a la densidad del techo de 500 m; aproximación a 1,3 Vs como mínimo civil (cap. 5, p. 125). Raymer cita 61 kt como límite de FAR 23 (p. 125); BRISA exige 18 m/s con flaps (ALADINA).
- Velocidades óptimas: mínima resistencia y mínima potencia (cap. 17, p. 640-641, ec. (17.13) y (17.19)); la de mínima potencia es 0,76 la de mínima resistencia y su L/D es 0,866 L/Dmax (p. 641). La velocidad de medida no tiene por qué ser la óptima: es variable de decisión con cota inferior por la calibración de la sonda.
- Ascenso: Vv = V (T/W - 1/(L/D)) (cap. 17, p. 649, ec. (17.39)) o en forma eléctrica ec. (20.5) (cap. 20, p. 757); se comprueba que la potencia pico da el ascenso de 2,5 m/s de los perfiles; mejor ascenso por el método gráfico de la fig. 17.4 (p. 650).
- Punto de diseño: diagrama P/W frente a W/S con las restricciones de pérdida, ascenso y crucero (Tema 6; Raymer cap. 5, p. 125: se toma la W/S menor de las exigidas). Referencias de clase: W/S de velero 30 kg/m2 y de construcción amateur 54 kg/m2 (cap. 5, p. 124, tabla 5.5); P/W de velero motorizado 0,07 W/g (p. 119, tabla 5.2), cerca de los 0,076 W/g del motor pico actual.
- Carga útil frente a autonomía (Tema 7): curva con la MTOM fija, cambiando carga útil por batería.

### 3.e Cargas (Raymer cap. 14; CS-23 y CS-LUAS ya implementados; Tema 10)

- Ráfaga: Δn = ρ0 V a Kg Ude/(2 W/S), Kg = 0,88 μ/(5,3 + μ), μ = 2(W/S)/(ρ c a g) (CS 23.341(c), ya en `cargas.Rafaga`); es la misma forma que Raymer cap. 14, p. 498, ec. (14.4) a (14.8). Con la pendiente de sustentación de 3.a.8 en lugar de la actual.
- Maniobra: n+ = min(2,1 + 10 900/(m + 4536), 3,8), n- = 0,4 n+ (CS-LUAS.337, ya en `cargas.Maniobra`); diagrama V-n como en la fig. 14.3 (p. 496) y factores típicos de la tabla 14.2 (p. 495).
- Restricción estructural simple: Nz = 1,5 max(n_maniobra, n_ráfaga) entra en las ecuaciones de pesos (3.b), de modo que un ala más cargada en ráfaga pesa más; y momento flector en la raíz por semiala elíptica, M = Nz W b/(3π), menor que el admisible de un larguero de sección dada (E), como comprobación de que la geometría es construible.

### 3.f Estabilidad (Raymer cap. 6 y 16; Tema 8)

- Volúmenes de cola: SHT = cHT cW SW/LHT y SVT = cVT bW SW/LVT (cap. 6, p. 159, ec. (6.28) y (6.29)); de partida cHT 0,50 y cVT 0,04 de velero y construcción amateur (p. 160, tabla 6.4); en V, área total igual a la suma (p. 160). Alargamiento y estrechamiento de cola por la tabla 4.3 (cap. 4, p. 111). Superficies de mando por la tabla 6.5 (cap. 6, p. 162).
- Punto neutro: Xnp por la ec. (16.9) (cap. 16, p. 592) con ala, góndola (Kfus de p. 603), cola con ηh y (1 - dε/dα) del flujo descendente (p. 600-601, fig. 16.11) y término de hélice, que detrás del CG estabiliza (p. 605, ec. (16.29)).
- Margen estático SM = Xnp - Xcg = -Cmα/CLα (p. 593, ec. (16.11)); Raymer da 5-10 % para transporte con CG trasero y 19 % para el Cessna 172 (p. 593). Restricción: 5 % ≤ SM ≤ 20 % en las cuatro esquinas de carga (carga útil 0 o 6 kg; pack lleno, que no cambia de masa en vuelo, y su posición de tolerancia en la base).
- Centrado: posiciones de los componentes según la tabla 15.2 (ala 40 % de la CMA; fuselaje 40-50 % de la longitud; cap. 15, p. 568) y las cotas de bodegas ya calculadas; envolvente de CG como la fig. 15.1 (cap. 15, p. 567). Raymer avisa de que el CG suele acabar lejos del motor al crecer la masa (p. 581): se deja margen.

## 4. Optimización (Raymer cap. 19)

Raymer cierra el proceso con la optimización: el dimensionado juzga cada mejora sin violar requisitos y los métodos multidisciplinares superan a las carpetas si se usan con realismo (cap. 19, p. 709). La carpeta clásica T/W frente a W/S con variaciones de ±20 % (p. 718-719, fig. 19.1) se queda corta con seis variables básicas, que ya exigen 3^6 = 729 casos (p. 726); Raymer describe la búsqueda por gradiente, las superficies de respuesta, la MDO y el algoritmo genético (p. 727-730) y pide mantener al diseñador en el bucle (p. 727). La tabla 19.1 (p. 724) lista los estudios de compromiso de las variables elegidas aquí.

### 4.1 Variables de decisión

| Variable | Cota | Razón |
|:-|:-|:-|
| W/S | 25-45 kg/m2 | Penguin BE 27,2 y Elektra One 46,9; Raymer tabla 5.5 velero 30 |
| A | 9-18 | Velis 12, Penguin 13,8; arriba, envergadura y validez de Nita y Scholz |
| λ | 0,3-1,0 | óptimo sin flecha 0,45 (Nita y Scholz); fig. 4.23 y 4.24 de Raymer (p. 84) |
| t/c | 0,09-0,18 | bajo Re y peso del ala (ec. (15.46) usa (100 t/c)^-0,3); tabla 19.1 |
| V medida | 18-32 m/s | ALADINA 25-28, MASC-3 20, BOREAL 20-36; calibración de la sonda |
| fbat | 0,18-0,35 | Penguin BE 0,21, Velis 0,25 |
| cHT y cVT | 0,35-0,70 y 0,025-0,050 | tabla 6.4 (p. 160) |
| Brazo de cola / longitud de referencia | 0,45-0,65 | cap. 6, p. 160 |
| cf/c del flap y su envergadura | 0,20-0,35 y 0,4-0,7 de la semienvergadura | tabla 6.5 y ec. (12.21) |

Fijos: MTOM 50 kg, carga útil 6 kg, Esb 160 Wh/kg, misión tipo y reserva de `parametros_aeronave.csv`.

### 4.2 Objetivos y restricciones

Objetivos (minimizar): f1 = energía necesaria de la misión con reserva (Wh), o equivalente 1 - margen; f2 = Δn de ráfaga a VC (calidad de la plataforma en turbulencia y carga estructural); variante de tres objetivos con f3 = velocidad de pérdida con flaps. f1 y f2 están en conflicto por W/S y A: un ala pequeña reduce la respuesta a ráfaga y la masa, y sube la pérdida y la potencia inducida.

Restricciones: g1 Vs con flaps a 500 m ≤ 18 m/s; g2 margen de energía ≥ 0; g3 5 % ≤ SM ≤ 20 % en las esquinas de carga; g4 envergadura ≤ 5,0 m (E: base automática y manejo en tierra; análogos 3,3-4,8 m); g5 cierre de masas con MTOM 50 kg y holgura ≥ un margen mínimo (E); g6 momento flector en la raíz ≤ admisible; g7 holgura de hélice ≥ 23 cm (cap. 10, p. 314). Tratamiento de restricciones por dominancia con factibilidad (regla de Deb: factible domina a no factible; entre no factibles, menor violación total), que es la que usa NSGA-II.

### 4.3 NSGA-II

- Algoritmo: Deb, Pratap, Agarwal y Meyarivan (2002), DOI 10.1109/4235.996017: ordenación rápida por frentes no dominados, distancia de apiñamiento, selección por torneo binario con elitismo (μ + λ).
- Operadores: cruce SBX con probabilidad 0,9 e índice de distribución 20; mutación polinomial con probabilidad 1/n e índice 20, que son los valores de las pruebas del propio artículo (sección de resultados) con población 100. Variables reales normalizadas a [0, 1] con sus cotas.
- Tamaño: población 100; 200 generaciones (20 000 evaluaciones; con un modelo analítico de milisegundos cabe en minutos en Python estándar); 11 semillas fijas (0 a 10) para estadística de mediana y dispersión.
- Implementación: biblioteca estándar (`random.Random(semilla)` por ejecución, sin estado global), en `cs/scripts/` con la capa que decida `design.json`; salida en JSON por la opción de la CLI.
- Calidad: hipervolumen (Zitzler y Thiele 1999) en el espacio de objetivos normalizado, con punto de referencia fijo 1,1 veces el peor valor factible del diseño base; en 2D se calcula exacto por barrido ordenado.
- Validación con frente conocido: ZDT1 (Zitzler, Deb y Thiele 2000), n = 30, f1 = x1, g = 1 + 9 Σ xi/(n - 1), f2 = g(1 - raíz(f1/g)); frente óptimo g = 1, f2 = 1 - raíz(f1). Hipervolumen exacto del frente con referencia (1; 1): ∫ raíz(f1) df1 = 2/3 ≈ 0,6667; con referencia (1,1; 1,1): 0,1 + 2/3 + 0,11 ≈ 0,8767. Criterio de aceptación (E): mediana de 11 semillas tras 250 generaciones con población 100 ≥ 0,99 del valor exacto, y distancia generacional media al frente analítico < 1e-3. Es una prueba unitaria que falla si se rompe el algoritmo.
- Convergencia: se registra el hipervolumen por generación; parada a las 200 generaciones o cuando el hipervolumen mejore menos de 1e-4 relativo durante 20 generaciones (E). Figura de convergencia con mediana y banda de semillas.
- Reproducibilidad: semilla, versión del código (hash del archivo), entradas por nombre y salida en JSON; el frente y el diseño elegido se regeneran con un comando; prueba de que la misma semilla da el mismo frente.
- Elección en el frente: punto de rodilla o el de mínima energía con Δn por debajo de un valor fijado, decidido por el autor; después se comprueba con barridos de una variable cada vez (comprobación al estilo de las carpetas de Raymer, p. 718) y con la sensibilidad a CD0, laminar, Esb y kcal.
- Comparación: diseño base (tractora actual) frente a diseño optimizado (bibiga), mismas funciones de entrada y misma lectura de salida.

## 5. Trazabilidad con Raymer

La tabla completa con un localizador por fila está en `cs/datos/diseno_conceptual.csv` (98 localizadores distintos de Raymer, de los capítulos 2 a 24). Resumen por subsección del paper:

| Subsección del paper | Tema | Cap. | Página impresa | Ecuación, tabla o figura | Qué se usa |
|:-|:-|:-|:-|:-|:-|
| Requisitos y proceso | requisitos | 2 | 9-12 | sec. 2.1 | origen y revisión de requisitos |
| Requisitos y proceso | fases | 2 | 13 | fig. 2.2 | fase conceptual |
| Requisitos y proceso | proceso | 2 | 19 | fig. 2.4 | bucle requisitos, boceto, dimensionado, análisis |
| Dimensionamiento inicial | masa al despegue | 3 | 29 | ec. (3.4) | forma del cierre de masas |
| Dimensionamiento inicial | masa en vacío | 3 | 31 | tabla 3.1 | We/W0 de UAV pequeño |
| Dimensionamiento inicial | compuesto | 3 | 30 | texto | factor 0,95 |
| Perfil, ala y colas | estrechamiento | 4 | 84 | fig. 4.23 y 4.24 | cota de λ |
| Perfil, ala y colas | diedro | 4 | 89 | tabla 4.2 | diedro de ala alta |
| Configuración | posición del ala | 4 | 89-90 | fig. 4.26 | ala alta |
| Configuración | tipo de cola | 4 | 98-100 | fig. 4.30 a 4.32 | V invertida |
| Configuración | botalones | 4 | 101 | texto | colas en botalones con propulsora |
| Configuración | cola y estela | 4 | 102 | fig. 4.33 | posición de la cola |
| Configuración | canard | 4 | 104-106 | fig. 4.35 | descarte de E |
| Perfil, ala y colas | colas | 4 | 111 | tabla 4.3 | A y λ de cola |
| Potencia y carga alar | P/W | 5 | 119 | tabla 5.2 | potencia de clase |
| Potencia y carga alar | W/S | 5 | 124 | tabla 5.5 | cotas de W/S |
| Potencia y carga alar | aproximación | 5 | 125 | texto | 1,3 Vs; W/S menor |
| Potencia y carga alar | pérdida | 5 | 126 | ec. (5.6) y (5.7) | restricción g1 |
| Dimensionamiento inicial | colas | 6 | 159 | ec. (6.28) y (6.29) | áreas de cola |
| Dimensionamiento inicial | volúmenes | 6 | 160 | tabla 6.4 | cotas de cHT y cVT; brazo 45-50 % |
| Dimensionamiento inicial | mandos | 6 | 162 | tabla 6.5 | flaps y timones |
| Configuración | área mojada | 7 | 204 | ec. (7.11) y (7.12) | Swet de superficies |
| Configuración | finura | 8 | 214 | texto | área mojada y finura 6-8 |
| Configuración | propulsora | 8 | 216 | texto | cierre trasero con hélice |
| Configuración | impacto | 8 | 249-250 | fig. 8.25 | masas detrás de lo protegido |
| Configuración | mantenimiento | 8 | 257 | texto | acceso a la batería |
| Propulsión y batería | tractora | 10 | 313-314 | fig. 10.25 | criterio C1 y C6 |
| Propulsión y batería | propulsora | 10 | 314 | texto | holgura 23 cm; tren |
| Propulsión y batería | hélice tras el ala | 10 | 315 | texto | estelas del ala |
| Tren y subsistemas | triciclo | 11 | 339-340 | texto | tren fijo |
| Tren y subsistemas | geometría del tren | 11 | 342 | fig. 11.5 | toque de cola |
| Aerodinámica | polar | 12 | 396 | ec. (12.4) | CD = CD0 + K CL^2 |
| Aerodinámica | pendiente | 12 | 399-400 | ec. (12.6) a (12.9) | CLα con F |
| Aerodinámica | CLmax | 12 | 405 | ec. (12.15) | CLmax limpio |
| Aerodinámica | flaps | 12 | 415-416 | ec. (12.21), tabla 12.2, fig. 12.21 | ΔCLmax |
| Aerodinámica | fricción equivalente | 12 | 416-417 | ec. (12.23), tabla 12.3 | control cruzado |
| Aerodinámica | composición | 12 | 417 | ec. (12.24) | CD0 por componentes |
| Aerodinámica | Reynolds | 12 | 418 | ec. (12.25) | R por componente |
| Aerodinámica | laminar | 12 | 419 | tabla 12.4 | fracción laminar |
| Aerodinámica | fricción | 12 | 420-421 | ec. (12.26) a (12.28), tabla 12.5, fig. 12.22 | Cf y corte por rugosidad |
| Aerodinámica | forma | 12 | 422-423 | ec. (12.30) a (12.33) | FF |
| Aerodinámica | interferencia | 12 | 425 | texto | Q |
| Aerodinámica | tren | 12 | 429 | tabla 12.6 | D/q de ruedas |
| Aerodinámica | protuberancias | 12 | 431 | tabla 12.8 | 5-10 % |
| Aerodinámica | Oswald | 12 | 444 | ec. (12.47) y (12.48) | K y límite de validez |
| Aerodinámica | succión | 12 | 447 | ec. (12.57) | contraste de K |
| Propulsión y batería | estela de hélice | 13 | 487 | ec. (13.21) | 2-5 % de propulsora |
| Estructuras y cargas | factores | 14 | 495 | tabla 14.2 | factores típicos |
| Estructuras y cargas | V-n | 14 | 496 | fig. 14.3 | diagrama |
| Estructuras y cargas | ráfaga | 14 | 498 | ec. (14.4) a (14.8) | Δn |
| Pesos | aproximado | 15 | 567-568 | tabla 15.2 | contraste y posiciones |
| Pesos | aviación general | 15 | 575-576 | ec. (15.46) a (15.51) | masas de componentes |
| Pesos | ajuste | 15 | 580 | tabla 15.4 | compuesto |
| Pesos | UAV | 15 | 581 | texto | calibración necesaria |
| Pesos | crecimiento | 15 | 582 | fig. 15.4 | margen |
| Estabilidad | punto neutro | 16 | 592 | ec. (16.9) y (16.10) | Xnp |
| Estabilidad | margen | 16 | 593 | ec. (16.11) | SM y valores típicos |
| Estabilidad | flujo descendente | 16 | 600-601 | fig. 16.11 | dε/dα |
| Estabilidad | hélice | 16 | 605 | ec. (16.29) | propulsora estabiliza |
| Actuaciones | óptimos | 17 | 640-641 | ec. (17.13) a (17.21) | Vmd y Vmp |
| Actuaciones | ascenso | 17 | 649-650 | ec. (17.39), fig. 17.4 | Vv |
| Compromiso y optimización | objetivo | 19 | 709 | texto | dimensionado como juez |
| Compromiso y optimización | escala | 19 | 717 | ec. (19.14) | CD0 que no escala |
| Compromiso y optimización | carpeta | 19 | 718-719 | fig. 19.1 | barridos de comprobación |
| Compromiso y optimización | estudios | 19 | 724 | tabla 19.1 | variables |
| Compromiso y optimización | multivariable | 19 | 726-728 | texto | 729 casos; MDO |
| Compromiso y optimización | genético | 19 | 729-730 | texto | fundamento del AG |
| Aviones eléctricos | motor | 20 | 739 | texto | eficiencia y +25 % |
| Aviones eléctricos | baterías | 20 | 748 | tabla 20.1 | Esb |
| Aviones eléctricos | autonomía | 20 | 755-757 | ec. (20.1) a (20.5) | E, R, Vv |
| Aviones eléctricos | rendimientos | 20 | 756 | texto | 0,98 x 0,95 = 0,93 |
| Aviones eléctricos | fracción de batería | 20 | 758-759 | ec. (20.6) a (20.10) | segmentos |
| Aviones eléctricos | dimensionado | 20 | 760 | ec. (20.11) | cierre de masas |
| Configuración | ala volante | 23 | 836 | texto | descarte de D |
| Configuración | canard propulsora | 23 | 844-845 | texto | descarte de E |
| Configuración | estela tractora | 23 | 847 | texto | asimetría |
| Configuración | UAV | 23 | 861-863 | texto | recuperación; 10-30 % |
| Ejemplos | ejemplo resuelto | 24 | 868 | sec. 24.2 | estructura de la sección |

## 6. Estructura propuesta de la sección y del anexo

**Sección 3 «Diseño y optimización»** (cada subsección cita a Raymer varias veces, con capítulo, página y ecuación o tabla).

1. *Requisitos y proceso de diseño*. Requisitos R-M1 a R-M4 y bucle del proceso (cap. 2). Figura: diagrama del proceso adaptado (requisitos, configuración, modelos, NSGA-II, comprobación).
2. *Elección de la configuración*. Candidatos, criterios, pesos y puntuaciones; ganador, subdecisiones de ala y cola, descartes (cap. 4, 8, 10, 23). Tabla: matriz de decisión. Figura: siluetas en planta de los cinco candidatos con la estela de la hélice y la sonda.
3. *Dimensionamiento inicial y punto de diseño*. Cierre de masas eléctrico, W/S y P/W de clase, diagrama de restricciones (cap. 3, 5, 6 y 20; Tema 4 y 6). Figura: diagrama P/W frente a W/S con el punto de diseño.
4. *Aerodinámica*. Polar por componentes y Oswald (cap. 12; Nita y Scholz; Tema 5). Tabla: aportación de cada componente a CD0. Figura: polar y L/D frente a V.
5. *Masas y centrado*. Ecuaciones de aviación general calibradas, batería, envolvente de CG (cap. 15 y 16). Tabla: masas por grupo, base frente a optimizado. Figura: envolvente de CG con las esquinas de carga.
6. *Energía y actuaciones*. Misión por segmentos, pérdida, ascenso, velocidades óptimas, carga útil frente a autonomía (cap. 17 y 20; Tema 7). Figura: carga útil frente a autonomía.
7. *Cargas y estabilidad*. Ráfaga y maniobra (cap. 14; Tema 10), volúmenes de cola y margen estático (cap. 6 y 16; Tema 8). Figura: diagrama V-n del diseño optimizado.
8. *Formulación de la optimización*. Variables, cotas, objetivos y restricciones (cap. 19). Tabla: variables y cotas con su razón.
9. *Algoritmo y validación*. NSGA-II, operadores y parámetros; validación en ZDT1 contra el frente analítico. Figura: frente de ZDT1 obtenido sobre el analítico e hipervolumen frente a generaciones.
10. *Resultados*. Frente de Pareto, diseño elegido, convergencia con semillas. Figuras: frente de Pareto con el diseño base y el elegido; convergencia del hipervolumen.
11. *Sensibilidad y límites*. Sensibilidad del diseño elegido a CD0, laminar, Esb, kcal y pesos de la matriz; límites de validez de cada modelo. Tabla: sensibilidad. Tabla final: comparación diseño base y optimizado (W/S, A, b, L/D, energía, margen, Δn, Vs, SM, masas).

**Anexo C «Modelos y algoritmo»**: ecuaciones completas con unidades y localizador; tabla de coeficientes con fuente; seudocódigo de NSGA-II; prueba de ZDT1; comandos de reproducción y semillas; tabla de trazabilidad con Raymer (la de la sección 5, generada desde el CSV).

## 7. Problemas abiertos

- Ec. (12.27) de Raymer ilegible en la copia del autor (p. 420): cotejarla en el libro impreso antes de programarla.
- La ficha de AIAA no se pudo abrir de forma automática (el sitio bloquea); la ficha está verificada en Crossref, en la redirección del DOI y en la página de créditos del libro.
- Calibración de masas y de resistencia con un solo análogo completo (Penguin BE); falta un segundo análogo con masa en vacío, potencia y geometría publicadas para comprobarla.
- BOREAL: la afirmación «el morro es la sonda de 5 agujeros» procede del resumen del artículo; la página de AMS bloquea la descarga y conviene leer el texto completo para confirmar la posición del motor.
- Masa de los botalones y del mástil de morro: decisión (E) hasta tener un tubo de catálogo.
- Validez de Nita y Scholz por encima de A = 15 y de las ecuaciones de aviación general a 50 kg: se tratan como extrapolación y se cubren con la sensibilidad.
- La matriz de decisión depende del peso de C1 (umbral 15 sobre 100): el autor debe confirmar ese peso.
- Cambiar la configuración afecta a archivos que hoy editan otros agentes (parámetros, código, tablas, Fusion, Blender): el cambio se ordena desde la sesión principal.
