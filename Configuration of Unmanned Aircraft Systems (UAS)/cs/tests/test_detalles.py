"""Detalles de la bibiga: formulas con valores conocidos, masas del optimizador que suman la MTOM, holguras, sondas, compuertas,
centrado, cola en V, tren y tablas nuevas sin guiones y con macros."""
import math
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar  # noqa: E402
from core.contornos import Contornos  # noqa: E402
from core.detalles import METROS_POR_PULGADA, superficie_mando  # noqa: E402
from core.disposicion import ESQUINAS  # noqa: E402
from core.equipos import SONDA, Equipos  # noqa: E402
from core.geometria import PerfilNaca  # noqa: E402
from core.masas import SUBSISTEMAS  # noqa: E402
from output.latex import EscritorTabla, EscritorValores, LectorCeldas, leer_spec  # noqa: E402
from output.resultado import leer_resultado  # noqa: E402
from output.siglas import Siglas  # noqa: E402
from output.tres_vistas import FiguraTresVistas  # noqa: E402

TABLAS_NUEVAS = ("ficha_diseno", "geometria", "cotas", "mandos", "sondas_motor", "antenas_luces", "bodegas", "masas", "centrado")
PATRON_MACRO = re.compile(r"\\(v[A-Z][A-Za-z]*)")
GUIONES_PROHIBIDOS = ("--", "—", "–")
INTERVALO_ALERONES = (5, 10)
MASAS_DEL_OPTIMIZADOR = {"masa_ala": "masa_ala_raymer", "masa_colas": "masa_colas_raymer", "masa_botalones": "masa_botalones_raymer",
                         "masa_fuselaje": "masa_gondola_raymer", "masa_tren": "masa_tren_raymer", "masa_motor": "masa_motor",
                         "masa_paracaidas": "masa_paracaidas", "masa_bateria": "masa_bateria", "masa_vacio": "masa_vacio_calculada",
                         "masa_vuelo": "masa_vuelo", "holgura_masa": "holgura_masa"}
TOLERANCIA = 1e-9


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
        cls.elegido = leer_resultado(cls.raiz / cls.config["rutas"]["resultado_optimizacion"])["elegido"]["elegido"]

    def test_monopolos_de_cuarto_de_onda(self):
        self.assertAlmostEqual(self.v("longitud_antena_adsb"), 299792458 / (4 * 1090e6))
        self.assertAlmostEqual(self.v("longitud_antena_enlace"), 299792458 / (4 * 5060.5e6))

    def test_motor_dimensionado_a_la_masa_maxima(self):
        self.assertAlmostEqual(self.v("potencia_especifica_motor"), 4400 / 550)
        self.assertAlmostEqual(self.v("masa_motor"), self.v("potencia_pico_motor") / 8000)
        self.assertGreater(self.v("potencia_pico_motor"), 1.25 * self.v("potencia_ascenso"))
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

    def test_presupuesto_suma_la_mtom_con_las_masas_del_optimizador(self):
        masas = [self.v(m) for m in SUBSISTEMAS]
        self.assertAlmostEqual(sum(masas), 50, places=9)
        self.assertAlmostEqual(self.v("suma_masas"), self.v("masa_despegue"), places=9)
        self.assertAlmostEqual(self.v("porcentaje_suma_masas"), 100)
        for ident, masa in zip(SUBSISTEMAS, masas):
            with self.subTest(ident=ident):
                self.assertGreater(masa, 0)
        for ident, magnitud in MASAS_DEL_OPTIMIZADOR.items():
            with self.subTest(ident=ident):
                self.assertTrue(math.isclose(self.v(ident), self.elegido[magnitud], rel_tol=TOLERANCIA))

    def test_energia_y_rafaga_iguales_al_optimizador(self):
        for ident in ("energia_necesaria", "energia_utilizable", "margen_energia", "incremento_rafaga", "perdida_flaps_techo", "finura"):
            with self.subTest(ident=ident):
                self.assertTrue(math.isclose(self.v(ident), self.elegido[ident], rel_tol=TOLERANCIA))
        partes = sum(self.v(f"energia_{s}") for s in ("despegue", "ascenso", "tramos", "virajes", "descenso", "aproximacion", "reserva"))
        self.assertAlmostEqual(partes, self.v("energia_necesaria"))

    def test_holgura_de_la_helice_en_todas_las_actitudes(self):
        minima = self.v("holgura_minima_helice")
        self.assertGreaterEqual(minima, 0.23)
        self.assertGreaterEqual(self.v("holgura_helice_toque_cola"), minima)
        self.assertGreaterEqual(self.v("holgura_suelo_helice"), self.v("holgura_helice_toque_cola"))
        self.assertGreaterEqual(self.v("holgura_helice_botalon"), self.v("holgura_lateral_minima_helice"))
        self.assertLessEqual(self.v("diametro_helice"), self.v("diametro_helice_maximo"))
        self.assertAlmostEqual(self.v("diametro_helice") / METROS_POR_PULGADA, round(self.v("diametro_helice_pulgadas")))

    def test_sondas_delante_del_morro_y_fuera_de_la_estela(self):
        d_g, minimo = self.v("diametro_gondola"), self.v("adelanto_minimo_sondas")
        self.assertGreater(minimo, 3 - TOLERANCIA)
        self.assertGreater(self.v("longitud_mastil") / d_g, minimo)
        self.assertGreater(self.v("distancia_sonda_thr") / d_g, minimo)
        self.assertLess(self.v("abscisa_sonda_cinco_orificios"), self.v("abscisa_sonda_thr"))
        self.assertGreater(self.v("abscisa_helice"), 0)
        self.assertLess(self.v("induccion_helice_sonda"), self.v("induccion_maxima_sonda"))
        self.assertLessEqual(self.v("diametro_mastil"), self.v("diametro_morro"))
        sondas = [p for f in self.equipos.lateral() if f.estilo == SONDA for p in f.puntos]
        self.assertTrue(sondas)
        self.assertTrue(all(x < 0 for x, _ in sondas))

    def test_compuertas_y_cajas_caben(self):
        for ident in ("margen_bodega_bateria", "margen_bodega_carga", "separacion_bodegas", "alto_avionica"):
            with self.subTest(ident=ident):
                self.assertGreater(self.v(ident), 0)
        borde_ataque = self.v("posicion_centro_aerodinamico_ala") - self.v("posicion_centro_aerodinamico") * self.v("cuerda_raiz")
        self.assertLessEqual(self.v("fin_compuerta_avionica"), borde_ataque)
        self.assertLess(self.v("fin_compuerta_paracaidas"), self.v("abscisa_helice"))
        self.assertLessEqual(self.v("longitud_motor"), self.v("longitud_carenado_motor"))
        self.assertLess(self.v("abscisa_rueda_delantera"), self.v("abscisa_bateria") - self.v("longitud_bodega_bateria") / 2)

    def test_margen_estatico_en_las_cuatro_esquinas(self):
        margenes = [self.v(f"margen_estatico_{e}") for e in ESQUINAS]
        for margen in margenes:
            self.assertGreaterEqual(margen, self.v("margen_estatico_minimo"))
            self.assertLessEqual(margen, self.v("margen_estatico_maximo"))
        self.assertAlmostEqual(min(margenes), self.elegido["margen_estatico_menor"])
        self.assertAlmostEqual(max(margenes), self.elegido["margen_estatico_mayor"])

    def test_cola_en_v_cumple_los_volumenes_de_cola(self):
        v = self.v
        diedro = math.radians(v("diedro_cola"))
        self.assertGreaterEqual(v("superficie_proyectada_horizontal"), v("superficie_cola_horizontal"))
        self.assertGreaterEqual(v("superficie_proyectada_vertical"), v("superficie_cola_vertical"))
        self.assertAlmostEqual(v("superficie_cola_v") * math.cos(diedro) ** 2, v("superficie_cola_horizontal"))
        self.assertAlmostEqual(v("superficie_cola_v") * math.sin(diedro) ** 2, v("superficie_cola_vertical"))
        self.assertAlmostEqual(v("envergadura_panel_cola") * (v("cuerda_raiz_cola") + v("cuerda_punta_cola")), v("superficie_cola_v"))
        self.assertAlmostEqual(2 * v("envergadura_panel_cola") * math.cos(diedro), v("separacion_botalones"))

    def test_tren_con_los_criterios_de_raymer(self):
        v = self.v
        self.assertGreaterEqual(v("angulo_toque_cola"), v("angulo_cola_abajo_minimo"))
        self.assertAlmostEqual(v("angulo_vuelco_atras"), v("angulo_vuelco_atras_minimo"))
        self.assertLessEqual(v("angulo_vuelco_lateral"), v("angulo_vuelco_lateral_maximo"))
        for reparto in ("reparto_rueda_morro_delantero", "reparto_rueda_morro_trasero"):
            with self.subTest(reparto=reparto):
                self.assertGreaterEqual(v(reparto), v("reparto_rueda_morro_minimo"))
                self.assertLessEqual(v(reparto), v("reparto_rueda_morro_maximo"))

    def test_alerones_en_el_intervalo_de_sadraey(self):
        self.assertGreaterEqual(self.v("fraccion_superficie_alerones"), INTERVALO_ALERONES[0])
        self.assertLessEqual(self.v("fraccion_superficie_alerones"), INTERVALO_ALERONES[1])
        self.assertLess(self.v("fin_flap"), self.v("inicio_aleron"))
        self.assertLess(self.v("inicio_flap"), self.v("fin_flap_interior"))

    def test_tablas_nuevas_y_figura_sin_guiones_y_con_macros(self):
        valores = EscritorValores(self.diseno).texto()
        spec = leer_spec(self.raiz / self.config["rutas"]["tablas_spec"])
        siglas = Siglas.desde_archivo(self.raiz / self.config["rutas"]["siglas"], self.config["textos"]["siglas"], self.config["textos"]["siglas_nombre_propio"])
        escritor = EscritorTabla(LectorCeldas(self.fuente, self.diseno, self.config["sistema_diseno"]), self.config["textos"], siglas)
        cfg = self.config["figuras"]["tres_vistas"]
        textos = {"figura": "\n".join(FiguraTresVistas(self.diseno, self.contornos, self.equipos, cfg).cuerpo()[0]) + cfg["nota"]}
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
