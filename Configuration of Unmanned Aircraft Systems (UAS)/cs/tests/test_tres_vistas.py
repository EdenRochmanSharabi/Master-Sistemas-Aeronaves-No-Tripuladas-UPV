"""Tres vistas acotadas: parametros de escenario del modelo 3D, proporciones, forma del fuselaje frente al STL y cotas frente a sus macros."""
import math
import re
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar  # noqa: E402
from core.contornos import Contornos  # noqa: E402
from core.equipos import Equipos  # noqa: E402
from core.geometria import PerfilNaca, radio_fuselaje  # noqa: E402
from output.latex import EscritorTabla, EscritorValores, LectorCeldas, leer_spec, nombre_macro  # noqa: E402
from output.siglas import Siglas  # noqa: E402
from output.tres_vistas import FiguraTresVistas  # noqa: E402

VALORES_LEEME = {"espesor_perfil": 0.12, "relacion_diametro_longitud": 0.10, "posicion_diametro_maximo": 0.30,
                 "relacion_helice_envergadura": 0.15, "altura_ala_relativa": 0.75, "relacion_via_longitud": 0.25,
                 "relacion_rueda_longitud": 0.025, "radio_morro_relativo": 0.25, "radio_cola_relativo": 0.12,
                 "posicion_rueda_delantera": 0.15, "fraccion_tren_principal": 0.5, "holgura_suelo_helice": 0.05,
                 "semicuerda_pala_relativa": 0.07, "curvatura_perfil_ala": 0.02, "posicion_curvatura_perfil_ala": 0.40}
PATRON_COTA = re.compile(r"\\draw\[cota\] \(([^,]+),([^)]+)\) to (?:node\[[^\]]*\] \{.*?\} )?\(([^,]+),([^)]+)\)")
PATRON_MACRO = re.compile(r"\\(v[A-Za-z]+)")
ABSCISAS_STL = (0.05, 0.2, 0.3, 0.5, 0.65, 0.75, 0.825)
TOLERANCIA_STL = 0.0015
TOLERANCIA_COORDENADA = 1e-5
BORDE_SALIDA_ABIERTO = 0.003
SEMIANCHO_CORTE = 0.005
BYTES_CABECERA_STL, BYTES_TRIANGULO_STL = 80, 50


def perfil_stl(ruta):
    """Radio relativo del fuselaje en el STL (mayor |z| junto al plano de simetria) en abscisas sin ala, deriva ni tren."""
    datos = ruta.read_bytes()
    total = struct.unpack_from("<I", datos, BYTES_CABECERA_STL)[0]
    puntos = []
    for i in range(total):
        valores = struct.unpack_from("<12f", datos, BYTES_CABECERA_STL + 4 + i * BYTES_TRIANGULO_STL)
        puntos += [valores[3 + 3 * k:6 + 3 * k] for k in range(3)]
    longitud = max(p[0] for p in puntos)
    radios = {}
    for x in ABSCISAS_STL:
        cerca = [p for p in puntos if abs(p[0] / longitud - x) < SEMIANCHO_CORTE and abs(p[1] / longitud) < SEMIANCHO_CORTE * 2]
        radios[x] = max(abs(p[2]) for p in cerca) / longitud
    return radios


class FiguraYTabla(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.raiz, cls.fuente, cls.diseno = cargar(CONFIG_POR_DEFECTO)
        cls.v = cls.diseno.numero
        cls.contornos = Contornos(cls.v, PerfilNaca(**cls.config["perfil_naca"]))
        cls.cfg_figura = cls.config["figuras"]["tres_vistas"]
        cls.figura = "\n".join(FiguraTresVistas(cls.diseno, cls.contornos, Equipos(cls.contornos), cls.cfg_figura).cuerpo()[0])

    def test_parametros_de_escenario_iguales_al_modelo_de_fusion(self):
        for ident, esperado in VALORES_LEEME.items():
            with self.subTest(ident=ident):
                self.assertEqual(self.diseno.valor(ident).numero, esperado)
                self.assertEqual(self.diseno.valor(ident).etiqueta, "E")

    def test_proporciones(self):
        v = self.v
        self.assertAlmostEqual(v("diametro_fuselaje"), 0.10 * v("longitud_total"))
        self.assertAlmostEqual(v("diametro_helice"), 0.15 * v("envergadura"))
        self.assertAlmostEqual(v("altura_ala"), 0.75 * v("diametro_fuselaje") / 2)
        self.assertAlmostEqual(v("via_tren"), 0.25 * v("longitud_total"))
        self.assertAlmostEqual(v("radio_rueda"), 0.025 * v("longitud_total"))
        self.assertAlmostEqual(v("espesor_raiz"), 0.12 * v("cuerda_raiz"))
        self.assertAlmostEqual(v("posicion_centro_aerodinamico_ala") + v("brazo_cola") + 0.75 * v("cuerda_cola_vertical"), v("longitud_total"))
        self.assertAlmostEqual(v("altura_total"), v("altura_cola_vertical") + v("diametro_helice") / 2 + 0.05)
        self.assertAlmostEqual(self.contornos.cuerda(v("estacion_cuerda_media")), v("cuerda_media"))

    def test_radio_del_fuselaje_en_morro_maximo_y_cola(self):
        v, radio = self.v, self.v("diametro_fuselaje") / 2
        self.assertAlmostEqual(radio_fuselaje(v, 0), 0.25 * radio)
        self.assertAlmostEqual(radio_fuselaje(v, v("abscisa_diametro_maximo")), radio)
        self.assertAlmostEqual(radio_fuselaje(v, v("longitud_total")), 0.12 * radio)
        muestras = [radio_fuselaje(v, v("longitud_total") * i / 100) for i in range(101)]
        self.assertAlmostEqual(max(muestras), radio)
        self.assertLessEqual(max(muestras), radio)

    def test_radio_del_fuselaje_igual_al_del_stl_de_fusion(self):
        longitud = self.v("longitud_total")
        for x, medido in perfil_stl(self.raiz / self.config["rutas"]["modelo_stl"]).items():
            with self.subTest(x=x):
                self.assertAlmostEqual(radio_fuselaje(self.v, x * longitud) / longitud, medido, delta=TOLERANCIA_STL)

    def test_perfiles_naca_con_el_espesor_de_escenario(self):
        simetrico = self.contornos._perfil.contorno(0, 0, 0.12, 80)
        self.assertAlmostEqual(2 * max(z for _, z in simetrico), 0.12, delta=0.001)
        curvado = self.contornos.perfil_ala()
        self.assertLess(math.dist(curvado[0], curvado[-1]), BORDE_SALIDA_ABIERTO)
        self.assertGreater(max(z for _, z in curvado), -min(z for _, z in curvado))

    def test_cada_cota_mide_el_valor_de_su_macro(self):
        macros = {nombre_macro(valor.ident): valor.ident for valor in self.diseno.todos()}
        cotas = [linea for linea in self.figura.splitlines() if r"\draw[cota]" in linea]
        self.assertEqual(len(cotas), len(self.cfg_figura["cotas"]))
        vistos = set()
        for linea in cotas:
            x1, y1, x2, y2 = (float(n) for n in PATRON_COTA.search(linea).groups())
            ident = macros[PATRON_MACRO.search(linea).group(1)]
            vistos.add(ident)
            with self.subTest(ident=ident):
                self.assertAlmostEqual(math.hypot(x2 - x1, y2 - y1), self.v(ident), delta=TOLERANCIA_COORDENADA)
        self.assertEqual(vistos, set(self.cfg_figura["cotas"]))

    def test_macros_de_la_figura_y_de_la_tabla_existen(self):
        valores = EscritorValores(self.diseno).texto()
        spec = leer_spec(self.raiz / self.config["rutas"]["tablas_spec"])
        siglas = Siglas.desde_archivo(self.raiz / self.config["rutas"]["siglas"], self.config["textos"]["siglas"], self.config["textos"]["siglas_nombre_propio"])
        lector = LectorCeldas(self.fuente, self.diseno, self.config["sistema_diseno"])
        tabla = EscritorTabla(lector, self.config["textos"], siglas).texto("cotas", self.config["tablas"]["cotas"], spec["cotas"])
        self.assertIn(r"\label{tab:cotas}", tabla)
        for ident in self.cfg_figura["cotas"]:
            with self.subTest(ident=ident):
                self.assertIn("\\" + nombre_macro(ident) + " ", tabla.replace("}", " "))
        for macro in PATRON_MACRO.findall(self.figura + tabla):
            with self.subTest(macro=macro):
                self.assertIn(rf"\newcommand{{\{macro}}}", valores)

    def test_imagen_de_la_vista_3d_existe(self):
        imagen = self.config["figuras"]["vista_3d"]["imagen"]
        self.assertTrue((self.raiz / self.config["rutas"]["documento"] / imagen).is_file())
        self.assertNotIn(" ", imagen)


if __name__ == "__main__":
    unittest.main()
