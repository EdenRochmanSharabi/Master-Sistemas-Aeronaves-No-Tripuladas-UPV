"""Salidas LaTeX de la optimizacion leidas del CSV de resultado: macros, tablas y figuras."""
import sys
import time

from core.parametros import ETIQUETA_DERIVADO, Diseno, Valor
from output.figuras import EscritorFigura
from output.figuras_optimizacion import FigurasOptimizacion
from output.latex import EscritorTabla, EscritorValores, LectorCeldas, claves_diseno
from output.matriz_tex import MatrizDecision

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

    def verificacion(self):
        """Comprobaciones a posteriori del elegido (rafaga por masas, envolvente, restricciones, sensibilidad del modelo)."""
        valores = {}
        for bloque, formatos in self._c["bloques_verificacion"].items():
            for indice, fila in self._b[bloque].items():
                for m, f in formatos.items():
                    if m in fila:
                        ident = f"opt_{bloque}_{indice}_{m}"
                        formato = {**f, "decimales": f.get("por_indice", {}).get(indice, f["decimales"])}
                        valores[ident] = _valor(ident, fila[m], formato, f"{bloque} {indice} {m} (verificacion a posteriori del elegido)")
        print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion_tex.ValoresOptimizacion.verificacion valores={len(valores)}", file=sys.stderr)
        return valores


def spec_de(tabla):
    """Filas de especificacion (como tablas_spec.csv) a partir de las celdas compactas; "" o {"literal": texto} son literales."""
    spec = []
    for fila in tabla["filas"]:
        for columna, idents in fila["celdas"].items():
            for ident in idents if isinstance(idents, list) else [idents]:
                literal = ident.get("literal") if isinstance(ident, dict) else ("" if ident == "" else None)
                formato = "num" if literal is None else LITERAL
                spec.append({"fila": fila["id"], "columna": columna, "sistema": "" if formato == LITERAL else "diseno",
                             "parametro": ident if literal is None else literal, "formato": formato, "requerido": "si"})
    return spec


class SalidasOptimizacion:
    """Escribe las macros (anadidas a valores.tex), las tablas y las figuras de la optimizacion."""

    def __init__(self, raiz, config, fuente, entradas, bloques, siglas, matriz):
        """matriz: filas de matriz_decision.csv."""
        self._raiz, self._config, self._fuente, self._siglas = raiz, config, fuente, siglas
        self._opt = config["optimizacion"]
        self._bloques, self._entradas = bloques, entradas
        valores = ValoresOptimizacion(bloques, self._opt)
        self._matriz = MatrizDecision(matriz, self._opt["matriz_decision"])
        self._macros = {**valores.casos(), **valores.globales(), **valores.verificacion(), **self._matriz.macros()}
        self._diseno = Diseno({**entradas, **self._macros, **valores.zdt(), **self._matriz.valores()}, ())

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

    def _con_veredicto(self, cfg):
        """Nota con cada marca sustituida por el texto que corresponde a su indicador (0 o 1) del resultado."""
        nota = cfg.get("nota", "")
        for v in cfg.get("veredictos", []):
            indicador = str(int(self._bloques[v["bloque"]][v["indice"]][v["magnitud"]]))
            print(f"{time.strftime('%H:%M:%S')} [devlog] optimizacion_tex.SalidasOptimizacion._con_veredicto magnitud={v['magnitud']} indicador={indicador}", file=sys.stderr)
            nota = nota.replace(v["marca"], v["textos"][indicador])
        return {**cfg, "nota": nota}

    def tablas(self):
        lector = LectorCeldas(self._fuente, self._diseno, "diseno")
        escritor = EscritorTabla(lector, self._config["textos"], self._siglas)
        tablas = {**self._opt["tablas"], "opt_zdt": self._tabla_zdt(), "matriz_decision": self._matriz.tabla()}
        escritos = []
        for ident, cfg in tablas.items():
            cfg = self._con_veredicto(cfg)
            texto = escritor.texto(ident, cfg, spec_de(cfg))
            escritos.append(self._escribir(f"{self._config['rutas']['tablas']}/{ident}.tex", texto))
        return escritos

    def figuras(self):
        escritor = EscritorFigura(self._config["textos"], self._siglas)
        figuras = FigurasOptimizacion(self._bloques, self._opt, self._entradas)
        escritos = []
        for ident, cfg in self._opt["figuras"].items():
            cuerpo = getattr(figuras, cfg["tipo"])(cfg)
            texto = escritor.texto(ident, cfg, cuerpo, claves_diseno(self._fuente, self._diseno, cfg["citas"]))
            escritos.append(self._escribir(f"{self._config['rutas']['figuras']}/{ident}.tex", texto))
        return escritos

    def ejecutar(self):
        return [self.macros(), *self.tablas(), *self.figuras()]
