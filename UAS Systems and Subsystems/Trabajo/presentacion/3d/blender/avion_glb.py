"""Exports the B1 aircraft of avion.py (without the tank cutaway) to glTF binary for the three.js pieces.

blender --background --factory-startup --python avion_glb.py
Writes presentacion/3d/generado/avion.glb; node names kept: prop* (hubs), port, starboard, tail_light, boom.
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avion import Aircraft  # noqa: E402
from comun import ROOT, log, reset, scene_data  # noqa: E402

OUT = ROOT / "presentacion/3d/generado/avion.glb"


def main():
    data = scene_data()
    reset()
    plane = Aircraft(data["aircraft"], data["materiales"], data["colors"]).build(tank=False)
    log("avion_glb.build", objects=len(plane.root.children), props=len(plane.props))
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_apply=True,
                              export_lights=False, export_cameras=False)
    log("avion_glb.write", path=OUT.name, kb=round(OUT.stat().st_size / 1024))


main()
