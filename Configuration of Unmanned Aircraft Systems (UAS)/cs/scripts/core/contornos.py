"""Formas de las tres vistas de la aeronave en metros, desde los valores del diseno y las mismas leyes de forma que el modelo 3D."""
import math
import sys
import time
from dataclasses import dataclass

from core.geometria import radio_fuselaje

MUESTRAS_FUSELAJE = 120
DIVISIONES_PERFIL = 40
MUESTRAS_ELIPSE = 72
CUERPO, OSCURO, TREN, EJE, MARCA = "cuerpo", "oscuro", "tren", "eje", "marca"


@dataclass(frozen=True)
class Forma:
    estilo: str
    puntos: list
    cerrada: bool = True


def _elipse(cx, cy, rx, ry):
    return [(cx + rx * math.cos(2 * math.pi * i / MUESTRAS_ELIPSE), cy + ry * math.sin(2 * math.pi * i / MUESTRAS_ELIPSE)) for i in range(MUESTRAS_ELIPSE)]


def _rectangulo(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


class Contornos:
    """Planta en (y, -x) con el morro arriba, vista frontal en (y, z) y alzado lateral izquierdo en (x, z); x hacia la cola desde el morro."""

    def __init__(self, v, perfil):
        self.v = v
        self._perfil = perfil
        self.longitud = v("longitud_total")
        self.radio = v("diametro_fuselaje") / 2
        self.x_ca = v("posicion_centro_aerodinamico_ala")
        self.x_ca_cola = self.x_ca + v("brazo_cola")
        self.z_ala = v("altura_ala")
        self.r_helice = v("diametro_helice") / 2
        self.z_suelo = -(self.r_helice + v("holgura_suelo_helice"))
        self.z_rueda = self.z_suelo + v("radio_rueda")

    def cuerda(self, y):
        v = self.v
        return v("cuerda_raiz") + (v("cuerda_punta") - v("cuerda_raiz")) * abs(y) / (v("envergadura") / 2)

    def borde_ataque(self, y):
        return self.x_ca - self.v("posicion_centro_aerodinamico") * self.cuerda(y)

    def borde_ataque_cola(self, cuerda):
        return self.x_ca_cola - self.v("posicion_centro_aerodinamico") * cuerda

    def perfil_ala(self):
        v = self.v
        return self._perfil.contorno(v("curvatura_perfil_ala"), v("posicion_curvatura_perfil_ala"), v("espesor_perfil"), DIVISIONES_PERFIL)

    def _perfil_cola(self):
        return self._perfil.contorno(0, 0, self.v("espesor_perfil"), DIVISIONES_PERFIL)

    def _abscisas(self):
        return [self.longitud * i / MUESTRAS_FUSELAJE for i in range(MUESTRAS_FUSELAJE + 1)]

    def radio_en(self, x):
        return radio_fuselaje(self.v, x)

    def planta(self):
        v = self.v
        xs = self._abscisas()
        fuselaje = [(self.radio_en(x), -x) for x in xs] + [(-self.radio_en(x), -x) for x in reversed(xs)]
        semi, c_h, c_v = v("envergadura") / 2, v("cuerda_cola_horizontal"), v("cuerda_cola_vertical")
        ba_h, ba_v, t_v = self.borde_ataque_cola(c_h), self.borde_ataque_cola(c_v), v("espesor_perfil") * c_v
        ala = [(-semi, -self.borde_ataque(semi)), (0, -self.borde_ataque(0)), (semi, -self.borde_ataque(semi)),
               (semi, -self.borde_ataque(semi) - self.cuerda(semi)), (0, -self.borde_ataque(0) - self.cuerda(0)),
               (-semi, -self.borde_ataque(semi) - self.cuerda(semi))]
        formas = [Forma(EJE, [(0, 0), (0, -self.longitud)], False), Forma(CUERPO, fuselaje),
                  Forma(CUERPO, _rectangulo(-v("envergadura_cola_horizontal") / 2, -ba_h, v("envergadura_cola_horizontal") / 2, -ba_h - c_h)),
                  Forma(CUERPO, _rectangulo(-t_v / 2, -ba_v, t_v / 2, -ba_v - c_v)), Forma(CUERPO, ala),
                  Forma(MARCA, [(0, -self.x_ca)], False), Forma(MARCA, [(0, -self.x_ca_cola)], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos.planta formas={len(formas)} puntos_fuselaje={len(fuselaje)}", file=sys.stderr)
        return formas

    def _banda_ala(self):
        v = self.v
        perfil = self.perfil_ala()
        arriba, abajo = max(z for _, z in perfil), min(z for _, z in perfil)
        semi, c_r, c_t = v("envergadura") / 2, v("cuerda_raiz"), v("cuerda_punta")
        return [(-semi, self.z_ala + abajo * c_t), (0, self.z_ala + abajo * c_r), (semi, self.z_ala + abajo * c_t),
                (semi, self.z_ala + arriba * c_t), (0, self.z_ala + arriba * c_r), (-semi, self.z_ala + arriba * c_t)]

    def _tren_frontal(self):
        semivia, r_w = self.v("via_tren") / 2, self.v("radio_rueda")
        formas = [Forma(TREN, [(0, -self.radio), (0, self.z_rueda)], False)]
        for y in (-semivia, semivia):
            distancia = math.hypot(y, self.z_rueda)
            union = (self.radio * y / distancia, self.radio * self.z_rueda / distancia)
            formas += [Forma(TREN, [union, (y, self.z_rueda)], False), Forma(TREN, [(y, self.z_rueda - r_w), (y, self.z_rueda + r_w)], False)]
        formas.append(Forma(TREN, [(0, self.z_rueda - r_w), (0, self.z_rueda + r_w)], False))
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos._tren_frontal patas={len(formas)}", file=sys.stderr)
        return formas

    def frontal(self):
        v = self.v
        t_v, t_h, b_h = v("espesor_perfil") * v("cuerda_cola_vertical"), v("espesor_perfil") * v("cuerda_cola_horizontal"), v("envergadura_cola_horizontal")
        formas = [Forma(CUERPO, _rectangulo(-t_v / 2, 0, t_v / 2, v("altura_cola_vertical"))),
                  Forma(CUERPO, _rectangulo(-b_h / 2, -t_h / 2, b_h / 2, t_h / 2)), *self._tren_frontal(),
                  Forma(CUERPO, _elipse(0, 0, self.radio, self.radio)), Forma(CUERPO, self._banda_ala()),
                  Forma(OSCURO, _elipse(0, 0, v("semicuerda_pala_relativa") * self.r_helice, self.r_helice))]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos.frontal formas={len(formas)}", file=sys.stderr)
        return formas

    def lateral(self):
        v = self.v
        xs = self._abscisas()
        fuselaje = [(x, self.radio_en(x)) for x in xs] + [(x, -self.radio_en(x)) for x in reversed(xs)]
        c_r, c_h, c_v = v("cuerda_raiz"), v("cuerda_cola_horizontal"), v("cuerda_cola_vertical")
        ba_r, ba_h, ba_v = self.borde_ataque(0), self.borde_ataque_cola(c_h), self.borde_ataque_cola(c_v)
        formas = [Forma(CUERPO, _rectangulo(ba_v, 0, ba_v + c_v, v("altura_cola_vertical")))]
        for x in (v("abscisa_rueda_delantera"), v("abscisa_tren_principal")):
            formas += [Forma(TREN, [(x, -self.radio_en(x)), (x, self.z_rueda)], False), Forma(OSCURO, _elipse(x, self.z_rueda, v("radio_rueda"), v("radio_rueda")))]
        formas += [Forma(CUERPO, fuselaje), Forma(CUERPO, [(ba_r + c_r * px, self.z_ala + c_r * pz) for px, pz in self.perfil_ala()]),
                   Forma(CUERPO, [(ba_h + c_h * px, c_h * pz) for px, pz in self._perfil_cola()]),
                   Forma(EJE, [(0, 0), (self.longitud, 0)], False), Forma(EJE, [(ba_r, self.z_ala), (ba_r + c_r, self.z_ala)], False),
                   Forma(TREN, [(0, -self.r_helice), (0, self.r_helice)], False)]
        print(f"{time.strftime('%H:%M:%S')} [devlog] contornos.Contornos.lateral formas={len(formas)} puntos_fuselaje={len(fuselaje)}", file=sys.stderr)
        return formas
