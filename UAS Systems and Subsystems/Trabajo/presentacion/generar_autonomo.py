"""Genera un HTML autónomo: un único archivo con todo incrustado (figuras, logos y tipografías como
data URI) para enviarlo por correo o abrirlo en cualquier ordenador sin las carpetas del proyecto.

Las figuras se leen de su ruta (relativa al HTML: figuras/, ../figuras/, assets/...) en el momento de
generar, así que el archivo autónomo nunca queda desactualizado respecto a las figuras vigentes: basta
con volver a ejecutar este script después de regenerar figuras.

Para reducir el tamaño, las PNG se reescalan a un máximo de 2400 px de ancho y se guardan en WebP con
calidad 90. Con la opción png se incrustan las PNG originales sin tocar.

Uso (python3 del sistema, con Pillow):
    python3 generar_autonomo.py [archivo.html] [png] [salida=NOMBRE.html]

- archivo.html: por defecto Grupo1_CasoD_presentacion.html si existe; si no, plantilla.html (en la carpeta de este script).
- salida=NOMBRE.html: nombre del archivo generado, junto al HTML. Por defecto Grupo1_CasoD_presentacion_autonoma.html
  si la entrada es Grupo1_CasoD_presentacion.html, y <nombre>_autonomo.html en otro caso.
"""
import base64, io, mimetypes, re, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PRESENTACION = "Grupo1_CasoD_presentacion.html"
ARGS = sys.argv[1:]
ANCHO_MAX = 2400
CALIDAD_WEBP = 90
METODO_WEBP = 6
BYTES_POR_MB = 1e6
USAR_PNG = "png" in ARGS
EXT = r"(?:svg|png|jpe?g|webp|gif|woff2?|ttf|otf|mp4)"


def html_de_entrada():
    for a in ARGS:
        if a.lower().endswith((".html", ".htm")) and "=" not in a:
            p = Path(a).expanduser()
            return (p if p.is_absolute() else Path.cwd() / p).resolve()
    for nombre in (PRESENTACION, "plantilla.html"):
        if (AQUI / nombre).exists():
            return AQUI / nombre
    sys.exit(f"No encuentro {PRESENTACION} ni plantilla.html: pasa la ruta del HTML como argumento.")


ORIGEN = html_de_entrada()
BASE = ORIGEN.parent
SALIDA = next((a.split("=", 1)[1] for a in ARGS if a.startswith("salida=")), None)
if SALIDA:
    DESTINO = BASE / SALIDA
elif ORIGEN.name == PRESENTACION:
    DESTINO = BASE / f"{ORIGEN.stem}_autonoma.html"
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
        im.save(buf, "WEBP", quality=CALIDAD_WEBP, method=METODO_WEBP)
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


def en_linea(m, etiqueta):
    ruta = (BASE / m.group(1)).resolve()
    if not ruta.exists():
        sys.exit(f"ERROR: no existe {ruta}")
    return f"<{etiqueta}>\n{ruta.read_text(encoding='utf-8')}\n</{etiqueta}>"


html = re.sub(r'<link rel="stylesheet" href="([^"]+)">', lambda m: en_linea(m, "style"), html)
html = re.sub(r'<script src="([^"]+)"></script>', lambda m: en_linea(m, "script"), html)
# src="..." en HTML, '...' en JavaScript (rutas a imágenes o fuentes) y url(...) en CSS
html = re.sub(r'((?:src|poster)=")([^"]+)(")', sustituir, html)
html = re.sub(r"(')([^'\n]+\." + EXT + r")(')", sustituir, html)
html = re.sub(r"(url\()([^)'\"]+)(\))", sustituir, html)

restos = [r for r in re.findall(r'(?:src="|poster="|url\()([^")]+)', html) if es_local(r)]
if restos:
    sys.exit(f"ERROR: quedan rutas sin incrustar: {sorted(set(restos))}")

DESTINO.write_text(html, encoding="utf-8")
mb = DESTINO.stat().st_size / BYTES_POR_MB
print(f"Generado {DESTINO.name}: {len(usados)} recursos incrustados, {mb:.1f} MB")
