"""Headland turn flown at height: pull up, turn, descend; bank limits and wing-tip clearances.

The pass length comes from the study plot of B3 (B3/datos.json, longest side).
"""
import json
import math
import sys
import time
from pathlib import Path

PLOT_FILE = Path(__file__).resolve().parent.parent / "B3" / "datos.json"


class HeadlandTurn:
    """Climb from the pass height to the turn height at each headland; the climb is not recovered."""

    def __init__(self, p, pass_length):
        self.spray_height = p["spray_height"]
        self.turn_height = p["turn_height"]
        self.turn_bank = math.radians(p["turn_bank_angle"])
        self.tip_clearance = p["pass_tip_clearance"]
        self.turn_speed_margin = p["turn_min_speed_ratio"]
        self.g = p["gravity"]
        self.pass_length = pass_length

    @classmethod
    def from_plot(cls, p, plot_file=PLOT_FILE):
        with open(plot_file, encoding="utf-8") as fh:
            length = max(json.load(fh)["mision"]["parcela_m"])
        print(f"{time.strftime('%H:%M:%S')} [devlog] virajes_B1.HeadlandTurn.from_plot "
              f"pass_length={length}", file=sys.stderr)
        return cls(p, length)

    def rise(self):
        return self.turn_height - self.spray_height

    def count(self, spray_time, speed):
        """One turn per pass: passes of the plot length flown in the spraying time."""
        return round(spray_time * speed / self.pass_length)

    def climb_work(self, mass, turns):
        return turns * mass * self.g * self.rise()

    def tip_drop(self, span, bank):
        return span / 2 * math.sin(bank)

    def pass_bank_limit(self, span):
        """Largest bank in the pass that keeps the set clearance between wing tip and crop."""
        return math.degrees(math.asin((self.spray_height - self.tip_clearance) / (span / 2)))

    def zoom_height(self, speed, turn_stall):
        """Height gained trading speed down to the least turn speed (a margin over the turn stall)."""
        return (speed ** 2 - (self.turn_speed_margin * turn_stall) ** 2) / (2 * self.g)

    def macros(self, span, turns, pullup_rate, speed, turn_stall):
        drop = self.tip_drop(span, self.turn_bank)
        print(f"{time.strftime('%H:%M:%S')} [devlog] virajes_B1.HeadlandTurn.macros turns={turns} "
              f"drop={drop:.2f} bank_pass={self.pass_bank_limit(span):.1f}", file=sys.stderr)
        return {
            "TurnHeight": (self.turn_height, 0), "TurnRise": (self.rise(), 0),
            "TipDropTurn": (drop, 1), "TipClearTurn": (self.turn_height - drop, 1),
            "TipBelowCropAtPass": (drop - self.spray_height, 1),
            "PassTipClearance": (self.tip_clearance, 0),
            "PassBankMax": (self.pass_bank_limit(span), 0), "TurnCount": (turns, 0),
            "PassLengthBOne": (self.pass_length, 0), "PullUpRate": (pullup_rate, 1),
            "PullUpTime": (self.rise() / pullup_rate, 0),
            "TurnMinSpeed": (self.turn_speed_margin * turn_stall, 1),
            "ZoomHeight": (self.zoom_height(speed, turn_stall), 0),
        }
