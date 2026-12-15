"""Records web/b2anim.html: the four B2 guidance pieces in plan view, frame by frame, plus each last frame as a still.

From the project root: .venv/bin/python presentacion/3d/grabar_b2anim.py frames|still
"""
import sys
import time

from playwright.sync_api import sync_playwright

from calculos_3d import CONFIG, ROOT, Sources
from planta_b2 import B2Scenes
from virajes_3d import Turns

PLANFORM = "avion_planta.png"


def log(point, **kv):
    pairs = " ".join(f"{k}={v}" for k, v in kv.items())
    print(f"{time.strftime('%H:%M:%S')} [devlog] grabar_b2anim.{point} {pairs}", file=sys.stderr, flush=True)


def page_data(src, scenes, piece):
    cfg, web = src.cfg, src.cfg["b2anim"]
    return {"piece": piece, "spec": web["piezas"][piece], "width": web["width"], "height": web["height"],
            "colours": {**cfg["colores"], **web["colores"]}, "common": scenes["common"], "scene": scenes[piece],
            "aircraft": {"image": (ROOT / cfg["rutas"]["figuras"] / PLANFORM).resolve().as_uri(),
                         "span": src.macro("span"), "plan_margin": web["plan_margin"]["value"],
                         "light_row": web["light_row"]["value"]}}


def record(browser, data, mode, fps, folder, still):
    page = browser.new_page(viewport={"width": data["width"], "height": data["height"]})
    page.on("console", lambda m: print(m.text, file=sys.stderr))
    page.on("pageerror", lambda e: print(f"pageerror {e}", file=sys.stderr))
    page.goto((ROOT / data["page"]).as_uri())
    page.wait_for_function("typeof window.start === 'function'")
    page.evaluate("d => window.start(d)", data)
    duration = data["spec"]["duration_s"]
    if mode == "frames":
        folder.mkdir(parents=True, exist_ok=True)
        frames = round(fps * duration)
        for f in range(frames):
            page.evaluate("t => window.renderAt(t)", f / fps)
            page.screenshot(path=str(folder / f"f_{f + 1:04d}.png"))
        log("record.frames", piece=data["piece"], frames=frames)
    page.evaluate("t => window.renderAt(t)", duration)
    page.screenshot(path=str(still))
    log("record.still", piece=data["piece"], path=still.name)
    page.close()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "still"
    src = Sources(CONFIG)
    web = src.cfg["b2anim"]
    scenes = B2Scenes(src, Turns(src)).build(web["height"] / web["width"])
    out = ROOT / web["salida"]
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=metal", "--enable-webgl", "--ignore-gpu-blocklist",
                                          "--allow-file-access-from-files"])
        for piece in web["piezas"]:
            data = {**page_data(src, scenes, piece), "page": web["page"]}
            record(browser, data, mode, src.cfg["render"]["fps"], ROOT / src.cfg["rutas"]["fotogramas"] / piece,
                   out / f"{piece}_estatico.png")
        browser.close()


if __name__ == "__main__":
    main()
