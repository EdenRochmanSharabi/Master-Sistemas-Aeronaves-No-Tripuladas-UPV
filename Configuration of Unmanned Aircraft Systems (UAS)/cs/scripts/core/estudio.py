"""Estudio completo: validacion en ZDT1, NSGA-II sobre la aeronave con varias semillas, frente conjunto, eleccion y sensibilidad."""
import statistics
import sys
import time

from core.dimensionado import PORCENTAJE
from core.frente import Zdt1, hipervolumen, no_dominados
from core.nsga2 import Nsga2


def _normalizados(poblacion, escala):
    return [tuple(f / e for f, e in zip(ind.objetivos, escala)) for ind in poblacion if ind.violacion == 0]


class Estudio:
    """Ejecuta el estudio con ajustes y criterios leidos por nombre; devuelve bloques de resultados planos."""

    def __init__(self, numero, problema, ajustes, ajustes_zdt, semilla_registro):
        self._n = numero
        self._problema = problema
        self._ajustes = ajustes
        self._ajustes_zdt = ajustes_zdt
        self._semillas = range(int(numero("nsga_semillas")))
        self._registro = semilla_registro
        self.poblaciones = []
        self.frente_zdt = []

    def validacion_zdt(self):
        """Hipervolumen y distancia generacional por semilla, con la relacion al hipervolumen exacto."""
        zdt = Zdt1(int(self._n("zdt_variables")), self._n("zdt_coeficiente_g"))
        referencia = self._n("zdt_referencia")
        exacto = Zdt1.hipervolumen_exacto(referencia)
        filas = []
        for semilla in self._semillas:
            puntos = [ind.objetivos for ind in Nsga2(zdt, self._ajustes_zdt).ejecutar(semilla)]
            if semilla == self._registro:
                self.frente_zdt = puntos
            volumen = hipervolumen(puntos, (referencia, referencia))
            filas.append({"semilla": semilla, "hipervolumen": volumen, "relacion": volumen / exacto, "distancia": Zdt1.distancia_generacional(puntos)})
        resumen = {m: statistics.median(f[m] for f in filas) for m in ("hipervolumen", "relacion", "distancia")}
        aceptada = resumen["relacion"] >= self._n("zdt_aceptacion_hipervolumen") and resumen["distancia"] < self._n("zdt_aceptacion_distancia")
        print(f"{time.strftime('%H:%M:%S')} [devlog] estudio.Estudio.validacion_zdt semillas={len(filas)} relacion={resumen['relacion']:.4f} "
              f"distancia={resumen['distancia']:.2e} aceptada={aceptada}", file=sys.stderr)
        return {"semillas": filas, "mediana": resumen, "exacto": exacto, "aceptada": aceptada}

    def optimizacion(self, escala):
        """Poblaciones finales y curva de hipervolumen normalizado por semilla; de la semilla de registro, la poblacion de cada generacion."""
        referencia = (self._n("hv_referencia_relativa"),) * len(escala)
        finales, curvas = [], []
        for semilla in self._semillas:
            curva = []

            def observador(generacion, pob, curva=curva, semilla=semilla):
                curva.append(hipervolumen(_normalizados(pob, escala), referencia))
                if semilla == self._registro:
                    self.poblaciones.append([(*ind.objetivos, ind.violacion == 0) for ind in pob])
            finales.append(Nsga2(self._problema, self._ajustes).ejecutar(semilla, observador))
            curvas.append(curva)
            print(f"{time.strftime('%H:%M:%S')} [devlog] estudio.Estudio.optimizacion semilla={semilla} hv_final={curva[-1]:.4f}", file=sys.stderr)
        return finales, curvas

    @staticmethod
    def frente_conjunto(finales):
        """Individuos factibles no dominados de la union de las poblaciones finales."""
        factibles = {ind.objetivos: ind for pob in finales for ind in pob if ind.violacion == 0}
        frente = [factibles[p] for p in no_dominados(list(factibles))]
        print(f"{time.strftime('%H:%M:%S')} [devlog] estudio.Estudio.frente_conjunto factibles={len(factibles)} frente={len(frente)}", file=sys.stderr)
        return frente

    @staticmethod
    def elegir(frente):
        """Minima energia necesaria entre los factibles; margen y perdida ya son restricciones."""
        return min(frente, key=lambda ind: ind.objetivos[0])

    def sensibilidad(self, valores):
        """Objetivos y violacion con cada variable a mas y menos el paso alrededor del diseno dado."""
        paso = self._n("sensibilidad_paso") / PORCENTAJE
        filas = []
        for variable in self._problema.variables:
            for signo in (-1, 1):
                cambiados = {**valores, variable: valores[variable] * (1 + signo * paso)}
                objetivos, violacion, _ = self._problema.evaluar_valores(cambiados)
                minimo, maximo = self._problema.cotas[variable]
                filas.append({"variable": variable, "signo": signo, "valor": cambiados[variable], "objetivos": objetivos, "violacion": violacion,
                              "dentro_de_cotas": minimo <= cambiados[variable] <= maximo})
        print(f"{time.strftime('%H:%M:%S')} [devlog] estudio.Estudio.sensibilidad casos={len(filas)} no_factibles={sum(f['violacion'] > 0 for f in filas)}", file=sys.stderr)
        return filas

    @staticmethod
    def convergencia(curvas):
        """Mediana, minimo y maximo del hipervolumen de las semillas en cada generacion."""
        return [{"mediana": statistics.median(g), "minimo": min(g), "maximo": max(g)} for g in zip(*curvas)]
