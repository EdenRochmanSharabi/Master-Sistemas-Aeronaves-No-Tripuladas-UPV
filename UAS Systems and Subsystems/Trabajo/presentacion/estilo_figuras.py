"""Estilo común de las figuras del trabajo y comprobador de solapes de texto.

Uso en cualquier script de figuras (copiar este archivo junto a los scripts, p. ej. en scripts/):
    from estilo_figuras import aplicar_estilo, C, SERIE, guardar
    aplicar_estilo()
    ...
    guardar(fig, "figuras/nombre.png")          # comprueba solapes, informa y guarda (200 dpi, bbox tight)

- aplicar_estilo(): rcParams (fuente sans, tamaños para A4 y proyección).
- C: paleta semántica común (capas del modelo semántico, entorno, día/noche, series).
- comprobar_solapes(fig): dibuja la figura, recoge la caja de todos los textos realmente dibujados
  (suptitle, títulos, etiquetas de ejes, ticklabels, anotaciones, textos de leyenda, clabel...) y de las
  leyendas, y devuelve/imprime:
    * pares de textos que se solapan,
    * textos fuera de la figura,
    * textos de datos (ax.text, annotate, clabel) que se salen de su eje,
    * leyendas que tapan textos ajenos a la leyenda.
  Un texto se puede excluir de la comprobación «fuera del eje» con t.set_gid("fuera_ok") (p. ej. una
  etiqueta colocada a propósito en el margen) y de toda la comprobación con t.set_gid("ignorar").
- guardar(fig, ruta): comprobar_solapes + savefig(dpi=200, bbox_inches="tight", pad_inches=0.08) y añade
  una línea al informe de solapes (una entrada por figura, la última prevalece). Por defecto el informe es
  solapes_figuras.jsonl en la carpeta de la figura; se cambia con la variable de entorno ESTILO_INFORME
  (p. ej. ESTILO_INFORME=../datos/solapes_figuras.jsonl) o con el argumento informe=ruta.
"""
import json, os, time
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.text as mtext

DPI = 200
TAM_TITULO_FIGURA = 13
TAM_ETIQUETA_EJE = 10.5
TAM_MARCA_EJE = 9.5
TAM_TITULO_LEYENDA = 9.5
OPACIDAD_LEYENDA = 0.92
GROSOR_REJILLA = 0.6
GROSOR_TRAMA = 0.6
MARGEN_GUARDADO = 0.08
LARGO_DESC = 45
MAX_PARES_MOSTRADOS = 15
# Informe de solapes: None = junto a cada figura (solapes_figuras.jsonl); ESTILO_INFORME lo fija para todo el proyecto
INFORME = Path(os.environ["ESTILO_INFORME"]) if os.environ.get("ESTILO_INFORME") else None

# ---------------------------------------------------------------- paleta semántica
# Coherente con ../Colores/colores.json (lenguaje visual del máster). Los nombres FG, CV y GRB son las capas del
# volumen de vuelo (geografía de vuelo, volumen de contingencia y área de amortiguación); en otro trabajo se
# pueden reutilizar para tres capas anidadas cualesquiera, explicándolo en la leyenda.
C = dict(
    FG="#1F5FA8",            # geografía de vuelo: azul
    CV="#D08A12",            # volumen de contingencia: ámbar
    GRB="#A3265F",           # área de amortiguación / límite de la zona controlada: magenta
    edificio="#6b7894",      # edificio: gris azulado
    edificio_claro="#9aa8be",
    edificio_borde="#16233A",
    calzada="#d62728",       # calzada: rojo
    tranvia="#7b4fb0",       # tranvía: morado
    arbol="#2E7D4F",         # árboles: verde
    dia="#E0A526",           # día: ámbar
    noche="#27348B",         # noche: azul
    upv="#A3265F",           # acento corporativo (magenta UPV) solo como acento
    texto="#1f2328",
    gris="#52514e",
    gris_claro="#9a9893",
    rejilla="#e3e3e0",
    alerta="#e34948",
)
# series categóricas (orden fijo)
SERIE = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#c43c8a", "#7a8a1a"]


def _coma_decimal():
    """Marcas de los ejes con coma decimal (0,5) y sin separador de miles, sin depender del locale del sistema."""
    import matplotlib.ticker as mt
    if getattr(mt.ScalarFormatter, "_coma", False):
        return
    orig = mt.ScalarFormatter._format_maybe_minus_and_locale

    def nuevo(self, fmt, arg):
        return orig(self, fmt, arg).replace(".", ",")
    mt.ScalarFormatter._format_maybe_minus_and_locale = nuevo
    mt.ScalarFormatter._coma = True


def aplicar_estilo():
    _coma_decimal()
    plt.rcParams.update({
        # lista de familias: matplotlib usa DejaVu Sans como respaldo glifo a glifo (flechas, superíndices...)
        "font.family": ["Arial", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "normal",
        "figure.titlesize": TAM_TITULO_FIGURA,
        "figure.titleweight": "bold",
        "axes.labelsize": TAM_ETIQUETA_EJE,
        "xtick.labelsize": TAM_MARCA_EJE,
        "ytick.labelsize": TAM_MARCA_EJE,
        "legend.fontsize": 9,
        "legend.title_fontsize": TAM_TITULO_LEYENDA,
        "legend.framealpha": OPACIDAD_LEYENDA,
        "legend.edgecolor": "0.75",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "grid.color": C["rejilla"],
        "grid.linewidth": GROSOR_REJILLA,
        "axes.edgecolor": "0.35",
        "axes.labelcolor": C["texto"],
        "text.color": C["texto"],
        "xtick.color": "0.25",
        "ytick.color": "0.25",
        "axes.formatter.use_locale": False,
        "savefig.dpi": DPI,
        "savefig.bbox": "tight",
        "savefig.pad_inches": MARGEN_GUARDADO,
        "figure.dpi": 100,
        "hatch.linewidth": GROSOR_TRAMA,
    })


# ---------------------------------------------------------------- comprobador de solapes
def _textos_dibujados(fig):
    """Dibuja la figura y devuelve [(Text, bbox)] de los textos realmente dibujados y no vacíos."""
    dib = []
    orig = mtext.Text.draw

    def rec(self, renderer):
        orig(self, renderer)
        try:
            if self.get_visible() and self.get_text().strip() and self.get_gid() != "ignorar":
                # solo la caja del texto (en Annotation, get_window_extent incluye también la flecha)
                bb = mtext.Text.get_window_extent(self, renderer)
                if bb.width > 0 and bb.height > 0:
                    dib.append((self, bb))
        except Exception:
            pass
    mtext.Text.draw = rec
    try:
        fig.canvas.draw()
    finally:
        mtext.Text.draw = orig
    # un mismo Text puede dibujarse dos veces (p. ej. ejes 3D): se queda la última
    vistos = {}
    for t, bb in dib:
        vistos[id(t)] = (t, bb)
    return list(vistos.values())


def _inter(a, b, tol=1.0):
    w = min(a.x1, b.x1) - max(a.x0, b.x0)
    h = min(a.y1, b.y1) - max(a.y0, b.y0)
    return w > tol and h > tol


def _desc(t):
    s = t.get_text().replace("\n", " ")
    return (s[:LARGO_DESC] + "…") if len(s) > LARGO_DESC + 1 else s


def comprobar_solapes(fig, nombre="", imprimir=True, lienzo_ampliado=False):
    textos = _textos_dibujados(fig)
    r = fig.canvas.get_renderer()
    fb = fig.bbox
    leyendas = [lg for lg in fig.legends]
    for ax in fig.axes:
        lg = ax.get_legend()
        if lg is not None and lg.get_visible():
            leyendas.append(lg)
    de_leyenda = {}
    for k, lg in enumerate(leyendas):
        for t in list(lg.get_texts()) + [lg.get_title()]:
            de_leyenda[id(t)] = k
    ejes3d = [ax for ax in fig.axes if ax.name == "3d"]
    # 1) pares de textos solapados
    pares = []
    n = len(textos)
    for i in range(n):
        ti, bi = textos[i]
        for j in range(i + 1, n):
            tj, bj = textos[j]
            if _inter(bi, bj):
                pares.append((_desc(ti), _desc(tj), ti.axes in ejes3d or tj.axes in ejes3d))
    # 2) fuera de la figura
    # con lienzo_ampliado, guardar() recorta con una caja que contiene todos los textos dibujados, así que un
    # texto fuera del lienzo inicial (p. ej. una leyenda a la derecha de los ejes) sale entero en el PNG
    fuera_fig = [] if lienzo_ampliado else [_desc(t) for t, bb in textos if t.get_gid() != "fuera_ok" and (
                 bb.x0 < fb.x0 - 1 or bb.y0 < fb.y0 - 1 or bb.x1 > fb.x1 + 1 or bb.y1 > fb.y1 + 1)]
    # 3) textos de datos fuera de su eje
    fuera_eje = []
    dib = {id(t): bb for t, bb in textos}
    for ax in fig.axes:
        cand = list(ax.texts)
        for ch in ax.get_children():
            cand += list(getattr(ch, "labelTexts", []))
        abb = ax.bbox
        for t in cand:
            if id(t) not in dib or t.get_gid() == "fuera_ok":
                continue
            bb = dib[id(t)]
            if bb.x0 < abb.x0 - 1 or bb.y0 < abb.y0 - 1 or bb.x1 > abb.x1 + 1 or bb.y1 > abb.y1 + 1:
                fuera_eje.append(_desc(t))
    # 4) leyendas que tapan textos
    ley_txt = []
    for k, lg in enumerate(leyendas):
        lb = lg.get_window_extent(r)
        for t, bb in textos:
            if de_leyenda.get(id(t)) == k:
                continue
            if _inter(lb, bb):
                ley_txt.append(_desc(t))
    # 5) leyendas que se solapan entre sí
    for a in range(len(leyendas)):
        for b in range(a + 1, len(leyendas)):
            if _inter(leyendas[a].get_window_extent(r), leyendas[b].get_window_extent(r)):
                ley_txt.append("<leyenda contra leyenda>")
    res = dict(figura=nombre, textos=len(textos), pares_solapados=[p[:2] for p in pares],
               pares_en_3d=sum(p[2] for p in pares), fuera_figura=fuera_fig, fuera_eje=fuera_eje,
               leyenda_tapa_texto=ley_txt)
    res["total"] = len(pares) + len(fuera_fig) + len(fuera_eje) + len(ley_txt)
    if imprimir:
        print(f"[solapes] {nombre or 'figura'}: {res['textos']} textos · {len(pares)} pares solapados"
              f"{' (' + str(res['pares_en_3d']) + ' en ejes 3D)' if res['pares_en_3d'] else ''} · "
              f"{len(fuera_fig)} fuera de la figura · {len(fuera_eje)} fuera del eje · {len(ley_txt)} tapados por leyenda")
        for a, b in res["pares_solapados"][:MAX_PARES_MOSTRADOS]:
            print(f"    solape: «{a}» / «{b}»")
        for s in fuera_fig[:10]:
            print(f"    fuera de la figura: «{s}»")
        for s in fuera_eje[:10]:
            print(f"    fuera del eje: «{s}»")
        for s in ley_txt[:10]:
            print(f"    tapado por leyenda: «{s}»")
    return res


def _caja_guardado(fig, pad):
    from matplotlib.transforms import Bbox
    textos = _textos_dibujados(fig)
    r = fig.canvas.get_renderer()
    cajas = [fig.get_tightbbox(r)]                      # en pulgadas
    cajas += [bb.transformed(fig.dpi_scale_trans.inverted()) for _, bb in textos]
    u = Bbox.union(cajas)
    return Bbox.from_extents(u.x0 - pad, u.y0 - pad, u.x1 + pad, u.y1 + pad)


def sin_rayas(fig):
    """Cambia «–» y «—» por el guion corto «-» en todos los textos de la figura (también las etiquetas de los ejes,
    que solo existen después de dibujar)."""
    fig.canvas.draw()
    for ax in fig.axes:
        for eje in (ax.xaxis, ax.yaxis):
            lab = [t.get_text() for t in eje.get_ticklabels()]
            if any("\u2013" in x or "\u2014" in x for x in lab):
                eje.set_ticks(eje.get_ticklocs(), [x.replace("\u2013", "-").replace("\u2014", "-") for x in lab])
    for t in fig.findobj(mtext.Text):
        x = t.get_text()
        if "\u2013" in x or "\u2014" in x:
            t.set_text(x.replace("\u2013", "-").replace("\u2014", "-"))


def guardar(fig, ruta, dpi=DPI, cerrar=True, informe=True, **kw):
    ruta = Path(ruta)
    sin_rayas(fig)                      # estilo: guion corto «-» en lugar de «–» o «—» (p. ej. textos leídos de los JSON)
    fig.set_dpi(dpi)                    # se comprueba con la misma resolución con la que se guarda
    res = comprobar_solapes(fig, ruta.name, lienzo_ampliado=kw.get("bbox_inches", "tight") == "tight")
    if kw.get("bbox_inches", "tight") == "tight":
        # caja «tight» ampliada con la caja de todos los textos dibujados: en ejes 3D la caja tight de
        # matplotlib puede recortar etiquetas de eje (p. ej. la de z)
        kw["bbox_inches"] = _caja_guardado(fig, kw.pop("pad_inches", MARGEN_GUARDADO))
    fig.savefig(ruta, dpi=dpi, **kw)
    if informe:
        destino = Path(informe) if not isinstance(informe, bool) else (INFORME or ruta.parent / "solapes_figuras.jsonl")
        try:
            with open(destino, "a") as f:
                f.write(json.dumps(dict(res, fecha=time.strftime("%Y-%m-%d %H:%M:%S")), ensure_ascii=False) + "\n")
        except OSError:
            pass
    if cerrar:
        plt.close(fig)
    return res


def resumen_informe(ruta=None):
    """Última entrada por figura del informe jsonl -> dict nombre -> resultado."""
    out = {}
    ruta = ruta or INFORME or Path("figuras") / "solapes_figuras.jsonl"
    if Path(ruta).exists():
        for ln in open(ruta):
            try:
                d = json.loads(ln)
                out[d["figura"]] = d
            except Exception:
                pass
    return out
