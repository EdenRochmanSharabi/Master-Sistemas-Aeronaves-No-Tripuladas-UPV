"""blender -b -P dron.py -- verificar | heroe <estilo> | giro <estilo> | silueta | papel <tres_cuartos|corte> | webp <png...>"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (CFG, U, args, caja, camara, color, cuerpos, dimensiones, emision, importar_dron, limites, macros, mundo,  # noqa: E402
                   pintura, preparar_render, renderizar, ruta, salida)


def escena(estilo, brillo=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    raiz, dims = importar_dron(estilo, brillo)
    mundo(estilo)
    return raiz, dims


def verificar():
    """Caja del avión sin las luces (salen 10 mm de las puntas) frente a las macros de envergadura y longitud."""
    raiz, _ = escena("upv", brillo=False)
    dr = CFG["dron"]
    sin_luces = [p for p in raiz.children if dr["partes"][p.name.split(".")[0]] not in dr["luces"]["tonos"]]
    lo, hi = limites([p.matrix_world @ v.co for p in sin_luces for v in p.data.vertices])
    dims = hi - lo
    m, v = macros(), CFG["verificacion"]
    filas = []
    for macro, eje in v["cotas"].items():
        modelo = getattr(dims, eje)
        error = abs(modelo - m[macro]) / m[macro]
        filas.append({"cota": macro, "eje": eje, "modelo_m": round(modelo, U["decimales"]), "macro_m": m[macro],
                      "error_relativo_pct": round(error * U["porcentaje"], U["decimales"]), "dentro": error <= v["tolerancia_relativa"]})
        print(f"{time.strftime('%H:%M:%S')} [devlog] dron.verificar.cota {macro}={modelo} macro={m[macro]} error={error}", file=sys.stderr)
    print(json.dumps(filas, ensure_ascii=False))
    if not all(f["dentro"] for f in filas):
        print(f"{time.strftime('%H:%M:%S')} [devlog] dron.verificar.fuera_de_tolerancia", file=sys.stderr)
        sys.exit("La caja del modelo no coincide con las macros")


def heroe(estilo):
    _, dims = escena(estilo)
    h = CFG["heroe"]
    camara(h["camara"], (0, 0, h["camara"]["objetivo_z"]), radio=dims.length / 2)
    preparar_render(h["resolucion"])
    sufijo = "" if estilo == "upv" else f"_{estilo}"
    renderizar(salida(f"dron_heroe{sufijo}.png"))


def giro(estilo):
    raiz, dims = escena(estilo)
    g = CFG["giro"]
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, g["fotogramas"]
    for fotograma, grados in ((sc.frame_start, 0), (sc.frame_end + 1, g["vuelta_deg"])):
        raiz.rotation_euler.z = math.radians(grados)
        raiz.keyframe_insert("rotation_euler", index=2, frame=fotograma)
    camara(g["camara"], (0, 0, g["camara"]["objetivo_z"]), radio=dims.length / 2)
    preparar_render(g["resolucion"])
    print(f"{time.strftime('%H:%M:%S')} [devlog] dron.giro.inicio fotogramas={g['fotogramas']}", file=sys.stderr)
    renderizar(salida("giro", "frame_####"), animacion=True)


def contornos(partes):
    """Por pieza, lazos cerrados (x, y) del borde en planta de sus caras que miran arriba.

    Aristas dirigidas según el giro de cada cara: el borde es la arista cuya inversa no está, y como en cada vértice entran
    tantas como salen, seguirlas cierra siempre el lazo (exteriores en un sentido, huecos en el otro: relleno nonzero)."""
    piezas = []
    for p in partes:
        dirigidas = set()
        for cara in p.data.polygons:
            if cara.normal.z > 0:
                v = list(cara.vertices)
                dirigidas.update(zip(v, v[1:] + v[:1]))
        salida = {}
        for a, b in dirigidas:
            if (b, a) not in dirigidas:
                salida.setdefault(a, []).append(b)
        lazos = []
        while salida:
            inicio = next(iter(salida))
            lazo, v = [inicio], inicio
            while True:
                w = salida[v].pop()
                if not salida[v]:
                    del salida[v]
                if w == inicio or w not in salida:
                    break
                lazo.append(w)
                v = w
            lazos.append([(p.matrix_world @ p.data.vertices[i].co).to_2d() for i in lazo])
        piezas.append(lazos)
        print(f"{time.strftime('%H:%M:%S')} [devlog] dron.contornos.parte {p.name} lazos={len(lazos)}", file=sys.stderr)
    return piezas


def luces(raiz):
    """Centro de cada luz de navegación del modelo de Fusion (babor roja, estribor verde, cola blanca), en el mundo."""
    partes = {p.name: p for p in raiz.children}
    return {n: sum(caja(partes[v["parte"]]), Vector()) / 2 for n, v in CFG["silueta"]["luces"].items()}


def svg(piezas, luz, ancho_m, alto_m):
    s, mm = CFG["silueta"], U["mm_por_m"]

    def xy(v):
        return round((v.x + ancho_m / 2) * mm, U["decimales"]), round((alto_m / 2 - v.y) * mm, U["decimales"])

    def camino(lazos):
        return "".join("M" + " L".join("{},{}".format(*xy(v)) for v in lazo) + " Z" for lazo in lazos if len(lazo) > 2)

    trazos = "".join(f'<path d="{camino(lazos)}"/>' for lazos in piezas if lazos)
    circulos = "".join('<circle id="luz_{}" cx="{}" cy="{}" r="{}" fill="{}"/>'.format(n, *xy(p), s["luz_radio_m"] * mm, CFG["paleta"][s["luces"][n]["tono"]])
                       for n, p in luz.items())
    return (f'<svg xmlns="{s["xmlns"]}" viewBox="0 0 {round(ancho_m * mm)} {round(alto_m * mm)}">'
            f'<title>BRISA en planta, cotas en mm</title><g id="silueta" fill="currentColor">{trazos}</g>'
            f'<g id="luces">{circulos}</g></svg>')


def silueta():
    raiz, dims = escena("upv", brillo=False)
    s = CFG["silueta"]
    raiz.rotation_euler.z = -math.pi / 2
    bpy.context.view_layer.update()
    plano = emision("plano", s["color"], s["fuerza"])
    for p in raiz.children:
        p.data.materials.clear()
        p.data.materials.append(plano)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0
    bpy.data.objects.remove(bpy.data.objects["sol"])
    ancho_m, alto_m = dims.y * s["margen"], dims.x * s["margen"]
    cam = camara(s["camara"], (0, 0, 0), orto=ancho_m)
    cam.rotation_euler = (0, 0, 0)
    preparar_render(s["resolucion"])
    sc = bpy.context.scene
    sc.render.resolution_y = round(s["resolucion"][0] * alto_m / ancho_m)
    renderizar(salida("planta_BRISA.png"))
    luz = luces(raiz)
    open(salida("planta_BRISA.svg"), "w", encoding="utf-8").write(svg(contornos(raiz.children), luz, ancho_m, alto_m))
    for p in raiz.children:
        p.hide_render = True
    for nombre, pos in luz.items():
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s["luz_radio_m"], location=pos)
        bpy.context.active_object.data.materials.append(emision(nombre, s["luces"][nombre]["tono"], s["fuerza"]))
    renderizar(salida("planta_BRISA_luces.png"))
    print(f"{time.strftime('%H:%M:%S')} [devlog] dron.silueta.fin luces={len(luz)} alto_px={sc.render.resolution_y}", file=sys.stderr)


def cortar(raiz):
    """Quita la mitad de babor (y < 0) de cada cuerpo salvo las piezas finas del plano de simetría; las pieles abiertas se ven grises por dentro."""
    vacias, enteras = [], CFG["papel"]["corte"]["enteras"]
    for p in [p for p in raiz.children if p.name.split(".")[0] not in enteras]:
        bm = bmesh.new()
        bm.from_mesh(p.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -p.location.y, 0),
                               plane_no=(0, 1, 0), clear_inner=True)
        bm.to_mesh(p.data)
        bm.free()
        if not p.data.polygons:
            vacias.append(p.name)
            bpy.data.objects.remove(p)
    gris = CFG["dron"]["interior"]["piel"]
    for m in {m for p in raiz.children for m in p.data.materials}:
        t = m.node_tree
        if "Principled BSDF" not in t.nodes:
            continue
        geo, mezcla, dentro = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeBsdfDiffuse")
        dentro.inputs["Color"].default_value = color(gris)
        t.links.new(geo.outputs["Backfacing"], mezcla.inputs["Fac"])
        t.links.new(t.nodes["Principled BSDF"].outputs["BSDF"], mezcla.inputs[1])
        t.links.new(dentro.outputs["BSDF"], mezcla.inputs[2])
        t.links.new(mezcla.outputs["Shader"], t.nodes["Material Output"].inputs["Surface"])
    print(f"{time.strftime('%H:%M:%S')} [devlog] dron.cortar.fin quedan={len(raiz.children)} vacias={len(vacias)}", file=sys.stderr)


def interior(raiz):
    """Equipos interiores: centro de Fusion (propiedades.json), medidas del CSV y un color por equipo."""
    d, cg, it = dimensiones(), cuerpos("Interior"), CFG["dron"]["interior"]
    medidas = {"Bateria": (d["longitud_bodega_bateria"], d["lado_bodega"], d["lado_bodega"]),
               "Carga_util_perfilador": (d["longitud_bodega_carga"], d["lado_bodega"], d["alto_bodega_carga"]),
               "Avionica": (d["longitud_compuerta_avionica"], d["lado_bodega"], d["alto_avionica"]),
               "Controlador": tuple(it["controlador_m"]),
               "Paracaidas": (d["longitud_contenedor"], d["diametro_contenedor"]),
               "Motor": (d["longitud_motor"], d["diametro_motor"])}
    centro = Vector(raiz["centro"])
    for nombre, m in medidas.items():
        pos = cg[nombre] - centro
        if len(m) == 3:
            bpy.ops.mesh.primitive_cube_add(size=1, location=pos, scale=m)
        else:
            bpy.ops.mesh.primitive_cylinder_add(radius=m[1] / 2, depth=m[0], vertices=64, location=pos, rotation=(0, math.pi / 2, 0))
        o = bpy.context.active_object
        o.name = nombre
        o.data.materials.append(pintura(f"equipo_{nombre}", {"tono": it["tonos"][nombre], "rugosidad": 0.5}))
        o.parent = raiz
        print(f"{time.strftime('%H:%M:%S')} [devlog] dron.interior.equipo {nombre} medidas={m}", file=sys.stderr)


def papel(vista):
    """Render del paper en Cycles: fondo transparente con sombra suave sobre un captador de sombras."""
    p = CFG["papel"]
    raiz, dims = escena("upv", brillo=vista != "corte")
    bpy.data.objects["sol"].data.angle = math.radians(p["sol_angulo_deg"])
    bpy.ops.mesh.primitive_plane_add(size=p["suelo_m"], location=(0, 0, -dims.z / 2))
    bpy.context.active_object.is_shadow_catcher = True
    c = p[vista]["camara"]
    if vista == "corte":
        cortar(raiz)
        interior(raiz)
        camara(c, Vector(c["objetivo_csv"]) - Vector(raiz["centro"]), radio=c["radio_m"])
    else:
        camara(c, (0, 0, c["objetivo_z"]), radio=dims.length / 2)
    preparar_render(p["resolucion"], muestras_cycles=p["muestras"])
    renderizar(os.path.join(ruta("vistas"), f"blender_{vista}.png"))


def webp(*pngs):
    """Copia WebP (con alfa) de cada PNG, para la versión ligera."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = CFG["render"]["vista"]
    ajustes = sc.render.image_settings
    ajustes.file_format, ajustes.color_mode, ajustes.quality = "WEBP", "RGBA", CFG["video"]["calidad_webp"]
    for png in pngs:
        img = bpy.data.images.load(png)
        img.save_render(os.path.splitext(png)[0] + ".webp", scene=sc)
        print(f"{time.strftime('%H:%M:%S')} [devlog] dron.webp.copia {os.path.basename(png)}", file=sys.stderr)


ORDENES = {"verificar": verificar, "heroe": heroe, "giro": giro, "silueta": silueta, "papel": papel, "webp": webp}
orden, *resto = args()
print(f"{time.strftime('%H:%M:%S')} [devlog] dron.main.orden orden={orden} resto={len(resto)}", file=sys.stderr)
ORDENES[orden](*resto)
