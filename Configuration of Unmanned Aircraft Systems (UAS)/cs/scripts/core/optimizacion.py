"""Problema de la bibiga: diseno candidato por nombre, calibracion con el Penguin BE, objetivos y restricciones."""
import sys
import time

from core.aerodinamica import DERIVADOS_AERODINAMICA
from core.derivados import DERIVADOS
from core.detalles import EXPONENTE_SEMEJANZA
from core.dimensionado import PORCENTAJE
from core.estabilidad import DERIVADOS_ESTABILIDAD
from core.estructura import DERIVADOS_ESTRUCTURA
from core.parametros import Derivado as D
from core.parametros import ETIQUETA_DERIVADO, Diseno, Valor

DERIVADOS_PROBLEMA = (
    D("incremento_rafaga", "", 2, "factor_rafaga_vc_positivo_operativa - 1: Delta n a VC", lambda v: v("factor_rafaga_vc_positivo_operativa") - 1),
    D("masa_bateria_necesaria", "kg", 2, "energia_necesaria / ((1 - margen minimo) Esb DoD): la bateria justa para el margen",
      lambda v: v("energia_necesaria") / ((1 - v("margen_energia_minimo") / PORCENTAJE) * v("energia_especifica") * v("profundidad_descarga") / PORCENTAJE)),
    D("restriccion_energia", "", 3, "(margen_energia - margen_energia_minimo) / 100", lambda v: (v("margen_energia") - v("margen_energia_minimo")) / PORCENTAJE),
    D("restriccion_envergadura", "", 3, "1 - envergadura / envergadura_maxima", lambda v: 1 - v("envergadura") / v("envergadura_maxima")),
)
ITERACIONES_MASA_MAXIMAS = 20
TOLERANCIA_MASA = 1e-3
MUESTRAS_POLAR = 30
DERIVADOS_OPTIMIZACION = (*DERIVADOS, *DERIVADOS_AERODINAMICA, *DERIVADOS_ESTRUCTURA, *DERIVADOS_ESTABILIDAD, *DERIVADOS_PROBLEMA)
SUSTITUIDOS = frozenset(d.ident for d in (*DERIVADOS_AERODINAMICA, *DERIVADOS_ESTRUCTURA, *DERIVADOS_ESTABILIDAD, *DERIVADOS_PROBLEMA))
ESCALADOS_PENGUIN = ("longitud_gondola", "diametro_gondola", "diametro_rueda", "ancho_rueda", "longitud_pata", "cuerda_pata", "diametro_botalon_cola")
SISTEMAS_ACTUALES = ("masa_controlador", "masa_helice", "masa_avionica")
GRUPOS_FRACCION = ("ala", "fuselaje", "colas", "tren")
FACTORES_CALIBRACION = ("factor_resistencia", "factor_masa")
MAGNITUDES_DE_CALCULO = ("potencia_pico_motor", "masa_gondola_bruta")


def derivado(ident, unidad, numero, formula):
    return Valor(ident, numero, unidad, ETIQUETA_DERIVADO, 3, formula, frozenset())


def entradas_de(ruta, fuente):
    """Entradas de un CSV de parametros por nombre, con su respaldo comprobado."""
    return {valor.ident: valor for valor in Diseno.desde_archivo(ruta, fuente, ()).todos()}


class Modelo:
    """Diseno candidato = entradas actuales (sin las que el modelo nuevo calcula) + parametros de optimizacion + calibracion + variables."""

    def __init__(self, actual, entradas_actuales, entradas_optimizacion):
        repetidas = set(entradas_actuales) & set(entradas_optimizacion)
        if repetidas:
            print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.Modelo.__init__ repetidas={sorted(repetidas)}", file=sys.stderr)
            raise ValueError(f"parametros de optimizacion repetidos en el CSV del avion: {sorted(repetidas)}")
        base = {k: v for k, v in entradas_actuales.items() if k not in SUSTITUIDOS}
        vacio = actual.numero("masa_despegue") - actual.numero("carga_util") - actual.numero("fraccion_bateria") * actual.numero("masa_despegue")
        sistemas = {f"{s}_actual": derivado(f"{s}_actual", "kg", actual.numero(f"fraccion_{s}") * vacio, f"fraccion_{s} * vacio del diseno de referencia")
                    for s in SISTEMAS_ACTUALES}
        sin_calibrar = {k: derivado(k, "", 1, "sin calibrar") for k in FACTORES_CALIBRACION}
        self._entradas = {**base, **entradas_optimizacion, **sistemas, **sin_calibrar}
        self._sustituidas = {k: v for k, v in entradas_actuales.items() if k in SUSTITUIDOS}
        self._actual = actual
        self._entradas.update(self._calibrar())
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.Modelo.__init__ entradas={len(self._entradas)} sustituidas={len(entradas_actuales) - len(base)}", file=sys.stderr)

    def diseno(self, cambios, fijos=()):
        """Diseno resuelto por nombre con los numeros cambiados y los valores fijos tal cual; un cambio de algo que el modelo calcula lo fija."""
        entradas = dict(self._entradas)
        for ident, numero in cambios.items():
            previa = entradas.get(ident) or self._sustituidas.get(ident) or derivado(ident, "", numero, "fijado por la evaluacion")
            entradas[ident] = Valor(ident, numero, previa.unidad, previa.etiqueta, previa.decimales, previa.explicacion, previa.respaldos)
        entradas.update((valor.ident, valor) for valor in fijos)
        return Diseno(entradas, DERIVADOS_OPTIMIZACION)

    def salida(self, valores, fijos, de_calculo, de_vuelo):
        """Diseno elegido con los valores fijos del optimizador, lo dimensionado a MTOM (de_calculo) y la mision a la masa de vuelo."""
        calculo, vuelo = self.evaluar(valores)
        tomados = [calculo.valor(m) for m in de_calculo] + [vuelo.valor(m) for m in de_vuelo]
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.Modelo.salida fijos={len(fijos)} tomados={len(tomados)}", file=sys.stderr)
        return self.diseno({}, [*fijos, *tomados])

    def evaluar(self, valores):
        """(calculo a MTOM, mision a la masa de vuelo): vacio + bateria justa + carga, por punto fijo (Raymer ec. 20.11)."""
        calculo = self.diseno(valores)
        vacio, carga, mtom = calculo.numero("masa_vacio_calculada"), self.numero("carga_util"), self.numero("masa_despegue")
        fija = "fraccion_bateria" in valores

        def residuo(bateria):
            masa = vacio + bateria + carga
            vuelo = self.diseno({**valores, "masa_despegue": masa, "carga_alar": valores["carga_alar"] * masa / mtom})
            return (0.0 if fija else vuelo.numero("masa_bateria_necesaria") - bateria), vuelo

        anterior = calculo.numero("masa_bateria")
        r_anterior, vuelo = residuo(anterior)
        bateria = anterior + r_anterior
        for iteracion in range(ITERACIONES_MASA_MAXIMAS):
            if abs(r_anterior) < TOLERANCIA_MASA:
                bateria = anterior
                break
            r, vuelo = residuo(bateria)
            if abs(r) < TOLERANCIA_MASA:
                break
            anterior, bateria, r_anterior = bateria, bateria - r * (bateria - anterior) / (r - r_anterior), r
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.Modelo.evaluar iteraciones={iteracion + 1} fija={fija} bateria={bateria:.3f}", file=sys.stderr)
        final = self.diseno({**valores, "fraccion_bateria": bateria / mtom, "energia_necesaria": vuelo.numero("energia_necesaria")})
        return final, vuelo

    def numero(self, ident):
        return self._entradas[ident].numero

    def penguin(self, en_vuelo, **factores):
        """Penguin BE con el mismo modelo: geometria publicada, cotas de la bibiga a escala y masa de vuelo o maxima (S fija)."""
        mtom = self.numero("penguin_masa")
        masa = self._actual.numero("penguin_masa_vuelo") if en_vuelo else mtom
        escala = (mtom / self.numero("masa_despegue")) ** EXPONENTE_SEMEJANZA
        cambios = {"masa_despegue": masa, "carga_alar": self.numero("penguin_carga_alar") * masa / mtom, "alargamiento": self.numero("penguin_alargamiento"),
                   "velocidad_crucero": self.numero("penguin_velocidad"), **{n: escala * self.numero(n) for n in ESCALADOS_PENGUIN}, **factores}
        return self.diseno(cambios)

    def _calibrar(self):
        """factor_resistencia reproduce el (L/D) eta del Penguin BE sin tren (su autonomia); factor_masa, su estructura con tren."""
        p = self.penguin(True, ruedas_tren=self.numero("penguin_ruedas_tren_autonomia"))
        cl, k = p.numero("cl_crucero"), p.numero("factor_inducido")
        objetivo = cl / (self._actual.numero("penguin_producto") / p.numero("eficiencia_total")) - k * cl ** 2
        resistencia = objetivo / p.numero("resistencia_parasita")
        p = self.penguin(False, factor_resistencia=resistencia)
        sin_bateria = self.numero("penguin_masa_vacio") - self.numero("penguin_energia") / self.numero("penguin_energia_especifica")
        fraccion = sum(self._actual.numero(f"fraccion_masa_{g}") for g in GRUPOS_FRACCION)
        masa = fraccion * sin_bateria / p.numero("masa_estructura_bruta")
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.Modelo._calibrar factor_resistencia={resistencia:.3f} factor_masa={masa:.3f} "
              f"cd0_objetivo={objetivo:.4f}", file=sys.stderr)
        return {"factor_resistencia": derivado("factor_resistencia", "", resistencia, "CD0 del Penguin BE con su (L/D) eta / CD0 del modelo"),
                "factor_masa": derivado("factor_masa", "", masa, "estructura del Penguin BE (fraccion actual del vacio sin bateria) / modelo")}


class ProblemaAeronave:
    """Variables normalizadas en [0, 1] entre sus cotas; objetivos y restricciones leidos por nombre del diseno candidato."""

    def __init__(self, modelo, variables, objetivos, restricciones, de_vuelo):
        self.modelo = modelo
        self.variables = tuple(variables)
        self.objetivos = tuple(objetivos)
        self.restricciones = tuple(restricciones)
        self.de_vuelo = frozenset(de_vuelo)
        self.dimension = len(self.variables)
        self.cotas = {n: (modelo.numero(f"{n}_minimo"), modelo.numero(f"{n}_maximo")) for n in self.variables}

    def valores(self, x):
        return {n: self.cotas[n][0] + xi * (self.cotas[n][1] - self.cotas[n][0]) for n, xi in zip(self.variables, x)}

    def evaluar_valores(self, valores):
        diseno, _ = self.modelo.evaluar(valores)
        objetivos = tuple(diseno.numero(o) for o in self.objetivos)
        restricciones = {r: diseno.numero(r) for r in self.restricciones}
        return objetivos, sum(max(0.0, -g) for g in restricciones.values()), {**valores, **restricciones}

    def evaluar(self, x):
        return self.evaluar_valores(self.valores(x))

    def informe(self, valores, magnitudes):
        """Magnitudes por nombre: las de la mision (de_vuelo) a la masa de vuelo y las demas del calculo a MTOM."""
        calculo, vuelo = self.modelo.evaluar(valores)
        return {m: (vuelo if m in self.de_vuelo else calculo).numero(m) for m in magnitudes}

    def polar(self, valores):
        """(V, CL, CD, L/D) a nivel del mar con la masa de vuelo, entre las cotas de la velocidad de medida."""
        _, vuelo = self.modelo.evaluar(valores)
        cd0, k, superficie = vuelo.numero("resistencia_parasita"), vuelo.numero("factor_inducido"), vuelo.numero("superficie_alar")
        lo, hi = self.cotas["velocidad_crucero"]
        filas = []
        for i in range(MUESTRAS_POLAR):
            velocidad = lo + (hi - lo) * i / (MUESTRAS_POLAR - 1)
            cl = 2 * vuelo.numero("peso") / (vuelo.numero("densidad_nivel_mar") * velocidad ** 2 * superficie)
            cd = cd0 + k * cl ** 2
            filas.append({"velocidad": velocidad, "cl": cl, "cd": cd, "finura": cl / cd})
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.ProblemaAeronave.polar puntos={len(filas)} finura_max={max(f['finura'] for f in filas):.1f}", file=sys.stderr)
        return filas
