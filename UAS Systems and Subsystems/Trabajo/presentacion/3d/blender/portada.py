"""Cover piece: the B1 aircraft spraying 3 m over a row crop at evening light, and its plan view.

blender --background --python portada.py -- still|frames|planta
The aircraft stays at the origin and the field moves under it at the spray speed, so the camera follows the aircraft.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft  # noqa: E402
from comun import (ROOT, args, camera, flat_world, link, linear, log, render_frames, render_still,  # noqa: E402
                   reset, scene_data, setup_render, sky)

HALF = 0.5
TWO = 2
SAMPLES_PER_ROW = 6
GROUND_STEP_M = 1.0
ROW_GAP = 0.47
ROW_SHAPE = 0.35
SOIL_EDGE = 0.15
FIELD_AHEAD_M = 60
FAR_PLANE_M = 6000
FAR_DROP = 0.6
WET_DARKEN = 0.6
WET_ROUGHNESS = 0.35
DRY_ROUGHNESS = 0.8
LEAF_NOISE_SCALE = 9.0
LEAF_DETAIL = 8.0
LEAF_CONTRAST = 1.1
LEAF_FLOOR = 0.25
PATCH_NOISE_SCALE = 0.04
BUMP_STRENGTH = 0.7
SPRAY_DENSITY = 2.5
SPRAY_GLOW = 0.5
HAZE_RANGE_M = 2500
HAZE_MAX = 0.85
SPRAY_NOISE_SCALE = 0.35
SPRAY_THICK_START = 0.1
SPRAY_THICK_GROW = 1.0
SPRAY_MARGIN = 1.15
STILL_FRAME = 12
PLAN_MARGIN = 1.04
PLAN_LIGHT = 1.0
PLAN_SUN = 3.0
PLAN_SUN_ELEVATION = 60
PLAN_HEIGHT_M = 50
PLAN_LENS_MM = 50


def node(tree, kind, **inputs):
    n = tree.nodes.new(kind)
    for key, value in inputs.items():
        if key == "operation":
            n.operation = value
        else:
            n.inputs[key].default_value = value
    return n


def maths(tree, op, a, b=None):
    """Math node fed by sockets or numbers."""
    n = tree.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            tree.links.new(v, n.inputs[i])
    return n.outputs[0]


def crop_material(colours, crop_h, swath, boom_x):
    m = bpy.data.materials.new("crop")
    t = m.node_tree
    bsdf = t.nodes["Principled BSDF"]
    coord = t.nodes.new("ShaderNodeTexCoord")
    obj = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(coord.outputs["Object"], obj.inputs[0])
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*linear(colours["suelo"]), 1)
    ramp.color_ramp.elements[1].color = (*linear(colours["cultivo"]), 1)
    ramp.color_ramp.elements[0].position = SOIL_EDGE
    ramp.color_ramp.elements[1].position = HALF
    t.links.new(maths(t, "DIVIDE", obj.outputs["Z"], crop_h), ramp.inputs["Fac"])
    patch = node(t, "ShaderNodeTexNoise", Scale=PATCH_NOISE_SCALE)
    t.links.new(coord.outputs["Object"], patch.inputs["Vector"])
    dry = node(t, "ShaderNodeMix")
    dry.data_type = "RGBA"
    t.links.new(maths(t, "MULTIPLY", maths(t, "SUBTRACT", patch.outputs["Fac"], HALF), TWO + TWO), dry.inputs["Factor"])
    t.links.new(ramp.outputs["Color"], dry.inputs["A"])
    dry.inputs["B"].default_value = (*linear(colours["cultivo_seco"]), 1)
    geo = t.nodes.new("ShaderNodeNewGeometry")
    world = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], world.inputs[0])
    this_lane = maths(t, "MULTIPLY", maths(t, "LESS_THAN", maths(t, "ABSOLUTE", world.outputs["Y"]), HALF * swath),
                      maths(t, "LESS_THAN", world.outputs["X"], boom_x))
    last_lane = maths(t, "MULTIPLY", maths(t, "GREATER_THAN", world.outputs["Y"], HALF * swath),
                      maths(t, "LESS_THAN", world.outputs["Y"], (1 + HALF) * swath))
    wet = maths(t, "MAXIMUM", this_lane, last_lane)
    leaf = node(t, "ShaderNodeTexNoise", Scale=LEAF_NOISE_SCALE, Detail=LEAF_DETAIL)
    t.links.new(coord.outputs["Object"], leaf.inputs["Vector"])
    leaf_light = maths(t, "ADD", maths(t, "MULTIPLY", leaf.outputs["Fac"], LEAF_CONTRAST), LEAF_FLOOR)
    shade = maths(t, "MULTIPLY", leaf_light, maths(t, "SUBTRACT", 1, maths(t, "MULTIPLY", wet, 1 - WET_DARKEN)))
    colour = node(t, "ShaderNodeMix")
    colour.data_type = "RGBA"
    colour.blend_type = "MULTIPLY"
    colour.inputs["Factor"].default_value = 1
    t.links.new(dry.outputs["Result"], colour.inputs["A"])
    t.links.new(node(t, "ShaderNodeCombineColor").outputs[0], colour.inputs["B"])
    comb = colour.inputs["B"].links[0].from_node
    for ch in ("Red", "Green", "Blue"):
        t.links.new(shade, comb.inputs[ch])
    view = t.nodes.new("ShaderNodeCameraData")
    far = maths(t, "MULTIPLY", maths(t, "MINIMUM", maths(t, "DIVIDE", view.outputs["View Distance"], HAZE_RANGE_M), 1),
                HAZE_MAX)
    haze = node(t, "ShaderNodeMix")
    haze.data_type = "RGBA"
    haze.inputs["B"].default_value = (*linear(colours["horizonte"]), 1)
    t.links.new(far, haze.inputs["Factor"])
    t.links.new(colour.outputs["Result"], haze.inputs["A"])
    t.links.new(haze.outputs["Result"], bsdf.inputs["Base Color"])
    t.links.new(maths(t, "SUBTRACT", DRY_ROUGHNESS, maths(t, "MULTIPLY", wet, DRY_ROUGHNESS - WET_ROUGHNESS)),
                bsdf.inputs["Roughness"])
    bump = node(t, "ShaderNodeBump", Strength=BUMP_STRENGTH)
    t.links.new(leaf.outputs["Fac"], bump.inputs["Height"])
    t.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    log("portada.crop_material", swath=swath, boom_x=round(boom_x, 2))
    return m


def field(colours, crop_h, row, swath, boom_x, travel, half_width, half_length):
    """Crop rows along the flight direction as real ridges, plus a far plane to the horizon."""
    length = TWO * half_length + travel
    nx = int(length / GROUND_STEP_M)
    ny = int(TWO * half_width / row * SAMPLES_PER_ROW)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1)
    ground = bpy.context.active_object
    co = np.empty(len(ground.data.vertices) * 3)
    ground.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    x = FIELD_AHEAD_M + travel - (co[:, 0] + HALF) * length
    y = co[:, 1] * TWO * half_width
    u = np.mod(y, row) / row - HALF
    hump = np.clip(1 - (u / ROW_GAP) ** TWO, 0, None) ** ROW_SHAPE
    co[:, 0], co[:, 1], co[:, 2] = x, y, crop_h * hump
    ground.data.vertices.foreach_set("co", co.ravel())
    ground.data.update()
    ground.data.shade_smooth()
    mat = crop_material(colours, crop_h, swath, boom_x)
    ground.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=FAR_PLANE_M, location=(0, 0, -crop_h * FAR_DROP))
    bpy.context.active_object.data.materials.append(mat)
    log("portada.field", verts=len(co), nx=nx, ny=ny, length=round(length))
    return ground


def spray(colours, plane, crop_h, swath, trail, fps):
    """Volume behind the boom: a sheet that falls from the boom to the crop and widens to the swath."""
    bx, bz, bh = plane.boom_x, plane.root.location.z + plane.boom_z, HALF * plane.g["boom_span"]
    width = swath * SPRAY_MARGIN
    bpy.ops.mesh.primitive_cube_add(size=1, location=(bx - HALF * trail, 0, HALF * (bz + crop_h)))
    box = bpy.context.active_object
    box.scale = (trail, width, bz - crop_h)
    m = bpy.data.materials.new("spray")
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    vol = node(t, "ShaderNodeVolumePrincipled", Color=(*linear(colours["pulverizado"]), 1))
    gen = t.nodes.new("ShaderNodeSeparateXYZ")
    coord = t.nodes.new("ShaderNodeTexCoord")
    t.links.new(coord.outputs["Generated"], gen.inputs[0])
    s = maths(t, "SUBTRACT", 1, gen.outputs["X"])
    centre = maths(t, "SUBTRACT", 1, s)
    thick = maths(t, "ADD", SPRAY_THICK_START, maths(t, "MULTIPLY", s, SPRAY_THICK_GROW))
    vertical = maths(t, "MAXIMUM", maths(t, "SUBTRACT", 1, maths(t, "DIVIDE", maths(t, "ABSOLUTE",
                     maths(t, "SUBTRACT", gen.outputs["Z"], centre)), thick)), 0)
    reach = maths(t, "ADD", bh / width, maths(t, "MULTIPLY", s, HALF - bh / width))
    lateral = maths(t, "LESS_THAN", maths(t, "ABSOLUTE", maths(t, "SUBTRACT", gen.outputs["Y"], HALF)), reach)
    fade = maths(t, "POWER", maths(t, "SUBTRACT", 1, s), TWO)
    mapping = t.nodes.new("ShaderNodeMapping")
    t.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    drv = mapping.inputs["Location"].driver_add("default_value", 0)
    drv.driver.expression = f"frame*{plane.g['speed'] / fps / trail:.6f}"
    noise = node(t, "ShaderNodeTexNoise", Scale=SPRAY_NOISE_SCALE * trail)
    t.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    dens = maths(t, "MULTIPLY", maths(t, "MULTIPLY", vertical, lateral), maths(t, "MULTIPLY", fade, noise.outputs["Fac"]))
    t.links.new(maths(t, "MULTIPLY", dens, SPRAY_DENSITY), vol.inputs["Density"])
    glow = node(t, "ShaderNodeEmission", Color=(*linear(colours["pulverizado"]), 1))
    t.links.new(maths(t, "MULTIPLY", dens, SPRAY_GLOW), glow.inputs["Strength"])
    both = t.nodes.new("ShaderNodeAddShader")
    t.links.new(vol.outputs["Volume"], both.inputs[0])
    t.links.new(glow.outputs["Emission"], both.inputs[1])
    t.links.new(both.outputs["Shader"], out.inputs["Volume"])
    box.data.materials.append(m)
    log("portada.spray", trail=trail, width=round(width, 1), top=round(bz, 2))


def scene(data, mode):
    g, c, p, r = data["aircraft"], data["colors"], data["portada"], data["render"]
    crop_h = p["crop_height"]["value"]
    plane = Aircraft(g, data["materiales"], c).build()
    if mode == "planta":
        return plane
    plane.root.location.z = crop_h + p["spray_height"]["value"] - plane.boom_z
    plane.spin_props(r["fps"])
    travel = g["speed"] * (r["loop_s"] + r["fade_s"])
    ground = field(c, crop_h, p["row_spacing"]["value"], g["swath"], plane.boom_x, travel,
                   p["field_half_width"], p["field_half_length"])
    ground.driver_add("location", 0).driver.expression = f"-frame*{g['speed'] / r['fps']:.6f}"
    spray(c, plane, crop_h, g["swath"], p["trail_length"], r["fps"])
    sky(p["sun_elevation_deg"], p["sun_azimuth_deg"], p["sky_strength"], p["sun_strength"], p["sun_colour"])
    cam = p["camera"]
    obj = camera(cam["x"], cam["y"], cam["z"], (cam["target_x"], cam["target_y"], cam["target_z"]), cam["lens_mm"])
    if mode == "frames":
        travelling(obj, cam, p["travel"], r["fps"] * r["loop_s"])
    return plane


def travelling(obj, cam, amp, period):
    """Slow periodic dolly around the aircraft (one period per loop) that keeps aiming at it, so the loop closes."""
    aim = link(bpy.data.objects.new("aim", None))
    aim.location = (cam["target_x"], cam["target_y"], cam["target_z"])
    track = obj.constraints.new("TRACK_TO")
    track.target = aim
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    for i, axis in enumerate(("x", "y", "z")):
        wave = "sin" if axis == "x" else "cos"
        expr = f"{cam[axis]}+{amp[axis]}*{wave}(2*pi*frame/{period})"
        obj.driver_add("location", i).driver.expression = expr
    log("portada.travelling", period=period, amp=amp)


def plan_view(data, plane):
    g, r = data["aircraft"], data["render"]
    flat_world(data["colors"]["fondo_claro"], PLAN_LIGHT)
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = PLAN_SUN
    link(bpy.data.objects.new("sun", lamp)).rotation_euler = (math.radians(PLAN_SUN_ELEVATION), 0, 0)
    for hub in plane.props:
        hub.rotation_euler.x = math.pi / (TWO * g["propeller_blades"])
    plane.root.rotation_euler.z = HALF * math.pi
    size = g["span"] * PLAN_MARGIN
    centre = HALF * (g["nose_x"] + g["tail_x"])
    camera(0, centre, PLAN_HEIGHT_M, (0, centre, 0), PLAN_LENS_MM, ortho_scale=size)
    height = round(r["plan_width"] * g["length"] * PLAN_MARGIN / size)
    setup_render(r["plan_width"], height, r["samples_still"], transparent=True)
    log("portada.plan_view", width=r["plan_width"], height=height)


def main():
    mode = (args() or ["still"])[0]
    data = scene_data()
    reset()
    plane = scene(data, mode)
    out = ROOT / data["rutas"]["figuras"]
    out.mkdir(parents=True, exist_ok=True)
    r = data["render"]
    log("portada.main", mode=mode)
    if mode == "planta":
        plan_view(data, plane)
        render_still(out / "avion_planta.png")
        return
    blur = data["portada"]["shutter"]
    if mode == "still":
        setup_render(r["width"], r["height"], r["samples_still"], motion_blur=data["portada"]["shutter_still"])
        bpy.context.scene.frame_set(STILL_FRAME)
        render_still(out / "portada_avion.png")
        return
    setup_render(r["width"], r["height"], r["samples_video"], motion_blur=blur)
    bpy.context.scene.render.fps = r["fps"]
    frames = ROOT / data["rutas"]["fotogramas"] / "portada"
    frames.mkdir(parents=True, exist_ok=True)
    render_frames(frames, r["fps"] * (r["loop_s"] + r["fade_s"]))


if __name__ == "__main__":
    main()
