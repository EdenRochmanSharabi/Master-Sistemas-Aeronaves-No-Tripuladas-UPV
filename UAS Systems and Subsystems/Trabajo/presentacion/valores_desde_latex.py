"""Build valores.js (the VALORES object of Grupo1_CasoD_presentacion.html) from the LaTeX macros written by the B1, B2 and B3 scripts.

Usage, from presentacion/:  ../.venv/bin/python valores_desde_latex.py
Each \\newcommand{\\vName}{value} becomes VALORES.Name = {v, estado, fuente}; a value that reads as pending
in the macro (\\pendiente) gets estado 'pendiente'.
"""
import csv
import json
import math
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_NAMES = ("valores_B1.tex", "valores_B2.tex", "valores_B3.tex")
SOURCES = [HERE.parent / "latex" / "generado" / name for name in SOURCE_NAMES]
B1_INPUTS = HERE.parent / "B1" / "datos_B1.json"
B3_INPUTS = HERE.parent / "B3" / "datos.json"
SCENE = HERE / "3d" / "generado" / "escena_3d.json"
SCENE_DECIMALS = 1
CURVE = HERE.parent / "latex" / "generado" / "curva_potencia.csv"
CURVE_DECIMALS = 3
PLOT_BOX = 0
ENVELOPE_BOX = 1
ENVELOPE_Y0 = 2
TOUR_POINTS = HERE / "3d" / "tour_puntos.json"
THEME_IMAGES = HERE.parents[2] / "Lenguaje Visual" / "Presentaciones" / "temas" / "campo" / "3d" / "imagenes"
TOUR_IMAGE = THEME_IMAGES / "tour_general_3840.webp"
TOUR_PLAN = HERE / "3d" / "tour_planta.json"
COVER_VIDEO = THEME_IMAGES / "portada.mp4"
OUTPUT = HERE / "valores.js"
MACRO = re.compile(r"\\newcommand\{\\v(\w+)\}\{(.*)\}\s*$")
PENDING_MARK = "\\pendiente"
LATEX_TO_HTML = [("{,}", ","), ("\\,$\\times$\\,", "\u202f×\u202f"), ("$\\times$", "×"), ("\\,", "\u202f")]
MINUS = "\u2212"
LOG_CHARS = 40
MS_PER_S = 1000


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] valores_desde_latex.{point} {pairs}", file=sys.stderr)


def to_html(raw):
    """Turn a LaTeX macro body into the text shown on the slide (decimal comma, × and the minus sign)."""
    text = raw
    for latex, html in LATEX_TO_HTML:
        text = text.replace(latex, html)
    if text.startswith("-"):
        log("to_html.minus", raw=raw)
        text = MINUS + text[1:]
    return text


def read_macros(path):
    entries = {}
    start = time.perf_counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = MACRO.match(line)
        if not match:
            log("read_macros.skip", file=path.name, line=line[:LOG_CHARS])
            continue
        name, body = match.groups()
        pending = PENDING_MARK in body
        if pending:
            log("read_macros.pending", name=name)
        entries[name] = {
            "v": to_html(body),
            "estado": "pendiente" if pending else "confirmado",
            "fuente": f"latex/generado/{path.name} (\\v{name})",
        }
    elapsed = round((time.perf_counter() - start) * MS_PER_S, 1)
    log("read_macros.done", file=path.name, n=len(entries), ms=elapsed)
    return entries


def number_text(value):
    """Spanish decimal comma for a JSON number; other values as they are."""
    return str(value).replace(".", ",") if isinstance(value, (int, float)) else str(value)


def read_b1_inputs():
    """B1 inputs (datos_B1.json params) as B1_<name>: the requirements and scenario values the macros do not repeat."""
    params = json.loads(B1_INPUTS.read_text(encoding="utf-8"))["params"]
    entries = {}
    for name, item in params.items():
        entries[f"B1_{name}"] = {"v": number_text(item["value"]), "estado": "confirmado",
                                 "fuente": f"B1/datos_B1.json ({name}, {item.get('unit', '')}; {item.get('source', '')})"}
    log("read_b1_inputs.done", n=len(entries))
    return entries


def read_b3_inputs():
    """Scalar numbers of B3/datos.json as B3_<section>_<name> (mast height, radio and requirement inputs)."""
    data = json.loads(B3_INPUTS.read_text(encoding="utf-8"))
    entries = {}
    for section, items in data.items():
        if not isinstance(items, dict):
            log("read_b3_inputs.skip", section=section)
            continue
        for name, value in items.items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                entries[f"B3_{section}_{name}"] = {"v": to_html(number_text(value)), "estado": "confirmado",
                                                   "fuente": f"B3/datos.json ({section}.{name})"}
    work, envelope = data["mision"]["envolventes_m"][PLOT_BOX], data["mision"]["envolventes_m"][ENVELOPE_BOX]
    entries["B3_margen_envolvente_m"] = {"v": number_text(work[0] - envelope[0]), "estado": "confirmado",
                                         "fuente": "B3/datos.json (mision.envolventes_m: parcela y envolvente, lado corto)"}
    entries["B3_margen_envolvente_y_m"] = {"v": number_text(work[ENVELOPE_Y0] - envelope[ENVELOPE_Y0]), "estado": "confirmado",
                                           "fuente": "B3/datos.json (mision.envolventes_m: parcela y envolvente, lado largo)"}
    log("read_b3_inputs.done", n=len(entries))
    return entries


def read_power_curve():
    """Power curve of B1 (latex/generado/curva_potencia.csv) as columns of numbers for the SVG figure."""
    with CURVE.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    log("read_power_curve", rows=len(rows))
    return {key: [round(float(r[key]), CURVE_DECIMALS) for r in rows] for key in rows[0]}


def scene_entry(value, field):
    rounded = round(value, SCENE_DECIMALS)
    return {"v": number_text(rounded), "estado": "confirmado", "fuente": f"presentacion/3d/generado/escena_3d.json ({field})"}


def read_3d_scene():
    """Figures printed in the captions of the 3D pieces (drop drift, bulb turn, Fresnel radius), if the scene exists."""
    if not SCENE.exists():
        log("read_3d_scene.missing", path=SCENE.name)
        return {}
    scene = json.loads(SCENE.read_text(encoding="utf-8"))
    entries = {}
    for drop in scene["drift"]["drops"]:
        size = drop["diameter_um"]
        entries[f"T3_gota{size}_caida"] = scene_entry(drop["fall_time"], f"drift.drops[{size}].fall_time")
        entries[f"T3_gota{size}_deriva"] = scene_entry(drop["drift"], f"drift.drops[{size}].drift")
    pattern, cases = scene["pattern"], scene["fresnel"]["cases"]
    entries["T3_giro_salida"] = scene_entry(pattern["overrun"], "pattern.overrun")
    entries["T3_giro_desplazamiento"] = scene_entry(scene["skip_turn"]["offset"], "skip_turn.offset")
    for case in cases:
        entries[f"T3_r1_{case}"] = scene_entry(cases[case]["r1_max"], f"fresnel.cases.{case}.r1_max")
    entries["T3_exageracion"] = scene_entry(scene["fresnel"]["exaggeration"], "fresnel.exaggeration")
    log("read_3d_scene.done", n=len(entries))
    return entries


def bulb_overrun(values):
    """How far a bulb turn to the adjacent pass leaves the plot: R + sqrt(4R² - (d/2 + R)²), with R and d of B2."""
    radius = float(values["BdosTikzR"]["v"].replace(",", "."))
    swath = float(values["BdosTikzSwath"]["v"].replace(",", "."))
    reach = radius + math.sqrt((2 * radius) ** 2 - (swath / 2 + radius) ** 2)
    log("bulb_overrun", radius=radius, swath=swath, reach=round(reach, 1))
    return {"BdosBulbOverrun": {"v": number_text(round(reach)), "estado": "confirmado",
                                "fuente": "derivado de BdosTikzR y BdosTikzSwath (valores_B2.tex), giro de Dubins a la pasada contigua"}}


def read_tour():
    """Parts of the general aircraft render for the zoom tour, or None while the 3D pieces do not exist."""
    if not (TOUR_POINTS.exists() and TOUR_IMAGE.exists()):
        log("read_tour.missing", points=TOUR_POINTS.exists(), image=TOUR_IMAGE.exists())
        return None
    tour = json.loads(TOUR_POINTS.read_text(encoding="utf-8"))
    log("read_tour.done", parts=len(tour.get("partes", {})))
    return tour


def main():
    tour = read_tour()
    values = {}
    for path in SOURCES:
        values.update(read_macros(path))
    values.update(read_b1_inputs())
    values.update(read_b3_inputs())
    values.update(read_3d_scene())
    values.update(bulb_overrun(values))
    body = json.dumps(values, ensure_ascii=False, indent=1)
    header = "// Generated by valores_desde_latex.py from latex/generado/valores_B*.tex: do not edit by hand.\n"
    tour_js = f"const CURVA = {json.dumps(read_power_curve())};\n"
    tour_js += f"const TOUR = {json.dumps(tour, ensure_ascii=False)};\n"
    tour_js += f"const TOUR_PLANTA = {TOUR_PLAN.read_text(encoding='utf-8').strip()};\n"
    if tour is not None:
        tour_js += f"TOUR.imagen = '{Path(os.path.relpath(TOUR_IMAGE, HERE)).as_posix()}';\n"
    cover = Path(os.path.relpath(COVER_VIDEO, HERE)).as_posix() if COVER_VIDEO.exists() else None
    log("main.cover_video", path=cover)
    tour_js += f"const PORTADA_VIDEO = {json.dumps(cover).replace(chr(34), chr(39))};\n"
    OUTPUT.write_text(f"{header}const VALORES = {body};\n{tour_js}", encoding="utf-8")
    log("main.write", path=OUTPUT.name, n=len(values))


def check():
    assert to_html("0{,}353") == "0,353"
    assert to_html("-83{,}14") == MINUS + "83,14"
    assert to_html("52{,}4\\,$\\times$\\,103{,}4") == "52,4\u202f×\u202f103,4"


if __name__ == "__main__":
    check()
    main()
