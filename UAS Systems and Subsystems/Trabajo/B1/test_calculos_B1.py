"""Checks of the B1 sizing. Run: .venv/bin/python B1/test_calculos_B1.py"""
from pathlib import Path

from calculos_B1 import Params, size_aircraft

REF_ENERGY_TOLERANCE = 0.15
MASS_TOLERANCE_KG = 0.5


def check(params):
    m, _ = size_aircraft(params)
    value = {name: val for name, (val, _) in m.items()}
    closure = (value["Structure"] + value["PropulsionMass"] + value["HubMass"]
               + value["BatteryMass"] + value["Payload"])
    assert abs(closure - value["MTOW"]) < MASS_TOLERANCE_KG, "mass breakdown must add up to MTOW"
    assert value["EnergyKwh"] >= value["RequiredEnergy"], "battery below required energy"
    gap = abs(value["RefEnergy"] - value["RefUsable"]) / value["RefUsable"]
    assert gap < REF_ENERGY_TOLERANCE, f"model misses Pelican 2 energy (35 + 10 min) by {gap:.0%}"
    assert value["Icellpeak"] < params["cell_max_current"], "cell current above datasheet"
    assert value["TqStraight"] < params["motor_continuous_torque"], "cruise torque above rating"
    assert value["ClimbRateOEI"] > 0, "no climb with one motor out on continuous torque"
    assert value["TipMachCruise"] < params["tip_mach_limit"], "propeller tip too fast"
    assert value["RpmAtVmin"] > value["RpmMax"], "winding cannot reach full rpm at minimum voltage"
    assert value["TipClearTurn"] > 0, "wing tip below the crop in the headland turn"
    assert value["PassBankMax"] < params["turn_bank_angle"], "pass bank limit must be tighter"
    assert value["TwinPenalty"] > 0, "twin piston should stay lighter than the electric design"


if __name__ == "__main__":
    check(Params(Path(__file__).with_name("datos_B1.json")))
    print("OK")
