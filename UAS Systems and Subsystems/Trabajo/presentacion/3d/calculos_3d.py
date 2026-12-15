"""Computes the geometry and physics of the 3D pieces and writes generado/escena_3d.json for Blender.

Run from the project root: .venv/bin/python presentacion/3d/calculos_3d.py
"""
import csv
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np

from virajes_3d import Turns

ROOT = Path(__file__).resolve().parents[2]
CONFIG = Path(__file__).resolve().parent / "datos_3d.json"
MACRO = re.compile(r"\\newcommand\{\\(\w+)\}\{(-?\d+(?:\{,\}\d+)?)\}")
KMH_TO_MS = 1 / 3.6
UM_TO_M = 1e-6
KG_PER_L_TO_KG_M3 = 1000
L_PER_M3 = 1000
MM_PER_M = 1000
CELSIUS_TO_K = 273.15
SUTHERLAND_EXPONENT = 1.5
REYNOLDS_STOKES = 24.0
HALF = 0.5
TWO = 2
SPHERE_VOLUME = math.pi / 6
CIRCLE_AREA = math.pi / 4
BUOYANCY_FREE_FACTOR = 4 / 3
TERMINAL_ITERATIONS = 60
TAIL_CHORD_BEHIND_QC = 0.75
SCENE_SECTIONS = ("materiales", "portada", "deriva_escena", "patron_escena", "fresnel_escena", "tour", "giro_escena",
                  "bateria_escena", "deriva3d", "guiado_escena")


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] calculos_3d.{point} {pairs}", file=sys.stderr)


class Sources:
    """Named access to the figures of B1, B2, B3 and the 3D inputs."""

    def __init__(self, config_path):
        self.cfg = json.loads(config_path.read_text(encoding="utf-8"))
        paths = self.cfg["rutas"]
        self.b1 = self._params(ROOT / paths["datos_B1"])
        self.b3 = json.loads((ROOT / paths["datos_B3"]).read_text(encoding="utf-8"))
        self.b3_summary = json.loads((ROOT / paths["resumen_B3"]).read_text(encoding="utf-8"))
        self.macros = {}
        for key in ("valores_B1", "valores_B2"):
            path = ROOT / paths[key]
            found = path.exists()
            log("Sources.init.macros", file=path.name, found=found)
            if found:
                self.macros.update(self._macros(path))
        with open(ROOT / paths["perfil_B3"], newline="", encoding="utf-8") as fh:
            self.profile = list(csv.DictReader(fh))
        log("Sources.init", macros=len(self.macros), profile_rows=len(self.profile))

    @staticmethod
    def _params(path):
        return {k: v["value"] for k, v in json.loads(path.read_text(encoding="utf-8"))["params"].items()}

    @staticmethod
    def _macros(path):
        text = path.read_text(encoding="utf-8")
        return {name: float(value.replace("{,}", ".")) for name, value in MACRO.findall(text)}

    def macro(self, key):
        return self.macros[self.cfg["macros"][key]]

    def value(self, section, key):
        return self.cfg[section][key]["value"]


class AircraftGeometry:
    """Main dimensions of the B1 aircraft, B1 figures plus the drawing estimates of datos_3d.json."""

    def __init__(self, src):
        self.src = src

    def build(self):
        s = self.src
        a = lambda k: s.value("avion", k)
        ht_span = math.sqrt(a("ht_area") * a("ht_aspect_ratio"))
        vt_height = math.sqrt(a("vt_area") * a("vt_aspect_ratio"))
        span = s.macro("span")
        boom = span * a("boom_span_fraction")
        geo = {
            "span": span, "chord": s.macro("chord"), "length": a("length"), "tail_arm": a("tail_arm"),
            "ht_span": ht_span, "ht_chord": a("ht_area") / ht_span,
            "vt_height": vt_height, "vt_chord": a("vt_area") / vt_height,
            "airfoil_thickness": a("airfoil_thickness"), "airfoil_camber": a("airfoil_camber"),
            "tail_thickness": a("tail_thickness"),
            "fuselage_width": a("fuselage_width"), "fuselage_height": a("fuselage_height"),
            "gear_clearance": a("gear_clearance"), "main_gear_track": a("main_gear_track"),
            "wheel_diameter": a("wheel_diameter"),
            "propeller_diameter": s.b1["propeller_diameter"], "propeller_blades": s.b1["propeller_blades"],
            "propeller_stations": a("propeller_stations"), "motor_count": s.b1["motor_count"],
            "nacelle_length": a("nacelle_length"), "nacelle_diameter": a("nacelle_diameter"),
            "boom_span": boom, "nozzles": int(boom / a("nozzle_spacing")) + 1,
            "rpm_cruise": s.macros["vRpmCruise"], "speed": s.b1["spray_speed"] * KMH_TO_MS,
            "spray_height": s.b1["spray_height"], "swath": s.b1["swath_width"],
            "tank_diameter": a("tank_diameter"), "tank_fill": a("tank_fill"),
            "tank_length": s.b1["tank_volume"] / L_PER_M3 / (CIRCLE_AREA * a("tank_diameter") ** TWO),
            "fuselage_profile": a("fuselage_profile"), "naca": a("naca_thickness"),
        }
        geo["tail_x"] = -geo["tail_arm"] - TAIL_CHORD_BEHIND_QC * geo["ht_chord"]
        geo["nose_x"] = geo["tail_x"] + geo["length"]
        log("AircraftGeometry.build", span=span, ht_span=round(ht_span, 2), vt_height=round(vt_height, 2),
            nose_x=round(geo["nose_x"], 2), nozzles=geo["nozzles"])
        return geo


class DropletDrift:
    """Fall of single fertilizer drops from the boom with sphere drag under a crosswind (no evaporation, no wake)."""

    def __init__(self, src):
        self.src = src
        temp = src.b1["hot_day_temperature"] + CELSIUS_TO_K
        self.rho_air = src.macro("rho")
        self.mu = self.par("sutherland_beta") * temp ** SUTHERLAND_EXPONENT / (temp + self.par("sutherland_s"))
        self.rho_drop = src.b1["fertilizer_density"] * KG_PER_L_TO_KG_M3
        self.g = src.b1["gravity"]
        self.wind = np.array([0.0, self.par("crosswind"), 0.0])
        log("DropletDrift.init", rho_air=self.rho_air, mu=f"{self.mu:.3e}", rho_drop=self.rho_drop)

    def par(self, key):
        return self.src.value("deriva", key)

    def drag_coefficient(self, reynolds):
        if reynolds >= self.par("re_newton"):
            return self.par("cd_newton")
        return REYNOLDS_STOKES / reynolds * (1 + self.par("sn_coefficient") * reynolds ** self.par("sn_exponent"))

    def acceleration(self, vel, diameter):
        rel = vel - self.wind
        speed = float(np.linalg.norm(rel))
        gravity = np.array([0.0, 0.0, -self.g])
        if speed == 0:
            return gravity
        cd = self.drag_coefficient(self.rho_air * speed * diameter / self.mu)
        mass = self.rho_drop * SPHERE_VOLUME * diameter ** 3
        drag = HALF * self.rho_air * cd * CIRCLE_AREA * diameter ** TWO * speed * rel
        return gravity - drag / mass

    def terminal_speed(self, diameter):
        speed = self.g * self.rho_drop * diameter ** TWO / (REYNOLDS_STOKES * HALF * HALF * self.mu)
        for _ in range(TERMINAL_ITERATIONS):
            cd = self.drag_coefficient(self.rho_air * speed * diameter / self.mu)
            speed = math.sqrt(BUOYANCY_FREE_FACTOR * self.rho_drop * self.g * diameter / (self.rho_air * cd))
        return speed

    def trajectory(self, diameter_um, height, speed):
        diameter = diameter_um * UM_TO_M
        pos, vel = np.array([0.0, 0.0, height]), np.array([speed, 0.0, 0.0])
        dt, every, t, step, points = self.par("time_step"), self.par("sample_every"), 0.0, 0, []
        while pos[2] > 0 and t < self.par("max_time"):
            if step % every == 0:
                points.append([t, *pos.tolist()])
            k1 = self.acceleration(vel, diameter)
            k2 = self.acceleration(vel + HALF * dt * k1, diameter)
            pos, vel = pos + dt * (vel + HALF * dt * k1), vel + dt * k2
            t, step = t + dt, step + 1
        points.append([t, *pos.tolist()])
        terminal = self.terminal_speed(diameter)
        log("DropletDrift.trajectory", d_um=diameter_um, fall_s=round(t, 2), along_m=round(pos[0], 2),
            drift_m=round(pos[1], 2), terminal=round(terminal, 3), samples=len(points), landed=bool(pos[2] <= 0))
        return {"diameter_um": diameter_um, "fall_time": t, "along": float(pos[0]), "drift": float(pos[1]),
                "terminal_speed": terminal, "points": points}

    def run(self, height, speed):
        band = self.par("spectrum")
        spectrum = [self.trajectory(dm, height, speed) for dm in range(band["min"], band["max"] + 1, band["step"])]
        return {"rho_air": self.rho_air, "mu": self.mu, "rho_drop": self.rho_drop, "height": height,
                "speed": speed, "crosswind": float(self.wind[1]),
                "drops": [self.trajectory(dm, height, speed) for dm in self.par("diameters")], "spectrum": spectrum}


def battery(src):
    """Pack, module and cell counts of B1 (96S24P in 4 packs) and the 21700 cell size."""
    b = src.b1
    series_module = b["cells_per_module_series"]
    out = {"packs": b["parallel_packs"], "modules_per_pack": int(src.macro("modules_pack")),
           "cells_per_module": int(src.macro("cells_module")), "series": b["series_cells"],
           "parallel": int(src.macro("parallel_total")), "series_per_module": series_module,
           "cell_diameter": b["cell_diameter"] / MM_PER_M, "cell_length": b["cell_length"] / MM_PER_M}
    out["parallel_per_module"] = out["cells_per_module"] // series_module
    v = lambda k: src.value("bateria", k)
    pitch = out["cell_diameter"] + v("cell_gap")
    module = [series_module * pitch + TWO * v("module_wall"), out["parallel_per_module"] * pitch + TWO * v("module_wall"),
              out["cell_length"] + TWO * v("module_wall")]
    along_x = v("modules_along_x")
    along_y = out["modules_per_pack"] // along_x
    out.update({"pitch": pitch, "module_size": module, "modules_along_x": along_x, "modules_along_y": along_y,
                "pack_size": [along_x * module[0] + TWO * v("pack_wall"), along_y * module[1] + TWO * v("pack_wall"),
                              module[TWO] + TWO * v("pack_wall")], "stack_x": v("stack_x")})
    total = out["packs"] * out["modules_per_pack"] * out["cells_per_module"]
    litres = math.prod(out["pack_size"]) * L_PER_M3
    log("battery", packs=out["packs"], modules=out["modules_per_pack"], cells_module=out["cells_per_module"],
        total=total, macro_cells=src.macros.get("vCells"), pack_l=round(litres, 1), b1_pack_l=src.macros.get("vPackVolumeEach"))
    return out


class FresnelLink:
    """First Fresnel zone between the ground mast and the aircraft 3 m over the crop, with the B3 synthetic ridge."""

    def __init__(self, src):
        self.src = src
        prof = src.b3["perfil"]
        self.wavelength = src.b3["constantes"]["c_m_s"] / src.b3["radio"]["f_Hz"]
        self.crop = prof["cultivo_m"]
        self.mast = prof["seleccion_tierra_m"]
        self.aircraft = self.crop + src.b3["mision"]["altura_sobre_cultivo_m"]
        self.fraction = prof["fraccion_fresnel"]
        self.ridge = {"centre": prof["lomo_centro_fraccion"], "half_width": prof["lomo_semiancho_fraccion"],
                      "height": src.value("fresnel", "lomo_height")}

    def obstacle(self, x, d):
        r = self.ridge
        return self.crop + np.clip(1 - np.abs(x / d - r["centre"]) / r["half_width"], 0, None) * r["height"]

    def profile(self, d):
        x = np.linspace(0, d, self.src.value("fresnel", "samples"))
        ray = self.mast + (self.aircraft - self.mast) * x / d
        r1 = np.sqrt(self.wavelength * x * (d - x) / d)
        obst = self.obstacle(x, d)
        clear = ray - self.fraction * r1 - obst
        worst = int(np.argmin(clear))
        into_r1 = bool(np.any(ray - r1 < obst))
        log("FresnelLink.profile", d=round(d), r1_max=round(float(r1.max()), 2), worst_x=round(float(x[worst])),
            clearance_06=round(float(clear[worst]), 3), ridge_into_r1=into_r1)
        return {"d": d, "x": x.tolist(), "ray": ray.tolist(), "r1": r1.tolist(), "obstacle": obst.tolist(),
                "clearance_min": float(clear[worst]), "clearance_x": float(x[worst]), "ridge_into_r1": into_r1,
                "r1_max": float(r1.max())}

    def check_against_b3(self, result):
        rows = self.src.profile
        x = np.array([float(r["x_m"]) for r in rows])
        b3_edge = np.array([float(r["borde_60_m"]) for r in rows])
        d = result["d"]
        ray = self.mast + (self.aircraft - self.mast) * x / d
        ours = ray - self.fraction * np.sqrt(self.wavelength * x * (d - x) / d)
        diff = float(np.max(np.abs(ours - b3_edge)))
        log("FresnelLink.check_against_b3", rows=len(rows), max_diff_m=round(diff, 3))
        return diff

    def build(self):
        distances = {"envolvente": self.src.b3["mision"]["alcance_m"],
                     "central": self.src.b3_summary["geometria"]["Lateral central"]["horizontal_m"]}
        cases = {k: self.profile(d) for k, d in distances.items()}
        cases["envolvente"]["b3_max_diff"] = self.check_against_b3(cases["envolvente"])
        return {"wavelength": self.wavelength, "mast": self.mast, "aircraft": self.aircraft, "crop": self.crop,
                "fraction": self.fraction, "ridge": self.ridge,
                "exaggeration": self.src.value("fresnel", "vertical_exaggeration"), "cases": cases}


def guidance_angles(src, speed):
    """Pass bank limit of B1 and the flight-path angle of the B1 pull-up (climb rate at pass speed)."""
    pitch = math.degrees(math.asin(src.macro("pull_up_rate") / speed))
    log("guidance_angles", bank=src.macro("pass_bank"), pitch=round(pitch, 2), speed=round(speed, 2))
    return {"bank_deg": src.macro("pass_bank"), "pitch_deg": pitch}


def main():
    src = Sources(CONFIG)
    aircraft = AircraftGeometry(src).build()
    turns = Turns(src)
    pattern = turns.pattern(*src.b3["mision"]["parcela_m"])
    pattern["envelope"] = src.b3["mision"]["envolventes_m"][1]
    scene = {"aircraft": aircraft,
             "drift": DropletDrift(src).run(aircraft["spray_height"], aircraft["speed"]),
             "pattern": pattern,
             "skip_turn": turns.single(),
             "battery": battery(src),
             "fresnel": FresnelLink(src).build(),
             "guidance": guidance_angles(src, aircraft["speed"]),
             "colors": src.cfg["colores"], "render": src.cfg["render"], "rutas": src.cfg["rutas"]}
    for key in SCENE_SECTIONS:
        scene[key] = src.cfg[key]
    out = ROOT / src.cfg["rutas"]["escena"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(scene, indent=1), encoding="utf-8")
    log("main.write", path=out.name, kb=round(out.stat().st_size / 1024))


if __name__ == "__main__":
    main()
