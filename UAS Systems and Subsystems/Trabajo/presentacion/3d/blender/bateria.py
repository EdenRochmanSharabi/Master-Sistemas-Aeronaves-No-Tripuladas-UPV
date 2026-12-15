"""Exploded battery: the 4 packs of B1 leave the fuselage, open into their 8 modules and the modules into 12S6P cells.

blender --background --python bateria.py -- still|frames [preview]
96S24P: 4 packs in parallel, each 8 modules of 12S6P in series. Cells at real 21700 size; casings and layout estimated.
The frames cover the opening only; generar.py plays them forward and backward for the loop.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft  # noqa: E402
from comun import (ROOT, args, camera, flat_world, link, log, material, render_frames, render_still, reset,  # noqa: E402
                   scene_data, setup_render)

HALF = 0.5
CELL_SEGMENTS = 16
SUN_TILT_DEG = 35
SUN_TURN_DEG = 20
CAMERA_DATA_PATH = "location"


def keyed(owner, path, values):
    """values: {frame: value} keyframes on owner.path."""
    for frame, value in values.items():
        setattr(owner, path, value)
        owner.keyframe_insert(path, frame=frame)


def fading(name, hex_colour, alphas):
    m = material(name, hex_colour, HALF)
    keyed(m.node_tree.nodes["Principled BSDF"].inputs["Alpha"], "default_value", alphas)
    return m


def box(name, size, mat, parent, location=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name, obj.scale, obj.parent = name, size, parent
    obj.data.materials.append(mat)
    return obj


def cells(b, mat, parent, spread, frames):
    """One mesh with the module's cells standing on end, and a shape key that pulls them apart."""
    bm = bmesh.new()
    r, length, pitch = HALF * b["cell_diameter"], b["cell_length"], b["pitch"]
    ns, np_ = b["series_per_module"], b["parallel_per_module"]
    centres = []
    for i in range(ns):
        for j in range(np_):
            c = Vector(((i - HALF * (ns - 1)) * pitch, (j - HALF * (np_ - 1)) * pitch, 0))
            before = len(bm.verts)
            bmesh.ops.create_cone(bm, cap_ends=True, segments=CELL_SEGMENTS, radius1=r, radius2=r, depth=length,
                                  matrix=Matrix.Translation(c))
            centres += [c] * (len(bm.verts) - before)
    mesh = bpy.data.meshes.new("cells")
    bm.to_mesh(mesh)
    bm.free()
    obj = link(bpy.data.objects.new("cells", mesh), parent, mat)
    obj.shape_key_add(name="basis")
    key = obj.shape_key_add(name="apart")
    for v, c in zip(key.data, centres):
        v.co = v.co + c * (spread - 1)
    keyed(key, "value", {frames["modules"]: 0.0, frames["cells"]: 1.0})
    return len(centres)


def pack(b, i, start, end, mats, frames, spreads):
    root = link(bpy.data.objects.new(f"pack_{i}", None))
    keyed(root, "location", {frames["hold"]: start, frames["out"]: end})
    box(f"case_{i}", b["pack_size"], mats["pack"], root)
    mx, my = b["module_size"][0], b["module_size"][1]
    nx, ny = b["modules_along_x"], b["modules_along_y"]
    verts = 0
    for ix in range(nx):
        for iy in range(ny):
            base = Vector(((ix - HALF * (nx - 1)) * mx, (iy - HALF * (ny - 1)) * my, 0))
            mod = link(bpy.data.objects.new("module", None), root)
            keyed(mod, "location", {frames["out"]: base, frames["modules"]: base * spreads["module"]})
            box("module_case", b["module_size"], mats["module"], mod)
            verts += cells(b, mats["cell"], mod, spreads["cell"], frames)
    log("bateria.pack", index=i, modules=nx * ny, cell_verts=verts)


def build(data):
    b, c, s = data["battery"], data["colors"], data["bateria_escena"]
    fps = data["render"]["fps"]
    frames = {k: round(v * fps) for k, v in s["times_s"].items()}
    plane = Aircraft(data["aircraft"], data["materiales"], c).build()
    plane.ghost(s["ghost_alpha"])
    mats = {"pack": fading("pack_case", c["grisosc"], {frames["out"]: 1.0, frames["modules"]: s["pack_alpha_open"]}),
            "module": fading("module_case", c["gris"], {frames["modules"]: s["module_alpha"], frames["cells"]: s["module_alpha_open"]}),
            "cell": material("cell", c["avion_gris"], HALF, metallic=HALF)}
    mid = plane.hull_z(b["stack_x"], 1) - HALF * data["aircraft"]["fuselage_height"]
    starts = [Vector((x, 0, mid + k * HALF * b["pack_size"][2])) for x in (b["stack_x"], -b["stack_x"]) for k in (-1, 1)]
    row = s["row"]
    ends = [Vector((row["x"], row["y0"] + i * row["dy"], row["z"])) for i in range(len(starts))]
    spreads = {"module": s["module_spread"], "cell": s["cell_spread"]}
    for i, (a, e) in enumerate(zip(starts, ends)):
        pack(b, i, a, e, mats, frames, spreads)
    flat_world(c["fondo_claro"], s["world_strength"])
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = s["sun_strength"]
    link(bpy.data.objects.new("sun", lamp)).rotation_euler = (math.radians(SUN_TILT_DEG), 0, math.radians(SUN_TURN_DEG))
    wide, close = s["camera_wide"], s["camera_close"]
    cam = camera(wide["x"], wide["y"], wide["z"], (wide["target_x"], wide["target_y"], wide["target_z"]), wide["lens_mm"])
    aim = link(bpy.data.objects.new("aim", None))
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    for obj, key in ((cam, ""), (aim, "target_")):
        keyed(obj, CAMERA_DATA_PATH, {frames["out"]: tuple(wide[key + a] for a in "xyz"),
                                      frames["cells"]: tuple(close[key + a] for a in "xyz")})
    log("bateria.build", packs=len(starts), frames=frames)
    return frames


def main():
    mode = (args() or ["still"])[0]
    data = scene_data()
    reset()
    frames = build(data)
    r = data["render"]
    bpy.context.scene.render.fps = r["fps"]
    out = ROOT / data["rutas"]["figuras"]
    if mode == "still":
        setup_render(r["width"], r["height"], r["samples_still"], transparent=True)
        bpy.context.scene.frame_set(frames["end"])
        render_still(out / "bateria_estatico.png")
        return
    setup_render(r["width"], r["height"], r["samples_video"], transparent=True)
    folder = ROOT / data["rutas"]["fotogramas"] / "bateria"
    folder.mkdir(parents=True, exist_ok=True)
    render_frames(folder, frames["end"])


main()
