"""python3 producir.py <salida> [...]  |  python3 producir.py todo

Lanza Blender (con nice) para cada salida, monta los vídeos con ffmpeg y copia el fotograma fijo de cada animación.
Escribe una línea JSON por salida con el comando, la duración y los archivos.
"""
import json
import os
import shutil
import subprocess
import sys
import time

DIR = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(DIR, "estilos.json"), encoding="utf-8"))
R, V = CFG["rutas"], CFG["video"]
SALIDA = os.path.normpath(os.path.join(DIR, R["salida"]))

TAREAS = {
    "verificar": (("dron.py", "verificar"),),
    "heroe": (("dron.py", "heroe", "upv"), ("dron.py", "heroe", "maqueta"), ("dron.py", "heroe", "cristal")),
    "silueta": (("dron.py", "silueta"),),
    "giro": (("dron.py", "giro", "upv"),),
    "aproximacion": (("aproximacion.py", "fija"), ("aproximacion.py", "planta"), ("aproximacion.py", "animacion")),
    "cruce": (("transiciones.py", "cruce"),),
    "corrientes": (("transiciones.py", "corrientes"),),
    "nubes": (("transiciones.py", "nubes"),),
    "papel": (("dron.py", "papel", "tres_cuartos"), ("dron.py", "papel", "corte")),
}
VIDEOS = {"giro": ("giro", "giro"), "aproximacion": ("aproximacion", "aproximacion"),
          "cruce": ("transiciones/cruce", "transicion_cruce"), "corrientes": ("transiciones/corrientes", "transicion_corrientes"),
          "nubes": ("transiciones/nubes", "transicion_nubes")}


def ejecutar(orden):
    t0 = time.perf_counter()
    r = subprocess.run(orden, cwd=DIR, capture_output=True, text=True)
    print(f"{time.strftime('%H:%M:%S')} [devlog] producir.ejecutar.fin guion={orden[orden.index('-P') + 1:]} "
          f"codigo={r.returncode} ms={round((time.perf_counter() - t0) * CFG['unidades']['ms_por_s'])}", file=sys.stderr)
    if r.returncode:
        sys.stderr.write(r.stdout[-CFG["producir"]["cola_error"]:] + r.stderr[-CFG["producir"]["cola_error"]:])
        sys.exit(f"Falló: {' '.join(orden)}")
    return time.perf_counter() - t0


def videos(carpeta, nombre, ancho, alto):
    """MP4 sobre el fondo de las diapositivas y WebM con alfa, los dos reducidos a video.ancho px para la versión ligera."""
    entrada = os.path.join(SALIDA, carpeta, "frame_%04d.png")
    fps, fondo = str(CFG["render"]["fps"]), CFG["paleta"][V["fondo"]].replace("#", "0x")
    escala = f"scale={V['ancho']}:-2:flags=lanczos"
    mp4 = [R["ffmpeg"], "-y", "-loglevel", "error", "-framerate", fps, "-i", entrada, "-filter_complex",
           f"color=c={fondo}:s={ancho}x{alto}:r={fps}[f];[f][0:v]overlay=shortest=1,{escala},format={V['pix_fmt']}",
           "-c:v", V["codec"], "-crf", str(V["crf"]), "-movflags", "+faststart", "-an", os.path.join(SALIDA, f"{nombre}.mp4")]
    webm = [R["ffmpeg"], "-y", "-loglevel", "error", "-framerate", fps, "-i", entrada, "-vf", escala, "-c:v", V["codec_webm"],
            "-pix_fmt", V["pix_fmt_alfa"], "-b:v", "0", "-crf", str(V["crf_webm"]), "-an", os.path.join(SALIDA, f"{nombre}.webm")]
    for orden in (mp4, webm):
        t0 = time.perf_counter()
        subprocess.run(orden, check=True)
        print(f"{time.strftime('%H:%M:%S')} [devlog] producir.videos.fin {os.path.basename(orden[-1])} "
              f"ms={round((time.perf_counter() - t0) * CFG['unidades']['ms_por_s'])}", file=sys.stderr)


def fija(carpeta, nombre, fotograma):
    destino = os.path.join(SALIDA, f"{nombre}_fija.png")
    shutil.copyfile(os.path.join(SALIDA, carpeta, f"frame_{fotograma:04d}.png"), destino)
    return destino


def producir(tarea):
    blender = ["nice", "-n", str(R["nice"]), R["blender"], "-b", "-P"]
    segundos = sum(ejecutar(blender + [guion, "--", *resto]) for guion, *resto in TAREAS[tarea])
    if tarea in VIDEOS:
        carpeta, nombre = VIDEOS[tarea]
        bloque = CFG["aproximacion"] if tarea == "aproximacion" else CFG["giro"] if tarea == "giro" else CFG["transiciones"]
        videos(carpeta, nombre, *bloque["resolucion"])
        if tarea != "aproximacion":
            fija(carpeta, nombre, CFG["producir"]["fotograma_fijo"][tarea])
    print(json.dumps({"salida": tarea, "segundos": round(segundos, CFG["unidades"]["decimales"]),
                      "ordenes": [" ".join(blender + [g, "--", *r]) for g, *r in TAREAS[tarea]]}, ensure_ascii=False))


def webp():
    """Copia WebP de cada fija PNG de la salida (versión ligera) y peso de los recursos finales."""
    pngs = sorted(os.path.join(SALIDA, f) for f in os.listdir(SALIDA) if f.endswith(".png"))
    print(f"{time.strftime('%H:%M:%S')} [devlog] producir.webp.pngs n={len(pngs)}", file=sys.stderr)
    ejecutar(["nice", "-n", str(R["nice"]), R["blender"], "-b", "-P", "dron.py", "--", "webp", *pngs])
    ligeros = sorted(f for f in os.listdir(SALIDA) if os.path.splitext(f)[1] in V["extensiones_ligeras"])
    pesos = {f: os.path.getsize(os.path.join(SALIDA, f)) for f in ligeros}
    print(json.dumps({"salida": "webp", "ligeros_bytes": pesos, "total_bytes": sum(pesos.values())}, ensure_ascii=False))


pedidas = sys.argv[1:] or ["verificar"]
for t in (list(TAREAS) + ["webp"] if pedidas == ["todo"] else pedidas):
    print(f"{time.strftime('%H:%M:%S')} [devlog] producir.main.tarea {t}", file=sys.stderr)
    webp() if t == "webp" else producir(t)
