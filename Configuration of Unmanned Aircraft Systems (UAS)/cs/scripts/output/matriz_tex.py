"""Valores y tablas de la matriz de decision de la configuracion leida de su CSV: totales, sensibilidad a los pesos y subdecisiones."""
import sys
import time

from core.dimensionado import PORCENTAJE
from core.matriz import sensibilidad, totales, umbral
from core.parametros import ETIQUETA_DERIVADO, Valor
from output.latex import numero_tex

SEPARADOR_RESPALDOS = "||"
PREFIJO = "opt_matriz"
SENSIBILIDAD = f"{PREFIJO}_sensibilidad"
SEPARADOR_EMPATE = " = "


def _valor(ident, numero, etiqueta, decimales, explicacion, respaldos=frozenset()):
    return Valor(ident, float(numero), "", etiqueta, decimales, explicacion, respaldos)


class MatrizDecision:
    """Pesos y puntuaciones (filas del CSV), totales (D), casos de sensibilidad con factores (nombre: numero) y subdecisiones."""

    def __init__(self, filas, cfg, factores, subdecisiones):
        self._filas, self._cfg, self._factores, self._sub = filas, cfg, factores, subdecisiones
        self._columnas = [cfg["columna_peso"], *cfg["candidatos"]]
        self._casos = sensibilidad(filas, cfg["candidatos"], cfg["columna_peso"], factores)
        self._umbral = umbral(filas, cfg["candidatos"], cfg["columna_peso"])

    def _derivado(self, ident, numero, decimales, explicacion):
        return {ident: _valor(ident, numero, ETIQUETA_DERIVADO, decimales, explicacion)}

    def _macros_sensibilidad(self):
        ganador, casos = self._umbral["ganador"], self._casos
        victorias = sum(c["ganadores"] == [ganador] for c in casos)
        empates = sum(len(c["ganadores"]) > 1 for c in casos)
        explicacion = "pesos por los factores de matriz_factor_peso de uno en uno, renormalizados (matriz_decision.csv)"
        print(f"{time.strftime('%H:%M:%S')} [devlog] matriz_tex.MatrizDecision._macros_sensibilidad casos={len(casos)} victorias={victorias} empates={empates}", file=sys.stderr)
        return {**self._derivado(f"{SENSIBILIDAD}_casos", len(casos), 0, f"casos: {explicacion}"),
                **self._derivado(f"{SENSIBILIDAD}_victorias", victorias, 0, f"casos que gana {ganador} solo: {explicacion}"),
                **self._derivado(f"{SENSIBILIDAD}_empates", empates, 0, f"casos con empate en cabeza: {explicacion}"),
                **self._derivado(f"{PREFIJO}_umbral_peso", self._umbral["peso"], self._cfg["decimales_peso"],
                                 f"peso de {self._umbral['criterio']} que empata {ganador} con {self._umbral['rival']}"),
                **self._derivado(f"{PREFIJO}_umbral_peso_actual", self._umbral["peso_actual"], 0,
                                 f"peso de {self._umbral['criterio']} en la matriz (matriz_decision.csv)"),
                **self._derivado(f"{PREFIJO}_umbral_cambio", PORCENTAJE * self._umbral["cambio"], self._cfg["decimales_cambio"],
                                 f"cambio relativo del peso de {self._umbral['criterio']} hasta el empate (%)")}

    def _macros_subdecisiones(self):
        return {f"{PREFIJO}_{f['decision']}_{f['opcion']}": _valor(f"{PREFIJO}_{f['decision']}_{f['opcion']}", f["total"], f["etiqueta"],
                                                                    self._cfg["decimales_total"], f"{f['titulo']} ({f['fuente']})")
                for f in self._sub}

    def macros(self):
        cfg = self._cfg
        resultado = {f"{PREFIJO}_total_{c.lower()}": _valor(f"{PREFIJO}_total_{c.lower()}", n, ETIQUETA_DERIVADO, cfg["decimales_total"],
                                                         "suma de peso por puntuacion entre la suma de los pesos (matriz_decision.csv)")
                     for c, n in totales(self._filas, cfg["candidatos"], cfg["columna_peso"]).items()}
        suma = sum(float(f[cfg["columna_peso"]]) for f in self._filas)
        resultado[f"{PREFIJO}_total_peso"] = _valor(f"{PREFIJO}_total_peso", suma, ETIQUETA_DERIVADO, 0, "suma de los pesos (matriz_decision.csv)")
        return {**resultado, **self._macros_sensibilidad(), **self._macros_subdecisiones()}

    def _respaldos(self):
        return frozenset(r for f in self._filas for r in f["respaldo_csv"].split(SEPARADOR_RESPALDOS) if r)

    def _celdas_sensibilidad(self):
        celdas, respaldos = {}, self._respaldos()
        for caso in self._casos:
            base = f"{SENSIBILIDAD}_{caso['criterio'].lower()}_{caso['factor']}"
            celdas[f"{base}_peso"] = _valor(f"{base}_peso", caso["peso"], ETIQUETA_DERIVADO, self._cfg["decimales_peso"], "peso por el factor", respaldos)
            for c, total in caso["totales"].items():
                celdas[f"{base}_{c.lower()}"] = _valor(f"{base}_{c.lower()}", total, ETIQUETA_DERIVADO, self._cfg["decimales_total"], "total renormalizado", respaldos)
        return celdas

    def valores(self):
        """Celdas de las tablas: peso y puntuacion de cada criterio con su respaldo, casos de sensibilidad y macros."""
        celdas = {}
        for f in self._filas:
            respaldos = frozenset(r for r in f["respaldo_csv"].split(SEPARADOR_RESPALDOS) if r)
            for columna in self._columnas:
                ident = f"{PREFIJO}_{f['criterio'].lower()}_{columna.lower()}"
                celdas[ident] = _valor(ident, f[columna], f["etiqueta"], 0, f["fuente"], respaldos)
        print(f"{time.strftime('%H:%M:%S')} [devlog] matriz_tex.MatrizDecision.valores criterios={len(self._filas)} celdas={len(celdas)}", file=sys.stderr)
        return {**celdas, **self._celdas_sensibilidad(), **self.macros()}

    def tabla(self):
        """Configuracion de tabla (como las de optimizacion) con una fila por criterio y la de totales."""
        filas = [{"id": f["criterio"].lower(), "titulo": f["titulo"],
                  "celdas": {c.lower(): f"{PREFIJO}_{f['criterio'].lower()}_{c.lower()}" for c in self._columnas}} for f in self._filas]
        total = {"id": "total", "titulo": self._cfg["titulo_total"], "separador": True,
                 "celdas": {c.lower(): f"{PREFIJO}_total_{c.lower()}" for c in self._columnas}}
        return {**self._cfg["tabla"], "filas": [*filas, total]}

    def tabla_sensibilidad(self):
        """Una fila por caso: peso cambiado, totales renormalizados y ganador (los empatados unidos por un igual)."""
        cfg = self._cfg["tabla_sensibilidad"]
        filas = []
        for i, caso in enumerate(self._casos):
            base = f"{SENSIBILIDAD}_{caso['criterio'].lower()}_{caso['factor']}"
            titulo = cfg["titulo_caso"].format(criterio=caso["criterio"], factor=numero_tex(self._factores[caso["factor"]], self._cfg["decimales_factor"]))
            celdas = {c.lower(): f"{base}_{c.lower()}" for c in self._cfg["candidatos"]}
            filas.append({"id": f"{caso['criterio'].lower()}_{caso['factor']}", "titulo": titulo, "separador": i > 0 and i % len(self._factores) == 0,
                          "celdas": {"peso": f"{base}_peso", **celdas, "ganador": {"literal": SEPARADOR_EMPATE.join(caso["ganadores"])}}})
        nota = cfg["nota"]
        for marca in ("criterio", "rival", "ganador"):
            nota = nota.replace(f"{{{marca}}}", self._umbral[marca])
        return {**cfg, "nota": nota, "filas": filas}
