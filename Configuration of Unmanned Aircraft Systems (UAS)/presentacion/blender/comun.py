"""Piezas compartidas por los guiones de Blender: configuración, macros, materiales, dron, luz, cámara y render."""
import json
import math
import os
import re
import sys
import time

import bpy
from mathutils import Color, Vector

DIR = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(DIR, "estilos.json"), encoding="utf-8"))
U = CFG["unidades"]
MACRO = re.compile(r"\\newcommand\{\\v(\w+)\}\{([\d{},]+)\}")


def ruta(clave):
    return os.path.normpath(os.path.join(DIR, CFG["rutas"][clave]))


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def macros():
    texto = open(ruta("valores"), encoding="utf-8").read()
    valores = {n: float(v.replace("{,}", ".")) for n, v in MACRO.findall(texto)}
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.macros.leidas n={len(valores)}", file=sys.stderr)
    return valores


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


def clasificar(partes):
    """Nombra cada isla por su caja: la más ancha es el ala, la más larga el fuselaje, la más adelantada la hélice..."""
    lo, hi = {}, {}
    for p in partes:
        lo[p], hi[p] = caja(p)
    restantes = list(partes)
    reglas = (("Ala", lambda p: (hi[p] - lo[p]).y),
              ("Fuselaje", lambda p: (hi[p] - lo[p]).x),
              ("Helice", lambda p: -(hi[p] + lo[p]).x),
              ("Deriva", lambda p: hi[p].z),
              ("EstabilizadorHorizontal", lambda p: (hi[p] - lo[p]).y))
    for nombre, clave in reglas:
        p = max(restantes, key=clave)
        restantes.remove(p)
        p.name = nombre
        print(f"{time.strftime('%H:%M:%S')} [devlog] comun.clasificar.parte nombre={nombre} verts={len(p.data.vertices)}", file=sys.stderr)
    for p in restantes:
        p.name = "Tren"
    print(f"{time.strftime('%H:%M:%S')} [devlog] comun.clasificar.tren islas={len(restantes)}", file=sys.stderr)


def importar_dron(estilo):
    """Importa el STL en metros, lo separa por islas, asigna materiales y cuelga todo de un vacío centrado."""
    t0 = time.perf_counter()
    bpy.ops.wm.stl_import(filepath=ruta("stl"), global_scale=U["mm_a_m"])
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    partes = list(bpy.context.selected_objects)
    clasificar(partes)
    e, m = CFG["estilos"][estilo], CFG["material"]
    mats = {"cuerpo": mate("dron_cuerpo", e["cuerpo"], m["rugosidad"]),
            "acento": mate("dron_acento", e["acento"], m["rugosidad_acento"])}
    for p in partes:
        p.data.materials.append(mats[CFG["partes"][p.name.split(".")[0]]])
        bpy.ops.object.select_all(action="DESELECT")
        p.select_set(True)
        bpy.context.view_layer.objects.active = p
        bpy.ops.object.shade_smooth_by_angle()
    lo, hi = limites([p.matrix_world @ v.co for p in partes for v in p.data.vertices])
    raiz = bpy.data.objects.new("dron", None)
    bpy.context.scene.collection.objects.link(raiz)
    centro = (lo + hi) / 2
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


def preparar_render(resolucion, transparente=True):
    sc = bpy.context.scene
    r = CFG["render"]
    sc.render.engine = r["motor"]
    sc.eevee.taa_render_samples = r["muestras"]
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
