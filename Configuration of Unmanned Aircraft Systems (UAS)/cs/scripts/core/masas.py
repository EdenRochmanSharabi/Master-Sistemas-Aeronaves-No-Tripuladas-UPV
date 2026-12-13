"""Presupuesto de masas por subsistema: reparte la masa en vacio y suma exactamente la masa maxima de despegue."""
import sys
import time

from core.dimensionado import PORCENTAJE
from core.parametros import Derivado as D

POR_FRACCION = ("ala", "fuselaje", "colas", "tren", "controlador", "helice", "avionica")
CALCULADAS = ("masa_motor", "masa_paracaidas")
RESTO = "masa_cableado"
FUERA_DEL_VACIO = ("masa_bateria", "carga_util")
SUBSISTEMAS = (*FUERA_DEL_VACIO, *(f"masa_{s}" for s in POR_FRACCION), *CALCULADAS, RESTO)


def _por_fraccion():
    return tuple(D(f"masa_{s}", "kg", 2, f"fraccion_masa_{s} * masa_vacio", lambda v, s=s: v(f"fraccion_masa_{s}") * v("masa_vacio"))
                 for s in POR_FRACCION)


def _resto(v):
    resto = v("masa_vacio") - sum(v(f"masa_{s}") for s in POR_FRACCION) - sum(v(m) for m in CALCULADAS)
    print(f"{time.strftime('%H:%M:%S')} [devlog] masas._resto subsistemas={len(POR_FRACCION) + len(CALCULADAS)} resto_kg={resto:.3f}", file=sys.stderr)
    return resto


def _porcentajes():
    return tuple(D(f"porcentaje_{m}", "%", 1, f"100 {m} / masa_despegue", lambda v, m=m: PORCENTAJE * v(m) / v("masa_despegue"))
                 for m in (*SUBSISTEMAS, "suma_masas"))


DERIVADOS_MASAS = (
    *_por_fraccion(),
    D(RESTO, "kg", 2, "masa_vacio menos los demas subsistemas del vacio: cableado, uniones y varios", _resto),
    D("suma_masas", "kg", 2, "suma de todos los subsistemas", lambda v: sum(v(m) for m in SUBSISTEMAS)),
    *_porcentajes(),
)
