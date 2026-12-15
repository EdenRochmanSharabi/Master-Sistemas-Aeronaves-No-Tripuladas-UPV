"""Guidance figure panels: the B1 aircraft banked (L1, front view) and pitched up before an obstacle (TECS, side view).

blender --background --python guiado.py -- l1|tecs [preview]
Writes the panel PNG and, in pixels, the marks the composition draws on it (componer_guiado.py).
"""
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft, rod, sphere  # noqa: E402
from comun import (FULL_PERCENT, ROOT, args, camera, empty, log, material, render_still, reset,  # noqa: E402
                   scene_data, setup_render, sky)
from portada import field  # noqa: E402

HALF = 0.5
AXIS_REACH_M = 4.0
PATH_STEP_M = 0.5
STILL_FRAME = 12


def place(plane, data):
    """Pivot at the fuselage centre at pass height, so bank and pitch turn about it and not about the wheels."""
    g, p = data["aircraft"], data["portada"]
    centre = g["gear_clearance"] + HALF * g["fuselage_height"]
    z = p["crop_height"]["value"] + p["spray_height"]["value"] - plane.boom_z + centre
    pivot = empty("pivot", (0, 0, z))
    plane.root.parent = pivot
    plane.root.location = (0, 0, -centre)
    log("guiado.place", pivot_z=round(z, 2))
    return pivot


def pixels(points, cam, width, height):
    sc = bpy.context.scene
    out = []
    for p in points:
        v = world_to_camera_view(sc, cam, Vector(p))
        out.append([round(v.x * width, 1), round((1 - v.y) * height, 1)])
    return out


def bank_panel(data, pivot):
    """Bank toward the pass line and an S-curve from the nose onto it (schematic L1 capture)."""
    s, bank = data["guiado_escena"]["l1"], data["guidance"]["bank_deg"]
    offset, length = s["pass_offset"]["value"], s["capture_length"]["value"]
    pivot.rotation_euler.x = -math.copysign(math.radians(bank), offset)
    bpy.context.view_layer.update()
    z, nose = pivot.location.z, data["aircraft"]["nose_x"]
    steps = int((s["line_to"] - nose) / PATH_STEP_M) + 1
    path = []
    for k in range(steps):
        d = k * PATH_STEP_M
        path.append((nose + d, offset * HALF * (1 - math.cos(math.pi * min(d, length) / length)), z))
    c = pivot.location
    side = Vector((0, AXIS_REACH_M, 0))
    marks = {"pivot": [tuple(c)], "level": [tuple(c + side), tuple(c - side)],
             "tips": [tuple(bpy.data.objects[n].matrix_world.translation) for n in ("port", "starboard")],
             "path": path, "line": [(s["line_from"], offset, z), (s["line_to"], offset, z)]}
    log("guiado.bank_panel", bank=bank, offset=offset, path_points=len(path))
    return marks


def tree(t, scene):
    x, y, h, r = (t[k]["value"] for k in ("x", "y", "height", "crown_radius"))
    rough = scene["tree_roughness"]
    rod("trunk", (x, y, 0), (x, y, h - r), t["trunk_radius"]["value"], material("trunk", scene["tree_trunk"], rough), None)
    crown = material("crown", scene["tree_crown"], rough)
    for lobe in t["crown_lobes"]["value"]:
        sphere("crown", (x + lobe["dx"] * r, y + lobe["dy"] * r, h - r + lobe["dz"] * r), lobe["size"] * r, crown, None)
    log("guiado.tree", x=x, y=y, height=h, lobes=len(t["crown_lobes"]["value"]))
    return {"tree_top": [(x, y, h)], "tree_sides": [(x - r, y, h - r), (x + r, y, h - r)]}


def pitch_panel(data, pivot):
    """Nose up by the B1 pull-up flight-path angle, with a tree ahead to climb over."""
    pitch = data["guidance"]["pitch_deg"]
    pivot.rotation_euler.y = -math.radians(pitch)
    bpy.context.view_layer.update()
    c = pivot.location
    ahead = Vector((AXIS_REACH_M, 0, 0))
    marks = tree(data["guiado_escena"]["tecs"]["tree"], data["guiado_escena"])
    marks.update({"pivot": [tuple(c)], "level": [tuple(c + ahead)], "axis": [tuple(pivot.matrix_world @ ahead)],
                  "tail": [tuple(bpy.data.objects["tail_light"].matrix_world.translation)]})
    log("guiado.pitch_panel", pitch=round(pitch, 2))
    return marks


def build(data, mode):
    g, c, p, r = data["aircraft"], data["colors"], data["portada"], data["render"]
    plane = Aircraft(g, data["materiales"], c).build(tank=False)
    plane.spin_props(r["fps"])
    pivot = place(plane, data)
    field(c, p["crop_height"]["value"], p["row_spacing"]["value"], g["swath"], plane.boom_x, 0,
          p["field_half_width"], p["field_half_length"])
    sky(p["sun_elevation_deg"], p["sun_azimuth_deg"], p["sky_strength"], p["sun_strength"], p["sun_colour"])
    k = data["guiado_escena"][mode]["camera"]
    cam = camera(k["x"], k["y"], k["z"], (k["target_x"], k["target_y"], k["target_z"]), k["lens_mm"])
    marks = bank_panel(data, pivot) if mode == "l1" else pitch_panel(data, pivot)
    log("guiado.build", mode=mode, marks=len(marks))
    return cam, marks


def main():
    mode = (args() or ["l1"])[0]
    data = scene_data()
    reset()
    cam, marks = build(data, mode)
    s, r = data["guiado_escena"], data["render"]
    bpy.context.scene.render.fps = r["fps"]
    setup_render(s["panel_width"], s["panel_height"], s["samples"], motion_blur=data["portada"]["shutter_still"])
    bpy.context.scene.frame_set(STILL_FRAME)
    scale = bpy.context.scene.render.resolution_percentage / FULL_PERCENT
    w, h = round(s["panel_width"] * scale), round(s["panel_height"] * scale)
    out = ROOT / data["rutas"]["fotogramas"] / "guiado"
    out.mkdir(parents=True, exist_ok=True)
    px = {name: pixels(pts, cam, w, h) for name, pts in marks.items()}
    px.update({"width": w, "height": h, **data["guidance"]})
    (out / f"{mode}.json").write_text(json.dumps(px, indent=1), encoding="utf-8")
    log("guiado.main", mode=mode, w=w, h=h)
    render_still(out / f"{mode}.png")


main()
