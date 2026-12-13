"""Detalles del dron real: superficies de mando, sondas, motor, bodegas, paracaidas y antenas, derivados de sus parametros."""
import math
import sys
import time

from core.dimensionado import PORCENTAJE, W_POR_KW
from core.geometria import radio_fuselaje
from core.parametros import Derivado as D

LITROS_POR_M3 = 1000
MM_POR_M = 1000
GRAMOS_POR_KG = 1000
CM2_POR_M2 = 1e4
HZ_POR_MHZ = 1e6
KG_POR_ONZA = 0.028349523125
METROS_POR_PULGADA = 0.0254
METROS_POR_PIE = 0.3048
FRACCION_ONDA_MONOPOLO = 4
MUESTRAS_MARGEN = 50
EXPONENTE_SEMEJANZA = 1 / 3


def cuerda_en(v, fraccion):
    """Cuerda del ala trapecial a una fraccion de la semienvergadura."""
    return v("cuerda_raiz") + (v("cuerda_punta") - v("cuerda_raiz")) * fraccion


def superficie_mando(v, fraccion_cuerda, inicio, fin):
    """Area de las dos superficies de mando de cuerda proporcional entre dos estaciones de la semienvergadura."""
    semi = v("envergadura") / 2
    return 2 * fraccion_cuerda * semi * (fin - inicio) * (cuerda_en(v, inicio) + cuerda_en(v, fin)) / 2


def abscisa_con_radio(v, radio):
    """Primera abscisa del morro eliptico truncado con el radio pedido (inversa de radio_fuselaje)."""
    maximo, radio_max, morro = v("abscisa_diametro_maximo"), v("diametro_fuselaje") / 2, v("radio_morro_relativo")
    relativo = (radio / radio_max - morro) / (1 - morro)
    if relativo <= 0:
        print(f"{time.strftime('%H:%M:%S')} [devlog] detalles.abscisa_con_radio rama=morro radio={radio:.4f}", file=sys.stderr)
        return 0.0
    if relativo >= 1:
        print(f"{time.strftime('%H:%M:%S')} [devlog] detalles.abscisa_con_radio rama=no_cabe radio={radio:.4f}", file=sys.stderr)
        raise ValueError(f"el radio {radio} supera el radio maximo del fuselaje {radio_max}")
    return maximo * (1 - math.sqrt(1 - relativo ** 2))


def diametro_minimo(v, centro, longitud):
    """Menor diametro del fuselaje a lo largo de un tramo centrado en una abscisa."""
    inicio = centro - longitud / 2
    diametros = [2 * radio_fuselaje(v, inicio + longitud * i / MUESTRAS_MARGEN) for i in range(MUESTRAS_MARGEN + 1)]
    print(f"{time.strftime('%H:%M:%S')} [devlog] detalles.diametro_minimo centro={centro:.3f} longitud={longitud:.3f} minimo={min(diametros):.4f}", file=sys.stderr)
    return min(diametros)


def _monopolo(v, frecuencia_mhz):
    return v("velocidad_luz") / (FRACCION_ONDA_MONOPOLO * frecuencia_mhz * HZ_POR_MHZ)


def _escala(v, referencia_mm):
    return v(referencia_mm) / MM_POR_M * (v("masa_motor") / (v("motor_referencia_masa") / GRAMOS_POR_KG)) ** EXPONENTE_SEMEJANZA


def _litros_pack(v):
    return v("bateria_referencia_largo") * v("bateria_referencia_ancho") * v("bateria_referencia_alto") / MM_POR_M ** 3 * LITROS_POR_M3


def _mandos():
    return (
        D("inicio_flap", "", 3, "(d_f / 2) / (b / 2): el flap empieza en el costado del fuselaje",
          lambda v: radio_fuselaje(v, v("posicion_centro_aerodinamico_ala")) / (v("envergadura") / 2)),
        D("envergadura_flap", "m", 2, "(fin_flap - inicio_flap) b / 2, de cada flap", lambda v: (v("fin_flap") - v("inicio_flap")) * v("envergadura") / 2),
        D("superficie_flaps", "m2", 3, "2 c_f/c (b/2) (fin - inicio) (c(inicio) + c(fin)) / 2",
          lambda v: superficie_mando(v, v("fraccion_cuerda_flap"), v("inicio_flap"), v("fin_flap"))),
        D("envergadura_aleron", "m", 2, "(fin_aleron - inicio_aleron) b / 2, de cada aleron", lambda v: (v("fin_aleron") - v("inicio_aleron")) * v("envergadura") / 2),
        D("superficie_alerones", "m2", 3, "2 c_a/c (b/2) (fin - inicio) (c(inicio) + c(fin)) / 2",
          lambda v: superficie_mando(v, v("fraccion_cuerda_aleron"), v("inicio_aleron"), v("fin_aleron"))),
        D("fraccion_superficie_alerones", "%", 1, "100 superficie_alerones / superficie_alar",
          lambda v: PORCENTAJE * v("superficie_alerones") / v("superficie_alar")),
        D("radio_fuselaje_cola", "m", 3, "radio del fuselaje en el CA de la cola", lambda v: radio_fuselaje(v, v("posicion_centro_aerodinamico_ala") + v("brazo_cola"))),
        D("cuerda_timon_profundidad", "m", 3, "c_E/c_H * c_H", lambda v: v("fraccion_cuerda_timon_profundidad") * v("cuerda_cola_horizontal")),
        D("envergadura_timon_profundidad", "m", 2, "b_H - 2 r_cola: del costado del fuselaje a las puntas",
          lambda v: v("envergadura_cola_horizontal") - 2 * v("radio_fuselaje_cola")),
        D("superficie_timon_profundidad", "m2", 3, "cuerda_timon_profundidad * envergadura_timon_profundidad",
          lambda v: v("cuerda_timon_profundidad") * v("envergadura_timon_profundidad")),
        D("cuerda_timon_direccion", "m", 3, "c_R/c_V * c_V", lambda v: v("fraccion_cuerda_timon_direccion") * v("cuerda_cola_vertical")),
        D("altura_timon_direccion", "m", 2, "h_V - r_cola: del lomo del fuselaje a la punta", lambda v: v("altura_cola_vertical") - v("radio_fuselaje_cola")),
        D("superficie_timon_direccion", "m2", 3, "cuerda_timon_direccion * altura_timon_direccion",
          lambda v: v("cuerda_timon_direccion") * v("altura_timon_direccion")),
    )


def _sondas():
    return (
        D("longitud_botalon", "m", 3, "adelanto_sonda * cuerda_punta", lambda v: v("adelanto_sonda") * v("cuerda_punta")),
        D("abscisa_punta_sonda", "m", 2, "x_CA - (x_CA/c) c_t - longitud_botalon",
          lambda v: v("posicion_centro_aerodinamico_ala") - v("posicion_centro_aerodinamico") * v("cuerda_punta") - v("longitud_botalon")),
        D("angulo_inducido_sonda", "deg", 1, "cl_crucero / (4 pi (adelanto_sonda + x_CA/c)) en grados: vortice ligado 2D, cota alta",
          lambda v: math.degrees(v("cl_crucero") / (4 * math.pi * (v("adelanto_sonda") + v("posicion_centro_aerodinamico"))))),
        D("distancia_sonda_disco", "m", 2, "b/2 - D_h/2: separacion lateral de las sondas al borde del disco de la helice",
          lambda v: (v("envergadura") - v("diametro_helice")) / 2),
        D("radios_helice_sonda", "", 1, "(b/2) / (D_h/2)", lambda v: v("envergadura") / v("diametro_helice")),
    )


def _motor():
    return (
        D("potencia_pico_motor", "W", 0, "factor_potencia_pico * potencia_ascenso", lambda v: v("factor_potencia_pico") * v("potencia_ascenso")),
        D("potencia_especifica_motor", "kW/kg", 1, "motor_referencia_potencia / motor_referencia_masa",
          lambda v: v("motor_referencia_potencia") / v("motor_referencia_masa")),
        D("masa_motor", "kg", 2, "potencia_pico_motor / potencia_especifica_motor",
          lambda v: v("potencia_pico_motor") / (W_POR_KW * v("potencia_especifica_motor"))),
        D("diametro_motor", "m", 3, "d_ref (masa_motor / m_ref)^(1/3), semejanza geometrica", lambda v: _escala(v, "motor_referencia_diametro")),
        D("longitud_motor", "m", 3, "l_ref (masa_motor / m_ref)^(1/3)", lambda v: _escala(v, "motor_referencia_longitud")),
        D("abscisa_motor", "m", 3, "abscisa del morro con radio d_m/2 + holgura (inversa del morro eliptico)",
          lambda v: abscisa_con_radio(v, v("diametro_motor") / 2 + v("holgura_radial_motor"))),
        D("diametro_ojiva", "m", 3, "2 (r_m/R) R: cierra el morro truncado", lambda v: v("radio_morro_relativo") * v("diametro_fuselaje")),
        D("longitud_ojiva", "m", 3, "relacion_longitud_ojiva * diametro_ojiva", lambda v: v("relacion_longitud_ojiva") * v("diametro_ojiva")),
        D("area_entrada_refrigeracion", "cm2", 1, "relacion_entrada_refrigeracion pi d_m^2 / 4",
          lambda v: CM2_POR_M2 * v("relacion_entrada_refrigeracion") * math.pi * v("diametro_motor") ** 2 / 4),
        D("alto_entrada_refrigeracion", "m", 3, "raiz(area / relacion_aspecto_entrada)",
          lambda v: math.sqrt(v("area_entrada_refrigeracion") / CM2_POR_M2 / v("relacion_aspecto_entrada"))),
        D("ancho_entrada_refrigeracion", "m", 3, "relacion_aspecto_entrada * alto_entrada_refrigeracion",
          lambda v: v("relacion_aspecto_entrada") * v("alto_entrada_refrigeracion")),
    )


def _bodegas():
    return (
        D("densidad_masica_pack", "kg/L", 2, "masa / (largo ancho alto) del pack de referencia",
          lambda v: v("bateria_referencia_masa") / GRAMOS_POR_KG / _litros_pack(v)),
        D("densidad_volumetrica_referencia", "Wh/L", 0, "energia / (largo ancho alto) del pack de referencia",
          lambda v: v("bateria_referencia_energia") / _litros_pack(v)),
        D("densidad_volumetrica_pack", "Wh/L", 0, "energia_especifica * densidad_masica_pack", lambda v: v("energia_especifica") * v("densidad_masica_pack")),
        D("volumen_bateria", "L", 2, "energia_bateria / densidad_volumetrica_pack", lambda v: v("energia_bateria") / v("densidad_volumetrica_pack")),
        D("volumen_bodega_bateria", "L", 2, "volumen_bateria (1 + holgura_bodega_bateria)", lambda v: v("volumen_bateria") * (1 + v("holgura_bodega_bateria"))),
        D("lado_bodega", "m", 3, "fraccion_lado_bodega * diametro_fuselaje", lambda v: v("fraccion_lado_bodega") * v("diametro_fuselaje")),
        D("longitud_bodega_bateria", "m", 3, "volumen_bodega_bateria / lado_bodega^2",
          lambda v: v("volumen_bodega_bateria") / LITROS_POR_M3 / v("lado_bodega") ** 2),
        D("abscisa_bateria", "m", 2, "posicion_bateria * longitud_total", lambda v: v("posicion_bateria") * v("longitud_total")),
        D("margen_bodega_bateria", "m", 3, "menor diametro del tramo - lado raiz(2): la seccion cuadrada cabe si es positivo",
          lambda v: diametro_minimo(v, v("abscisa_bateria"), v("longitud_bodega_bateria")) - v("lado_bodega") * math.sqrt(2)),
        D("longitud_bodega_carga", "m", 3, "relacion_bodega_carga * longitud_total", lambda v: v("relacion_bodega_carga") * v("longitud_total")),
        D("volumen_bodega_carga", "L", 2, "lado_bodega^2 * longitud_bodega_carga", lambda v: v("lado_bodega") ** 2 * v("longitud_bodega_carga") * LITROS_POR_M3),
        D("densidad_carga_util", "kg/L", 2, "carga_util / volumen_bodega_carga", lambda v: v("carga_util") / v("volumen_bodega_carga")),
        D("abscisa_carga_util", "m", 2, "posicion_carga_util * longitud_total", lambda v: v("posicion_carga_util") * v("longitud_total")),
        D("margen_bodega_carga", "m", 3, "menor diametro del tramo - lado raiz(2)",
          lambda v: diametro_minimo(v, v("abscisa_carga_util"), v("longitud_bodega_carga")) - v("lado_bodega") * math.sqrt(2)),
        D("abscisa_avionica", "m", 2, "posicion_avionica * longitud_total", lambda v: v("posicion_avionica") * v("longitud_total")),
    )


def _paracaidas():
    return (
        D("velocidad_descenso_ms", "m/s", 2, "velocidad_descenso_paracaidas * 0,3048", lambda v: v("velocidad_descenso_paracaidas") * METROS_POR_PIE),
        D("superficie_paracaidas", "m2", 1, "2 m g / (rho0 C_D v^2)",
          lambda v: 2 * v("masa_despegue") * v("gravedad") / (v("densidad_nivel_mar") * v("coeficiente_resistencia_paracaidas") * v("velocidad_descenso_ms") ** 2)),
        D("diametro_paracaidas", "m", 2, "raiz(4 S_p / pi)", lambda v: math.sqrt(4 * v("superficie_paracaidas") / math.pi)),
        D("masa_superficial_paracaidas", "kg/m2", 3, "masa / (pi D^2 / 4) del paracaidas de referencia",
          lambda v: v("paracaidas_referencia_masa") * KG_POR_ONZA / (math.pi * (v("paracaidas_referencia_diametro") * METROS_POR_PULGADA) ** 2 / 4)),
        D("masa_dosel", "kg", 2, "masa_superficial_paracaidas * superficie_paracaidas", lambda v: v("masa_superficial_paracaidas") * v("superficie_paracaidas")),
        D("masa_paracaidas", "kg", 2, "factor_sistema_paracaidas * masa_dosel", lambda v: v("factor_sistema_paracaidas") * v("masa_dosel")),
        D("densidad_paracaidas", "kg/m3", 0, "densidad_empaquetado_paracaidas en kg/m3",
          lambda v: v("densidad_empaquetado_paracaidas") * KG_POR_ONZA / METROS_POR_PULGADA ** 3),
        D("volumen_paracaidas", "L", 2, "masa_dosel / densidad_paracaidas", lambda v: v("masa_dosel") / v("densidad_paracaidas") * LITROS_POR_M3),
        D("diametro_contenedor", "m", 3, "fraccion_diametro_contenedor * diametro_fuselaje", lambda v: v("fraccion_diametro_contenedor") * v("diametro_fuselaje")),
        D("longitud_contenedor", "m", 3, "volumen_paracaidas / (pi d_c^2 / 4)",
          lambda v: v("volumen_paracaidas") / LITROS_POR_M3 / (math.pi * v("diametro_contenedor") ** 2 / 4)),
        D("abscisa_paracaidas", "m", 2, "posicion_paracaidas * longitud_total", lambda v: v("posicion_paracaidas") * v("longitud_total")),
        D("margen_contenedor", "m", 3, "menor diametro del tramo - diametro_contenedor",
          lambda v: diametro_minimo(v, v("abscisa_paracaidas"), v("longitud_contenedor")) - v("diametro_contenedor")),
    )


def _antenas():
    return (
        D("frecuencia_enlace", "MHz", 1, "centro de la banda C del enlace", lambda v: (v("frecuencia_enlace_inferior") + v("frecuencia_enlace_superior")) / 2),
        D("longitud_antena_enlace", "m", 4, "c / (4 f): monopolo de cuarto de onda", lambda v: _monopolo(v, v("frecuencia_enlace"))),
        D("longitud_antena_adsb", "m", 4, "c / (4 f): monopolo de cuarto de onda", lambda v: _monopolo(v, v("frecuencia_adsb"))),
        D("abscisa_antena_gnss", "m", 2, "posicion_antena_gnss * longitud_total", lambda v: v("posicion_antena_gnss") * v("longitud_total")),
        D("abscisa_antena_enlace", "m", 2, "posicion_antena_enlace * longitud_total", lambda v: v("posicion_antena_enlace") * v("longitud_total")),
        D("abscisa_antena_adsb", "m", 2, "posicion_antena_adsb * longitud_total", lambda v: v("posicion_antena_adsb") * v("longitud_total")),
        D("longitud_carenado", "m", 3, "relacion_longitud_carenado * 2 r_w", lambda v: v("relacion_longitud_carenado") * 2 * v("radio_rueda")),
        D("ancho_carenado", "m", 3, "relacion_ancho_carenado * 2 r_w", lambda v: v("relacion_ancho_carenado") * 2 * v("radio_rueda")),
    )


DERIVADOS_DETALLES = (*_mandos(), *_sondas(), *_motor(), *_bodegas(), *_paracaidas(), *_antenas())
