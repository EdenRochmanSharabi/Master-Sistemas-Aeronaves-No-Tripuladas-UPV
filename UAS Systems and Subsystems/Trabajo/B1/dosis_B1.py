"""Application rate of one tank: nitrogen it carries and area treated at the Pelican 2 rates."""
import sys
import time


def dose_macros(p, rate, spray_min):
    """Rate (L/ha) that empties the tank over the whole spraying time, and the usual rates."""
    nitrogen = rate * p["fertilizer_density"] * p["uan_nitrogen_fraction"]
    print(f"{time.strftime('%H:%M:%S')} [devlog] dosis_B1.dose_macros rate={rate:.2f} "
          f"n_kg_ha={nitrogen:.2f}", file=sys.stderr)
    macros = {"NitrogenKgHa": (nitrogen, 1), "NitrogenFraction": (100 * p["uan_nitrogen_fraction"], 0)}
    for label, key in (("Low", "ref_rate_low"), ("High", "ref_rate_high")):
        area = p["tank_volume"] / p[key]
        macros[f"Rate{label}"] = (p[key], 0)
        macros[f"AreaRate{label}"] = (area, 0)
        macros[f"SprayMinRate{label}"] = (spray_min * rate / p[key], 1)
    return macros
