"""Verificacion a posteriori del elegido: rafaga por masas, carga envolvente, sensibilidad del modelo; matriz de decision; siglas e imagenes."""
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, _verificacion, cargar_referencia  # noqa: E402
from core.matriz import ganadores, sensibilidad, totales, umbral  # noqa: E402
from core.parametros import leer_filas  # noqa: E402
from core.verificacion import Verificacion  # noqa: E402
from output.figuras import imagen_disponible  # noqa: E402
from output.optimizacion_tex import spec_de  # noqa: E402
from output.resultado import leer_resultado, reemplazar_bloques  # noqa: E402
from output.siglas import Siglas  # noqa: E402

TOLERANCIA = 1e-6


class RafagaPorMasas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config, raiz, _, referencia = cargar_referencia(CONFIG_POR_DEFECTO)
        cls.config, cls.raiz = config, raiz
        cls.verificacion, cls.problema, cls.elegido = _verificacion(config, raiz, referencia)
        cls.rafaga = cls.verificacion.rafaga_masas()
        cls.envolvente = cls.verificacion.envolvente(cls.rafaga)

    def test_a_la_mtom_reproduce_el_resultado_del_optimizador(self):
        self.assertAlmostEqual(self.rafaga["maxima"]["incremento_rafaga"], self.elegido["incremento_rafaga"], delta=TOLERANCIA)
        self.assertAlmostEqual(self.rafaga["vuelo"]["masa_despegue"], self.elegido["masa_vuelo"], delta=TOLERANCIA)

    def test_el_incremento_crece_al_bajar_la_masa_y_el_producto_no(self):
        orden = ("maxima", "vuelo", "minima")
        masas = [self.rafaga[c]["masa_despegue"] for c in orden]
        incrementos = [self.rafaga[c]["incremento_rafaga"] for c in orden]
        cargas = [self.rafaga[c]["carga_ultima_operativa"] for c in orden]
        self.assertEqual(masas, sorted(masas, reverse=True))
        self.assertEqual(incrementos, sorted(incrementos))
        self.assertEqual(cargas, sorted(cargas, reverse=True))

    def test_misma_superficie_a_otra_masa(self):
        ligero = self.verificacion.diseno_a_masa(self.rafaga["minima"]["masa_despegue"])
        pesado = self.verificacion.diseno_a_masa(self.rafaga["maxima"]["masa_despegue"])
        self.assertAlmostEqual(ligero.numero("superficie_alar"), pesado.numero("superficie_alar"), delta=TOLERANCIA)
        self.assertAlmostEqual(ligero.numero("vd_normativa"), pesado.numero("vd_normativa"), delta=TOLERANCIA)

    def test_factor_ultimo_de_diseno_es_el_mayor(self):
        mayor = max(f["factor_ultimo_operativa"] for f in self.rafaga.values())
        self.assertEqual(self.envolvente["factor_ultimo_diseno"], mayor)
        self.assertEqual(Verificacion.critica(self.rafaga), "minima")

    def test_cota_conservadora_escala_el_flector(self):
        relacion = self.envolvente["factor_ultimo_diseno"] / self.elegido["factor_ultimo_operativa"]
        self.assertAlmostEqual(self.envolvente["momento_raiz"], relacion * self.elegido["momento_raiz"], delta=1e-3 * self.envolvente["momento_raiz"])
        self.assertEqual(self.envolvente["factible"], int(self.envolvente["violacion"] == 0))


class SensibilidadDelModelo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config, raiz, _, referencia = cargar_referencia(CONFIG_POR_DEFECTO)
        verificacion, _, elegido = _verificacion(config, raiz, referencia)
        cls.elegido = elegido
        cls.filas = verificacion.sensibilidad_modelo(config["optimizacion"]["sensibilidad_modelo"], float(elegido["fraccion_bateria"]))

    def test_base_es_el_elegido(self):
        self.assertAlmostEqual(self.filas["base"]["margen_energia"], self.elegido["margen_energia"], delta=1e-3)

    def test_helice_peor_gasta_mas_y_el_peor_es_el_minimo(self):
        self.assertAlmostEqual(self.filas["rendimiento_helice_bajo"]["valor"], 0.70)
        self.assertGreater(self.filas["rendimiento_helice_bajo"]["energia_necesaria"], self.filas["base"]["energia_necesaria"])
        margenes = [f["margen_energia"] for i, f in self.filas.items() if i not in ("base", "peor")]
        self.assertEqual(self.filas["peor"]["margen_energia"], min(margenes))
        self.assertEqual(self.filas["peor"]["cumple"], int(min(margenes) >= 0))

    def test_energia_especifica_no_cambia_la_energia_necesaria(self):
        for lado in ("bajo", "alto"):
            self.assertAlmostEqual(self.filas[f"energia_especifica_{lado}"]["energia_necesaria"], self.filas["base"]["energia_necesaria"], delta=TOLERANCIA)


class MatrizYSalidas(unittest.TestCase):
    def test_totales_ponderados(self):
        filas = [{"peso": "30", "A": "1", "B": "5"}, {"peso": "10", "A": "5", "B": "1"}]
        self.assertEqual(totales(filas, ["A", "B"], "peso"), {"A": 2.0, "B": 4.0})

    def test_matriz_del_estudio(self):
        config = json.loads(CONFIG_POR_DEFECTO.read_text(encoding="utf-8"))
        raiz = (CONFIG_POR_DEFECTO.parent / config["rutas"]["raiz"]).resolve()
        resultado = totales(leer_filas(raiz / config["rutas"]["matriz_decision"]), list("ABCDE"), "peso")
        self.assertEqual({c: round(n, 2) for c, n in resultado.items()}, {"A": 3.65, "B": 3.5, "C": 3.8, "D": 2.9, "E": 2.9})

    def test_sensibilidad_y_umbral_de_la_matriz(self):
        config = json.loads(CONFIG_POR_DEFECTO.read_text(encoding="utf-8"))
        raiz = (CONFIG_POR_DEFECTO.parent / config["rutas"]["raiz"]).resolve()
        filas = leer_filas(raiz / config["rutas"]["matriz_decision"])
        casos = sensibilidad(filas, list("ABCDE"), "peso", {"bajo": 0.75, "alto": 1.25})
        ganadores = {(c["criterio"], c["factor"]): c["ganadores"] for c in casos}
        self.assertEqual(len(casos), 20)
        self.assertEqual(ganadores.pop(("C1", "bajo")), ["A", "C"])
        self.assertTrue(all(g == ["C"] for g in ganadores.values()))
        limite = umbral(filas, list("ABCDE"), "peso")
        self.assertEqual((limite["criterio"], limite["rival"]), ("C1", "A"))
        self.assertAlmostEqual(limite["peso"], 15.0)

    def test_umbral_de_empate_sencillo(self):
        filas = [{"criterio": "X", "peso": "10", "A": "1", "B": "3"}, {"criterio": "Y", "peso": "10", "A": "4", "B": "1"}]
        limite = umbral(filas, ["A", "B"], "peso")
        self.assertEqual((limite["criterio"], limite["ganador"], limite["rival"]), ("Y", "A", "B"))
        self.assertAlmostEqual(limite["peso"], 20 / 3)
        self.assertEqual(ganadores(totales([filas[0], {**filas[1], "peso": 20 / 3}], ["A", "B"], "peso")), ["A", "B"])

    def test_celda_literal(self):
        spec = spec_de({"filas": [{"id": "f", "celdas": {"a": {"literal": "0"}, "b": "", "c": "x"}}]})
        self.assertEqual([(s["formato"], s["parametro"]) for s in spec], [("literal", "0"), ("literal", ""), ("num", "x")])

    def test_reemplazar_bloques_conserva_los_demas(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "r.csv"
            with ruta.open("w", encoding="utf-8", newline="") as archivo:
                csv.writer(archivo).writerows([("bloque", "indice", "magnitud", "valor"), ("a", "1", "m", "2.5"), ("b", "1", "m", "9")])
            reemplazar_bloques(ruta, {"b": {"2": {"n": 3.0}}})
            bloques = leer_resultado(ruta)
        self.assertEqual(bloques["a"]["1"]["m"], 2.5)
        self.assertEqual(dict(bloques["b"]), {"2": {"n": 3.0}})

    def test_imagen_candidata_y_reserva(self):
        with tempfile.TemporaryDirectory() as carpeta:
            (Path(carpeta) / "reserva.png").write_bytes(b"")
            cfg = {"imagenes": [{"imagen": "nueva.png", "fuente": "N"}, {"imagen": "reserva.png", "fuente": "R"}]}
            self.assertEqual(imagen_disponible(cfg, Path(carpeta))["fuente"], "R")
            (Path(carpeta) / "nueva.png").write_bytes(b"")
            self.assertEqual(imagen_disponible(cfg, Path(carpeta))["imagen"], "nueva.png")


class SiglasEnEspanol(unittest.TestCase):
    def setUp(self):
        self.siglas = Siglas({"MTOM": "maximum take-off mass", "MAC": "mean aerodynamic chord", "C2": "command and control"}, "Siglas:",
                             {"MTOM": "masa máxima de despegue"})

    def test_lista_con_punto_y_en_espanol(self):
        nota = self.siglas.completar("Desglose y holgura", "Holgura hasta la MTOM")
        self.assertEqual(nota, r"Desglose y holgura. Siglas: MTOM, masa máxima de despegue (\emph{maximum take-off mass}).")

    def test_desarrollo_en_texto_y_no_en_subindice(self):
        self.assertEqual(self.siglas.desarrollar("la MTOM"), r"la masa máxima de despegue (MTOM, \emph{maximum take-off mass})")
        self.assertEqual(self.siglas.desarrollar("cuerda $c_{MAC}$"), "cuerda $c_{MAC}$")

    def test_excluir_identificadores_que_no_son_siglas(self):
        self.assertEqual(self.siglas.completar("Matriz.", "C2 Acceso", excluir=["C2"]), "Matriz.")


if __name__ == "__main__":
    unittest.main()
