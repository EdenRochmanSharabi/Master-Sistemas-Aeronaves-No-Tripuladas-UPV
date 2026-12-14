"""Formato LaTeX de numeros y celdas, macros de valores y tablas leidas por (sistema, parametro)."""
import csv
import re
import sys
import time
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

from core.fuentes import GRAMOS_POR_KG, PATRON_NUMERO, SEPARADOR_RESPALDO, DatoAusente

KMH_POR_MS = 3.6
DECIMALES_KMH = 1
DECIMALES_GRAMOS_A_KG = 3
PREFIJO_MACRO = "v"
PATRON_MACRO = re.compile(r"[A-Za-z]+")
PATRON_IDENT = re.compile(r"[a-z_]+")
PATRON_PARENTESIS = re.compile(r"\s*\([^)]*\)")
PATRON_PUNTO_DECIMAL = re.compile(r"(\d)\.(\d)")
SIMBOLOS = (("<=", r"$\leq$"), (">=", r"$\geq$"), ("+-", r"$\pm$"), ("<", r"$<$"), (">", r"$>$"),
            ("~", r"$\sim$"), ("%", r"\%"), ("_", r"\_"), ("&", r"\&"), (" x ", r"\,$\times$\,"), ("; ", ", "))
SEPARADOR_RANGO = "-"
SEPARADOR_ALTERNATIVAS = " / "
FORMATOS_RANGO = ["min", "max"]
FORMATO_FICHA = "ficha"
FORMATO_LITERAL = "literal"
FORMATO_MACRO = "macro"
FORMATO_ETIQUETA = "etiqueta"
SEPARADOR_FICHA = "; "
REQUERIDO = "si"


def numero_tex(numero, decimales):
    texto = str(Decimal(repr(numero)).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP))
    texto = texto.replace(".", "{,}")
    return texto.replace("-", "$-$", 1) if texto.startswith("-") else texto


def texto_tex(texto):
    texto = PATRON_PUNTO_DECIMAL.sub(r"\1,\2", texto)
    for simbolo, tex in SIMBOLOS:
        texto = texto.replace(simbolo, tex)
    return texto


def general_tex(numero):
    return f"{numero:g}".replace(".", ",")


def nombre_macro(ident):
    nombre = PREFIJO_MACRO + "".join(parte.capitalize() for parte in ident.split("_"))
    if not PATRON_MACRO.fullmatch(nombre):
        raise ValueError(f"el identificador {ident} no da una macro de solo letras: {nombre}")
    return nombre


def claves_diseno(fuente, diseno, idents):
    respaldos = sorted(set().union(*(diseno.valor(i).respaldos for i in idents)))
    return [c for r in respaldos for c in fuente.claves(*r.split(SEPARADOR_RESPALDO))]


def citas(claves):
    unicas = list(dict.fromkeys(claves))
    return r"\citep{" + ",".join(unicas) + "}"


class EscritorValores:
    """Escribe valores.tex: una macro por valor de diseno (entradas y derivados)."""

    def __init__(self, diseno):
        self._diseno = diseno

    def texto(self):
        lineas = []
        for valor in self._diseno.todos():
            if not PATRON_IDENT.fullmatch(valor.ident):
                print(f"{time.strftime('%H:%M:%S')} [devlog] latex.EscritorValores.texto sin_macro ident={valor.ident}", file=sys.stderr)
                continue
            origen = valor.explicacion if valor.etiqueta == "D" else "; ".join(sorted(valor.respaldos)) or valor.explicacion
            lineas.append(f"\\newcommand{{\\{nombre_macro(valor.ident)}}}{{{numero_tex(valor.numero, valor.decimales)}}}% {valor.unidad} ({valor.etiqueta}) {origen}")
        print(f"{time.strftime('%H:%M:%S')} [devlog] latex.EscritorValores.texto macros={len(lineas)}", file=sys.stderr)
        return "\n".join(lineas) + "\n"


class LectorCeldas:
    """Convierte las filas de tablas_spec de una celda en texto LaTeX y claves de cita."""

    def __init__(self, fuente, diseno, sistema_diseno):
        self._fuente = fuente
        self._diseno = diseno
        self._sistema_diseno = sistema_diseno
        self.omitidos = []

    def _parte_diseno(self, parametro, formato, marcar):
        valor = self._diseno.valor(parametro)
        if formato == FORMATO_ETIQUETA:
            return f"({valor.etiqueta})", "", []
        if formato == FORMATO_MACRO:
            texto = "\\" + nombre_macro(parametro)
        elif formato == "g_a_kg":
            texto = numero_tex(valor.numero / GRAMOS_POR_KG, valor.decimales + DECIMALES_GRAMOS_A_KG)
        else:
            texto = numero_tex(valor.numero, valor.decimales)
        marca = rf"\textsuperscript{{({valor.etiqueta})}}" if marcar else ""
        return texto, marca, claves_diseno(self._fuente, self._diseno, [parametro])

    def _parte_csv(self, sistema, parametro, formato):
        bruto = self._fuente.valor(sistema, parametro)
        primero = PATRON_NUMERO.search(bruto)
        if formato == "celda":
            texto = texto_tex(PATRON_PARENTESIS.sub("", bruto).strip())
        elif primero is None:
            raise ValueError(f"la celda {sistema} | {parametro} no tiene numero para el formato {formato}")
        elif formato == "inverso":
            texto = general_tex(1 / float(primero.group()))
        elif formato == "ultimo":
            texto = texto_tex(PATRON_NUMERO.findall(bruto)[-1])
        elif formato == "kmh_a_ms":
            texto = general_tex(round(float(primero.group()) / KMH_POR_MS, DECIMALES_KMH))
        else:
            texto = texto_tex(primero.group())
        return texto, "", self._fuente.claves(sistema, parametro)

    def _parte(self, entrada, marcar):
        if entrada["formato"] == FORMATO_LITERAL:
            return entrada["parametro"], "", []
        if entrada["sistema"] == self._sistema_diseno:
            return self._parte_diseno(entrada["parametro"], entrada["formato"], marcar)
        return self._parte_csv(entrada["sistema"], entrada["parametro"], entrada["formato"])

    def claves(self, idents):
        """Claves de cita de los respaldos de valores del diseno dados por nombre."""
        return claves_diseno(self._fuente, self._diseno, idents)

    def celda(self, entradas, marcar):
        """Texto y claves de una celda; None si solo pedia elementos opcionales ausentes."""
        partes, marcas, formatos, claves = [], [], [], []
        for entrada in entradas:
            try:
                texto, marca, nuevas = self._parte(entrada, marcar)
            except DatoAusente:
                if entrada["requerido"] == REQUERIDO:
                    raise
                print(f"{time.strftime('%H:%M:%S')} [devlog] latex.LectorCeldas.celda opcional_ausente sistema={entrada['sistema']!r} parametro={entrada['parametro']!r}", file=sys.stderr)
                self.omitidos.append(f"{entrada['sistema']}{SEPARADOR_RESPALDO}{entrada['parametro']}")
                continue
            partes.append(texto)
            marcas.append(marca)
            formatos.append(entrada["formato"])
            claves.extend(nuevas)
        if not partes:
            return None
        if formatos == FORMATOS_RANGO:
            marca = marcas[-1] if len(set(marcas)) == 1 else ""
            unidas = SEPARADOR_RANGO.join(p if marca else p + m for p, m in zip(partes, marcas))
            return rf"\mbox{{{unidas}{marca}}}", claves
        cajas = [p + m if f == FORMATO_LITERAL else rf"\mbox{{{p}{m}}}" for p, m, f in zip(partes, marcas, formatos)]
        return SEPARADOR_ALTERNATIVAS.join(cajas), claves


class TablaConHueco(ValueError):
    """Una celda de una tabla en matriz o una fila de una ficha quedaria vacia."""


class EscritorTabla:
    """Escribe un entorno table completo con booktabs, en matriz o en ficha (una fila por sistema)."""

    def __init__(self, lector, textos, siglas):
        self._lector = lector
        self._textos = textos
        self._siglas = siglas

    def _matriz(self, ident, config, celdas):
        cuerpo, claves = [], []
        for fila in config["filas"]:
            if fila.get("separador"):
                cuerpo.append(r"\midrule")
            valores = []
            for columna in config["columnas"]:
                resultado = self._lector.celda(celdas.pop((fila["id"], columna["id"]), []), config["marcar_etiquetas"])
                if resultado is None:
                    print(f"{time.strftime('%H:%M:%S')} [devlog] latex.EscritorTabla._matriz hueco tabla={ident} fila={fila['id']} columna={columna['id']}", file=sys.stderr)
                    raise TablaConHueco(f"{ident}: celda vacia en {fila['id']} / {columna['id']}")
                valores.append(resultado[0])
                claves.extend(resultado[1])
            cuerpo.append(" & ".join([fila["titulo"], *valores]) + r" \\")
        return cuerpo, claves

    def _ficha(self, ident, config, celdas):
        cuerpo, claves = [], []
        for fila in config["filas"]:
            if fila.get("separador"):
                cuerpo.append(r"\midrule")
            datos = []
            for elemento in config["elementos"]:
                resultado = self._lector.celda(celdas.pop((fila["id"], elemento["id"]), []), config["marcar_etiquetas"])
                if resultado is None:
                    continue
                unidad = rf"\,{elemento['unidad']}" if elemento.get("unidad") else ""
                datos.append(f"{elemento['etiqueta']} {resultado[0]}{unidad}")
                claves.extend(resultado[1])
            if not datos:
                print(f"{time.strftime('%H:%M:%S')} [devlog] latex.EscritorTabla._ficha fila_vacia tabla={ident} fila={fila['id']}", file=sys.stderr)
                raise TablaConHueco(f"{ident}: la fila {fila['id']} no tiene ningun dato")
            cuerpo.append(f"{fila['titulo']} & {SEPARADOR_FICHA.join(datos)}" + r" \\ \addlinespace[2pt]")
        return cuerpo, claves

    def texto(self, ident, config, filas_spec):
        celdas = defaultdict(list)
        for fila in filas_spec:
            celdas[(fila["fila"], fila["columna"])].append(fila)
        construir = self._ficha if config.get("formato") == FORMATO_FICHA else self._matriz
        cuerpo, claves = construir(ident, config, celdas)
        claves += self._lector.claves(config.get("citas", []))
        if celdas:
            print(f"{time.strftime('%H:%M:%S')} [devlog] latex.EscritorTabla.texto huerfanas={len(celdas)} tabla={ident}", file=sys.stderr)
            raise ValueError(f"celdas de {ident} sin fila o columna en la configuracion: {sorted(celdas)}")
        print(f"{time.strftime('%H:%M:%S')} [devlog] latex.EscritorTabla.texto tabla={ident} filas={len(config['filas'])} claves={len(set(claves))}", file=sys.stderr)
        cabecera = " & ".join([config["cabecera_filas"], *(c["titulo"] for c in config["columnas"])]) + r" \\"
        nota = self._siglas.completar(config.get("nota", ""), "\n".join([cabecera, *cuerpo]), excluir=config.get("sin_siglas", ()))
        pie = " ".join(filter(None, [nota, self._textos["fuente"], citas(claves) + "."]))
        return "\n".join([
            r"\begin{table}[tbp]", r"\centering", rf"\caption{{{self._siglas.desarrollar(config['titulo'])}}}", rf"\label{{tab:{ident}}}",
            config["tamano"], rf"\begin{{tabularx}}{{\linewidth}}{{{config['columnas_tex']}}}", r"\toprule", cabecera, r"\midrule",
            *cuerpo, r"\bottomrule", r"\end{tabularx}", r"\par\smallskip", rf"{{\footnotesize\raggedright {pie}\par}}", r"\end{table}", ""])


def leer_spec(ruta):
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    print(f"{time.strftime('%H:%M:%S')} [devlog] latex.leer_spec filas={len(filas)}", file=sys.stderr)
    por_tabla = defaultdict(list)
    for fila in filas:
        por_tabla[fila["tabla"]].append(fila)
    return por_tabla
