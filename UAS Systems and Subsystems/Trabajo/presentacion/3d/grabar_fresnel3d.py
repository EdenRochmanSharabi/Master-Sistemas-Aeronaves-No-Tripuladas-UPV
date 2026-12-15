"""Records web/fresnel.html (B3 Fresnel zone, 2.5 km case, with travelling rings) frame by frame, plus the still.

From the project root: .venv/bin/python presentacion/3d/grabar_fresnel3d.py video|still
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
    print(f"{time.strftime('%H:%M:%S')} [devlog] grabar_fresnel3d.{point} {pairs}", file=sys.stderr, flush=True)


def page_data(cfg, scene):
    web = cfg["fresnel3d"]
    f = scene["fresnel"]
    case = f["cases"][web["case"]]
    glb = (ROOT / web["model"]).read_bytes()
    log("page_data", case=web["case"], d=round(case["d"]), k=f["exaggeration"], r1_max=round(case["r1_max"], 2),
        clearance_x=round(case["clearance_x"]), glb_kb=round(len(glb) / 1024))
    return {"web": web, "fresnel": {k: v for k, v in f.items() if k != "cases"}, "case": case,
            "scene": scene["fresnel_escena"], "colours": scene["colors"], "aircraft": scene["aircraft"],
            "fps": cfg["render"]["fps"], "glb": base64.b64encode(glb).decode("ascii")}


def encode(cfg, folder, out):
    web = cfg["fresnel3d"]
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
    web = data["web"]
    (ROOT / web["video"]).parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=metal", "--enable-webgl", "--ignore-gpu-blocklist",
                                          "--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": web["width"], "height": web["height"]})
        page.on("console", lambda m: print(m.text, file=sys.stderr))
        page.on("pageerror", lambda e: print(f"pageerror {e}", file=sys.stderr))
        page.goto((ROOT / web["page"]).as_uri())
        page.wait_for_function("typeof window.start === 'function'")
        still_s = page.evaluate("d => window.start(d)", data)
        if mode == "video":
            folder = ROOT / cfg["rutas"]["fotogramas"] / "fresnel3d"
            folder.mkdir(parents=True, exist_ok=True)
            frames = round(data["fps"] * web["period_s"])
            for f in range(frames):
                page.evaluate("t => window.renderAt(t)", f / data["fps"])
                page.screenshot(path=str(folder / f"f_{f + 1:04d}.png"))
            log("main.frames", frames=frames)
            encode(cfg, folder, ROOT / web["video"])
        shown = page.evaluate("t => window.renderAt(t)", still_s)
        page.screenshot(path=str(ROOT / web["still"]))
        log("main.still", t=round(still_s, 2), shown=json.dumps(shown).replace(" ", ""))
        browser.close()


if __name__ == "__main__":
    main()
