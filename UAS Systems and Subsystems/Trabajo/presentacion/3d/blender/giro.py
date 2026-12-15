"""Headland turn piece: the B1 aircraft ends a pass at 3 m, climbs to 20 m, turns at 45 deg onto the pass 14 swaths away and descends.

blender --background --python giro.py -- still|frames [preview]
Path from calculos_3d.py (SkipTurn); real scale, time compressed so the whole turn fits the loop.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft, rod  # noqa: E402
from comun import (ROOT, args, camera, emission_material, link, linear, log, material, render_frames,  # noqa: E402
                   render_still, reset, scene_data, setup_render, sky)

HALF = 0.5
GROUND_SIZE_M = 40000
GROUND_ROUGHNESS = 0.85
LANE_SHADE = 0.86
TRAIL_RESOLUTION = 3
TRAIL_STRENGTH = 1.4
STILL_FRACTION = 0.5
CURTAIN_ALPHA = 0.6
CURTAIN_MIN_RISE_M = 0.5
CURTAIN_RADIUS_M = 0.12
CURTAIN_EVERY_M = 12


def ground(colours, swath):
    """Field of 18 m strips on x < 0 (headland edge at x = 0), drier headland beyond."""
    bpy.ops.mesh.primitive_plane_add(size=GROUND_SIZE_M)
    m = material("field", colours["cultivo"], GROUND_ROUGHNESS)
    t = m.node_tree
    geo = t.nodes.new("ShaderNodeNewGeometry")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    shifted = t.nodes.new("ShaderNodeMath")
    shifted.operation = "ADD"
    shifted.inputs[1].default_value = HALF * swath
    t.links.new(sep.outputs["Y"], shifted.inputs[0])
    strip = t.nodes.new("ShaderNodeMath")
    strip.operation = "PINGPONG"
    strip.inputs[1].default_value = swath
    t.links.new(shifted.outputs[0], strip.inputs[0])
    odd = t.nodes.new("ShaderNodeMath")
    odd.operation = "GREATER_THAN"
    odd.inputs[1].default_value = HALF * swath
    t.links.new(strip.outputs[0], odd.inputs[0])
    lanes = t.nodes.new("ShaderNodeMix")
    lanes.data_type = "RGBA"
    lanes.inputs["A"].default_value = (*linear(colours["cultivo"]), 1)
    lanes.inputs["B"].default_value = tuple(c * LANE_SHADE for c in linear(colours["cultivo"])) + (1,)
    t.links.new(odd.outputs[0], lanes.inputs["Factor"])
    headland = t.nodes.new("ShaderNodeMath")
    headland.operation = "GREATER_THAN"
    headland.inputs[1].default_value = 0
    t.links.new(sep.outputs["X"], headland.inputs[0])
    mix = t.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    t.links.new(lanes.outputs["Result"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*linear(colours["cultivo_seco"]), 1)
    t.links.new(headland.outputs[0], mix.inputs["Factor"])
    t.links.new(mix.outputs["Result"], t.nodes["Principled BSDF"].inputs["Base Color"])
    bpy.context.active_object.data.materials.append(m)
    log("giro.ground", swath=swath)


def trail(points, width, colours, expression):
    """Path tube: red at pass height over the field, grey in the headland turn; it grows with the aircraft."""
    curve = bpy.data.curves.new("trail", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = HALF * width
    curve.bevel_resolution = TRAIL_RESOLUTION
    curve.bevel_factor_mapping_end = "SPLINE"
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, q in zip(spline.points, points):
        p.co = (q["x"], q["y"], q["z"], 1)
    m = emission_material("trail", colours["rojo"], TRAIL_STRENGTH)
    t = m.node_tree
    geo = t.nodes.new("ShaderNodeNewGeometry")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    out = t.nodes.new("ShaderNodeMath")
    out.operation = "GREATER_THAN"
    out.inputs[1].default_value = 0
    t.links.new(sep.outputs["X"], out.inputs[0])
    mix = t.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*linear(colours["rojo"]), 1)
    mix.inputs["B"].default_value = (*linear(colours["gris"]), 1)
    t.links.new(out.outputs[0], mix.inputs["Factor"])
    t.links.new(mix.outputs["Result"], t.nodes["Emission"].inputs["Color"])
    link(bpy.data.objects.new("trail", curve), mat=m)
    curve.driver_add("bevel_factor_end").driver.expression = expression
    log("giro.trail", points=len(points), expression=expression)


def curtain(points, every_m, colours, low):
    """Thin vertical lines from the path to the ground wherever the aircraft is above pass height, to read the climb."""
    mat = emission_material("curtain", colours["gris"], TRAIL_STRENGTH, CURTAIN_ALPHA)
    next_s, count = 0.0, 0
    for q in points:
        if q["z"] > low + CURTAIN_MIN_RISE_M and q["s"] >= next_s:
            rod("drop", (q["x"], q["y"], q["z"]), (q["x"], q["y"], 0), CURTAIN_RADIUS_M, mat, None)
            next_s, count = q["s"] + every_m, count + 1
    log("giro.curtain", lines=count, every=every_m)


def pose(points, s):
    """Position, heading, climb angle and bank at path distance s (linear between samples)."""
    k = next((i for i in range(1, len(points)) if points[i]["s"] >= s), len(points) - 1)
    a, b = points[k - 1], points[k]
    span = b["s"] - a["s"]
    u = (s - a["s"]) / span if span else 0
    pa, pb = Vector((a["x"], a["y"], a["z"])), Vector((b["x"], b["y"], b["z"]))
    d = pb - pa
    heading = math.atan2(d.y, d.x)
    climb = math.atan2(d.z, math.hypot(d.x, d.y))
    return pa.lerp(pb, u), heading, climb, a["bank"] + u * (b["bank"] - a["bank"])


def fly(plane, points, frames, draw):
    """Keyframe the aircraft along the path at constant speed; bank and climb from the path data."""
    total = points[-1]["s"]
    plane.root.rotation_mode = "XYZ"
    for f in range(1, frames + 1):
        s = total * min(1, f / draw)
        pos, heading, climb, bank = pose(points, s)
        plane.root.location = pos - Vector((0, 0, plane.boom_z))
        plane.root.rotation_euler = (-math.radians(bank), -climb, heading)
        plane.root.keyframe_insert("location", frame=f)
        plane.root.keyframe_insert("rotation_euler", frame=f)
    log("giro.fly", frames=frames, draw=draw, path_m=round(total))


def build(data, mode):
    turn, c, r, sc = data["skip_turn"], data["colors"], data["render"], data["giro_escena"]
    fps = r["fps"]
    frames, draw = fps * sc["duration_s"], fps * sc["draw_s"]
    ground(c, turn["swath"])
    expression = "1" if mode == "still" else f"min(1, frame/{draw})"
    trail(turn["points"], sc["trail_width"], c, expression)
    curtain(turn["points"], CURTAIN_EVERY_M, c, turn["low"])
    plane = Aircraft(data["aircraft"], data["materiales"], c).build(tank=False)
    plane.spin_props(fps)
    fly(plane, turn["points"], frames, draw)
    sky(sc["sun_elevation_deg"], sc["sun_azimuth_deg"], sc["sky_strength"], sc["sun_strength"], sc["sun_colour"])
    k = sc["camera"]
    camera(k["x"], k["y"], k["z"], (k["target_x"], k["target_y"], k["target_z"]), k["lens_mm"])
    log("giro.build", mode=mode, frames=frames, compress=round(turn["points"][-1]["s"] / turn["speed"] / sc["draw_s"], 2))
    return frames, draw


def main():
    mode = (args() or ["still"])[0]
    data = scene_data()
    reset()
    frames, draw = build(data, mode)
    r = data["render"]
    bpy.context.scene.render.fps = r["fps"]
    out = ROOT / data["rutas"]["figuras"]
    if mode == "still":
        setup_render(r["width"], r["height"], r["samples_still"], motion_blur=data["portada"]["shutter_still"])
        bpy.context.scene.frame_set(round(STILL_FRACTION * draw))
        render_still(out / "giro_estatico.png")
        return
    setup_render(r["width"], r["height"], r["samples_video"], motion_blur=data["portada"]["shutter"])
    folder = ROOT / data["rutas"]["fotogramas"] / "giro"
    folder.mkdir(parents=True, exist_ok=True)
    render_frames(folder, frames)


main()
