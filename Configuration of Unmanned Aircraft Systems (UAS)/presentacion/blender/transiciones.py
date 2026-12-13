"""blender -b -P transiciones.py -- cruce | corrientes | nubes

Animaciones cortas con canal alfa para pasar de una diapositiva a otra.
"""
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import CFG, args, camara, emision, importar_dron, macros, mate, mundo, preparar_render, renderizar, salida  # noqa: E402

T = CFG["transiciones"]


def escena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, round(T["segundos"] * CFG["render"]["fps"])
    return sc


def progreso(sc, f):
    return (f - sc.frame_start) / (sc.frame_end - sc.frame_start)


def linea(nombre, puntos, grosor, mat):
    datos = bpy.data.curves.new(nombre, "CURVE")
    datos.dimensions, datos.bevel_depth = "3D", grosor / 2
    tramo = datos.splines.new("POLY")
    tramo.points.add(len(puntos) - 1)
    for p, q in zip(tramo.points, puntos):
        p.co = (*q, 1)
    datos.materials.append(mat)
    o = bpy.data.objects.new(nombre, datos)
    bpy.context.scene.collection.objects.link(o)
    return datos


def tramo_visible(datos, f, cabeza, cola):
    datos.bevel_factor_end, datos.bevel_factor_start = min(max(cabeza, 0.0), 1.0), min(max(cola, 0.0), 1.0)
    datos.keyframe_insert("bevel_factor_end", frame=f)
    datos.keyframe_insert("bevel_factor_start", frame=f)


def cruce():
    """El dron cruza la pantalla de izquierda a derecha con estelas de viento en las puntas del ala."""
    sc, c = escena(), T["cruce"]
    dron, _ = importar_dron("upv")
    envergadura = macros()["Envergadura"]
    gris = emision("estela", "gris", CFG["aproximacion"]["lineas"]["fuerza"])
    x0, x1 = c["inicio_x"] - c["estela_largo"], c["fin_x"]
    estelas = [linea("estela", [(x0, fy * envergadura, fz * envergadura), (x1, fy * envergadura, fz * envergadura)], c["estela_m"], gris)
               for fy, fz in c["estelas"]]
    for f in range(sc.frame_start, sc.frame_end + 1):
        t = progreso(sc, f)
        x = c["inicio_x"] + (c["fin_x"] - c["inicio_x"]) * t
        dron.location = (x, 0, 0)
        dron.rotation_euler = (math.radians(c["alabeo_deg"]) * (1 - 2 * t), 0, math.pi)
        dron.keyframe_insert("location", frame=f)
        dron.keyframe_insert("rotation_euler", frame=f)
        for datos in estelas:
            tramo_visible(datos, f, (x - x0) / (x1 - x0), (x - c["estela_largo"] - x0) / (x1 - x0))
    print(f"{time.strftime('%H:%M:%S')} [devlog] transiciones.cruce.fin estelas={len(estelas)} fotogramas={sc.frame_end}", file=sys.stderr)
    mundo("upv")
    camara(c["camara"], (0, 0, 0), orto=c["escala_orto"])


def corrientes():
    """Barrido de líneas de corriente onduladas que entran por la izquierda y salen por la derecha."""
    sc, c = escena(), T["corrientes"]
    rng = random.Random(c["semilla"])
    w = c["escala_orto"]
    h = w * CFG["transiciones"]["resolucion"][1] / CFG["transiciones"]["resolucion"][0]
    gris, rojo = emision("corriente", "gris", CFG["aproximacion"]["lineas"]["fuerza"]), emision("corriente_roja", "rojo", CFG["aproximacion"]["lineas"]["fuerza"])
    retrasos = [c["desfase"] * i for i in range(c["lineas"])]
    rng.shuffle(retrasos)
    duracion = 1 - c["trazo"] - max(retrasos)
    for i in range(c["lineas"]):
        z0, fase = -h / 2 + h * (i + 1) / (c["lineas"] + 1), rng.uniform(0, math.tau)
        xs = [-w / 2 - c["amplitud"] + (w + 2 * c["amplitud"]) * k / (c["puntos"] - 1) for k in range(c["puntos"])]
        puntos = [(x, 0, z0 + c["amplitud"] * math.sin(fase + math.tau * c["ondas"] * (x / w))) for x in xs]
        datos = linea("corriente", puntos, c["grosor"], rojo if i == c["roja"] else gris)
        for f in range(sc.frame_start, sc.frame_end + 1):
            t = progreso(sc, f) - retrasos[i]
            tramo_visible(datos, f, t / duracion, (t - c["trazo"]) / duracion)
    print(f"{time.strftime('%H:%M:%S')} [devlog] transiciones.corrientes.fin lineas={c['lineas']} duracion={duracion}", file=sys.stderr)
    mundo("upv")
    camara(c["camara"], (0, 0, 0), orto=w)


def nube(rng, centro, c, mat, radio=None):
    for _ in range(rng.randint(c["bolas_min"], c["bolas_max"])):
        r = radio or rng.uniform(c["radio_min"], c["radio_max"])
        desvio = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1) / 2)) * c["dispersion"]
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=c["subdivisiones"], radius=r, location=centro + desvio)
        bpy.context.active_object.data.materials.append(mat)
        bpy.context.active_object.visible_shadow = False


def material_nube():
    """Mate por fuera y del mismo tono plano por dentro, para que la pantalla quede blanca al cruzar una nube."""
    m = mate("nube", "nube", CFG["material"]["rugosidad"])
    t = m.node_tree
    bsdf, salida_m = t.nodes["Principled BSDF"], t.nodes["Material Output"]
    geo, mezcla, emi = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = bsdf.inputs["Base Color"].default_value
    t.links.new(geo.outputs["Backfacing"], mezcla.inputs["Fac"])
    t.links.new(bsdf.outputs["BSDF"], mezcla.inputs[1])
    t.links.new(emi.outputs["Emission"], mezcla.inputs[2])
    t.links.new(mezcla.outputs["Shader"], salida_m.inputs["Surface"])
    return m


def nubes():
    """Vuelo a través de nubes de maqueta: la cámara avanza, la pantalla se cubre de blanco y se despeja."""
    sc, c = escena(), T["nubes"]
    rng = random.Random(c["semilla"])
    mat = material_nube()
    colocadas = 0
    while colocadas < c["grupos"]:
        centro = Vector((rng.uniform(-c["campo_x"], c["campo_x"]), rng.uniform(c["radio_max"], c["profundidad"]),
                         rng.uniform(-c["campo_z"], c["campo_z"])))
        if abs(centro.x) < c["corredor"] and abs(centro.z) < c["corredor"]:
            continue
        nube(rng, centro, c, mat)
        colocadas += 1
    nube(rng, Vector((0, c["pared"], 0)), c, mat, radio=c["pared_radio"])
    print(f"{time.strftime('%H:%M:%S')} [devlog] transiciones.nubes.fin objetos={len(bpy.data.objects)}", file=sys.stderr)
    mundo("maqueta")
    cam = camara(c["camara"], c["mirada"])
    for f in range(sc.frame_start, sc.frame_end + 1):
        cam.location.y = c["recorrido"] * progreso(sc, f)
        cam.keyframe_insert("location", frame=f)


ORDENES = {"cruce": cruce, "corrientes": corrientes, "nubes": nubes}
orden = args()[0]
print(f"{time.strftime('%H:%M:%S')} [devlog] transiciones.main.orden orden={orden}", file=sys.stderr)
ORDENES[orden]()
preparar_render(T["resolucion"])
renderizar(salida("transiciones", orden, "frame_####"), animacion=True)
