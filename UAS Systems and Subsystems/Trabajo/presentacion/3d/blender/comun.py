"""Shared Blender helpers of the 3D pieces: scene file, colours, materials, loft meshes, camera, sky and render."""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRGB_KNEE = 0.04045
SRGB_SLOPE = 12.92
SRGB_OFFSET = 0.055
SRGB_GAMMA = 2.4
HEX_BASE = 16
HEX_CHANNELS = (1, 3, 5)
HEX_WIDTH = 2
CHANNEL_MAX = 255
SUN_ANGLE_DEG = 0.53
QUARTER_TURN_DEG = 90
CLIP_END_M = 20000
PREVIEW_PERCENT = 50
FULL_PERCENT = 100
PREVIEW_SAMPLES = 16


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] blender.{point} {pairs}", file=sys.stderr, flush=True)


def args():
    """Arguments after '--' on the Blender command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def scene_data():
    cfg = json.loads((ROOT / "presentacion/3d/datos_3d.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / cfg["rutas"]["escena"]).read_text(encoding="utf-8"))
    log("comun.scene_data", keys=len(data))
    return data


def linear(hex_colour):
    """sRGB hex to the linear RGB that Blender materials expect."""
    out = []
    for i in HEX_CHANNELS:
        c = int(hex_colour[i:i + HEX_WIDTH], HEX_BASE) / CHANNEL_MAX
        out.append(c / SRGB_SLOPE if c <= SRGB_KNEE else ((c + SRGB_OFFSET) / (1 + SRGB_OFFSET)) ** SRGB_GAMMA)
    return tuple(out)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, hex_colour, roughness, metallic=0.0, emission=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*linear(hex_colour), 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Coat Weight"].default_value = coat
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*linear(hex_colour), 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def materials(specs, colours):
    """Named materials from the 'materiales' section: colour name, roughness and optional metal, coat, glass, glow."""
    out = {}
    for name, s in specs.items():
        m = material(name, colours[s["colour"]], s["roughness"], s.get("metallic", 0.0), s.get("emission", 0.0),
                     s.get("coat", 0.0))
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Transmission Weight"].default_value = s.get("transmission", 0.0)
        bsdf.inputs["Alpha"].default_value = s.get("alpha", 1.0)
        out[name] = m
    log("comun.materials", count=len(out))
    return out


def emission_material(name, hex_colour, strength, alpha=1.0):
    """Unlit colour, optionally see-through (alpha < 1), for lines and zones that must keep their palette colour."""
    m = bpy.data.materials.new(name)
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    emi = t.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (*linear(hex_colour), 1)
    emi.inputs["Strength"].default_value = strength
    if alpha >= 1:
        t.links.new(emi.outputs["Emission"], out.inputs["Surface"])
        return m
    mix = t.nodes.new("ShaderNodeMixShader")
    clear = t.nodes.new("ShaderNodeBsdfTransparent")
    mix.inputs["Fac"].default_value = alpha
    t.links.new(clear.outputs["BSDF"], mix.inputs[1])
    t.links.new(emi.outputs["Emission"], mix.inputs[2])
    t.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def link(obj, parent=None, mat=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def loft(name, rings, cap=True, smooth=True):
    """Mesh through rings of equal point count (each a list of xyz); closed rings, optional end caps."""
    bm = bmesh.new()
    verts = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(verts, verts[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        bm.faces.new(list(reversed(verts[0])))
        bm.faces.new(verts[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.shade_smooth()
    return bpy.data.objects.new(name, mesh)


def empty(name, location=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    obj.location = location
    return link(obj, parent)


def camera(x, y, z, target, lens_mm, ortho_scale=None):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens_mm
    cam.clip_end = CLIP_END_M
    if ortho_scale:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho_scale
    obj = link(bpy.data.objects.new("cam", cam))
    obj.location = (x, y, z)
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = obj
    log("comun.camera", x=x, y=y, z=z, lens=lens_mm, ortho=ortho_scale)
    return obj


def sky(sun_elevation_deg, sun_azimuth_deg, strength, sun_strength, sun_colour="#FFFFFF"):
    """Physical sky plus a sun lamp at the same position, so shadows and sky colour agree."""
    world = bpy.data.worlds.new("world")
    bpy.context.scene.world = world
    t = world.node_tree
    tex = t.nodes.new("ShaderNodeTexSky")
    tex.sky_type = "MULTIPLE_SCATTERING"
    tex.sun_disc = False
    tex.sun_elevation = math.radians(sun_elevation_deg)
    tex.sun_rotation = math.radians(sun_azimuth_deg)
    bg = t.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    t.links.new(tex.outputs["Color"], bg.inputs["Color"])
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = sun_strength
    lamp.color = linear(sun_colour)
    lamp.angle = math.radians(SUN_ANGLE_DEG)
    obj = link(bpy.data.objects.new("sun", lamp))
    obj.rotation_euler = (math.radians(QUARTER_TURN_DEG - sun_elevation_deg), 0,
                          math.radians(sun_azimuth_deg + QUARTER_TURN_DEG))
    log("comun.sky", elevation=sun_elevation_deg, azimuth=sun_azimuth_deg)
    return lamp


def flat_world(hex_colour, strength):
    world = bpy.data.worlds.new("world")
    bpy.context.scene.world = world
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*linear(hex_colour), 1)
    bg.inputs["Strength"].default_value = strength


def setup_render(width, height, samples, transparent=False, motion_blur=None, look="AgX - Medium High Contrast",
                 view="AgX"):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
    preview = "preview" in args()
    sc.render.resolution_percentage = PREVIEW_PERCENT if preview else FULL_PERCENT
    sc.cycles.samples = PREVIEW_SAMPLES if preview else samples
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = view
    sc.view_settings.look = look
    sc.render.use_motion_blur = motion_blur is not None
    if motion_blur is not None:
        sc.render.motion_blur_shutter = motion_blur
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "METAL"
    sc.cycles.device = "GPU"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    log("comun.setup_render", w=width, h=height, samples=samples, transparent=transparent, blur=motion_blur)


def render_still(path):
    t0 = time.time()
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log("comun.render_still", path=Path(path).name, ms=round((time.time() - t0) * 1000))


def render_frames(folder, frames):
    t0 = time.time()
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.filepath = str(Path(folder) / "f_")
    bpy.ops.render.render(animation=True)
    log("comun.render_frames", folder=Path(folder).name, frames=frames, ms=round((time.time() - t0) * 1000))
