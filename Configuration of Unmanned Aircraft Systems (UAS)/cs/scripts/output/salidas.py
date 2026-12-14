"""Escribe valores.tex, las tablas y las figuras del dimensionado en las rutas que fija la configuracion."""
import sys
import time

from core.contornos import Contornos
from core.equipos import Equipos
from core.geometria import PerfilNaca
from output.figuras import EscritorFigura, FiguraImagen, FiguraVn, imagen_disponible
from output.latex import EscritorTabla, EscritorValores, LectorCeldas
from output.modelo3d import DimensionesFusion
from output.tres_vistas import FiguraTresVistas


class Generador:
    """Escribe cada salida LaTeX a partir de un diseno, una fuente, la especificacion de tablas y las siglas."""

    def __init__(self, raiz, config, fuente, diseno, spec, siglas, ligero=None):
        """ligero: el mismo diseno a la masa de vuelo cuya rafaga es critica, si no es la MTOM."""
        self._raiz, self._config, self._fuente, self._diseno = raiz, config, fuente, diseno
        self._spec, self._siglas, self._ligero = spec, siglas, ligero

    def _escribir(self, relativa, texto, **conteos):
        ruta = self._raiz / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8")
        print(f"{time.strftime('%H:%M:%S')} [devlog] salidas.Generador._escribir ruta={relativa} lineas={texto.count(chr(10))}", file=sys.stderr)
        return {"ruta": relativa, "lineas": texto.count("\n"), **conteos}

    def valores(self):
        texto = EscritorValores(self._diseno).texto()
        return self._escribir(self._config["rutas"]["valores"], texto, macros=texto.count(r"\newcommand"))

    def tablas(self):
        lector = LectorCeldas(self._fuente, self._diseno, self._config["sistema_diseno"])
        escritor = EscritorTabla(lector, self._config["textos"], self._siglas)
        escritos = []
        for ident, cfg in self._config["tablas"].items():
            texto = escritor.texto(ident, cfg, self._spec.get(ident, []))
            escritos.append(self._escribir(f"{self._config['rutas']['tablas']}/{ident}.tex", texto, filas=len(cfg["filas"]),
                                           siglas_sin_desarrollo=self._siglas.candidatas(texto)))
        print(f"{time.strftime('%H:%M:%S')} [devlog] salidas.Generador.tablas tablas={len(escritos)}", file=sys.stderr)
        return escritos

    def _figura(self, cfg):
        print(f"{time.strftime('%H:%M:%S')} [devlog] salidas.Generador._figura tipo={cfg['tipo']}", file=sys.stderr)
        if cfg["tipo"] == "vn":
            return FiguraVn(self._diseno, self._fuente, cfg, self._ligero)
        if cfg["tipo"] == "tres_vistas":
            perfil = PerfilNaca(**self._config["perfil_naca"])
            contornos = Contornos(self._diseno.numero, perfil)
            return FiguraTresVistas(self._diseno, contornos, Equipos(contornos), cfg)
        return FiguraImagen(cfg)

    def figuras(self):
        escritor = EscritorFigura(self._config["textos"], self._siglas)
        escritos = []
        for ident, cfg in self._config["figuras"].items():
            if "imagenes" in cfg:
                cfg = imagen_disponible(cfg, self._raiz / self._config["rutas"]["documento"])
            cuerpo, claves = self._figura(cfg).cuerpo()
            texto = escritor.texto(ident, cfg, cuerpo, claves)
            escritos.append(self._escribir(f"{self._config['rutas']['figuras']}/{ident}.tex", texto, siglas_sin_desarrollo=self._siglas.candidatas(texto)))
        print(f"{time.strftime('%H:%M:%S')} [devlog] salidas.Generador.figuras figuras={len(escritos)}", file=sys.stderr)
        return escritos

    def modelo3d(self):
        texto = DimensionesFusion(self._diseno, self._fuente, self._config["modelo3d"]).texto()
        return self._escribir(self._config["rutas"]["modelo3d"], texto, filas=texto.count("\n") - 1)

    def ejecutar(self):
        archivos = [self.valores(), *self.tablas(), *self.figuras(), self.modelo3d()]
        return {"archivos": archivos, "total": len(archivos), "macros": archivos[0]["macros"]}
