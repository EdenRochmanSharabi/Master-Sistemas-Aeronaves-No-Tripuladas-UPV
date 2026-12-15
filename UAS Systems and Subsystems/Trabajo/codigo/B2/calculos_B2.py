"""B2 guidance figures: headland turn geometry, LiDAR warning time and sensor budget.

Reads B1/datos_B1.json (through the B1 model), B2/datos_B2.json and the plot size of
B3/datos.json; writes latex/generado/valores_B2.tex.
Run: .venv/bin/python B2/calculos_B2.py
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "B1"))
from calculos_B1 import Params, fmt, size_aircraft  # noqa: E402

KMH_PER_MS = 3.6
S_PER_MIN = 60.0
MA_PER_A = 1000.0
PERCENT = 100.0
VAT_ES = 0.21  # IVA general en España (Ley 37/1992, art. 90)
PRICED_ABROAD = {"us_d1_pro": "Radar", "ms5525dso": "Pitot"}
PENDING = "no publicado"
M2_PER_HA = 1e4
PLOT_BOX = 0
OPERATING_ENVELOPE = 1
SENSOR_MACRO = {"pixhawk_6x": "Pixhawk", "h_rtk_um982": "Gnss", "us_d1_pro": "Radar",
                "livox_avia": "Lidar", "ms5525dso": "Pitot"}


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class TurnGeometry:
    """Coordinated level turn of B1 and the two ways of linking spray passes."""

    def __init__(self, speed, bank_deg, gravity, swath):
        self.speed = speed
        self.swath = swath
        self.radius = speed ** 2 / (gravity * math.tan(math.radians(bank_deg)))

    def bulb_beta(self, offset):
        """Angle of the first and last arcs of the three-arc (Dubins CCC) bulb turn."""
        return math.acos((offset + 2 * self.radius) / (4 * self.radius))

    def bulb_length(self, offset):
        """Turn away, loop and turn back onto a pass closer than one turn diameter."""
        return self.radius * (math.pi + 4 * self.bulb_beta(offset))

    def u_turn_length(self, offset):
        """Two quarter turns and a straight leg onto a pass at least one diameter away."""
        return math.pi * self.radius + (offset - 2 * self.radius)

    def bulb_overrun(self, offset):
        """How far the bulb turn reaches past the end of the pass (top of its middle arc)."""
        return self.radius + math.sqrt((2 * self.radius) ** 2 - (offset / 2 + self.radius) ** 2)

    def min_jump(self):
        """Fewest swaths a U-turn (diameter 2R) can jump."""
        return math.ceil(2 * self.radius / self.swath)

    def skip_order(self, passes):
        """Alternate jumps of ceil(n/2) and ceil(n/2)-1 swaths: 0, 15, 1, 16, ... 14, 29 for 30 passes."""
        out = math.ceil(passes / 2)
        order = [i + j for i in range(out) for j in (0, out) if i + j < passes]
        jumps = [abs(b - a) for a, b in zip(order, order[1:])]
        print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_B2.TurnGeometry.skip_order n={passes} "
              f"out={out} min_jump={min(jumps)} need={self.min_jump()}", file=sys.stderr)
        if min(jumps) < self.min_jump():
            raise ValueError(f"plot too narrow: jump {min(jumps)} < {self.min_jump()} swaths")
        return order, jumps


def sensor_power(sensor):
    if sensor.get("power_w") is not None:
        return sensor["power_w"]
    if sensor.get("current_ma") is not None:
        return sensor["supply_v"] * sensor["current_ma"] / MA_PER_A
    return None


def sensor_totals(sensors):
    """Known mass, power and price per currency of the B2 sensors, and what is missing."""
    mass = sum(s["mass_g"] for s in sensors.values() if s["mass_g"] is not None)
    powers = [sensor_power(s) for s in sensors.values()]
    prices = {}
    for s in sensors.values():
        if s["price"] is not None:
            prices[s["currency"]] = prices.get(s["currency"], 0) + s["price"]
    totals = {"mass_g": mass, "power_w": sum(p for p in powers if p is not None),
              "power_missing": sum(p is None for p in powers),
              "price_missing": sum(s["price"] is None for s in sensors.values()), "prices": prices}
    print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_B2.sensor_totals n={len(sensors)} "
          f"mass_g={mass:.1f} power_w={totals['power_w']:.2f} "
          f"power_missing={totals['power_missing']} price_missing={totals['price_missing']}",
          file=sys.stderr)
    return totals


def fmt_sheet(value):
    """A datasheet figure as published, with a decimal comma, or the pending mark."""
    return PENDING if value is None else f"{value:g}".replace(".", "{,}")


def fmt_dims(dims):
    if dims is None:
        return PENDING
    return r"\,$\times$\,".join(fmt_sheet(d) for d in dims)


def sensor_macros(sensors):
    macros = {}
    for key, name in SENSOR_MACRO.items():
        s = sensors[key]
        macros[f"Mass{name}"] = fmt_sheet(s["mass_g"])
        macros[f"Dims{name}"] = fmt_dims(s["dims_mm"])
        macros[f"Power{name}"] = fmt_sheet(sensor_power(s))
        macros[f"Price{name}"] = (s.get("price_label", PENDING) if s["price"] is None
                                  else f"{fmt_sheet(s['price'])} {s['currency']}")
    return macros


def euro_prices(sensors, fx):
    """Foreign list prices in euros at the ECB rate, without and with Spanish VAT."""
    per_eur = {"GBP": fx["GBP_por_EUR"], "USD": fx["USD_por_EUR"]}
    out = {}
    for key, name in PRICED_ABROAD.items():
        s = sensors[key]
        eur = s["price"] / per_eur[s["currency"]]
        out[f"{name}Eur"], out[f"{name}EurVat"] = (eur, 0), (eur * (1 + VAT_ES), 0)
        print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_B2.euro_prices sensor={key} "
              f"price={s['price']} {s['currency']} eur={eur:.2f}", file=sys.stderr)
    return out


def envelope_margin(mission):
    """Room the B3 operating envelope leaves past each end of the passes (the long side of the plot)."""
    west, east, _, _ = mission["envolventes_m"][PLOT_BOX]
    env_west, env_east, _, _ = mission["envolventes_m"][OPERATING_ENVELOPE]
    return min(west - env_west, env_east - east)


def pattern_macros(turn, v, passes, pass_time, margin):
    """Skip pattern over the whole plot against all-bulb turns: lengths, times, turn share, overrun."""
    order, jumps = turn.skip_order(passes)
    out, back = max(jumps), min(jumps)
    out_len, back_len = turn.u_turn_length(out * turn.swath), turn.u_turn_length(back * turn.swath)
    skip_total = sum(turn.u_turn_length(j * turn.swath) for j in jumps)
    bulb = turn.bulb_length(turn.swath)
    turns, spray = len(jumps), len(order) * pass_time
    print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_B2.pattern_macros turns={turns} out={out} "
          f"back={back} out_len={out_len:.1f} back_len={back_len:.1f} margin={margin}", file=sys.stderr)
    return {
        "BulbLength": (bulb, 0), "BulbTime": (bulb / v, 1),
        "BulbOverrun": (turn.bulb_overrun(turn.swath), 0),
        "BulbShare": (PERCENT * turns * bulb / v / (turns * bulb / v + spray), 0),
        "MinJump": (turn.min_jump(), 0), "MinJumpM": (turn.min_jump() * turn.swath, 0),
        "SkipPasses": (out, 0), "SkipBack": (back, 0),
        "SkipOutCount": (jumps.count(out), 0), "SkipBackCount": (jumps.count(back), 0),
        "PlotTurns": (turns, 0),
        "SkipOutLength": (out_len, 0), "SkipOutTime": (out_len / v, 1),
        "SkipBackLength": (back_len, 0), "SkipBackTime": (back_len / v, 1),
        "SkipLength": (skip_total / turns, 0), "SkipTime": (skip_total / turns / v, 1),
        "SkipShare": (PERCENT * skip_total / v / (skip_total / v + spray), 0),
        "SkipOverrun": (turn.radius, 0), "EnvelopeMargin": (margin, 0),
    }


def guidance_macros(p, b1, b2, mission):
    v = p["spray_speed"] / KMH_PER_MS
    turn = TurnGeometry(v, p["turn_bank_angle"], p["gravity"], p["swath_width"])
    plot = mission["parcela_m"]
    pass_length, plot_width = max(plot), min(plot)
    pass_time = pass_length / v
    passes = math.floor(plot_width / turn.swath)
    lidar = b2["sensors"]["livox_avia"]
    radar = b2["sensors"]["us_d1_pro"]
    warn = lidar["range_m_10pct"] / v
    climb_rate = b1["ClimbRate"][0]
    rpm = b1["RpmCruise"][0]
    airframe = b2["airframe_from_B1"]
    tank_inertia = b1["Payload"][0] * airframe["tank_radius_of_gyration_m"]["value"] ** 2
    roll_inertia = airframe["inertia_full_kgm2"]["Ixx"][0]
    print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_B2.guidance_macros v={v:.2f} "
          f"R={turn.radius:.1f} passes={passes} warn_s={warn:.2f}", file=sys.stderr)
    return {
        "TurnRadius": (turn.radius, 0), "TurnDiameter": (2 * turn.radius, 0),
        "DiameterSwaths": (2 * turn.radius / turn.swath, 1),
        **pattern_macros(turn, v, passes, pass_time, envelope_margin(mission)),
        "PassLength": (pass_length, 0), "PlotWidth": (plot_width, 0),
        "PlotPasses": (passes, 0), "PassTime": (pass_time, 1),
        "BOneTurnShare": (PERCENT * p["turn_time_fraction"], 0),
        "LidarRangeLow": (lidar["range_m_10pct"], 0), "LidarRangeHigh": (lidar["range_m_80pct_0klx"], 0),
        "LidarWarn": (warn, 1), "LidarWarnHigh": (lidar["range_m_80pct_0klx"] / v, 1),
        "WarnClimb": (warn * climb_rate, 0),
        "RadarMax": (radar["range_max_m"], 0), "TransitHeight": (p["climb_height"], 0),
        "GeofenceHalfSpan": (b1["Span"][0] / 2, 1),
        "PropRotHz": (rpm / S_PER_MIN, 0), "BladePassHz": (rpm / S_PER_MIN * p["propeller_blades"], 0),
        "TankInertia": (tank_inertia, 0), "RollInertia": (roll_inertia, 0),
        "TankInertiaShare": (PERCENT * tank_inertia / roll_inertia, 1),
        "TankRadiusGyration": (airframe["tank_radius_of_gyration_m"]["value"], 1),
        "PlotHa": (pass_length * plot_width / M2_PER_HA, 0),
        "MassRatio": (b1["MTOW"][0] / b1["EmptyMass"][0], 2),
        "AvionicsBudgetW": (p["avionics_power"] * MA_PER_A, 0),
    }


def tikz_macros(p, b1, airframe):
    """Plain dot-decimal numbers for drawing the headland turns and the planform to scale."""
    turn = TurnGeometry(p["spray_speed"] / KMH_PER_MS, p["turn_bank_angle"], p["gravity"], p["swath_width"])
    beta = math.degrees(turn.bulb_beta(turn.swath))
    tail_area = airframe["horizontal_tail_area_m2"]["value"]
    tail_span = math.sqrt(airframe["horizontal_tail_aspect_ratio"]["value"] * tail_area)
    return {"BdosTikzR": f"{turn.radius:.1f}", "BdosTikzBeta": f"{beta:.1f}",
            "BdosTikzSwath": f"{turn.swath:g}",
            "BdosTikzSpan": f"{b1['Span'][0]:.2f}", "BdosTikzChord": f"{b1['Chord'][0]:.2f}",
            "BdosTikzProp": f"{p['propeller_diameter']:g}",
            "BdosTikzLength": f"{airframe['fuselage_length_m']['value']:g}",
            "BdosTikzTailArm": f"{airframe['tail_arm_m']['value']:g}",
            "BdosTikzTailSpan": f"{tail_span:.2f}", "BdosTikzTailChord": f"{tail_area / tail_span:.2f}",
            "BdosPropDiameter": fmt(p["propeller_diameter"], 1), "BdosTankLitres": fmt(p["tank_volume"], 0),
            "BdosSwath": fmt(p["swath_width"], 0)}


def build_macros(p, b2, mission, fx):
    b1, _ = size_aircraft(p)
    numeric = {**guidance_macros(p, b1, b2, mission), **euro_prices(b2["sensors"], fx)}
    macros = {f"Bdos{k}": fmt(val, dec) for k, (val, dec) in numeric.items()}
    macros.update({f"Bdos{k}": val for k, val in sensor_macros(b2["sensors"]).items()})
    totals = sensor_totals(b2["sensors"])
    macros["BdosSensorMass"] = fmt(totals["mass_g"], 0)
    macros["BdosSensorPower"] = fmt(totals["power_w"], 1)
    macros["BdosPowerMissing"] = str(totals["power_missing"])
    macros["BdosPriceMissing"] = str(totals["price_missing"])
    macros.update(tikz_macros(p, b1, b2["airframe_from_B1"]))
    macros["BdosSensorPrice"] =" + ".join(f"{fmt_sheet(round(v, 2))} {c}" for c, v in sorted(totals["prices"].items()))
    return macros


def write_macros(path, macros):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"\\newcommand{{\\v{name}}}{{{val}}}" for name, val in macros.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_B2.write_macros file={path.name} "
          f"n={len(macros)}", file=sys.stderr)


def main():
    p = Params(ROOT / "B1" / "datos_B1.json")
    b2 = load_json(ROOT / "B2" / "datos_B2.json")
    b3 = load_json(ROOT / "B3" / "datos.json")
    macros = build_macros(p, b2, b3["mision"], b3["cambio_moneda"])
    write_macros(ROOT / "latex" / "generado" / "valores_B2.tex", macros)
    for name, val in macros.items():
        print(f"{name:24s} {val}")


if __name__ == "__main__":
    main()
