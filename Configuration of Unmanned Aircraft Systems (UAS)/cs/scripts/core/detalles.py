"""Detalles del dron real: mandos, mastil de sondas, motor trasero, paracaidas, antenas y luces, derivados de sus parametros."""
import math

from core.dimensionado import PORCENTAJE, W_POR_KW
from core.geometria import cuerda_en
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
EXPONENTE_SEMEJANZA = 1 / 3


def superficie_mando(v, fraccion_cuerda, inicio, fin):
    """Area de las dos superficies de mando de cuerda proporcional entre dos estaciones de la semienvergadura."""
    semi = v("envergadura") / 2
    return 2 * fraccion_cuerda * semi * (fin - inicio) * (cuerda_en(v, inicio) + cuerda_en(v, fin)) / 2


def _monopolo(v, frecuencia_mhz):
    return v("velocidad_luz") / (FRACCION_ONDA_MONOPOLO * frecuencia_mhz * HZ_POR_MHZ)


def _escala(v, referencia_mm):
    return v(referencia_mm) / MM_POR_M * (v("masa_motor") / (v("motor_referencia_masa") / GRAMOS_POR_KG)) ** EXPONENTE_SEMEJANZA


def _cuerda_cola_en(v, fraccion):
    return v("cuerda_raiz_cola") + (v("cuerda_punta_cola") - v("cuerda_raiz_cola")) * fraccion


def _en_gondola(nombre):
    return lambda v: v(nombre) * v("longitud_gondola")


def _flaps():
    return (
        D("inicio_flap", "", 3, "(d_g/2) / (b/2): el flap empieza en el costado de la gondola", lambda v: v("diametro_gondola") / v("envergadura")),
        D("estacion_botalon", "", 3, "(s/2) / (b/2): estacion de los botalones en fraccion de la semienvergadura",
          lambda v: v("separacion_botalones") / v("envergadura")),
        D("fin_flap_interior", "", 3, "estacion_botalon - d_b/b: el flap se corta a cada lado del botalon",
          lambda v: v("estacion_botalon") - v("diametro_botalon_cola") / v("envergadura")),
        D("inicio_flap_exterior", "", 3, "estacion_botalon + d_b/b", lambda v: v("estacion_botalon") + v("diametro_botalon_cola") / v("envergadura")),
        D("envergadura_flap_interior", "m", 2, "(fin_flap_interior - inicio_flap) b/2", lambda v: (v("fin_flap_interior") - v("inicio_flap")) * v("envergadura") / 2),
        D("envergadura_flap_exterior", "m", 2, "(fin_flap - inicio_flap_exterior) b/2", lambda v: (v("fin_flap") - v("inicio_flap_exterior")) * v("envergadura") / 2),
        D("envergadura_flap", "m", 2, "envergadura de los dos tramos de cada flap", lambda v: v("envergadura_flap_interior") + v("envergadura_flap_exterior")),
        D("superficie_flaps", "m2", 3, "2 c_f/c (b/2) suma de los tramos (c(inicio) + c(fin)) / 2",
          lambda v: superficie_mando(v, v("fraccion_cuerda_flap"), v("inicio_flap"), v("fin_flap_interior"))
          + superficie_mando(v, v("fraccion_cuerda_flap"), v("inicio_flap_exterior"), v("fin_flap"))),
    )


def _alerones_y_timones():
    return (
        D("envergadura_aleron", "m", 2, "(fin_aleron - inicio_aleron) b / 2, de cada aleron", lambda v: (v("fin_aleron") - v("inicio_aleron")) * v("envergadura") / 2),
        D("superficie_alerones", "m2", 3, "2 c_a/c (b/2) (fin - inicio) (c(inicio) + c(fin)) / 2",
          lambda v: superficie_mando(v, v("fraccion_cuerda_aleron"), v("inicio_aleron"), v("fin_aleron"))),
        D("fraccion_superficie_alerones", "%", 1, "100 superficie_alerones / superficie_alar", lambda v: PORCENTAJE * v("superficie_alerones") / v("superficie_alar")),
        D("envergadura_timon_cola", "m", 3, "fraccion_envergadura_timon_cola * b_panel, desde el botalon",
          lambda v: v("fraccion_envergadura_timon_cola") * v("envergadura_panel_cola")),
        D("cuerda_timon_cola_raiz", "m", 3, "c_m/c * cuerda_raiz_cola", lambda v: v("fraccion_cuerda_timon_cola") * v("cuerda_raiz_cola")),
        D("cuerda_timon_cola_punta", "m", 3, "c_m/c * cuerda del panel en el extremo del timon",
          lambda v: v("fraccion_cuerda_timon_cola") * _cuerda_cola_en(v, v("fraccion_envergadura_timon_cola"))),
        D("superficie_timones_cola", "m2", 3, "2 b_m (c_m raiz + c_m extremo) / 2: un timon de cola en V por panel",
          lambda v: v("envergadura_timon_cola") * (v("cuerda_timon_cola_raiz") + v("cuerda_timon_cola_punta"))),
        D("fraccion_superficie_timones_cola", "%", 1, "100 superficie_timones_cola / superficie_cola_v",
          lambda v: PORCENTAJE * v("superficie_timones_cola") / v("superficie_cola_v")),
    )


def _sondas():
    return (
        D("longitud_mastil", "m", 3, "adelanto_sonda_cinco_orificios * d_g: del morro a la punta de la sonda",
          lambda v: v("adelanto_sonda_cinco_orificios") * v("diametro_gondola")),
        D("abscisa_sonda_cinco_orificios", "m", 3, "-longitud_mastil: delante del morro", lambda v: -v("longitud_mastil")),
        D("abscisa_sonda_thr", "m", 3, "-adelanto_sonda_thr * d_g", lambda v: -v("adelanto_sonda_thr") * v("diametro_gondola")),
        D("distancia_sonda_thr", "m", 3, "-abscisa_sonda_thr: del sensor de T y HR al morro", lambda v: -v("abscisa_sonda_thr")),
        D("diametro_morro", "m", 3, "radio_morro_gondola * d_g: morro truncado donde se encastra el mastil",
          lambda v: v("radio_morro_gondola") * v("diametro_gondola")),
        D("angulo_inducido_sonda", "deg", 2, "cl c_MAC / (4 pi (x_CA - x_sonda)) en grados: vortice ligado 2D, cota alta",
          lambda v: math.degrees(v("cl_crucero") * v("cuerda_media_aerodinamica")
                                 / (4 * math.pi * (v("posicion_centro_aerodinamico_ala") - v("abscisa_sonda_cinco_orificios"))))),
        D("abscisa_helice", "m", 3, "longitud_gondola: plano de la helice en el cierre de la gondola", lambda v: v("longitud_gondola")),
        D("distancia_sonda_disco", "m", 2, "abscisa_helice - abscisa_sonda_cinco_orificios: la sonda va aguas arriba del disco",
          lambda v: v("abscisa_helice") - v("abscisa_sonda_cinco_orificios")),
        D("radios_helice_sonda", "", 1, "distancia_sonda_disco / (D_h/2)", lambda v: 2 * v("distancia_sonda_disco") / v("diametro_helice")),
        D("induccion_helice_sonda", "%", 2, "100 (1 - d / raiz(d^2 + R_h^2)): velocidad inducida por el disco actuador en su eje, en % de la del disco",
          lambda v: PORCENTAJE * (1 - v("distancia_sonda_disco") / math.hypot(v("distancia_sonda_disco"), v("diametro_helice") / 2))),
    )


def _motor():
    return (
        D("potencia_pico_motor", "W", 0, "factor_potencia_pico * potencia_ascenso a MTOM", lambda v: v("factor_potencia_pico") * v("potencia_ascenso")),
        D("factor_potencia_continua", "", 3, "velis_potencia_continua / velis_potencia_despegue",
          lambda v: v("velis_potencia_continua") / v("velis_potencia_despegue")),
        D("potencia_continua_motor", "W", 0, "potencia_pico_motor * factor_potencia_continua",
          lambda v: v("potencia_pico_motor") * v("factor_potencia_continua")),
        D("potencia_especifica_motor", "kW/kg", 1, "motor_referencia_potencia / motor_referencia_masa",
          lambda v: v("motor_referencia_potencia") / v("motor_referencia_masa")),
        D("masa_motor", "kg", 2, "potencia_pico_motor / potencia_especifica_motor", lambda v: v("potencia_pico_motor") / (W_POR_KW * v("potencia_especifica_motor"))),
        D("diametro_motor", "m", 3, "d_ref (masa_motor / m_ref)^(1/3), semejanza geometrica", lambda v: _escala(v, "motor_referencia_diametro")),
        D("longitud_motor", "m", 3, "l_ref (masa_motor / m_ref)^(1/3)", lambda v: _escala(v, "motor_referencia_longitud")),
        D("diametro_carenado_motor", "m", 3, "d_m + 2 holgura_radial_motor", lambda v: v("diametro_motor") + 2 * v("holgura_radial_motor")),
        D("abscisa_carenado_motor", "m", 3, "x_CA + (1 - x_CA/c) c_r: el carenado del motor nace en el borde de salida de la raiz",
          lambda v: v("posicion_centro_aerodinamico_ala") + (1 - v("posicion_centro_aerodinamico")) * v("cuerda_raiz")),
        D("longitud_carenado_motor", "m", 3, "abscisa_helice - abscisa_carenado_motor", lambda v: v("abscisa_helice") - v("abscisa_carenado_motor")),
        D("abscisa_motor", "m", 3, "abscisa_helice - longitud_motor / 2: centro del motor, junto a la helice",
          lambda v: v("abscisa_helice") - v("longitud_motor") / 2),
        D("diametro_ojiva", "m", 3, "diametro_carenado_motor: la ojiva cierra el carenado tras la helice", lambda v: v("diametro_carenado_motor")),
        D("longitud_ojiva", "m", 3, "relacion_longitud_ojiva * diametro_ojiva", lambda v: v("relacion_longitud_ojiva") * v("diametro_ojiva")),
        D("area_entrada_refrigeracion", "cm2", 1, "relacion_entrada_refrigeracion pi d_m^2 / 4",
          lambda v: CM2_POR_M2 * v("relacion_entrada_refrigeracion") * math.pi * v("diametro_motor") ** 2 / 4),
        D("alto_entrada_refrigeracion", "m", 3, "raiz(area / relacion_aspecto_entrada)",
          lambda v: math.sqrt(v("area_entrada_refrigeracion") / CM2_POR_M2 / v("relacion_aspecto_entrada"))),
        D("ancho_entrada_refrigeracion", "m", 3, "relacion_aspecto_entrada * alto_entrada_refrigeracion",
          lambda v: v("relacion_aspecto_entrada") * v("alto_entrada_refrigeracion")),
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
        D("diametro_contenedor", "m", 3, "fraccion_diametro_contenedor * diametro_gondola", lambda v: v("fraccion_diametro_contenedor") * v("diametro_gondola")),
        D("longitud_contenedor", "m", 3, "volumen_paracaidas / (pi d_c^2 / 4)",
          lambda v: v("volumen_paracaidas") / LITROS_POR_M3 / (math.pi * v("diametro_contenedor") ** 2 / 4)),
        D("abscisa_paracaidas", "m", 2, "posicion_paracaidas_gondola * longitud_gondola", _en_gondola("posicion_paracaidas_gondola")),
        D("altura_contenedor", "m", 3, "d_g/2 + d_c/2: el contenedor apoya en el lomo de la gondola, en el carenado dorsal tras el larguero",
          lambda v: (v("diametro_gondola") + v("diametro_contenedor")) / 2),
        D("fin_compuerta_paracaidas", "m", 3, "abscisa_paracaidas + longitud_contenedor / 2", lambda v: v("abscisa_paracaidas") + v("longitud_contenedor") / 2),
    )


def _antenas_y_luces():
    return (
        D("frecuencia_enlace", "MHz", 1, "centro de la banda C del enlace", lambda v: (v("frecuencia_enlace_inferior") + v("frecuencia_enlace_superior")) / 2),
        D("longitud_antena_enlace", "m", 4, "c / (4 f): monopolo de cuarto de onda", lambda v: _monopolo(v, v("frecuencia_enlace"))),
        D("longitud_antena_adsb", "m", 4, "c / (4 f): monopolo de cuarto de onda", lambda v: _monopolo(v, v("frecuencia_adsb"))),
        D("abscisa_antena_gnss", "m", 2, "posicion_antena_gnss_gondola * longitud_gondola", _en_gondola("posicion_antena_gnss_gondola")),
        D("altura_antena_gnss", "m", 3, "z_a + espesor_raiz / 2: base sobre el extrados de la seccion central",
          lambda v: v("altura_ala") + v("espesor_raiz") / 2),
        D("abscisa_antena_enlace_superior", "m", 2, "posicion_antena_enlace_superior * longitud_gondola", _en_gondola("posicion_antena_enlace_superior")),
        D("abscisa_antena_enlace_inferior", "m", 2, "posicion_antena_enlace_inferior * longitud_gondola", _en_gondola("posicion_antena_enlace_inferior")),
        D("abscisa_antena_adsb", "m", 2, "posicion_antena_adsb * longitud_gondola", _en_gondola("posicion_antena_adsb")),
        D("separacion_antenas_inferiores", "m", 3, "|x C2 inferior - x ADS-B|",
          lambda v: abs(v("abscisa_antena_enlace_inferior") - v("abscisa_antena_adsb"))),
        D("abscisa_luces_navegacion", "m", 2, "x_CA - (x_CA/c) c_t + f c_t: en la punta del ala",
          lambda v: v("posicion_centro_aerodinamico_ala") + (v("fraccion_cuerda_luces_navegacion") - v("posicion_centro_aerodinamico")) * v("cuerda_punta")),
        D("altura_luces_navegacion", "m", 3, "z_a + (b/2) tan(diedro_ala)", lambda v: v("altura_ala") + v("envergadura") / 2 * math.tan(math.radians(v("diedro_ala")))),
        D("abscisa_luz_cola", "m", 2, "x_CA cola + (1 - x_CA/c) c_t cola: borde de salida del vertice de la V",
          lambda v: v("posicion_centro_aerodinamico_cola") + (1 - v("posicion_centro_aerodinamico")) * v("cuerda_punta_cola")),
        D("abscisa_luz_anticolision", "m", 2, "x_CA cola + (f - x_CA/c) c_t cola: sobre el vertice de la V",
          lambda v: v("posicion_centro_aerodinamico_cola") + (v("fraccion_cuerda_luz_anticolision") - v("posicion_centro_aerodinamico")) * v("cuerda_punta_cola")),
        D("longitud_carenado", "m", 3, "relacion_longitud_carenado * 2 r_w", lambda v: v("relacion_longitud_carenado") * 2 * v("radio_rueda")),
        D("ancho_carenado", "m", 3, "relacion_ancho_carenado * 2 r_w", lambda v: v("relacion_ancho_carenado") * 2 * v("radio_rueda")),
    )


DERIVADOS_DETALLES = (*_flaps(), *_alerones_y_timones(), *_sondas(), *_motor(), *_paracaidas(), *_antenas_y_luces())
