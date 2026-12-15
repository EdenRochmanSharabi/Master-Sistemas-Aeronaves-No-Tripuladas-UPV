"""Records web/guiado.html (L1 and TECS panels with the B1 aircraft) frame by frame, plus the still at maximum bank and pitch.

From the project root: .venv/bin/python presentacion/3d/grabar_guiado3d.py video|still
"""
import base64
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
CONFIG = Path(__file__).resolve().parent / "datos_3d.json"
BYTES_PER_MB = 1e6


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] grabar_guiado3d.{point} {pairs}", file=sys.stderr, flush=True)


def page_data(cfg, scene):
    web = cfg["guiado3d"]
    glb = (ROOT / web["model"]).read_bytes()
    log("page_data", glb_kb=round(len(glb) / 1024), bank=scene["guidance"]["bank_deg"],
        pitch=round(scene["guidance"]["pitch_deg"], 2))
    return {"web": web, "scene": scene["guiado_escena"], "field": scene["portada"], "colours": scene["colors"],
            "aircraft": scene["aircraft"], "guidance": scene["guidance"], "fps": cfg["render"]["fps"],
            "glb": base64.b64encode(glb).decode("ascii")}


def encode(cfg, folder, out):
    web = cfg["guiado3d"]
    subprocess.run([cfg["rutas"]["ffmpeg"], "-y", "-loglevel", "error", "-framerate", str(cfg["render"]["fps"]),
                    "-i", str(folder / "f_%04d.png"), "-an", "-c:v", "libx264", "-crf", str(web["crf"]),
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
    mb = out.stat().st_size / BYTES_PER_MB
    log("encode", path=out.name, mb=round(mb, 2), limit=web["max_mb"], ok=mb <= web["max_mb"])
    shutil.rmtree(folder)
    if mb > web["max_mb"]:
        raise SystemExit(f"{out.name}: {mb:.2f} MB > {web['max_mb']} MB")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "still"
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    scene = json.loads((ROOT / cfg["rutas"]["escena"]).read_text(encoding="utf-8"))
    data = page_data(cfg, scene)
    s = scene["guiado_escena"]
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=metal", "--enable-webgl", "--ignore-gpu-blocklist",
                                          "--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": 2 * s["panel_width"], "height": s["panel_height"]})
        page.on("console", lambda m: print(m.text, file=sys.stderr))
        page.on("pageerror", lambda e: print(f"pageerror {e}", file=sys.stderr))
        page.goto((ROOT / data["web"]["page"]).as_uri())
        page.wait_for_function("typeof window.start === 'function'")
        still_s = page.evaluate("d => window.start(d)", data)
        if mode == "video":
            folder = ROOT / cfg["rutas"]["fotogramas"] / "guiado3d"
            folder.mkdir(parents=True, exist_ok=True)
            frames = round(data["fps"] * data["web"]["period_s"])
            for f in range(frames):
                page.evaluate("t => window.renderAt(t)", f / data["fps"])
                page.screenshot(path=str(folder / f"f_{f + 1:04d}.png"))
            log("main.frames", frames=frames)
            encode(cfg, folder, ROOT / data["web"]["video"])
        shown = page.evaluate("t => window.renderAt(t)", still_s)
        page.screenshot(path=str(ROOT / data["web"]["still"]))
        log("main.still", t=still_s, shown=json.dumps(shown).replace(" ", ""))
        browser.close()


if __name__ == "__main__":
    main()
