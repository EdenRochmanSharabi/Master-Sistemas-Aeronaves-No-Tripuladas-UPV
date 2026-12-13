"""Disposicion de la bibiga: posicion de cada masa, centro de masas en las esquinas de carga, tren triciclo, helice y holguras."""
import math
import sys
import time

from core.detalles import METROS_POR_PULGADA
from core.dimensionado import PORCENTAJE, W_POR_KW
from core.estabilidad import abscisa_gondola, centros_esquinas, componentes, margenes_esquinas
from core.parametros import Derivado as D

ESQUINAS = ("sin_carga_delante", "sin_carga_detras", "con_carga_delante", "con_carga_detras")
ALTURAS = {"ala": "altura_ala", "colas": "altura_centroide_cola", "botalones": "altura_botalones", "fuselaje": "altura_gondola",
           "tren": "altura_tren", "planta": "altura_eje_helice", "avionica": "altura_avionica", "paracaidas": "altura_contenedor",
           "bateria": "altura_bateria", "carga_util": "altura_carga_util"}


def _abscisas(v):
    """Abscisa desde el morro de cada masa: componentes del modelo de estabilidad, cartucho y carga util."""
    x_ca = v("posicion_centro_aerodinamico_ala")
    abscisas = {n: x_ca + x for n, _, x in componentes(v)}
    return {**abscisas, "bateria": x_ca + v("abscisa_cartucho"), "carga_util": x_ca + abscisa_gondola(v, v("posicion_carga_gondola"))}


def _altura_centro(v, carga):
    """Altura del centro de masas con el cartucho en su sitio y la carga util dada."""
    filas = [(m, v(ALTURAS[n])) for n, m, _ in componentes(v)]
    filas += [(v("masa_bateria"), v("altura_bateria")), (carga, v("altura_carga_util"))]
    altura = sum(m * z for m, z in filas) / sum(m for m, _ in filas)
    print(f"{time.strftime('%H:%M:%S')} [devlog] disposicion._altura_centro carga={carga} masas={len(filas)} z={altura:.4f}", file=sys.stderr)
    return altura


def _esquina(i):
    return (D(f"centro_masas_{ESQUINAS[i]}", "m", 3, f"x_CA + centro de masas de la esquina {ESQUINAS[i]} (Raymer cap. 16, ec. 16.11)",
              lambda v: v("posicion_centro_aerodinamico_ala") + centros_esquinas(v)[i]),
            D(f"margen_estatico_{ESQUINAS[i]}", "%", 1, f"margen estatico de la esquina {ESQUINAS[i]}", lambda v: margenes_esquinas(v)[i]))


def _posiciones():
    derivados = [D(f"abscisa_masa_{n}", "m", 3, f"abscisa desde el morro del centro de masas de {n}", lambda v, n=n: _abscisas(v)[n]) for n in ALTURAS]
    derivados += [D(f"altura_masa_{n}", "m", 3, f"{ALTURAS[n]}: altura sobre el eje de la gondola", lambda v, n=n: v(ALTURAS[n])) for n in ALTURAS]
    return derivados


def _diametro_helice_maximo(v):
    """Mayor diametro con la holgura minima al suelo en la actitud de toque de cola, girando sobre el tren principal."""
    angulo = math.radians(v("angulo_toque_cola"))
    brazo = v("abscisa_helice") - v("abscisa_tren_principal")
    return 2 * (v("altura_eje_helice") - v("cota_suelo") - (v("holgura_minima_helice") + brazo * math.sin(angulo)) / math.cos(angulo))


def _holgura_inclinada(v):
    angulo = math.radians(v("angulo_toque_cola"))
    altura = v("altura_eje_helice") - v("cota_suelo") - v("diametro_helice") / 2
    return altura * math.cos(angulo) - (v("abscisa_helice") - v("abscisa_tren_principal")) * math.sin(angulo)


def _via(v):
    """Via con el angulo de vuelco lateral de diseno (Raymer fig. 11.5) y el centro de masas mas adelantado y alto."""
    altura = max(v("altura_centro_masas_sin_carga"), v("altura_centro_masas_con_carga")) - v("cota_suelo")
    brazo = v("centro_masas_delantero") - v("abscisa_rueda_delantera")
    seno = altura / (brazo * math.tan(math.radians(v("angulo_vuelco_lateral_diseno"))))
    return 2 * v("batalla") * math.tan(math.asin(seno))


def _vuelco_lateral(v):
    delta = math.atan(v("via_tren") / 2 / v("batalla"))
    altura = max(v("altura_centro_masas_sin_carga"), v("altura_centro_masas_con_carga")) - v("cota_suelo")
    return math.degrees(math.atan(altura / ((v("centro_masas_delantero") - v("abscisa_rueda_delantera")) * math.sin(delta))))


def _tren():
    return (
        D("radio_rueda", "m", 3, "diametro_rueda / 2", lambda v: v("diametro_rueda") / 2),
        D("altura_tren", "m", 3, "-(d_g/2 + longitud_pata/2): centro de masas del tren", lambda v: -(v("diametro_gondola") + v("longitud_pata")) / 2),
        D("cota_suelo", "m", 3, "-(d_g/2 + longitud_pata + r_w): suelo bajo el eje de la gondola",
          lambda v: -(v("diametro_gondola") / 2 + v("longitud_pata") + v("radio_rueda"))),
        D("abscisa_tren_principal", "m", 3, "x_cg trasero + (z_cg - z_suelo) tan(angulo_vuelco_atras_minimo) (Raymer cap. 11, p. 343)",
          lambda v: v("centro_masas_trasero") + (v("altura_centro_masas_sin_carga") - v("cota_suelo")) * math.tan(math.radians(v("angulo_vuelco_atras_minimo")))),
        D("abscisa_rueda_delantera", "m", 3, "posicion_rueda_delantera_gondola * longitud_gondola",
          lambda v: v("posicion_rueda_delantera_gondola") * v("longitud_gondola")),
        D("batalla", "m", 3, "abscisa_tren_principal - abscisa_rueda_delantera", lambda v: v("abscisa_tren_principal") - v("abscisa_rueda_delantera")),
        D("reparto_rueda_morro_delantero", "%", 1, "100 (x_tren - x_cg delantero) / batalla: peso en la rueda de morro",
          lambda v: PORCENTAJE * (v("abscisa_tren_principal") - v("centro_masas_delantero")) / v("batalla")),
        D("reparto_rueda_morro_trasero", "%", 1, "100 (x_tren - x_cg trasero) / batalla",
          lambda v: PORCENTAJE * (v("abscisa_tren_principal") - v("centro_masas_trasero")) / v("batalla")),
        D("angulo_vuelco_atras", "deg", 1, "arctan((x_tren - x_cg trasero) / (z_cg - z_suelo))",
          lambda v: math.degrees(math.atan((v("abscisa_tren_principal") - v("centro_masas_trasero")) / (v("altura_centro_masas_sin_carga") - v("cota_suelo"))))),
        D("angulo_toque_cola", "deg", 1, "arctan((z bajo botalon - z_suelo) / (x borde de salida de la cola - x_tren))",
          lambda v: math.degrees(math.atan((v("altura_botalones") - v("diametro_botalon_cola") / 2 - v("cota_suelo"))
                                           / (v("borde_salida_cola") - v("abscisa_tren_principal"))))),
        D("via_tren", "m", 3, "2 batalla tan(asin(h / (l_n tan(angulo_vuelco_lateral_diseno))))", _via),
        D("angulo_vuelco_lateral", "deg", 1, "arctan(h / (l_n sen(arctan(v/2 / batalla)))) (Raymer fig. 11.5)", _vuelco_lateral),
    )


def _helice():
    return (
        D("altura_eje_helice", "m", 3, "altura_ala: el eje de la helice en la linea de cuerdas, sobre el cierre de la gondola", lambda v: v("altura_ala")),
        D("diametro_helice_maximo", "m", 3, "2 (z_h - z_suelo - (holgura_minima + (x_h - x_tren) sen(toque)) / cos(toque))", _diametro_helice_maximo),
        D("diametro_helice", "m", 3, "diametro_helice_maximo redondeado por debajo a pulgadas enteras (helice comercial)",
          lambda v: math.floor(v("diametro_helice_maximo") / METROS_POR_PULGADA) * METROS_POR_PULGADA),
        D("diametro_helice_pulgadas", "in", 0, "diametro_helice / 0,0254", lambda v: v("diametro_helice") / METROS_POR_PULGADA),
        D("diametro_helice_raymer", "m", 3, "K_p (P_pico en kW)^(1/4) (Raymer ec. 10.23, dos palas)",
          lambda v: v("coeficiente_diametro_helice") * (v("potencia_pico_motor") / W_POR_KW) ** v("exponente_diametro_helice")),
        D("holgura_suelo_helice", "m", 3, "z_h - D_h/2 - z_suelo con el avion sobre sus tres ruedas",
          lambda v: v("altura_eje_helice") - v("diametro_helice") / 2 - v("cota_suelo")),
        D("holgura_helice_toque_cola", "m", 3, "holgura de la punta de pala con la cola apoyada en el suelo", _holgura_inclinada),
        D("holgura_helice_botalon", "m", 3, "(s - d_b)/2 - D_h/2: de la punta de pala a cada botalon",
          lambda v: (v("separacion_botalones") - v("diametro_botalon_cola") - v("diametro_helice")) / 2),
        D("altura_total", "m", 2, "altura_vertice_cola - cota_suelo: del suelo al vertice de la V", lambda v: v("altura_vertice_cola") - v("cota_suelo")),
    )


DERIVADOS_DISPOSICION = (
    D("altura_gondola", "m", 3, "eje de la gondola: origen de alturas", lambda v: 0.0),
    *_posiciones(),
    *(d for i in range(len(ESQUINAS)) for d in _esquina(i)),
    D("centro_masas_delantero", "m", 3, "menor abscisa de las cuatro esquinas", lambda v: min(v(f"centro_masas_{e}") for e in ESQUINAS)),
    D("centro_masas_trasero", "m", 3, "mayor abscisa de las cuatro esquinas", lambda v: max(v(f"centro_masas_{e}") for e in ESQUINAS)),
    D("altura_centro_masas_sin_carga", "m", 3, "suma(m z) / suma(m) sin carga util", lambda v: _altura_centro(v, 0)),
    D("altura_centro_masas_con_carga", "m", 3, "suma(m z) / suma(m) con la carga util maxima", lambda v: _altura_centro(v, v("carga_util"))),
    D("punto_neutro_morro", "m", 3, "x_CA + punto_neutro: punto neutro desde el morro", lambda v: v("posicion_centro_aerodinamico_ala") + v("punto_neutro")),
    *_tren(),
    *_helice(),
)
