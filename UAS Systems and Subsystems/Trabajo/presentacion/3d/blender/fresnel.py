"""Fresnel piece (B3): first Fresnel zone and its 0.6 core between the 15 m mast and the aircraft 3 m over the crop.

blender --background --python fresnel.py -- envolvente|central [preview]
Heights and zone radii are exaggerated by the factor in datos_3d.json (stated in the caption); distances are real.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft, circle, rod  # noqa: E402
from comun import (ROOT, args, camera, emission_material, flat_world, link, log, loft, material,  # noqa: E402
                   render_still, reset, scene_data, setup_render)

HALF = 0.5
TERRAIN_ROUGHNESS = 0.9
RAY_RADIUS_M = 2.0
RAY_STRENGTH = 1.5
ZONE_STRENGTH = 1.2
SUN_STRENGTH = 3.0
SUN_TILT_DEG = 40
SUN_TURN_DEG = -30
WORLD_STRENGTH = 1.0
ZONE_POINTS = 48
WAVES = 8
WAVE_THICKNESS = 0.012
WAVE_MIN_RADIUS = 1.0
PULSE = 0.35
WIRE_STEP = 8
WIRE_POINTS = 16
WIRE_THICKNESS_M = 1.6


def terrain(case, k, half_width, colours):
    """Crop surface with the synthetic ridge, as a prism along x (heights scaled by k)."""
    rings = [[(x, -half_width, 0), (x, half_width, 0), (x, half_width, o * k), (x, -half_width, o * k)]
             for x, o in zip(case["x"], case["obstacle"])]
    obj = link(loft("terrain", rings, smooth=False), mat=material("terrain", colours["cultivo"], TERRAIN_ROUGHNESS))
    log("fresnel.terrain", samples=len(rings), top=round(max(case["obstacle"]) * k, 1))
    return obj


def zone(name, case, fraction, k, mat, wire=False):
    """Ellipsoid of revolution around the line of sight: radius fraction * r1 at each sample (y and z scaled by k).
    With wire, a cage of rings and meridians instead of a surface, so the zone inside keeps its own colour."""
    step, points = (WIRE_STEP, WIRE_POINTS) if wire else (1, ZONE_POINTS)
    samples = list(zip(case["x"], case["ray"], case["r1"]))[::step]
    rings = [[(x, cy, ray * k + cz) for cy, cz in circle(fraction * r1 * k, points)] for x, ray, r1 in samples]
    obj = link(loft(name, rings, cap=not wire), mat=mat)
    if wire:
        mod = obj.modifiers.new("cage", "WIREFRAME")
        mod.thickness = WIRE_THICKNESS_M
    log("fresnel.zone", name=name, fraction=fraction, rings=len(rings), wire=wire)
    return obj


def build(data, which, view):
    f, c, s = data["fresnel"], data["colors"], data["fresnel_escena"]
    case = f["cases"][which]
    k, d = f["exaggeration"], case["d"]
    terrain(case, k, s["ridge_width_frac"] * d, c)
    zone("zone1", case, 1, k, emission_material("zone1", c["cian"], ZONE_STRENGTH, s["zone_alpha"]), wire=True)
    zone("core", case, f["fraction"], k, emission_material("core", c["rojo"], ZONE_STRENGTH, s["core_alpha"]))
    grey = emission_material("ray", c["grisosc"], RAY_STRENGTH)
    rod("ray", (0, 0, f["mast"] * k), (d, 0, f["aircraft"] * k), RAY_RADIUS_M, grey, None)
    rod("mast", (0, 0, 0), (0, 0, f["mast"] * k), s["mast_radius"] * k, material("mast", c["gris"], HALF, HALF), None)
    plane = Aircraft(data["aircraft"], data["materiales"], c).build(tank=False)
    m = s["marker_scale"]
    plane.root.scale = (m, m, m)
    plane.root.rotation_euler.z = math.pi
    plane.root.location = (d, 0, f["aircraft"] * k - plane.boom_z * m)
    flat_world(c["fondo_claro"], WORLD_STRENGTH)
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = SUN_STRENGTH
    link(bpy.data.objects.new("sun", lamp)).rotation_euler = (math.radians(SUN_TILT_DEG), 0, math.radians(SUN_TURN_DEG))
    cam = s["camera_frac"][view]
    camera(cam["x"] * d, cam["y"] * d, cam["z"] * d, (cam["target_x"] * d, cam["target_y"] * d, cam["target_z"] * d),
           s["lens_mm"])
    log("fresnel.build", case=which, d=round(d), k=k, clearance_06=round(case["clearance_min"], 3),
        ridge_into_r1=case["ridge_into_r1"])


def waves(case, k, colours, frames, count):
    """Rings that travel from the mast to the aircraft along the line of sight, sized by r1 where they are."""
    mat = emission_material("wave", colours["gris"], RAY_STRENGTH)
    d = case["d"]
    for i in range(count):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=WAVE_THICKNESS, major_segments=ZONE_POINTS)
        ring = bpy.context.active_object
        ring.rotation_euler.y = HALF * math.pi
        ring.data.materials.append(mat)
        for f in range(1, frames + 1):
            x = ((f / frames + i / count) % 1) * d
            r = max(np.interp(x, case["x"], case["r1"]) * k, WAVE_MIN_RADIUS)
            ring.location = (x, 0, np.interp(x, case["x"], case["ray"]) * k)
            ring.scale = (r, r, r)
            ring.keyframe_insert("location", frame=f)
            ring.keyframe_insert("scale", frame=f)
    log("fresnel.waves", rings=count, frames=frames)


def pulse(frames):
    """Both zones beat once per loop (emission strength), so the loop closes."""
    for name in ("zone1", "core"):
        emi = bpy.data.materials[name].node_tree.nodes["Emission"].inputs["Strength"]
        emi.driver_add("default_value").driver.expression = f"{ZONE_STRENGTH}*(1+{PULSE}*sin(2*pi*frame/{frames}))"
    log("fresnel.pulse", frames=frames)


def main():
    which = (args() or ["envolvente"])[0]
    video = which == "frames"
    which = "envolvente" if video else which
    view = "detalle" if "detalle" in args() else "general"
    data = scene_data()
    reset()
    build(data, which, view)
    r = data["render"]
    out = ROOT / data["rutas"]["figuras"]
    out.mkdir(parents=True, exist_ok=True)
    if video:
        frames = r["fps"] * data["fresnel_escena"]["duration_s"]
        waves(data["fresnel"]["cases"][which], data["fresnel"]["exaggeration"], data["colors"], frames, WAVES)
        pulse(frames)
        bpy.context.scene.render.fps = r["fps"]
        setup_render(r["width"], r["height"], r["samples_video"], transparent=True, look="None", view="Standard")
        folder = ROOT / data["rutas"]["fotogramas"] / "fresnel"
        folder.mkdir(parents=True, exist_ok=True)
        render_frames(folder, frames)
        return
    setup_render(r["width"], r["height"], r["samples_still"], transparent=True, look="None", view="Standard")
    suffix = "_detalle" if view == "detalle" else ""
    render_still(out / f"fresnel_{which}{suffix}.png")


main()
