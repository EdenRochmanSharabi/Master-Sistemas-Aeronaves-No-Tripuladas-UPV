"""Aircraft tour: the whole B1 aircraft over the crop with a cutaway fuselage, its systems in place, and the pixel box of each part.

blender --background --python tour.py -- still [preview]
Writes Lenguaje Visual temas/campo/3d/imagenes/tour_general.png and presentacion/3d/tour_puntos.json (box and centre of each group and of each piece).
Same light, sky and crop as the cover; the starboard side of the fuselage is cut open over the tank and the packs.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import DIHEDRAL_DEG, VT_SWEEP_M, VT_TAPER, Aircraft, naca, rod  # noqa: E402
from comun import ROOT, args, camera, log, material, render_still, reset, scene_data, setup_render, sky  # noqa: E402
from portada import field  # noqa: E402

HALF = 0.5
TWO = 2
OUTLINE_RADIUS_M = 0.014
METAL = 0.9
SATIN = 0.35
PREVIEW_FACTOR = 4
AXES = "xyz"


def upper_surface(geo, chord_frac, thickness):
    """Height of the upper surface over the chord line, as a fraction of chord, at chord_frac."""
    loop = naca(geo["airfoil_camber"], thickness, geo["naca"])
    upper = loop[: len(loop) // TWO + 1]
    return min(upper, key=lambda p: abs(p[0] - chord_frac))[1]


def solid(part, location, colours, name):
    metal = METAL if part.get("metal") else 0.0
    mat = material(name, colours[part["colour"]], SATIN, metallic=metal)
    shape, size = part["shape"], part["size"]
    if shape != "box":
        idx = AXES.index(shape[-1])
        start, end = Vector(location), Vector(location)
        start[idx] -= HALF * size[1]
        end[idx] += HALF * size[1]
        return rod(name, start, end, HALF * size[0], mat, None)
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.scale = size
    obj.name = name
    obj.data.materials.append(mat)
    return obj


class Tour:
    def __init__(self, data):
        self.data, self.g, self.c = data, data["aircraft"], data["colors"]
        self.t = data["tour"]
        self.plane = Aircraft(self.g, data["materiales"], self.c)
        self.plane.window = tuple(self.t["cutaway_x"])
        self.plane.build()
        self.groups = {k: [] for k in self.t["groups"]}
        self.half = HALF * self.g["span"]
        self.dihedral = math.tan(math.radians(DIHEDRAL_DEG))

    def wing_point(self, span_frac, chord_frac, dz, side=1):
        g, p = self.g, self.plane
        y = side * span_frac * self.half
        lift = upper_surface(g, max(0, min(1, chord_frac)), g["airfoil_thickness"]) * g["chord"]
        return Vector((p.le_x - chord_frac * g["chord"], y, p.wing_z + abs(y) * self.dihedral + lift + dz))

    def tail_point(self, frame, span_frac, chord_frac, side=1):
        g, p = self.g, self.plane
        if frame == "ht":
            le = g["tail_x"] + g["ht_chord"]
            return Vector((le - chord_frac * g["ht_chord"], side * span_frac * HALF * g["ht_span"], p.tail_z))
        root = g["vt_chord"] / ((1 + VT_TAPER) * HALF)
        local = root * (1 - (1 - VT_TAPER) * span_frac)
        le = g["tail_x"] + root - VT_SWEEP_M * span_frac
        return Vector((le - chord_frac * local, 0, p.tail_z + span_frac * g["vt_height"]))

    def outline(self, part, side, name):
        """Hinge line and side edges of a control surface, drawn on the skin."""
        mat = material(name, self.c[part["colour"]], SATIN)
        (s0, s1), (c0, c1) = part["span"], part["chord"]
        frame = part["frame"]
        if frame == "wing":
            pt = lambda s, c: self.wing_point(s, c, 0, side)
        else:
            pt = lambda s, c: self.tail_point(frame, s, c, side)
        corners = [pt(s0, c0), pt(s1, c0), pt(s1, c1), pt(s0, c1), pt(s0, c0)]
        return [rod(name, a, b, OUTLINE_RADIUS_M, mat, None) for a, b in zip(corners, corners[1:])]

    def locations(self, part):
        frame = part["frame"]
        sides = (1, -1) if part.get("mirror") else (1,)
        if frame == "body":
            return [Vector(part["at"])]
        if frame == "hull":
            side = 1 if part["side"] == "top" else -1
            return [Vector((part["x"], 0, self.plane.hull_z(part["x"], side) + part["dz"]))]
        if frame == "wing":
            return [self.wing_point(part["span"], part["chord"], part.get("dz", 0), s) for s in sides]
        if frame == "nacelle":
            return [Vector(h.location) + Vector((part["dx"], 0, 0)) for h in self.plane.props]
        return [self.tail_point(frame, part["span"], part["chord"], s) + Vector((0, 0, part.get("dz", 0))) for s in sides]

    def place(self, part, i):
        name = f"{part['group']}_{i}"
        if part["shape"] == "outline":
            sides = (1, -1) if part.get("mirror") else (1,)
            return [o for s in sides for o in self.outline(part, s, name)]
        return [solid(part, loc, self.c, name) for loc in self.locations(part)]

    def packs(self):
        b = self.data["battery"]
        size = b["pack_size"]
        mid = self.plane.hull_z(b["stack_x"], 1) - HALF * self.g["fuselage_height"]
        part = {"shape": "box", "size": size, "colour": self.t["pack_colour"]}
        objs = [solid(part, (x, 0, mid + k * HALF * size[TWO]), self.c, "pack")
                for x in (b["stack_x"], -b["stack_x"]) for k in (-1, 1)]
        log("tour.packs", packs=len(objs), size=[round(s, 3) for s in size])
        return objs

    def build(self):
        self.plane.ghost(self.t["ghost_alpha"], parts=("nacelle",))
        for i, part in enumerate(self.t["parts"]):
            self.groups[part["group"]] += self.place(part, i)
        self.groups["baterias_bms"] += self.packs()
        for objs in self.groups.values():
            for obj in objs:
                obj.parent = self.plane.root
        for group, prefixes in self.t["existing"].items():
            found = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(tuple(prefixes))]
            self.groups[group] += found
            log("tour.build.existing", group=group, objects=len(found))
        log("tour.build", groups=len(self.groups))


def pixel_box(objs, cam, width, height):
    sc = bpy.context.scene
    pts = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]
    xs, ys = [p.x * width for p in pts], [(1 - p.y) * height for p in pts]
    x0, y0, x1, y1 = round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))
    return {"caja": {"x0": x0, "y0": y0, "x1": x1, "y1": y1}, "centro": {"x": round(HALF * (x0 + x1)), "y": round(HALF * (y0 + y1))}}


def boxes(groups, labels, cam, width, height):
    """Box and centre of each group and of each of its pieces, in image pixels from the top left."""
    bpy.context.view_layer.update()
    out = {}
    for group, objs in groups.items():
        entry = {"nombre": labels[group], **pixel_box(objs, cam, width, height)}
        entry["piezas"] = [{"objeto": o.name, **pixel_box([o], cam, width, height)} for o in objs]
        out[group] = entry
        log("tour.boxes", group=group, objects=len(objs), box=tuple(entry["caja"].values()))
    return out


def main():
    data = scene_data()
    reset()
    tour = Tour(data)
    tour.build()
    t, c, p, g = data["tour"], data["colors"], data["portada"], data["aircraft"]
    crop_h = p["crop_height"]["value"]
    plane = tour.plane
    plane.root.location.z = crop_h + p["spray_height"]["value"] - plane.boom_z
    field(c, crop_h, p["row_spacing"]["value"], g["swath"], plane.boom_x, 0, p["field_half_width"], p["field_half_length"])
    sky(p["sun_elevation_deg"], p["sun_azimuth_deg"], p["sky_strength"], p["sun_strength"], p["sun_colour"])
    k = t["camera"]
    cam = camera(k["x"], k["y"], k["z"], (k["target_x"], k["target_y"], k["target_z"]), k["lens_mm"])
    width, height = t["width"], t["height"]
    if "preview" in args():
        width, height = width // PREVIEW_FACTOR, height // PREVIEW_FACTOR
    setup_render(width, height, t["samples"])
    bpy.context.scene.render.resolution_percentage = 100
    points = {"imagen": "../../../Lenguaje Visual/Presentaciones/temas/campo/3d/imagenes/tour_general.png", "ancho": width, "alto": height,
              "nota": "Cajas en píxeles de la imagen, origen arriba a la izquierda; 'piezas' da la caja de cada objeto del "
                      "grupo. Posición de los equipos: disposición estimada.",
              "partes": boxes(tour.groups, t["groups"], cam, width, height)}
    path = ROOT / data["rutas"]["tour_puntos"]
    path.write_text(json.dumps(points, indent=1, ensure_ascii=False), encoding="utf-8")
    log("tour.main.write", path=path.name, parts=len(points["partes"]))
    render_still(ROOT / data["rutas"]["figuras"] / "tour_general.png")


main()
