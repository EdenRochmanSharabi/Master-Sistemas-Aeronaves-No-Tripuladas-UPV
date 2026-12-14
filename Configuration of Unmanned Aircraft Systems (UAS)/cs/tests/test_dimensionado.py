"""Formulas del dimensionado y del balance de energia con valores conocidos, y respaldo de cada entrada."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar  # noqa: E402
from core.aerodinamica import potencia_requerida  # noqa: E402
from core.derivados import DERIVADOS  # noqa: E402
from core.fuentes import SEPARADOR_RESPALDO  # noqa: E402
from core.parametros import Diseno, Valor, leer_filas  # noqa: E402
from output.latex import LectorCeldas  # noqa: E402

CASO_SENCILLO = {"masa_despegue": 50, "gravedad": 10, "carga_alar": 25, "alargamiento": 8, "densidad_nivel_mar": 1.25,
                 "cl_max_limpio": 1, "cl_max_flaps": 2, "velocidad_crucero": 20, "finura": 10, "eficiencia_total": 0.8,
                 "eficiencia_ascenso": 0.5, "velocidad_vertical": 2, "carga_fija": 50, "angulo_alabeo": 60,
                 "fraccion_bateria": 0.25, "energia_especifica": 200, "profundidad_descarga": 80, "techo": 400,
                 "tiempo_despegue": 1, "tiempo_aproximacion": 2, "reserva": 20, "longitud_tramo": 4, "idas_vueltas_nivel": 1,
                 "nivel_bajo": 100, "nivel_medio": 200, "nivel_alto": 300}


def diseno_sencillo(**cambios):
    entradas = {**CASO_SENCILLO, **cambios}
    return Diseno({k: Valor(k, n, "", "E", 0, "", frozenset()) for k, n in entradas.items()}, DERIVADOS)


class FormulasConocidas(unittest.TestCase):
    def setUp(self):
        self.d = diseno_sencillo()

    def test_superficie_envergadura_cuerda(self):
        self.assertAlmostEqual(self.d.numero("superficie_alar"), 2.0)
        self.assertAlmostEqual(self.d.numero("envergadura"), 4.0)
        self.assertAlmostEqual(self.d.numero("cuerda_media"), 0.5)

    def test_velocidad_perdida(self):
        self.assertAlmostEqual(self.d.numero("perdida_limpia_mar"), 20.0)
        self.assertAlmostEqual(self.d.numero("perdida_flaps_mar"), 20.0 / math.sqrt(2))
        self.assertAlmostEqual(self.d.numero("cl_crucero"), 1.0)

    def test_potencias(self):
        self.assertAlmostEqual(self.d.numero("potencia_propulsiva_crucero"), 1250.0)
        self.assertAlmostEqual(self.d.numero("potencia_tramos"), 1300.0)
        self.assertAlmostEqual(self.d.numero("potencia_ascenso"), 1250.0 + 2000.0 + 50.0)
        self.assertAlmostEqual(self.d.numero("factor_carga_viraje"), 2.0)
        self.assertAlmostEqual(self.d.numero("potencia_virajes"), 1250.0 * 2.5 + 50.0)

    def test_descenso_en_planeo_solo_carga_fija(self):
        self.assertAlmostEqual(self.d.numero("potencia_descenso"), 50.0)
        motorizado = diseno_sencillo(velocidad_vertical=0.5)
        self.assertAlmostEqual(motorizado.numero("potencia_descenso"), 1250.0 - 50 * 10 * 0.5 / 0.8 + 50.0)

    def test_balance_de_energia(self):
        d = self.d
        self.assertAlmostEqual(d.numero("numero_tramos"), 6)
        self.assertAlmostEqual(d.numero("duracion_tramos"), 6 * 4000 / 20 / 60)
        self.assertAlmostEqual(d.numero("energia_tramos"), 1300.0 * 20 / 60)
        self.assertAlmostEqual(d.numero("energia_reserva"), 1300.0 * 20 / 60)
        self.assertAlmostEqual(d.numero("energia_utilizable"), 12.5 * 200 * 0.8)
        partes = sum(d.numero(f"energia_{s}") for s in ("despegue", "ascenso", "tramos", "virajes", "descenso", "aproximacion"))
        self.assertAlmostEqual(d.numero("energia_vuelo"), partes)
        self.assertAlmostEqual(d.numero("energia_necesaria"), partes + d.numero("energia_reserva"))
        self.assertAlmostEqual(d.numero("margen_energia"), 100 * (1 - d.numero("energia_necesaria") / 2000))

    def test_alcance_es_velocidad_por_autonomia_con_carga_fija(self):
        tiempo_s = 2000 * 3600 / 1300.0
        self.assertAlmostEqual(self.d.numero("autonomia_crucero"), tiempo_s / 60)
        self.assertAlmostEqual(self.d.numero("alcance_utilizable"), 20 * tiempo_s / 1000)


class DisenoReal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.raiz, cls.fuente, cls.diseno = cargar(CONFIG_POR_DEFECTO)

    def test_penguin_reproduce_las_derivaciones_del_csv(self):
        publicada = self.fuente.numeros("Penguin BE (UAV Factory / Edge Autonomy)", "potencia_media_derivada")[0]
        self.assertAlmostEqual(self.diseno.numero("penguin_potencia_media"), publicada, delta=0.5)
        self.assertAlmostEqual(self.diseno.numero("penguin_producto_mtom"), 13.3, delta=0.05)
        relacion = self.diseno.numero("penguin_autonomia_modelo") / self.diseno.numero("penguin_autonomia")
        self.assertAlmostEqual(relacion, self.diseno.numero("producto_efectivo") / self.diseno.numero("penguin_producto"))

    def test_velocidad_maxima_iguala_la_potencia_continua(self):
        d, vh = self.diseno, self.diseno.numero("velocidad_maxima_crucero")
        disponible = d.numero("eficiencia_total") * d.numero("potencia_continua_motor")
        self.assertAlmostEqual(potencia_requerida(d.numero, vh) / disponible, 1, places=6)
        self.assertGreater(vh, d.numero("velocidad_crucero"))
        self.assertAlmostEqual(d.numero("factor_potencia_continua"), 49.2 / 57.6)

    def test_alcance_a_la_masa_de_vuelo_con_carga_fija(self):
        d = self.diseno
        potencia = d.numero("potencia_tramos")
        propulsiva = d.numero("masa_vuelo") * d.numero("gravedad") * d.numero("velocidad_crucero") / d.numero("producto_efectivo")
        self.assertAlmostEqual(potencia, propulsiva + d.numero("carga_fija"), delta=1)
        horas = d.numero("energia_utilizable") / potencia
        self.assertAlmostEqual(d.numero("alcance_utilizable"), d.numero("velocidad_crucero") * horas * 3.6)

    def test_densidad_estandar_a_500_m(self):
        self.assertAlmostEqual(self.diseno.numero("densidad_techo"), 1.1673, places=4)

    def test_velis_reproduce_la_derivacion_del_csv(self):
        publicado = self.fuente.numeros("Pipistrel Velis Electro (Virus SW 128)", "finura_por_eficiencia_efectiva")[0]
        self.assertAlmostEqual(self.diseno.numero("velis_producto"), publicado, delta=0.05)

    def test_cada_respaldo_apunta_a_una_fila_existente(self):
        filas = leer_filas(self.raiz / self.config["rutas"]["parametros"])
        con_respaldo = [f for f in filas if f["respaldo_csv"]]
        self.assertTrue(con_respaldo)
        for fila in con_respaldo:
            with self.subTest(ident=fila["id"]):
                self.assertIn(fila["etiqueta"], ("C", "E", "R"))
                self.fuente.fila(*fila["respaldo_csv"].split(SEPARADOR_RESPALDO))

    def test_celda_literal_sin_citas(self):
        lector = LectorCeldas(self.fuente, self.diseno, self.config["sistema_diseno"])
        entrada = {"sistema": "", "parametro": "ala fija", "formato": "literal", "requerido": "si"}
        self.assertEqual(lector.celda([entrada], True), ("ala fija", []))

    def test_ningun_derivado_guardado_como_entrada(self):
        derivados = {d.ident for d in DERIVADOS}
        entradas = {f["id"] for f in leer_filas(self.raiz / self.config["rutas"]["parametros"])}
        self.assertEqual(derivados & entradas, set())


if __name__ == "__main__":
    unittest.main()
