"""Regenerates the 3D pieces: physics, Blender renders and the looping MP4 videos.

From the project root:
  .venv/bin/python presentacion/3d/generar.py portada|planta|deriva|patron|fresnel [fotos|video]
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CONFIG = HERE / "datos_3d.json"
STILL_ARGS = {"portada": ["still"], "planta": ["planta"], "deriva": ["still"], "patron": ["still"],
              "fresnel": ["envolvente", "central", "envolvente detalle"], "tour": ["still"], "giro": ["still"],
              "bateria": ["still"]}
STILL_ARGS["guiado"] = ["l1", "tecs"]
SCRIPT = {"portada": "portada.py", "planta": "portada.py", "deriva": "deriva.py", "patron": "patron.py",
          "fresnel": "fresnel.py", "tour": "tour.py", "giro": "giro.py", "bateria": "bateria.py"}
SCRIPT["guiado"] = "guiado.py"
SCRIPT["avion_glb"] = "avion_glb.py"
STILL_ARGS["avion_glb"] = [""]
GUIADO3D = "guiado3d"
FRESNEL3D = "fresnel3d"
COMPOSE = {"guiado": "componer_guiado.py"}
VIDEO_PIECES = ("portada", "deriva", "patron", "giro", "bateria", "fresnel")
CROSSFADE = {"portada"}
PINGPONG = {"bateria"}
WEB_PIECE = "deriva3d"
B2ANIM = "b2anim"
BYTES_PER_MB = 1e6
LOG_TAIL = 60


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] generar.{point} {pairs}", file=sys.stderr, flush=True)


def run(argv):
    t0 = time.time()
    subprocess.run(argv, cwd=ROOT, check=True)
    log("run", cmd=Path(argv[0]).name, args=" ".join(argv[1:])[-LOG_TAIL:], ms=round((time.time() - t0) * 1000))


def blender(cfg, script, extra):
    run([cfg["rutas"]["blender"], "--background", "--factory-startup", "--python",
         str(ROOT / cfg["rutas"]["blender_dir"] / script), "--", *extra])


def encode(cfg, piece):
    """PNG frames to an H.264 loop without audio; transparent frames go over the slide background colour."""
    r, paths = cfg["render"], cfg["rutas"]
    frames = ROOT / paths["fotogramas"] / piece
    out = ROOT / paths["figuras"] / f"{piece}.mp4"
    pattern = str(frames / "f_%04d.png")
    loop, fade = r["loop_s"], r["fade_s"]
    if piece in CROSSFADE:
        graph = (f"[0:v]split[a][b];[a]trim=start={fade}:end={loop + fade},setpts=PTS-STARTPTS[body];"
                 f"[b]trim=start=0:end={fade},setpts=PTS-STARTPTS[head];"
                 f"[body][head]xfade=transition=fade:duration={fade}:offset={loop - fade},format=yuv420p[v]")
        inputs = ["-framerate", str(r["fps"]), "-i", pattern]
    else:
        background = cfg["colores"]["fondo_claro"].replace("#", "0x")
        bounce = piece in PINGPONG
        graph = (("[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[seq];" if bounce else "")
                 + f"[1:v]{'[seq]' if bounce else '[0:v]'}overlay=shortest=1,format=yuv420p[v]")
        inputs = ["-framerate", str(r["fps"]), "-i", pattern, "-f", "lavfi", "-i",
                  f"color=c={background}:s={r['width']}x{r['height']}:r={r['fps']}"]
    run([paths["ffmpeg"], "-y", "-loglevel", "error", *inputs, "-filter_complex", graph, "-map", "[v]", "-an",
         "-c:v", "libx264", "-crf", str(r["crf"]), "-preset", "slow", "-movflags", "+faststart", str(out)])
    log("encode", piece=piece, crossfade=piece in CROSSFADE, mb=round(out.stat().st_size / BYTES_PER_MB, 2))
    shutil.rmtree(frames)


def encode_b2anim(cfg):
    """Opaque three.js frames of each B2 guidance piece to an H.264 loop, refused above the size limit."""
    web, paths, fps = cfg[B2ANIM], cfg["rutas"], cfg["render"]["fps"]
    for piece in web["piezas"]:
        frames = ROOT / paths["fotogramas"] / piece
        out = ROOT / web["salida"] / f"{piece}.mp4"
        run([paths["ffmpeg"], "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames / "f_%04d.png"),
             "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(web["crf"]), "-preset", "slow",
             "-movflags", "+faststart", str(out)])
        mb = out.stat().st_size / BYTES_PER_MB
        log("encode_b2anim", piece=piece, mb=round(mb, 2), limit=web["max_mb"], ok=mb <= web["max_mb"])
        shutil.rmtree(frames)
        if mb > web["max_mb"]:
            raise SystemExit(f"{out.name}: {mb:.2f} MB > {web['max_mb']} MB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("piece", choices=sorted([*SCRIPT, WEB_PIECE, B2ANIM, GUIADO3D, FRESNEL3D]))
    parser.add_argument("mode", nargs="?", choices=("fotos", "video"), default="fotos")
    a = parser.parse_args()
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    run([sys.executable, str(HERE / "calculos_3d.py")])
    run([sys.executable, str(HERE / "test_calculos_3d.py")])
    if a.piece == WEB_PIECE:
        log("main.branch", piece=a.piece, branch="three.js", mode=a.mode)
        run([sys.executable, str(HERE / "grabar_deriva3d.py"), "frames" if a.mode == "video" else "still"])
        if a.mode == "video":
            encode(cfg, a.piece)
        return
    if a.piece == B2ANIM:
        log("main.branch", piece=a.piece, branch="three.js b2")
        run([sys.executable, str(HERE / "grabar_b2anim.py"), "frames"])
        encode_b2anim(cfg)
        return
    if a.piece == FRESNEL3D:
        log("main.branch", piece=a.piece, branch="three.js fresnel", mode=a.mode)
        run([sys.executable, str(HERE / "grabar_fresnel3d.py"), "video" if a.mode == "video" else "still"])
        return
    if a.piece == GUIADO3D:
        log("main.branch", piece=a.piece, branch="three.js guiado", mode=a.mode)
        run([sys.executable, str(HERE / "grabar_guiado3d.py"), "video" if a.mode == "video" else "still"])
        return
    if a.mode == "video" and a.piece in VIDEO_PIECES:
        log("main.branch", piece=a.piece, branch="video")
        blender(cfg, SCRIPT[a.piece], ["frames"])
        encode(cfg, a.piece)
        return
    for extra in STILL_ARGS[a.piece]:
        log("main.branch", piece=a.piece, branch="still", args=extra)
        blender(cfg, SCRIPT[a.piece], extra.split())
    if a.piece in COMPOSE:
        log("main.branch", piece=a.piece, branch="compose")
        run([sys.executable, str(HERE / COMPOSE[a.piece])])


if __name__ == "__main__":
    main()
