"""Piezas compartidas por los guiones de Blender: configuración, macros, materiales, dron, luz, cámara y render."""
import csv
import json
import math
import os
import re
import sys
import time

import bpy
from mathutils import Color, Matrix, Vector

DIR = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(DIR, "estilos.json"), encoding="utf-8"))
U = CFG["unidades"]
MACRO = re.compile(r"\\newcommand\{\\v(\w+)\}\{(\d+(?:\{,\}\d+)?)\}")


def ruta(clave):
    return os.path.normpath(os.path.join(DIR, CFG["rutas"][clave]))


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def macros():
    texto = open(ruta("valores"), encoding="utf-8").read()
    valores = {n: float(v.replace("{,}", ".")) for n, v in MACRO.findall(texto)}
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.macros.leidas n={len(valores)}", file=sys.stderr)
    return valores


def dimensiones():
    """Cotas del avión por nombre, de `dimensiones_fusion.csv` (las mismas que construyeron el modelo de Fusion)."""
    with open(ruta("dimensiones"), encoding="utf-8") as f:
        filas = [r for r in csv.DictReader(f) if r["grupo"] != "convenio"]
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.dimensiones.leidas n={len(filas)}", file=sys.stderr)
    return {r["nombre"]: float(r["valor"]) for r in filas}


def cuerpos(componente):
    """Centro de masas (m, ejes del CSV) de cada cuerpo de Fusion del componente pedido."""
    datos = json.load(open(ruta("propiedades"), encoding="utf-8"))
    return {c["nombre"]: Vector(c["cg_m"]) for c in datos["cuerpos"] if c["componente"] == componente}


def cifra(valor):
    return f"{valor:g}".replace(".", ",")


def color(nombre):
    canales = bytes.fromhex(CFG["paleta"][nombre].lstrip("#"))
    c = Color(tuple(x / U["canal_max"] for x in canales)).from_srgb_to_scene_linear()
    return (*c, 1.0)


def mate(nombre, tono, rugosidad):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color(tono)
    bsdf.inputs["Roughness"].default_value = rugosidad
    bsdf.inputs["Specular IOR Level"].default_value = CFG["material"]["especular"]
    return m


def emision(nombre, tono, fuerza):
    """Color plano sin sombreado: líneas, marcas, rótulos y siluetas."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    emi = t.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = color(tono)
    emi.inputs["Strength"].default_value = fuerza
    t.links.new(emi.outputs["Emission"], t.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return m


def limites(puntos):
    return Vector(tuple(map(min, zip(*puntos)))), Vector(tuple(map(max, zip(*puntos))))


def caja(obj):
    return limites([obj.matrix_world @ v.co for v in obj.data.vertices])


def nombrar(partes):
    """Da a cada isla del STL el nombre del cuerpo de Fusion más cercano (caja de la isla frente al centro de masas).

    Emparejamiento voraz por distancia creciente: siete cuerpos van fundidos con otro en el STL y se quedan sin isla."""
    cg = cuerpos("Exterior")
    centros = {p: sum(caja(p), Vector()) / 2 for p in partes}
    pares = sorted((((centros[p] - c).length, p.name, n) for p in partes for n, c in cg.items()))
    por_nombre = {p.name: p for p in partes}
    libres_p, libres_n, peor = set(por_nombre), set(cg), 0.0
    for d, isla, cuerpo in pares:
        if isla in libres_p and cuerpo in libres_n:
            libres_p.discard(isla)
            libres_n.discard(cuerpo)
            por_nombre[isla].name, peor = cuerpo, max(peor, d)
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.nombrar.fin islas={len(partes)} sin_isla={sorted(libres_n)} "
          f"peor_m={round(peor, U['decimales'])}", file=sys.stderr)
    if peor > CFG["dron"]["tolerancia_emparejado_m"]:
        sys.exit(f"Isla sin cuerpo de Fusion cercano: {peor} m")


def zona(nombre, centro, normal, d):
    """Material de las caras de los cuerpos que el STL trae fundidos: puntas y compuerta en el ala, morro y ojiva."""
    z = CFG["dron"]["zonas"]
    if nombre == "Ala" and abs(centro.y) >= d["fin_aleron"] * d["envergadura"] / 2:
        return "azul"
    if (nombre == "Ala" and normal.z > z["normal_tapa"] and centro.z > d["altura_contenedor"]
            and abs(centro.x - d["abscisa_paracaidas"]) <= d["longitud_contenedor"] / 2 and abs(centro.y) <= d["diametro_contenedor"] / 2):
        return "azul"
    if nombre == "Gondola" and centro.x <= z["morro_azul_m"]:
        return "azul"
    if nombre == "Carenado_motor" and centro.x >= d["abscisa_helice"]:
        return "oscuro"
    return None


def pintura(nombre, m):
    """Pintura del avión: color, rugosidad, metal y barniz de `estilos.json` (dron.materiales)."""
    mat = mate(nombre, m["tono"], m["rugosidad"])
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = m.get("metalico", 0.0)
    bsdf.inputs["Coat Weight"].default_value = m.get("barniz", 0.0)
    return mat


def halo(nombre, tono, fuerza, potencia):
    """Brillo de una luz: emisión que se desvanece hacia el borde de la esfera."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    t = m.node_tree
    t.nodes.clear()
    capa, resta, pot = t.nodes.new("ShaderNodeLayerWeight"), t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMath")
    resta.operation, pot.operation = "SUBTRACT", "POWER"
    resta.inputs[0].default_value, pot.inputs[1].default_value = 1.0, potencia
    emi, vacio, mezcla = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeBsdfTransparent"), t.nodes.new("ShaderNodeMixShader")
    emi.inputs["Color"].default_value, emi.inputs["Strength"].default_value = color(tono), fuerza
    t.links.new(capa.outputs["Facing"], resta.inputs[1])
    t.links.new(resta.outputs["Value"], pot.inputs[0])
    t.links.new(pot.outputs["Value"], mezcla.inputs["Fac"])
    t.links.new(vacio.outputs["BSDF"], mezcla.inputs[1])
    t.links.new(emi.outputs["Emission"], mezcla.inputs[2])
    t.links.new(mezcla.outputs["Shader"], t.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return m


def materiales(dr):
    mats = {k: pintura(f"dron_{k}", m) for k, m in dr["materiales"].items()}
    mats.update({k: emision(f"dron_{k}", tono, dr["luces"]["fuerza"]) for k, tono in dr["luces"]["tonos"].items()})
    return mats


def pintar(p, mats, d):
    """Material del cuerpo y, en los cuerpos fundidos, material por cara según su zona."""
    nombre = p.name.split(".")[0]
    clave = CFG["dron"]["partes"][nombre]
    p.data.materials.append(mats[clave])
    extra = {}
    for cara in p.data.polygons:
        z = zona(nombre, cara.center, cara.normal, d)
        if z is not None:
            if z not in extra:
                p.data.materials.append(mats[z])
                extra[z] = len(p.data.materials) - 1
            cara.material_index = extra[z]
    if extra:
        print(f"{time.strftime('%H:%M:%S')} [devlog] comun.pintar.zonas parte={nombre} zonas={sorted(extra)}", file=sys.stderr)
    return clave


def halos(p, tono, dr):
    """Esfera de brillo alrededor de una luz de navegación, colgada de la propia luz."""
    lo, hi = caja(p)
    l = dr["luces"]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=(hi - lo).x / 2 * l["halo_factor"], location=(lo + hi) / 2)
    h = bpy.context.active_object
    h.name, h.visible_shadow = f"halo_{p.name}", False
    h.data.materials.append(halo(f"halo_{p.name}", tono, l["halo_fuerza"], l["halo_potencia"]))
    h.parent = p
    h.matrix_parent_inverse = p.matrix_world.inverted()
    return h


def importar_dron(estilo, brillo=True):
    """Importa el STL de Fusion v2 en metros y ejes del CSV, nombra cada isla por su cuerpo, la pinta y cuelga todo de un vacío centrado."""
    t0 = time.perf_counter()
    d, dr = dimensiones(), CFG["dron"]
    bpy.ops.wm.stl_import(filepath=ruta("stl"), global_scale=U["mm_a_m"])
    o = bpy.context.selected_objects[0]
    o.data.transform(Matrix.Translation((0, 0, d["cota_suelo"])) @ o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    partes = list(bpy.context.selected_objects)
    nombrar(partes)
    mats = materiales(dr)
    for p in partes:
        clave = pintar(p, mats, d)
        bpy.ops.object.select_all(action="DESELECT")
        p.select_set(True)
        bpy.context.view_layer.objects.active = p
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(dr["angulo_suavizado_deg"]))
        if brillo and clave in dr["luces"]["tonos"]:
            halos(p, dr["luces"]["tonos"][clave], dr)
    lo, hi = limites([p.matrix_world @ v.co for p in partes for v in p.data.vertices])
    raiz = bpy.data.objects.new("dron", None)
    bpy.context.scene.collection.objects.link(raiz)
    centro = (lo + hi) / 2
    raiz["centro"] = centro
    for p in partes:
        p.parent = raiz
        p.location -= centro
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.importar_dron.fin estilo={estilo} partes={len(partes)} "
          f"dims={tuple(round(v, U['decimales']) for v in hi - lo)} ms={round((time.perf_counter() - t0) * U['ms_por_s'])}", file=sys.stderr)
    return raiz, hi - lo


def mundo(estilo):
    e, l = CFG["estilos"][estilo], CFG["luz"]
    sc = bpy.context.scene
    luz = bpy.data.lights.new("sol", "SUN")
    luz.energy = e["sol_fuerza"]
    luz.color = color(e["sol"])[:-1]
    luz.angle = math.radians(l["angulo_deg"])
    o = bpy.data.objects.new("sol", luz)
    o.rotation_euler = (math.radians(l["cuarto_giro"] - l["elevacion"]), 0, math.radians(l["azimut"]))
    sc.collection.objects.link(o)
    w = bpy.data.worlds.new("mundo")
    sc.world = w
    w.use_nodes = True
    fondo = w.node_tree.nodes["Background"]
    fondo.inputs["Color"].default_value = color(e["ambiente"])
    fondo.inputs["Strength"].default_value = e["ambiente_fuerza"]


def camara(c, objetivo, radio=None, orto=None):
    """Cámara que mira al objetivo desde azimut y elevación; a la distancia que encaja el radio, si se da."""
    cam = bpy.data.cameras.new("cam")
    cam.angle = math.radians(c["fov"])
    cam.clip_end = c.get("clip", cam.clip_end)
    if orto:
        cam.type, cam.ortho_scale = "ORTHO", orto
    o = bpy.data.objects.new("cam", cam)
    bpy.context.scene.collection.objects.link(o)
    az, el = math.radians(c["azimut"]), math.radians(c["elevacion"])
    distancia = c["distancia"] if radio is None else radio / math.sin(cam.angle / 2) * c["margen"]
    sale = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    o.location = Vector(objetivo) + sale * distancia
    o.rotation_euler = (Vector(objetivo) - o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.camara.fin distancia={round(distancia, U['decimales'])} orto={orto}", file=sys.stderr)
    return o


def cycles(muestras):
    """Cycles con la GPU Metal si la hay; si no, CPU."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = muestras, True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for disp in prefs.devices:
            disp.use = True
        sc.cycles.device = "GPU"
    except TypeError as e:
        print(f"{time.strftime('%H:%M:%S')} [devlog] comun.cycles.cpu error={e}", file=sys.stderr)
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.cycles.dispositivo {sc.cycles.device} muestras={muestras}", file=sys.stderr)


def preparar_render(resolucion, transparente=True, muestras_cycles=None):
    sc = bpy.context.scene
    r = CFG["render"]
    sc.render.engine = r["motor"]
    sc.eevee.taa_render_samples = r["muestras"]
    if muestras_cycles:
        cycles(muestras_cycles)
    sc.render.resolution_x, sc.render.resolution_y = resolucion
    sc.render.resolution_percentage = U["porcentaje"]
    sc.render.fps = r["fps"]
    sc.render.film_transparent = transparente
    try:
        sc.view_settings.view_transform = r["vista"]
    except TypeError as e:
        print(f"{time.strftime('%H:%M:%S')} [devlog] comun.preparar_render.vista error={e}", file=sys.stderr)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"


def renderizar(salida, animacion=False):
    t0 = time.perf_counter()
    sc = bpy.context.scene
    sc.render.filepath = salida
    bpy.ops.render.render(animation=animacion, write_still=not animacion)
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.renderizar.fin salida={os.path.basename(salida)} animacion={animacion} "
          f"desde={sc.frame_start} hasta={sc.frame_end} ms={round((time.perf_counter() - t0) * U['ms_por_s'])}", file=sys.stderr)


def salida(*partes):
    destino = os.path.join(ruta("salida"), *partes)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    return destino
