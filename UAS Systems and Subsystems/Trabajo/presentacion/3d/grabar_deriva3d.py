"""Records web/deriva3d.html frame by frame with Playwright (Chromium), at fixed times, so the video is deterministic.

From the project root: .venv/bin/python presentacion/3d/grabar_deriva3d.py frames|still
"""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
CONFIG = Path(__file__).resolve().parent / "datos_3d.json"


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] grabar_deriva3d.{point} {pairs}", file=sys.stderr, flush=True)


def page_data(cfg, scene):
    d, a = scene["drift"], scene["aircraft"]
    step = cfg["deriva"]["time_step"]["value"] * cfg["deriva"]["sample_every"]["value"]
    return {"scene": scene["deriva3d"], "spectrum": d["spectrum"], "height": d["height"], "speed": d["speed"],
            "boom_span": a["boom_span"], "nozzles": a["nozzles"], "sample_dt": step}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "still"
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    scene = json.loads((ROOT / cfg["rutas"]["escena"]).read_text(encoding="utf-8"))
    web, fps = scene["deriva3d"], cfg["render"]["fps"]
    data = page_data(cfg, scene)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=metal", "--enable-webgl", "--ignore-gpu-blocklist",
                                          "--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": web["width"], "height": web["height"]})
        page.on("console", lambda m: print(m.text, file=sys.stderr))
        page.goto((ROOT / web["page"]).as_uri())
        page.wait_for_function("typeof window.start === 'function'")
        page.evaluate("d => window.start(d)", data)
        if mode == "still":
            shown = page.evaluate("t => window.renderAt(t)", web["still_s"])
            out = ROOT / cfg["rutas"]["figuras"] / "deriva3d_estatico.png"
            page.screenshot(path=str(out))
            log("main.still", drops=shown, path=out.name)
        else:
            folder = ROOT / cfg["rutas"]["fotogramas"] / "deriva3d"
            folder.mkdir(parents=True, exist_ok=True)
            frames = fps * web["period"]
            for f in range(frames):
                page.evaluate("t => window.renderAt(t)", f / fps)
                page.screenshot(path=str(folder / f"f_{f + 1:04d}.png"))
            log("main.frames", frames=frames, folder=folder.name)
        browser.close()


if __name__ == "__main__":
    main()
