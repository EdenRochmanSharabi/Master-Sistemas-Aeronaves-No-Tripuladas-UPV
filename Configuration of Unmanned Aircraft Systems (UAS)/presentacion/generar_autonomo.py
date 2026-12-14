"""Genera un HTML autónomo: un único archivo con todo incrustado (figuras, logos y tipografías como
data URI) para enviarlo por correo o abrirlo en cualquier ordenador sin las carpetas del proyecto.

Las figuras se leen de su ruta (relativa al HTML: figuras/, ../figuras/, assets/...) en el momento de
generar, así que el archivo autónomo nunca queda desactualizado respecto a las figuras vigentes: basta
con volver a ejecutar este script después de regenerar figuras.

Para reducir el tamaño, las PNG se reescalan a un máximo de 2400 px de ancho y se guardan en WebP con
calidad 90. Con la opción png se incrustan las PNG originales sin tocar.

Uso (python3 del sistema, con Pillow):
    python3 generar_autonomo.py [archivo.html] [png] [completa] [salida=NOMBRE.html]

- completa: PNG originales de assets/3d/ y vídeos de final/completa/medios/ (versión sin tope de peso).
- salida= admite una ruta relativa a la carpeta del HTML (p. ej. final/BRISA.html).

- archivo.html: por defecto index.html si existe; si no, plantilla.html (en la carpeta de este script).
- salida=NOMBRE.html: nombre del archivo generado, junto al HTML. Por defecto presentacion_autonoma.html si la
  entrada es index.html, y <nombre>_autonomo.html en otro caso.
"""
import base64, io, mimetypes, re, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ARGS = sys.argv[1:]
ANCHO_MAX = 2400
USAR_PNG = "png" in ARGS
EXT = r"(?:svg|png|jpe?g|webp|gif|woff2?|ttf|otf)"


def html_de_entrada():
    for a in ARGS:
        if a.lower().endswith((".html", ".htm")) and "=" not in a:
            p = Path(a).expanduser()
            return (p if p.is_absolute() else Path.cwd() / p).resolve()
    for nombre in ("index.html", "plantilla.html"):
        if (AQUI / nombre).exists():
            return AQUI / nombre
    sys.exit("No encuentro index.html ni plantilla.html: pasa la ruta del HTML como argumento.")


ORIGEN = html_de_entrada()
BASE = ORIGEN.parent
SALIDA = next((a.split("=", 1)[1] for a in ARGS if a.startswith("salida=")), None)
if SALIDA:
    DESTINO = BASE / SALIDA
elif ORIGEN.name == "index.html":
    DESTINO = BASE / "presentacion_autonoma.html"
else:
    DESTINO = BASE / f"{ORIGEN.stem}_autonomo.html"


def data_uri(ruta: Path) -> str:
    if not ruta.exists():
        sys.exit(f"ERROR: no existe {ruta}")
    datos = ruta.read_bytes()
    mime = mimetypes.guess_type(ruta.name)[0] or "application/octet-stream"
    if ruta.suffix.lower() == ".woff2":
        mime = "font/woff2"
    if ruta.suffix.lower() == ".png" and not USAR_PNG:
        from PIL import Image
        im = Image.open(io.BytesIO(datos))
        if im.width > ANCHO_MAX:
            im = im.resize((ANCHO_MAX, round(im.height * ANCHO_MAX / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=90, method=6)
        datos, mime = buf.getvalue(), "image/webp"
    return f"data:{mime};base64,{base64.b64encode(datos).decode()}"


def es_local(r: str) -> bool:
    return not re.match(r"^(?:[a-z]+:|//|#)", r, re.I)


html = ORIGEN.read_text(encoding="utf-8")
usados = {}


def sustituir(m):
    ruta_rel = m.group(2)
    if not es_local(ruta_rel):
        return m.group(0)
    if ruta_rel not in usados:
        usados[ruta_rel] = data_uri((BASE / ruta_rel).resolve())
    return f"{m.group(1)}{usados[ruta_rel]}{m.group(3)}"


def completa(m):
    """Versión completa: PNG en lugar de WebP y vídeos de final/completa/medios/ si existen."""
    ruta = m.group(0)
    candidatos = [re.sub(r"\.webp$", ".png", ruta)] if ruta.endswith(".webp") else [COMPLETA_MEDIOS + ruta.rsplit("/", 1)[-1]]
    return next((c for c in candidatos if (BASE / c).exists()), ruta)


def hoja_de_estilo(m):
    return "<style>\n" + (BASE / m.group(1)).read_text(encoding="utf-8") + "\n</style>"


COMPLETA_MEDIOS = "final/completa/medios/"
if "completa" in ARGS:
    html = re.sub(r"assets/3d/[\w.-]+\.(?:webp|mp4|webm)", completa, html)
# hojas de estilo locales, src="..." en HTML, '...' en JavaScript y url(...) en CSS
html = re.sub(r'<link rel="stylesheet" href="([^":]+)">', hoja_de_estilo, html)
html = re.sub(r'(src=")([^"]+)(")', sustituir, html)
html = re.sub(r"(')([^'\s]+\." + EXT + r")(')", sustituir, html)
html = re.sub(r"(url\()([^)'\"]+)(\))", sustituir, html)

restos = [r for r in re.findall(r'(?:src="|url\(|href=")([^")]+)', html) if es_local(r)]
if restos:
    sys.exit(f"ERROR: quedan rutas sin incrustar: {sorted(set(restos))}")

DESTINO.write_text(html, encoding="utf-8")
mb = DESTINO.stat().st_size / 1e6
print(f"Generado {DESTINO.name}: {len(usados)} recursos incrustados, {mb:.1f} MB")
