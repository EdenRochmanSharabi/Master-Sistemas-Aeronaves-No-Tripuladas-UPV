"""blender -b -P dron.py -- verificar | heroe <estilo> | giro <estilo>"""
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import CFG, U, args, camara, emision, importar_dron, macros, mundo, preparar_render, renderizar, salida  # noqa: E402


def escena(estilo):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    raiz, dims = importar_dron(estilo)
    mundo(estilo)
    return raiz, dims


def verificar():
    _, dims = escena("upv")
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
    """Bordes de la proyección en planta de las caras que miran arriba, encadenados en lazos cerrados (x, y)."""
    lazos = []
    for p in partes:
        cuenta = {}
        for cara in p.data.polygons:
            if cara.normal.z > 0:
                for arista in cara.edge_keys:
                    cuenta[arista] = cuenta.get(arista, 0) + 1
        vecinos = {}
        for a, b in (k for k, n in cuenta.items() if n == 1):
            vecinos.setdefault(a, []).append(b)
            vecinos.setdefault(b, []).append(a)
        pendientes = set(vecinos)
        while pendientes:
            inicio = pendientes.pop()
            lazo, previo, v = [inicio], None, inicio
            while True:
                siguientes = [w for w in vecinos[v] if w != previo and w in pendientes]
                if not siguientes:
                    break
                previo, v = v, siguientes[0]
                pendientes.discard(v)
                lazo.append(v)
            lazos.append([(p.matrix_world @ p.data.vertices[i].co).to_2d() for i in lazo])
        print(f"{time.strftime('%H:%M:%S')} [devlog] dron.contornos.parte {p.name} bordes={len(vecinos)} lazos={len(lazos)}", file=sys.stderr)
    return lazos


def luces(raiz):
    """Puntas del ala (babor en -y, estribor en +y del avión) y extremo de la cola, en coordenadas del mundo."""
    ala = next(p for p in raiz.children if p.name == "Ala")
    local = [p.matrix_local @ v.co for p in raiz.children for v in p.data.vertices]
    del_ala = [ala.matrix_local @ v.co for v in ala.data.vertices]
    tol = CFG["silueta"]["tolerancia_punta_m"]
    pos = {}
    for nombre, signo in (("babor", -1), ("estribor", 1)):
        extremo = max(signo * v.y for v in del_ala)
        punta = [v for v in del_ala if signo * v.y >= extremo - tol]
        pos[nombre] = sum(punta, Vector()) / len(punta)
    pos["cola"] = max(local, key=lambda v: v.x)
    return {n: raiz.matrix_world @ v for n, v in pos.items()}


def svg(lazos, luz, ancho_m, alto_m):
    s, mm = CFG["silueta"], U["mm_por_m"]

    def xy(v):
        return round((v.x + ancho_m / 2) * mm, U["decimales"]), round((alto_m / 2 - v.y) * mm, U["decimales"])

    trazos = "".join('<path d="M' + " L".join("{},{}".format(*xy(v)) for v in lazo) + ' Z"/>' for lazo in lazos if len(lazo) > 2)
    circulos = "".join('<circle id="luz_{}" cx="{}" cy="{}" r="{}" fill="{}"/>'.format(n, *xy(p), s["luz_radio_m"] * mm, CFG["paleta"][s["luces"][n]])
                       for n, p in luz.items())
    return (f'<svg xmlns="{s["xmlns"]}" viewBox="0 0 {round(ancho_m * mm)} {round(alto_m * mm)}">'
            f'<title>BRISA en planta, cotas en mm</title><g id="silueta" fill="currentColor">{trazos}</g>'
            f'<g id="luces">{circulos}</g></svg>')


def silueta():
    raiz, dims = escena("upv")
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
        bpy.context.active_object.data.materials.append(emision(nombre, s["luces"][nombre], s["fuerza"]))
    renderizar(salida("planta_BRISA_luces.png"))
    print(f"{time.strftime('%H:%M:%S')} [devlog] dron.silueta.fin luces={len(luz)} alto_px={sc.render.resolution_y}", file=sys.stderr)


ORDENES = {"verificar": verificar, "heroe": heroe, "giro": giro, "silueta": silueta}
orden, *resto = args()
print(f"{time.strftime('%H:%M:%S')} [devlog] dron.main.orden orden={orden} resto={resto}", file=sys.stderr)
ORDENES[orden](*resto)
