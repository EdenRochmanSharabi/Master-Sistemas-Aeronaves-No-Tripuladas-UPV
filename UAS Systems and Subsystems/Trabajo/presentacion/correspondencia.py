"""Check that the slides and the report say the same thing.

Usage, from the project root:  .venv/bin/python presentacion/correspondencia.py
Lists the \\v... macros cited in latex/B1.tex, B2.tex, B3.tex and conclusiones.tex that no data-valor of
Grupo1_CasoD_presentacion.html shows, the data-valor keys that are macros the report does not cite, and, for the keys that come
from the input JSON files or the 3D scene (B1_, B3_, T3_), whether their number is written in the report.
Exits with 1 when a slide value is not in the report.
"""
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LATEX = HERE.parent / "latex"
CHAPTERS = ("B1.tex", "B2.tex", "B3.tex", "conclusiones.tex")
PRESENTACION = "Grupo1_CasoD_presentacion.html"
HTML = HERE / PRESENTACION
VALUES = HERE / "valores.js"
MACRO_USE = re.compile(r"\\v([A-Za-z]+)")
DATA_VALOR = re.compile(r'data-valor="([^"]+)"')
VALUE_OF = r'"{key}": \{{\s*"v": "([^"]*)"'
INPUT_PREFIXES = ("B1_", "B3_", "T3_")
DERIVED_FROM_REPORT = {"T3_giro_desplazamiento": "BdosSkipPasses franjas × 18 m de B1"}


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] correspondencia.{point} {pairs}", file=sys.stderr)


def cited_macros(text):
    return set(MACRO_USE.findall(text))


def written_in(text, value):
    """A JSON input is in the report when its number appears as written there (siunitx dot or LaTeX comma)."""
    plain = value.replace(" ", "").replace("−", "-")
    forms = {plain, plain.replace(",", "."), plain.replace(",", "{,}")}
    return any(re.search(rf"(?<![\d.,]){re.escape(f)}(?![\d])", text) for f in forms)


def main():
    report = "\n".join((LATEX / c).read_text(encoding="utf-8") for c in CHAPTERS)
    html, values = HTML.read_text(encoding="utf-8"), VALUES.read_text(encoding="utf-8")
    cited, shown = cited_macros(report), set(DATA_VALOR.findall(html))
    log("main.read", cited=len(cited), shown=len(shown))
    missing = sorted(cited - shown)
    extra = sorted(k for k in shown - cited if not k.startswith(INPUT_PREFIXES))
    inputs = sorted(k for k in shown if k.startswith(INPUT_PREFIXES))
    not_written = []
    for key in inputs:
        if key in DERIVED_FROM_REPORT:
            log("main.input_derived", key=key)
            continue
        found = re.search(VALUE_OF.format(key=re.escape(key)), values)
        if not (found and written_in(report, found.group(1))):
            log("main.input_not_written", key=key)
            not_written.append(key)
    print(f"Macros citadas en la memoria: {len(cited)}; data-valor distintos en {PRESENTACION}: {len(shown)}")
    print(f"Macros de la memoria que no aparecen en la presentación ({len(missing)}): {', '.join(missing) or 'ninguna'}")
    print(f"data-valor que son macros no citadas en la memoria ({len(extra)}): {', '.join(extra) or 'ninguna'}")
    print(f"data-valor de los JSON de entrada ({len(inputs)}); cifra no escrita en la memoria: {', '.join(not_written) or 'ninguna'}")
    derived = [f"{k} ({v})" for k, v in DERIVED_FROM_REPORT.items() if k in shown]
    print(f"Cifras de figura derivadas de la memoria: {', '.join(derived) or 'ninguna'}")
    sys.exit(1 if extra or not_written else 0)


if __name__ == "__main__":
    main()
