# Guion · CS-BRISA (5 minutos)

Lo que se dice es el título y el subtítulo de cada diapositiva, con una o dos frases más (R66).

Cálculo del tiempo: 630 palabras en total (suma de las notas de las 8 diapositivas, contadas por palabras separadas por espacios, cifras incluidas) a 140 palabras por minuto: 630 / 140 = 4,5 min = 4 min 30 s, con 30 s de margen sobre los 5 min. Palabras por diapositiva: 44, 94, 82, 91, 87, 88, 89 y 55.

| N.º | Diapositiva | Palabras | Tiempo | Acumulado |
|:-:|:-|:-:|:-:|:-:|
| 01 | Portada | 44 | 0:19 | 0:19 |
| 02 | Misión | 94 | 0:40 | 0:59 |
| 03 | Aeronave | 82 | 0:35 | 1:34 |
| 04 | Configuración y optimización | 91 | 0:39 | 2:13 |
| 05 | CS-BRISA | 87 | 0:37 | 2:50 |
| 06 | Ráfaga | 88 | 0:38 | 3:28 |
| 07 | Energía y mantenimiento | 89 | 0:38 | 4:06 |
| 08 | Cierre | 55 | 0:24 | 4:30 |

## 01 · Portada (0:19)
Presento BRISA, un sistema de aeronave no tripulada de ala fija eléctrico que perfila el viento y la cizalladura bajo 500 metros en la senda de aproximación de un aeropuerto, y CS-BRISA, la especificación de certificación que propongo para él. Empiezo por la misión.

## 02 · Misión (0:40)
BRISA mide el viento y la cizalladura donde aproximan los aviones. Perfila de forma autónoma el viento, la cizalladura y la turbulencia bajo 500 metros en la senda de aproximación: el mismo fenómeno que mide es la carga que debe resistir. Sube en perfil a 2,5 metros por segundo y vuela seis tramos de 5 kilómetros a 100, 250 y 400 metros. La misión dura 32,4 minutos y 52,4 con la reserva de 20. Vuela de forma autónoma más allá del alcance visual, y por eso va a la categoría certificada. Ahora, la aeronave.

## 03 · Aeronave (0:35)
Es una bibiga propulsora eléctrica de 50 kilos y 5 metros de envergadura. Ala alta, hélice tras el ala entre dos botalones y cola en V invertida: las sondas del mástil de morro miden aire que ni la hélice ni el ala han perturbado. Lleva 6 kilos de carga útil y una batería de ion de litio de 8,3 kilos con 1061 vatios hora utilizables, y mide a 23,4 metros por segundo. Por qué esta forma y estas proporciones, en la siguiente.

## 04 · Configuración y optimización (0:39)
La matriz elige la bibiga y el NSGA-II ajusta sus proporciones. La bibiga propulsora gana la matriz de decisión por 3,80 a 3,65 frente a la tractora convencional, sobre todo por el aire limpio para las sondas. Después, el algoritmo genético NSGA-II busca el compromiso entre la energía de la misión y la respuesta a la ráfaga: 221 100 evaluaciones y un frente de 319 diseños. Elijo el de mínima energía, 849 vatios hora, que a cambio responde más a la ráfaga. Esa respuesta a la ráfaga vuelve en la CS.

## 05 · CS-BRISA (0:37)
CS-BRISA sigue la CS-23 y añade dos subpartes propias de un UAS. Son 79 requisitos en nueve subpartes, de la A a la I, más 3 en el apéndice A. De la A a la G sigue la CS-23 enmienda 6 de EASA; la H, enlace de mando y control, y la I, detección y evitación, salen de la condición especial para UAS ligeros y de las recomendaciones de JARUS. La SORA justifica la categoría en la subparte A. La subparte C, estructuras, es la del ejemplo.

## 06 · Ráfaga (0:38)
La ráfaga a la velocidad de crucero de diseño fija el factor de diseño: 4,16 límite a la masa máxima y 7,86 último a 34,1 kilos. Con la ráfaga de 15,24 metros por segundo, el factor límite supera al de maniobra, 3,80; con menos masa la respuesta crece, y el último sube de 6,24 a la masa máxima a 7,86 a la masa mínima de vuelo. El flector se sigue calculando a la masa máxima. Es el ejemplo trabajado del apéndice B. Ahora, la energía y el mantenimiento.

## 07 · Energía y mantenimiento (0:38)
La misión con reserva usa el 80 por ciento de la energía utilizable. 545 vatios hora de misión y 303 de reserva suman 849 de 1061, con el margen mínimo del 20 por ciento. El mantenimiento fija una tarea por sistema: la estructura se inspecciona por suceso cuando se supera el factor límite de 4,16, y la batería, que es el sistema de vida más corta, se retira cuando su estado de salud baja del 80 por ciento, que es justo lo que pide la misión con reserva. Cierro.

## 08 · Cierre (0:24)
BRISA tiene una CS propia y trazable, con las cargas de ráfaga resueltas. Misión, forma, energía, requisitos y mantenimiento salen de un mismo conjunto de parámetros. Lo siguiente es medir en vuelo la potencia real, que decide el margen de energía: con una hélice que rinda 0,70, el margen baja al 9,2 por ciento. Gracias.

Cifras: las del paper compilado (valores de la misión, de la aeronave, de la optimización y de las cargas) a 14 de diciembre de 2026; si el paper cambia, se regenera `datos/datos.js` y se repasan estas frases (ver `../PROVENANCE.md`).
