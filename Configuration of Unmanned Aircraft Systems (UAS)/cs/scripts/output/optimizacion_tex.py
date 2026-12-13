"""Salidas LaTeX de la optimizacion leidas del CSV de resultado: macros, tablas y figuras del frente y de la convergencia."""
import sys
import time

from core.parametros import ETIQUETA_DERIVADO, Diseno, Valor
from output.figuras import EscritorFigura, coordenadas
from output.latex import EscritorTabla, EscritorValores, LectorCeldas, claves_diseno

CASOS = ("actual", "elegido")
LITERAL = "literal"


def _valor(ident, numero, formato, explicacion):
    respaldos = frozenset([formato["respaldo"]] if formato.get("respaldo") else [])
    return Valor(ident, float(numero), formato.get("unidad", ""), ETIQUETA_DERIVADO, formato["decimales"], explicacion, respaldos)


class ValoresOptimizacion:
    """Valores (D) del resultado por nombre: magnitudes de cada caso, cifras globales y filas de ZDT1."""

    def __init__(self, bloques, config):
        self._b, self._c = bloques, config

    def casos(self):
        return {f"opt_{m}_{caso}": _valor(f"opt_{m}_{caso}", self._b[caso][caso][m], f, f"{m} del diseno {caso} (resultado_optimizacion.csv)")
                for caso in CASOS for m, f in self._c["magnitudes"].items()}

    def globales(self):
        return {g["id"]: _valor(g["id"], self._b[g["bloque"]][g["indice"]][g["magnitud"]], g, f"{g['bloque']} {g['indice']} {g['magnitud']}")
                for g in self._c["globales"]}

    def zdt(self):
        formatos = self._c["tabla_zdt"]["formatos"]
        return {f"opt_zdt_{m}_{indice}": _valor(f"opt_zdt_{m}_{indice}", fila[m], formatos[m], f"ZDT1 {indice} {m}")
                for indice, fila in self._b["zdt"].items() if all(m in fila for m in formatos) for m in formatos}


def spec_de(tabla):
    """Filas de especificacion (como tablas_spec.csv) a partir de las celdas compactas de cada fila."""
    spec = []
    for fila in tabla["filas"]:
        for columna, idents in fila["celdas"].items():
            for ident in idents if isinstance(idents, list) else [idents]:
                formato = LITERAL if ident == "" else "num"
                spec.append({"fila": fila["id"], "columna": columna, "sistema": "" if formato == LITERAL else "diseno", "parametro": ident,
                             "formato": formato, "requerido": "si"})
    return spec


class SalidasOptimizacion:
    """Escribe las macros (anadidas a valores.tex), las tablas y las figuras de la optimizacion."""

    def __init__(self, raiz, config, fuente, entradas, bloques, siglas):
        self._raiz, self._config, self._fuente, self._siglas = raiz, config, fuente, siglas
        self._opt = config["optimizacion"]
        self._bloques = bloques
        valores = ValoresOptimizacion(bloques, self._opt)
        self._macros = {**valores.casos(), **valores.globales()}
        self._diseno = Diseno({**entradas, **self._macros, **valores.zdt()}, ())

    def _escribir(self, relativa, texto, modo="w"):
        ruta = self._raiz / relativa
        with ruta.open(modo, encoding="utf-8") as archivo:
            archivo.write(texto)
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion_tex.SalidasOptimizacion._escribir ruta={relativa} modo={modo} lineas={texto.count(chr(10))}", file=sys.stderr)
        return {"ruta": relativa, "lineas": texto.count("\n")}

    def macros(self):
        texto = EscritorValores(Diseno(self._macros, ())).texto()
        return {**self._escribir(self._config["rutas"]["valores"], texto, "a"), "macros": texto.count(r"\newcommand")}

    def _tabla_zdt(self):
        cfg = self._opt["tabla_zdt"]
        indices = sorted((i for i in self._bloques["zdt"] if i.isdigit()), key=int) + ["mediana"]
        filas = [{"id": i, "titulo": cfg["titulo_mediana"] if i == "mediana" else cfg["titulo_semilla"].format(s=i), "separador": i == "mediana",
                  "celdas": {m: f"opt_zdt_{m}_{i}" for m in cfg["formatos"]}} for i in indices]
        return {**cfg, "filas": [*filas, *cfg["filas_extra"]]}

    def tablas(self):
        lector = LectorCeldas(self._fuente, self._diseno, "diseno")
        escritor = EscritorTabla(lector, self._config["textos"], self._siglas)
        tablas = {**self._opt["tablas"], "opt_zdt": self._tabla_zdt()}
        escritos = []
        for ident, cfg in tablas.items():
            texto = escritor.texto(ident, cfg, spec_de(cfg))
            escritos.append(self._escribir(f"{self._config['rutas']['tablas']}/{ident}.tex", texto))
        return escritos

    def _pareto(self, cfg):
        energia, rafaga = self._opt["objetivos"]
        frente = sorted((p[energia], p[rafaga]) for p in self._bloques["frente"].values())
        puntos = {caso: [(self._bloques[caso][caso][energia], self._bloques[caso][caso][rafaga])] for caso in CASOS}
        series = [(cfg["series"]["frente"], frente), *((cfg["series"][caso], puntos[caso]) for caso in CASOS)]
        return self._ejes(cfg, series)

    def _convergencia(self, cfg):
        generaciones = sorted(self._bloques["convergencia"].items(), key=lambda par: int(par[0]))
        series = [(cfg["series"][m], [(int(g), fila[m]) for g, fila in generaciones]) for m in cfg["series"]]
        return self._ejes(cfg, series)

    @staticmethod
    def _ejes(cfg, series):
        lineas = [rf"\definecolor{{{cfg['color']['nombre']}}}{{HTML}}{{{cfg['color']['html']}}}", r"\begin{tikzpicture}", rf"\begin{{axis}}[{cfg['eje']}]"]
        for serie, puntos in series:
            lineas += [rf"\addplot[{serie['estilo']}] coordinates {{{coordenadas(puntos)}}};", rf"\addlegendentry{{{serie['leyenda']}}}"]
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion_tex.SalidasOptimizacion._ejes series={len(series)} puntos={sum(len(p) for _, p in series)}", file=sys.stderr)
        return lineas + [r"\end{axis}", r"\end{tikzpicture}"]

    def figuras(self):
        escritor = EscritorFigura(self._config["textos"], self._siglas)
        escritos = []
        for ident, cfg in self._opt["figuras"].items():
            cuerpo = getattr(self, f"_{cfg['tipo']}")(cfg)
            texto = escritor.texto(ident, cfg, cuerpo, claves_diseno(self._fuente, self._diseno, cfg["citas"]))
            escritos.append(self._escribir(f"{self._config['rutas']['figuras']}/{ident}.tex", texto))
        return escritos

    def ejecutar(self):
        return [self.macros(), *self.tablas(), *self.figuras()]
