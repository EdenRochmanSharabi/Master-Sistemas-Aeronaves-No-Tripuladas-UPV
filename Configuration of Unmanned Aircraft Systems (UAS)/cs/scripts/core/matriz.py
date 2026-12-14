"""Matriz de decision de la configuracion: total ponderado de cada candidato, sensibilidad a los pesos y umbral de empate."""
import math
import sys
import time

TOLERANCIA_EMPATE = 1e-9


def totales(filas, candidatos, columna_peso):
    """Suma de peso por puntuacion entre la suma de los pesos, por candidato."""
    pesos = sum(float(f[columna_peso]) for f in filas)
    resultado = {c: sum(float(f[columna_peso]) * float(f[c]) for f in filas) / pesos for c in candidatos}
    print(f"{time.strftime('%H:%M:%S')} [devlog] matriz.totales criterios={len(filas)} pesos={pesos:g} mejor={max(resultado, key=resultado.get)}", file=sys.stderr)
    return resultado


def ganadores(resultado):
    """Candidatos con el mayor total; mas de uno si empatan."""
    mejor = max(resultado.values())
    return sorted(c for c, total in resultado.items() if math.isclose(total, mejor, rel_tol=TOLERANCIA_EMPATE))


def _con_factor(filas, columna_peso, criterio, factor):
    return [{**f, columna_peso: float(f[columna_peso]) * factor} if f["criterio"] == criterio else f for f in filas]


def sensibilidad(filas, candidatos, columna_peso, factores):
    """Un caso por criterio y factor (nombre: numero): su peso multiplicado, totales renormalizados y ganadores."""
    casos = []
    for f in filas:
        for nombre, factor in factores.items():
            resultado = totales(_con_factor(filas, columna_peso, f["criterio"], factor), candidatos, columna_peso)
            casos.append({"criterio": f["criterio"], "factor": nombre, "peso": float(f[columna_peso]) * factor,
                          "totales": resultado, "ganadores": ganadores(resultado)})
    print(f"{time.strftime('%H:%M:%S')} [devlog] matriz.sensibilidad casos={len(casos)} ganadores={sorted({'='.join(c['ganadores']) for c in casos})}", file=sys.stderr)
    return casos


def umbral(filas, candidatos, columna_peso):
    """Peso de un criterio con el que el ganador empata con otro candidato, el de menor cambio relativo sobre su peso."""
    base = totales(filas, candidatos, columna_peso)
    ganador = max(base, key=base.get)
    mejor = None
    for f in filas:
        resto = [g for g in filas if g is not f]
        for rival in (c for c in candidatos if c != ganador):
            diferencia = float(f[ganador]) - float(f[rival])
            if diferencia == 0:
                continue
            empate = sum(float(g[columna_peso]) * (float(g[rival]) - float(g[ganador])) for g in resto) / diferencia
            cambio = empate / float(f[columna_peso]) - 1
            if empate >= 0 and (mejor is None or abs(cambio) < abs(mejor["cambio"])):
                mejor = {"criterio": f["criterio"], "rival": rival, "ganador": ganador, "peso": empate, "peso_actual": float(f[columna_peso]), "cambio": cambio}
    print(f"{time.strftime('%H:%M:%S')} [devlog] matriz.umbral criterio={mejor['criterio']} rival={mejor['rival']} peso={mejor['peso']:.3f}", file=sys.stderr)
    return mejor
