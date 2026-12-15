"""The B1 aircraft in Blender, at real scale: x forward, y to port, z up, z = 0 under the wheels, x = 0 at the wing quarter chord."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from comun import link, log, loft, material, materials

AIRFOIL_POINTS = 22
QUARTER = 0.25
HALF = 0.5
TWO = 2
FULL_TURN_DEG = 360
HALF_TURN_DEG = 180
SECONDS_PER_MINUTE = 60
DIHEDRAL_DEG = 2.0
TIP_INSET_M = 0.06
TIP_THICKNESS = 0.45
WING_SEAT_M = -0.04
FUSELAGE_RINGS = 64
FUSELAGE_POINTS = 48
SUPERELLIPSE = 2.6
STRIPE_ANGLE_DEG = 14
TANK_WINDOW_HALF_DEG = 55
NACELLE_AHEAD = 0.55
NACELLE_DROP_M = 0.06
NACELLE_RINGS = 18
ROUND_POINTS = 24
NACELLE_EXPONENT = 3
SPINNER_LENGTH_M = 0.22
SPINNER_TIP = 0.92
HUB_BARREL_RADIUS_M = 0.12
HUB_BARREL_LENGTH_M = 0.2
CUFF_RADIUS_M = 0.04
CUFF_REACH = 0.3
HUB_RADIUS_FRACTION = 0.12
BLADE_SECTIONS = 12
BLADE_ROOT_CHORD_M = 0.13
BLADE_TIP_CHORD_M = 0.05
BLADE_THICKNESS = 0.12
PITCH_M = 0.72
PITCH_EXTRA_DEG = 3
VT_TAPER = 0.6
VT_SWEEP_M = 0.45
FLUID_INSET = 0.94
BOOM_BEHIND_M = 0.12
BOOM_DROP_M = 0.24
BOOM_RADIUS_M = 0.025
NOZZLE_LENGTH_M = 0.07
NOZZLE_RADIUS_M = 0.012
PYLONS = 4
STRUT_RADIUS_M = 0.035
MAIN_GEAR_X_M = -0.35
NOSE_GEAR_BACK_M = 0.55
NOSE_WHEEL_SCALE = 0.75
WHEEL_WIDTH_M = 0.16
LIGHT_RADIUS_M = 0.045
L_PER_M3 = 1000
MATRIX_SIZE = 4
CUBIC = 3
QUARTIC = 4


def naca(camber, thickness, coef, n=AIRFOIL_POINTS):
    """Closed NACA 4-digit loop (chord fraction, height fraction): trailing edge, upper side, leading edge, lower side."""
    upper, lower = [], []
    p = coef["camber_position"]
    for i in range(n + 1):
        x = HALF * (1 - math.cos(math.pi * i / n))
        yt = coef["scale"] * thickness * (coef["a0"] * math.sqrt(x) + coef["a1"] * x + coef["a2"] * x ** TWO
                                          + coef["a3"] * x ** CUBIC + coef["a4"] * x ** QUARTIC)
        if x < p:
            yc = camber / p ** TWO * (TWO * p * x - x * x)
        else:
            yc = camber / (1 - p) ** TWO * (1 - TWO * p + TWO * p * x - x * x)
        upper.append((x, yc + yt))
        lower.append((x, yc - yt))
    return list(reversed(upper)) + lower[1:-1]


def rod(name, p, q, radius, mat, parent):
    p, q = Vector(p), Vector(q)
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=(q - p).length, vertices=ROUND_POINTS,
                                        location=(p + q) * HALF)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def sphere(name, location, radius, mat, parent):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location, segments=ROUND_POINTS,
                                         ring_count=ROUND_POINTS // TWO)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def circle(radius, count=ROUND_POINTS):
    return [(radius * math.cos(math.tau * i / count), radius * math.sin(math.tau * i / count)) for i in range(count)]


class Aircraft:
    def __init__(self, geo, specs, colours):
        self.g = geo
        self.root = link(bpy.data.objects.new("aircraft", None))
        self.m = materials(specs, colours)
        self.wing_z = geo["gear_clearance"] + geo["fuselage_height"] + WING_SEAT_M
        self.le_x = QUARTER * geo["chord"]
        self.props = []
        self.window = (-HALF * geo["tank_length"], HALF * geo["tank_length"])

    def add(self, obj, *mats):
        link(obj, self.root)
        for m in mats:
            obj.data.materials.append(m)
        return obj

    def wing(self):
        g = self.g
        foil = naca(g["airfoil_camber"], g["airfoil_thickness"], g["naca"])
        half = HALF * g["span"]
        dihedral = math.tan(math.radians(DIHEDRAL_DEG))
        stations = [(-half, TIP_THICKNESS), (-half + TIP_INSET_M, 1), (0, 1), (half - TIP_INSET_M, 1), (half, TIP_THICKNESS)]
        rings = []
        for y, scale in stations:
            z0 = self.wing_z + abs(y) * dihedral
            rings.append([(self.le_x - x * g["chord"], y, z0 + z * g["chord"] * scale) for x, z in foil])
        self.add(loft("wing", rings), self.m["skin"])
        log("avion.wing", span=g["span"], chord=g["chord"], z=round(self.wing_z, 2))

    def fuselage_station(self, f):
        prof = self.g["fuselage_profile"]
        for a, b in zip(prof, prof[1:]):
            if a["f"] <= f <= b["f"]:
                t = (f - a["f"]) / (b["f"] - a["f"])
                return {k: a[k] + t * (b[k] - a[k]) for k in ("w", "h", "z")}
        return {k: prof[-1][k] for k in ("w", "h", "z")}

    def hull_z(self, x, side):
        """Height of the fuselage top (side=+1) or belly (side=-1) at station x."""
        g = self.g
        s = self.fuselage_station((g["nose_x"] - x) / g["length"])
        return g["gear_clearance"] + g["fuselage_height"] * (s["z"] + side * HALF * s["h"])

    def fuselage(self, window_on):
        g = self.g
        rings, xs = [], []
        for k in range(FUSELAGE_RINGS + 1):
            f = k / FUSELAGE_RINGS
            s = self.fuselage_station(f)
            x = g["nose_x"] - f * g["length"]
            w, h = HALF * s["w"] * g["fuselage_width"], HALF * s["h"] * g["fuselage_height"]
            zc = g["gear_clearance"] + s["z"] * g["fuselage_height"]
            ring = []
            for i in range(FUSELAGE_POINTS):
                a = math.tau * i / FUSELAGE_POINTS
                ca, sa = math.cos(a), math.sin(a)
                ring.append((x, w * math.copysign(abs(ca) ** (TWO / SUPERELLIPSE), ca),
                             zc + h * math.copysign(abs(sa) ** (TWO / SUPERELLIPSE), sa)))
            rings.append(ring)
            xs.append(x)
        obj = self.add(loft("fuselage", rings), self.m["skin"], self.m["red"], self.m["window"])
        self.paint_fuselage(obj, xs, window_on)
        self.tail_z = g["gear_clearance"] + self.fuselage_station(1)["z"] * g["fuselage_height"]
        log("avion.fuselage", rings=len(rings), length=g["length"])

    def paint_fuselage(self, obj, xs, window_on):
        """Red pinstripe along both sides; cutaway on the starboard side where the tank sits."""
        n = FUSELAGE_POINTS
        stripe = {round(n * STRIPE_ANGLE_DEG / FULL_TURN_DEG), round(n * (HALF - STRIPE_ANGLE_DEG / FULL_TURN_DEG))}
        x0, x1 = self.window
        window = 0
        for poly in obj.data.polygons[: (len(xs) - 1) * n]:
            ring, i = divmod(poly.index, n)
            angle = FULL_TURN_DEG * (i + HALF) / n
            in_tank = x0 <= HALF * (xs[ring] + xs[ring + 1]) <= x1
            if window_on and in_tank and abs(angle - HALF_TURN_DEG) < TANK_WINDOW_HALF_DEG:
                poly.material_index = TWO
                window += 1
            elif i in stripe:
                poly.material_index = 1
        log("avion.paint_fuselage", stripe=len(stripe), window_faces=window)

    def tank(self):
        g = self.g
        r, length = HALF * g["tank_diameter"], g["tank_length"]
        zc = g["gear_clearance"] + HALF * g["fuselage_height"]
        shell = rod("tank", (HALF * length, 0, zc), (-HALF * length, 0, zc), r, self.m["tank"], self.root)
        bpy.context.view_layer.update()
        bm = bmesh.new()
        bm.from_mesh(shell.data)
        world = shell.matrix_world
        cut = [f for f in bm.faces if (world @ f.calc_center_median()).y < -HALF * r]
        bmesh.ops.delete(bm, geom=cut, context="FACES")
        bm.to_mesh(shell.data)
        bm.free()
        fluid = rod("fluid", (HALF * length * FLUID_INSET, 0, zc), (-HALF * length * FLUID_INSET, 0, zc),
                    r * FLUID_INSET, self.m["fluid"], self.root)
        bpy.context.view_layer.update()
        bm = bmesh.new()
        bm.from_mesh(fluid.data)
        to_local = fluid.matrix_world.inverted()
        level = zc + (g["tank_fill"] - HALF) * TWO * r * FLUID_INSET
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=to_local @ Vector((0, 0, level)),
                               plane_no=to_local.to_3x3() @ Vector((0, 0, 1)), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=bm.edges[:])
        bm.to_mesh(fluid.data)
        bm.free()
        log("avion.tank", litres=round(math.pi * r * r * length * L_PER_M3), fill=g["tank_fill"])

    def tail(self):
        g = self.g
        foil = naca(0, g["tail_thickness"], g["naca"])
        le = g["tail_x"] + g["ht_chord"]
        z = self.tail_z
        rings = [[(le - x * g["ht_chord"], y, z + h * g["ht_chord"]) for x, h in foil]
                 for y in (-HALF * g["ht_span"], HALF * g["ht_span"])]
        self.add(loft("ht", rings), self.m["skin"])
        root_c = g["vt_chord"] / ((1 + VT_TAPER) * HALF)
        tip_c = root_c * VT_TAPER
        vt_le = g["tail_x"] + root_c
        rings = [[(vt_le - x * root_c, h * root_c, z) for x, h in foil],
                 [(vt_le - VT_SWEEP_M - x * tip_c, h * tip_c, z + g["vt_height"]) for x, h in foil]]
        self.add(loft("vt", rings), self.m["skin"])
        log("avion.tail", ht_span=round(g["ht_span"], 2), vt_height=round(g["vt_height"], 2), vt_root=round(root_c, 2))

    def nacelles_and_props(self):
        g = self.g
        r = HALF * g["nacelle_diameter"]
        front = self.le_x + NACELLE_AHEAD * g["nacelle_length"]
        z = self.wing_z - NACELLE_DROP_M
        for y0 in g["propeller_stations"]:
            for y in (y0, -y0):
                rings = []
                for k in range(NACELLE_RINGS + 1):
                    t = k / NACELLE_RINGS
                    rr = r * max(1 - abs(TWO * t - 1) ** NACELLE_EXPONENT, 0) ** HALF
                    x = front - t * g["nacelle_length"]
                    rings.append([(x, y + cy, z + cz) for cy, cz in circle(rr)])
                self.add(loft(f"nacelle_{y:+.1f}", rings), self.m["skin"])
                self.propeller((front, y, z))
        log("avion.nacelles_and_props", props=len(self.props))

    def propeller(self, centre):
        g = self.g
        hub = link(bpy.data.objects.new("prop", None), self.root)
        hub.location = centre
        radius = HALF * g["propeller_diameter"]
        r = HALF * g["nacelle_diameter"]
        barrel = HUB_BARREL_RADIUS_M
        rod("pitch_hub", (0, 0, 0), (HUB_BARREL_LENGTH_M, 0, 0), barrel, self.m["boom"], hub)
        spin = [[(HUB_BARREL_LENGTH_M + SPINNER_LENGTH_M * t, cy, cz) for cy, cz in circle(barrel * (1 - t) ** HALF)]
                for t in (0, HALF, SPINNER_TIP)]
        link(loft("spinner", spin), hub, self.m["grey"])
        cuff_x = HALF * HUB_BARREL_LENGTH_M
        for b in range(g["propeller_blades"]):
            rot = Matrix.Rotation(math.tau * b / g["propeller_blades"], MATRIX_SIZE, "X")
            rod("pitch_cuff", rot @ Vector((cuff_x, 0, barrel)), rot @ Vector((cuff_x, 0, CUFF_REACH * radius)),
                CUFF_RADIUS_M, self.m["boom"], hub)
            rings = []
            for k in range(BLADE_SECTIONS + 1):
                rr = radius * (HUB_RADIUS_FRACTION + (1 - HUB_RADIUS_FRACTION) * k / BLADE_SECTIONS)
                chord = BLADE_ROOT_CHORD_M + (BLADE_TIP_CHORD_M - BLADE_ROOT_CHORD_M) * k / BLADE_SECTIONS
                beta = math.atan(PITCH_M / (math.tau * rr)) + math.radians(PITCH_EXTRA_DEG)
                cd = Vector((-math.sin(beta), math.cos(beta), 0))
                td = Vector((math.cos(beta), math.sin(beta), 0))
                ring = [Vector((cuff_x, 0, rr)) + chord * HALF * u * cd + chord * BLADE_THICKNESS * HALF * v * td
                        for u, v in circle(1)]
                rings.append([tuple(rot @ p) for p in ring])
            link(loft("blade", rings), hub, self.m["dark"])
        self.props.append(hub)

    def gear(self):
        g = self.g
        wr = HALF * g["wheel_diameter"]
        belly = g["gear_clearance"] + QUARTER * g["fuselage_height"]
        for y in (HALF * g["main_gear_track"], -HALF * g["main_gear_track"]):
            rod("strut", (MAIN_GEAR_X_M, QUARTER * y, belly), (MAIN_GEAR_X_M, y, wr), STRUT_RADIUS_M, self.m["grey"], self.root)
            rod("wheel", (MAIN_GEAR_X_M, y - WHEEL_WIDTH_M * HALF, wr), (MAIN_GEAR_X_M, y + WHEEL_WIDTH_M * HALF, wr), wr,
                self.m["dark"], self.root)
        nx = g["nose_x"] - NOSE_GEAR_BACK_M
        rod("nose_strut", (nx, 0, belly), (nx, 0, wr), STRUT_RADIUS_M, self.m["grey"], self.root)
        rod("nose_wheel", (nx, -WHEEL_WIDTH_M * HALF, wr), (nx, WHEEL_WIDTH_M * HALF, wr), wr * NOSE_WHEEL_SCALE,
            self.m["dark"], self.root)

    def boom(self):
        g = self.g
        x = self.le_x - g["chord"] - BOOM_BEHIND_M
        self.boom_z = self.wing_z - BOOM_DROP_M
        half = HALF * g["boom_span"]
        rod("boom", (x, -half, self.boom_z), (x, half, self.boom_z), BOOM_RADIUS_M, self.m["boom"], self.root)
        for k in range(PYLONS):
            y = -half + (k + HALF) * g["boom_span"] / PYLONS
            rod("pylon", (x + BOOM_BEHIND_M, y, self.wing_z), (x, y, self.boom_z), BOOM_RADIUS_M, self.m["boom"], self.root)
        self.nozzles = []
        for k in range(g["nozzles"]):
            y = -half + k * g["boom_span"] / (g["nozzles"] - 1)
            rod("nozzle", (x, y, self.boom_z), (x, y, self.boom_z - NOZZLE_LENGTH_M), NOZZLE_RADIUS_M, self.m["dark"], self.root)
            self.nozzles.append((x, y, self.boom_z - NOZZLE_LENGTH_M))
        self.boom_x = x
        log("avion.boom", span=round(g["boom_span"], 2), nozzles=len(self.nozzles), z=round(self.boom_z, 2))

    def lights(self):
        g = self.g
        half = HALF * g["span"]
        z = self.wing_z + half * math.tan(math.radians(DIHEDRAL_DEG))
        x = self.le_x - HALF * g["chord"]
        sphere("port", (x, half, z), LIGHT_RADIUS_M, self.m["light_port"], self.root)
        sphere("starboard", (x, -half, z), LIGHT_RADIUS_M, self.m["light_starboard"], self.root)
        sphere("tail_light", (g["tail_x"], 0, self.tail_z), LIGHT_RADIUS_M, self.m["light_tail"], self.root)

    def spin_props(self, fps):
        """Drive each propeller at the cruise rpm of B1, so motion blur turns the blades into a disc."""
        per_frame = math.tau * self.g["rpm_cruise"] / SECONDS_PER_MINUTE / fps
        for hub in self.props:
            hub.driver_add("rotation_euler", 0).driver.expression = f"frame*{per_frame:.6f}"
        log("avion.spin_props", rpm=self.g["rpm_cruise"], rad_per_frame=round(per_frame, 3))

    def ghost(self, alpha, parts=("fuselage", "nacelle")):
        """See-through skin on the named parts so what is inside shows (tour and battery pieces)."""
        m = material("ghost", "#FFFFFF", HALF)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
        count = 0
        for obj in self.root.children:
            if obj.name.startswith(parts) and obj.type == "MESH":
                obj.data.materials.clear()
                obj.data.materials.append(m)
                count += 1
        log("avion.ghost", objects=count, alpha=alpha)

    def build(self, tank=True):
        self.wing()
        self.fuselage(tank)
        if tank:
            self.tank()
        self.tail()
        self.nacelles_and_props()
        self.gear()
        self.boom()
        self.lights()
        return self
