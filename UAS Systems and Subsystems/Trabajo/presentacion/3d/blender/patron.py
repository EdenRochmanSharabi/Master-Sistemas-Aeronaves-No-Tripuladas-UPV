"""Pattern piece: the B1 aircraft sweeps the 1500 x 540 m B3 plot in 18 m passes, skipping passes, with U-turns at 20 m.

blender --background --python patron.py -- still|frames [preview]
Path from calculos_3d.py; the trail is red over the plot (spraying) and grey outside it (turns); the aircraft is enlarged.
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft, rod  # noqa: E402
from comun import (ROOT, args, camera, emission_material, flat_world, link, linear, log, material,  # noqa: E402
                   render_frames, render_still, reset, scene_data, setup_render)

HALF = 0.5
TWO = 2
TRAIL_RESOLUTION = 3
TRAIL_STRENGTH = 1.6
PLOT_ROUGHNESS = 0.9
LANE_SHADE = 0.88
DASH_M = 40
SUN_STRENGTH = 3.0
SUN_TILT_DEG = 30
WORLD_STRENGTH = 1.0


def trail(points, width, colours, plot_length, lift):
    """One spline through the whole path (heights times lift); grows by length; red over the plot, grey outside."""
    curve = bpy.data.curves.new("trail", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = HALF * width
    curve.bevel_resolution = TRAIL_RESOLUTION
    curve.bevel_factor_mapping_end = "SPLINE"
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, (x, y, z) in zip(spline.points, points):
        p.co = (x, y, z * lift, 1)
    m = emission_material("trail", colours["rojo"], TRAIL_STRENGTH)
    t = m.node_tree
    emi = t.nodes["Emission"]
    geo = t.nodes.new("ShaderNodeNewGeometry")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    outside_lo = t.nodes.new("ShaderNodeMath")
    outside_lo.operation = "LESS_THAN"
    outside_lo.inputs[1].default_value = 0
    t.links.new(sep.outputs["X"], outside_lo.inputs[0])
    outside_hi = t.nodes.new("ShaderNodeMath")
    outside_hi.operation = "GREATER_THAN"
    outside_hi.inputs[1].default_value = plot_length
    t.links.new(sep.outputs["X"], outside_hi.inputs[0])
    either = t.nodes.new("ShaderNodeMath")
    either.operation = "MAXIMUM"
    t.links.new(outside_lo.outputs[0], either.inputs[0])
    t.links.new(outside_hi.outputs[0], either.inputs[1])
    mix = t.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*linear(colours["rojo"]), 1)
    mix.inputs["B"].default_value = (*linear(colours["gris"]), 1)
    t.links.new(either.outputs[0], mix.inputs["Factor"])
    t.links.new(mix.outputs["Result"], emi.inputs["Color"])
    obj = link(bpy.data.objects.new("trail", curve), mat=m)
    log("patron.trail", points=len(points), width=width)
    return obj, curve


def plot(colours, length, width, swath):
    """The B3 plot with its 18 m strips shaded alternately, over a light ground."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(HALF * length, HALF * width, 0))
    field = bpy.context.active_object
    field.scale = (length, width, 1)
    m = material("plot", colours["cultivo"], PLOT_ROUGHNESS)
    t = m.node_tree
    geo = t.nodes.new("ShaderNodeNewGeometry")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    mod = t.nodes.new("ShaderNodeMath")
    mod.operation = "PINGPONG"
    mod.inputs[1].default_value = swath
    t.links.new(sep.outputs["Y"], mod.inputs[0])
    half = t.nodes.new("ShaderNodeMath")
    half.operation = "GREATER_THAN"
    half.inputs[1].default_value = HALF * swath
    t.links.new(mod.outputs[0], half.inputs[0])
    mix = t.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*linear(colours["cultivo"]), 1)
    mix.inputs["B"].default_value = tuple(c * LANE_SHADE for c in linear(colours["cultivo"])) + (1,)
    t.links.new(half.outputs[0], mix.inputs["Factor"])
    t.links.new(mix.outputs["Result"], t.nodes["Principled BSDF"].inputs["Base Color"])
    field.data.materials.append(m)
    log("patron.plot", length=length, width=width, swath=swath)


def envelope(bounds, width, colours):
    """B3 envelope as a dashed cyan rectangle on the ground."""
    x0, x1, y0, y1 = bounds
    mat = emission_material("envelope", colours["cian"], TRAIL_STRENGTH)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    dashes = 0
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        n = int(math.dist((ax, ay), (bx, by)) / DASH_M)
        for k in range(0, n, TWO):
            p = (ax + (bx - ax) * k / n, ay + (by - ay) * k / n, 0)
            q = (ax + (bx - ax) * (k + 1) / n, ay + (by - ay) * (k + 1) / n, 0)
            rod("dash", p, q, HALF * width, mat, None)
            dashes += 1
    log("patron.envelope", bounds=bounds, dashes=dashes)


def marker(data, trail_obj, frames):
    """Enlarged aircraft that follows the trail with the same length fraction as the growing trail."""
    plane = Aircraft(data["aircraft"], data["materiales"], data["colors"]).build(tank=False)
    s = data["patron_escena"]["marker_scale"]
    plane.root.scale = (s, s, s)
    con = plane.root.constraints.new("FOLLOW_PATH")
    con.target = trail_obj
    con.use_curve_follow = True
    con.use_fixed_location = True
    con.forward_axis = "FORWARD_X"
    con.up_axis = "UP_Z"
    con.driver_add("offset_factor").driver.expression = f"min(1, frame/{frames})"
    log("patron.marker", scale=s)


def build(data):
    p, c, r, sc = data["pattern"], data["colors"], data["render"], data["patron_escena"]
    length, width = p["plot"]
    plot(c, length, width, p["swath"])
    envelope(p["envelope"], sc["envelope_width"], c)
    trail_obj, curve = trail(p["path"], sc["trail_width"], c, length, sc["vertical_exaggeration"])
    draw = r["fps"] * sc["draw_s"]
    curve.driver_add("bevel_factor_end").driver.expression = f"min(1, frame/{draw})"
    curve.path_duration = draw
    marker(data, trail_obj, draw)
    flat_world(c["fondo_claro"], WORLD_STRENGTH)
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = SUN_STRENGTH
    link(bpy.data.objects.new("sun", lamp)).rotation_euler = (math.radians(SUN_TILT_DEG), 0, 0)
    tilt = math.radians(sc["tilt_deg"])
    cx, cy = HALF * (p["envelope"][0] + p["envelope"][1]), HALF * width
    camera(cx, cy - sc["camera_distance"] * math.sin(tilt), sc["camera_distance"] * math.cos(tilt), (cx, cy, 0),
           sc["lens_mm"])
    return r["fps"] * sc["duration_s"]


def main():
    mode = (args() or ["still"])[0]
    data = scene_data()
    reset()
    frames = build(data)
    r = data["render"]
    out = ROOT / data["rutas"]["figuras"]
    out.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.fps = r["fps"]
    log("patron.main", mode=mode, frames=frames)
    if mode == "still":
        setup_render(r["width"], r["height"], r["samples_still"], transparent=True, look="None", view="Standard")
        bpy.context.scene.frame_set(frames)
        render_still(out / "patron_estatico.png")
        return
    setup_render(r["width"], r["height"], r["samples_video"], transparent=True, look="None", view="Standard")
    folder = ROOT / data["rutas"]["fotogramas"] / "patron"
    folder.mkdir(parents=True, exist_ok=True)
    render_frames(folder, frames)


main()
