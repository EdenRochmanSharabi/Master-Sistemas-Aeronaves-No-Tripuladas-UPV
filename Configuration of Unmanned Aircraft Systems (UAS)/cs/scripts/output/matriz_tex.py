"""Valores y tabla de la matriz de decision de la configuracion leida de su CSV, con el total ponderado calculado."""
import sys
import time

from core.matriz import totales
from core.parametros import ETIQUETA_DERIVADO, Valor

SEPARADOR_RESPALDOS = "||"
PREFIJO = "opt_matriz"


def _valor(ident, numero, etiqueta, decimales, explicacion, respaldos=frozenset()):
    return Valor(ident, float(numero), "", etiqueta, decimales, explicacion, respaldos)


class MatrizDecision:
    """Pesos y puntuaciones (filas del CSV) y totales (D) por nombre; el total y la suma de pesos tambien como macros."""

    def __init__(self, filas, cfg):
        self._filas, self._cfg = filas, cfg
        self._columnas = [cfg["columna_peso"], *cfg["candidatos"]]

    def macros(self):
        cfg = self._cfg
        resultado = {f"{PREFIJO}_total_{c.lower()}": _valor(f"{PREFIJO}_total_{c.lower()}", n, ETIQUETA_DERIVADO, cfg["decimales_total"],
                                                         "suma de peso por puntuacion entre la suma de los pesos (matriz_decision.csv)")
                     for c, n in totales(self._filas, cfg["candidatos"], cfg["columna_peso"]).items()}
        suma = sum(float(f[cfg["columna_peso"]]) for f in self._filas)
        resultado[f"{PREFIJO}_total_peso"] = _valor(f"{PREFIJO}_total_peso", suma, ETIQUETA_DERIVADO, 0, "suma de los pesos (matriz_decision.csv)")
        return resultado

    def valores(self):
        """Celdas de la tabla: peso y puntuacion de cada criterio con su respaldo, mas los totales."""
        celdas = {}
        for f in self._filas:
            respaldos = frozenset(r for r in f["respaldo_csv"].split(SEPARADOR_RESPALDOS) if r)
            for columna in self._columnas:
                ident = f"{PREFIJO}_{f['criterio'].lower()}_{columna.lower()}"
                celdas[ident] = _valor(ident, f[columna], f["etiqueta"], 0, f["fuente"], respaldos)
        print(f"{time.strftime('%H:%M:%S')} [devlog] matriz_tex.MatrizDecision.valores criterios={len(self._filas)} celdas={len(celdas)}", file=sys.stderr)
        return {**celdas, **self.macros()}

    def tabla(self):
        """Configuracion de tabla (como las de optimizacion) con una fila por criterio y la de totales."""
        filas = [{"id": f["criterio"].lower(), "titulo": f["titulo"],
                  "celdas": {c.lower(): f"{PREFIJO}_{f['criterio'].lower()}_{c.lower()}" for c in self._columnas}} for f in self._filas]
        total = {"id": "total", "titulo": self._cfg["titulo_total"], "separador": True,
                 "celdas": {c.lower(): f"{PREFIJO}_total_{c.lower()}" for c in self._columnas}}
        return {**self._cfg["tabla"], "filas": [*filas, total]}
