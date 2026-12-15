"""Headland U-turns of B2 (skip pattern): the single turn of the giro clip and the whole plot of the patron piece.

Each turn: quarter arc of the B2 radius, straight leg, quarter arc onto the pass `offset` away; the aircraft climbs
from pass height to the B1 turn height over the first quarter arc and comes down over the last one (latex/B1.tex).
"""
import math
import sys
import time

import numpy as np

HALF = 0.5
TWO = 2
QUARTER_TURN = HALF * math.pi
ARC_STEP_M = 3.0
LANE_STEP_M = 25.0
KMH_TO_MS = 1 / 3.6


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] virajes_3d.{point} {pairs}", file=sys.stderr)


def arc(centre, radius, start, delta):
    """Points on a circle from angle start through delta (signed, radians), start excluded."""
    n = max(TWO, int(abs(delta) * radius / ARC_STEP_M))
    return [(centre[0] + radius * math.cos(start + delta * k / n), centre[1] + radius * math.sin(start + delta * k / n))
            for k in range(1, n + 1)]


class Turns:
    """B2 U-turn geometry with the B1 climb and bank profile."""

    def __init__(self, src):
        self.src = src
        b1 = src.b1
        self.radius = src.macro("turn_radius_b2")
        self.swath = b1["swath_width"]
        self.skip = int(src.macro("skip_passes"))
        self.low, self.high = b1["spray_height"], src.macro("turn_height")
        self.bank = b1["turn_bank_angle"]
        self.speed = b1["spray_speed"] * KMH_TO_MS
        self.roll = src.value("giro", "roll_in")
        self.lead = src.value("giro", "lead")

    def uturn(self, x_end, y, heading, offset):
        """(x, y, curved) from the end of a pass at (x_end, y) on heading +1/-1 to the pass at y + offset."""
        r, side = self.radius, math.copysign(1, offset)
        delta = side * heading * QUARTER_TURN
        pts = [(px, py, True) for px, py in arc((x_end, y + side * r), r, -side * QUARTER_TURN, delta)]
        leg_x = x_end + heading * r
        ys = np.arange(y + side * r, y + offset - side * r, side * ARC_STEP_M)[1:]
        pts += [(leg_x, float(py), False) for py in ys]
        start = 0 if heading > 0 else math.pi
        pts += [(px, py, True) for px, py in arc((x_end, y + offset - side * r), r, start, delta)]
        return pts

    def bulb(self, x_end, y, heading, offset):
        """(x, y) of the three-arc bulb of B2 (calculos_B2.TurnGeometry) onto the pass `offset` away."""
        r, side = self.radius, math.copysign(1, offset)
        rise = HALF * abs(offset) + r
        reach = math.sqrt((TWO * r) ** TWO - rise ** TWO)
        tilt = math.asin(rise / (TWO * r))
        pts = arc((0.0, -r), r, QUARTER_TURN, tilt - QUARTER_TURN)
        pts += arc((reach, HALF * abs(offset)), r, math.pi + tilt, TWO * math.pi - TWO * tilt)
        pts += arc((0.0, abs(offset) + r), r, -tilt, tilt - QUARTER_TURN)
        log("Turns.bulb", offset=offset, overrun=round(reach + r, 1), points=len(pts))
        return [(x_end + heading * u, y + side * v) for u, v in pts]

    def profile(self, pts, start):
        """Height and bank along one turn given as (x, y, curved) points that follow the point start."""
        s = np.cumsum([math.dist(p[:TWO], q[:TWO]) for p, q in zip([start] + pts, pts)])
        ramp = QUARTER_TURN * self.radius
        lift = np.minimum(1, np.minimum(s, s[-1] - s) / ramp)
        bank = np.zeros(len(pts))
        i = 0
        while i < len(pts):
            j = i
            while j < len(pts) and pts[j][TWO] == pts[i][TWO]:
                j += 1
            if pts[i][TWO]:
                into, left = s[i:j] - s[i], s[j - 1] - s[i:j]
                bank[i:j] = self.bank * np.minimum(1, np.minimum(into, left) / self.roll)
            i = j
        return [{"x": p[0], "y": p[1], "z": float(self.low + (self.high - self.low) * f), "bank": float(b)}
                for p, f, b in zip(pts, lift, bank)]

    def single(self):
        """The giro clip: lead-in pass, one turn onto the pass `skip` swaths away, lead-out pass."""
        offset = self.skip * self.swath
        inn = [{"x": float(x), "y": 0.0, "z": self.low, "bank": 0.0} for x in np.arange(-self.lead, 0, ARC_STEP_M)]
        turn = self.profile(self.uturn(0.0, 0.0, 1, offset), (0.0, 0.0))
        out = [{"x": float(x), "y": offset, "z": self.low, "bank": 0.0} for x in np.arange(-ARC_STEP_M, -self.lead, -ARC_STEP_M)]
        pts = inn + turn + out
        s = np.concatenate([[0], np.cumsum([math.dist((p["x"], p["y"]), (q["x"], q["y"])) for p, q in zip(pts, pts[1:])])])
        for p, si in zip(pts, s):
            p["s"] = float(si)
        length = sum(math.dist((p["x"], p["y"]), (q["x"], q["y"])) for p, q in zip(turn, turn[1:]))
        log("Turns.single", points=len(pts), offset=offset, turn_m=round(length), b2_mean=self.src.macros.get("vBdosSkipLength"))
        return {"points": pts, "radius": self.radius, "offset": offset, "turn_length": length, "swath": self.swath,
                "low": self.low, "high": self.high, "speed": self.speed, "skip": self.skip}

    def order(self, lanes):
        """Pass order jumping out and back: +out, -(out - 1), so every jump is at least the B2 skip minus one."""
        out = max(self.skip, lanes // TWO)
        seq = [i + k * out for i in range(lanes - out) for k in (0, 1)]
        seq = seq + [i for i in range(lanes) if i not in seq]
        jumps = [abs(b - a) for a, b in zip(seq, seq[1:])]
        log("Turns.order", lanes=lanes, out=out, min_jump=min(jumps), max_jump=max(jumps), covered=len(set(seq)))
        return seq, out

    def pattern(self, length, width):
        """The whole plot: passes in skip order joined by headland U-turns at the turn height."""
        lanes = round(width / self.swath)
        seq, out = self.order(lanes)
        path, heading = [], 1
        for n, lane in enumerate(seq):
            y = HALF * self.swath + lane * self.swath
            xs = np.arange(0, length + LANE_STEP_M, LANE_STEP_M)[::heading]
            path += [(float(x), y, self.low) for x in xs]
            if n + 1 < len(seq):
                offset = (seq[n + 1] - lane) * self.swath
                turn = self.profile(self.uturn(float(xs[-1]), y, heading, offset), (float(xs[-1]), y))
                path += [(p["x"], p["y"], p["z"]) for p in turn]
            heading = -heading
        overrun = max(max(p[0] for p in path) - length, -min(p[0] for p in path))
        log("Turns.pattern", lanes=lanes, points=len(path), overrun_m=round(overrun, 1))
        return {"plot": [length, width], "swath": self.swath, "radius": self.radius, "lanes": lanes, "order": seq,
                "out": out, "back": out - 1, "overrun": overrun, "path": path}
