"""Model and export the Sanctuary capitol, with Blender Z as up."""
from pathlib import Path
import math
import bpy

root = Path(__file__).resolve().parents[3]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, metal=0, glow=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = .58
    shader.inputs["Emission Color"].default_value = mat.diffuse_color
    shader.inputs["Emission Strength"].default_value = glow
    return mat


stone = material("Slate masonry", (.19, .21, .18))
sand = material("Weathered sandstone", (.39, .29, .17))
wood = material("Dark lacquer", (.17, .062, .037))
gold = material("Engraved bronze", (.72, .394, .097), .4, .14)
jade = material("Glazed jade tile", (.013, .134, .134), .15)
dark = material("Glazed ridge tile", (.025, .097, .082), .14)
light = material("Amber lattice", (.73, .37, .101), glow=.86)
pearl = material("Sea pearl", (.12, .91, .88), .24, 1.6)


def finish(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def box(name, p, size, mat, edge=.14):
    mesh = bpy.data.meshes.new(name)
    x, y, z = (v*.5 for v in size)
    mesh.from_pydata([(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                     [], [(3,2,1,0),(4,5,6,7)] + [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
    obj = finish(bpy.data.objects.new(name, mesh), name, mat)
    obj.location = p
    bpy.context.collection.objects.link(obj)
    bevel = obj.modifiers.new("Bevel", "BEVEL")
    bevel.width = edge
    bevel.segments = 1
    obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")


def line(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 0
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for vertex, point in zip(spline.points, points):
        vertex.co = (*point, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)


def roof(x, y, z, width, depth, rise):
    vertices, faces, tiles = [], [], []
    corners = [(-1,-1), (1,-1), (1,1), (-1,1)]
    for side, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        def point(u, v):
            px = a[0] * (1-u) + b[0] * u
            py = a[1] * (1-u) + b[1] * u
            return (x + width * px * (1-.52*v), y + depth * py * (1-.985*v),
                    z + rise * (v**1.7 + .28*(abs(2*u-1)**5)*(1-v)**3))
        # Share the tile grid so Solidify only caps the perimeter of each slope.
        offset = len(vertices)
        vertices.extend(point(i/18,j/7) for j in range(8) for i in range(19))
        for row in range(7):
            for col in range(18):
                n = offset + 19*row + col
                faces.append((n,n+1,n+20,n+19))
                tiles.append((col+row+side) % 4 == 0)
        line("Gilt fascia", [point(i/24,0) for i in range(25)], .19, gold)
        line("Hip ridge", [point(0,i/16) for i in range(17)], .23, gold)
        tip = point(0,0)
        line("Serpent horn", [(tip[0]+a[0]*t,tip[1]+a[1]*t,tip[2]+2*t*t)
                              for t in (0,.4,.7,1)], .17, gold)
        line("Lantern chain", [tip, (*tip[:2],tip[2]-1.3)], .06, gold)
        box("Lantern", (*tip[:2],tip[2]-1.5), (.44,.76,.95), light)
        for col in range(1,18):
            line("Raised tile seam", [point(col/18,i/7) for i in range(8)], .07, dark)
    mesh = bpy.data.meshes.new("Swept roof")
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new("Swept roof", mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(jade)
    mesh.materials.append(dark)
    for face, alternate in zip(mesh.polygons, tiles):
        face.material_index = int(alternate)
    solid = obj.modifiers.new("Tiles and soffit", "SOLIDIFY")
    solid.thickness = .23
    line("Crown ridge", [(x-width*.49,y,z+rise),(x+width*.49,y,z+rise)], .24, gold)


def pavilion(x, y, z, w, d, h):
    box("Stone sill", (x,y,z+.25), (w*2+.65,d*2+.65,.5), sand)
    box("Lacquered walls", (x,y,z+h*.5), (w*2,d*2,h), wood)
    for direction in (-1,1):
        for i in range(-2,3):
            px = x + w*i*.37
            py = y + direction*(d+.08)
            box("Lattice window", (px,py,z+h*.55), (w*.27,.21,h*.44), light)
            for bar in (-1,1):
                box("Mullion", (px+bar*w*.052,py+direction*.14,z+h*.55), (.105,.13,h*.46), wood,.01)
            for rail in (-1,0,1):
                box("Lattice rail", (px,py+direction*.13,z+h*.55+rail*h*.13), (w*.28,.14,.12), wood,.02)
            box("Red column", (px+w*.17,py,z+h*.51), (.36,.68,h), wood)
            box("Bronze foot", (px+w*.17,py,z+.56), (.53,.82,.46), gold)
            box("Bronze eave bracket", (px,py,z+h-.36), (.65,1.05,.67), gold)
        for i in (-1,0,1):
            box("Stone pilaster", (x+direction*w,y+d*i*.72,z+h*.45), (.6,.76,h*.91), sand)
    roof(x,y,z+h,w*1.25,d*1.27,w*.59)


# Bake each upgrade into a single mesh so the game can remove future stages
# before generating the picking body. Keep the editable sources in the blend.
def stage(level):
    group = bpy.data.collections.new(f"Tier{level}")
    bpy.context.scene.collection.children.link(group)
    for obj in list(bpy.context.collection.objects):
        group.objects.link(obj)
        bpy.context.collection.objects.unlink(obj)


for i in range(4):
    box("Stepped citadel foundation", (0,0,i*1.32), (46-i*4,35-i*3,2.4), stone if i%2==0 else sand,.45)
for i in range(13):
    y = -24+i*.85
    box("Processional stair", (0,y,(i+1)*.20), (10,.93,(i+1)*.40), sand,.08)
for side in (-1,1):
    for i in range(4):
        box("Stair baluster", (side*5.4,-23+i*3,1+i*.7), (.75,.79,2), gold)
    for i in range(10):
        x = side*(5.6+i*1.45)
        box("Balcony", (x,-12.6,5.6), (.47,.47,1.9), sand)
    line("Gallery rail", [(side*x,-12.6,6.1) for x in (5.6,19)],.16,gold)
pavilion(0,-1.2,5.1,10.2,7.4,8.2)
pavilion(0,-9,5.1,4,3.3,5.2)
stage(1)
for side in (-1,1):
    pavilion(side*15,-2,4.2,6.1,6.5,6.5)
    pavilion(side*9.5,7,5.1,4.6,4.5,5)
pavilion(0,.1,15.2,8.7,5.9,6.1)
stage(2)
pavilion(0,.9,23.5,7,4.5,5.4)
for side in (-1,1):
    pavilion(side*16,-2,12.4,4.15,4,5)
    pavilion(side*16,-2,18.3,2.9,3,3.7)
    line("Needle", [(side*16,-2,23),(side*16,-2,28)], .25,gold)
stage(3)
pavilion(0,1.2,31.0,5.5,3.7,5)
pavilion(0,1.2,37.4,3.6,3,4)
for side in (-1,1):
    for r in (3.4,4.1):
        points = [(side*r*math.sin(math.pi*i/24),1.2,43.2+i*.40) for i in range(25)]
        line("Bronze wave finial", points, .21, gold)
    for i in range(3):
        line("Crest", [(side*(2.5+i*.38+t*1.65),1.2,44+i*1.4+t*t*3)
                       for t in (0,.25,.5,.75,1)],.20,gold)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.98, location=(0,1.2,48), segments=24, ring_count=12)
finish(bpy.context.object, "Pearl lantern", pearl)
stage(4)

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name("sanctuary_palace.blend")), compress=True)
for level in range(1,5):
    group = bpy.data.collections[f"Tier{level}"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in group.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = group.objects[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = group.name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Match the vertex palette and material flags of SanctuaryCity.Mason.
    # This leaves one draw surface per upgrade in the exported asset.
    palette = {
        stone: ("655f53", .8), sand: ("bba587", .8), gold: ("edb75f", 1),
        jade: ("236360", .6), dark: ("184446", .6), wood: ("702f21", 1),
        light: ("ffbc64", .92), pearl: ("59e8e4", 1),
    }
    mesh = obj.data
    tint = mesh.color_attributes.new(name="Tint",type="FLOAT_COLOR",domain="POINT")
    swatches = []
    for mat in mesh.materials:
        rgb, alpha = palette[mat]
        swatches.append((*(c/255 for c in bytes.fromhex(rgb)),alpha))
    for face in mesh.polygons:
        for index in face.vertices:
            tint.data[index].color = swatches[face.material_index]
    mesh.materials.clear()

bpy.ops.export_scene.gltf(filepath=str(root / "game/assets/sanctuary/palace.glb"),
                          export_format="GLB", export_apply=True, export_vertex_color="ACTIVE")
