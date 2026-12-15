"""B1 sizing of the mission D agricultural UAV: mass, aerodynamics, energy, battery and propulsion.

Reads every input from datos_B1.json and writes LaTeX macros and a CSV for the report.
Run: .venv/bin/python B1/calculos_B1.py [--datos ...] [--salida ...]
"""
import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

from combustion_B1 import PistonPlant
from dosis_B1 import dose_macros
from referencia_B1 import reference_empty_fraction, reference_macros
from virajes_B1 import HeadlandTurn

KMH_PER_MS = 3.6
S_PER_MIN = 60.0
J_PER_KWH = 3.6e6
J_PER_WH = 3600.0
W_PER_KW = 1000.0
G_PER_KG = 1000.0
MOHM_PER_OHM = 1000.0
MM3_PER_L = 1e6
M2_PER_HA = 1e4
KELVIN_OFFSET = 273.15
MS_PER_KT = 0.514444
SIZING_TOLERANCE_KG = 0.01
SIZING_MAX_ITER = 200
BISECTION_STEPS = 80
BISECTION_MAX_THRUST_N = 1e6
CLIMB_STALL_RATIO = 1.3
TAKEOFF_MEAN_SPEED_RATIO = 0.7
GROUND_EFFECT_FACTOR = 16.0
# Raymer eq. 12.48, Oswald factor of a straight wing
OSWALD_A, OSWALD_B, OSWALD_EXP, OSWALD_C = 1.78, 0.045, 0.68, 0.64
CURVE_MAX_SPEED = 51


def stamp():
    return time.strftime("%H:%M:%S")


class Params:
    """Named access to the values of datos_B1.json."""

    def __init__(self, path):
        with open(path, encoding="utf-8") as fh:
            self._params = json.load(fh)["params"]
        print(f"{stamp()} [devlog] calculos_B1.Params.init n={len(self._params)}", file=sys.stderr)

    def __getitem__(self, name):
        return self._params[name]["value"]


class Atmosphere:
    def __init__(self, p):
        temp = p["hot_day_temperature"] + KELVIN_OFFSET
        self.rho0 = p["sea_level_density"]
        self.rho = p["sea_level_pressure"] / (p["gas_constant_air"] * temp)
        self.sound_speed = math.sqrt(p["gamma_air"] * p["gas_constant_air"] * temp)
        self.g = p["gravity"]

    def tas(self, eas):
        return eas * math.sqrt(self.rho0 / self.rho)


class Aerodynamics:
    """Parabolic polar with Raymer CD0 and Oswald estimates and ground effect."""

    def __init__(self, p, atm):
        self.atm = atm
        self.aspect_ratio = p["aspect_ratio"]
        self.cl_max = p["cl_max_flaps"]
        self.stall_eas = p["stall_speed_flaps"]
        self.wing_loading = 0.5 * atm.rho0 * self.stall_eas ** 2 * self.cl_max
        self.cd0 = (p["skin_friction_equivalent"] * p["wetted_area_ratio"]
                    + p["spray_gear_drag_increment"])
        ar = self.aspect_ratio
        self.oswald = OSWALD_A * (1 - OSWALD_B * ar ** OSWALD_EXP) - OSWALD_C
        self.k = 1 / (math.pi * self.oswald * ar)
        self.spray_height = p["spray_height"]

    def wing(self, mass):
        area = mass * self.atm.g / self.wing_loading
        return area, math.sqrt(self.aspect_ratio * area)

    def ground_factor(self, span):
        x = (GROUND_EFFECT_FACTOR * self.spray_height / span) ** 2
        return x / (1 + x)

    def drag(self, mass, speed, load_factor=1.0, in_ground=False):
        area, span = self.wing(mass)
        q = 0.5 * self.atm.rho * speed ** 2
        cl = load_factor * mass * self.atm.g / (q * area)
        phi = self.ground_factor(span) if in_ground else 1.0
        return q * area * (self.cd0 + phi * self.k * cl ** 2)

    def max_lift_to_drag(self):
        return 0.5 / math.sqrt(self.cd0 * self.k)


class Propellers:
    """N propellers with actuator-disk thrust and tip-Mach-limited speed."""

    def __init__(self, p, atm):
        self.atm = atm
        self.count = p["motor_count"]
        self.diameter = p["propeller_diameter"]
        self.disk_area = self.count * math.pi * self.diameter ** 2 / 4
        self.profile_factor = p["propeller_profile_factor"]
        self.figure_of_merit = p["static_figure_of_merit"]
        self.tip_mach = p["tip_mach_limit"]
        self.design_j = p["design_advance_ratio"]

    def efficiency(self, thrust, speed):
        loading = thrust / (0.5 * self.atm.rho * speed ** 2 * self.disk_area)
        return self.profile_factor * 2 / (1 + math.sqrt(1 + loading))

    def shaft_power(self, thrust, speed):
        return thrust * speed / self.efficiency(thrust, speed)

    def thrust(self, shaft_power, speed):
        """Thrust from total shaft power, momentum theory with figure of merit."""
        ideal = self.figure_of_merit * shaft_power
        lo, hi = 0.0, BISECTION_MAX_THRUST_N
        for _ in range(BISECTION_STEPS):
            t = 0.5 * (lo + hi)
            vi = 0.5 * (-speed + math.sqrt(speed ** 2 + 2 * t / (self.atm.rho * self.disk_area)))
            lo, hi = (t, hi) if t * (speed + vi) < ideal else (lo, t)
        return lo

    def max_rps(self, speed):
        tip = self.tip_mach * self.atm.sound_speed
        return math.sqrt(tip ** 2 - speed ** 2) / (math.pi * self.diameter)

    def design_rps(self, speed):
        return speed / (self.design_j * self.diameter)

    def tip_mach_at(self, rps, speed):
        return math.hypot(math.pi * self.diameter * rps, speed) / self.atm.sound_speed


class Mission:
    """Mission D profile: climb, spray passes, headland turns and reserve."""

    def __init__(self, p, atm, aero, props, turns):
        self.atm, self.aero, self.props, self.turns = atm, aero, props, turns
        self.speed = p["spray_speed"] / KMH_PER_MS
        self.t_op = p["operation_time"] * S_PER_MIN
        self.turn_fraction = p["turn_time_fraction"]
        self.turn_count = turns.count((1 - self.turn_fraction) * self.t_op, self.speed)
        self.turn_n = 1 / math.cos(math.radians(p["turn_bank_angle"]))
        self.t_reserve = p["reserve_time"] * S_PER_MIN
        self.climb_rate = p["climb_rate"]
        self.t_climb = p["climb_height"] / p["climb_rate"]
        self.avionics = p["avionics_power"] * W_PER_KW

    def climb_speed(self):
        return self.atm.tas(CLIMB_STALL_RATIO * self.aero.stall_eas)

    def powers(self, mass):
        """Shaft power (W) of each phase at a fixed mass."""
        v, vc = self.speed, self.climb_speed()
        d = self.aero.drag
        climb_thrust = d(mass, vc) + mass * self.atm.g * self.climb_rate / vc
        return {
            "straight": self.props.shaft_power(d(mass, v, in_ground=True), v),
            "turn": self.props.shaft_power(d(mass, v, self.turn_n), v),
            "reserve": self.props.shaft_power(d(mass, v), v),
            "climb": self.props.shaft_power(climb_thrust, vc),
        }

    def shaft_energy(self, mass):
        """Sizing case: tank full during the whole mission (abort with load)."""
        pw = self.powers(mass)
        energy = (pw["climb"] * self.t_climb
                  + pw["straight"] * (1 - self.turn_fraction) * self.t_op
                  + pw["turn"] * self.turn_fraction * self.t_op
                  + pw["reserve"] * self.t_reserve + self.turn_climb(mass))
        return energy, pw

    def turn_climb(self, mass):
        """Shaft energy of the pull-ups to the turn height, at the turn propeller efficiency."""
        thrust = self.aero.drag(mass, self.speed, self.turn_n)
        return self.turns.climb_work(mass, self.turn_count) / self.props.efficiency(thrust, self.speed)

    def total_time(self):
        return self.t_climb + self.t_op + self.t_reserve

    def nominal_shaft_energy(self, mtow, payload):
        """Tank emptied evenly over the operation, one-second steps."""
        steps = int(self.t_op)
        energy = 0.0
        for i in range(steps):
            mass = mtow - payload * i / steps
            pw = self.powers(mass)
            energy += (pw["straight"] * (1 - self.turn_fraction) + pw["turn"] * self.turn_fraction
                       + self.turn_climb(mass) / steps)
        print(f"{stamp()} [devlog] calculos_B1.Mission.nominal_shaft_energy steps={steps} "
              f"kwh={energy / J_PER_KWH:.2f}", file=sys.stderr)
        empty = self.powers(mtow - payload)
        return energy + self.powers(mtow)["climb"] * self.t_climb + empty["reserve"] * self.t_reserve


class ElectricPlant:
    """Battery-electric: the variable mass is the battery pack."""

    name = "electric"

    def __init__(self, p):
        self.chain = p["motor_efficiency"] * p["inverter_efficiency"] * p["wiring_efficiency"]
        self.window = p["usable_soc_window"] * p["end_of_life_soh"]
        cell_wh = p["cell_capacity"] * p["cell_nominal_voltage"]
        self.pack_wh_per_kg = cell_wh / (p["cell_mass"] / G_PER_KG) * p["pack_cell_mass_fraction"]
        self.fixed_mass = p["motor_count"] * (p["motor_mass"] + p["inverter_mass"])
        self.added_mass = p["motor_count"] * p["variable_pitch_hub_mass"]

    def battery_energy(self, shaft_energy, avionics_energy):
        return (shaft_energy / self.chain + avionics_energy) / self.window

    def variable_mass(self, shaft_energy, avionics_energy, climb_power):
        wh = self.battery_energy(shaft_energy, avionics_energy) / J_PER_WH
        return wh / self.pack_wh_per_kg


class Sizer:
    """Fixed-point mass closure: MTOW = (payload + plant mass) / (1 - f_e)."""

    def __init__(self, mission, empty_fraction):
        self.mission = mission
        self.empty_fraction = empty_fraction

    def size(self, payload, plant):
        mass = 2 * payload
        for it in range(SIZING_MAX_ITER):
            shaft, pw = self.mission.shaft_energy(mass)
            avionics = self.mission.avionics * self.mission.total_time()
            variable = plant.variable_mass(shaft, avionics, pw["climb"])
            new = (payload + plant.added_mass + variable) / (1 - self.empty_fraction)
            if abs(new - mass) < SIZING_TOLERANCE_KG:
                print(f"{stamp()} [devlog] calculos_B1.Sizer.size.converged plant={plant.name} "
                      f"it={it} mtow={new:.1f}", file=sys.stderr)
                return {"mtow": new, "variable": variable, "shaft": shaft,
                        "avionics": avionics, "powers": self.mission.powers(new)}
            mass = new
        print(f"{stamp()} [devlog] calculos_B1.Sizer.size.diverged plant={plant.name} "
              f"mass={mass:.1f}", file=sys.stderr)
        raise RuntimeError("mass closure did not converge")


class BatteryDesign:
    """Cells in series and parallel, grouped in 12S modules and parallel packs."""

    def __init__(self, p, plant):
        self.p = p
        self.plant = plant

    def configure(self, required_j, peak_electric_w, cruise_electric_w):
        p = self.p
        ns, packs = p["series_cells"], p["parallel_packs"]
        cell_wh = p["cell_capacity"] * p["cell_nominal_voltage"]
        np_min = required_j / J_PER_WH / (ns * cell_wh)
        np_cells = packs * math.ceil(np_min / packs)
        cells = ns * np_cells
        cell_mass = cells * p["cell_mass"] / G_PER_KG
        cell_volume = math.pi * (p["cell_diameter"] / 2) ** 2 * p["cell_length"]
        v_min = ns * p["cell_bms_min_voltage"]
        r_pack = ns * p["cell_resistance"] / MOHM_PER_OHM / np_cells
        i_peak = peak_electric_w / v_min
        print(f"{stamp()} [devlog] calculos_B1.BatteryDesign.configure np_min={np_min:.2f} "
              f"np={np_cells} cells={cells}", file=sys.stderr)
        return {
            "np": np_cells, "cells": cells, "np_per_pack": np_cells // packs,
            "modules_per_pack": ns // p["cells_per_module_series"],
            "cells_per_module": p["cells_per_module_series"] * np_cells // packs,
            "v_nom": ns * p["cell_nominal_voltage"], "v_max": ns * p["cell_max_voltage"],
            "v_min": v_min, "v_cut": ns * p["cell_cutoff_voltage"],
            "capacity_ah": np_cells * p["cell_capacity"],
            "energy_kwh": cells * cell_wh / W_PER_KW,
            "usable_kwh": cells * cell_wh / W_PER_KW * self.plant.window,
            "required_kwh": required_j / J_PER_KWH,
            "cell_mass": cell_mass, "pack_mass": cell_mass / p["pack_cell_mass_fraction"],
            "volume_l": cells * cell_volume / MM3_PER_L / p["pack_cell_volume_fraction"],
            "max_power_kw": v_min * np_cells * p["cell_max_current"] / W_PER_KW,
            "i_peak": i_peak, "i_cell_peak": i_peak / np_cells,
            "i_cruise": cruise_electric_w / (ns * p["cell_nominal_voltage"]),
            "c_peak": i_peak / (np_cells * p["cell_capacity"]),
            "sag_peak": i_peak * r_pack, "r_pack_mohm": r_pack * MOHM_PER_OHM,
        }


class Performance:
    """Take-off roll, climb rates and motor operating points at MTOW."""

    def __init__(self, p, atm, aero, props, mission):
        self.p, self.atm, self.aero, self.props, self.mission = p, atm, aero, props, mission

    def motor_power(self, rps, torque):
        return min(self.p["motor_peak_power"] * W_PER_KW, torque * 2 * math.pi * rps)

    def takeoff(self, mtow):
        p, atm, aero = self.p, self.atm, self.aero
        v_lof = p["liftoff_stall_ratio"] * atm.tas(aero.stall_eas)
        v = TAKEOFF_MEAN_SPEED_RATIO * v_lof
        shaft = self.props.count * self.motor_power(self.props.max_rps(v), p["motor_peak_torque"])
        thrust = self.props.thrust(shaft, v)
        area, span = aero.wing(mtow)
        q = 0.5 * atm.rho * v ** 2
        cl = p["takeoff_ground_cl"]
        drag = q * area * (aero.cd0 + aero.ground_factor(span) * aero.k * cl ** 2)
        lift = q * area * cl
        accel = (thrust - drag - p["rolling_friction"] * (mtow * atm.g - lift)) / mtow
        return {"v_lof": v_lof, "shaft_kw": shaft / W_PER_KW,
                "static_thrust": self.props.thrust(shaft, 0.0),
                "ground_roll": v_lof ** 2 / (2 * accel)}

    def continuous_shaft(self, motors, speed):
        torque = self.p["motor_continuous_torque"]
        return motors * self.motor_power(self.props.max_rps(speed), torque)

    def climb_rate(self, mtow, motors, speed=None):
        vc = speed or self.mission.climb_speed()
        thrust = self.props.thrust(self.continuous_shaft(motors, vc), vc)
        return (thrust - self.aero.drag(mtow, vc)) * vc / (mtow * self.atm.g)

    def motor_points(self, powers):
        props, n = self.props, self.props.count
        v, vc = self.mission.speed, self.mission.climb_speed()
        rps_cruise, rps_climb = props.design_rps(v), props.max_rps(vc)

        def torque(power, rps, motors):
            return power / motors / (2 * math.pi * rps)

        return {
            "rpm_cruise": rps_cruise * S_PER_MIN, "rpm_max_static": props.max_rps(0) * S_PER_MIN,
            "rpm_climb": rps_climb * S_PER_MIN,
            "tip_mach_cruise": props.tip_mach_at(rps_cruise, v),
            "f_elec_cruise": rps_cruise * self.p["motor_pole_pairs"],
            "f_elec_max": props.max_rps(0) * self.p["motor_pole_pairs"],
            "torque_straight": torque(powers["straight"], rps_cruise, n),
            "torque_turn": torque(powers["turn"], rps_cruise, n),
            "torque_climb": torque(powers["climb"], rps_climb, n),
            "torque_climb_oei": torque(powers["climb"], rps_climb, n - 1),
            "cont_kw_climb": self.continuous_shaft(1, vc) / W_PER_KW,
        }


def power_curve(aero, props, perf, masses, stall):
    rows = []
    for v in [stall, *range(math.ceil(stall), CURVE_MAX_SPEED)]:
        row = {"v_kmh": v * KMH_PER_MS}
        for label, m in masses.items():
            row[label] = aero.drag(m, v) * v / W_PER_KW
        row["available"] = props.thrust(perf.continuous_shaft(props.count, v), v) * v / W_PER_KW
        rows.append(row)
    print(f"{stamp()} [devlog] calculos_B1.power_curve rows={len(rows)}", file=sys.stderr)
    return rows


def fmt(value, decimals):
    return f"{value:.{decimals}f}".replace(".", "{,}")


def write_outputs(out_dir, macros, curve):
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"\\newcommand{{\\v{name}}}{{{fmt(val, dec)}}}" for name, (val, dec) in macros.items()]
    (out_dir / "valores_B1.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(out_dir / "curva_potencia.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(curve[0]))
        writer.writeheader()
        writer.writerows(curve)
    print(f"{stamp()} [devlog] calculos_B1.write_outputs dir={out_dir.name} "
          f"macros={len(macros)} rows={len(curve)}", file=sys.stderr)


def size_aircraft(p):
    """Every design quantity of the B1 section, keyed by its macro name."""
    atm = Atmosphere(p)
    aero = Aerodynamics(p, atm)
    props = Propellers(p, atm)
    turns = HeadlandTurn.from_plot(p)
    mission = Mission(p, atm, aero, props, turns)
    electric = ElectricPlant(p)
    fe, ref_batt, ref_set = reference_empty_fraction(p, electric)
    sizer = Sizer(mission, fe)
    payload = p["tank_volume"] * p["fertilizer_density"]

    elec = sizer.size(payload, electric)
    twin = PistonPlant(p, electric.fixed_mass, engines=2)
    gas_twin = sizer.size(payload, twin)
    piston = PistonPlant(p, electric.fixed_mass)
    gas = sizer.size(payload, piston)
    mtow, pw = elec["mtow"], elec["powers"]
    perf = Performance(p, atm, aero, props, mission)
    to = perf.takeoff(mtow)

    required_j = electric.battery_energy(elec["shaft"], elec["avionics"])
    peak_elec = to["shaft_kw"] * W_PER_KW / electric.chain + mission.avionics
    cruise_elec = pw["straight"] / electric.chain + mission.avionics
    bat = BatteryDesign(p, electric).configure(required_j, peak_elec, cruise_elec)
    motors = perf.motor_points(pw)
    nominal_kwh = (mission.nominal_shaft_energy(mtow, payload) / electric.chain
                   + elec["avionics"]) / J_PER_KWH
    elec_kwh = (elec["shaft"] / electric.chain + elec["avionics"]) / J_PER_KWH

    area, span = aero.wing(mtow)
    v = mission.speed
    flow = p["tank_volume"] / ((1 - mission.turn_fraction) * mission.t_op / S_PER_MIN)
    rate = flow / (v * S_PER_MIN * p["swath_width"] / M2_PER_HA)
    drag_straight = aero.drag(mtow, v, in_ground=True)
    q = 0.5 * atm.rho * v ** 2
    batt_mass = elec["variable"]
    packs = p["parallel_packs"]
    stall_tas = atm.tas(aero.stall_eas)

    macros = {
        "Payload": (payload, 0), "MTOW": (mtow, 0), "MTOWpiston": (gas["mtow"], 0),
        "EmptyFraction": (fe, 3), "RefBattery": (ref_batt, 0), "RefSet": (ref_set, 0),
        "PackWhkg": (electric.pack_wh_per_kg, 0),
        "CellWhkg": (p["cell_capacity"] * p["cell_nominal_voltage"] / p["cell_mass"] * G_PER_KG, 0),
        "BatteryMass": (batt_mass, 0), "Structure": (fe * mtow - electric.fixed_mass, 0),
        "PropulsionMass": (electric.fixed_mass, 1), "EmptyMass": (mtow - payload, 0),
        "BatteryShare": (100 * batt_mass / mtow, 0), "PayloadShare": (100 * payload / mtow, 0),
        "RhoHot": (atm.rho, 3), "SoundHot": (atm.sound_speed, 1),
        "WingLoading": (aero.wing_loading, 0), "WingLoadingKg": (aero.wing_loading / atm.g, 1),
        "WingArea": (area, 1), "Span": (span, 1), "Chord": (area / span, 2),
        "CDzero": (aero.cd0, 3), "Oswald": (aero.oswald, 2), "Kind": (aero.k, 4),
        "LDmax": (aero.max_lift_to_drag(), 1), "GroundFactor": (aero.ground_factor(span), 2),
        "CLcruise": (mtow * atm.g / (q * area), 2), "DragStraight": (drag_straight, 0),
        "DragTurn": (aero.drag(mtow, v, mission.turn_n), 0),
        "DragReserve": (aero.drag(mtow, v), 0),
        "ClimbThrust": (aero.drag(mtow, mission.climb_speed()) + mtow * atm.g
                        * mission.climb_rate / mission.climb_speed(), 0),
        "LDcruise": (mtow * atm.g / drag_straight, 1),
        "StallTAS": (stall_tas, 1), "StallKmh": (aero.stall_eas * KMH_PER_MS, 0),
        "StallKt": (aero.stall_eas / MS_PER_KT, 0),
        "TurnStall": (stall_tas * math.sqrt(mission.turn_n), 1),
        "TurnRadius": (v ** 2 / (atm.g * math.tan(math.acos(1 / mission.turn_n))), 0),
        "SprayMs": (v, 1), "ClimbSpeed": (mission.climb_speed(), 1),
        "PStraight": (pw["straight"] / W_PER_KW, 1), "PTurn": (pw["turn"] / W_PER_KW, 1),
        "PReserve": (pw["reserve"] / W_PER_KW, 1), "PClimb": (pw["climb"] / W_PER_KW, 1),
        "PElecCruise": (cruise_elec / W_PER_KW, 1), "PElecPeak": (peak_elec / W_PER_KW, 0),
        "EtaChain": (electric.chain, 3), "EtaProp": (props.efficiency(drag_straight, v), 2),
        "ShaftEnergy": (elec["shaft"] / J_PER_KWH, 1),
        "ElecEnergy": (elec_kwh, 1), "NominalEnergy": (nominal_kwh, 1),
        "SizingExtra": (100 * (elec_kwh / nominal_kwh - 1), 0),
        "SizingBattery": (batt_mass * (1 - nominal_kwh / elec_kwh), 0),
        "SizingMtow": (batt_mass * (1 - nominal_kwh / elec_kwh) / (1 - fe), 0),
        "Window": (electric.window, 2), "RequiredEnergy": (bat["required_kwh"], 1),
        "TotalTime": (mission.total_time() / S_PER_MIN, 1), "ClimbTime": (mission.t_climb, 0),
        "NP": (bat["np"], 0), "NPpack": (bat["np_per_pack"], 0), "Cells": (bat["cells"], 0),
        "ModulesPack": (bat["modules_per_pack"], 0), "CellsModule": (bat["cells_per_module"], 0),
        "Vnom": (bat["v_nom"], 1), "Vmax": (bat["v_max"], 1), "Vmin": (bat["v_min"], 0),
        "Vcut": (bat["v_cut"], 0), "CapacityAh": (bat["capacity_ah"], 0),
        "CapacityPackAh": (bat["capacity_ah"] / packs, 1),
        "EnergyKwh": (bat["energy_kwh"], 1), "UsableKwh": (bat["usable_kwh"], 1),
        "PackEnergy": (bat["energy_kwh"] / packs, 1),
        "CellMass": (bat["cell_mass"], 0), "PackMassTotal": (bat["pack_mass"], 0),
        "PackMassEach": (bat["pack_mass"] / packs, 1), "PackVolume": (bat["volume_l"], 0),
        "PackVolumeEach": (bat["volume_l"] / packs, 0),
        "BatMaxPower": (bat["max_power_kw"], 0), "Ipeak": (bat["i_peak"], 0),
        "Icellpeak": (bat["i_cell_peak"], 1), "Icruise": (bat["i_cruise"], 0),
        "Cpeak": (bat["c_peak"], 1), "Ccruise": (bat["i_cruise"] / bat["capacity_ah"], 2),
        "Sag": (bat["sag_peak"], 0), "Rpack": (bat["r_pack_mohm"], 0),
        "HeatCruise": (bat["i_cruise"] ** 2 * bat["r_pack_mohm"] / MOHM_PER_OHM, 0),
        "RpmCruise": (motors["rpm_cruise"], 0), "RpmMax": (motors["rpm_max_static"], 0),
        "RpmClimb": (motors["rpm_climb"], 0), "TipMachCruise": (motors["tip_mach_cruise"], 2),
        "FelecCruise": (motors["f_elec_cruise"], 0), "FelecMax": (motors["f_elec_max"], 0),
        "TqStraight": (motors["torque_straight"], 0), "TqTurn": (motors["torque_turn"], 0),
        "TqClimb": (motors["torque_climb"], 0), "TqClimbOEI": (motors["torque_climb_oei"], 0),
        "MotorContKw": (motors["cont_kw_climb"], 1),
        "RpmAtVmin": (p["motor_kv_peak_load"] * bat["v_min"], 0),
        "TOshaft": (to["shaft_kw"], 0), "TOthrust": (to["static_thrust"], 0),
        "TOshaftProp": (to["shaft_kw"] / props.count, 0), "PStraightProp": (pw["straight"] / W_PER_KW / props.count, 1),
        "TOTW": (to["static_thrust"] / (mtow * atm.g), 2), "Vlof": (to["v_lof"], 1),
        "GroundRoll": (to["ground_roll"], 0),
        "ClimbRate": (perf.climb_rate(mtow, props.count), 1),
        "ClimbRateOEI": (perf.climb_rate(mtow, props.count - 1), 1),
        "Flow": (flow, 1), "AppRate": (rate, 1), "AreaHa": (p["tank_volume"] / rate, 0),
        "FuelMass": (piston.fuel_mass, 1),
        "FuelLitres": (piston.fuel_mass / p["gasoline_density"], 0),
        "EngineMass": (piston.engine_mass, 0), "PistonPenalty": (mtow - gas["mtow"], 0),
        "MTOWtwin": (gas_twin["mtow"], 0), "TwinPenalty": (mtow - gas_twin["mtow"], 0),
        "TwinExtra": (gas_twin["mtow"] - gas["mtow"], 0), "HubMass": (electric.added_mass, 0),
        "TurnClimbKwh": (mission.turn_climb(mtow) / J_PER_KWH, 1),
        "PayloadExcess": (100 * (payload / p["ref_payload"] - 1), 0),
        "SpeedStallRatio": (v / stall_tas, 1), "TurnN": (mission.turn_n, 2),
        "TurnDragIncrease": (100 * (aero.drag(mtow, v, mission.turn_n) / drag_straight - 1), 0),
        "SprayTime": ((1 - mission.turn_fraction) * mission.t_op / S_PER_MIN, 1),
        "ModuleVoltage": (p["cells_per_module_series"] * p["cell_nominal_voltage"], 1),
    }
    macros.update(reference_macros(p, aero, props, electric, ref_set))
    macros.update(turns.macros(span, mission.turn_count, perf.climb_rate(mtow, props.count, v), v,
                               stall_tas * math.sqrt(mission.turn_n)))
    macros.update(dose_macros(p, rate, macros["SprayTime"][0]))
    curve = power_curve(aero, props, perf, {"mtow": mtow, "empty_tank": mtow - payload}, stall_tas)
    return macros, curve


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", default=here / "datos_B1.json")
    parser.add_argument("--salida", default=here.parent / "latex" / "generado")
    args = parser.parse_args()
    macros, curve = size_aircraft(Params(args.datos))
    write_outputs(Path(args.salida), macros, curve)
    for name, (val, dec) in macros.items():
        print(f"{name:16s} {val:.{dec}f}")


if __name__ == "__main__":
    main()
