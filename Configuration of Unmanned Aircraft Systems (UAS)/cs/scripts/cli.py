"""Calcula el dimensionado y el balance de energia del ala fija y escribe sus salidas LaTeX."""
import argparse
import json
import sys
import time
from pathlib import Path

from core.derivados import DERIVADOS
from core.fuentes import FuentePrincipal
from core.estudio import Estudio
from core.nsga2 import Ajustes
from core.optimizacion import Modelo, ProblemaAeronave, entradas_de
from core.parametros import Diseno, leer_filas
from output.latex import leer_spec
from output.optimizacion_tex import SalidasOptimizacion
from output.resultado import escribir_animacion, escribir_resultado, filas_resultado, leer_resultado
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


def cargar_optimizacion(config, raiz, diseno):
    """Fuente con el CSV de diseno conceptual, entradas por nombre, modelo calibrado y problema de la bibiga."""
    opt = config["optimizacion"]
    filas = [f for relativa in [*config["rutas"]["csv_similares"], *opt["csv_respaldo"]] for f in leer_filas(raiz / relativa)]
    fuente = FuentePrincipal(filas, config["fuentes_retiradas"])
    actuales = entradas_de(raiz / config["rutas"]["parametros"], fuente)
    propias = entradas_de(raiz / config["rutas"]["parametros_optimizacion"], fuente)
    problema = ProblemaAeronave(Modelo(diseno, actuales, propias), opt["variables"], opt["objetivos"], opt["restricciones"], opt["magnitudes_vuelo"])
    return fuente, {**actuales, **propias}, problema


def _ajustes(n, generaciones):
    return Ajustes(int(n("nsga_poblacion")), int(n(generaciones)), n("nsga_probabilidad_cruce"), n("nsga_indice_cruce"), n("nsga_indice_mutacion"))


def optimizar(ruta_config):
    """Estudio completo (ZDT1 y aeronave con todas las semillas); escribe resultado_optimizacion.csv y devuelve el resumen."""
    inicio = time.perf_counter()
    config, raiz, _, diseno = cargar(ruta_config)
    opt = config["optimizacion"]
    _, entradas, problema = cargar_optimizacion(config, raiz, diseno)
    n = lambda ident: entradas[ident].numero
    estudio = Estudio(n, problema, _ajustes(n, "nsga_generaciones"), _ajustes(n, "zdt_generaciones"), opt["semilla_registro"])
    zdt = estudio.validacion_zdt()
    actual = {v: diseno.numero(v) for v in [*problema.variables, *opt["fijos_actual"]]}
    escala, _, _ = problema.evaluar_valores(actual)
    finales, curvas = estudio.optimizacion(escala)
    frente = Estudio.frente_conjunto(finales)
    elegido = Estudio.elegir(frente)
    valores = problema.valores(elegido.x)
    informes = {"actual": problema.informe(actual, opt["magnitudes"]), "elegido": problema.informe(valores, opt["magnitudes"])}
    convergencia = Estudio.convergencia(curvas)
    resumen = {"evaluaciones": len(finales) * len(curvas[0]) * len(finales[0]) + len(finales) * len(finales[0]), "puntos_frente": len(frente),
               "hipervolumen_final_mediana": convergencia[-1]["mediana"], "criterio_eleccion": opt["criterio_eleccion"],
               "segundos": time.perf_counter() - inicio}
    resultados = {"frente": frente, "elegido": elegido, "curvas": curvas, "convergencia": convergencia, "zdt": zdt,
                  "sensibilidad": estudio.sensibilidad(valores), "informes": informes, "estudio": resumen, "poblaciones": estudio.poblaciones,
                  "generaciones_guardadas": opt["generaciones_guardadas"], "frente_zdt": estudio.frente_zdt,
                  "polares": {"actual": problema.polar(actual), "elegido": problema.polar(valores)}}
    escribir_resultado(raiz / config["rutas"]["resultado_optimizacion"], filas_resultado(problema, resultados))
    escribir_animacion(raiz / config["rutas"]["animacion_optimizacion"], problema.objetivos, estudio.poblaciones)
    activas = [r for r in problema.restricciones if elegido.datos[r] < opt["umbral_activa"]]
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli.optimizar frente={len(frente)} activas={len(activas)} segundos={resumen['segundos']:.0f}", file=sys.stderr)
    return {"zdt": {"semillas": zdt["semillas"], "mediana": zdt["mediana"], "exacto": zdt["exacto"], "aceptada": zdt["aceptada"]},
            "elegido": {"variables": valores, "objetivos": dict(zip(problema.objetivos, elegido.objetivos)), "restricciones_activas": activas,
                        "restricciones": {r: elegido.datos[r] for r in problema.restricciones}},
            "actual": dict(zip(problema.objetivos, escala)), **resumen}


def salidas_optimizacion(ruta_config):
    """Macros, tablas y figuras de la optimizacion si existe el CSV de resultado."""
    config, raiz, _, diseno = cargar(ruta_config)
    ruta = raiz / config["rutas"]["resultado_optimizacion"]
    if not ruta.exists():
        print(f"{time.strftime('%H:%M:%S')} [devlog] cli.salidas_optimizacion sin_resultado=True", file=sys.stderr)
        return []
    fuente, entradas, _ = cargar_optimizacion(config, raiz, diseno)
    siglas = Siglas.desde_archivo(raiz / config["rutas"]["siglas"], config["textos"]["siglas"], config["textos"]["siglas_nombre_propio"])
    return SalidasOptimizacion(raiz, config, fuente, entradas, leer_resultado(ruta), siglas).ejecutar()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Dimensionado y balance de energia del ala fija: escribe valores.tex y las tablas.")
    parser.add_argument("orden", nargs="?", choices=["optimizar"], help="optimizar: estudio NSGA-II completo antes de escribir las salidas")
    parser.add_argument("--config", type=Path, default=CONFIG_POR_DEFECTO)
    parser.add_argument("--json", action="store_true", help="resumen en JSON")
    args = parser.parse_args(argv)
    estudio = optimizar(args.config) if args.orden == "optimizar" else None
    resumen = construir(args.config).ejecutar()
    resumen["archivos"] += salidas_optimizacion(args.config)
    resumen["total"] = len(resumen["archivos"])
    if estudio is not None:
        resumen["optimizacion"] = estudio
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli.main json={args.json} archivos={resumen['total']}", file=sys.stderr)
    if args.json:
        print(json.dumps(resumen, ensure_ascii=False, indent=1))
        return
    for archivo in resumen["archivos"]:
        print(archivo["ruta"], archivo["lineas"])


if __name__ == "__main__":
    main()
