"""Figura pgfplots del diagrama V-n: un eje por caso de VC con maniobra, rafagas y velocidades de diseno marcadas."""
import math
import sys
import time

from core.cargas import SIGNOS, Envolvente
from output.latex import citas, claves_diseno, numero_tex

SEPARADOR_VELOCIDADES = " = "


def c(numero):
    return f"{numero:.6g}"


def coordenadas(puntos):
    return " ".join(f"({c(x)},{c(y)})" for x, y in puntos)


class FiguraVn:
    """Cuerpo tikz de la figura V-n con un eje por caso de VC; la leyenda va en el ultimo eje."""

    def __init__(self, diseno, fuente, config, ligero=None):
        self._diseno, self._fuente, self._config, self._ligero = diseno, fuente, config, ligero

    def _velocidades(self, envolvente):
        marcas, exactas = {}, {}
        for nombre, velocidad in envolvente.velocidades().items():
            clave = round(velocidad, self._config["decimales_vc"])
            exactas.setdefault(clave, velocidad)
            marcas.setdefault(clave, []).append(self._config["velocidades"][nombre])
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras.FiguraVn._velocidades marcas={len(marcas)}", file=sys.stderr)
        posiciones = ",".join(c(v) for v in exactas.values())
        textos = ",".join("{" + SEPARADOR_VELOCIDADES.join(e) + "}" for e in marcas.values())
        return f"extra x ticks={{{posiciones}}}, extra x tick labels={{{textos}}}, extra x tick style={{{self._config['estilo_velocidades']}}}"

    def _series(self, envolvente, caso):
        cfg = self._config["series"]
        series = [(cfg["maniobra"], envolvente.maniobra_positiva()), (cfg["maniobra"], envolvente.maniobra_negativa())]
        for signo in SIGNOS:
            series += [(cfg["rafaga_vc"], envolvente.rafaga_radial("vc", signo)), (cfg["rafaga_vd"], envolvente.rafaga_radial("vd", signo)),
                       (cfg["rafaga_envolvente"], envolvente.rafaga_envolvente(signo))]
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras.FiguraVn._series caso={caso} ligero={self._ligero is not None}", file=sys.stderr)
        if self._ligero is None:
            return series
        ligera = Envolvente(self._ligero.numero, caso)
        masa = numero_tex(self._ligero.numero("masa_despegue"), self._config["decimales_masa"])
        serie = {**cfg["rafaga_masa"], "leyenda": cfg["rafaga_masa"]["leyenda"].format(masa=masa)}
        for signo in SIGNOS:
            series += [(serie, ligera.rafaga_radial("vc", signo)), (serie, ligera.rafaga_envolvente(signo)), (serie, ligera.rafaga_radial("vd", signo))]
        return series

    def _eje(self, caso, indice, ultimo):
        cfg = self._config
        envolvente = Envolvente(self._diseno.numero, caso["caso"])
        series = self._series(envolvente, caso["caso"])
        factores = [n for _, puntos in series for _, n in puntos]
        vd = envolvente.velocidades()["vd"]
        titulo = caso["titulo"].format(vc=numero_tex(self._diseno.numero(f"vc_{caso['caso']}"), cfg["decimales_vc"]))
        posicion = f"name={caso['caso']}" if indice == 0 else f"name={caso['caso']}, at={{({cfg['casos'][indice - 1]['caso']}.south west)}}, anchor=north west, yshift={cfg['separacion']}"
        opciones = [cfg["eje"], posicion, f"xmin=0, xmax={c(vd * cfg['holgura_v'])}", f"ymin={c(math.floor(min(factores)) - cfg['margen_n'])}, ymax={c(math.ceil(max(factores)) + cfg['margen_n'])}",
                    f"title={{{titulo}}}", self._velocidades(envolvente)]
        if ultimo:
            opciones.append(cfg["leyenda"])
        lineas = [rf"\begin{{axis}}[{', '.join(opciones)}]"]
        vistos = set()
        for serie, puntos in series:
            nueva = ultimo and serie["leyenda"] not in vistos
            vistos.add(serie["leyenda"])
            lineas.append(rf"\addplot[{serie['estilo']}{'' if nueva else ', forget plot'}] coordinates {{{coordenadas(puntos)}}};")
            if nueva:
                lineas.append(rf"\addlegendentry{{{serie['leyenda']}}}")
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras.FiguraVn._eje caso={caso['caso']} series={len(series)} leyendas={len(vistos) if ultimo else 0}", file=sys.stderr)
        return lineas + [r"\end{axis}"]

    def cuerpo(self):
        casos = self._config["casos"]
        color = self._config["color"]
        lineas = [rf"\definecolor{{{color['nombre']}}}{{HTML}}{{{color['html']}}}"] if self._ligero else []
        lineas.append(r"\begin{tikzpicture}")
        for indice, caso in enumerate(casos):
            lineas += self._eje(caso, indice, indice == len(casos) - 1)
        claves = claves_diseno(self._fuente, self._diseno, self._config["citas"])
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras.FiguraVn.cuerpo ejes={len(casos)} claves={len(claves)}", file=sys.stderr)
        return lineas + [r"\end{tikzpicture}"], claves


def imagen_disponible(config, carpeta):
    """Configuracion con la primera imagen candidata que existe en la carpeta del documento (su ruta, opciones, fuente y nota)."""
    for candidata in config["imagenes"]:
        existe = (carpeta / candidata["imagen"]).is_file()
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras.imagen_disponible imagen={candidata['imagen']} existe={existe}", file=sys.stderr)
        if existe:
            return {**config, **candidata}
    raise FileNotFoundError(f"ninguna imagen candidata existe en {carpeta}: {[c['imagen'] for c in config['imagenes']]}")


class FiguraImagen:
    """Cuerpo de una figura que incluye una imagen cuya ruta, relativa a la carpeta del documento, fija la configuracion."""

    def __init__(self, config):
        self._config = config

    def cuerpo(self):
        return [rf"\includegraphics[{self._config['opciones']}]{{{self._config['imagen']}}}"], []


class EscritorFigura:
    """Envuelve el cuerpo de una figura en un entorno figure con titulo, etiqueta, nota y fuente (propia o con citas)."""

    def __init__(self, textos, siglas):
        self._textos = textos
        self._siglas = siglas

    def texto(self, ident, config, cuerpo, claves):
        fuente = config.get("fuente") or f"{self._textos['fuente']} {citas(claves)}."
        titulo = self._siglas.desarrollar(config["titulo"])
        nota = self._siglas.completar(config.get("nota", ""), "\n".join(cuerpo), titulo)
        pie = " ".join(filter(None, [nota, fuente]))
        print(f"{time.strftime('%H:%M:%S')} [devlog] figuras.EscritorFigura.texto ident={ident} fuente_propia={'fuente' in config} nota={'nota' in config}", file=sys.stderr)
        return "\n".join([r"\begin{figure}[tbp]", r"\centering", *cuerpo,
                          rf"\caption{{{titulo}}}", rf"\label{{fig:{ident}}}", r"\par\smallskip", rf"{{\footnotesize\raggedright {pie}\par}}", r"\end{figure}", ""])
