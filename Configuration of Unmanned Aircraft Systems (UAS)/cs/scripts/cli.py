"""Calcula el dimensionado y el balance de energia del ala fija y escribe sus salidas LaTeX."""
import argparse
import json
import sys
import time
from pathlib import Path

from core.derivados import DERIVADOS, MAGNITUDES_DE_VUELO
from core.fuentes import FuentePrincipal
from core.estudio import Estudio
from core.nsga2 import Ajustes
from core.optimizacion import MAGNITUDES_DE_CALCULO, Modelo, ProblemaAeronave, entradas_de
from core.parametros import ETIQUETA_DERIVADO, Diseno, Valor, con_referencia, leer_filas
from core.verificacion import Verificacion
from output.latex import leer_spec
from output.matriz_tex import MatrizDecision
from output.optimizacion_tex import SalidasOptimizacion
from output.resultado import escribir_animacion, escribir_resultado, filas_resultado, leer_resultado, reemplazar_bloques
from output.salidas import Generador
from output.siglas import Siglas

CONFIG_POR_DEFECTO = Path(__file__).with_name("config.json")


def _fuente(config, raiz):
    """Similares y diseno conceptual (Raymer) en una sola fuente por (sistema, parametro)."""
    rutas = [*config["rutas"]["csv_similares"], *config["optimizacion"]["csv_respaldo"]]
    return FuentePrincipal([f for relativa in rutas for f in leer_filas(raiz / relativa)], config["fuentes_retiradas"])


def _entradas_referencia(config, raiz, fuente):
    return con_referencia(entradas_de(raiz / config["rutas"]["parametros"], fuente), config["optimizacion"]["prefijo_referencia"])


def cargar_referencia(ruta_config):
    """Configuracion, raiz, fuente y diseno de referencia del optimizador (la tractora con la que se compara)."""
    config = json.loads(ruta_config.read_text(encoding="utf-8"))
    raiz = (ruta_config.parent / config["rutas"]["raiz"]).resolve()
    fuente = _fuente(config, raiz)
    referencia = Diseno(_entradas_referencia(config, raiz, fuente), DERIVADOS)
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli.cargar_referencia raiz={raiz.name}", file=sys.stderr)
    return config, raiz, fuente, referencia


def _fijos_elegidos(opt, elegido):
    """Variables del diseno elegido y batería justa leidas del resultado del optimizador, como valores derivados (D)."""
    return [Valor(m, float(elegido[m]), opt["magnitudes"][m].get("unidad", ""), ETIQUETA_DERIVADO, opt["magnitudes"][m]["decimales"],
                  f"{m} del diseno elegido por NSGA-II (resultado_optimizacion.csv)", frozenset()) for m in [*opt["variables"], *opt["fijos_actual"]]]


def cargar(ruta_config):
    """Configuracion, raiz, fuente y diseno de la bibiga elegida: el modelo del optimizador con las variables de su resultado."""
    config, raiz, fuente, referencia = cargar_referencia(ruta_config)
    _, _, problema = cargar_optimizacion(config, raiz, referencia)
    elegido = leer_resultado(raiz / config["rutas"]["resultado_optimizacion"])["elegido"]["elegido"]
    valores = {m: float(elegido[m]) for m in problema.variables}
    diseno = problema.modelo.salida(valores, _fijos_elegidos(config["optimizacion"], elegido), MAGNITUDES_DE_CALCULO, MAGNITUDES_DE_VUELO)
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli.cargar variables={len(valores)}", file=sys.stderr)
    return config, raiz, fuente, diseno


def _siglas(config, raiz):
    textos = config["textos"]
    return Siglas.desde_archivo(raiz / config["rutas"]["siglas"], textos["siglas"], textos["siglas_nombre_propio"], textos["siglas_espanol"])


def _verificacion(config, raiz, referencia):
    """Verificacion, problema y elegido del CSV de resultado; None si aun no hay resultado."""
    ruta = raiz / config["rutas"]["resultado_optimizacion"]
    print(f"{time.strftime('%H:%M:%S')} [devlog] cli._verificacion resultado={ruta.exists()}", file=sys.stderr)
    if not ruta.exists():
        return None, None, None
    _, entradas, problema = cargar_optimizacion(config, raiz, referencia)
    elegido = leer_resultado(ruta)["elegido"]["elegido"]
    return Verificacion(problema, {m: float(elegido[m]) for m in problema.variables}, entradas), problema, elegido


def verificar(ruta_config):
    """Rafaga a cada masa, carga envolvente, restricciones y sensibilidad del modelo del elegido, escritas en el CSV de resultado."""
    config, raiz, _, referencia = cargar_referencia(ruta_config)
    verificacion, problema, elegido = _verificacion(config, raiz, referencia)
    if verificacion is None:
        return None
    opt = config["optimizacion"]
    disenos = {"actual": {v: referencia.numero(v) for v in [*problema.variables, *opt["fijos_actual"]]},
               "elegido": {m: float(elegido[m]) for m in problema.variables}}
    bloques = verificacion.bloques(opt["sensibilidad_modelo"], float(elegido["fraccion_bateria"]), disenos)
    reemplazar_bloques(raiz / config["rutas"]["resultado_optimizacion"], bloques)
    return {b: bloques[b] for b in ("rafaga_masas", "envolvente", "sensibilidad_modelo")}


def construir(ruta_config):
    config, raiz, fuente, diseno = cargar(ruta_config)
    spec = leer_spec(raiz / config["rutas"]["tablas_spec"])
    verificacion, _, _ = _verificacion(config, raiz, cargar_referencia(ruta_config)[3])
    rafaga = verificacion.rafaga_masas()
    critica = Verificacion.critica(rafaga)
    ligero = None if critica == "maxima" else verificacion.diseno_a_masa(rafaga[critica]["masa_despegue"])
    return Generador(raiz, config, fuente, diseno, spec, _siglas(config, raiz), ligero)


def cargar_optimizacion(config, raiz, referencia):
    """Fuente con el CSV de diseno conceptual, entradas por nombre, modelo calibrado y problema de la bibiga."""
    opt = config["optimizacion"]
    fuente = _fuente(config, raiz)
    actuales = _entradas_referencia(config, raiz, fuente)
    propias = entradas_de(raiz / config["rutas"]["parametros_optimizacion"], fuente)
    problema = ProblemaAeronave(Modelo(referencia, actuales, propias), opt["variables"], opt["objetivos"], opt["restricciones"], opt["magnitudes_vuelo"])
    return fuente, {**actuales, **propias}, problema


def _ajustes(n, generaciones):
    return Ajustes(int(n("nsga_poblacion")), int(n(generaciones)), n("nsga_probabilidad_cruce"), n("nsga_indice_cruce"), n("nsga_indice_mutacion"))


def optimizar(ruta_config):
    """Estudio completo (ZDT1 y aeronave con todas las semillas); escribe resultado_optimizacion.csv y devuelve el resumen."""
    inicio = time.perf_counter()
    config, raiz, _, diseno = cargar_referencia(ruta_config)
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
    config, raiz, _, diseno = cargar_referencia(ruta_config)
    ruta = raiz / config["rutas"]["resultado_optimizacion"]
    if not ruta.exists():
        print(f"{time.strftime('%H:%M:%S')} [devlog] cli.salidas_optimizacion sin_resultado=True", file=sys.stderr)
        return []
    fuente, entradas, _ = cargar_optimizacion(config, raiz, diseno)
    rutas, cfg = config["rutas"], config["optimizacion"]["matriz_decision"]
    factores = {nombre: entradas[f"matriz_factor_peso_{nombre}"].numero for nombre in cfg["factores"]}
    matriz = MatrizDecision(leer_filas(raiz / rutas["matriz_decision"]), cfg, factores, leer_filas(raiz / rutas["matriz_subdecisiones"]))
    return SalidasOptimizacion(raiz, config, fuente, entradas, leer_resultado(ruta), _siglas(config, raiz), matriz).ejecutar()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Dimensionado y balance de energia del ala fija: escribe valores.tex y las tablas.")
    parser.add_argument("orden", nargs="?", choices=["optimizar"], help="optimizar: estudio NSGA-II completo antes de escribir las salidas")
    parser.add_argument("--config", type=Path, default=CONFIG_POR_DEFECTO)
    parser.add_argument("--json", action="store_true", help="resumen en JSON")
    args = parser.parse_args(argv)
    estudio = optimizar(args.config) if args.orden == "optimizar" else None
    verificado = verificar(args.config)
    resumen = construir(args.config).ejecutar()
    resumen["archivos"] += salidas_optimizacion(args.config)
    resumen["total"] = len(resumen["archivos"])
    resumen["verificacion"] = verificado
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
