"""Tres vistas acotadas de la bibiga: cada cota lineal y angular mide el valor de su macro, macros en las tablas, contorno de la
gondola, perfiles NACA y archivo de dimensiones del modelo de Fusion igual al diseno."""
import csv
import math
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from cli import CONFIG_POR_DEFECTO, cargar  # noqa: E402
from core.contornos import Contornos  # noqa: E402
from core.equipos import Equipos  # noqa: E402
from core.geometria import PerfilNaca, contorno_gondola  # noqa: E402
from core.masas import SUBSISTEMAS  # noqa: E402
from output.latex import EscritorTabla, EscritorValores, LectorCeldas, leer_spec, nombre_macro  # noqa: E402
from output.modelo3d import COLUMNAS, DimensionesFusion  # noqa: E402
from output.siglas import Siglas  # noqa: E402
from output.tres_vistas import FiguraTresVistas  # noqa: E402

NUMERO = r"(-?[\d.e-]+)"
PATRON_COTA = re.compile(rf"\\path \({NUMERO},{NUMERO}\) to (?:node\[[^\]]*\] \{{.*?\}} )?\({NUMERO},{NUMERO}\)")
PATRON_ANGULO = re.compile(rf"\\path \([^)]*\) arc\[start angle={NUMERO}, end angle={NUMERO}, radius=[^\]]*\]")
PATRON_MACRO = re.compile(r"\\(v[A-Z][A-Za-z]*)")
TABLAS_DE_COTAS = ("cotas", "mandos", "bodegas", "sondas_motor", "centrado")
TOLERANCIA_COORDENADA = 1e-5
TOLERANCIA_ANGULO = 1e-4
BORDE_SALIDA_ABIERTO = 0.003
MUESTRAS = 100


class FiguraYTabla(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.raiz, cls.fuente, cls.diseno = cargar(CONFIG_POR_DEFECTO)
        cls.v = cls.diseno.numero
        cls.contornos = Contornos(cls.v, PerfilNaca(**cls.config["perfil_naca"]))
        cls.cfg_figura = cls.config["figuras"]["tres_vistas"]
        cls.figura = "\n".join(FiguraTresVistas(cls.diseno, cls.contornos, Equipos(cls.contornos), cls.cfg_figura).cuerpo()[0])
        cls.macros = {nombre_macro(valor.ident): valor.ident for valor in cls.diseno.todos() if re.fullmatch(r"[a-z_]+", valor.ident)}

    def _ident(self, linea):
        return self.macros[PATRON_MACRO.search(linea).group(1)]

    def test_cada_cota_mide_el_valor_de_su_macro(self):
        vistos = set()
        for linea in (lin for lin in self.figura.splitlines() if lin.startswith(r"\path")):
            ident = self._ident(linea)
            vistos.add(ident)
            with self.subTest(ident=ident):
                lineal, angular = PATRON_COTA.search(linea), PATRON_ANGULO.search(linea)
                if lineal:
                    x1, y1, x2, y2 = (float(n) for n in lineal.groups())
                    self.assertAlmostEqual(math.hypot(x2 - x1, y2 - y1), self.v(ident), delta=TOLERANCIA_COORDENADA)
                else:
                    inicio, fin = (float(n) for n in angular.groups())
                    self.assertAlmostEqual(abs(fin - inicio), self.v(ident), delta=TOLERANCIA_ANGULO)
        self.assertEqual(vistos, set(self.cfg_figura["cotas"]))

    def test_macros_de_la_figura_y_de_las_tablas_existen(self):
        valores = EscritorValores(self.diseno).texto()
        spec = leer_spec(self.raiz / self.config["rutas"]["tablas_spec"])
        siglas = Siglas.desde_archivo(self.raiz / self.config["rutas"]["siglas"], self.config["textos"]["siglas"], self.config["textos"]["siglas_nombre_propio"])
        escritor = EscritorTabla(LectorCeldas(self.fuente, self.diseno, self.config["sistema_diseno"]), self.config["textos"], siglas)
        tablas = " ".join(escritor.texto(t, self.config["tablas"][t], spec[t]) for t in TABLAS_DE_COTAS).replace("}", " ")
        for ident in self.cfg_figura["cotas"]:
            with self.subTest(ident=ident):
                self.assertIn("\\" + nombre_macro(ident) + " ", tablas)
        for macro in PATRON_MACRO.findall(self.figura + tablas):
            with self.subTest(macro=macro):
                self.assertIn(rf"\newcommand{{\{macro}}}", valores)

    def test_radio_de_la_gondola_en_morro_maximo_y_cierre(self):
        v, radio = self.v, self.v("diametro_gondola") / 2
        contorno = contorno_gondola(v)
        self.assertAlmostEqual(contorno(0), v("radio_morro_gondola") * radio)
        self.assertAlmostEqual(contorno(v("abscisa_diametro_maximo")), radio)
        self.assertAlmostEqual(contorno(v("longitud_gondola")), v("radio_cierre_gondola") * radio)
        muestras = [contorno(v("longitud_gondola") * i / MUESTRAS) for i in range(MUESTRAS + 1)]
        self.assertAlmostEqual(max(muestras), radio)
        self.assertLessEqual(max(muestras), radio)

    def test_perfiles_naca_con_el_espesor_del_diseno(self):
        simetrico = self.contornos._perfil.contorno(0, 0, self.v("espesor_cola"), 80)
        self.assertAlmostEqual(2 * max(z for _, z in simetrico), self.v("espesor_cola"), delta=0.001)
        curvado = self.contornos.perfil_ala()
        self.assertLess(math.dist(curvado[0], curvado[-1]), BORDE_SALIDA_ABIERTO)
        self.assertGreater(max(z for _, z in curvado), -min(z for _, z in curvado))

    def test_imagen_de_la_vista_3d_existe(self):
        for figura in ("vista_3d", "vista_corte"):
            reserva = self.config["figuras"][figura]["imagenes"][-1]["imagen"]
            self.assertTrue((self.raiz / self.config["rutas"]["documento"] / reserva).is_file())
            self.assertTrue(all(" " not in c["imagen"] for c in self.config["figuras"][figura]["imagenes"]))


class ArchivoDeFusion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, _, cls.fuente, cls.diseno = cargar(CONFIG_POR_DEFECTO)
        cls.filas = list(csv.DictReader(DimensionesFusion(cls.diseno, cls.fuente, cls.config["modelo3d"]).texto().splitlines()))

    def test_columnas_y_convenio_de_ejes(self):
        self.assertEqual(list(self.filas[0]), list(COLUMNAS))
        self.assertEqual(self.filas[0]["grupo"], "convenio")
        self.assertIn("x hacia atrás desde el morro", self.filas[0]["valor"])

    def test_cada_fila_es_el_valor_del_diseno(self):
        medidas = [f for f in self.filas if f["grupo"] != "convenio"]
        self.assertEqual({f["grupo"] for f in medidas}, set(self.config["modelo3d"]["grupos"]))
        for fila in medidas:
            with self.subTest(nombre=fila["nombre"]):
                valor = self.diseno.valor(fila["nombre"])
                self.assertTrue(math.isclose(float(fila["valor"]), valor.numero, rel_tol=1e-6, abs_tol=1e-9))
                self.assertEqual((fila["unidad"], fila["etiqueta"]), (valor.unidad, valor.etiqueta))
                self.assertTrue(fila["fuente"])

    def test_masas_con_posicion_y_suma_de_la_mtom(self):
        nombres = {f["nombre"] for f in self.filas}
        self.assertTrue(set(SUBSISTEMAS) <= nombres)
        for masa in ("ala", "colas", "botalones", "fuselaje", "tren", "planta", "avionica", "paracaidas", "bateria", "carga_util"):
            with self.subTest(masa=masa):
                self.assertIn(f"abscisa_masa_{masa}", nombres)
                self.assertIn(f"altura_masa_{masa}", nombres)
        self.assertAlmostEqual(sum(self.diseno.numero(m) for m in SUBSISTEMAS), self.diseno.numero("masa_despegue"), places=9)


if __name__ == "__main__":
    unittest.main()
