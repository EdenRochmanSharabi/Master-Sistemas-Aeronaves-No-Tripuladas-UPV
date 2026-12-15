"""Composes the L1 / TECS guidance figure: the two Blender panels side by side, with path, angles and labels.

Run from the project root after blender/guiado.py (generar.py guiado does both):
  .venv/bin/python presentacion/3d/componer_guiado.py
"""
import json
import math
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import patheffects  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG = HERE / "datos_3d.json"
sys.path.insert(0, str(HERE.parent))
from estilo_figuras import aplicar_estilo  # noqa: E402

DPI = 100
PT_PER_IN = 72
PANELS = ("l1", "tecs")
TITLES = {"l1": "L1 · alabeo φ", "tecs": "TECS · cabeceo θ (y par)"}
SYMBOLS = {"l1": ("φ", "bank_deg", 0), "tecs": ("θ", "pitch_deg", 1)}
DASH = (0, (3, 2))
ARC_STEPS = 40
ARROW_SCALE = 6
LINE_LABEL_AT = 0.35
LINE_LABEL_RISE_PX = 18
NOTE_SCALE = 0.7
BOX_PAD = 0.35
BOX_ALPHA = 0.88
HALO = 2.2
CUBIC = 3
HANDLE = 0.5
CURVE_STEPS = 60
LABEL_SWING_RAD = 0.1


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] componer_guiado.{point} {pairs}", file=sys.stderr, flush=True)


def pt(px):
    return px * PT_PER_IN / DPI


def math_angle(c, p):
    """Angle of c->p with y up, from image pixels (y down)."""
    return math.atan2(-(p[1] - c[1]), p[0] - c[0])


def ray(c, a, r):
    return c[0] + r * math.cos(a), c[1] - r * math.sin(a)


def bezier(p0, p1, p2, p3):
    t = np.linspace(0, 1, CURVE_STEPS)[:, None]
    p0, p1, p2, p3 = (np.array(p) for p in (p0, p1, p2, p3))
    u = 1 - t
    pts = u ** CUBIC * p0 + CUBIC * u * u * t * p1 + CUBIC * u * t * t * p2 + t ** CUBIC * p3
    return [tuple(q) for q in pts]


class Panel:
    def __init__(self, ax, marks, x0, style, colours):
        self.ax, self.m, self.x0, self.s, self.c = ax, marks, x0, style, colours

    def p(self, name, i=0):
        x, y = self.m[name][i]
        return x + self.x0, y

    def points(self, name):
        return [self.p(name, i) for i in range(len(self.m[name]))]

    def line(self, pts, colour, dashed=True, arrow=False):
        xs, ys = zip(*pts)
        lw = pt(self.s["line_px"])
        self.ax.plot(xs, ys, color=colour, lw=lw, ls=DASH if dashed else "-", solid_capstyle="round",
                     path_effects=[patheffects.withStroke(linewidth=lw * HALO, foreground="white")])
        if arrow:
            self.ax.annotate("", xy=pts[-1], xytext=pts[-2],
                             arrowprops=dict(arrowstyle="-|>", color=colour, lw=pt(self.s["line_px"]),
                                             mutation_scale=ARROW_SCALE * pt(self.s["line_px"])))

    def angle(self, c, ref, body, inner, reach, symbol, value):
        """Horizon (dashed) and body (red) lines from radius inner to reach, red arc and the value under the horizon."""
        s, red = self.s, self.c["rojo"]
        a0 = math_angle(c, ref)
        turn = (math_angle(c, body) - a0 + math.pi) % math.tau - math.pi
        a1 = a0 + turn
        self.line([ray(c, a0, inner), ray(c, a0, reach)], self.c["grisosc"])
        self.line([ray(c, a1, inner), ray(c, a1, reach)], red, dashed=False)
        r = s["arc_fraction"] * reach
        self.line([ray(c, a0 + turn * k / ARC_STEPS, r) for k in range(ARC_STEPS + 1)], red, dashed=False)
        label = a0 - math.copysign(LABEL_SWING_RAD, turn)
        x, y = ray(c, label, r)
        above = math.sin(label) > math.sin(a0)
        self.ax.text(x, y, f"{symbol} = {value}°", color=red, fontsize=pt(s["value_px"]), weight="bold",
                     ha="center", va="bottom" if above else "top", bbox=dict(boxstyle=f"round,pad={BOX_PAD}", fc="white", ec="none",
                                                      alpha=BOX_ALPHA))
        log("Panel.angle", symbol=symbol, value=value, reach=round(reach), image_deg=round(math.degrees(a1 - a0), 1))

    def title(self, text):
        m = self.s["label_margin_px"]
        self.ax.text(self.x0 + m, m, text, color=self.c["grisosc"], fontsize=pt(self.s["label_px"]), weight="bold",
                     ha="left", va="top", bbox=dict(boxstyle=f"round,pad={BOX_PAD}", fc="white", ec="none",
                                                    alpha=BOX_ALPHA))


def bank(panel, value):
    """L1: dashed pass line, cyan capture path from the nose, bank angle on the lowered wing."""
    far, near = panel.points("line")
    panel.line([far, near], panel.c["grisosc"])
    lx, ly = (far[i] + LINE_LABEL_AT * (near[i] - far[i]) for i in (0, 1))
    panel.ax.text(lx, ly - LINE_LABEL_RISE_PX, "línea de pasada", color=panel.c["grisosc"],
                  fontsize=pt(panel.s["value_px"]) * NOTE_SCALE, ha="center", va="bottom",
                  bbox=dict(boxstyle=f"round,pad={BOX_PAD}", fc="white", ec="none", alpha=BOX_ALPHA))
    panel.line(panel.points("path"), panel.c["cian"], arrow=True)
    tips = sorted(panel.points("tips"), key=lambda q: q[1])
    raised, lowered = tips[0], tips[-1]
    left, right = sorted(panel.points("level"))
    toward = -1 if lowered[0] < raised[0] else 1
    ref = (raised[0] + toward * (right[0] - left[0]), raised[1] + toward * (right[1] - left[1]))
    reach = panel.s["reach_factor"] * math.dist(left, right) / 2
    panel.angle(raised, ref, lowered, 0, reach, "φ", value)


def pitch(panel, value):
    """TECS: cyan path level up to the tail, then from the nose along the body axis, over the tree and back down."""
    s = panel.s
    c, nose, tail = panel.p("pivot"), panel.p("axis"), panel.p("tail")
    top, left, right = panel.p("tree_top"), panel.p("tree_sides", 0), panel.p("tree_sides", 1)
    y_top = top[1] - s["tecs"]["clearance_px"]
    x_edge = panel.x0 + s["panel_width"]
    end = x_edge - s["tecs_end_margin_px"]
    ux, uy = ((nose[i] - c[i]) / math.dist(c, nose) for i in (0, 1))
    reach = HANDLE * (left[0] - nose[0])
    climb = bezier(nose, (nose[0] + ux * reach, nose[1] + uy * reach), (left[0] - reach, y_top), (top[0], y_top))
    drop = bezier((top[0], y_top), (right[0], y_top), (right[0] + HANDLE * (end - right[0]), c[1]), (end, c[1]))
    log("pitch.path", top=round(y_top), climb=len(climb), drop=len(drop))
    panel.line([(panel.x0, c[1]), tail], panel.c["cian"])
    panel.line(climb + drop + [(x_edge, c[1])], panel.c["cian"], arrow=True)
    inner = math.dist(c, nose)
    panel.angle(c, panel.p("level"), nose, inner, s["tecs"]["reach_factor"] * inner, "θ", value)


def main():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    s, colours = cfg["guiado_escena"], cfg["colores"]
    folder = ROOT / cfg["rutas"]["fotogramas"] / "guiado"
    marks = {k: json.loads((folder / f"{k}.json").read_text(encoding="utf-8")) for k in PANELS}
    images = [plt.imread(folder / f"{k}.png")[..., :3] for k in PANELS]
    w, h = sum(i.shape[1] for i in images), images[0].shape[0]
    s["panel_width"] = images[0].shape[1]
    log("main.load", panels=len(images), w=w, h=h)
    aplicar_estilo()
    plt.rcParams["savefig.bbox"] = "standard"
    fig = plt.figure(figsize=(w / DPI, h / DPI), dpi=DPI)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.imshow(np.hstack(images), extent=(0, w, h, 0), interpolation="none")
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    for i, k in enumerate(PANELS):
        panel = Panel(ax, marks[k], i * s["panel_width"], s, colours)
        symbol, key, decimals = SYMBOLS[k]
        (bank if k == "l1" else pitch)(panel, f"{marks[k][key]:.{decimals}f}".replace(".", ","))
        panel.title(TITLES[k])
    ax.axvline(s["panel_width"], color=colours["fondo_claro"], lw=pt(s["divider_px"]))
    out = ROOT / cfg["rutas"]["guiado"]
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=DPI)
    log("main.write", path=out.name, w=w, h=h)


if __name__ == "__main__":
    main()
