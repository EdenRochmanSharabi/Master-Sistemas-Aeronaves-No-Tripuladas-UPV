"""CSV largo del resultado de la optimizacion (bloque, indice, magnitud, valor): escritura desde el estudio y lectura por nombre."""
import csv
import sys
import time
from collections import defaultdict

from core.dimensionado import PORCENTAJE

COLUMNAS = ("bloque", "indice", "magnitud", "valor")
SIGNOS = {-1: "menos", 1: "mas"}


def _frente(problema, frente, elegido):
    for i, ind in enumerate(frente):
        datos = {**ind.datos, **dict(zip(problema.objetivos, ind.objetivos)), "elegido": int(ind is elegido)}
        yield from (("frente", i, m, n) for m, n in datos.items())


def _sensibilidad(problema, filas, base):
    for f in filas:
        indice = f"{f['variable']}_{SIGNOS[f['signo']]}"
        datos = {"valor": f["valor"], **dict(zip(problema.objetivos, f["objetivos"])), "violacion": f["violacion"], "dentro_de_cotas": int(f["dentro_de_cotas"]),
                 **{f"variacion_{o}": PORCENTAJE * (n / base[o] - 1) for o, n in zip(problema.objetivos, f["objetivos"])}}
        yield from (("sensibilidad", indice, m, n) for m, n in datos.items())


def _convergencia(curvas, resumen):
    for g, fila in enumerate(resumen, start=1):
        yield from (("convergencia", g, m, n) for m, n in fila.items())
        yield from (("convergencia", g, f"semilla_{s}", c[g - 1]) for s, c in enumerate(curvas))


def _zdt(validacion):
    for fila in validacion["semillas"]:
        yield from (("zdt", fila["semilla"], m, fila[m]) for m in ("hipervolumen", "relacion", "distancia"))
    yield from (("zdt", "mediana", m, n) for m, n in validacion["mediana"].items())
    yield ("zdt", "exacto", "hipervolumen", validacion["exacto"])
    yield ("zdt", "criterio", "aceptada", int(validacion["aceptada"]))


def _poblacion(problema, generacion, poblacion):
    for i, (*objetivos, factible) in enumerate(poblacion):
        yield from (("generaciones", f"{generacion}_{i}", m, n) for m, n in (*zip(problema.objetivos, objetivos), ("factible", int(factible)), ("generacion", generacion)))


def _extras(problema, r):
    for generacion in r["generaciones_guardadas"]:
        yield from _poblacion(problema, generacion, r["poblaciones"][generacion - 1])
    for i, (f1, f2) in enumerate(r["frente_zdt"]):
        yield from (("zdt_frente", i, "f1", f1), ("zdt_frente", i, "f2", f2))
    for caso, filas in r["polares"].items():
        for i, fila in enumerate(filas):
            yield from (("polar", f"{caso}_{i}", m, n) for m, n in {**fila, "caso": caso}.items())


def filas_resultado(problema, resultados):
    """Todas las filas del CSV a partir de los resultados del estudio (diccionario por nombre)."""
    r = resultados
    filas = [*_frente(problema, r["frente"], r["elegido"]), *_convergencia(r["curvas"], r["convergencia"]), *_zdt(r["zdt"]),
             *_sensibilidad(problema, r["sensibilidad"], r["informes"]["elegido"]), *_extras(problema, r)]
    for caso, informe in r["informes"].items():
        filas += [(caso, caso, m, n) for m, n in informe.items()]
    filas += [("estudio", "estudio", m, n) for m, n in r["estudio"].items()]
    return filas


def escribir_resultado(ruta, filas):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(COLUMNAS)
        escritor.writerows(filas)
    print(f"{time.strftime('%H:%M:%S')} [devlog] resultado.escribir_resultado ruta={ruta.name} filas={len(filas)}", file=sys.stderr)


def reemplazar_bloques(ruta, bloques):
    """Sustituye en el CSV los bloques dados ({bloque: {indice: {magnitud: valor}}}) y conserva los demas."""
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = [tuple(f) for f in csv.reader(archivo)][1:]
    conservadas = [f for f in filas if f[0] not in bloques]
    nuevas = [(b, i, m, n) for b, indices in bloques.items() for i, datos in indices.items() for m, n in datos.items()]
    print(f"{time.strftime('%H:%M:%S')} [devlog] resultado.reemplazar_bloques conservadas={len(conservadas)} nuevas={len(nuevas)}", file=sys.stderr)
    escribir_resultado(ruta, conservadas + nuevas)


def escribir_animacion(ruta, objetivos, poblaciones):
    """Poblacion de cada generacion de la semilla de registro: generacion, individuo, objetivos y factibilidad."""
    filas = [(g, i, *obj, int(factible)) for g, pob in enumerate(poblaciones, start=1) for i, (*obj, factible) in enumerate(pob)]
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(("generacion", "individuo", *objetivos, "factible"))
        escritor.writerows(filas)
    print(f"{time.strftime('%H:%M:%S')} [devlog] resultado.escribir_animacion ruta={ruta.name} filas={len(filas)}", file=sys.stderr)


def _numero(texto):
    try:
        return float(texto)
    except ValueError:
        return texto


def leer_resultado(ruta):
    """bloques[bloque][indice][magnitud] = valor (numero cuando lo es)."""
    bloques = defaultdict(lambda: defaultdict(dict))
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    for fila in filas:
        bloques[fila["bloque"]][fila["indice"]][fila["magnitud"]] = _numero(fila["valor"])
    print(f"{time.strftime('%H:%M:%S')} [devlog] resultado.leer_resultado ruta={ruta.name} filas={len(filas)} bloques={len(bloques)}", file=sys.stderr)
    return bloques
