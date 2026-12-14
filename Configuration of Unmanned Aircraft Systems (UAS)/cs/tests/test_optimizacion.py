"""NSGA-II en ZDT1 reducido, hipervolumen exacto, reproducibilidad y modelos de la bibiga con la calibracion del Penguin BE."""
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar, cargar_optimizacion, cargar_referencia  # noqa: E402
from core.parametros import ETIQUETA_DERIVADO, Valor, con_referencia  # noqa: E402
from output.resultado import leer_resultado  # noqa: E402
from core.estabilidad import margenes_esquinas  # noqa: E402
from core.frente import Zdt1, hipervolumen  # noqa: E402
from core.nsga2 import Ajustes, Individuo, Nsga2, domina, mutacion_polinomial, sbx  # noqa: E402

AJUSTES_REDUCIDOS = Ajustes(poblacion=40, generaciones=250, probabilidad_cruce=0.9, indice_cruce=20, indice_mutacion=20)
RELACION_REDUCIDA_MINIMA = 0.95
DISTANCIA_REDUCIDA_MAXIMA = 0.02
SEMILLA = 0
OSWALD_ESTUDIO = 0.78
TOLERANCIA = 1e-9


class Algoritmo(unittest.TestCase):
    def test_hipervolumen_exacto(self):
        self.assertAlmostEqual(hipervolumen([(0, 1), (0.5, 0.5), (1, 0), (0.6, 0.6)], (1, 1)), 0.25)
        self.assertAlmostEqual(Zdt1.hipervolumen_exacto(1), 2 / 3)
        self.assertAlmostEqual(Zdt1.hipervolumen_exacto(1.1), 0.1 + 2 / 3 + 0.11)

    def test_dominancia_con_factibilidad(self):
        factible, leve, grave = Individuo([], (9, 9), 0.0), Individuo([], (0, 0), 0.1), Individuo([], (0, 0), 0.5)
        self.assertTrue(domina(factible, leve))
        self.assertTrue(domina(leve, grave))
        self.assertFalse(domina(Individuo([], (1, 2), 0.0), Individuo([], (2, 1), 0.0)))

    def test_operadores_dentro_de_cotas(self):
        rng = random.Random(SEMILLA)
        for _ in range(200):
            x1, x2 = [rng.random() for _ in range(5)], [rng.random() for _ in range(5)]
            hijos = [*sbx(rng, x1, x2, AJUSTES_REDUCIDOS), mutacion_polinomial(rng, x1, AJUSTES_REDUCIDOS.indice_mutacion)]
            self.assertTrue(all(0 <= xi <= 1 for h in hijos for xi in h))

    def test_zdt1_reducido_converge_y_se_reproduce(self):
        zdt = Zdt1(30, 9)
        puntos = [ind.objetivos for ind in Nsga2(zdt, AJUSTES_REDUCIDOS).ejecutar(SEMILLA)]
        self.assertGreaterEqual(hipervolumen(puntos, (1, 1)) / Zdt1.hipervolumen_exacto(1), RELACION_REDUCIDA_MINIMA)
        self.assertLess(Zdt1.distancia_generacional(puntos), DISTANCIA_REDUCIDA_MAXIMA)
        corto = Ajustes(**{**AJUSTES_REDUCIDOS.__dict__, "generaciones": 5})
        repeticion = [[ind.x for ind in Nsga2(zdt, corto).ejecutar(SEMILLA)] for _ in range(2)]
        self.assertEqual(repeticion[0], repeticion[1])


class ModeloBibiga(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config, raiz, _, cls.actual = cargar_referencia(CONFIG_POR_DEFECTO)
        _, cls.entradas, cls.problema = cargar_optimizacion(config, raiz, cls.actual)
        cls.modelo = cls.problema.modelo
        cls.valores = {v: cls.actual.numero(v) for v in cls.problema.variables}

    def test_oswald_del_estudio(self):
        self.assertAlmostEqual(self.modelo.diseno(self.valores).numero("oswald"), OSWALD_ESTUDIO, places=2)

    def test_calibracion_reproduce_el_penguin(self):
        vuelo = self.modelo.penguin(True, ruedas_tren=self.entradas["penguin_ruedas_tren_autonomia"].numero)
        self.assertAlmostEqual(vuelo.numero("finura") * vuelo.numero("eficiencia_total"), self.actual.numero("penguin_producto"), delta=TOLERANCIA)
        con_tren = self.modelo.penguin(True)
        self.assertLess(con_tren.numero("finura"), vuelo.numero("finura"))
        maxima = self.modelo.penguin(False)
        sin_bateria = self.actual.numero("penguin_masa_vacio") - self.actual.numero("penguin_energia") / self.entradas["penguin_energia_especifica"].numero
        fraccion = sum(self.actual.numero(f"fraccion_masa_{g}") for g in ("ala", "fuselaje", "colas", "tren"))
        self.assertAlmostEqual(maxima.numero("masa_estructura"), fraccion * sin_bateria, delta=TOLERANCIA)

    def test_cartucho_centra_la_banda_de_margen(self):
        d = self.modelo.diseno(self.valores)
        centro = (self.entradas["margen_estatico_minimo"].numero + self.entradas["margen_estatico_maximo"].numero) / 2
        self.assertAlmostEqual(sum(margenes_esquinas(d.numero)) / 4, centro, delta=1e-6)
        self.assertGreater(d.numero("punto_neutro"), 0)

    def test_bateria_justa_y_masa_de_vuelo_cerrada(self):
        informe = self.problema.informe(self.valores, ["margen_energia", "masa_vuelo", "masa_vacio_calculada", "masa_bateria", "carga_util"])
        self.assertAlmostEqual(informe["margen_energia"], self.entradas["margen_energia_minimo"].numero, delta=0.05)
        self.assertAlmostEqual(informe["masa_vuelo"], informe["masa_vacio_calculada"] + informe["masa_bateria"] + informe["carga_util"])
        _, vuelo = self.modelo.evaluar(self.valores)
        self.assertAlmostEqual(vuelo.numero("masa_despegue"), informe["masa_vuelo"], delta=1e-2)

    def test_restricciones_por_nombre(self):
        objetivos, violacion, datos = self.problema.evaluar_valores(self.valores)
        self.assertEqual(len(objetivos), 2)
        esperada = sum(max(0.0, -datos[r]) for r in self.problema.restricciones)
        self.assertTrue(math.isclose(violacion, esperada))
        self.assertLess(datos["restriccion_velocidad"], 0)


class ResultadoDelOptimizador(unittest.TestCase):
    """El codigo reproduce el resultado guardado y el diseno de las salidas es el elegido (R6: leido, no copiado)."""

    @classmethod
    def setUpClass(cls):
        cls.config, raiz, _, referencia = cargar_referencia(CONFIG_POR_DEFECTO)
        _, _, cls.problema = cargar_optimizacion(cls.config, raiz, referencia)
        cls.bloques = leer_resultado(raiz / cls.config["rutas"]["resultado_optimizacion"])
        cls.diseno = cargar(CONFIG_POR_DEFECTO)[3]
        cls.opt = cls.config["optimizacion"]

    def test_informes_actual_y_elegido_iguales_al_csv(self):
        for caso, extra in (("actual", self.opt["fijos_actual"]), ("elegido", [])):
            guardado = self.bloques[caso][caso]
            valores = {v: guardado[v] for v in [*self.problema.variables, *extra]}
            informe = self.problema.informe(valores, list(self.opt["magnitudes"]))
            for magnitud, numero in informe.items():
                with self.subTest(caso=caso, magnitud=magnitud):
                    self.assertTrue(math.isclose(numero, guardado[magnitud], rel_tol=TOLERANCIA, abs_tol=TOLERANCIA))

    def test_diseno_de_salida_igual_al_elegido(self):
        elegido = self.bloques["elegido"]["elegido"]
        for magnitud in self.opt["magnitudes"]:
            with self.subTest(magnitud=magnitud):
                self.assertTrue(math.isclose(self.diseno.numero(magnitud), elegido[magnitud], rel_tol=TOLERANCIA, abs_tol=TOLERANCIA))
        for variable in [*self.opt["variables"], *self.opt["fijos_actual"]]:
            with self.subTest(variable=variable):
                self.assertEqual(self.diseno.valor(variable).etiqueta, ETIQUETA_DERIVADO)

    def test_referencia_por_prefijo(self):
        entradas = {"referencia_alargamiento": Valor("referencia_alargamiento", 13, "", "E", 0, "", frozenset())}
        copia = con_referencia(entradas, self.opt["prefijo_referencia"])["alargamiento"]
        self.assertEqual((copia.ident, copia.numero, copia.etiqueta), ("alargamiento", 13, "E"))


if __name__ == "__main__":
    unittest.main()
