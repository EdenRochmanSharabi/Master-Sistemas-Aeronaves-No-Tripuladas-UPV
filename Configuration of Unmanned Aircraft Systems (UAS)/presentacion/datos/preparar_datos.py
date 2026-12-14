"""Escribe datos/datos.js (VALORES, NSGA, VN, SUBPARTES) desde las salidas del paper, sin copiar cifras a mano.

Uso: python3 datos/preparar_datos.py   (biblioteca estándar; desde la carpeta presentacion/)
"""
import csv
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

PRESENTACION = Path(__file__).resolve().parents[1]
CS = PRESENTACION.parent / "cs"
VALORES_TEX = CS / "tablas" / "valores.tex"
RESULTADO = CS / "datos" / "resultado_optimizacion.csv"
ANIMACION = CS / "datos" / "animacion_nsga2.csv"
VN_TEX = CS / "figuras" / "vn.tex"
TEXTOS_CS = sorted((CS / "texto").glob("05*.tex"))
APENDICES = CS / "texto" / "06_apendices.tex"
PLANTA_SVG = PRESENTACION / "assets" / "3d" / "planta_BRISA.svg"
MOTIVOS = PRESENTACION / "temas" / "aire" / "motivos.json"
SALIDA = PRESENTACION / "datos" / "datos.js"
CLAVES = PRESENTACION / "datos" / "claves.json"
DECIMALES_WH = 1
DECIMALES_DN = 3
MILES_DESDE = 10000
ESPACIO_FINO = "\u202f"
MENOS = "\u2212"


def log(punto, **kv):
    datos = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] preparar_datos.{punto} {datos}", file=sys.stderr)


def leer_macros(ruta):
    macros = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\\newcommand\{\\v(\w+)\}\{(.*?)\}%", linea)
        if m:
            macros[m.group(1)] = m.group(2)
    log("leer_macros", n=len(macros))
    return macros


def texto_macro(crudo):
    t = crudo.replace("{,}", ",").replace("$-$", MENOS)
    if t.isdigit() and int(t) >= MILES_DESDE:
        t = f"{int(t):,}".replace(",", ESPACIO_FINO)
    return t


def valores(macros, claves):
    faltan = [c for c in claves if c not in macros]
    if faltan:
        sys.exit(f"Macros que no están en valores.tex: {faltan}")
    return {c: {"v": texto_macro(macros[c]), "estado": "confirmado", "fuente": f"cs/tablas/valores.tex, \\v{c}"} for c in claves}


def nsga():
    gens = defaultdict(list)
    with ANIMACION.open(encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            gens[int(fila["generacion"])].append([round(float(fila["energia_necesaria"]), DECIMALES_WH),
                                                  round(float(fila["incremento_rafaga"]), DECIMALES_DN), int(fila["factible"])])
    frente = defaultdict(dict)
    puntos = {}
    with RESULTADO.open(encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if fila["bloque"] == "frente" and fila["magnitud"] in ("energia_necesaria", "incremento_rafaga"):
                frente[fila["indice"]][fila["magnitud"]] = float(fila["valor"])
            elif fila["bloque"] in ("elegido", "actual") and fila["magnitud"] in ("energia_necesaria", "incremento_rafaga"):
                puntos.setdefault(fila["bloque"], {})[fila["magnitud"]] = float(fila["valor"])
    log("nsga", generaciones=len(gens), frente=len(frente), puntos=len(puntos))
    par = lambda d: [round(d["energia_necesaria"], DECIMALES_WH), round(d["incremento_rafaga"], DECIMALES_DN)]
    return {"generaciones": [gens[g] for g in sorted(gens)], "frente": [par(d) for d in frente.values()],
            "elegido": par(puntos["elegido"]), "actual": par(puntos["actual"])}


def vn():
    texto = VN_TEX.read_text(encoding="utf-8")
    eje = texto.split("\\end{axis}")[0]
    trazos = []
    for estilo, coords in re.findall(r"\\addplot\[([^\]]*)\] coordinates \{([^}]*)\}", eje):
        color = estilo.split(",")[0].strip()
        tipo = next((t for t in ("densely dotted", "dashdotted", "dashed") if t in estilo), "solid")
        pts = [[float(x), float(y)] for x, y in re.findall(r"\(([-\d.]+),([-\d.]+)\)", coords)]
        trazos.append({"color": color, "tipo": tipo, "pts": pts})
    marcas = [float(x) for x in re.search(r"extra x ticks=\{([^}]*)\}", eje).group(1).split(",")]
    log("vn", trazos=len(trazos), marcas=len(marcas))
    return {"trazos": trazos, "marcas": marcas}


def subpartes():
    cuenta = defaultdict(int)
    for ruta in TEXTOS_CS:
        for num in re.findall(r"\\requisito\{BRISA\.2(\d)\d\d", ruta.read_text(encoding="utf-8")):
            cuenta["ABCDEFGHI"[int(num)]] += 1
    apendice = len(re.findall(r"\\requisito\{BRISA A\d", APENDICES.read_text(encoding="utf-8")))
    log("subpartes", archivos=len(TEXTOS_CS), total=sum(cuenta.values()), apendice=apendice)
    return {**dict(sorted(cuenta.items())), "ApA": apendice}


def planta():
    svg = PLANTA_SVG.read_text(encoding="utf-8")
    silueta = re.search(r'<g id="silueta"[^>]*>(.*?)</g>', svg, re.S).group(1)
    luces = [{"id": i, "x": float(x), "y": float(y), "r": float(r), "color": c} for i, x, y, r, c in
             re.findall(r'<circle id="(\w+)" cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" fill="(#\w+)"', svg)]
    log("planta", bytes=len(silueta), luces=len(luces))
    return {"viewBox": re.search(r'viewBox="([^"]+)"', svg).group(1), "silueta": silueta, "luces": luces}


def main():
    macros = leer_macros(VALORES_TEX)
    claves = json.loads(CLAVES.read_text(encoding="utf-8"))
    datos = {"VALORES": valores(macros, claves), "NSGA": nsga(), "VN": vn(), "SUBPARTES": subpartes(), "PLANTA": planta(),
             "MOTIVOS": json.loads(MOTIVOS.read_text(encoding="utf-8"))}
    js = "".join(f"const {k}={json.dumps(v, ensure_ascii=False, separators=(',', ':'))};\n" for k, v in datos.items())
    SALIDA.write_text("/* Generado por datos/preparar_datos.py desde cs/: no se edita a mano. */\n" + js, encoding="utf-8")
    log("main", bytes=SALIDA.stat().st_size, valores=len(claves))


if __name__ == "__main__":
    main()
