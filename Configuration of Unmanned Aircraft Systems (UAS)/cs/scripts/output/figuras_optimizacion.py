"""Cuerpos pgfplots de las figuras de la optimizacion, leidos del CSV de resultado por bloque y magnitud."""
import sys
import time

from output.figuras import c, coordenadas

CASOS = ("actual", "elegido")


def _addplot(estilo, puntos, leyenda=None):
    lineas = [rf"\addplot[{estilo}{'' if leyenda else ', forget plot'}] coordinates {{{coordenadas(puntos)}}};"]
    return lineas + ([rf"\addlegendentry{{{leyenda}}}"] if leyenda else [])


class FigurasOptimizacion:
    """Un metodo por tipo de figura; cada uno devuelve las lineas del tikzpicture."""

    def __init__(self, bloques, opt, entradas):
        self._b, self._opt, self._entradas = bloques, opt, entradas

    def _elegido_frente(self):
        return next(p for p in self._b["frente"].values() if p["elegido"] == 1)

    def _eje(self, cfg, cuerpo, opciones=""):
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras_optimizacion.FigurasOptimizacion._eje tipo={cfg['tipo']} lineas={len(cuerpo)}", file=sys.stderr)
        color = rf"\definecolor{{{cfg['color']['nombre']}}}{{HTML}}{{{cfg['color']['html']}}}"
        return [color, r"\begin{tikzpicture}", rf"\begin{{axis}}[{cfg['eje']}{opciones}]", *cuerpo, r"\end{axis}", r"\end{tikzpicture}"]

    def pareto(self, cfg):
        energia, rafaga = self._opt["objetivos"]
        frente = sorted((p[energia], p[rafaga]) for p in self._b["frente"].values())
        cuerpo = _addplot(cfg["series"]["frente"]["estilo"], frente, cfg["series"]["frente"]["leyenda"])
        for caso in CASOS:
            punto = [(self._b[caso][caso][energia], self._b[caso][caso][rafaga])]
            cuerpo += _addplot(cfg["series"][caso]["estilo"], punto, cfg["series"][caso]["leyenda"])
        return self._eje(cfg, cuerpo)

    def convergencia(self, cfg):
        generaciones = sorted(self._b["convergencia"].items(), key=lambda par: int(par[0]))
        cuerpo = []
        for m, serie in cfg["series"].items():
            cuerpo += _addplot(serie["estilo"], [(int(g), fila[m]) for g, fila in generaciones], serie["leyenda"])
        return self._eje(cfg, cuerpo)

    def generaciones(self, cfg):
        energia, rafaga = self._opt["objetivos"]
        cuerpo = []
        for generacion, serie in cfg["series"].items():
            puntos = [(p[energia], p[rafaga]) for p in self._b["generaciones"].values() if p["generacion"] == int(generacion) and p["factible"] == 1]
            cuerpo += _addplot(serie["estilo"], puntos, serie["leyenda"].format(n=len(puntos)))
        return self._eje(cfg, cuerpo)

    def zdt(self, cfg):
        puntos = sorted((p["f1"], p["f2"]) for p in self._b["zdt_frente"].values())
        cuerpo = [rf"\addplot[{cfg['exacto']['estilo']}] {{{cfg['exacto']['expresion']}}};", rf"\addlegendentry{{{cfg['exacto']['leyenda']}}}"]
        return self._eje(cfg, cuerpo + _addplot(cfg["obtenido"]["estilo"], puntos, cfg["obtenido"]["leyenda"]))

    def _barras(self, cfg, series, extra=""):
        etiquetas = ",".join("{" + e + "}" for e in cfg["etiquetas"].values())
        cuerpo = []
        for estilo, leyenda, valores in series:
            cuerpo += _addplot(estilo, [(v, k) for k, v in enumerate(valores, start=1)], leyenda)
        return self._eje(cfg, cuerpo, f", ytick={{1,...,{len(cfg['etiquetas'])}}}, yticklabels={{{etiquetas}}}{extra}")

    def tornado(self, cfg):
        magnitud = cfg["magnitud"]
        series = [(s["estilo"], s["leyenda"], [self._b["sensibilidad"][f"{v}_{signo}"][magnitud] for v in cfg["etiquetas"]])
                  for signo, s in cfg["series"].items()]
        return self._barras(cfg, series)

    def sensibilidad_modelo(self, cfg):
        """Barras por parametro del modelo con su valor bajo y alto, de la magnitud configurada."""
        bloque = self._b["sensibilidad_modelo"]
        series = [(s["estilo"], s["leyenda"], [bloque[f"{p}_{lado}"][cfg["magnitud"]] for p in cfg["etiquetas"]]) for lado, s in cfg["series"].items()]
        menor = min(0, *(v for _, _, valores in series for v in valores))
        return self._barras(cfg, series, f", xmin={c(menor)}")

    def restricciones(self, cfg):
        elegido = self._elegido_frente()
        return self._barras(cfg, [(cfg["estilo"], None, [elegido[r] for r in cfg["etiquetas"]])])

    def desglose(self, cfg):
        series = [(s["estilo"], s["leyenda"], [self._b[caso][caso][m] for m in cfg["etiquetas"]]) for caso, s in cfg["series"].items()]
        return self._barras(cfg, series)

    def polar(self, cfg):
        cuerpo = []
        for caso, serie in cfg["series"].items():
            filas = sorted((p for p in self._b["polar"].values() if p["caso"] == caso), key=lambda p: p["velocidad"])
            cuerpo += _addplot(serie["estilo"], [(p["velocidad"], p["finura"]) for p in filas], serie["leyenda"])
            medida = self._b[caso][caso]
            cuerpo += _addplot(serie["marca"], [(medida["velocidad_crucero"], medida["finura"])])
        return self._eje(cfg, cuerpo)

    def paralelas(self, cfg):
        """Cada diseno del frente como polilinea entre ejes normalizados: variables por sus cotas y objetivos entre su minimo y maximo."""
        frente = list(self._b["frente"].values())
        escalas = {}
        for m in cfg["etiquetas"]:
            if f"{m}_minimo" in self._entradas:
                escalas[m] = (self._entradas[f"{m}_minimo"].numero, self._entradas[f"{m}_maximo"].numero)
            else:
                escalas[m] = (min(p[m] for p in frente), max(p[m] for p in frente))
        polilinea = lambda p: [(k, (p[m] - escalas[m][0]) / ((escalas[m][1] - escalas[m][0]) or 1)) for k, m in enumerate(cfg["etiquetas"], start=1)]
        cuerpo = []
        for i, p in enumerate(q for q in frente if q["elegido"] != 1):
            cuerpo += _addplot(cfg["frente"]["estilo"], polilinea(p), cfg["frente"]["leyenda"] if i == 0 else None)
        cuerpo += _addplot(cfg["elegido"]["estilo"], polilinea(self._elegido_frente()), cfg["elegido"]["leyenda"])
        etiquetas = ",".join("{" + e + "}" for e in cfg["etiquetas"].values())
        return self._eje(cfg, cuerpo, f", xtick={{1,...,{len(cfg['etiquetas'])}}}, xticklabels={{{etiquetas}}}, xmin=0.7, xmax={c(len(cfg['etiquetas']) + 0.3)}")
