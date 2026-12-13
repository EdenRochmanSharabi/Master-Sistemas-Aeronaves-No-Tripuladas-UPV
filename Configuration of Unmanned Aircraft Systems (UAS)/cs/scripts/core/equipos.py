"""Detalles de la bibiga en las tres vistas: mandos con charnela, mastil y sondas, ojiva, compuertas, interior, antenas, luces y carenados."""
import math
import sys
import time

from core.contornos import CUERPO, LADOS, OCULTA, OSCURO, Forma, elipse, rectangulo
from core.detalles import MM_POR_M

MANDO, CHARNELA, SONDA, COMPUERTA, INTERIOR, ANTENA, CARENADO = "mando", "charnela", "sonda", "compuerta", "interior", "antena", "carenado"
LUZ_ROJA, LUZ_VERDE, LUZ_BLANCA, ANTICOLISION, CENTRO_MASAS = "luz_roja", "luz_verde", "luz_blanca", "anticolision", "centro_masas"
MUESTRAS_CURVA = 24


class Equipos:
    """Detalles en las coordenadas de cada vista de Contornos; en la frontal, vista desde delante, el ala izquierda queda a la derecha."""

    def __init__(self, contornos):
        self._k = contornos
        self.v = contornos.v

    def _salida(self, y):
        return self._k.borde_ataque(y) + self._k.cuerda(y)

    def _mando_ala(self, fraccion_cuerda, inicio, fin):
        formas = []
        for lado in LADOS:
            y1, y2 = lado * inicio * self._k.semi, lado * fin * self._k.semi
            charnela = [(y, -(self._salida(y) - fraccion_cuerda * self._k.cuerda(y))) for y in (y1, y2)]
            formas += [Forma(MANDO, charnela + [(y2, -self._salida(y2)), (y1, -self._salida(y1))]), Forma(CHARNELA, charnela, False)]
        return formas

    def _timones_cola_planta(self):
        k, v = self._k, self.v
        fraccion, y_fin = v("fraccion_cuerda_timon_cola"), k.y_botalon * (1 - v("fraccion_envergadura_timon_cola"))
        formas = []
        for lado in LADOS:
            ys = (lado * k.y_botalon, lado * y_fin)
            salida = [k.borde_ataque_cola(y) + k.cuerda_cola(y) for y in ys]
            charnela = [(y, -(s - fraccion * k.cuerda_cola(y))) for y, s in zip(ys, salida)]
            formas += [Forma(MANDO, charnela + [(ys[1], -salida[1]), (ys[0], -salida[0])]), Forma(CHARNELA, charnela, False)]
        return formas

    def _ojiva(self, x0, z0, signo):
        r, largo = self.v("diametro_ojiva") / 2, self.v("longitud_ojiva")
        return [(x0 + signo * largo * math.sin(math.pi * i / MUESTRAS_CURVA), z0 + r * math.cos(math.pi * i / MUESTRAS_CURVA)) for i in range(MUESTRAS_CURVA + 1)]

    def _mastil(self, dibujar):
        """Mastil, sonda de cinco orificios y capsula de T y HR en (x, lateral) de la vista con el morro en x = 0."""
        v = self.v
        x5, xt, d_m = v("abscisa_sonda_cinco_orificios"), v("abscisa_sonda_thr"), v("diametro_mastil")
        punta, d5 = x5 + v("longitud_sonda_cinco_orificios"), v("diametro_sonda_cinco_orificios")
        l_t, d_t = v("longitud_sonda_thr"), v("diametro_sonda_thr")
        return [Forma(CUERPO, [dibujar(x, z) for x, z in rectangulo(punta, -d_m / 2, 0, d_m / 2)]),
                Forma(SONDA, [dibujar(x5, 0), dibujar(punta, -d5 / 2), dibujar(punta, d5 / 2)]),
                Forma(SONDA, [dibujar(x, z) for x, z in rectangulo(xt - l_t / 2, -d_t / 2, xt + l_t / 2, d_t / 2)])]

    def _compuerta(self, centro, longitud, ancho, estilo):
        return Forma(estilo, rectangulo(-ancho / 2, -(centro - longitud / 2), ancho / 2, -(centro + longitud / 2)))

    def planta(self):
        v, k = self.v, self._k
        flap = v("fraccion_cuerda_flap")
        formas = [*self._mando_ala(flap, v("inicio_flap"), v("fin_flap_interior")), *self._mando_ala(flap, v("inicio_flap_exterior"), v("fin_flap")),
                  *self._mando_ala(v("fraccion_cuerda_aleron"), v("inicio_aleron"), v("fin_aleron")), *self._timones_cola_planta(),
                  *self._mastil(lambda x, z: (z, -x)), Forma(OSCURO, [(z, -x) for x, z in self._ojiva(v("abscisa_helice"), 0, 1)]),
                  self._compuerta(v("abscisa_bateria"), v("longitud_bodega_bateria"), v("lado_bodega"), OCULTA),
                  self._compuerta(v("abscisa_carga_util"), v("longitud_bodega_carga"), v("lado_bodega"), OCULTA),
                  self._compuerta(v("abscisa_avionica"), v("longitud_compuerta_avionica"), v("lado_bodega"), COMPUERTA),
                  self._compuerta(v("abscisa_paracaidas"), v("longitud_contenedor"), v("diametro_contenedor"), COMPUERTA),
                  Forma(ANTENA, [(0, -v("abscisa_antena_gnss"))], False), Forma(ANTENA, [(0, -v("abscisa_antena_enlace_superior"))], False)]
        mitad, semivia = v("longitud_carenado") / 2, v("via_tren") / 2
        formas += [Forma(OCULTA, rectangulo(y - v("ancho_carenado") / 2, -(x - mitad), y + v("ancho_carenado") / 2, -(x + mitad)))
                   for x, y in ((v("abscisa_rueda_delantera"), 0), (v("abscisa_tren_principal"), -semivia), (v("abscisa_tren_principal"), semivia))]
        x_nav = v("abscisa_luces_navegacion")
        formas += [Forma(LUZ_ROJA, [(-k.semi, -x_nav)], False), Forma(LUZ_VERDE, [(k.semi, -x_nav)], False),
                   Forma(LUZ_BLANCA, [(0, -v("abscisa_luz_cola"))], False), Forma(ANTICOLISION, [(0, -v("abscisa_luz_anticolision"))], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] equipos.Equipos.planta formas={len(formas)}", file=sys.stderr)
        return formas

    def frontal(self):
        v, k = self.v, self._k
        semivia, r_w, mitad = v("via_tren") / 2, v("radio_rueda"), v("ancho_carenado") / 2
        formas = [Forma(CARENADO, elipse(u, k.z_rueda, mitad, r_w)) for u in (-semivia, 0, semivia)]
        formas += [Forma(SONDA, elipse(0, 0, v("diametro_sonda_thr") / 2, v("diametro_sonda_thr") / 2)),
                   Forma(CUERPO, elipse(0, 0, v("diametro_mastil") / 2, v("diametro_mastil") / 2)),
                   Forma(OSCURO, rectangulo(-v("ancho_entrada_refrigeracion") / 2, k.z_helice - v("diametro_carenado_motor") / 2 - v("alto_entrada_refrigeracion"),
                                            v("ancho_entrada_refrigeracion") / 2, k.z_helice - v("diametro_carenado_motor") / 2))]
        z_nav = v("altura_luces_navegacion")
        formas += [Forma(LUZ_ROJA, [(k.semi, z_nav)], False), Forma(LUZ_VERDE, [(-k.semi, z_nav)], False),
                   Forma(ANTICOLISION, [(0, k.z_vertice)], False), *self._antenas_frontal()]
        print(f"{time.strftime('%H:%M:%S')} [devlog] equipos.Equipos.frontal formas={len(formas)}", file=sys.stderr)
        return formas

    def _antenas_frontal(self):
        v, k = self.v, self._k
        base_gnss, d_g = v("altura_antena_gnss"), v("antena_gnss_diametro") / MM_POR_M
        return [Forma(ANTENA, rectangulo(-d_g / 2, base_gnss, d_g / 2, base_gnss + v("antena_gnss_altura") / MM_POR_M)),
                Forma(ANTENA, [(0, -k.radio), (0, -k.radio - v("longitud_antena_adsb"))], False)]

    def _tapa(self, centro, longitud, signo):
        xs = [centro - longitud / 2 + longitud * i / MUESTRAS_CURVA for i in range(MUESTRAS_CURVA + 1)]
        return Forma(COMPUERTA, [(x, signo * self._k.radio_en(x)) for x in xs], False)

    def _monopolo(self, abscisa, longitud, signo):
        base = signo * self._k.radio_en(abscisa)
        return Forma(ANTENA, [(abscisa, base), (abscisa, base + signo * longitud)], False)

    def _antenas_lateral(self):
        v = self.v
        x_g, d_g, base = v("abscisa_antena_gnss"), v("antena_gnss_diametro") / MM_POR_M, v("altura_antena_gnss")
        return [Forma(ANTENA, rectangulo(x_g - d_g / 2, base, x_g + d_g / 2, base + v("antena_gnss_altura") / MM_POR_M)),
                self._monopolo(v("abscisa_antena_enlace_superior"), v("longitud_antena_enlace"), 1),
                self._monopolo(v("abscisa_antena_enlace_inferior"), v("longitud_antena_enlace"), -1),
                self._monopolo(v("abscisa_antena_adsb"), v("longitud_antena_adsb"), -1)]

    def _caja(self, centro, longitud, base, alto):
        return Forma(INTERIOR, rectangulo(centro - longitud / 2, base, centro + longitud / 2, base + alto))

    def _interior(self):
        v = self.v
        x_p, l_p, z_p, d_c = v("abscisa_paracaidas"), v("longitud_contenedor"), v("altura_contenedor"), v("diametro_contenedor")
        return [Forma(CUERPO, rectangulo(x_p - l_p / 2, self._k.radio_en(x_p + l_p / 2), x_p + l_p / 2, z_p + d_c / 2)),
                self._caja(v("abscisa_bateria"), v("longitud_bodega_bateria"), v("base_bodega_bateria"), v("lado_bodega")),
                self._caja(v("abscisa_carga_util"), v("longitud_bodega_carga"), v("base_bodega_carga"), v("alto_bodega_carga")),
                self._caja(v("abscisa_avionica"), v("longitud_compuerta_avionica"), v("base_avionica"), v("alto_avionica")),
                self._caja(x_p, l_p, z_p - d_c / 2, d_c), self._caja(v("abscisa_motor"), v("longitud_motor"), self._k.z_helice - v("diametro_motor") / 2,
                                                                   v("diametro_motor"))]

    def lateral(self):
        v, k = self.v, self._k
        x_p, l_p, z_tapa = v("abscisa_paracaidas"), v("longitud_contenedor"), v("altura_contenedor") + v("diametro_contenedor") / 2
        formas = [*self._interior(), *self._mastil(lambda x, z: (x, z)), Forma(OSCURO, self._ojiva(v("abscisa_helice"), k.z_helice, 1)),
                  Forma(COMPUERTA, [(x_p - l_p / 2, z_tapa), (x_p + l_p / 2, z_tapa)], False),
                  self._tapa(v("abscisa_avionica"), v("longitud_compuerta_avionica"), 1),
                  self._tapa(v("abscisa_bateria"), v("longitud_bodega_bateria"), -1), self._tapa(v("abscisa_carga_util"), v("longitud_bodega_carga"), -1),
                  *self._antenas_lateral(), *self._timon_lateral()]
        mitad, z_e = v("longitud_carenado") / 2, k.z_helice - v("diametro_carenado_motor") / 2
        formas += [Forma(OSCURO, rectangulo(v("abscisa_carenado_motor"), z_e - v("alto_entrada_refrigeracion"),
                                            v("abscisa_carenado_motor") + v("ancho_entrada_refrigeracion"), z_e))]
        formas += [Forma(CARENADO, elipse(x, k.z_rueda, mitad, v("radio_rueda"))) for x in (v("abscisa_rueda_delantera"), v("abscisa_tren_principal"))]
        formas += [Forma(LUZ_ROJA, [(v("abscisa_luces_navegacion"), v("altura_luces_navegacion"))], False),
                   Forma(LUZ_BLANCA, [(v("abscisa_luz_cola"), k.z_vertice)], False), Forma(ANTICOLISION, [(v("abscisa_luz_anticolision"), k.z_vertice)], False),
                   Forma(CENTRO_MASAS, [(v("centro_masas_con_carga_delante"), v("altura_centro_masas_con_carga"))], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] equipos.Equipos.lateral formas={len(formas)}", file=sys.stderr)
        return formas

    def _timon_lateral(self):
        """Charnela del timon del panel izquierdo vista de lado, de la raiz en el botalon al extremo del timon."""
        v, k = self.v, self._k
        fraccion, eta = v("fraccion_cuerda_timon_cola"), v("fraccion_envergadura_timon_cola")
        y_fin = k.y_botalon * (1 - eta)
        puntos = []
        for y, z in ((k.y_botalon, k.z_botalon), (y_fin, k.z_botalon + eta * v("altura_panel_cola"))):
            salida = k.borde_ataque_cola(y) + k.cuerda_cola(y)
            puntos.append(((salida - fraccion * k.cuerda_cola(y), z), (salida, z)))
        mando = [puntos[0][0], puntos[0][1], puntos[1][1], puntos[1][0]]
        return [Forma(MANDO, mando), Forma(CHARNELA, [puntos[0][0], puntos[1][0]], False)]
