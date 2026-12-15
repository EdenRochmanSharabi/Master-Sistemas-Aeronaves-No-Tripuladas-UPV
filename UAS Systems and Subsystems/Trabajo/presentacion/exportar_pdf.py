"""Exporta la presentación a PDF con Chromium (Playwright).

Uso (con el entorno del proyecto, que tiene Playwright):
    ../.venv/bin/python exportar_pdf.py [archivo.html] [nombre=NOMBRE] [pendientes]

- archivo.html: por defecto Grupo1_CasoD_presentacion.html si existe; si no, plantilla.html (en la carpeta de este script).
- nombre=NOMBRE: nombre de los PDF. Por defecto «presentacion» → presentacion.pdf y guion.pdf;
  con nombre=ejemplo → ejemplo.pdf y ejemplo_guion.pdf.
- pendientes: no exporta; imprime la lista de pendientes en Markdown.

Genera, junto al HTML:
    NOMBRE.pdf   una diapositiva por página, 1920 × 1080 px, con fondos y sin notas
    guion.pdf    (o NOMBRE_guion.pdf) A4 vertical, cada diapositiva en pequeño con sus notas del orador debajo
Se detiene si alguna imagen no carga. Las rutas de las figuras son relativas al HTML (figuras/, ../figuras/...).
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PRESENTACION = "Grupo1_CasoD_presentacion.html"
PANTALLA = {"width": 1920, "height": 1080}
HOJA_GUION = {"width": 1000, "height": 1400}
ESPERA_IMAGENES_MS = 20000


def html_de_entrada(args):
    for a in args:
        if a.lower().endswith((".html", ".htm")) and "=" not in a:
            p = pathlib.Path(a).expanduser()
            return (p if p.is_absolute() else pathlib.Path.cwd() / p).resolve()
    for nombre in (PRESENTACION, "plantilla.html"):
        if (AQUI / nombre).exists():
            return AQUI / nombre
    sys.exit(f"No encuentro {PRESENTACION} ni plantilla.html: pasa la ruta del HTML como argumento.")


def imagenes_rotas(pg):
    pg.wait_for_function("[...document.images].every(i => i.complete)", timeout=ESPERA_IMAGENES_MS)
    return pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.getAttribute('src'))")


def pendientes_md(pg):
    L = pg.evaluate("listaPendientes()")
    out = ["| Tipo | Elemento | Diapositiva | Disparador |", "|---|---|---|---|"]
    for v in L["valores"]:
        d = ", ".join(str(x) for x in v["diapositivas"]) or "(sin uso)"
        out.append(f"| Valor | `{v['clave']}` = {v['valor']} ({v['fuente']}) | {d} | {v['disparador']} |")
    for a in L["afirmaciones"]:
        out.append(f"| Afirmación | {a['descripcion']} | {a['diapositiva']} ({a['titulo']}) | {a['disparador']} |")
    for a in L["imagenes"]:
        out.append(f"| Imagen | `{a['archivo']}`: {a['descripcion']} | {a['diapositiva']} ({a['titulo']}) | {a['disparador']} |")
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    html = html_de_entrada(args)
    url = html.as_uri()
    nombre = next((a.split("=", 1)[1] for a in args if a.startswith("nombre=")), "presentacion")
    pdf = html.parent / f"{nombre}.pdf"
    guion = html.parent / ("guion.pdf" if nombre == "presentacion" else f"{nombre}_guion.pdf")
    bloque = next((a.split("=", 1)[1] for a in args if a.startswith("bloque=")), None)
    if bloque:
        guion = html.parent / f"guion_{bloque.upper()}.pdf"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport=PANTALLA, reduced_motion="reduce")
        pg.goto(url + "?captura#1")
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        rotas = imagenes_rotas(pg)
        if rotas:
            raise SystemExit(f"Imágenes que no cargan: {rotas}")
        if "pendientes" in args:
            print(pendientes_md(pg))
            b.close()
            return
        pg.emulate_media(media="print")
        if not bloque:
            pg.pdf(path=str(pdf), width="1920px", height="1080px", print_background=True,
                   prefer_css_page_size=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        g = b.new_page(viewport=HOJA_GUION, reduced_motion="reduce")
        g.goto(url + "?guion&captura" + (f"&bloque={bloque}" if bloque else ""))
        g.wait_for_load_state("networkidle")
        g.evaluate("document.fonts.ready")
        g.emulate_media(media="print")
        g.pdf(path=str(guion), format="A4", print_background=True, prefer_css_page_size=True)
        b.close()
    print("Generados:", pdf, "y", guion)


if __name__ == "__main__":
    main()
