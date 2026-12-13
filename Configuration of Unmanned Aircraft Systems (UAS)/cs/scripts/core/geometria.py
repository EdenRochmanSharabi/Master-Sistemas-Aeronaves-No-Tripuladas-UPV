"""Cotas del ala trapecial, del fuselaje, de la cola, de la helice y del tren; perfil NACA y radio del fuselaje del modelo 3D."""
import math
import sys
import time

from core.parametros import Derivado as D

PERFIL_DELGADO = 2 * math.pi


def _cuerda_raiz(v):
    return 2 * v("superficie_alar") / (v("envergadura") * (1 + v("estrechamiento")))


def _cuerda_media_aerodinamica(v):
    lam = v("estrechamiento")
    return 2 / 3 * v("cuerda_raiz") * (1 + lam + lam ** 2) / (1 + lam)


def _pendiente_ala_finita(v):
    a0 = v("pendiente_perfil")
    return a0 / (1 + a0 / (math.pi * v("alargamiento") * v("eficiencia_envergadura")))


DERIVADOS_GEOMETRIA = (
    D("cuerda_raiz", "m", 3, "2 superficie_alar / (envergadura (1 + estrechamiento))", _cuerda_raiz),
    D("cuerda_punta", "m", 3, "estrechamiento * cuerda_raiz", lambda v: v("estrechamiento") * v("cuerda_raiz")),
    D("cuerda_media_aerodinamica", "m", 3, "2/3 cuerda_raiz (1 + l + l^2) / (1 + l) con l = estrechamiento", _cuerda_media_aerodinamica),
    D("longitud_total", "m", 2, "relacion_longitud_envergadura * envergadura", lambda v: v("relacion_longitud_envergadura") * v("envergadura")),
    D("brazo_cola", "m", 2, "fraccion_brazo_cola * longitud_total", lambda v: v("fraccion_brazo_cola") * v("longitud_total")),
    D("superficie_cola_horizontal", "m2", 3, "C_H S c_MAC / l_H (Barua et al. ec. 2.4)",
      lambda v: v("coeficiente_volumen_horizontal") * v("superficie_alar") * v("cuerda_media_aerodinamica") / v("brazo_cola")),
    D("envergadura_cola_horizontal", "m", 2, "raiz(alargamiento_cola_horizontal * superficie_cola_horizontal)",
      lambda v: math.sqrt(v("alargamiento_cola_horizontal") * v("superficie_cola_horizontal"))),
    D("cuerda_cola_horizontal", "m", 3, "superficie_cola_horizontal / envergadura_cola_horizontal",
      lambda v: v("superficie_cola_horizontal") / v("envergadura_cola_horizontal")),
    D("superficie_cola_vertical", "m2", 3, "C_V S b / l_V (Barua et al. ec. 2.5)",
      lambda v: v("coeficiente_volumen_vertical") * v("superficie_alar") * v("envergadura") / v("brazo_cola")),
    D("altura_cola_vertical", "m", 2, "raiz(alargamiento_cola_vertical * superficie_cola_vertical)",
      lambda v: math.sqrt(v("alargamiento_cola_vertical") * v("superficie_cola_vertical"))),
    D("cuerda_cola_vertical", "m", 3, "superficie_cola_vertical / altura_cola_vertical",
      lambda v: v("superficie_cola_vertical") / v("altura_cola_vertical")),
    D("pendiente_perfil", "1/rad", 3, "a0 = 2 pi (teoria del perfil delgado)", lambda v: PERFIL_DELGADO),
    D("pendiente_sustentacion", "1/rad", 2, "a0 / (1 + a0 / (pi alargamiento eficiencia_envergadura))", _pendiente_ala_finita),
    D("pendiente_sustentacion_grado", "1/deg", 4, "pendiente_sustentacion * pi / 180", lambda v: math.radians(v("pendiente_sustentacion"))),
    D("estacion_cuerda_media", "m", 2, "envergadura / 2 * (cuerda_raiz - cuerda_media) / (cuerda_raiz - cuerda_punta)",
      lambda v: v("envergadura") / 2 * (v("cuerda_raiz") - v("cuerda_media")) / (v("cuerda_raiz") - v("cuerda_punta"))),
    D("espesor_raiz", "m", 3, "espesor_perfil * cuerda_raiz", lambda v: v("espesor_perfil") * v("cuerda_raiz")),
    D("posicion_centro_aerodinamico_ala", "m", 2, "longitud_total - brazo_cola - (1 - posicion_centro_aerodinamico) * cuerda_cola_vertical",
      lambda v: v("longitud_total") - v("brazo_cola") - (1 - v("posicion_centro_aerodinamico")) * v("cuerda_cola_vertical")),
    D("diametro_fuselaje", "m", 3, "relacion_diametro_longitud * longitud_total", lambda v: v("relacion_diametro_longitud") * v("longitud_total")),
    D("abscisa_diametro_maximo", "m", 2, "posicion_diametro_maximo * longitud_total", lambda v: v("posicion_diametro_maximo") * v("longitud_total")),
    D("altura_ala", "m", 3, "altura_ala_relativa * diametro_fuselaje / 2", lambda v: v("altura_ala_relativa") * v("diametro_fuselaje") / 2),
    D("diametro_helice", "m", 3, "relacion_helice_envergadura * envergadura", lambda v: v("relacion_helice_envergadura") * v("envergadura")),
    D("via_tren", "m", 3, "relacion_via_longitud * longitud_total", lambda v: v("relacion_via_longitud") * v("longitud_total")),
    D("radio_rueda", "m", 3, "relacion_rueda_longitud * longitud_total", lambda v: v("relacion_rueda_longitud") * v("longitud_total")),
    D("abscisa_rueda_delantera", "m", 2, "posicion_rueda_delantera * longitud_total", lambda v: v("posicion_rueda_delantera") * v("longitud_total")),
    D("abscisa_tren_principal", "m", 2, "posicion_centro_aerodinamico_ala + fraccion_tren_principal * cuerda_raiz",
      lambda v: v("posicion_centro_aerodinamico_ala") + v("fraccion_tren_principal") * v("cuerda_raiz")),
    D("altura_total", "m", 2, "altura_cola_vertical + diametro_helice / 2 + holgura_suelo_helice",
      lambda v: v("altura_cola_vertical") + v("diametro_helice") / 2 + v("holgura_suelo_helice")),
)


class PerfilNaca:
    """Contorno del NACA de 4 cifras con los coeficientes de su distribucion de espesor leidos por nombre."""

    def __init__(self, factor_espesor, coeficientes):
        self._factor = factor_espesor
        self._k = coeficientes

    def _semiespesor(self, espesor, x):
        k = self._k
        return self._factor * espesor * (k["raiz"] * math.sqrt(x) + k["x"] * x + k["x2"] * x ** 2 + k["x3"] * x ** 3 + k["x4"] * x ** 4)

    @staticmethod
    def _linea_media(curvatura, posicion, x):
        """Ordenada y pendiente de la linea media."""
        if curvatura == 0:
            return 0.0, 0.0
        if x < posicion:
            return curvatura / posicion ** 2 * (2 * posicion * x - x ** 2), 2 * curvatura / posicion ** 2 * (posicion - x)
        resto = (1 - posicion) ** 2
        return curvatura / resto * (1 - 2 * posicion + 2 * posicion * x - x ** 2), 2 * curvatura / resto * (posicion - x)

    def contorno(self, curvatura, posicion, espesor, divisiones):
        """Puntos en fraccion de cuerda: extrados del borde de salida al de ataque e intrados de vuelta."""
        extrados, intrados = [], []
        for i in range(divisiones + 1):
            x = (1 - math.cos(math.pi * i / divisiones)) / 2
            yt = self._semiespesor(espesor, x)
            yc, pendiente = self._linea_media(curvatura, posicion, x)
            angulo = math.atan(pendiente)
            extrados.append((x - yt * math.sin(angulo), yc + yt * math.cos(angulo)))
            intrados.append((x + yt * math.sin(angulo), yc - yt * math.cos(angulo)))
        print(f"{time.strftime('%H:%M:%S')} [devlog] geometria.PerfilNaca.contorno curvatura={curvatura} espesor={espesor} puntos={2 * divisiones + 1}", file=sys.stderr)
        return list(reversed(extrados)) + intrados[1:]


def radio_fuselaje(v, x):
    """Radio del fuselaje de revolucion a x del morro: morro eliptico truncado hasta el maximo y cono de cola cosenoidal."""
    radio, maximo = v("diametro_fuselaje") / 2, v("abscisa_diametro_maximo")
    if x <= maximo:
        morro = v("radio_morro_relativo")
        return radio * (morro + (1 - morro) * math.sqrt(1 - ((maximo - x) / maximo) ** 2))
    cola = v("radio_cola_relativo")
    return radio * (cola + (1 - cola) * (1 + math.cos(math.pi * (x - maximo) / (v("longitud_total") - maximo))) / 2)
