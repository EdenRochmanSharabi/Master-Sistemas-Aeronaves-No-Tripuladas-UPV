"""Contrato de fuentes, latex y siglas: ninguna celda pedida puede quedar sin dato."""
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from core.fuentes import DatoAusente, FuentePrincipal, clave_bib  # noqa: E402
from output.latex import EscritorTabla, LectorCeldas, TablaConHueco  # noqa: E402
from output.siglas import Siglas  # noqa: E402

RUTA_CONFIG = Path(__file__).with_name("config_pruebas.json")
CONFIG = json.loads(RUTA_CONFIG.read_text(encoding="utf-8"))
RAIZ = (RUTA_CONFIG.parent / CONFIG["rutas"]["raiz"]).resolve()
SIN_SIGLAS = Siglas({}, CONFIG["textos"]["siglas"])
SIN_DISENO = None


def cargar():
    return FuentePrincipal.desde_archivo(RAIZ / CONFIG["rutas"]["csv_principal"], CONFIG["fuentes_retiradas"])


class ContratoTablas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fuente = cargar()
        cls.lector = LectorCeldas(cls.fuente, SIN_DISENO, CONFIG["sistema_diseno"])

    def entrada(self, fila, columna, sistema, parametro, requerido):
        return {"tabla": "t7", "fila": fila, "columna": columna, "sistema": sistema, "parametro": parametro, "formato": "num", "requerido": requerido}

    def test_requerido_ausente_es_error(self):
        with self.assertRaises(DatoAusente):
            self.lector.celda([self.entrada("meteobase", "carga", "Meteobase (Meteomatics)", "tiempo_recarga", "si")], True)

    def test_parametro_inexistente_requerido_es_error(self):
        with self.assertRaises(DatoAusente):
            self.lector.celda([self.entrada("meteobase", "carga", "CopterSonde-SWX", "no_existe", "si")], True)

    def test_ficha_con_requerido_ausente_no_se_escribe(self):
        spec = [self.entrada("meteobase", "carga", "Meteobase (Meteomatics)", "tiempo_recarga", "si"),
                self.entrada("meteobase", "masa", "Meteobase (Meteomatics)", "masa", "si")]
        with self.assertRaises(DatoAusente):
            EscritorTabla(self.lector, CONFIG["textos"], SIN_SIGLAS).texto("t7", CONFIG["tablas"]["ficha"], spec)

    def test_opcional_ausente_se_omite(self):
        lector = LectorCeldas(self.fuente, SIN_DISENO, CONFIG["sistema_diseno"])
        spec = [self.entrada("meteobase", "carga", "Meteobase (Meteomatics)", "tiempo_recarga", "no"),
                self.entrada("meteobase", "masa", "Meteobase (Meteomatics)", "masa", "si")]
        texto = EscritorTabla(lector, CONFIG["textos"], SIN_SIGLAS).texto("t7", CONFIG["tablas"]["ficha"], spec)
        fila = next(linea for linea in texto.splitlines() if linea.startswith("Meteobase &"))
        self.assertTrue(fila.startswith(r"Meteobase & masa \mbox{450}\,kg \\"), fila)
        self.assertEqual(lector.omitidos, ["Meteobase (Meteomatics)|tiempo_recarga"])

    def test_matriz_con_hueco_es_error(self):
        spec = [self.entrada("meteobase", "masa", "Meteobase (Meteomatics)", "masa", "si")]
        with self.assertRaises(TablaConHueco):
            EscritorTabla(self.lector, CONFIG["textos"], SIN_SIGLAS).texto("t7", CONFIG["tablas"]["matriz"], spec)

    def test_fila_de_fuente_retirada_no_se_lee(self):
        with self.assertRaises(DatoAusente):
            self.fuente.valor("Meteodrone SSE (Meteomatics)", "masa")
        self.assertEqual(self.fuente.valor("Meteodrone SSE (Meteomatics)", "masa_despegue_fabricante"), "1.1 (ca.)")


class DesarrolloSiglas(unittest.TestCase):
    def setUp(self):
        self.siglas = Siglas({"MOSAiC": "expedición polar", "SWX": "variante", "HR": "humedad relativa"}, "Siglas:")

    def test_primer_uso_desarrollado_una_vez(self):
        self.assertEqual(self.siglas.desarrollar("en MOSAiC y en MOSAiC"), "en expedición polar (MOSAiC) y en MOSAiC")

    def test_no_toca_nombres_compuestos_ni_ya_desarrolladas(self):
        self.assertEqual(self.siglas.desarrollar("CopterSonde-SWX"), "CopterSonde-SWX")
        self.assertEqual(self.siglas.desarrollar("humedad relativa (HR) y HR"), "humedad relativa (HR) y HR")

    def test_nota_lista_las_siglas_del_cuerpo(self):
        nota = self.siglas.completar("Viento en MOSAiC.", "fila HR & MOSAiC")
        self.assertEqual(nota, "Viento en expedición polar (MOSAiC). Siglas: HR, humedad relativa.")


class Claves(unittest.TestCase):
    def test_clave_es_sha1_de_la_url(self):
        url = "https://essd.copernicus.org/articles/13/269/2021/essd-13-269-2021.html"
        self.assertEqual(clave_bib(url), "r" + hashlib.sha1(url.encode("utf-8")).hexdigest()[:8])


if __name__ == "__main__":
    unittest.main()
