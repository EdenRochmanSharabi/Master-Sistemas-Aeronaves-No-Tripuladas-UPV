"""Tabla de derivados (D) de la bibiga: identificador, unidad, decimales, formula legible y calculo; magnitudes de la mision."""
import math

from core.dimensionado import (METROS_POR_MILLA_NAUTICA, MINUTOS_POR_HORA, PORCENTAJE, SEGUNDOS_POR_HORA, W_POR_KW,
                               WH_POR_KWH, Ala, Atmosfera, Hepperle, Mision, Planta)
from core.bodegas import DERIVADOS_BODEGAS
from core.cargas import DERIVADOS_CARGAS
from core.detalles import DERIVADOS_DETALLES
from core.disposicion import DERIVADOS_DISPOSICION
from core.geometria import DERIVADOS_GEOMETRIA
from core.masas import DERIVADOS_MASAS
from core.parametros import Derivado as D

SEGMENTOS = tuple(Mision.POTENCIA_POR_SEGMENTO)
CASOS_SENSIBILIDAD = {"velis": "velis_producto", "diseno": "producto_efectivo", "penguin": "penguin_producto",
                      "penguinmtom": "penguin_producto_mtom"}


def _hepperle(v):
    return Hepperle(v("gravedad"))


def _mision(v, producto):
    return Mision(v, Planta(v, producto))


def _mision_diseno(v):
    return _mision(v, v("producto_efectivo"))


def _segmentos():
    derivados = []
    for s in SEGMENTOS:
        derivados += [
            D(f"duracion_{s}", "min", 1, f"duracion del segmento {s} (Mision.duraciones_min)", lambda v, s=s: _mision_diseno(v).duraciones_min()[s]),
            D(f"potencia_{s}", "W", 0, f"potencia de {Mision.POTENCIA_POR_SEGMENTO[s]} (Planta)", lambda v, s=s: _mision_diseno(v).potencias_w()[s]),
            D(f"energia_{s}", "Wh", 0, f"potencia_{s} * duracion_{s} / 60", lambda v, s=s: v(f"potencia_{s}") * v(f"duracion_{s}") / MINUTOS_POR_HORA),
            D(f"fraccion_{s}", "%", 1, f"100 * energia_{s} / energia_utilizable", lambda v, s=s: PORCENTAJE * v(f"energia_{s}") / v("energia_utilizable")),
        ]
    return derivados


def _sensibilidad():
    derivados = []
    for caso, producto in CASOS_SENSIBILIDAD.items():
        derivados += [
            D(f"sens_producto_{caso}", "", 1, producto, lambda v, p=producto: v(p)),
            D(f"sens_potencia_{caso}", "W", 0, f"m g V / {producto} + carga_fija", lambda v, p=producto: Planta(v, v(p)).crucero()),
            D(f"sens_autonomia_{caso}", "min", 0, f"60 * energia_utilizable / sens_potencia_{caso}", lambda v, c=caso: _hepperle(v).tiempo_min(v("energia_utilizable"), v(f"sens_potencia_{c}"))),
            D(f"sens_energia_{caso}", "Wh", 0, f"energia necesaria de la mision con {producto}", lambda v, p=producto: _mision(v, v(p)).energia_necesaria_wh()),
            D(f"sens_margen_{caso}", "%", 0, f"100 * (1 - sens_energia_{caso} / energia_utilizable)", lambda v, c=caso: PORCENTAJE * (1 - v(f"sens_energia_{c}") / v("energia_utilizable"))),
            D(f"sens_alcance_{caso}", "km", 0, f"Hepperle ec. 8 con {producto} * profundidad_descarga / 100",
              lambda v, p=producto: _hepperle(v).alcance_km(v("energia_especifica"), v(p), v("fraccion_bateria")) * v("profundidad_descarga") / PORCENTAJE),
        ]
    return derivados


def _validacion(sistema, masa, velocidad, energia):
    return [
        D(f"{sistema}_autonomia_modelo", "min", 0, f"Hepperle ec. 2 y 6: 60 * {energia} * producto_efectivo / ({masa} g {velocidad})",
          lambda v: _hepperle(v).tiempo_min(v(energia), _hepperle(v).potencia(v(masa), v(velocidad), v("producto_efectivo")))),
        D(f"{sistema}_error", "%", 0, f"100 * ({sistema}_autonomia_modelo - {sistema}_autonomia) / {sistema}_autonomia",
          lambda v: PORCENTAJE * (v(f"{sistema}_autonomia_modelo") - v(f"{sistema}_autonomia")) / v(f"{sistema}_autonomia")),
    ]


DERIVADOS = (
    D("peso", "N", 1, "masa_despegue * gravedad", lambda v: v("masa_despegue") * v("gravedad")),
    D("superficie_alar", "m2", 3, "masa_despegue / carga_alar", lambda v: Ala(v).superficie()),
    D("envergadura", "m", 2, "raiz(alargamiento * superficie_alar)", lambda v: Ala(v).envergadura()),
    D("cuerda_media", "m", 3, "superficie_alar / envergadura", lambda v: v("superficie_alar") / v("envergadura")),
    D("densidad_techo", "kg/m3", 4, "ISA: rho0 (1 - L h / T0)^(g / (R L) - 1) con h = techo", lambda v: Atmosfera(v).densidad(v("techo"))),
    D("perdida_limpia_mar", "m/s", 1, "raiz(2 m g / (rho0 S cl_max_limpio))", lambda v: Ala(v).velocidad_perdida(v("densidad_nivel_mar"), v("cl_max_limpio"))),
    D("perdida_flaps_mar", "m/s", 1, "raiz(2 m g / (rho0 S cl_max_flaps))", lambda v: Ala(v).velocidad_perdida(v("densidad_nivel_mar"), v("cl_max_flaps"))),
    D("perdida_limpia_techo", "m/s", 1, "raiz(2 m g / (rho_techo S cl_max_limpio))", lambda v: Ala(v).velocidad_perdida(v("densidad_techo"), v("cl_max_limpio"))),
    D("perdida_flaps_techo", "m/s", 1, "raiz(2 m g / (rho_techo S cl_max_flaps))", lambda v: Ala(v).velocidad_perdida(v("densidad_techo"), v("cl_max_flaps"))),
    D("carga_alar_maxima_limpia", "kg/m2", 1, "rho0 Vs_objetivo^2 cl_max_limpio / (2 g)",
      lambda v: Ala(v).carga_alar_maxima(v("densidad_nivel_mar"), v("velocidad_perdida_objetivo"), v("cl_max_limpio"))),
    D("cl_crucero", "", 2, "2 m g / (rho0 V^2 S)", lambda v: Ala(v).coeficiente_sustentacion(v("densidad_nivel_mar"), v("velocidad_crucero"))),
    D("relacion_crucero_perdida", "", 2, "velocidad_crucero / perdida_limpia_mar", lambda v: v("velocidad_crucero") / v("perdida_limpia_mar")),
    D("masa_bateria", "kg", 1, "fraccion_bateria * masa_despegue", lambda v: v("fraccion_bateria") * v("masa_despegue")),
    D("energia_bateria", "Wh", 0, "masa_bateria * energia_especifica", lambda v: v("masa_bateria") * v("energia_especifica")),
    D("energia_utilizable", "Wh", 0, "energia_bateria * profundidad_descarga / 100", lambda v: v("energia_bateria") * v("profundidad_descarga") / PORCENTAJE),
    D("producto_efectivo", "", 1, "finura * eficiencia_total", lambda v: v("finura") * v("eficiencia_total")),
    D("potencia_propulsiva_crucero", "W", 0, "Hepperle ec. 6: m g V / (finura * eficiencia_total)",
      lambda v: _hepperle(v).potencia(v("masa_despegue"), v("velocidad_crucero"), v("producto_efectivo"))),
    D("factor_carga_viraje", "", 2, "1 / cos(angulo_alabeo)", lambda v: 1 / math.cos(math.radians(v("angulo_alabeo")))),
    D("radio_viraje", "m", 0, "V^2 / (g tan(angulo_alabeo))", lambda v: v("velocidad_crucero") ** 2 / (v("gravedad") * math.tan(math.radians(v("angulo_alabeo"))))),
    D("numero_niveles", "", 0, "niveles de medida (bajo, medio y alto)", lambda v: len([v("nivel_bajo"), v("nivel_medio"), v("nivel_alto")])),
    D("numero_tramos", "", 0, "numero_niveles * 2 * idas_vueltas_nivel", lambda v: Mision(v, None).numero_tramos()),
    *_segmentos(),
    D("duracion_vuelo", "min", 1, "suma de las duraciones sin la reserva", lambda v: sum(v(f"duracion_{s}") for s in SEGMENTOS if s != Mision.RESERVA)),
    D("energia_vuelo", "Wh", 0, "suma de las energias sin la reserva", lambda v: _mision_diseno(v).energia_vuelo_wh()),
    D("potencia_vuelo", "W", 0, "60 * energia_vuelo / duracion_vuelo", lambda v: MINUTOS_POR_HORA * v("energia_vuelo") / v("duracion_vuelo")),
    D("fraccion_vuelo", "%", 1, "100 * energia_vuelo / energia_utilizable", lambda v: PORCENTAJE * v("energia_vuelo") / v("energia_utilizable")),
    D("duracion_necesaria", "min", 1, "duracion_vuelo + duracion_reserva", lambda v: v("duracion_vuelo") + v("duracion_reserva")),
    D("energia_necesaria", "Wh", 0, "energia_vuelo + energia_reserva", lambda v: _mision_diseno(v).energia_necesaria_wh()),
    D("potencia_necesaria", "W", 0, "60 * energia_necesaria / duracion_necesaria", lambda v: MINUTOS_POR_HORA * v("energia_necesaria") / v("duracion_necesaria")),
    D("fraccion_necesaria", "%", 1, "100 * energia_necesaria / energia_utilizable", lambda v: PORCENTAJE * v("energia_necesaria") / v("energia_utilizable")),
    D("margen_energia", "%", 1, "100 * (1 - energia_necesaria / energia_utilizable)", lambda v: PORCENTAJE * (1 - v("energia_necesaria") / v("energia_utilizable"))),
    D("autonomia_crucero", "min", 0, "60 * energia_utilizable / potencia_tramos (Hepperle ec. 2)", lambda v: _hepperle(v).tiempo_min(v("energia_utilizable"), v("potencia_tramos"))),
    D("alcance_breguet", "km", 0, "Hepperle ec. 8: E* eta (1/g) (L/D) (m_bat/m)", lambda v: _hepperle(v).alcance_km(v("energia_especifica"), v("producto_efectivo"), v("fraccion_bateria"))),
    D("alcance_utilizable", "km", 0, "alcance_breguet * profundidad_descarga / 100", lambda v: v("alcance_breguet") * v("profundidad_descarga") / PORCENTAJE),
    D("penguin_potencia_media", "W", 0, "60 * penguin_energia / penguin_autonomia", lambda v: MINUTOS_POR_HORA * v("penguin_energia") / v("penguin_autonomia")),
    D("penguin_masa_vuelo", "kg", 1, "penguin_masa_vacio + penguin_carga_autonomia", lambda v: v("penguin_masa_vacio") + v("penguin_carga_autonomia")),
    D("penguin_producto", "", 1, "penguin_masa_vuelo g penguin_velocidad / penguin_potencia_media",
      lambda v: v("penguin_masa_vuelo") * v("gravedad") * v("penguin_velocidad") / v("penguin_potencia_media")),
    D("penguin_producto_mtom", "", 1, "penguin_masa g penguin_velocidad / penguin_potencia_media",
      lambda v: v("penguin_masa") * v("gravedad") * v("penguin_velocidad") / v("penguin_potencia_media")),
    D("velis_velocidad_ms", "m/s", 1, "velis_velocidad * 1852 / 3600", lambda v: v("velis_velocidad") * METROS_POR_MILLA_NAUTICA / SEGUNDOS_POR_HORA),
    D("velis_energia", "Wh", 0, "velis_packs * velis_energia_pack * 1000", lambda v: v("velis_packs") * v("velis_energia_pack") * WH_POR_KWH),
    D("velis_producto", "", 1, "velis_masa g velis_velocidad_ms / (1000 velis_potencia_crucero)",
      lambda v: v("velis_masa") * v("gravedad") * v("velis_velocidad_ms") / (W_POR_KW * v("velis_potencia_crucero"))),
    D("velis_autonomia_potencia_publicada", "min", 0, "60 * velis_energia / (1000 velis_potencia_crucero)",
      lambda v: _hepperle(v).tiempo_min(v("velis_energia"), W_POR_KW * v("velis_potencia_crucero"))),
    *_validacion("penguin", "penguin_masa_vuelo", "penguin_velocidad", "penguin_energia"),
    *_validacion("velis", "velis_masa", "velis_velocidad_ms", "velis_energia"),
    *_sensibilidad(),
    *DERIVADOS_GEOMETRIA,
    *DERIVADOS_CARGAS,
    *DERIVADOS_DETALLES,
    *DERIVADOS_BODEGAS,
    *DERIVADOS_DISPOSICION,
    *DERIVADOS_MASAS,
)
MAGNITUDES_DE_VUELO = ("finura", "cl_crucero", "energia_vuelo", "energia_necesaria", "potencia_propulsiva_crucero",
                       *(f"{m}_{s}" for m in ("potencia", "energia") for s in SEGMENTOS),
                       *(f"sens_{m}_{c}" for m in ("potencia", "energia") for c in CASOS_SENSIBILIDAD))
