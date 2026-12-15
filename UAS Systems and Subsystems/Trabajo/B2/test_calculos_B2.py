"""Checks of the B2 guidance figures. Run: .venv/bin/python B2/test_calculos_B2.py"""
import math
import sys
import time

from calculos_B2 import (ROOT, KMH_PER_MS, VAT_ES, TurnGeometry, envelope_margin, euro_prices,
                         load_json, sensor_totals)
from calculos_B1 import Params, size_aircraft

RADIUS_TOLERANCE_M = 0.5


def check_turns(p):
    b1, _ = size_aircraft(p)
    turn = TurnGeometry(p["spray_speed"] / KMH_PER_MS, p["turn_bank_angle"], p["gravity"], p["swath_width"])
    assert abs(turn.radius - b1["TurnRadius"][0]) < RADIUS_TOLERANCE_M, "B2 radius differs from B1"
    assert 2 * turn.radius > turn.swath, "adjacent pass reachable with a plain U-turn"
    assert abs(turn.bulb_length(2 * turn.radius) - math.pi * turn.radius) < 1e-6, "bulb must tend to a U-turn"
    assert turn.bulb_length(turn.swath) > math.pi * turn.radius, "bulb shorter than a U-turn"
    print(f"{time.strftime('%H:%M:%S')} [devlog] test_calculos_B2.check_turns R={turn.radius:.1f}",
          file=sys.stderr)


def check_pattern(p, mission):
    """The skip order flies every pass once, every jump fits a U-turn and no turn leaves the B3 envelope."""
    turn = TurnGeometry(p["spray_speed"] / KMH_PER_MS, p["turn_bank_angle"], p["gravity"], p["swath_width"])
    passes = math.floor(min(mission["parcela_m"]) / turn.swath)
    order, jumps = turn.skip_order(passes)
    assert sorted(order) == list(range(passes)), "pattern misses or repeats a pass"
    assert min(jumps) * turn.swath >= 2 * turn.radius, "a jump narrower than one turn diameter"
    margin = envelope_margin(mission)
    assert turn.radius <= margin, "U-turn leaves the B3 envelope"
    assert turn.bulb_overrun(turn.swath) > margin, "bulb turn would fit: pattern choice must be revisited"
    mean_skip = sum(turn.u_turn_length(j * turn.swath) for j in jumps) / len(jumps)
    assert mean_skip < turn.bulb_length(turn.swath), "skipping should beat the bulb turn"
    for n in (passes - 1, passes + 1):
        odd_order, _ = turn.skip_order(n)
        assert sorted(odd_order) == list(range(n)), f"pattern breaks for {n} passes"
    print(f"{time.strftime('%H:%M:%S')} [devlog] test_calculos_B2.check_pattern n={passes} "
          f"jumps={sorted(set(jumps))} margin={margin}", file=sys.stderr)


def check_sensors(p, b2):
    sensors = b2["sensors"]
    totals = sensor_totals(sensors)
    assert totals["mass_g"] == sum(s["mass_g"] for s in sensors.values() if s["mass_g"] is not None)
    assert sensors["us_d1_pro"]["range_max_m"] >= p["climb_height"], "radar blind at transit height"
    assert totals["power_w"] < p["avionics_power"] * 1000, "sensors alone exceed the B1 avionics budget"


def check_prices(b2, fx):
    """Radar priced in GBP and Pitot in USD convert at their own ECB rate, VAT on top."""
    prices = euro_prices(b2["sensors"], fx)
    radar = b2["sensors"]["us_d1_pro"]
    assert abs(prices["RadarEur"][0] * fx["GBP_por_EUR"] - radar["price"]) < 1e-9, "radar rate"
    assert abs(prices["PitotEurVat"][0] / prices["PitotEur"][0] - (1 + VAT_ES)) < 1e-9, "VAT"


if __name__ == "__main__":
    params = Params(ROOT / "B1" / "datos_B1.json")
    b3_data = load_json(ROOT / "B3" / "datos.json")
    b2_data = load_json(ROOT / "B2" / "datos_B2.json")
    check_turns(params)
    check_pattern(params, b3_data["mision"])
    check_sensors(params, b2_data)
    check_prices(b2_data, b3_data["cambio_moneda"])
    print("OK")
