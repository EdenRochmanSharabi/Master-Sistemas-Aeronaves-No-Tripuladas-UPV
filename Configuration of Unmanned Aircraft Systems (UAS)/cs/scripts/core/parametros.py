"""Valores de diseno por nombre: entradas del CSV de parametros (R, E, C) y derivados (D)."""
import csv
import math
import sys
import time
from dataclasses import dataclass, replace

from core.fuentes import SEPARADOR_RESPALDO

ETIQUETA_CITADO = "C"
ETIQUETA_DERIVADO = "D"
TOLERANCIA_RELATIVA = 1e-9


@dataclass(frozen=True)
class Valor:
    ident: str
    numero: float
    unidad: str
    etiqueta: str
    decimales: int
    explicacion: str
    respaldos: frozenset


@dataclass(frozen=True)
class Derivado:
    ident: str
    unidad: str
    decimales: int
    formula: str
    calculo: object


def leer_filas(ruta):
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    print(f"{time.strftime('%H:%M:%S')} [devlog] parametros.leer_filas ruta={ruta.name} filas={len(filas)}", file=sys.stderr)
    return filas


def _decimales(texto):
    return len(texto.partition(".")[2])


def comprobar_respaldo(fuente, valor):
    """Cada respaldo existe en el CSV de similares; un valor citado (C) aparece en su celda."""
    for respaldo in valor.respaldos:
        presentes = fuente.numeros(*respaldo.split(SEPARADOR_RESPALDO))
        if valor.etiqueta != ETIQUETA_CITADO:
            continue
        if not any(math.isclose(valor.numero, n, rel_tol=TOLERANCIA_RELATIVA) for n in presentes):
            print(f"{time.strftime('%H:%M:%S')} [devlog] parametros.comprobar_respaldo discrepancia ident={valor.ident} respaldo={respaldo!r}", file=sys.stderr)
            raise ValueError(f"{valor.ident}={valor.numero} no aparece en la celda {respaldo} (numeros: {presentes})")


def con_referencia(entradas, prefijo):
    """Entradas mas una copia sin el prefijo de cada valor de referencia (el diseno de referencia del optimizador)."""
    copias = {k[len(prefijo):]: replace(v, ident=k[len(prefijo):]) for k, v in entradas.items() if k.startswith(prefijo)}
    print(f"{time.strftime('%H:%M:%S')} [devlog] parametros.con_referencia prefijo={prefijo} copias={len(copias)}", file=sys.stderr)
    return {**entradas, **copias}


class Diseno:
    """Resuelve cada valor por nombre: entrada leida del CSV o derivado calculado una sola vez."""

    def __init__(self, entradas, derivados):
        self._valores = dict(entradas)
        self._derivados = {d.ident: d for d in derivados}

    @classmethod
    def desde_archivo(cls, ruta, fuente, derivados):
        entradas = {}
        for fila in leer_filas(ruta):
            respaldos = frozenset([fila["respaldo_csv"]] if fila["respaldo_csv"] else [])
            valor = Valor(fila["id"], float(fila["valor"]), fila["unidad"], fila["etiqueta"], _decimales(fila["valor"]), fila["descripcion"], respaldos)
            comprobar_respaldo(fuente, valor)
            entradas[valor.ident] = valor
        print(f"{time.strftime('%H:%M:%S')} [devlog] parametros.Diseno.desde_archivo entradas={len(entradas)} derivados={len(derivados)}", file=sys.stderr)
        return cls(entradas, derivados)

    def valor(self, ident):
        if ident in self._valores:
            return self._valores[ident]
        derivado = self._derivados[ident]
        usados = []

        def v(nombre):
            usado = self.valor(nombre)
            usados.append(usado)
            return usado.numero

        numero = derivado.calculo(v)
        respaldos = frozenset().union(*(u.respaldos for u in usados))
        resultado = Valor(ident, numero, derivado.unidad, ETIQUETA_DERIVADO, derivado.decimales, derivado.formula, respaldos)
        self._valores[ident] = resultado
        return resultado

    def numero(self, ident):
        return self.valor(ident).numero

    def todos(self):
        return [self.valor(i) for i in dict.fromkeys([*self._valores, *self._derivados])]
