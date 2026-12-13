"""Punto neutro (Raymer ec. 16.9), centrado con el cartucho de bateria como contrapeso y margen estatico en las cuatro esquinas de carga."""
import math

from core.dimensionado import PORCENTAJE
from core.parametros import Derivado as D


def abscisa_gondola(v, fraccion):
    """Abscisa desde el cuarto de cuerda del ala (positiva hacia atras) de una estacion de la gondola."""
    return (fraccion - v("posicion_ala_gondola")) * v("longitud_gondola")


def componentes(v):
    """(nombre, masa, abscisa) de todo salvo bateria y carga util; motor, controlador y helice juntos al final de la gondola."""
    cuerda = v("cuerda_media_aerodinamica")
    cuarto = v("posicion_centro_aerodinamico")
    trasera = abscisa_gondola(v, 1)
    return [
        ("ala", v("masa_ala_raymer"), (v("posicion_masa_ala") / PORCENTAJE - cuarto) * cuerda),
        ("colas", v("masa_colas_raymer"), v("brazo_cola")),
        ("botalones", v("masa_botalones_raymer"), v("brazo_cola") / 2),
        ("fuselaje", v("masa_gondola_raymer"), abscisa_gondola(v, v("posicion_masa_gondola") / PORCENTAJE)),
        ("tren", v("masa_tren_raymer"), (v("posicion_tren_cma") / PORCENTAJE - cuarto) * cuerda),
        ("planta", v("masa_motor") + v("masa_controlador_actual") + v("masa_helice_actual"), trasera),
        ("avionica", v("masa_avionica_actual"), abscisa_gondola(v, v("posicion_avionica_gondola"))),
        ("paracaidas", v("masa_paracaidas"), abscisa_gondola(v, v("posicion_paracaidas_gondola"))),
    ]


def _momentos(v, carga):
    """Masa y momento sin bateria con una carga util dada."""
    resto = [(m, x) for _, m, x in componentes(v)] + [(carga, abscisa_gondola(v, v("posicion_carga_gondola")))]
    return sum(m for m, _ in resto), sum(m * x for m, x in resto)


def _cartucho(v):
    """Abscisa del cartucho que centra la media de los margenes con y sin carga util en el centro de la banda admitida."""
    objetivo = v("punto_neutro") - (v("margen_estatico_minimo") + v("margen_estatico_maximo")) / (2 * PORCENTAJE) * v("cuerda_media_aerodinamica")
    bateria = v("masa_bateria")
    casos = [_momentos(v, carga) for carga in (0, v("carga_util"))]
    suma = sum(momento / (masa + bateria) for masa, momento in casos)
    return (2 * objetivo - suma) / sum(bateria / (masa + bateria) for masa, _ in casos)


def centros_esquinas(v):
    """Abscisa del centro de masas con carga util 0 y maxima y el cartucho en los dos extremos de su tolerancia."""
    bateria, centros = v("masa_bateria"), []
    for carga in (0, v("carga_util")):
        masa, momento = _momentos(v, carga)
        for desvio in (-v("tolerancia_bateria"), v("tolerancia_bateria")):
            centros.append((momento + bateria * (v("abscisa_cartucho") + desvio)) / (masa + bateria))
    return centros


def margenes_esquinas(v):
    """Margen estatico (%) en las cuatro esquinas de carga."""
    return [PORCENTAJE * (v("punto_neutro") - centro) / v("cuerda_media_aerodinamica") for centro in centros_esquinas(v)]


def _punto_neutro(v):
    """Ec. 16.9 con referencia en el centro aerodinamico del ala; sin el termino de helice, que detras del CG estabiliza."""
    cola = v("pendiente_cola_efectiva")
    gondola = math.degrees(v("coeficiente_momento_gondola")) * v("diametro_gondola") ** 2 * v("longitud_gondola") / v("superficie_alar")
    return (cola * v("brazo_cola") - gondola) / (v("pendiente_sustentacion") + cola)


DERIVADOS_ESTABILIDAD = (
    D("gradiente_flujo_descendente", "", 3, "2 CLalpha / (pi A)", lambda v: v("coeficiente_flujo_descendente") * v("pendiente_sustentacion") / (math.pi * v("alargamiento"))),
    D("pendiente_cola_efectiva", "1/rad", 3, "eta_h (S_HT/S) a_h (1 - d epsilon/d alpha)", lambda v: v("eficiencia_cola") * v("superficie_cola_horizontal")
      / v("superficie_alar") * v("pendiente_cola") * (1 - v("gradiente_flujo_descendente"))),
    D("punto_neutro", "m", 3, "abscisa del punto neutro detras del centro aerodinamico del ala (ec. 16.9)", _punto_neutro),
    D("abscisa_cartucho", "m", 3, "abscisa del cartucho que centra el margen en la banda admitida", _cartucho),
    D("margen_estatico_menor", "%", 1, "menor margen de las cuatro esquinas de carga (ec. 16.11)", lambda v: min(margenes_esquinas(v))),
    D("margen_estatico_mayor", "%", 1, "mayor margen de las cuatro esquinas de carga", lambda v: max(margenes_esquinas(v))),
    D("restriccion_margen_menor", "", 3, "(margen_menor - margen_minimo) / 100",
      lambda v: (v("margen_estatico_menor") - v("margen_estatico_minimo")) / PORCENTAJE),
    D("restriccion_margen_mayor", "", 3, "(margen_maximo - margen_mayor) / 100",
      lambda v: (v("margen_estatico_maximo") - v("margen_estatico_mayor")) / PORCENTAJE),
    D("restriccion_bodega_delantera", "", 3, "(abscisa_cartucho - inicio de la bodega) / longitud_gondola",
      lambda v: (v("abscisa_cartucho") - abscisa_gondola(v, v("inicio_bodega_bateria"))) / v("longitud_gondola")),
    D("restriccion_bodega_trasera", "", 3, "(fin de la bodega - abscisa_cartucho) / longitud_gondola",
      lambda v: (abscisa_gondola(v, v("fin_bodega_bateria")) - v("abscisa_cartucho")) / v("longitud_gondola")),
)
