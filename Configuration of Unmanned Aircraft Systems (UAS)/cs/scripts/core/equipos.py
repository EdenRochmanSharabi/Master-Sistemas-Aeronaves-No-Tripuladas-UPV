"""Formas de los detalles del dron real en las tres vistas: mandos con su charnela, sondas, ojiva, compuertas, antenas, luces y carenados."""
import math
import sys
import time

from core.contornos import OSCURO, Forma, _elipse, _rectangulo
from core.detalles import MM_POR_M

MANDO, CHARNELA, SONDA, PUNTA_SONDA = "mando", "charnela", "sonda", "punta_sonda"
COMPUERTA, OCULTA, ANTENA, CARENADO = "compuerta", "oculta", "antena", "carenado"
LUZ_ROJA, LUZ_VERDE, LUZ_BLANCA, ANTICOLISION = "luz_roja", "luz_verde", "luz_blanca", "anticolision"
MUESTRAS_CURVA = 24
LADOS = (-1, 1)


class Equipos:
    """Detalles en las coordenadas de cada vista de Contornos; en la frontal, vista desde delante, el ala izquierda queda a la derecha."""

    def __init__(self, contornos):
        self._k = contornos
        self.v = contornos.v

    def _borde_salida(self, y):
        return self._k.borde_ataque(y) + self._k.cuerda(y)

    def _mando_ala(self, fraccion_cuerda, inicio, fin):
        semi, formas = self.v("envergadura") / 2, []
        for lado in LADOS:
            y1, y2 = lado * inicio * semi, lado * fin * semi
            charnela = [(y, -(self._borde_salida(y) - fraccion_cuerda * self._k.cuerda(y))) for y in (y1, y2)]
            formas += [Forma(MANDO, charnela + [(y2, -self._borde_salida(y2)), (y1, -self._borde_salida(y1))]), Forma(CHARNELA, charnela, False)]
        return formas

    def _timon_profundidad(self):
        v, k = self.v, self._k
        c_h = v("cuerda_cola_horizontal")
        salida = k.borde_ataque_cola(c_h) + c_h
        charnela, formas = salida - v("cuerda_timon_profundidad"), []
        for lado in LADOS:
            y1, y2 = lado * v("radio_fuselaje_cola"), lado * v("envergadura_cola_horizontal") / 2
            formas += [Forma(MANDO, _rectangulo(y1, -charnela, y2, -salida)), Forma(CHARNELA, [(y1, -charnela), (y2, -charnela)], False)]
        return formas

    def _punta_ala(self, fraccion):
        semi = self.v("envergadura") / 2
        return self._k.borde_ataque(semi) + fraccion * self._k.cuerda(semi)

    def _compuerta_planta(self, estilo, centro, longitud, ancho):
        return Forma(estilo, _rectangulo(-ancho / 2, -(centro - longitud / 2), ancho / 2, -(centro + longitud / 2)))

    def _ojiva(self):
        r, largo = self.v("diametro_ojiva") / 2, self.v("longitud_ojiva")
        return [(-largo * math.sin(math.pi * i / MUESTRAS_CURVA), r * math.cos(math.pi * i / MUESTRAS_CURVA)) for i in range(MUESTRAS_CURVA + 1)]

    def planta(self):
        v, semi = self.v, self.v("envergadura") / 2
        formas = [*self._mando_ala(v("fraccion_cuerda_flap"), v("inicio_flap"), v("fin_flap")),
                  *self._mando_ala(v("fraccion_cuerda_aleron"), v("inicio_aleron"), v("fin_aleron")), *self._timon_profundidad(),
                  Forma(OSCURO, [(z, -x) for x, z in self._ojiva()]),
                  self._compuerta_planta(OCULTA, v("abscisa_bateria"), v("longitud_bodega_bateria"), v("lado_bodega")),
                  self._compuerta_planta(COMPUERTA, v("abscisa_carga_util"), v("longitud_bodega_carga"), v("lado_bodega")),
                  self._compuerta_planta(COMPUERTA, v("abscisa_paracaidas"), v("longitud_contenedor"), v("diametro_contenedor")),
                  Forma(ANTENA, [(0, -v("abscisa_antena_gnss"))], False)]
        for lado in LADOS:
            borde = self._punta_ala(0)
            formas += [Forma(SONDA, [(lado * semi, -borde), (lado * semi, -v("abscisa_punta_sonda"))], False),
                       Forma(PUNTA_SONDA, [(lado * semi, -v("abscisa_punta_sonda"))], False)]
        formas += [Forma(LUZ_ROJA, [(-semi, -self._punta_ala(v("fraccion_cuerda_luces_navegacion")))], False),
                   Forma(LUZ_VERDE, [(semi, -self._punta_ala(v("fraccion_cuerda_luces_navegacion")))], False),
                   Forma(LUZ_BLANCA, [(0, -v("longitud_total"))], False), Forma(ANTICOLISION, [(0, -self._x_anticolision())], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] equipos.Equipos.planta formas={len(formas)}", file=sys.stderr)
        return formas

    def _x_anticolision(self):
        c_v = self.v("cuerda_cola_vertical")
        return self._k.borde_ataque_cola(c_v) + self.v("fraccion_cuerda_luz_anticolision") * c_v

    def _entrada(self):
        v = self.v
        x = v("abscisa_motor")
        radio = self._k.radio_en(x)
        return x, radio, v("alto_entrada_refrigeracion")

    def frontal(self):
        v, k, semi = self.v, self._k, self.v("envergadura") / 2
        _, radio, alto = self._entrada()
        ancho = v("ancho_entrada_refrigeracion")
        formas = [Forma(OSCURO, _rectangulo(-ancho / 2, -radio - alto, ancho / 2, -radio)),
                  Forma(OSCURO, _elipse(0, 0, v("diametro_ojiva") / 2, v("diametro_ojiva") / 2))]
        semivia, r_w, z_w, mitad = v("via_tren") / 2, v("radio_rueda"), k.z_rueda, v("ancho_carenado") / 2
        formas += [Forma(CARENADO, _elipse(y, z_w, mitad, r_w)) for y in (-semivia, 0, semivia)]
        formas += [Forma(PUNTA_SONDA, [(lado * semi, k.z_ala)], False) for lado in LADOS]
        formas += [Forma(LUZ_ROJA, [(semi, k.z_ala)], False), Forma(LUZ_VERDE, [(-semi, k.z_ala)], False),
                   Forma(ANTICOLISION, [(0, v("altura_cola_vertical"))], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] equipos.Equipos.frontal formas={len(formas)}", file=sys.stderr)
        return formas

    def _tramo(self, estilo, centro, longitud, signo):
        xs = [centro - longitud / 2 + longitud * i / MUESTRAS_CURVA for i in range(MUESTRAS_CURVA + 1)]
        return Forma(estilo, [(x, signo * self._k.radio_en(x)) for x in xs], False)

    def _monopolo(self, abscisa, longitud, signo):
        base = signo * self._k.radio_en(abscisa)
        return Forma(ANTENA, [(abscisa, base), (abscisa, base + signo * longitud)], False)

    def _antenas_lateral(self):
        v = self.v
        x_g, d_g = v("abscisa_antena_gnss"), v("antena_gnss_diametro") / MM_POR_M
        base = self._k.radio_en(x_g)
        return [Forma(ANTENA, _rectangulo(x_g - d_g / 2, base, x_g + d_g / 2, base + v("antena_gnss_altura") / MM_POR_M)),
                self._monopolo(v("abscisa_antena_enlace"), v("longitud_antena_enlace"), 1),
                self._monopolo(v("abscisa_antena_enlace"), v("longitud_antena_enlace"), -1),
                self._monopolo(v("abscisa_antena_adsb"), v("longitud_antena_adsb"), -1)]

    def lateral(self):
        v, k = self.v, self._k
        c_v = v("cuerda_cola_vertical")
        salida = k.borde_ataque_cola(c_v) + c_v
        charnela = salida - v("cuerda_timon_direccion")
        x_e, radio, alto = self._entrada()
        formas = [Forma(MANDO, _rectangulo(charnela, v("radio_fuselaje_cola"), salida, v("altura_cola_vertical"))),
                  Forma(CHARNELA, [(charnela, v("radio_fuselaje_cola")), (charnela, v("altura_cola_vertical"))], False),
                  Forma(OSCURO, self._ojiva()), Forma(OSCURO, _rectangulo(x_e, -radio - alto, x_e + v("longitud_motor"), -radio)),
                  self._tramo(COMPUERTA, v("abscisa_carga_util"), v("longitud_bodega_carga"), 1),
                  self._tramo(COMPUERTA, v("abscisa_paracaidas"), v("longitud_contenedor"), 1),
                  self._tramo(COMPUERTA, v("abscisa_bateria"), v("longitud_bodega_bateria"), -1), *self._antenas_lateral()]
        mitad = v("longitud_carenado") / 2
        formas += [Forma(CARENADO, _elipse(x, k.z_rueda, mitad, v("radio_rueda"))) for x in (v("abscisa_rueda_delantera"), v("abscisa_tren_principal"))]
        formas += [Forma(LUZ_BLANCA, [(v("longitud_total"), 0)], False), Forma(ANTICOLISION, [(self._x_anticolision(), v("altura_cola_vertical"))], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] equipos.Equipos.lateral formas={len(formas)}", file=sys.stderr)
        return formas
