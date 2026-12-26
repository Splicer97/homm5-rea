"""Generate Sanctuary's original carved stone steles and export them as GLB."""
from pathlib import Path
import math
import bpy

ROOT = Path(__file__).resolve().parents[3]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.62
    return mat


stone = material("Weathered sandstone", (.26, .21, .14))
bronze = material("Dark bronze", (.26, .16, .067), .56)
jade = material("Carved jade", (.045, .18, .13), .19)


def block(name, position, dimensions, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Carved edges", "BEVEL")
    bevel.width = .11
    bevel.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")


def carving(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for vertex, point in zip(spline.points, points):
        vertex.co = (*point, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)


block("Footing", (0, 0, .35), (3.4, 2.5, .7), stone)
block("Plinth", (0, 0, .94), (2.9, 2.15, .55), bronze)
block("Shaft", (0, 0, 3.2), (2.25, 1.55, 4.3), stone)
block("Cornice", (0, 0, 5.38), (2.75, 2, .54), bronze)
block("Coping", (0, 0, 5.81), (3.08, 2.3, .40), stone)
block("Jade tablet", (0, -.81, 3.25), (1.42, .20, 3.28), jade)
for sign in (-1, 1):
    for tier in range(3):
        points = []
        for i in range(30):
            t = i / 29
            points.append((sign * (.15 + .46 * math.sin(t * math.pi)), -.946,
                           2.03 + tier * .78 + t * .65))
        carving("Lotus petal", points, .069, bronze)
    carving("Edge inlay", [(sign * .88, -.84, 1.5), (sign * .88, -.84, 5.0)], .067, bronze)

bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "tools/naga/blender/sanctuary_gate.blend"))
bpy.ops.export_scene.gltf(
    filepath=str(ROOT / "game/assets/sanctuary/gate_stele.glb"),
    export_format="GLB",
    export_apply=True,
)
