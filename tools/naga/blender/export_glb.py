"""Export the active scene from a .blend file to a Godot-ready GLB.

Run this after opening the source file with Blender's background CLI:
  Blender -b sanctuary.blend --python-exit-code 1 --python export_glb.py -- sanctuary.glb
"""
import argparse
from pathlib import Path
import sys

import bpy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not bpy.data.filepath:
        parser.error("open a source .blend file before running this script")
    output = args.output.resolve()
    if output.suffix.lower() != ".glb":
        parser.error("output must end in .glb")
    output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(output),
        export_format="GLB",
        use_active_scene=True,
        export_cameras=False,
        export_lights=False,
        export_apply=True,
    )
    if result != {"FINISHED"}:
        raise RuntimeError(f"GLB export failed: {result}")


if __name__ == "__main__":
    main()
