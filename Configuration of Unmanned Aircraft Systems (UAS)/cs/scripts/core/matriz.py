"""Matriz de decision de la configuracion: total ponderado de cada candidato con los pesos y puntuaciones leidos por nombre."""
import sys
import time


def totales(filas, candidatos, columna_peso):
    """Suma de peso por puntuacion entre la suma de los pesos, por candidato."""
    pesos = sum(float(f[columna_peso]) for f in filas)
    resultado = {c: sum(float(f[columna_peso]) * float(f[c]) for f in filas) / pesos for c in candidatos}
    print(f"{time.strftime('%H:%M:%S')} [devlog] matriz.totales criterios={len(filas)} pesos={pesos:g} mejor={max(resultado, key=resultado.get)}", file=sys.stderr)
    return resultado
