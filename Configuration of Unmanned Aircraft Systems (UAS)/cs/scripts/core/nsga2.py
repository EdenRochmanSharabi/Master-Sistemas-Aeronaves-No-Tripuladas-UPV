"""NSGA-II de Deb et al. (2002): orden por no dominacion, agrupamiento, torneo binario, SBX, mutacion polinomial y elitismo."""
import random
import sys
import time
from dataclasses import dataclass, field

INFINITO = float("inf")
PROBABILIDAD_CRUCE_VARIABLE = 0.5
EPSILON_SBX = 1e-14


@dataclass(frozen=True)
class Ajustes:
    poblacion: int
    generaciones: int
    probabilidad_cruce: float
    indice_cruce: float
    indice_mutacion: float


@dataclass
class Individuo:
    x: list
    objetivos: tuple
    violacion: float
    datos: dict = field(default_factory=dict)
    rango: int = 0
    agrupamiento: float = 0.0


def domina(a, b):
    """Dominancia con factibilidad (regla de Deb): factible antes que no factible; entre no factibles, menor violacion."""
    if a.violacion > 0 or b.violacion > 0:
        return a.violacion < b.violacion
    mejor = False
    for fa, fb in zip(a.objetivos, b.objetivos):
        if fa > fb:
            return False
        mejor = mejor or fa < fb
    return mejor


def frentes_no_dominados(poblacion):
    """Ordenacion rapida por frentes; asigna el rango y devuelve la lista de frentes."""
    dominados = [[] for _ in poblacion]
    cuenta = [0] * len(poblacion)
    frentes = [[]]
    for i, a in enumerate(poblacion):
        for j in range(i + 1, len(poblacion)):
            b = poblacion[j]
            if domina(a, b):
                dominados[i].append(j)
                cuenta[j] += 1
            elif domina(b, a):
                dominados[j].append(i)
                cuenta[i] += 1
        if cuenta[i] == 0:
            frentes[0].append(i)
    while frentes[-1]:
        siguiente = []
        for i in frentes[-1]:
            poblacion[i].rango = len(frentes) - 1
            for j in dominados[i]:
                cuenta[j] -= 1
                if cuenta[j] == 0:
                    siguiente.append(j)
        frentes.append(siguiente)
    print(f"{time.strftime('%H:%M:%S')} [devlog] nsga2.frentes_no_dominados individuos={len(poblacion)} frentes={len(frentes) - 1} "
          f"primero={len(frentes[0])}", file=sys.stderr)
    return [[poblacion[i] for i in f] for f in frentes[:-1]]


def agrupamiento(frente):
    """Distancia de agrupamiento: extremos infinitos, interiores por el hueco normalizado en cada objetivo."""
    for individuo in frente:
        individuo.agrupamiento = 0.0
    for m in range(len(frente[0].objetivos)):
        orden = sorted(frente, key=lambda ind: ind.objetivos[m])
        rango = orden[-1].objetivos[m] - orden[0].objetivos[m]
        orden[0].agrupamiento = orden[-1].agrupamiento = INFINITO
        if rango == 0:
            continue
        for k in range(1, len(orden) - 1):
            orden[k].agrupamiento += (orden[k + 1].objetivos[m] - orden[k - 1].objetivos[m]) / rango


def torneo(poblacion, rng):
    a, b = rng.sample(poblacion, 2)
    if a.rango != b.rango:
        return a if a.rango < b.rango else b
    return a if a.agrupamiento >= b.agrupamiento else b


def _beta_q(rng, beta, indice):
    alfa = 2 - beta ** -(indice + 1)
    u = rng.random()
    if u <= 1 / alfa:
        return (u * alfa) ** (1 / (indice + 1))
    return (1 / (2 - u * alfa)) ** (1 / (indice + 1))


def sbx(rng, x1, x2, ajustes):
    """Cruce binario simulado con cotas [0, 1] (Deb y Agrawal, como en el codigo de NSGA-II)."""
    h1, h2 = list(x1), list(x2)
    if rng.random() > ajustes.probabilidad_cruce:
        return h1, h2
    for i, (a, b) in enumerate(zip(x1, x2)):
        if rng.random() > PROBABILIDAD_CRUCE_VARIABLE or abs(a - b) <= EPSILON_SBX:
            continue
        y1, y2 = min(a, b), max(a, b)
        c1 = 0.5 * (y1 + y2 - _beta_q(rng, 1 + 2 * y1 / (y2 - y1), ajustes.indice_cruce) * (y2 - y1))
        c2 = 0.5 * (y1 + y2 + _beta_q(rng, 1 + 2 * (1 - y2) / (y2 - y1), ajustes.indice_cruce) * (y2 - y1))
        c1, c2 = min(max(c1, 0.0), 1.0), min(max(c2, 0.0), 1.0)
        h1[i], h2[i] = (c2, c1) if rng.random() < PROBABILIDAD_CRUCE_VARIABLE else (c1, c2)
    return h1, h2


def mutacion_polinomial(rng, x, indice):
    """Mutacion polinomial acotada con probabilidad 1/n por variable."""
    probabilidad = 1 / len(x)
    hijo = list(x)
    for i, y in enumerate(x):
        if rng.random() > probabilidad:
            continue
        u, potencia = rng.random(), 1 / (indice + 1)
        if u < 0.5:
            delta = (2 * u + (1 - 2 * u) * (1 - y) ** (indice + 1)) ** potencia - 1
        else:
            delta = 1 - (2 * (1 - u) + 2 * (u - 0.5) * y ** (indice + 1)) ** potencia
        hijo[i] = min(max(y + delta, 0.0), 1.0)
    return hijo


class Nsga2:
    """Ejecuta NSGA-II sobre un problema con variables normalizadas en [0, 1] y un generador propio por semilla."""

    def __init__(self, problema, ajustes):
        self._problema = problema
        self._ajustes = ajustes

    def _individuo(self, x):
        objetivos, violacion, datos = self._problema.evaluar(x)
        return Individuo(x, objetivos, violacion, datos)

    def _descendencia(self, poblacion, rng):
        hijos = []
        while len(hijos) < self._ajustes.poblacion:
            x1, x2 = sbx(rng, torneo(poblacion, rng).x, torneo(poblacion, rng).x, self._ajustes)
            for x in (x1, x2):
                hijos.append(self._individuo(mutacion_polinomial(rng, x, self._ajustes.indice_mutacion)))
        return hijos[:self._ajustes.poblacion]

    def _supervivientes(self, union):
        elegidos = []
        for frente in frentes_no_dominados(union):
            agrupamiento(frente)
            if len(elegidos) + len(frente) > self._ajustes.poblacion:
                frente.sort(key=lambda ind: ind.agrupamiento, reverse=True)
                elegidos += frente[:self._ajustes.poblacion - len(elegidos)]
                break
            elegidos += frente
        return elegidos

    def ejecutar(self, semilla, observador=None):
        """Poblacion final; el observador recibe (generacion, poblacion) tras cada generacion."""
        rng = random.Random(semilla)
        dimension = self._problema.dimension
        inicio = time.perf_counter()
        poblacion = self._supervivientes([self._individuo([rng.random() for _ in range(dimension)]) for _ in range(self._ajustes.poblacion)])
        for generacion in range(self._ajustes.generaciones):
            poblacion = self._supervivientes(poblacion + self._descendencia(poblacion, rng))
            if observador is not None:
                observador(generacion, poblacion)
        factibles = sum(ind.violacion == 0 for ind in poblacion)
        print(f"{time.strftime('%H:%M:%S')} [devlog] nsga2.Nsga2.ejecutar semilla={semilla} generaciones={self._ajustes.generaciones} "
              f"factibles={factibles} ms={1000 * (time.perf_counter() - inicio):.0f}", file=sys.stderr)
        return poblacion
