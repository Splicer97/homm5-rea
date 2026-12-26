"""Generate the Sanctuary's ring of limestone sea stacks. Blender +Y faces inland."""
from pathlib import Path
from math import cos, sin, tau
from random import Random
import bpy

root = Path(__file__).resolve().parents[3]
rng = Random(196)
rand = rng.uniform
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.context.preferences.filepaths.save_version = 0

def stack(x, y, radius, height, index):
    verts, faces, colors = [], [], []

    def profile(cx, cy, cz, width, tall, rings, sides, tree=False):
        lean = rand(-.36,.36)*width
        flutes = [rand(.68,1.26) for _ in range(sides)]
        for row, (z, r) in enumerate(rings):
            base = len(verts)
            for i in range(sides):
                a = tau*i/sides
                d = width*r*flutes[i]*rand(.82,1.15)
                verts.append((cx+cos(a)*d+lean*z, cy+sin(a)*d, cz+tall*(z+rand(-.037,.037))))
                if row:
                    j = (i+1)%sides
                    faces.append((base+i-sides,base+j-sides,base+j,base+i))
                    colors.append(int(tree or (z>.8 and rand(0,1)<.64)))
        faces.append(tuple(range(base,base+sides)))
        colors.append(1)

    # Secondary outcrops and staggered tree crowns break up the skyline.
    def pine(tx,ty,z,size):
        profile(tx,ty,z,size*.085,size,[(0,1),(.85,.46)],5)
        for t in (0.,.26,.48):
            profile(tx,ty,z+size*(.17+t),size*(.43-.33*t),size*.52,
                    [(0,.45),(.16,1),(.55,.53),(1,.028)],7,True)

    for k in range(8):
        a = k*2.4
        d = radius*(k/7)**.55
        h = height*(1-k*.09)*rand(.72,1.16)
        w = radius*rand(.29,.57)
        cx,cy = d*cos(a), d*sin(a)
        profile(cx,cy,-5,w,h,[(0,1.52),(.18,1.18),(.22,.91),(.4,.96),(.54,.87),
                              (.57,.98),(.64,.81),(.81,.8),(.88,.7),(.96,.62),(1,.38)],15)
        for j in range(7):
            angle = j*tau/7
            scale = rand(.22,.53)
            tx,ty = cx+cos(angle)*w*.84,cy+sin(angle)*w*.84
            hh = h*rand(.29,.83)
            profile(tx,ty,-4,w*scale,hh,[(0,1.54),(.46,1),(.9,.71),(1,.42)],7)
            if j%2==0:
                pine(tx,ty,hh*.95-4,rand(3.2,6.6))
        for _ in range(10):
            tx,ty = cx+rand(-.36,.36)*w,cy+rand(-.36,.36)*w
            pine(tx,ty,h*.945-5,rand(3.2,8.5))
    for j in range(29):
        a = j*2.4
        d = radius*rand(1.05,1.63)
        profile(d*cos(a),d*sin(a),-2,rand(1.2,5.6),rand(2.4,8.1),
                [(0,1.4),(.66,1),(1,.23)],7)
    mesh = bpy.data.meshes.new("Limestone")
    mesh.from_pydata(verts,[],faces)
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=1.23)
    obj = bpy.data.objects.new(f"Karst_{index:02}",mesh)
    obj.location = (x,y,0)
    bpy.context.collection.objects.link(obj)
    tint = mesh.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="POINT")
    for face,green in zip(mesh.polygons,colors):
        base = (.052,.151,.093) if green else (.16,.199,.219)
        variation = rand(.62,1.19)
        for loop in face.vertices:
            tint.data[loop].color = (*(c*variation for c in base),1)

    return obj


# Linked meshes keep the distant ring affordable. The six foreground
# formations below remain unique.
distant = []
layout = Random(53)
for i in range(34):
    angle = tau*i/34
    depth = layout.uniform(204,274)
    x,y = cos(angle)*depth,sin(angle)*depth
    if i<6:
        distant.append(stack(x,y,layout.uniform(24,36),layout.uniform(52,87),i))
    else:
        obj = distant[i%6].copy()
        obj.name = f"Karst_{i:02}"
        obj.location = (x,y,0)
        obj.scale = (layout.uniform(.78,1.12),layout.uniform(.78,1.12),layout.uniform(.68,1.29))
        obj.rotation_euler.z = angle*3.7
        bpy.context.collection.objects.link(obj)
for i,(x,y,r,h) in enumerate([(-151,57,29,60),(156,62,32,72),(-124,117,22,44),
                              (106,132,27,42),(-164,-39,28,43),(171,-62,32,38)],34):
    stack(x,y,r,h,i)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name("sanctuary_coast.blend")), compress=True)
bpy.ops.export_scene.gltf(filepath=str(root / "game/assets/sanctuary/coast.glb"),
                          export_format="GLB",export_normals=True,export_vertex_color="ACTIVE")
