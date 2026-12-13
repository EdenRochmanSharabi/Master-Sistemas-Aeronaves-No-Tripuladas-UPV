"""Lectura del CSV principal por (sistema, parametro) y claves BibTeX de sus fuentes."""
import csv
import hashlib
import re
import sys
import time
from pathlib import Path

PATRON_NUMERO = re.compile(r"-?\d+(?:\.\d+)?")
PATRON_URL = re.compile(r"https?://\S+")
LONGITUD_HASH = 8
PREFIJO_CLAVE = "r"
SEPARADOR_RESPALDO = "|"
GRAMOS_POR_KG = 1000


class DatoAusente(LookupError):
    """La tabla o la figura pide una celda que el CSV principal no tiene."""


def clave_bib(url):
    return PREFIJO_CLAVE + hashlib.sha1(url.encode("utf-8")).hexdigest()[:LONGITUD_HASH]


def numeros(texto):
    return [float(n) for n in PATRON_NUMERO.findall(texto)]


class FuentePrincipal:
    """Filas de sistemas_similares.csv indexadas por (sistema, parametro)."""

    def __init__(self, filas, retiradas=()):
        validas = [f for f in filas if not any(r in f["fuente"] for r in retiradas)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] fuentes.FuentePrincipal.__init__ filas={len(filas)} retiradas={len(filas) - len(validas)}", file=sys.stderr)
        self._filas = {(f["sistema"], f["parametro"]): f for f in validas}

    @classmethod
    def desde_archivo(cls, ruta: Path, retiradas=()):
        """Carga el CSV principal sin las filas cuya fuente contiene una marca de fuente retirada."""
        with ruta.open(encoding="utf-8", newline="") as archivo:
            filas = list(csv.DictReader(archivo))
        print(f"{time.strftime('%H:%M:%S')} [devlog] fuentes.FuentePrincipal.desde_archivo filas={len(filas)}", file=sys.stderr)
        return cls(filas, retiradas)

    def fila(self, sistema, parametro):
        fila = self._filas.get((sistema, parametro))
        if fila is None or not fila["valor"].strip():
            print(f"{time.strftime('%H:%M:%S')} [devlog] fuentes.FuentePrincipal.fila ausente sistema={sistema!r} parametro={parametro!r}", file=sys.stderr)
            raise DatoAusente(f"sin dato en el CSV principal: {sistema} | {parametro}")
        return fila

    def valor(self, sistema, parametro):
        return self.fila(sistema, parametro)["valor"]

    def numeros(self, sistema, parametro):
        return numeros(self.valor(sistema, parametro))

    def claves(self, sistema, parametro):
        return [clave_bib(u) for u in PATRON_URL.findall(self.fila(sistema, parametro)["fuente"])]
