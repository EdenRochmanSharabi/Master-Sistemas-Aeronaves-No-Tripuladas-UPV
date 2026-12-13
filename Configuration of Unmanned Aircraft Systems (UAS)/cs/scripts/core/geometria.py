"""Cotas de la bibiga: ala trapecial, gondola, botalones y cola en V invertida; perfil NACA y radio de la gondola de revolucion."""
import math
import sys
import time

from core.parametros import Derivado as D


def _cuerda_raiz(v):
    return 2 * v("superficie_alar") / (v("envergadura") * (1 + v("estrechamiento")))


def _cuerda_media_aerodinamica(v):
    lam = v("estrechamiento")
    return 2 / 3 * v("cuerda_raiz") * (1 + lam + lam ** 2) / (1 + lam)


def cuerda_en(v, fraccion):
    """Cuerda del ala trapecial a una fraccion de la semienvergadura."""
    return v("cuerda_raiz") + (v("cuerda_punta") - v("cuerda_raiz")) * fraccion


def _flecha_borde_ataque(v):
    tangente = math.tan(math.radians(v("flecha_ala"))) + v("posicion_centro_aerodinamico") * (v("cuerda_raiz") - v("cuerda_punta")) / (v("envergadura") / 2)
    return math.degrees(math.atan(tangente))


def _diedro_cola(v):
    """Raymer cap. 6, p. 160: arctan raiz(S_V / S_H)."""
    return math.degrees(math.atan(math.sqrt(v("superficie_cola_vertical") / v("superficie_cola_horizontal"))))


def _altura_botalones(v):
    """Eje de los botalones bajo el intrados del ala, en su estacion y con el diedro del ala."""
    semi = v("separacion_botalones") / 2
    espesor = v("espesor_perfil") * cuerda_en(v, semi / (v("envergadura") / 2))
    return v("altura_ala") + semi * math.tan(math.radians(v("diedro_ala"))) - espesor / 2 - v("diametro_botalon_cola") / 2


def _centroide_panel(v):
    """Distancia del centroide del panel de cola a su raiz, medida sobre el panel (trapecio)."""
    lam = v("estrechamiento_cola")
    return v("envergadura_panel_cola") / 3 * (1 + 2 * lam) / (1 + lam)


DERIVADOS_GEOMETRIA = (
    D("cuerda_raiz", "m", 3, "2 superficie_alar / (envergadura (1 + estrechamiento))", _cuerda_raiz),
    D("cuerda_punta", "m", 3, "estrechamiento * cuerda_raiz", lambda v: v("estrechamiento") * v("cuerda_raiz")),
    D("cuerda_media_aerodinamica", "m", 3, "2/3 cuerda_raiz (1 + l + l^2) / (1 + l) con l = estrechamiento", _cuerda_media_aerodinamica),
    D("longitud_referencia", "m", 2, "relacion_longitud_bibiga * envergadura: longitud de referencia del brazo de cola",
      lambda v: v("relacion_longitud_bibiga") * v("envergadura")),
    D("brazo_cola", "m", 2, "fraccion_brazo_cola * longitud_referencia", lambda v: v("fraccion_brazo_cola") * v("longitud_referencia")),
    D("superficie_cola_horizontal", "m2", 3, "C_H S c_MAC / l_H (Raymer ec. 6.28): cola horizontal equivalente",
      lambda v: v("coeficiente_volumen_horizontal") * v("superficie_alar") * v("cuerda_media_aerodinamica") / v("brazo_cola")),
    D("envergadura_cola_horizontal", "m", 2, "raiz(alargamiento_cola_horizontal * superficie_cola_horizontal)",
      lambda v: math.sqrt(v("alargamiento_cola_horizontal") * v("superficie_cola_horizontal"))),
    D("cuerda_cola_horizontal", "m", 3, "superficie_cola_horizontal / envergadura_cola_horizontal",
      lambda v: v("superficie_cola_horizontal") / v("envergadura_cola_horizontal")),
    D("superficie_cola_vertical", "m2", 3, "C_V S b / l_V (Raymer ec. 6.29): cola vertical equivalente",
      lambda v: v("coeficiente_volumen_vertical") * v("superficie_alar") * v("envergadura") / v("brazo_cola")),
    D("altura_cola_vertical", "m", 2, "raiz(alargamiento_cola_vertical * superficie_cola_vertical)",
      lambda v: math.sqrt(v("alargamiento_cola_vertical") * v("superficie_cola_vertical"))),
    D("cuerda_cola_vertical", "m", 3, "superficie_cola_vertical / altura_cola_vertical",
      lambda v: v("superficie_cola_vertical") / v("altura_cola_vertical")),
    D("pendiente_sustentacion_grado", "1/deg", 4, "pendiente_sustentacion * pi / 180", lambda v: math.radians(v("pendiente_sustentacion"))),
    D("estacion_cuerda_media", "m", 2, "envergadura / 2 * (cuerda_raiz - cuerda_media) / (cuerda_raiz - cuerda_punta)",
      lambda v: v("envergadura") / 2 * (v("cuerda_raiz") - v("cuerda_media")) / (v("cuerda_raiz") - v("cuerda_punta"))),
    D("espesor_raiz", "m", 3, "espesor_perfil * cuerda_raiz", lambda v: v("espesor_perfil") * v("cuerda_raiz")),
    D("flecha_borde_ataque", "deg", 1, "arctan(tan(flecha_ala) + (x_CA/c) (c_r - c_t) / (b/2))", _flecha_borde_ataque),
    D("diametro_fuselaje", "m", 3, "diametro_gondola: el fuselaje de la bibiga es su gondola", lambda v: v("diametro_gondola")),
    D("abscisa_diametro_maximo", "m", 2, "posicion_diametro_maximo_gondola * longitud_gondola",
      lambda v: v("posicion_diametro_maximo_gondola") * v("longitud_gondola")),
    D("posicion_centro_aerodinamico_ala", "m", 2, "posicion_ala_gondola * longitud_gondola: cuarto de cuerda del ala desde el morro",
      lambda v: v("posicion_ala_gondola") * v("longitud_gondola")),
    D("posicion_centro_aerodinamico_cola", "m", 2, "posicion_centro_aerodinamico_ala + brazo_cola",
      lambda v: v("posicion_centro_aerodinamico_ala") + v("brazo_cola")),
    D("altura_ala", "m", 3, "d_g/2 + espesor_raiz/2: linea de cuerdas del ala alta apoyada en el lomo de la gondola",
      lambda v: v("diametro_gondola") / 2 + v("espesor_raiz") / 2),
    D("superficie_cola_v", "m2", 3, "S_H + S_V: area real de la cola en V invertida (Raymer cap. 6, p. 160)",
      lambda v: v("superficie_cola_horizontal") + v("superficie_cola_vertical")),
    D("diedro_cola", "deg", 1, "arctan raiz(S_V / S_H) (Raymer cap. 6, p. 160); V invertida: los paneles bajan hacia los botalones", _diedro_cola),
    D("superficie_proyectada_horizontal", "m2", 3, "S_cola cos(diedro_cola): area proyectada en planta",
      lambda v: v("superficie_cola_v") * math.cos(math.radians(v("diedro_cola")))),
    D("superficie_proyectada_vertical", "m2", 3, "S_cola sen(diedro_cola): area proyectada en alzado",
      lambda v: v("superficie_cola_v") * math.sin(math.radians(v("diedro_cola")))),
    D("separacion_botalones", "m", 3, "envergadura_cola_horizontal: la cola proyectada tiene el alargamiento de la horizontal del modelo",
      lambda v: v("envergadura_cola_horizontal")),
    D("envergadura_panel_cola", "m", 3, "(separacion_botalones / 2) / cos(diedro_cola): de cada panel, de botalon a vertice",
      lambda v: v("separacion_botalones") / 2 / math.cos(math.radians(v("diedro_cola")))),
    D("cuerda_raiz_cola", "m", 3, "S_cola / (b_panel (1 + estrechamiento_cola)): en el botalon",
      lambda v: v("superficie_cola_v") / (v("envergadura_panel_cola") * (1 + v("estrechamiento_cola")))),
    D("cuerda_punta_cola", "m", 3, "estrechamiento_cola * cuerda_raiz_cola: en el vertice", lambda v: v("estrechamiento_cola") * v("cuerda_raiz_cola")),
    D("alargamiento_cola_v", "", 2, "(2 b_panel)^2 / S_cola medido sobre los paneles", lambda v: (2 * v("envergadura_panel_cola")) ** 2 / v("superficie_cola_v")),
    D("altura_panel_cola", "m", 3, "b_panel sen(diedro_cola): del eje del botalon al vertice",
      lambda v: v("envergadura_panel_cola") * math.sin(math.radians(v("diedro_cola")))),
    D("altura_botalones", "m", 3, "z_a + (s/2) tan(diedro_ala) - t(s/2)/2 - d_b/2: eje de los botalones", _altura_botalones),
    D("altura_vertice_cola", "m", 3, "altura_botalones + altura_panel_cola", lambda v: v("altura_botalones") + v("altura_panel_cola")),
    D("altura_centroide_cola", "m", 3, "altura_botalones + centroide del panel * sen(diedro_cola)",
      lambda v: v("altura_botalones") + _centroide_panel(v) * math.sin(math.radians(v("diedro_cola")))),
    D("borde_salida_cola", "m", 2, "x_CA cola + (1 - x_CA/c) cuerda_raiz_cola: punto mas atrasado de la aeronave",
      lambda v: v("posicion_centro_aerodinamico_cola") + (1 - v("posicion_centro_aerodinamico")) * v("cuerda_raiz_cola")),
    D("longitud_total", "m", 2, "longitud_mastil + borde_salida_cola: de la punta de la sonda al borde de salida de la cola",
      lambda v: v("longitud_mastil") + v("borde_salida_cola")),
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
    """Radio de un cuerpo de revolucion a x del morro: morro eliptico truncado hasta el maximo y cono de cola cosenoidal."""
    radio, maximo = v("diametro_fuselaje") / 2, v("abscisa_diametro_maximo")
    if x <= maximo:
        morro = v("radio_morro_relativo")
        return radio * (morro + (1 - morro) * math.sqrt(1 - ((maximo - x) / maximo) ** 2))
    cola = v("radio_cola_relativo")
    return radio * (cola + (1 - cola) * (1 + math.cos(math.pi * (x - maximo) / (v("longitud_total") - maximo))) / 2)


def contorno_gondola(v):
    """Radio de la gondola en funcion de x: el cuerpo de revolucion con las cotas de la gondola."""
    cotas = {"diametro_fuselaje": v("diametro_gondola"), "longitud_total": v("longitud_gondola"), "radio_morro_relativo": v("radio_morro_gondola"),
             "radio_cola_relativo": v("radio_cierre_gondola"), "abscisa_diametro_maximo": v("posicion_diametro_maximo_gondola") * v("longitud_gondola")}
    return lambda x: radio_fuselaje(cotas.__getitem__, x)
