"""Factores de maniobra (CS-LUAS.337), de rafaga (CS 23.341(c) en SI) y puntos del diagrama V-n de cada caso de VC."""
import math
import sys
import time

from core.dimensionado import METROS_POR_MILLA_NAUTICA, SEGUNDOS_POR_HORA
from core.parametros import Derivado as D

KG_POR_LIBRA = 0.45359237
METROS_POR_PIE = 0.3048
MUESTRAS_PERDIDA = 40
CASOS_VC = ("operativa", "normativa")
SIGNOS = {"positivo": 1, "negativo": -1}
RAFAGAS = {"vc": "rafaga_vc", "vd": "rafaga_vd"}


class Rafaga:
    """n = 1 +- rho0 V a Kg Ude / (2 W/S), Kg = 0.88 mu / (5.3 + mu), mu = 2 (W/S) / (rho C a g)."""

    def __init__(self, v):
        self._v = v

    def relacion_masica(self):
        v = self._v
        return 2 * v("carga_alar_peso") / (v("densidad_techo") * v("cuerda_media") * v("pendiente_sustentacion") * v("gravedad"))

    def alivio(self):
        mu = self._v("relacion_masica")
        return self._v("alivio_numerador") * mu / (self._v("alivio_constante") + mu)

    def factor(self, velocidad, rafaga, signo):
        v = self._v
        incremento = v("densidad_nivel_mar") * velocidad * v("pendiente_sustentacion") * v("alivio_rafaga") * rafaga / (2 * v("carga_alar_peso"))
        print(f"{time.strftime('%H:%M:%S')} [devlog] cargas.Rafaga.factor v_ms={velocidad:.2f} ude={rafaga} signo={signo} dn={incremento:.3f}", file=sys.stderr)
        return 1 + signo * incremento


class Maniobra:
    """Factores de maniobra limite: positivo min(2.1 + 10900 / (m + 4536), 3.8) y negativo 0.4 veces el positivo."""

    def __init__(self, v):
        self._v = v

    def positivo(self):
        v = self._v
        return min(v("maniobra_base") + v("maniobra_coeficiente") / (v("masa_despegue") + v("maniobra_masa_referencia")), v("maniobra_maximo"))

    def negativo(self):
        return -self._v("maniobra_fraccion_negativa") * self._v("factor_maniobra_positivo")


class Envolvente:
    """Polilineas (V, n) del diagrama V-n de un caso de VC: maniobra, rafagas radiales y envolvente de rafaga."""

    def __init__(self, numero, caso):
        self._n = numero
        self._caso = caso

    def _valor(self, nombre):
        return self._n(f"{nombre}_{self._caso}")

    def maniobra_positiva(self):
        vs, vd, n_max = self._n("perdida_limpia_mar"), self._valor("vd"), self._n("factor_maniobra_positivo")
        puntos = []
        for i in range(MUESTRAS_PERDIDA + 1):
            velocidad = vd * i / MUESTRAS_PERDIDA
            puntos.append((velocidad, min((velocidad / vs) ** 2, n_max)))
        print(f"{time.strftime('%H:%M:%S')} [devlog] cargas.Envolvente.maniobra_positiva caso={self._caso} puntos={len(puntos)} n_vd={puntos[-1][1]:.2f}", file=sys.stderr)
        return puntos + [(vd, 0)]

    def maniobra_negativa(self):
        vs, vc, vd, n_neg = self._n("perdida_limpia_mar"), self._valor("vc"), self._valor("vd"), self._n("factor_maniobra_negativo")
        return [(vs, n_neg), (vc, n_neg), (vd, 0)]

    def rafaga_radial(self, punto, signo):
        return [(0, 1), (self._valor(punto), self._valor(f"factor_rafaga_{punto}_{signo}"))]

    def rafaga_envolvente(self, signo):
        return [(self._valor(p), self._valor(f"factor_rafaga_{p}_{signo}")) for p in RAFAGAS]

    def velocidades(self):
        return {"vs": self._n("perdida_limpia_mar"), "va": self._valor("va"), "vc": self._valor("vc"), "vd": self._valor("vd")}


def _vc_minima_kt(v):
    return v("coeficiente_vc_minima") * math.sqrt(v("carga_alar_libras"))


def _vd(caso):
    print(f"{time.strftime('%H:%M:%S')} [devlog] cargas._vd caso={caso} con_vc_minima={caso != 'operativa'}", file=sys.stderr)
    if caso == "operativa":
        return lambda v: v("factor_vd_vc") * v("vc_operativa")
    return lambda v: max(v("factor_vd_vc") * v("vc_normativa"), v("factor_vd_vc_minima") * v("vc_minima_normativa"))


def _caso(caso):
    derivados = [
        D(f"vd_{caso}", "m/s", 1, "factor_vd_vc VC (y factor_vd_vc_minima VC_min en CS-23)", _vd(caso)),
        D(f"va_{caso}", "m/s", 1, f"min(VS raiz(factor_maniobra_positivo), vc_{caso}) (CS 23.335(c))",
          lambda v: min(v("perdida_limpia_mar") * math.sqrt(v("factor_maniobra_positivo")), v(f"vc_{caso}"))),
        D(f"factor_perdida_vc_{caso}", "", 2, f"(vc_{caso} / perdida_limpia_mar)^2", lambda v: (v(f"vc_{caso}") / v("perdida_limpia_mar")) ** 2),
    ]
    for punto, rafaga in RAFAGAS.items():
        for signo, valor in SIGNOS.items():
            derivados.append(D(f"factor_rafaga_{punto}_{signo}_{caso}", "", 2, f"1 {'+' if valor > 0 else '-'} rho0 {punto}_{caso} a Kg {rafaga} / (2 W/S)",
                               lambda v, p=punto, r=rafaga, s=valor: Rafaga(v).factor(v(f"{p}_{caso}"), v(r), s)))
    derivados += [
        D(f"factor_limite_positivo_{caso}", "", 2, "max(factor_maniobra_positivo, rafagas positivas a VC y VD)",
          lambda v: max(v("factor_maniobra_positivo"), *(v(f"factor_rafaga_{p}_positivo_{caso}") for p in RAFAGAS))),
        D(f"factor_limite_negativo_{caso}", "", 2, "min(factor_maniobra_negativo, rafagas negativas a VC y VD)",
          lambda v: min(v("factor_maniobra_negativo"), *(v(f"factor_rafaga_{p}_negativo_{caso}") for p in RAFAGAS))),
        D(f"factor_ultimo_{caso}", "", 2, f"factor_seguridad * factor_limite_positivo_{caso}", lambda v: v("factor_seguridad") * v(f"factor_limite_positivo_{caso}")),
        D(f"carga_limite_{caso}", "N", 0, f"factor_limite_positivo_{caso} * peso", lambda v: v(f"factor_limite_positivo_{caso}") * v("peso")),
        D(f"carga_ultima_{caso}", "N", 0, f"factor_seguridad * carga_limite_{caso}", lambda v: v("factor_seguridad") * v(f"carga_limite_{caso}")),
    ]
    return derivados


DERIVADOS_CARGAS = (
    D("carga_alar_peso", "N/m2", 1, "peso / superficie_alar", lambda v: v("peso") / v("superficie_alar")),
    D("carga_alar_libras", "lb/ft2", 2, "masa_despegue / superficie_alar * 0.3048^2 / 0.45359237",
      lambda v: v("masa_despegue") / v("superficie_alar") * METROS_POR_PIE ** 2 / KG_POR_LIBRA),
    D("relacion_masica", "", 1, "2 (W/S) / (rho_techo C a g) (CS 23.341(c))", lambda v: Rafaga(v).relacion_masica()),
    D("alivio_rafaga", "", 3, "0.88 mu / (5.3 + mu) (CS 23.341(c))", lambda v: Rafaga(v).alivio()),
    D("factor_maniobra_positivo", "", 2, "min(2.1 + 10900 / (masa_despegue + 4536), 3.8) (CS-LUAS.337)", lambda v: Maniobra(v).positivo()),
    D("factor_maniobra_negativo", "", 2, "-0.4 factor_maniobra_positivo (CS-LUAS.337)", lambda v: Maniobra(v).negativo()),
    D("factor_maniobra_formula", "", 2, "2.1 + 10900 / (masa_despegue + 4536) sin el tope (CS-LUAS.337)",
      lambda v: v("maniobra_base") + v("maniobra_coeficiente") / (v("masa_despegue") + v("maniobra_masa_referencia"))),
    D("vc_minima_normativa_kt", "kt", 1, "33 raiz(carga_alar_libras) (CS 23.335(a))", _vc_minima_kt),
    D("vc_minima_normativa", "m/s", 1, "vc_minima_normativa_kt * 1852 / 3600", lambda v: v("vc_minima_normativa_kt") * METROS_POR_MILLA_NAUTICA / SEGUNDOS_POR_HORA),
    D("vc_operativa", "m/s", 1, "velocidad_crucero (CS-LUAS.335: VC fijada por la operacion)", lambda v: v("velocidad_crucero")),
    D("vc_normativa", "m/s", 1, "vc_minima_normativa (CS 23.335(a))", lambda v: v("vc_minima_normativa")),
    *(d for caso in CASOS_VC for d in _caso(caso)),
)
