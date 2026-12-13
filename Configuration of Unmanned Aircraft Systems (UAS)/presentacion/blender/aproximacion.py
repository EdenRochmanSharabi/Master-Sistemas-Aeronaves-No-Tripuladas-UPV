"""blender -b -P aproximacion.py -- animacion | fija | planta

Aeropuerto esquemático, senda de aproximación, volumen de medida y trayectoria de la misión.
Ejes: x desde el umbral de la pista hacia fuera por la prolongación del eje, z hacia arriba.
"""
import bisect
import math
import os
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import CFG, U, args, camara, cifra, emision, importar_dron, macros, mate, mundo, preparar_render, renderizar, salida  # noqa: E402

A = CFG["aproximacion"]
M = macros()
EV, EL = A["exageracion_vertical"], A["exageracion_lateral"]
RV = M["RadioViraje"] * EL
X_CERCA = A["distancia_umbral_m"] + RV
X_LEJOS = X_CERCA + M["LongitudTramo"] * U["m_por_km"]
ANCHO = RV * 2 * A["ancho_volumen_factor"]
LARGO = X_LEJOS - X_CERCA + ANCHO
X_CENTRO = (X_CERCA + X_LEJOS) / 2


def bloque(nombre, mat, tam, pos):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = bpy.context.active_object
    o.name, o.scale = nombre, tam
    o.data.materials.append(mat)
    return o


def marcas_pista(p, mk, blanco):
    x = -mk["toma_distancia_m"] - mk["eje_largo_m"]
    while x > -p["largo_m"] + mk["toma_distancia_m"]:
        bloque("eje", blanco, (mk["eje_largo_m"], mk["eje_ancho_m"], mk["alto_m"]), (x, 0, mk["alto_m"] / 2))
        x -= mk["eje_largo_m"] + mk["eje_hueco_m"]
    paso = mk["piano_ancho_m"] + mk["piano_hueco_m"]
    for extremo, signo in ((0, -1), (-p["largo_m"], 1)):
        for i in range(mk["piano_n"]):
            for lado in (-1, 1):
                y = lado * (p["ancho_m"] / 2 - paso * (i + 1))
                bloque("piano", blanco, (mk["piano_largo_m"], mk["piano_ancho_m"], mk["alto_m"]),
                       (extremo + signo * mk["piano_largo_m"] / 2, y, mk["alto_m"] / 2))
        for lado in (-1, 1):
            bloque("toma", blanco, (mk["toma_largo_m"], mk["toma_ancho_m"], mk["alto_m"]),
                   (extremo + signo * mk["toma_distancia_m"], lado * p["ancho_m"] * mk["toma_fraccion_ancho"], mk["alto_m"] / 2))


def aeropuerto():
    p, s, rug = A["pista"], A["suelo"], CFG["material"]["rugosidad"]
    bpy.ops.mesh.primitive_cylinder_add(radius=s["radio_m"], depth=s["grosor_m"], vertices=s["vertices"],
                                        location=(s["centro_x_m"], 0, -s["grosor_m"] / 2))
    bpy.context.active_object.name = "suelo"
    bpy.context.active_object.data.materials.append(mate("suelo", "suelo", rug))
    asfalto = mate("asfalto", "grisosc", rug)
    bloque("pista", asfalto, (p["largo_m"], p["ancho_m"], p["alto_m"]), (-p["largo_m"] / 2, 0, p["alto_m"] / 2))
    marcas_pista(p, A["marcas"], emision("marca", "blanco", A["lineas"]["fuerza"]))
    c, pl = A["calle_rodaje"], A["plataforma"]
    bloque("calle", asfalto, (p["largo_m"], c["ancho_m"], p["alto_m"]), (-p["largo_m"] / 2, c["separacion_m"], p["alto_m"] / 2))
    for xc in (-p["largo_m"] + c["ancho_m"] / 2, pl["x_m"], -c["ancho_m"] / 2):
        bloque("enlace", asfalto, (c["ancho_m"], c["separacion_m"], p["alto_m"]), (xc, c["separacion_m"] / 2, p["alto_m"] / 2))
    bloque("plataforma", mate("plataforma", "plataforma", rug), (pl["largo_m"], pl["ancho_m"], pl["alto_m"]),
           (pl["x_m"], c["separacion_m"] + pl["ancho_m"] / 2, pl["alto_m"] / 2))
    edificio = mate("edificio", "edificio", rug)
    for e in A["edificios"]:
        bloque("edificio", edificio, (e["largo_m"], e["ancho_m"], e["alto_m"]), (e["x_m"], e["y_m"], e["alto_m"] / 2))
    b = A["base_dron"]
    bloque("base", mate("base", "rojo", rug), (b["lado_m"], b["lado_m"], b["alto_m"]), (b["x_m"], b["y_m"], b["alto_m"] / 2))
    print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.aeropuerto.fin objetos={len(bpy.data.objects)}", file=sys.stderr)


def volumen():
    li = A["lineas"]
    alto = M["Techo"] * EV
    bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO, 0, alto / 2 + li["volumen_m"] / 2))
    cubo = bpy.context.active_object
    cubo.name, cubo.scale = "volumen", (LARGO, ANCHO, alto)
    bpy.ops.object.transform_apply(scale=True)
    hilo = cubo.modifiers.new("hilo", "WIREFRAME")
    hilo.thickness, hilo.use_replace = li["volumen_m"], True
    cubo.data.materials.append(emision("volumen_hilo", "rojo", li["fuerza"]))
    cubo.visible_shadow = False


def curva(nombre, puntos, grosor, mat):
    datos = bpy.data.curves.new(nombre, "CURVE")
    datos.dimensions, datos.bevel_depth = "3D", grosor / 2
    datos.bevel_resolution = A["lineas"]["resolucion_curva"]
    tramo = datos.splines.new("POLY")
    tramo.points.add(len(puntos) - 1)
    for p, q in zip(tramo.points, puntos):
        p.co = (*q, 1)
    datos.materials.append(mat)
    o = bpy.data.objects.new(nombre, datos)
    o.visible_shadow = False
    bpy.context.scene.collection.objects.link(o)
    return o


def rotulo(texto, pos, mat, alinear=("RIGHT", "CENTER")):
    datos = bpy.data.curves.new("rotulo", "FONT")
    datos.body, datos.size, datos.extrude = texto, A["rotulos"]["tamano_m"], A["rotulos"]["extrusion_m"]
    datos.align_x, datos.align_y = alinear
    datos.materials.append(mat)
    o = bpy.data.objects.new("rotulo", datos)
    o.location, o.visible_shadow = pos, False
    bpy.context.scene.collection.objects.link(o)
    return o


def niveles():
    li, r = A["lineas"], A["rotulos"]
    gris, texto = emision("nivel", "gris", li["fuerza"]), emision("texto", "grisosc", li["fuerza"])
    x0, x1, y = X_CENTRO - LARGO / 2, X_CENTRO + LARGO / 2, ANCHO / 2
    rotulos = []
    for nombre in ("NivelBajo", "NivelMedio", "NivelAlto", "Techo"):
        z = M[nombre] * EV
        if nombre != "Techo":
            curva(nombre, [(x0, -y, z), (x1, -y, z), (x1, y, z), (x0, y, z), (x0, -y, z)], li["nivel_m"], gris)
        rotulos.append(rotulo(f"{cifra(M[nombre])} m", (x0 - r["separacion_m"], -y, z), texto))
    rotulos.append(rotulo(f"tramos de {cifra(M['LongitudTramo'])} km", (X_CENTRO, -y, M["Techo"] * EV + r["separacion_m"]),
                          texto, ("CENTER", "BOTTOM")))
    print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.niveles.fin rotulos={len(rotulos)}", file=sys.stderr)
    return rotulos


def recta(p0, p1, z):
    d = (p1 - p0).length
    n = max(1, math.ceil(d / A["muestreo_m"]))
    return [(p0.lerp(p1, i / n), z(d * i / n, d)) for i in range(1, n + 1)]


def arco(c, a0, a1, z):
    d = RV * abs(a1 - a0)
    n = max(1, math.ceil(d / A["muestreo_m"]))
    angulos = [a0 + (a1 - a0) * i / n for i in range(1, n + 1)]
    return [(c + RV * Vector((math.cos(a), math.sin(a))), z(d * i / n, d)) for i, a in enumerate(angulos, 1)]


def lineal(z0, z1):
    return lambda s, d: z0 + (z1 - z0) * s / d


def trayectoria():
    """Despegue, ascenso en perfil, ida y vuelta por nivel con virajes de 180 grados, aproximación y aterrizaje."""
    g, techo = M["VelocidadVertical"] / M["VelocidadCrucero"], M["Techo"]
    inicio = Vector((A["despegue"]["x_m"], A["despegue"]["y_m"]))
    despega = inicio + Vector((A["rodadura_m"], 0))
    cerca_ida, lejos_ida = Vector((X_CERCA, -RV)), Vector((X_LEJOS, -RV))
    cerca_vuelta, lejos_vuelta = Vector((X_CERCA, RV)), Vector((X_LEJOS, RV))
    lejos, cerca, giro = Vector((X_LEJOS, 0)), Vector((X_CERCA, 0)), math.pi / 2
    subida = (cerca_ida - despega).length
    puntos = [(inicio, 0.0)] + recta(inicio, despega, lineal(0, 0))
    puntos += recta(despega, cerca_ida, lambda s, _: min(techo, s * g))
    puntos += recta(cerca_ida, lejos_ida, lambda s, _: min(techo, (subida + s) * g))
    z = puntos[-1][1]
    for nombre in ("NivelAlto", "NivelMedio", "NivelBajo"):
        for _ in range(int(M["IdasVueltasNivel"])):
            puntos += arco(lejos, -giro, giro, lineal(z, M[nombre]))
            z = M[nombre]
            puntos += recta(lejos_vuelta, cerca_vuelta, lineal(z, z))
            puntos += arco(cerca, giro, math.pi + giro, lineal(z, z))
            puntos += recta(cerca_ida, lejos_ida, lineal(z, z))
            print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.trayectoria.nivel {nombre}={z} puntos={len(puntos)}", file=sys.stderr)
    puntos += arco(lejos, -giro, giro, lineal(z, z))
    senda, umbral = math.tan(math.radians(A["senda_deg"])), Vector((0, 0))
    puntos += recta(lejos_vuelta, umbral, lambda s, d: min(z, (d - s) * senda))
    puntos += recta(umbral, inicio, lineal(0, 0))
    return [Vector((p.x, p.y, h * EV)) for p, h in puntos]


class Recorrido:
    """Posición y actitud del dron en función de la distancia horizontal recorrida."""

    def __init__(self, puntos):
        self.p = puntos
        self.s = [0.0]
        for a, b in zip(puntos, puntos[1:]):
            self.s.append(self.s[-1] + (b - a).to_2d().length)
        self.total = self.s[-1]

    def en(self, s):
        s = min(max(s, 0.0), self.total)
        i = min(max(bisect.bisect_right(self.s, s), 1), len(self.s) - 1)
        tramo = self.s[i] - self.s[i - 1]
        return self.p[i - 1].lerp(self.p[i], (s - self.s[i - 1]) / tramo if tramo else 0.0)

    def rumbo(self, s):
        d = self.en(s + A["muestreo_m"]) - self.en(s - A["muestreo_m"])
        return math.atan2(d.y, d.x), math.atan2(d.z, d.to_2d().length)

    def alabeo(self, s):
        v, n, paso = A["suavizado_m"], A["suavizado_muestras"], A["muestreo_m"]
        curvas = []
        for k in range(n):
            m = s - v + 2 * v * k / (n - 1)
            giro = math.remainder(self.rumbo(m + paso)[0] - self.rumbo(m - paso)[0], math.tau) / (2 * paso) * RV
            curvas.append(min(max(giro, -1.0), 1.0))
        return math.radians(M["AnguloAlabeo"]) * sum(curvas) / n

    def colocar(self, obj, s):
        rumbo, cabeceo = self.rumbo(s)
        obj.location = self.en(s)
        obj.rotation_euler = (self.alabeo(s), cabeceo, rumbo + math.pi)

    def longitud3d(self, s):
        tramo = self.p[:max(bisect.bisect_right(self.s, s), 1)] + [self.en(s)]
        return sum((b - a).length for a, b in zip(tramo, tramo[1:]))


def escena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    t0 = time.perf_counter()
    aeropuerto()
    volumen()
    rotulos = niveles()
    li = A["lineas"]
    x_fin = X_LEJOS + ANCHO
    curva("senda", [(0, 0, 0), (x_fin, 0, x_fin * math.tan(math.radians(A["senda_deg"])) * EV)], li["senda_m"],
          emision("senda", "gris", li["fuerza"]))
    puntos = trayectoria()
    estela = curva("estela", puntos, li["estela_m"], emision("estela", "grisosc", li["fuerza"]))
    dron, _ = importar_dron("upv")
    dron.scale = (A["escala_dron"],) * 3
    for parte in dron.children:
        parte.visible_shadow = False
    mundo(A["estilo_luz"])
    rec = Recorrido(puntos)
    print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.escena.fin puntos={len(puntos)} recorrido_m={round(rec.total)} "
          f"ms={round((time.perf_counter() - t0) * U['ms_por_s'])}", file=sys.stderr)
    return rec, dron, estela, rotulos


def animar(rec, dron, estela):
    """Vuelo completo y cierre en tierra: la estela se borra y el dron vuelve al rumbo inicial para un bucle limpio."""
    sc, fps = bpy.context.scene, CFG["render"]["fps"]
    n, cierre = round(A["segundos"] * fps), round(A["cierre_s"] * fps)
    vuelo = n - cierre
    sc.frame_start, sc.frame_end = 1, n
    real_s = rec.total / M["VelocidadCrucero"]
    vuelo_s = vuelo / fps
    print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.animar.compresion real_s={round(real_s)} "
          f"vuelo_s={vuelo_s} factor={round(real_s / vuelo_s)}", file=sys.stderr)
    largo3d = rec.longitud3d(rec.total)
    for f in range(1, vuelo + 1):
        s = rec.total * (f - 1) / (vuelo - 1)
        rec.colocar(dron, s)
        dron.keyframe_insert("location", frame=f)
        dron.keyframe_insert("rotation_euler", frame=f)
        estela.data.bevel_factor_end = rec.longitud3d(s) / largo3d
        estela.data.keyframe_insert("bevel_factor_end", frame=f)
        estela.data.keyframe_insert("bevel_factor_start", frame=f)
    rumbo_final, rumbo_inicial = dron.rotation_euler.z, rec.rumbo(0)[0] + math.pi
    for k in range(1, cierre + 1):
        t = k / cierre
        dron.rotation_euler = (0, 0, rumbo_final + (rumbo_inicial + math.tau - rumbo_final) * t)
        dron.keyframe_insert("rotation_euler", frame=vuelo + k)
        estela.data.bevel_factor_start = t
        estela.data.keyframe_insert("bevel_factor_start", frame=vuelo + k)
    print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.animar.cierre fotogramas={cierre} "
          f"rumbo_final={round(rumbo_final, U['decimales'])} rumbo_inicial={round(rumbo_inicial, U['decimales'])}", file=sys.stderr)


def encuadre(rotulos):
    cam = camara(A["camara"], A["camara"]["objetivo"])
    for r in rotulos:
        r.rotation_euler = cam.rotation_euler
    preparar_render(A["resolucion"])


def animacion():
    rec, dron, estela, rotulos = escena()
    animar(rec, dron, estela)
    encuadre(rotulos)
    renderizar(salida("aproximacion", "frame_####"), animacion=True)


def fija():
    rec, dron, _, rotulos = escena()
    rec.colocar(dron, rec.total * A["fija_fraccion"])
    encuadre(rotulos)
    renderizar(salida("aproximacion_fija.png"))


def planta():
    rec, dron, _, rotulos = escena()
    rec.colocar(dron, rec.total * A["fija_fraccion"])
    p = A["planta"]
    for r in rotulos:
        r.hide_render = True
    camara(p["camara"], (*p["objetivo"], 0), orto=p["escala_orto"])
    preparar_render(A["resolucion"])
    renderizar(salida("aproximacion_planta.png"))


ORDENES = {"animacion": animacion, "fija": fija, "planta": planta}
orden = args()[0]
print(f"{time.strftime('%H:%M:%S')} [devlog] aproximacion.main.orden orden={orden}", file=sys.stderr)
ORDENES[orden]()
