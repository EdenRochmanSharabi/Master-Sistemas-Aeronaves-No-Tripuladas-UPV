"""Calcula el dimensionado y el balance de energia del ala fija y escribe sus salidas LaTeX."""
import argparse
import json
import sys
import time
from pathlib import Path

from core.derivados import DERIVADOS
from core.fuentes import FuentePrincipal
from core.parametros import Diseno, leer_filas
from output.latex import leer_spec
from output.salidas import Generador
from output.siglas import Siglas

CONFIG_POR_DEFECTO = Path(__file__).with_name("config.json")


def cargar(ruta_config):
    """Configuracion, raiz, fuente combinada de similares y diseno resuelto por nombre."""
    config = json.loads(ruta_config.read_text(encoding="utf-8"))
    raiz = (ruta_config.parent / config["rutas"]["raiz"]).resolve()
    filas = [fila for relativa in config["rutas"]["csv_similares"] for fila in leer_filas(raiz / relativa)]
    fuente = FuentePrincipal(filas, config["fuentes_retiradas"])
    diseno = Diseno.desde_archivo(raiz / config["rutas"]["parametros"], fuente, DERIVADOS)
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli.cargar raiz={raiz.name} filas_similares={len(filas)}", file=sys.stderr)
    return config, raiz, fuente, diseno


def construir(ruta_config):
    config, raiz, fuente, diseno = cargar(ruta_config)
    spec = leer_spec(raiz / config["rutas"]["tablas_spec"])
    siglas = Siglas.desde_archivo(raiz / config["rutas"]["siglas"], config["textos"]["siglas"], config["textos"]["siglas_nombre_propio"])
    return Generador(raiz, config, fuente, diseno, spec, siglas)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Dimensionado y balance de energia del ala fija: escribe valores.tex y las tablas.")
    parser.add_argument("--config", type=Path, default=CONFIG_POR_DEFECTO)
    parser.add_argument("--json", action="store_true", help="resumen en JSON")
    args = parser.parse_args(argv)
    resumen = construir(args.config).ejecutar()
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli.main json={args.json} archivos={resumen['total']}", file=sys.stderr)
    if args.json:
        print(json.dumps(resumen, ensure_ascii=False, indent=1))
        return
    for archivo in resumen["archivos"]:
        print(archivo["ruta"], archivo["lineas"])


if __name__ == "__main__":
    main()
