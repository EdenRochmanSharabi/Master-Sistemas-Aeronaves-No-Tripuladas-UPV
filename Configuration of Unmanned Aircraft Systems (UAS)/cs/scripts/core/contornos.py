"""Formas de las tres vistas de la bibiga en metros, desde los valores del diseno: ala, gondola, botalones, cola en V, helice y tren."""
import math
import sys
import time
from dataclasses import dataclass

from core.geometria import contorno_gondola

MUESTRAS_GONDOLA = 120
DIVISIONES_PERFIL = 40
MUESTRAS_ELIPSE = 72
CUERPO, ALA, OSCURO, TREN, EJE, MARCA, SUELO, OCULTA = "cuerpo", "ala", "oscuro", "tren", "eje", "marca", "suelo", "oculta"
LADOS = (-1, 1)


@dataclass(frozen=True)
class Forma:
    estilo: str
    puntos: list
    cerrada: bool = True


def elipse(cx, cy, rx, ry):
    return [(cx + rx * math.cos(2 * math.pi * i / MUESTRAS_ELIPSE), cy + ry * math.sin(2 * math.pi * i / MUESTRAS_ELIPSE)) for i in range(MUESTRAS_ELIPSE)]


def rectangulo(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def banda(p, q, espesor):
    """Cuadrilatero de un segmento p-q con un espesor perpendicular (paneles vistos de frente)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    nx, ny = -dy / math.hypot(dx, dy) * espesor / 2, dx / math.hypot(dx, dy) * espesor / 2
    return [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]


class Contornos:
    """Planta en (y, -x) con el morro arriba, frontal en (-y, z) vista desde delante y alzado lateral izquierdo en (x, z).

    Ejes del avion: x hacia atras desde el morro de la gondola, y hacia la derecha, z hacia arriba desde el eje de la gondola.
    """

    def __init__(self, v, perfil):
        self.v = v
        self._perfil = perfil
        self.radio_en = contorno_gondola(v)
        self.longitud = v("longitud_gondola")
        self.radio = v("diametro_gondola") / 2
        self.x_ca = v("posicion_centro_aerodinamico_ala")
        self.x_ca_cola = v("posicion_centro_aerodinamico_cola")
        self.z_ala = v("altura_ala")
        self.z_botalon = v("altura_botalones")
        self.z_vertice = v("altura_vertice_cola")
        self.z_helice = v("altura_eje_helice")
        self.r_helice = v("diametro_helice") / 2
        self.z_suelo = v("cota_suelo")
        self.z_rueda = self.z_suelo + v("radio_rueda")
        self.semi = v("envergadura") / 2
        self.y_botalon = v("separacion_botalones") / 2

    def cuerda(self, y):
        v = self.v
        return v("cuerda_raiz") + (v("cuerda_punta") - v("cuerda_raiz")) * abs(y) / self.semi

    def borde_ataque(self, y):
        return self.x_ca - self.v("posicion_centro_aerodinamico") * self.cuerda(y)

    def cuerda_cola(self, y):
        """Cuerda del panel de cola a una distancia lateral y del plano de simetria (raiz en el botalon, punta en el vertice)."""
        v = self.v
        return v("cuerda_punta_cola") + (v("cuerda_raiz_cola") - v("cuerda_punta_cola")) * abs(y) / self.y_botalon

    def borde_ataque_cola(self, y):
        return self.x_ca_cola - self.v("posicion_centro_aerodinamico") * self.cuerda_cola(y)

    def z_ala_en(self, y):
        return self.z_ala + abs(y) * math.tan(math.radians(self.v("diedro_ala")))

    def perfil_ala(self):
        v = self.v
        return self._perfil.contorno(v("curvatura_perfil_ala"), v("posicion_curvatura_perfil_ala"), v("espesor_perfil"), DIVISIONES_PERFIL)

    def _abscisas(self):
        return [self.longitud * i / MUESTRAS_GONDOLA for i in range(MUESTRAS_GONDOLA + 1)]

    def _gondola_planta(self):
        xs = self._abscisas()
        return [(self.radio_en(x), -x) for x in xs] + [(-self.radio_en(x), -x) for x in reversed(xs)]

    def _ala_planta(self):
        s = self.semi
        return [(-s, -self.borde_ataque(s)), (0, -self.borde_ataque(0)), (s, -self.borde_ataque(s)),
                (s, -self.borde_ataque(s) - self.cuerda(s)), (0, -self.borde_ataque(0) - self.cuerda(0)), (-s, -self.borde_ataque(s) - self.cuerda(s))]

    def _cola_planta(self, lado):
        y = lado * self.y_botalon
        return [(y, -self.borde_ataque_cola(y)), (0, -self.borde_ataque_cola(0)), (0, -self.borde_ataque_cola(0) - self.cuerda_cola(0)),
                (y, -self.borde_ataque_cola(y) - self.cuerda_cola(y))]

    def _helice_planta(self):
        v, x = self.v, self.v("abscisa_helice")
        medio = v("semicuerda_pala_relativa") * self.r_helice
        return [Forma(CUERPO, rectangulo(-v("diametro_carenado_motor") / 2, -v("abscisa_carenado_motor"), v("diametro_carenado_motor") / 2, -x)),
                Forma(OSCURO, rectangulo(-self.r_helice, -(x - medio), self.r_helice, -(x + medio)))]

    def planta(self):
        v, d_b = self.v, self.v("diametro_botalon_cola")
        formas = [Forma(EJE, [(0, -v("abscisa_sonda_cinco_orificios")), (0, -v("borde_salida_cola"))], False)]
        formas += [Forma(CUERPO, rectangulo(lado * self.y_botalon - d_b / 2, -self.x_ca, lado * self.y_botalon + d_b / 2, -self.x_ca_cola)) for lado in LADOS]
        formas += [Forma(ALA, self._cola_planta(lado)) for lado in LADOS]
        formas += [Forma(CUERPO, self._gondola_planta()), Forma(ALA, self._ala_planta()), *self._helice_planta(),
                   Forma(MARCA, [(0, -self.x_ca)], False), Forma(MARCA, [(0, -self.x_ca_cola)], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos.planta formas={len(formas)}", file=sys.stderr)
        return formas

    def _ala_frontal(self):
        v, s = self.v, self.semi
        perfil = self.perfil_ala()
        arriba, abajo = max(z for _, z in perfil), min(z for _, z in perfil)
        c_r, c_t, z_t = v("cuerda_raiz"), v("cuerda_punta"), self.z_ala_en(s)
        return [(-s, z_t + abajo * c_t), (0, self.z_ala + abajo * c_r), (s, z_t + abajo * c_t),
                (s, z_t + arriba * c_t), (0, self.z_ala + arriba * c_r), (-s, z_t + arriba * c_t)]

    def _tren_frontal(self):
        semivia, r_w = self.v("via_tren") / 2, self.v("radio_rueda")
        formas = [Forma(TREN, [(0, -self.radio), (0, self.z_rueda)], False)]
        for u in (-semivia, semivia):
            formas += [Forma(TREN, [(0, -self.radio), (u, self.z_rueda)], False), Forma(TREN, [(u, self.z_rueda - r_w), (u, self.z_rueda + r_w)], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos._tren_frontal patas={len(formas)}", file=sys.stderr)
        return formas

    def frontal(self):
        v, d_b = self.v, self.v("diametro_botalon_cola")
        espesor = v("espesor_cola") * v("cuerda_raiz_cola")
        formas = [Forma(SUELO, [(-self.semi, self.z_suelo), (self.semi, self.z_suelo)], False),
                  Forma(OCULTA, elipse(0, self.z_helice, self.r_helice, self.r_helice))]
        formas += [Forma(ALA, banda((u * self.y_botalon, self.z_botalon), (0, self.z_vertice), espesor)) for u in LADOS]
        formas += [*self._tren_frontal(), Forma(CUERPO, elipse(0, 0, self.radio, self.radio)), Forma(ALA, self._ala_frontal())]
        formas += [Forma(CUERPO, elipse(u * self.y_botalon, self.z_botalon, d_b / 2, d_b / 2)) for u in LADOS]
        formas += [Forma(CUERPO, elipse(0, self.z_helice, v("diametro_carenado_motor") / 2, v("diametro_carenado_motor") / 2)),
                   Forma(OSCURO, elipse(0, self.z_helice, v("semicuerda_pala_relativa") * self.r_helice, self.r_helice))]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos.frontal formas={len(formas)}", file=sys.stderr)
        return formas

    def _cola_lateral(self):
        y = self.y_botalon
        raiz, punta = self.borde_ataque_cola(y), self.borde_ataque_cola(0)
        return [(raiz, self.z_botalon), (raiz + self.cuerda_cola(y), self.z_botalon), (punta + self.cuerda_cola(0), self.z_vertice), (punta, self.z_vertice)]

    def _motor_lateral(self):
        v, x_p = self.v, self.v("abscisa_helice")
        x_c, r_c = v("abscisa_carenado_motor"), v("diametro_carenado_motor") / 2
        pilon = [(x_c, self.radio_en(x_c)), (x_c, self.z_helice), (x_p, self.z_helice), (x_p, self.radio_en(x_p))]
        medio = v("semicuerda_pala_relativa") * self.r_helice
        return [Forma(CUERPO, pilon), Forma(CUERPO, rectangulo(x_c, self.z_helice - r_c, x_p, self.z_helice + r_c)),
                Forma(OSCURO, rectangulo(x_p - medio, self.z_helice - self.r_helice, x_p + medio, self.z_helice + self.r_helice))]

    def lateral(self):
        v, d_b = self.v, self.v("diametro_botalon_cola")
        xs = self._abscisas()
        gondola = [(x, self.radio_en(x)) for x in xs] + [(x, -self.radio_en(x)) for x in reversed(xs)]
        c_r, ba_r = v("cuerda_raiz"), self.borde_ataque(0)
        formas = [Forma(SUELO, [(v("abscisa_sonda_cinco_orificios"), self.z_suelo), (v("borde_salida_cola"), self.z_suelo)], False)]
        for x in (v("abscisa_rueda_delantera"), v("abscisa_tren_principal")):
            formas += [Forma(TREN, [(x, -self.radio_en(x)), (x, self.z_rueda)], False), Forma(OSCURO, elipse(x, self.z_rueda, v("radio_rueda"), v("radio_rueda")))]
        formas += [Forma(CUERPO, gondola), *self._motor_lateral(), Forma(ALA, [(ba_r + c_r * px, self.z_ala + c_r * pz) for px, pz in self.perfil_ala()]),
                   Forma(CUERPO, rectangulo(self.x_ca, self.z_botalon - d_b / 2, self.x_ca_cola, self.z_botalon + d_b / 2)), Forma(ALA, self._cola_lateral()),
                   Forma(EJE, [(v("abscisa_sonda_cinco_orificios"), 0), (v("borde_salida_cola"), 0)], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos.lateral formas={len(formas)} puntos_gondola={len(gondola)}", file=sys.stderr)
        return formas
