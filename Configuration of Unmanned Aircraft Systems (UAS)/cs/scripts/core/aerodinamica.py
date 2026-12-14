"""Polar de la bibiga propulsora: resistencia por componentes (Raymer cap. 12), Oswald de Nita y Scholz, pendiente y CLmax con flap."""
import math
import sys
import time

from core.dimensionado import PORCENTAJE
from core.detalles import superficie_mando
from core.geometria import contorno_gondola
from core.parametros import Derivado as D

MUESTRAS_GONDOLA = 40
ITERACIONES_BISECCION = 60


def potencia_requerida(v, velocidad):
    """D V con la polar parabolica de crucero a la masa de vuelo y nivel del mar (ec. 12.4 y 17.1)."""
    rho, superficie = v("densidad_nivel_mar"), v("superficie_alar")
    cl = 2 * v("masa_vuelo") * v("gravedad") / (rho * velocidad ** 2 * superficie)
    return (v("resistencia_parasita") + v("factor_inducido") * cl ** 2) * rho * velocidad ** 3 * superficie / 2


def velocidad_maxima(v):
    """V mayor que la de crucero con D V = eficiencia_total * potencia_continua_motor, por biseccion."""
    disponible = v("eficiencia_total") * v("potencia_continua_motor")
    bajo = v("velocidad_crucero")
    alto = (2 * disponible / (v("densidad_nivel_mar") * v("superficie_alar") * v("resistencia_parasita"))) ** (1 / 3)
    if potencia_requerida(v, bajo) > disponible:
        print(f"{time.strftime('%H:%M:%S')} [devlog] aerodinamica.velocidad_maxima sin_solucion disponible={disponible:.0f}", file=sys.stderr)
        raise ValueError("la potencia continua no alcanza para el vuelo a la velocidad de crucero")
    for _ in range(ITERACIONES_BISECCION):
        medio = (bajo + alto) / 2
        bajo, alto = (medio, alto) if potencia_requerida(v, medio) < disponible else (bajo, medio)
    print(f"{time.strftime('%H:%M:%S')} [devlog] aerodinamica.velocidad_maxima disponible={disponible:.0f} vh={bajo:.2f}", file=sys.stderr)
    return bajo


def friccion(v, longitud, laminar):
    """Cf mezcla de laminar (ec. 12.26) y turbulento de Prandtl y Schlichting con Reynolds de corte (ec. 12.28)."""
    reynolds = v("densidad_nivel_mar") * v("velocidad_crucero") * longitud / v("viscosidad_nivel_mar")
    corte = v("corte_rugosidad_coeficiente") * (longitud / v("rugosidad_superficie")) ** v("corte_rugosidad_exponente")
    turbulento = v("cf_turbulento_coeficiente") / math.log10(min(reynolds, corte)) ** v("cf_turbulento_exponente")
    return laminar * v("cf_laminar_coeficiente") / math.sqrt(reynolds) + (1 - laminar) * turbulento


def forma_superficie(v, espesor):
    """Ec. 12.30 sin flecha, con el termino de Mach topado (decision del estudio)."""
    mach = min(v("ff_mach_tope"), v("ff_mach_coeficiente") * v("mach_crucero") ** v("ff_mach_exponente"))
    return (1 + v("ff_espesor_coeficiente") / v("posicion_espesor_maximo") * espesor + v("ff_espesor_cuarta") * espesor ** 4) * mach


def forma_cuerpo(v, finura):
    """Ec. 12.31 de la sexta edicion."""
    return v("ff_cuerpo_base") + v("ff_cuerpo_coeficiente") / finura ** v("ff_cuerpo_exponente") + finura / v("ff_cuerpo_divisor")


def mojada_superficie(v, superficie, espesor):
    return superficie * (v("mojada_base") + v("mojada_espesor") * espesor)


def pendiente_raymer(v, alargamiento, factor):
    """Ec. 12.6 con beta de Prandtl-Glauert y eta del perfil; factor = (Sexp/Sref) F."""
    beta2 = 1 - v("mach_crucero") ** 2
    tangente2 = math.tan(math.radians(v("flecha_ala"))) ** 2
    raiz = math.sqrt(4 + alargamiento ** 2 * beta2 / v("eta_perfil") ** 2 * (1 + tangente2 / beta2))
    return 2 * math.pi * alargamiento / (2 + raiz) * factor


def _mojada_gondola(v):
    """Superficie de revolucion por troncos de cono entre secciones."""
    radio, paso = contorno_gondola(v), v("longitud_gondola") / MUESTRAS_GONDOLA
    radios = [radio(i * paso) for i in range(MUESTRAS_GONDOLA + 1)]
    return sum(math.pi * (a + b) * math.hypot(paso, b - a) for a, b in zip(radios, radios[1:]))


def _oswald(v):
    """Nita y Scholz (2012) ec. 36 a 40: e_teorico, ke_F y ke_D0; ke_M = 1 a este Mach."""
    delta = v("nita_delta_base") + v("nita_delta_coeficiente") * math.exp(v("nita_delta_exponente") * v("flecha_ala"))
    lam = v("estrechamiento") - delta
    f = v("nita_f4") * lam ** 4 - v("nita_f3") * lam ** 3 + v("nita_f2") * lam ** 2 - v("nita_f1") * lam + v("nita_f0")
    fuselaje = 1 - v("nita_fuselaje") * (v("diametro_gondola") / v("envergadura")) ** 2
    return fuselaje * v("nita_ke_d0") / (1 + f * v("alargamiento"))


def _cola_forma(v):
    return 1 + (1 + v("ff_incremento_timon") / PORCENTAJE) * (forma_superficie(v, v("espesor_cola")) - 1)


def _gondola_forma(v):
    return 1 + v("ff_factor_cierre_propulsora") * (forma_cuerpo(v, v("longitud_gondola") / v("diametro_gondola")) - 1)


def _laminar(v, nombre, estela):
    return v(nombre) / PORCENTAJE * (v("factor_laminar_estela") if estela else 1)


def _tren(v):
    ruedas = v("resistencia_rueda_carenada") * v("diametro_rueda") * v("ancho_rueda")
    patas = v("resistencia_pata_carenada") * v("longitud_pata") * v("cuerda_pata")
    return v("ruedas_tren") * (ruedas + patas) / v("superficie_alar")


COMPONENTES = ("ala", "cola", "gondola", "botalones", "tren")

DERIVADOS_AERODINAMICA = (
    D("mach_crucero", "", 3, "V / raiz(gamma R T0)", lambda v: v("velocidad_crucero") / math.sqrt(v("gamma_aire") * v("constante_aire") * v("temperatura_nivel_mar"))),
    D("superficie_expuesta_ala", "m2", 3, "S - d_gondola c_raiz", lambda v: v("superficie_alar") - v("diametro_gondola") * v("cuerda_raiz")),
    D("area_mojada_ala", "m2", 2, "S_exp (1.977 + 0.52 t/c) (ec. 7.12)", lambda v: mojada_superficie(v, v("superficie_expuesta_ala"), v("espesor_perfil"))),
    D("area_mojada_cola", "m2", 2, "(S_HT + S_VT) (1.977 + 0.52 t/c): cola en V con el area de las dos",
      lambda v: mojada_superficie(v, v("superficie_cola_horizontal") + v("superficie_cola_vertical"), v("espesor_cola"))),
    D("area_mojada_gondola", "m2", 2, "superficie de revolucion del contorno de la gondola", _mojada_gondola),
    D("longitud_botalon", "m", 2, "brazo_cola: del ala a la cola", lambda v: v("brazo_cola")),
    D("area_mojada_botalones", "m2", 2, "n pi d l", lambda v: v("numero_botalones") * math.pi * v("diametro_botalon_cola") * v("longitud_botalon")),
    D("resistencia_ala", "", 5, "Cf FF Q Swet / S del ala (ec. 12.24)", lambda v: friccion(v, v("cuerda_media_aerodinamica"), _laminar(v, "fraccion_laminar_ala", False))
      * forma_superficie(v, v("espesor_perfil")) * v("interferencia_ala") * v("area_mojada_ala") / v("superficie_alar")),
    D("resistencia_cola", "", 5, "Cf FF Q Swet / S de la cola en V en la estela", lambda v: friccion(v, v("cuerda_cola_horizontal"), _laminar(v, "fraccion_laminar_ala", True))
      * _cola_forma(v) * v("interferencia_cola") * v("area_mojada_cola") / v("superficie_alar")),
    D("resistencia_gondola", "", 5, "Cf FF Q Swet / S de la gondola con cierre propulsor", lambda v: friccion(v, v("longitud_gondola"), _laminar(v, "fraccion_laminar_fuselaje", False))
      * _gondola_forma(v) * v("interferencia_gondola") * v("area_mojada_gondola") / v("superficie_alar")),
    D("resistencia_botalones", "", 5, "Cf FF Q Swet / S de los botalones", lambda v: friccion(v, v("longitud_botalon"), _laminar(v, "fraccion_laminar_fuselaje", True))
      * forma_cuerpo(v, v("longitud_botalon") / v("diametro_botalon_cola")) * v("interferencia_botalon") * v("area_mojada_botalones") / v("superficie_alar")),
    D("resistencia_tren", "", 5, "suma de D/q de ruedas y patas carenadas / S (tabla 12.6)", _tren),
    D("resistencia_componentes", "", 4, "suma de las resistencias de los componentes", lambda v: sum(v(f"resistencia_{c}") for c in COMPONENTES)),
    D("resistencia_parasita", "", 4, "factor_resistencia * componentes * (1 + protuberancias)",
      lambda v: v("factor_resistencia") * v("resistencia_componentes") * (1 + v("protuberancias") / PORCENTAJE)),
    D("oswald", "", 3, "Nita y Scholz: e_teorico ke_F ke_D0", _oswald),
    D("factor_inducido", "", 4, "1 / (pi A e) (ec. 12.47)", lambda v: 1 / (math.pi * v("alargamiento") * v("oswald"))),
    D("finura", "", 1, "CL / (CD0 + K CL^2) en crucero (ec. 12.4)",
      lambda v: v("cl_crucero") / (v("resistencia_parasita") + v("factor_inducido") * v("cl_crucero") ** 2)),
    D("finura_maxima", "", 1, "1 / (2 raiz(CD0 K)) (ec. 17.15)", lambda v: 1 / (2 * math.sqrt(v("resistencia_parasita") * v("factor_inducido")))),
    D("velocidad_maxima_crucero", "m/s", 1, "V con D V = eficiencia_total * potencia_continua_motor a la masa de vuelo", velocidad_maxima),
    D("eficiencia_total", "", 3, "controlador * motor * helice * (1 - perdida_propulsora)",
      lambda v: v("rendimiento_controlador") * v("rendimiento_motor") * v("rendimiento_helice") * (1 - v("perdida_propulsora") / PORCENTAJE)),
    D("eficiencia_ascenso", "", 3, "eficiencia_total", lambda v: v("eficiencia_total")),
    D("factor_sustentacion_fuselaje", "", 3, "min(tope, (Sexp/S) 1.07 (1 + d/b)^2) (ec. 12.9)", lambda v: min(v("factor_fuselaje_tope"),
      v("superficie_expuesta_ala") / v("superficie_alar") * v("factor_fuselaje_coeficiente") * (1 + v("diametro_gondola") / v("envergadura")) ** 2)),
    D("pendiente_sustentacion", "1/rad", 2, "ec. 12.6 con el factor de fuselaje", lambda v: pendiente_raymer(v, v("alargamiento"), v("factor_sustentacion_fuselaje"))),
    D("pendiente_cola", "1/rad", 2, "ec. 12.6 con el alargamiento de la cola", lambda v: pendiente_raymer(v, v("alargamiento_cola_horizontal"), 1)),
    D("superficie_con_flap", "m2", 3, "ala delante del flap: del costado de la gondola a fin_flap (fig. 12.21)",
      lambda v: superficie_mando(v, 1, v("diametro_gondola") / v("envergadura"), v("fin_flap"))),
    D("cl_max_flaps", "", 2, "cl_max_limpio + 0.9 Dclmax (Sflapped/S) cos(flecha) (ec. 12.21)", lambda v: v("cl_max_limpio") + v("factor_clmax_flap")
      * v("incremento_cl_flap_sencillo") * v("superficie_con_flap") / v("superficie_alar") * math.cos(math.radians(v("flecha_ala")))),
    D("restriccion_perdida", "", 3, "1 - perdida_flaps_techo / velocidad_perdida_objetivo", lambda v: 1 - v("perdida_flaps_techo") / v("velocidad_perdida_objetivo")),
    D("relacion_velocidad_perdida_techo", "", 2, "V / perdida_limpia_techo", lambda v: v("velocidad_crucero") / v("perdida_limpia_techo")),
    D("restriccion_velocidad", "", 3, "relacion_velocidad_perdida_techo / 1.3 - 1", lambda v: v("relacion_velocidad_perdida_techo") / v("factor_velocidad_minima") - 1),
)
