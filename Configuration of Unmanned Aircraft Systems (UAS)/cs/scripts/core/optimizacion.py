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
    D("restriccion_energia", "", 3, "(margen_energia - margen_energia_minimo) / 100", lambda v: (v("margen_energia") - v("margen_energia_minimo")) / PORCENTAJE),
    D("restriccion_envergadura", "", 3, "1 - envergadura / envergadura_maxima", lambda v: 1 - v("envergadura") / v("envergadura_maxima")),
    D("restriccion_flap", "", 3, "inicio_aleron - fin_flap", lambda v: v("inicio_aleron") - v("fin_flap")),
)
DERIVADOS_OPTIMIZACION = (*DERIVADOS, *DERIVADOS_AERODINAMICA, *DERIVADOS_ESTRUCTURA, *DERIVADOS_ESTABILIDAD, *DERIVADOS_PROBLEMA)
SUSTITUIDOS = frozenset(d.ident for d in (*DERIVADOS_AERODINAMICA, *DERIVADOS_ESTRUCTURA, *DERIVADOS_ESTABILIDAD, *DERIVADOS_PROBLEMA))
ESCALADOS_PENGUIN = ("longitud_gondola", "diametro_gondola", "diametro_rueda", "ancho_rueda", "longitud_pata", "cuerda_pata", "diametro_botalon_cola")
SISTEMAS_ACTUALES = ("masa_controlador", "masa_helice", "masa_avionica")
GRUPOS_FRACCION = ("ala", "fuselaje", "colas", "tren")
FACTORES_CALIBRACION = ("factor_resistencia", "factor_masa")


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
        sistemas = {f"{s}_actual": derivado(f"{s}_actual", "kg", actual.numero(s), f"{s} del presupuesto actual") for s in SISTEMAS_ACTUALES}
        sin_calibrar = {k: derivado(k, "", 1, "sin calibrar") for k in FACTORES_CALIBRACION}
        self._entradas = {**base, **entradas_optimizacion, **sistemas, **sin_calibrar}
        self._actual = actual
        self._entradas.update(self._calibrar())
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion.Modelo.__init__ entradas={len(self._entradas)} sustituidas={len(entradas_actuales) - len(base)}", file=sys.stderr)

    def diseno(self, cambios):
        """Diseno resuelto por nombre con los numeros cambiados (variables u otras entradas)."""
        entradas = dict(self._entradas)
        for ident, numero in cambios.items():
            previa = entradas[ident]
            entradas[ident] = Valor(ident, numero, previa.unidad, previa.etiqueta, previa.decimales, previa.explicacion, previa.respaldos)
        return Diseno(entradas, DERIVADOS_OPTIMIZACION)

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
        """factor_resistencia reproduce el (L/D) eta del Penguin BE; factor_masa, su estructura (fraccion actual del vacio sin bateria)."""
        p = self.penguin(True)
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

    def __init__(self, modelo, variables, objetivos, restricciones):
        self.modelo = modelo
        self.variables = tuple(variables)
        self.objetivos = tuple(objetivos)
        self.restricciones = tuple(restricciones)
        self.dimension = len(self.variables)
        self.cotas = {n: (modelo.numero(f"{n}_minimo"), modelo.numero(f"{n}_maximo")) for n in self.variables}

    def valores(self, x):
        return {n: self.cotas[n][0] + xi * (self.cotas[n][1] - self.cotas[n][0]) for n, xi in zip(self.variables, x)}

    def evaluar_valores(self, valores):
        diseno = self.modelo.diseno(valores)
        objetivos = tuple(diseno.numero(o) for o in self.objetivos)
        restricciones = {r: diseno.numero(r) for r in self.restricciones}
        return objetivos, sum(max(0.0, -g) for g in restricciones.values()), {**valores, **restricciones}

    def evaluar(self, x):
        return self.evaluar_valores(self.valores(x))

    def informe(self, valores, magnitudes):
        """Magnitudes de un diseno por nombre (para el elegido, el actual y la sensibilidad)."""
        diseno = self.modelo.diseno(valores)
        return {m: diseno.numero(m) for m in magnitudes}
