"""Pelican 2 reference: empty-mass fraction of the sizing and the energy check of the polar."""
import sys
import time

KMH_PER_MS = 3.6
S_PER_MIN = 60.0
J_PER_KWH = 3.6e6
W_PER_KW = 1000.0
PERCENT = 100.0


def reference_empty_fraction(p, electric):
    """Pelican 2 airframe + systems fraction, battery removed with our pack Wh/kg."""
    set_kwh = p["ref_battery_total"] / p["ref_battery_sets"]
    battery = set_kwh * W_PER_KW / electric.pack_wh_per_kg
    fraction = (p["ref_empty_with_battery"] - battery) / p["ref_gross_weight"]
    print(f"{time.strftime('%H:%M:%S')} [devlog] referencia_B1.reference_empty_fraction "
          f"battery_kg={battery:.1f} fe={fraction:.3f}", file=sys.stderr)
    return fraction, battery, set_kwh


def reference_macros(p, aero, props, electric, set_kwh):
    """Energy our polar predicts for Pelican 2 over its flight plus reserve, against its battery set."""
    v = p["spray_speed"] / KMH_PER_MS
    shaft = props.shaft_power(aero.drag(p["ref_gross_weight"], v), v)
    electric_w = shaft / electric.chain + p["avionics_power"] * W_PER_KW
    minutes = p["ref_endurance"] + p["ref_reserve"]
    energy = electric_w * minutes * S_PER_MIN / J_PER_KWH
    fresh = set_kwh * p["usable_soc_window"]
    aged = set_kwh * electric.window
    print(f"{time.strftime('%H:%M:%S')} [devlog] referencia_B1.reference_macros minutes={minutes} "
          f"kwh={energy:.2f} fresh={fresh:.2f} aged={aged:.2f}", file=sys.stderr)
    return {
        "RefPower": (electric_w / W_PER_KW, 1), "RefEnergy": (energy, 1), "RefMinutes": (minutes, 0),
        "RefEnergyFlight": (energy * p["ref_endurance"] / minutes, 1),
        "RefUsable": (fresh, 1), "RefUsableEOL": (aged, 1),
        "RefGap": (PERCENT * abs(energy / fresh - 1), 0),
        "RefGapEOL": (PERCENT * (energy / aged - 1), 0),
        "RefMinutesEOL": (aged / (electric_w / W_PER_KW) * S_PER_MIN, 0),
    }
