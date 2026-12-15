"""Plan-view geometry of the B2 guidance animations (slides 10 to 13): geofence, bulb against skips, cells, avoidance.

Axes of the plot: x along the passes (0 to 1500 m), y across (0 to 540 m). Read by grabar_b2anim.py.
"""
import json
import math
import sys
import time

from calculos_3d import ROOT

HALF = 0.5
ARC_STEP_RAD = math.radians(10)
LIDAR_FOV = "fov_deg_nonrepetitive"


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] planta_b2.{point} {pairs}", file=sys.stderr)


def outward(p, q):
    """Unit outward normal of the edge p -> q of a counter-clockwise polygon."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    return dy / n, -dx / n


def buffer(poly, d):
    """Counter-clockwise polygon offset by d (outward if d > 0); corners that open up are rounded (Minkowski)."""
    out = []
    for i, v in enumerate(poly):
        a, b = poly[i - 1], poly[(i + 1) % len(poly)]
        n1, n2 = outward(a, v), outward(v, b)
        turn = (v[0] - a[0]) * (b[1] - v[1]) - (v[1] - a[1]) * (b[0] - v[0])
        if d * turn > 0:
            start = math.atan2(n1[1], n1[0])
            sweep = math.atan2(n1[0] * n2[1] - n1[1] * n2[0], n1[0] * n2[0] + n1[1] * n2[1])
            steps = max(1, math.ceil(abs(sweep) / ARC_STEP_RAD))
            out += [(v[0] + d * math.cos(start + sweep * k / steps), v[1] + d * math.sin(start + sweep * k / steps))
                    for k in range(steps + 1)]
        else:
            k = d / (1 + n1[0] * n2[0] + n1[1] * n2[1])
            out.append((v[0] + k * (n1[0] + n2[0]), v[1] + k * (n1[1] + n2[1])))
    return out


def area(poly):
    return HALF * sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))


def inside(pt, poly):
    hit = False
    for p, q in zip(poly, poly[1:] + poly[:1]):
        if (p[1] > pt[1]) != (q[1] > pt[1]) and pt[0] < p[0] + (pt[1] - p[1]) * (q[0] - p[0]) / (q[1] - p[1]):
            hit = not hit
    return hit


class B2Scenes:
    """Data of the four pieces: B3 plot and envelope, B2 turns and sensors, scenario of datos_3d.json (b2anim)."""

    def __init__(self, src, turns):
        self.src, self.turns = src, turns
        self.cfg = src.cfg["b2anim"]
        self.length, self.width = src.b3["mision"]["parcela_m"]
        self.lanes = round(self.width / turns.swath)

    def value(self, key):
        return self.cfg[key]["value"]

    def route(self, seq, joiner):
        """[x, y, z, spraying] along the passes of seq (heading +x first) linked by joiner (uturn or bulb)."""
        path, heading = [], 1
        for n, lane in enumerate(seq):
            y = (lane + HALF) * self.turns.swath
            xs = (0.0, float(self.length))[::heading]
            path += [[x, y, self.turns.low, 1] for x in xs]
            if n + 1 < len(seq):
                hop = joiner(xs[-1], y, heading, (seq[n + 1] - lane) * self.turns.swath)
                path += [[p[0], p[1], self.turns.high, 0] for p in hop]
            heading = -heading
        log("B2Scenes.route", passes=len(seq), points=len(path), joiner=joiner.__name__)
        return path

    def zone(self):
        x0, x1, y0, y1 = self.value("zona_excluida")
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def geofence(self):
        """B3 envelope with the excluded zone cut out of its corner (counter-clockwise)."""
        x0, x1, y0, y1 = self.src.b3["mision"]["envolventes_m"][1]
        zx0, _, zy0, _ = self.value("zona_excluida")
        return [(x0, y0), (x1, y0), (x1, zy0), (zx0, zy0), (zx0, y1), (x0, y1)]

    def overrun(self, path):
        return max(max(p[0] for p in path) - self.length, -min(p[0] for p in path))

    def plan(self):
        seq, _ = self.turns.order(self.lanes)
        path = self.route(seq, self.turns.uturn)
        return {"path": path, "overrun": self.overrun(path), "order": seq}

    def bulb_vs_skip(self):
        n = self.value("tramo_pasadas")
        seq, out = self.turns.order(self.lanes)
        bulb, skip = self.route(list(range(n)), self.turns.bulb), self.route(seq[:n], self.turns.uturn)
        b2 = self.src.macro("bulb_overrun")
        log("B2Scenes.bulb_vs_skip", bulb_overrun=round(self.overrun(bulb), 1), b2=b2,
            skip_overrun=round(self.overrun(skip), 1), out=out)
        return {"bulb": bulb, "skip": skip, "bulb_overrun": self.overrun(bulb), "skip_overrun": self.overrun(skip),
                "bulb_label": b2, "skip_label": self.turns.radius,
                "out": out, "back": out - 1, "lanes_shown": seq[:n]}

    def cells(self, view, aspect):
        """Cells of the view inside the geofence; blocked when a corner leaves the geofence shrunk by b/2."""
        half_span = self.src.macro("half_span")
        allowed = buffer(self.geofence(), -half_span)
        side = self.value("casilla") * self.turns.swath
        h = view["w"] * aspect
        cells = []
        for i in range(math.floor((view["cx"] - HALF * view["w"]) / side), math.ceil((view["cx"] + HALF * view["w"]) / side)):
            for j in range(math.floor((view["cy"] - HALF * h) / side), math.ceil((view["cy"] + HALF * h) / side)):
                x, y = i * side, j * side
                if not inside((x + HALF * side, y + HALF * side), self.geofence()):
                    continue
                corners = [(x, y), (x + side, y), (x, y + side), (x + side, y + side)]
                cells.append([x, y, int(not all(inside(c, allowed) for c in corners))])
        seq, _ = self.turns.order(self.lanes)
        log("B2Scenes.cells", side=side, cells=len(cells), blocked=sum(c[2] for c in cells), half_span=half_span)
        return {"half_span": half_span, "side": side, "cells": cells, "allowed": allowed,
                "zone_grown": buffer(self.zone(), half_span), "path": self.route(seq[-2:], self.turns.uturn)}

    def avoidance(self):
        """Climb over an unmapped obstacle seen by the LiDAR, then back down onto the pass."""
        t, obs = self.turns, self.value("obstaculo")
        rate, reach = self.src.macro("climb_rate"), self.src.macro("lidar_range")
        lidar = json.loads((ROOT / self.src.cfg["rutas"]["datos_B2"]).read_text(encoding="utf-8"))["sensors"]["livox_avia"]
        clear = obs["height"] + self.value("margen_obstaculo")
        run = (clear - t.low) * t.speed / rate
        detect = obs["x"] - reach
        back = obs["x"] + obs["radius"] + run
        xs = [min(0.0, detect), detect, detect + run, obs["x"] + obs["radius"], back, back + self.value("tras_obstaculo")]
        zs = [t.low, t.low, clear, clear, t.low, t.low]
        path = [[x, 0.0, z, int(z == t.low and (k == 0 or zs[k - 1] == t.low))] for k, (x, z) in enumerate(zip(xs, zs))]
        log("B2Scenes.avoidance", detect_x=detect, climb_run=round(run), clear=clear,
            above_before_obstacle=detect + run < obs["x"] - obs["radius"], total=round(xs[-1] - xs[0]))
        return {"path": path, "obstacle": obs, "clear": clear, "low": t.low, "range": reach,
                "fov_deg": lidar[LIDAR_FOV][0], "climb_rate": rate, "speed": t.speed}

    def build(self, aspect):
        pieces = self.cfg["piezas"]
        common = {"length": self.length, "width": self.width, "swath": self.turns.swath, "lanes": self.lanes,
                  "radius": self.turns.radius, "low": self.turns.low, "high": self.turns.high, "speed": self.turns.speed,
                  "geofence": self.geofence(), "zone": self.zone(), "road": self.value("camino")}
        return {"common": common, "b2_geovalla": self.plan(), "b2_bombilla_saltos": self.bulb_vs_skip(),
                "b2_casillas": self.cells(pieces["b2_casillas"]["view"], aspect), "b2_evasion": self.avoidance()}
