"""Detalles del dron real: formulas con valores conocidos, presupuesto de masas, cabida de compuertas, sondas fuera del disco y tablas nuevas."""
import math
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar  # noqa: E402
from core.contornos import Contornos  # noqa: E402
from core.detalles import abscisa_con_radio, superficie_mando  # noqa: E402
from core.equipos import PUNTA_SONDA, SONDA, Equipos  # noqa: E402
from core.geometria import PerfilNaca, radio_fuselaje  # noqa: E402
from core.masas import SUBSISTEMAS  # noqa: E402
from output.latex import EscritorTabla, EscritorValores, LectorCeldas, leer_spec  # noqa: E402
from output.siglas import Siglas  # noqa: E402
from output.tres_vistas import FiguraTresVistas  # noqa: E402

TABLAS_NUEVAS = ("mandos", "sondas_motor", "antenas_luces", "bodegas", "masas")
MAXIMO_COTAS = 24
PATRON_MACRO = re.compile(r"\\(v[A-Z][A-Za-z]*)")
GUIONES_PROHIBIDOS = ("--", "—", "–")
INTERVALO_ALERONES = (5, 10)


class FormulasConocidas(unittest.TestCase):
    def test_superficie_de_mando_trapecial(self):
        v = {"envergadura": 4, "cuerda_raiz": 1, "cuerda_punta": 0.5}.get
        self.assertAlmostEqual(superficie_mando(v, 0.25, 0, 1), 0.75)
        self.assertAlmostEqual(superficie_mando(v, 0.2, 0.5, 1), 2 * 0.2 * 2 * 0.5 * (0.75 + 0.5) / 2)


class Detalles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.raiz, cls.fuente, cls.diseno = cargar(CONFIG_POR_DEFECTO)
        cls.v = cls.diseno.numero
        cls.contornos = Contornos(cls.v, PerfilNaca(**cls.config["perfil_naca"]))
        cls.equipos = Equipos(cls.contornos)

    def test_monopolos_de_cuarto_de_onda(self):
        self.assertAlmostEqual(self.v("longitud_antena_adsb"), 299792458 / (4 * 1090e6))
        self.assertAlmostEqual(self.v("longitud_antena_enlace"), 299792458 / (4 * 5060.5e6))

    def test_motor_por_potencia_especifica(self):
        self.assertAlmostEqual(self.v("potencia_especifica_motor"), 4400 / 550)
        self.assertAlmostEqual(self.v("masa_motor"), 1.25 * self.v("potencia_ascenso") / 8000)
        self.assertAlmostEqual(self.v("diametro_motor"), 0.0814 * (self.v("masa_motor") / 0.55) ** (1 / 3))

    def test_pack_de_referencia_y_volumen_de_bateria(self):
        self.assertAlmostEqual(self.v("densidad_masica_pack"), 2.525 / (2.06 * 0.9 * 0.65))
        self.assertAlmostEqual(self.v("volumen_bateria"), self.v("masa_bateria") / self.v("densidad_masica_pack"))

    def test_paracaidas_por_velocidad_de_descenso(self):
        v = self.v
        descenso = 15 * 0.3048
        superficie = 2 * 50 * v("gravedad") / (v("densidad_nivel_mar") * 2.2 * descenso ** 2)
        self.assertAlmostEqual(v("superficie_paracaidas"), superficie)
        referencia = 22 * 0.028349523125 / (math.pi * (120 * 0.0254) ** 2 / 4)
        self.assertAlmostEqual(v("masa_dosel"), referencia * superficie)

    def test_inversa_del_morro(self):
        for x in (0.0, 0.05, 0.2, 0.5):
            with self.subTest(x=x):
                self.assertAlmostEqual(abscisa_con_radio(self.v, radio_fuselaje(self.v, x)), x, places=9)

    def test_presupuesto_suma_la_masa_de_despegue(self):
        masas = [self.v(m) for m in SUBSISTEMAS]
        self.assertAlmostEqual(sum(masas), self.v("masa_despegue"))
        self.assertAlmostEqual(self.v("suma_masas"), self.v("masa_despegue"))
        self.assertAlmostEqual(self.v("porcentaje_suma_masas"), 100)
        for ident, masa in zip(SUBSISTEMAS, masas):
            with self.subTest(ident=ident):
                self.assertGreater(masa, 0)

    def test_compuertas_y_motor_caben_en_el_fuselaje(self):
        for margen in ("margen_bodega_bateria", "margen_bodega_carga", "margen_contenedor"):
            with self.subTest(margen=margen):
                self.assertGreater(self.v(margen), 0)
        self.assertLess(self.v("diametro_motor") + 2 * self.v("holgura_radial_motor"), self.v("diametro_fuselaje"))
        self.assertGreaterEqual(self.v("abscisa_motor"), 0)

    def test_sondas_fuera_del_disco_de_la_helice(self):
        self.assertGreater(self.v("distancia_sonda_disco"), 0)
        sondas = [f for f in self.equipos.planta() + self.equipos.frontal() if f.estilo in (SONDA, PUNTA_SONDA)]
        self.assertTrue(sondas)
        for forma in sondas:
            for y, _ in forma.puntos:
                self.assertGreater(abs(y), self.v("diametro_helice") / 2)

    def test_alerones_en_el_intervalo_de_sadraey(self):
        self.assertGreaterEqual(self.v("fraccion_superficie_alerones"), INTERVALO_ALERONES[0])
        self.assertLessEqual(self.v("fraccion_superficie_alerones"), INTERVALO_ALERONES[1])
        self.assertLess(self.v("fin_flap"), self.v("inicio_aleron"))

    def test_tablas_nuevas_y_figura_sin_guiones_y_con_macros(self):
        valores = EscritorValores(self.diseno).texto()
        spec = leer_spec(self.raiz / self.config["rutas"]["tablas_spec"])
        siglas = Siglas.desde_archivo(self.raiz / self.config["rutas"]["siglas"], self.config["textos"]["siglas"], self.config["textos"]["siglas_nombre_propio"])
        escritor = EscritorTabla(LectorCeldas(self.fuente, self.diseno, self.config["sistema_diseno"]), self.config["textos"], siglas)
        cfg = self.config["figuras"]["tres_vistas"]
        figura = "\n".join(FiguraTresVistas(self.diseno, self.contornos, self.equipos, cfg).cuerpo()[0])
        self.assertLessEqual(figura.count(r"\draw[cota]"), MAXIMO_COTAS)
        textos = {"figura": figura + cfg["nota"]}
        for ident in TABLAS_NUEVAS:
            textos[ident] = escritor.texto(ident, self.config["tablas"][ident], spec[ident])
            self.assertIn(rf"\label{{tab:{ident}}}", textos[ident])
        for ident, texto in textos.items():
            with self.subTest(texto=ident):
                for guion in GUIONES_PROHIBIDOS:
                    self.assertNotIn(guion, texto)
                for macro in PATRON_MACRO.findall(texto):
                    self.assertIn(rf"\newcommand{{\{macro}}}", valores)


if __name__ == "__main__":
    unittest.main()
