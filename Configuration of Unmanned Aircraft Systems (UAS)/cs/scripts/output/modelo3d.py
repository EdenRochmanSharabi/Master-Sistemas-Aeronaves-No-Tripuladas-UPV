"""CSV de dimensiones del modelo 3D de Fusion: cada cota, posicion y masa por nombre, con unidad, etiqueta y fuente."""
import csv
import io
import sys
import time

from core.fuentes import SEPARADOR_RESPALDO
from core.parametros import ETIQUETA_DERIVADO

COLUMNAS = ("grupo", "nombre", "valor", "unidad", "etiqueta", "fuente")
CIFRAS = 7


class DimensionesFusion:
    """Filas del CSV en el orden de los grupos de la configuracion, con el convenio de ejes al principio."""

    def __init__(self, diseno, fuente, config):
        self._d, self._f, self._cfg = diseno, fuente, config

    def _origen(self, valor):
        if valor.etiqueta == ETIQUETA_DERIVADO or not valor.respaldos:
            return valor.explicacion
        urls = [self._f.fila(*r.split(SEPARADOR_RESPALDO))["fuente"] for r in sorted(valor.respaldos)]
        return f"{valor.explicacion} ({'; '.join(sorted(valor.respaldos))}: {' '.join(urls)})"

    def filas(self):
        filas = [dict(zip(COLUMNAS, fila)) for fila in self._cfg["convenio"]]
        for grupo, idents in self._cfg["grupos"].items():
            for ident in idents:
                valor = self._d.valor(ident)
                filas.append({"grupo": grupo, "nombre": ident, "valor": f"{valor.numero:.{CIFRAS}g}", "unidad": valor.unidad,
                              "etiqueta": valor.etiqueta, "fuente": self._origen(valor)})
        print(f"{time.strftime('%H:%M:%S')} [devlog] modelo3d.DimensionesFusion.filas grupos={len(self._cfg['grupos'])} filas={len(filas)}", file=sys.stderr)
        return filas

    def texto(self):
        salida = io.StringIO()
        escritor = csv.DictWriter(salida, fieldnames=COLUMNAS, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(self.filas())
        return salida.getvalue()
