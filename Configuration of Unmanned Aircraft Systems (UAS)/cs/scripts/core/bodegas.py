"""Bodegas de la gondola: cartucho de bateria y carga util con compuerta inferior y avionica con compuerta superior, y su cabida."""
import math
import sys
import time

from core.detalles import GRAMOS_POR_KG, LITROS_POR_M3, MM_POR_M
from core.geometria import contorno_gondola
from core.parametros import Derivado as D

MUESTRAS_TRAMO = 50


def radio_minimo(v, centro, longitud):
    """Menor radio de la gondola a lo largo de un tramo centrado en una abscisa."""
    radio, inicio = contorno_gondola(v), centro - longitud / 2
    minimo = min(radio(inicio + longitud * i / MUESTRAS_TRAMO) for i in range(MUESTRAS_TRAMO + 1))
    print(f"{time.strftime('%H:%M:%S')} [devlog] bodegas.radio_minimo centro={centro:.3f} longitud={longitud:.3f} minimo={minimo:.4f}", file=sys.stderr)
    return minimo


def base_inferior(radio, ancho, juego):
    """Cota de la base de una caja apoyada sobre la compuerta inferior: sus esquinas quedan a un juego de la piel."""
    return -math.sqrt(radio ** 2 - (ancho / 2) ** 2) + juego


def margen_caja(radio, ancho, base, alto):
    """Holgura radial de la esquina mas alejada del eje de una caja de seccion rectangular centrada en y."""
    return radio - math.hypot(ancho / 2, max(abs(base), abs(base + alto)))


def _litros_pack(v):
    return v("bateria_referencia_largo") * v("bateria_referencia_ancho") * v("bateria_referencia_alto") / MM_POR_M ** 3 * LITROS_POR_M3


def _radio(prefijo):
    return lambda v: radio_minimo(v, v(f"abscisa_{prefijo}"), v(f"longitud_bodega_{prefijo}"))


def _bateria():
    return (
        D("densidad_masica_pack", "kg/L", 2, "masa / (largo ancho alto) del pack de referencia", lambda v: v("bateria_referencia_masa") / GRAMOS_POR_KG / _litros_pack(v)),
        D("densidad_volumetrica_referencia", "Wh/L", 0, "energia / (largo ancho alto) del pack de referencia", lambda v: v("bateria_referencia_energia") / _litros_pack(v)),
        D("densidad_volumetrica_pack", "Wh/L", 0, "energia_especifica * densidad_masica_pack", lambda v: v("energia_especifica") * v("densidad_masica_pack")),
        D("volumen_bateria", "L", 2, "energia_bateria / densidad_volumetrica_pack", lambda v: v("energia_bateria") / v("densidad_volumetrica_pack")),
        D("volumen_bodega_bateria", "L", 2, "volumen_bateria (1 + holgura_bodega_bateria)", lambda v: v("volumen_bateria") * (1 + v("holgura_bodega_bateria"))),
        D("lado_bodega", "m", 3, "fraccion_lado_bodega * diametro_gondola", lambda v: v("fraccion_lado_bodega") * v("diametro_gondola")),
        D("longitud_bodega_bateria", "m", 3, "volumen_bodega_bateria / lado_bodega^2", lambda v: v("volumen_bodega_bateria") / LITROS_POR_M3 / v("lado_bodega") ** 2),
        D("abscisa_bateria", "m", 2, "x_CA + abscisa_cartucho: el cartucho centra el margen estatico", lambda v: v("posicion_centro_aerodinamico_ala") + v("abscisa_cartucho")),
        D("radio_minimo_bateria", "m", 3, "menor radio de la gondola en el tramo del cartucho", _radio("bateria")),
        D("base_bodega_bateria", "m", 3, "-raiz(r^2 - (l/2)^2) + juego: cartucho sobre la compuerta inferior",
          lambda v: base_inferior(v("radio_minimo_bateria"), v("lado_bodega"), v("juego_bodega"))),
        D("altura_bateria", "m", 3, "base_bodega_bateria + lado_bodega / 2", lambda v: v("base_bodega_bateria") + v("lado_bodega") / 2),
        D("margen_bodega_bateria", "m", 3, "radio minimo - distancia al eje de la esquina mas alejada: cabe si es positivo",
          lambda v: margen_caja(v("radio_minimo_bateria"), v("lado_bodega"), v("base_bodega_bateria"), v("lado_bodega"))),
    )


def _carga_y_avionica():
    return (
        D("longitud_bodega_carga", "m", 3, "fraccion_bodega_carga * longitud_gondola", lambda v: v("fraccion_bodega_carga") * v("longitud_gondola")),
        D("abscisa_carga_util", "m", 2, "posicion_carga_gondola * longitud_gondola", lambda v: v("posicion_carga_gondola") * v("longitud_gondola")),
        D("alto_bodega_carga", "m", 3, "fraccion_alto_bodega_carga * diametro_gondola", lambda v: v("fraccion_alto_bodega_carga") * v("diametro_gondola")),
        D("radio_minimo_carga", "m", 3, "menor radio de la gondola en el tramo de la carga util",
          lambda v: radio_minimo(v, v("abscisa_carga_util"), v("longitud_bodega_carga"))),
        D("base_bodega_carga", "m", 3, "-raiz(r^2 - (l/2)^2) + juego: carga util sobre la compuerta inferior",
          lambda v: base_inferior(v("radio_minimo_carga"), v("lado_bodega"), v("juego_bodega"))),
        D("altura_carga_util", "m", 3, "base_bodega_carga + alto_bodega_carga / 2", lambda v: v("base_bodega_carga") + v("alto_bodega_carga") / 2),
        D("margen_bodega_carga", "m", 3, "radio minimo - distancia al eje de la esquina mas alejada",
          lambda v: margen_caja(v("radio_minimo_carga"), v("lado_bodega"), v("base_bodega_carga"), v("alto_bodega_carga"))),
        D("volumen_bodega_carga", "L", 2, "lado_bodega * alto_bodega_carga * longitud_bodega_carga",
          lambda v: v("lado_bodega") * v("alto_bodega_carga") * v("longitud_bodega_carga") * LITROS_POR_M3),
        D("densidad_carga_util", "kg/L", 2, "carga_util / volumen_bodega_carga", lambda v: v("carga_util") / v("volumen_bodega_carga")),
        D("separacion_bodegas", "m", 3, "inicio de la bodega de carga - fin de la de bateria: no se solapan si es positiva",
          lambda v: v("abscisa_carga_util") - v("longitud_bodega_carga") / 2 - v("abscisa_bateria") - v("longitud_bodega_bateria") / 2),
        D("abscisa_avionica", "m", 2, "posicion_avionica_gondola * longitud_gondola", lambda v: v("posicion_avionica_gondola") * v("longitud_gondola")),
        D("radio_minimo_avionica", "m", 3, "menor radio de la gondola en el tramo de la avionica",
          lambda v: radio_minimo(v, v("abscisa_avionica"), v("longitud_compuerta_avionica"))),
        D("base_avionica", "m", 3, "base_bodega_carga + alto_bodega_carga: bandeja de avionica sobre la carga util",
          lambda v: v("base_bodega_carga") + v("alto_bodega_carga")),
        D("alto_avionica", "m", 3, "raiz(r^2 - (l/2)^2) - juego - base_avionica: hasta la compuerta superior",
          lambda v: -base_inferior(v("radio_minimo_avionica"), v("lado_bodega"), v("juego_bodega")) - v("base_avionica")),
        D("altura_avionica", "m", 3, "base_avionica + alto_avionica / 2", lambda v: v("base_avionica") + v("alto_avionica") / 2),
        D("volumen_avionica", "L", 2, "lado_bodega * alto_avionica * longitud_compuerta_avionica",
          lambda v: v("lado_bodega") * v("alto_avionica") * v("longitud_compuerta_avionica") * LITROS_POR_M3),
        D("fin_compuerta_avionica", "m", 3, "abscisa_avionica + longitud_compuerta_avionica / 2",
          lambda v: v("abscisa_avionica") + v("longitud_compuerta_avionica") / 2),
    )


DERIVADOS_BODEGAS = (*_bateria(), *_carga_y_avionica())
