"""Presupuesto de masas de la bibiga por subsistema con el modelo del optimizador: suma exactamente la masa maxima de despegue."""
from core.dimensionado import PORCENTAJE
from core.parametros import Derivado as D

DE_RAYMER = {"ala": "ala", "fuselaje": "gondola", "botalones": "botalones", "colas": "colas", "tren": "tren"}
DE_REFERENCIA = ("controlador", "helice", "avionica")
SUBSISTEMAS = ("masa_bateria", "carga_util", *(f"masa_{s}" for s in DE_RAYMER), "masa_motor", *(f"masa_{s}" for s in DE_REFERENCIA),
               "masa_paracaidas", "holgura_masa")


DERIVADOS_MASAS = (
    *(D(f"masa_{s}", "kg", 2, f"masa_{g}_raymer: Raymer ec. 15.46 a 15.51 con compuesto y calibracion", lambda v, g=g: v(f"masa_{g}_raymer"))
      for s, g in DE_RAYMER.items()),
    *(D(f"masa_{s}", "kg", 2, f"masa_{s}_actual: fraccion del vacio del diseno de referencia", lambda v, s=s: v(f"masa_{s}_actual")) for s in DE_REFERENCIA),
    D("masa_vacio", "kg", 2, "masa_vacio_calculada: estructura y sistemas", lambda v: v("masa_vacio_calculada")),
    D("suma_masas", "kg", 2, "suma de todos los subsistemas y de la holgura de crecimiento", lambda v: sum(v(m) for m in SUBSISTEMAS)),
    *(D(f"porcentaje_{m}", "%", 1, f"100 {m} / masa_despegue", lambda v, m=m: PORCENTAJE * v(m) / v("masa_despegue")) for m in (*SUBSISTEMAS, "suma_masas")),
)
