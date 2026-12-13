"""Masas por grupo con las ecuaciones de aviacion general de Raymer (15.46 a 15.51, unidades inglesas), compuesto y calibracion."""
import math

from core.cargas import KG_POR_LIBRA, METROS_POR_PIE
from core.detalles import METROS_POR_PULGADA
from core.dimensionado import PORCENTAJE
from core.parametros import Derivado as D

PSI_POR_KSI = 1000
GRUPOS_ESTRUCTURA = ("ala", "colas", "gondola", "botalones", "tren")


def _lb(kilos):
    return kilos / KG_POR_LIBRA


def _pies2(metros2):
    return metros2 / METROS_POR_PIE ** 2


def _psf(v):
    return 0.5 * v("densidad_nivel_mar") * v("velocidad_crucero") ** 2 * METROS_POR_PIE ** 2 / (KG_POR_LIBRA * v("gravedad"))


def _carga_lb(v):
    return v("factor_ultimo_operativa") * _lb(v("masa_despegue"))


def _ala(v):
    r = lambda n: v(f"raymer_ala_{n}")
    return (r("coeficiente") * _pies2(v("superficie_alar")) ** r("exp_superficie") * v("masa_combustible_ala") ** r("exp_combustible")
            * v("alargamiento") ** r("exp_alargamiento") * _psf(v) ** r("exp_presion") * v("estrechamiento") ** r("exp_estrechamiento")
            * (PORCENTAJE * v("espesor_perfil")) ** r("exp_espesor") * _carga_lb(v) ** r("exp_carga"))


def _horizontal(v):
    r = lambda n: v(f"raymer_horizontal_{n}")
    return (r("coeficiente") * _carga_lb(v) ** r("exp_carga") * _psf(v) ** r("exp_presion") * _pies2(v("superficie_cola_horizontal")) ** r("exp_superficie")
            * (PORCENTAJE * v("espesor_cola")) ** r("exp_espesor") * v("alargamiento_cola_horizontal") ** r("exp_alargamiento")
            * v("estrechamiento_cola") ** r("exp_estrechamiento"))


def _vertical(v):
    r = lambda n: v(f"raymer_vertical_{n}")
    return (r("coeficiente") * (1 + r("cola_t") * v("relacion_altura_cola")) * _carga_lb(v) ** r("exp_carga") * _psf(v) ** r("exp_presion")
            * _pies2(v("superficie_cola_vertical")) ** r("exp_superficie") * (PORCENTAJE * v("espesor_cola")) ** r("exp_espesor")
            * v("alargamiento_cola_vertical") ** r("exp_alargamiento") * v("estrechamiento_cola") ** r("exp_estrechamiento"))


def _gondola(v):
    r = lambda n: v(f"raymer_fuselaje_{n}")
    return (r("coeficiente") * _pies2(v("area_mojada_gondola")) ** r("exp_superficie") * _carga_lb(v) ** r("exp_carga")
            * (v("brazo_cola") / METROS_POR_PIE) ** r("exp_brazo") * v("finura") ** r("exp_finura") * _psf(v) ** r("exp_presion"))


def _tren(v):
    """Ec. 15.50 y 15.51 con Nl = factor de seguridad por factor del tren y la longitud de pata en pies; tren fijo -1.4 % de W0."""
    carga = v("factor_seguridad") * v("factor_carga_tren") * _lb(v("masa_despegue"))
    pata = v("longitud_pata") / METROS_POR_PIE
    principal = v("raymer_tren_principal_coeficiente") * carga ** v("raymer_tren_principal_exp_carga") * pata ** v("raymer_tren_principal_exp_longitud")
    morro = v("raymer_tren_morro_coeficiente") * carga ** v("raymer_tren_morro_exp_carga") * pata ** v("raymer_tren_morro_exp_longitud")
    return principal + morro + v("reduccion_tren_fijo") / PORCENTAJE * _lb(v("masa_despegue"))


def _botalones(v):
    seccion = math.pi * v("diametro_botalon_cola") * v("espesor_pared_botalon")
    return v("numero_botalones") * seccion * v("densidad_carbono") * v("longitud_botalon")


DERIVADOS_ESTRUCTURA = (
    D("masa_ala_bruta", "kg", 2, "compuesto * ec. 15.46 en kg", lambda v: v("factor_compuesto_ala") * KG_POR_LIBRA * _ala(v)),
    D("masa_colas_bruta", "kg", 2, "compuesto * (ec. 15.47 + ec. 15.48) en kg: cola en V con las dos areas",
      lambda v: v("factor_compuesto_colas") * KG_POR_LIBRA * (_horizontal(v) + _vertical(v))),
    D("masa_gondola_bruta", "kg", 2, "compuesto * ec. 15.49 con el area mojada de la gondola", lambda v: v("factor_compuesto_fuselaje") * KG_POR_LIBRA * _gondola(v)),
    D("masa_botalones_bruta", "kg", 2, "n pi d e rho l: tubos de carbono", _botalones),
    D("masa_tren_bruta", "kg", 2, "compuesto * (ec. 15.50 + ec. 15.51 - 1.4 % W0)", lambda v: v("factor_compuesto_tren") * KG_POR_LIBRA * _tren(v)),
    *(D(f"masa_{g}_raymer", "kg", 2, f"factor_masa * masa_{g}_bruta", lambda v, g=g: v("factor_masa") * v(f"masa_{g}_bruta")) for g in GRUPOS_ESTRUCTURA),
    D("masa_estructura_bruta", "kg", 2, "suma de los grupos sin calibrar", lambda v: sum(v(f"masa_{g}_bruta") for g in GRUPOS_ESTRUCTURA)),
    D("masa_estructura", "kg", 2, "factor_masa * masa_estructura_bruta", lambda v: v("factor_masa") * v("masa_estructura_bruta")),
    D("masa_equipos", "kg", 2, "controlador + helice + avionica del presupuesto actual",
      lambda v: v("masa_controlador_actual") + v("masa_helice_actual") + v("masa_avionica_actual")),
    D("masa_sistemas", "kg", 2, "motor + equipos + paracaidas", lambda v: v("masa_motor") + v("masa_equipos") + v("masa_paracaidas")),
    D("masa_vacio_calculada", "kg", 2, "masa_estructura + masa_sistemas", lambda v: v("masa_estructura") + v("masa_sistemas")),
    D("holgura_masa", "kg", 2, "MTOM - vacio - bateria - carga util", lambda v: v("masa_despegue") - v("masa_vacio_calculada") - v("masa_bateria") - v("carga_util")),
    D("holgura_masa_relativa", "%", 1, "100 holgura_masa / masa_vacio_calculada", lambda v: PORCENTAJE * v("holgura_masa") / v("masa_vacio_calculada")),
    D("restriccion_masa", "", 3, "(holgura relativa - crecimiento) / 100 * vacio / MTOM", lambda v: (v("holgura_masa_relativa") - v("fraccion_crecimiento_masa"))
      / PORCENTAJE * v("masa_vacio_calculada") / v("masa_despegue")),
    D("masa_vuelo", "kg", 2, "vacio + bateria + carga util (no mayor que la MTOM)", lambda v: v("masa_vacio_calculada") + v("masa_bateria") + v("carga_util")),
    D("momento_raiz", "N m", 0, "Nz W b / (3 pi): semiala eliptica", lambda v: v("factor_ultimo_operativa") * v("peso") * v("envergadura") / (3 * math.pi)),
    D("momento_admisible", "N m", 0, "Fcu e (ancho_cajon c_raiz) (t/c c_raiz): cordones del cajon", lambda v: _ksi(v, v("resistencia_compresion_carbono"))
      * v("espesor_cordon_larguero") * v("fraccion_ancho_cajon") * v("cuerda_raiz") * v("espesor_perfil") * v("cuerda_raiz")),
    D("restriccion_flector", "", 3, "1 - momento_raiz / momento_admisible (g6)", lambda v: 1 - v("momento_raiz") / v("momento_admisible")),
)


def _ksi(v, valor):
    """ksi a Pa: libra fuerza por pulgada cuadrada."""
    return valor * PSI_POR_KSI * KG_POR_LIBRA * v("gravedad") / METROS_POR_PULGADA ** 2
