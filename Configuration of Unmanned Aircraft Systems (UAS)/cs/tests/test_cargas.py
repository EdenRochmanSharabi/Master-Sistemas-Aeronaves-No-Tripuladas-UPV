"""Geometria, pendiente de sustentacion, factores de maniobra y de rafaga, envolvente V-n y figura con valores conocidos."""
import csv
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar  # noqa: E402
from core.aerodinamica import pendiente_raymer  # noqa: E402
from core.cargas import CASOS_VC, Envolvente  # noqa: E402
from output.resultado import leer_resultado  # noqa: E402
from core.fuentes import PATRON_URL  # noqa: E402
from output.figuras import FiguraVn  # noqa: E402
from test_dimensionado import diseno_sencillo  # noqa: E402

GEOMETRIA_SENCILLA = {"estrechamiento": 0.5, "relacion_longitud_bibiga": 0.6, "fraccion_brazo_cola": 0.6,
                      "coeficiente_volumen_horizontal": 0.5, "coeficiente_volumen_vertical": 0.04,
                      "alargamiento_cola_horizontal": 5, "alargamiento_cola_vertical": 1.5, "pendiente_sustentacion": 5}
PLANA_INCOMPRESIBLE = {"mach_crucero": 0, "flecha_ala": 0, "eta_perfil": 1}
MANIOBRA_JARUS = {"maniobra_base": 2.1, "maniobra_coeficiente": 10900, "maniobra_masa_referencia": 4536,
                  "maniobra_maximo": 3.8, "maniobra_fraccion_negativa": 0.4}
CONSTANTE_FAR_23_341_IMPERIAL = 498
RHO0_SLUG_FT3 = 0.0023769
SLUG_FT3_POR_KG_M3 = 0.00194032
G_FT_S2 = 32.174
FT_POR_M = 1 / 0.3048
KT_POR_MS = 3600 / 1852
TOLERANCIA_IMPERIAL = 0.003
COLUMNAS_SIMILARES = ["sistema", "tipo", "parametro", "valor", "unidad", "fuente"]


class GeometriaYPendiente(unittest.TestCase):
    def setUp(self):
        self.d = diseno_sencillo(**GEOMETRIA_SENCILLA)

    def test_ala_trapecial(self):
        self.assertAlmostEqual(self.d.numero("cuerda_raiz"), 2 / 3)
        self.assertAlmostEqual(self.d.numero("cuerda_punta"), 1 / 3)
        self.assertAlmostEqual(self.d.numero("cuerda_media_aerodinamica"), 2 / 3 * 2 / 3 * 1.75 / 1.5)

    def test_cola_por_coeficientes_de_volumen(self):
        self.assertAlmostEqual(self.d.numero("longitud_referencia"), 2.4)
        self.assertAlmostEqual(self.d.numero("brazo_cola"), 1.44)
        mac = self.d.numero("cuerda_media_aerodinamica")
        self.assertAlmostEqual(self.d.numero("superficie_cola_horizontal"), 0.5 * 2 * mac / 1.44)
        self.assertAlmostEqual(self.d.numero("superficie_cola_vertical"), 0.04 * 2 * 4 / 1.44)
        s_h = self.d.numero("superficie_cola_horizontal")
        self.assertAlmostEqual(self.d.numero("envergadura_cola_horizontal") * self.d.numero("cuerda_cola_horizontal"), s_h)

    def test_pendiente_raymer_y_por_grado(self):
        v = {**GEOMETRIA_SENCILLA, **PLANA_INCOMPRESIBLE}.get
        self.assertAlmostEqual(pendiente_raymer(v, 8, 1), 2 * math.pi * 8 / (2 + math.sqrt(4 + 64)))
        self.assertAlmostEqual(self.d.numero("pendiente_sustentacion_grado"), 5 * math.pi / 180)


class Maniobra(unittest.TestCase):
    def test_tope_de_3_8_para_50_kg(self):
        d = diseno_sencillo(**MANIOBRA_JARUS)
        self.assertAlmostEqual(d.numero("factor_maniobra_formula"), 2.1 + 10900 / 4586)
        self.assertAlmostEqual(d.numero("factor_maniobra_positivo"), 3.8)
        self.assertAlmostEqual(d.numero("factor_maniobra_negativo"), -1.52)

    def test_sin_tope_para_masa_grande(self):
        d = diseno_sencillo(masa_despegue=2000, **MANIOBRA_JARUS)
        self.assertAlmostEqual(d.numero("factor_maniobra_positivo"), 2.1 + 10900 / 6536)


class RafagaReal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.raiz, cls.fuente, cls.diseno = cargar(CONFIG_POR_DEFECTO)

    def n(self, ident):
        return self.diseno.numero(ident)

    def factor_imperial(self, v_ms, ude_ms):
        """Calculo independiente con la forma inglesa de la FAR 23.341 antigua: n = 1 + Kg Ude V a / (498 W/S)."""
        ws_psf = self.n("carga_alar_libras")
        rho = self.n("densidad_techo") * SLUG_FT3_POR_KG_M3
        cuerda_ft = self.n("cuerda_media") * FT_POR_M
        a = self.n("pendiente_sustentacion")
        mu = 2 * ws_psf / (rho * cuerda_ft * a * G_FT_S2)
        kg = 0.88 * mu / (5.3 + mu)
        return 1 + kg * ude_ms * FT_POR_M * v_ms * KT_POR_MS * a / (CONSTANTE_FAR_23_341_IMPERIAL * ws_psf)

    def test_formula_si_coincide_con_la_forma_imperial(self):
        for caso in CASOS_VC:
            for punto, rafaga in (("vc", "rafaga_vc"), ("vd", "rafaga_vd")):
                with self.subTest(caso=caso, punto=punto):
                    esperado = self.factor_imperial(self.n(f"{punto}_{caso}"), self.n(rafaga))
                    self.assertAlmostEqual(self.n(f"factor_rafaga_{punto}_positivo_{caso}") / esperado, 1, delta=TOLERANCIA_IMPERIAL)

    def test_densidad_de_referencia_en_unidades_inglesas(self):
        self.assertAlmostEqual(self.n("densidad_nivel_mar") * SLUG_FT3_POR_KG_M3, RHO0_SLUG_FT3, places=6)

    def test_vc_minima_de_cs23_con_la_carga_alar_del_optimizador(self):
        elegido = leer_resultado(self.raiz / self.config["rutas"]["resultado_optimizacion"])["elegido"]["elegido"]
        libras = elegido["carga_alar"] * 0.3048 ** 2 / 0.45359237
        self.assertAlmostEqual(self.n("carga_alar_libras"), libras, places=6)
        self.assertAlmostEqual(self.n("vc_minima_normativa_kt"), 33 * math.sqrt(libras))
        self.assertAlmostEqual(self.n("vc_minima_normativa"), 33 * math.sqrt(libras) * 1852 / 3600)

    def test_signos_rangos_y_orden(self):
        self.assertTrue(0 < self.n("alivio_rafaga") < 0.88)
        for caso in CASOS_VC:
            with self.subTest(caso=caso):
                for punto in ("vc", "vd"):
                    positivo, negativo = self.n(f"factor_rafaga_{punto}_positivo_{caso}"), self.n(f"factor_rafaga_{punto}_negativo_{caso}")
                    self.assertAlmostEqual(positivo + negativo, 2)
                    self.assertGreater(positivo, 1)
                self.assertGreater(self.n(f"vd_{caso}"), self.n(f"vc_{caso}"))
                self.assertLessEqual(self.n(f"va_{caso}"), self.n(f"vc_{caso}"))
                self.assertGreaterEqual(self.n(f"factor_limite_positivo_{caso}"), self.n("factor_maniobra_positivo"))
                self.assertLess(self.n(f"factor_limite_negativo_{caso}"), 0)
                self.assertAlmostEqual(self.n(f"carga_ultima_{caso}"), 1.5 * self.n(f"carga_limite_{caso}"))

    def test_vd_normativa_usa_1_40_vc_minima(self):
        self.assertAlmostEqual(self.n("vd_normativa"), 1.40 * self.n("vc_minima_normativa"))
        self.assertAlmostEqual(self.n("vd_operativa"), 1.25 * self.n("velocidad_crucero"))

    def test_envolvente_dentro_de_los_factores(self):
        for caso in CASOS_VC:
            envolvente = Envolvente(self.diseno.numero, caso)
            with self.subTest(caso=caso):
                self.assertEqual(envolvente.maniobra_positiva()[0], (0, 0))
                self.assertLessEqual(max(n for _, n in envolvente.maniobra_positiva()), self.n("factor_maniobra_positivo") + 1e-12)
                self.assertEqual(envolvente.rafaga_envolvente("positivo")[0][1], self.n(f"factor_rafaga_vc_positivo_{caso}"))

    def test_figura_dos_ejes_y_cuatro_leyendas(self):
        cuerpo, claves = FiguraVn(self.diseno, self.fuente, self.config["figuras"]["vn"]).cuerpo()
        texto = "\n".join(cuerpo)
        self.assertEqual(texto.count(r"\begin{axis}"), 2)
        self.assertEqual(texto.count(r"\addlegendentry"), 4)
        self.assertIn("{$V_A$ = $V_C$}", texto)
        self.assertTrue(claves)


class FilasSimilares(unittest.TestCase):
    def test_seis_columnas_y_valor_con_url(self):
        config, raiz, _, _ = cargar(CONFIG_POR_DEFECTO)
        ruta = raiz / config["rutas"]["csv_similares"][0]
        with ruta.open(encoding="utf-8", newline="") as archivo:
            lector = csv.DictReader(archivo)
            filas = list(lector)
        self.assertEqual(lector.fieldnames, COLUMNAS_SIMILARES)
        for numero, fila in enumerate(filas, start=2):
            with self.subTest(linea=numero):
                self.assertNotIn(None, fila)
                self.assertTrue(fila["valor"].strip())
                self.assertRegex(fila["fuente"], PATRON_URL)


if __name__ == "__main__":
    unittest.main()
