"""Hipervolumen exacto en dos objetivos (Zitzler y Thiele 1999) y problema ZDT1 con su frente analitico (Zitzler, Deb y Thiele 2000)."""
import math
import sys
import time

MUESTRAS_FRENTE_ZDT = 20001


def no_dominados(puntos):
    """Puntos de dos objetivos que ningun otro domina, ordenados por el primer objetivo."""
    frente, mejor_segundo = [], math.inf
    for punto in sorted(set(puntos)):
        if punto[1] < mejor_segundo:
            frente.append(punto)
            mejor_segundo = punto[1]
    return frente


def hipervolumen(puntos, referencia):
    """Area dominada por los puntos y acotada por la referencia, por barrido ordenado."""
    dentro = [p for p in puntos if p[0] < referencia[0] and p[1] < referencia[1]]
    frente = no_dominados(dentro)
    area = 0.0
    for i, (f1, f2) in enumerate(frente):
        siguiente = frente[i + 1][0] if i + 1 < len(frente) else referencia[0]
        area += (siguiente - f1) * (referencia[1] - f2)
    print(f"{time.strftime('%H:%M:%S')} [devlog] frente.hipervolumen puntos={len(puntos)} dentro={len(dentro)} frente={len(frente)} area={area:.5f}", file=sys.stderr)
    return area


class Zdt1:
    """f1 = x1; g = 1 + c sum(x2..xn)/(n - 1); f2 = g (1 - raiz(f1/g)); sin restricciones."""

    def __init__(self, variables, coeficiente_g):
        self.dimension = variables
        self._c = coeficiente_g

    def evaluar(self, x):
        g = 1 + self._c * sum(x[1:]) / (self.dimension - 1)
        return (x[0], g * (1 - math.sqrt(x[0] / g))), 0.0, {}

    @staticmethod
    def hipervolumen_exacto(referencia):
        """Integral de raiz(f1) entre 0 y 1 mas los rectangulos hasta la referencia: 2/3 con (1; 1)."""
        return 2 / 3 + (referencia - 1) + (referencia - 1) * referencia

    @staticmethod
    def distancia_generacional(puntos):
        """Media de la distancia de cada punto al frente analitico (t^2, 1 - t), muestreado con paso uniforme en t."""
        pasos = [i / (MUESTRAS_FRENTE_ZDT - 1) for i in range(MUESTRAS_FRENTE_ZDT)]
        frente = [(t * t, 1 - t) for t in pasos]
        distancias = [min(math.dist(p, q) for q in frente) for p in puntos]
        print(f"{time.strftime('%H:%M:%S')} [devlog] frente.Zdt1.distancia_generacional puntos={len(puntos)} maxima={max(distancias):.2e}", file=sys.stderr)
        return sum(distancias) / len(distancias)
