"""Drift piece: integrated fall of 150, 300 and 600 um drops from the boom at 3 m with a 3 m/s crosswind.

blender --background --python deriva.py -- still|frames [preview]
Trajectories come from calculos_3d.py (generado/escena_3d.json); the drops are drawn enlarged, the paths at real scale.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import rod, sphere  # noqa: E402
from comun import (ROOT, args, camera, emission_material, flat_world, link, linear, log, material,  # noqa: E402
                   render_frames, render_still, reset, scene_data, setup_render)

HALF = 0.5
LINE_WIDTH = 0.025
MAJOR_WIDTH = 0.05
GROUND_ROUGHNESS = 0.9
BOOM_RADIUS_M = 0.03
NOZZLE_DROP_M = 0.08
TUBE_STRENGTH = 2.0
TUBE_RESOLUTION = 4
DISC_RADIUS_M = 0.25
DISC_DEPTH_M = 0.01
ARROW_RADIUS_M = 0.06
ARROW_HEAD_M = 0.5
ARROW_HEAD_RADIUS_M = 0.16
ARROW_OFFSET_M = 4
WORLD_STRENGTH = 1.0
SUN_STRENGTH = 3.0
SUN_TILT_DEG = 35
SUN_TURN_DEG = 30
STILL_TIME_S = 6.0
XYZ = slice(1, 4)


def grid_material(colours, step, major):
    """Light ground with thin grey lines every step and stronger ones every major step (x and y)."""
    m = material("ground", colours["fondo_claro"], GROUND_ROUGHNESS)
    t = m.node_tree
    bsdf = t.nodes["Principled BSDF"]
    coord = t.nodes.new("ShaderNodeTexCoord")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(coord.outputs["Object"], sep.inputs[0])

    def line(axis, every, width):
        mod = t.nodes.new("ShaderNodeMath")
        mod.operation = "PINGPONG"
        mod.inputs[1].default_value = HALF * every
        t.links.new(sep.outputs[axis], mod.inputs[0])
        less = t.nodes.new("ShaderNodeMath")
        less.operation = "LESS_THAN"
        less.inputs[1].default_value = HALF * width
        t.links.new(mod.outputs[0], less.inputs[0])
        return less.outputs[0]

    def maximum(a, b):
        n = t.nodes.new("ShaderNodeMath")
        n.operation = "MAXIMUM"
        t.links.new(a, n.inputs[0])
        t.links.new(b, n.inputs[1])
        return n.outputs[0]

    minor = maximum(line("X", step, LINE_WIDTH), line("Y", step, LINE_WIDTH))
    strong = maximum(line("X", major, MAJOR_WIDTH), line("Y", major, MAJOR_WIDTH))
    mix = t.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*linear(colours["fondo_claro"]), 1)
    mix.inputs["B"].default_value = (*linear(colours["avion_gris"]), 1)
    t.links.new(maximum(minor, strong), mix.inputs["Factor"])
    mix2 = t.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    t.links.new(mix.outputs["Result"], mix2.inputs["A"])
    mix2.inputs["B"].default_value = (*linear(colours["gris"]), 1)
    t.links.new(strong, mix2.inputs["Factor"])
    t.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def trajectory_curve(name, points, radius, mat, fps):
    """Tube along the sampled path; it grows with time because samples are evenly spaced in time."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = TUBE_RESOLUTION
    curve.bevel_factor_mapping_end = "SPLINE"
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, sample in zip(spline.points, points):
        p.co = (*sample[XYZ], 1)
    link(bpy.data.objects.new(name, curve), mat=mat)
    fall = points[-1][0]
    curve.driver_add("bevel_factor_end").driver.expression = f"min(1, frame/{fps}/{fall:.4f})"
    log("deriva.trajectory_curve", name=name, samples=len(points), fall_s=round(fall, 2))


def animate_drop(obj, points, fps, frames):
    """Keyframe the drop on its path at each frame (linear interpolation in time between samples)."""
    times = [p[0] for p in points]
    k = 0
    for f in range(1, frames + 1):
        t = min(f / fps, times[-1])
        while k < len(times) - 2 and times[k + 1] < t:
            k += 1
        a, b = Vector(points[k][XYZ]), Vector(points[k + 1][XYZ])
        span = times[k + 1] - times[k]
        u = (t - times[k]) / span if span else 0
        obj.location = a.lerp(b, u)
        obj.keyframe_insert("location", frame=f)
    log("deriva.animate_drop", name=obj.name, frames=frames)


def arrow(name, start, direction, length, mat):
    start, direction = Vector(start), Vector(direction)
    end = start + direction * (length - ARROW_HEAD_M)
    rod(name, start, end, ARROW_RADIUS_M, mat, None)
    bpy.ops.mesh.primitive_cone_add(radius1=ARROW_HEAD_RADIUS_M, depth=ARROW_HEAD_M,
                                    location=end + direction * HALF * ARROW_HEAD_M)
    head = bpy.context.active_object
    head.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    head.data.materials.append(mat)


def build(data):
    d, s, c, r = data["drift"], data["deriva_escena"], data["colors"], data["render"]
    fps = r["fps"]
    frames = fps * s["duration_s"]
    size = s["ground_size"]
    bpy.ops.mesh.primitive_plane_add(size=size)
    bpy.context.active_object.data.materials.append(grid_material(c, s["grid_step"], s["grid_major"]))
    boom_mat = material("boom", c["gris"], HALF, metallic=HALF)
    h = d["height"]
    rod("boom", (0, -HALF * s["boom_length"], h + NOZZLE_DROP_M), (0, HALF * s["boom_length"], h + NOZZLE_DROP_M),
        BOOM_RADIUS_M, boom_mat, None)
    rod("nozzle", (0, 0, h + NOZZLE_DROP_M), (0, 0, h), BOOM_RADIUS_M * HALF, boom_mat, None)
    grey = material("arrows", c["gris"], HALF)
    rod("height", (0, 0, h), (0, 0, 0), BOOM_RADIUS_M * HALF * HALF, grey, None)
    arrow("wind", (-ARROW_OFFSET_M, 0, 0), (0, 1, 0), s["arrow_length"], grey)
    arrow("flight", (-ARROW_OFFSET_M, -ARROW_OFFSET_M, 0), (1, 0, 0), s["arrow_length"], grey)
    for drop in d["drops"]:
        key = str(drop["diameter_um"])
        colour = c[s["colours"][key]]
        mat = emission_material(f"tube_{key}", colour, TUBE_STRENGTH)
        trajectory_curve(f"path_{key}", drop["points"], s["tube_radius"], mat, fps)
        ball = sphere(f"drop_{key}", tuple(drop["points"][0][XYZ]), s["drop_radius"],
                      material(f"drop_{key}", colour, HALF), None)
        animate_drop(ball, drop["points"], fps, frames)
        bpy.ops.mesh.primitive_cylinder_add(radius=DISC_RADIUS_M, depth=DISC_DEPTH_M,
                                            location=(drop["along"], drop["drift"], DISC_DEPTH_M))
        bpy.context.active_object.data.materials.append(mat)
        log("deriva.build.drop", d_um=key, drift=round(drop["drift"], 2), along=round(drop["along"], 2))
    flat_world(c["fondo_claro"], WORLD_STRENGTH)
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = SUN_STRENGTH
    link(bpy.data.objects.new("sun", lamp)).rotation_euler = (math.radians(SUN_TILT_DEG), 0, math.radians(SUN_TURN_DEG))
    cam = s["camera"]
    camera(cam["x"], cam["y"], cam["z"], (cam["target_x"], cam["target_y"], cam["target_z"]), cam["lens_mm"])
    return frames


def main():
    mode = (args() or ["still"])[0]
    data = scene_data()
    reset()
    frames = build(data)
    r = data["render"]
    out = ROOT / data["rutas"]["figuras"]
    out.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.fps = r["fps"]
    log("deriva.main", mode=mode, frames=frames)
    if mode == "still":
        setup_render(r["width"], r["height"], r["samples_still"], transparent=True, look="None", view="Standard")
        bpy.context.scene.frame_set(round(STILL_TIME_S * r["fps"]))
        render_still(out / "deriva_estatico.png")
        return
    setup_render(r["width"], r["height"], r["samples_video"], transparent=True, look="None", view="Standard")
    folder = ROOT / data["rutas"]["fotogramas"] / "deriva"
    folder.mkdir(parents=True, exist_ok=True)
    render_frames(folder, frames)


main()
