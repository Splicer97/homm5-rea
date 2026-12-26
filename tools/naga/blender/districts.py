"""Blender -b --factory-startup -P tools/naga/blender/districts.py

Build the Sanctuary districts in Blender Z-up, with entrances facing -Y.
The editable scene shows the last upgrade on each plot. Export all levels,
including hidden alternatives, as independent meshes for Godot picking.
"""
from pathlib import Path
from math import sin, cos, tau, pi
from random import Random
import re
import bpy
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[3]
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
O = V((0,0,0))
signs = (-1,1)
gold, brass, wood, red = 'edb85d','b1763e','632d22','af4029'
slate, stone, ivory = '424c4e','a49780','d9c19a'
jade, blue, rust, moss = '24645b','214963','a94227','537637'
lamp, flame, pearl, ice = 'ffbd63','ff6733','47e5da','94dbef'
pink, pool, steel = 'ed759c','197b81','adc6d0'
flags = {**dict.fromkeys((slate,stone,ivory),.8),
         **dict.fromkeys((jade,blue,rust,moss),.6), lamp:.92, flame:.92, pool:.965, 'af4028':.89, '214964':.89}


def rad(a):
    return X*cos(a)+Y*sin(a)


def circle(n):
    return [rad(tau*i/n) for i in range(n)]


class Model:
    def __init__(self):
        self.vertices, self.faces, self.colors = [], [], []

    def part(self, points, faces, color):
        offset = len(self.vertices)
        self.vertices.extend(points)
        self.faces.extend(tuple(offset+i for i in face) for face in faces)
        self.colors.extend([color]*len(points))

    def save(self, group, name, position):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        if mesh.validate():
            raise ValueError(f'Invalid geometry: {name}')
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=pi*.33)
        attr = mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
        palette = {c:(*(v/255 for v in bytes.fromhex(c)), flags.get(c,1)) for c in set(self.colors)}
        # Store game palette values in the linear attribute read by the shader.
        for point, color in zip(attr.data,self.colors):
            point.color = palette[color]
        obj = bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        obj.location = position
        return obj


def loft(rows,c,closed=True,caps=False):
    n = len(rows[0])
    faces = []
    for k in range(len(rows)-1):
        for i in range(n if closed else n-1):
            a,b = k*n+i,k*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    model.part([p for row in rows for p in row],faces,c)


def box(p,w,d,h,c):
    corners = [p+X*i*w/2+Y*j*d/2 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    loft([corners,[q+Z*h for q in corners]],c,caps=True)


def profile(p,shape,c,n=12):
    dirs = circle(n)
    loft([[p+v*r+Z*z for v in dirs] for z,r in shape],c,caps=True)


def drum(p,r,h,c,end=None,n=12):
    profile(p,[(0,r),(h,r if end is None else end)],c,n)


def rod(a,b,r,c,end=None,n=5):
    axis = (b-a).normalized()
    u = axis.cross(Z if abs(axis.z)<.94 else X).normalized()
    v = axis.cross(u)
    dirs = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([[a+d*r for d in dirs],[b+d*(r if end is None else end) for d in dirs]],c)


def cord(path,r,c):
    for a,b in zip(path,path[1:]):
        rod(a,b,r,c,n=4)


def gem(p,r,c):
    profile(p,[(r*sin(a),r*cos(a)) for a in (-1.48,-1.05,-.52,0,.52,1.05,1.48)],c,14)


def lampion(p,r=.34,c=lamp):
    profile(p,[(-1.5*r,.46*r),(-.83*r,r),(.83*r,r),(1.5*r,.46*r)],c,8)
    for s in signs:
        drum(p+Z*(s*r*1.35-.08),r*.78,.16,brass,n=8)
    rod(p-Z*r*1.5,p-Z*r*2.7,.06,red,.12)


def finial(p,h):
    profile(p,[(0,h*.14),(.16*h,h*.1),(.26*h,h*.16),(.38*h,h*.09),(h,.026)],gold,8)
    drum(p+Z*.28*h,h*.18,.12,jade,n=8)


def halo(p,r,tilt=0):
    path = [p+rad(tilt)*cos(tau*i/40)*r+Z*sin(tau*i/40)*r for i in range(41)]
    cord(path,.14,gold)
    for q in path[:-1:5]:
        gem(q,.32,pearl)


def roof(p,w,d,h,c):
    corners = [V((w*i,d*j,0)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for a,b in zip(corners,corners[1:]+corners[:1]):
        def point(u,v):
            q = a.lerp(b,u)
            sweep = abs(2*u-1)**4
            return p+q.lerp(X*q.x*.45,v)+Z*h*(v**1.85+.42*sweep*(1-v)**3)
        rows = [[point(i/12,k/6) for i in range(13)] for k in range(7)]
        loft(rows,c,False)
        loft([[q-Z*.35 for q in rows[0]],rows[0]],wood,False)
        cord(rows[0],.12,gold)
        cord([q-Z*.34 for q in rows[0]],.085,brass)
        for i in range(0,12,2):
            cord([row[i] for row in rows],.145 if i==0 else .058,gold if i==0 else '458083')
        tip = rows[0][0]
        rod(tip,tip+a.normalized()*.73+Z*1.08,.22,gold,.024)
        rod(tip,tip-Z*1.14,.043,brass)
        lampion(tip-Z*1.18,.23)
    rod(p+Z*h-X*w*.47,p+Z*h+X*w*.47,.2,gold)
    for s in signs:
        finial(p+Z*h+X*s*w*.43,1.43)


def hall(p,w,d,h,c,stories=1):
    for tier in range(stories):
        a,b = w*.71,d*.68
        box(p,a*2+.9,b*2+.9,.45,stone)
        box(p+Z*.45,a*2,b*2,h-.45,wood)
        box(p+Z*(h-.52),a*2+.95,b*2+.95,.41,brass)
        for s in signs:
            for i in range(-2,3):
                q = p+Y*s*(b+.07)+X*i*a*.38
                box(q+Z*h*.26,a*.27,.15,h*.48,lamp)
                box(q+Y*s*.105+Z*h*.26,.086,.1,h*.49,wood)
                for f in (.39,.62):
                    box(q+Y*s*.11+Z*h*f,a*.29,.1,.09,wood)
                box(q+Z*(h-.77),.43,1.14,.42,red)
            for i in (-1,0,1):
                q = p+X*s*a+Y*i*b*.9
                drum(q,.32,h,red,.24,8)
                drum(q,.43,.75,slate,n=8)
                drum(q+Z*.69,.42,.18,gold,n=8)
                if i:
                    box(q-Y*i*b*.46+Z*h*.24,.18,b*.55,h*.48,lamp)
                    box(q-Y*i*b*.46+Z*h*.46,.26,b*.59,.12,wood)
            # Projecting brackets, paired balcony rails and pierced panels.
            for j in (-1,1):
                q = p+Y*s*b+X*j*a*.88
                rod(q+Z*(h-1.42),q+Z*(h-.22)+Y*s*d*.29,.16,brass,.23)
                rod(q+Z*(h-.49),q+Z*(h-.2)+X*j*w*.26,.16,brass,.23)
            if tier:
                q = p+Y*s*(b+.49)
                box(q,a*2+.88,.96,.26,wood)
                for f in (.44,.89):
                    box(q+Y*s*.42+Z*f,a*2+.8,.11,.11,gold)
                for j in range(-4,5):
                    box(q+Y*s*.42+Z*.22+X*j*a*.257,.14,.15,.86,red)
        if tier==0:
            q = p-Y*(b+.28)
            box(q,1.86,.34,h*.78,red)
            for i in signs:
                box(q+X*i*.88,.18,.51,h*.8,gold)
                gem(q+X*i*.25-Y*.21+Z*h*.38,.12,gold)
            box(q+Z*h*.78,2.38,.54,.24,gold)
            for i in range(3):
                box(q-Y*(.46+i*.4),2.74+i*.26,.47,.54-i*.16,stone)
            for i in signs:
                box(q+X*i*1.12-Z*.03,.25,.86,1.21,brass)
                lampion(q+X*i*1.12-Y*.28+Z*1.59,.23)
        rise = w*.51
        roof(p+Z*h,w,d,rise,c)
        p += Z*(h+rise*.53)
        w,d,h = w*.84,d*.84,h*.88
    return p+Z*rise*.47


def base(radius=8.6):
    profile(O,[(-.22,radius+.6),(.38,radius+.3),(.72,radius)],slate,16)
    drum(Z*.69,radius+.2,.18,brass,n=16)
    drum(Z*.87,radius,.16,stone,n=16)
    for i in range(32):
        a,b = [rad(tau*j/32) for j in (i,i+1)]
        for r in (radius-.41,radius-1.11):
            rod(a*r+Z*1.04,b*r+Z*1.04,.086,brass)
        m = rad(tau*(i+.5)/32)
        loft([[Z*1.055+m*(radius-.43), Z*1.055+b*(radius-.74)],
              [Z*1.055+a*(radius-.74), Z*1.055+m*(radius-1.09)]],jade,False)
    for j in range(5):
        box(-Y*(radius-.55+j*.51),4.3,.57,1.05-j*.2,stone)
    for i in range(24):
        if i in (16,17,18,19):
            continue
        q = rad(tau*i/24)*radius+Z
        v = rad(tau*(i+1)/24)*radius+Z
        drum(q,.18,1.18,slate,.14,6)
        drum(q+Z*1.1,.24,.21,gold,n=6)
        rod(q+Z*.8,v+Z*.8,.11,brass)
        if i%4==0:
            lampion(q+Z*1.68,.28)


def banner(p,h,c):
    c = '214964' if c==blue else 'af4028'
    drum(p,.16,h,brass,.11,6)
    finial(p+Z*h,1.34)
    for i in range(8):
        def hem(t):
            return p+X*(t*2.36)+Y*(.36*sin(t*6))+Z*h
        a,b = hem(i/8),hem((i+1)/8)
        loft([[a,b],[a-Z*(3.6+sin(i*pi/8)),b-Z*(3.6+sin((i+1)*pi/8))]],c,False)
        rod(a,b,.09,gold)
        rod(a-Z*.64,b-Z*.64,.075,gold)
        rod(a-Z*(3.46+sin(i*pi/8)),b-Z*(3.46+sin((i+1)*pi/8)),.067,gold)
    medallion = hem(.5)-Z*2.18-Y*.08
    cord([medallion+X*cos(i*pi/8)*.68+Z*sin(i*pi/8)*.82 for i in range(17)],.067,gold)
    gem(medallion,.265,gold)


def gate(p,w,h):
    for s in signs:
        q = p+X*s*w
        drum(q,.57,h,red,.41)
        drum(q,.79,1.76,slate,.64)
        for z in (1.7,h-1.6,h-.34):
            drum(q+Z*z,.71,.3,gold)
        lampion(q-X*s*.97+Z*(h-2.37),.51)
    box(p+Z*(h-1.56),2.52*w,.72,.44,red)
    for i in range(-7,7):
        a,b = [p+X*w*t*1.38+Z*(h+t**4*1.26) for t in (i/7,(i+1)/7)]
        rod(a,b,.56,jade,n=8)
        rod(a+Z*.48,b+Z*.48,.18,gold)
    gem(p+Z*(h-.61)-Y*.33,.78,brass)


def lotus(p,r,c):
    for j in range(3):
        for i in range(9):
            v = rad(tau*(i+.5*j)/9)
            side = Z.cross(v)
            rows = []
            for t in (.03,.28,.54,.78,1):
                width = .34*sin(t*3.1)
                mid = p+r*(v*((1-j*.21)*t+.12*sin(t*pi))+Z*(.26+j*.33)*t*t)
                rows.append([mid+r*width*(side*s+Z*.32*s*s) for s in (-1,0,1)])
            loft(rows,c,False)
            cord([row[0] for row in rows],.042,gold)
    gem(p+Z*r*.61,r*.29,lamp)


def saber(p,tip):
    axis = (tip-p).normalized()
    side = axis.cross(Y)
    q = p.lerp(tip,.23)
    rod(p,q,.32,wood)
    for i in range(5):
        rod(p.lerp(q,i/5),p.lerp(q,i/5+.066),.36,gold)
    rod(q-side*1.8,q+side*1.8,.29,gold)
    gem(q-Y*.27,.38,pearl)
    rows = []
    for i in range(9):
        t = i/8
        m = q.lerp(tip,t)+side*t**3*1.14
        rows.append([m+v*(1-.98*t**5) for v in (side*.72,Y*.32,-side*.72,-Y*.32)])
    loft(rows,steel)
    cord([row[0] for row in rows],.08,ivory)
    cord([row[3] for row in rows],.058,blue)


def coral(p,h,c):
    spine = [p+Z*h*t+X*sin(t*6)*.65 for t in (0,.23,.47,.68,.85,1)]
    for i,(a,b) in enumerate(zip(spine,spine[1:])):
        rod(a,b,.55-i*.09,c,.45-i*.09)
        if i in (1,2,3):
            s = (-1)**i
            elbow = a+X*s*1.22+Z*.72
            rod(a,elbow,.32,c,.22)
            rod(elbow,elbow+Z*1.56,.23,c,.07)
            gem(elbow+Z*1.55,.19,ivory)
    gem(spine[-1],.32,pearl)


def observatory(p,level):
    apex = hall(p,7.6,6.45,6.3,blue,level)
    center = apex+Z*4
    drum(apex-Z,.84,2,brass,.44)
    halo(center,4.1)
    halo(center,3.8,pi*.42)
    gem(center,1.91,pearl)
    for v in circle(8):
        finial(p+v*7,3.84)
    for s in signs:
        banner(p+X*s*6-Y*4,7,blue)


def arena(p,level):
    drum(p,8.2,1.5,brass,7.8,24)
    drum(p+Z*1.5,7.3,.15,slate,n=24)
    drum(p+Z*1.65,5.6,.12,ivory,n=24)
    for i in range(24):
        v = rad(i*tau/24)
        u = rad((i+1)*tau/24)
        rod(p+v*5.1+Z*1.78,p+u*5.1+Z*1.78,.11,brass)
        rod(p+v*3.86+Z*1.78,p+u*3.86+Z*1.78,.067,red)
    for v in circle(8):
        finial(p+v*7.26+Z*1.6,2.06)
    hall(p+Y*4+Z,7.45,3.3,5,jade,level)
    for s in signs:
        saber(p+X*s*5-Y*1.6+Z,p-X*s*6-Y*1.6+Z*(13 if level==1 else 19))
        for i in range(level):
            banner(p+X*s*7+Y*(1+i*3),9+i*3,rust)


def coral_temple(p,level):
    profile(p,[(0,6.9),(1,6.4),(1.6,5),(4,4.8),(5,6.1)],ivory,16)
    for z,r in ((1,6.5),(4,5.4),(5,6.4)):
        drum(p+Z*z,r,.27,brass,n=16)
    lotus(p+Z*5.25,6.46,pink)
    for i,v in enumerate(circle(10)):
        coral(p+v*6.92,5+(i%3)+level*(2+v.y*2),'cc655e')
    if level==2:
        halo(p+Y*2+Z*10,6.4)
        gem(p+Z*12,1.7,pearl)


def honor(p,level):
    for i in range(14):
        box(p+Y*(i-7),10.7,1.07,.42+i*.38,stone)
        box(p+Y*(i-7),3.7,1.09,.46+i*.38,red)
        for s in signs:
            box(p+X*s*1.93+Y*(i-7),.18,1.09,.5+i*.38,gold)
    gate(p-Y*3+Z*1.6,4.65,8.4)
    gate(p+Y*3+Z*4,5.65,10.6)
    if level==2:
        roof(p+Y*3+Z*15,7.75,4.3,4.4,rust)
        for s in signs:
            banner(p+X*s*7,13,red)
    for s in signs:
        for i in range(3):
            q = p+X*s*4.4+Y*(i*2-6)+Z*(1+i*.78)
            drum(q,.42,2.4,slate,.32)
            lampion(q+Z*2.85,.45)


def grotto(p,level):
    drum(p,8.1,.38,pool,n=24)
    for i,v in enumerate(circle(15)):
        h = (4+level*2+sin(i*3)*2)*(1+v.y*.52)
        q = p+v*5.7
        r = 1.24+.32*sin(i*8)
        loft([[q+u*r for u in circle(5)],
              [q+v+Z*h*.68+u*r*.87 for u in circle(5)],
              [q+v*1.7+Z*h+u*.026 for u in circle(5)]],(ice,blue,pearl)[i%3])
        drum(q,1.34,.73,slate,.91,6)
    center = p+Z*(level*2+3)
    gem(center,2.48,pearl)
    if level==2:
        halo(center,5.3)
        for i in range(28):
            gem(p+rad(i*.42)*3.66+Z*(1+i*.38),.2+i*.006,ice)


def keep(p,level):
    box(p,12.3,10,6,slate)
    for i in (0,2,4,6):
        box(p+Z*i,12.8,10.4,.28,brass)
    gate(p-Y*5,2.36,5)
    hall(p+Z*6+Y,6.66,4.72,4.84,blue,level)
    for s in signs:
        tower(p+X*s*5.42-Y*3.86,2.46,7+level*1.64)
        if level==2:
            banner(p+X*s*6+Y*3,14,blue)


def inn(p):
    hall(p-X*2.18+Y,5.36,5,5.29,rust,2)
    hall(p+X*4.16-Y*1.7,4.16,3.6,4.1,jade)
    for s in signs:
        drum(p+X*s*6-Y*5,.19,7,wood)
        finial(p+X*s*6-Y*5+Z*7,1.2)
    line = [p+X*i*1.5-Y*5+Z*(5+i*i*.125) for i in range(-4,5)]
    cord(line,.085,brass)
    for i,q in enumerate(line):
        lampion(q-Z*.72,.48,flame if i%2 else lamp)
    for i in range(4):
        q = p+X*(3+i%2*1.28)-Y*(4.68+i//2*1.3)
        profile(q,[(0,.47),(.75,.64),(1.5,.47)],wood,10)
        for z in (.26,1.08):
            drum(q+Z*z,.6,.14,brass,n=10)


def forge(p):
    hall(p-X*2.36+Y,5.4,4.94,4.74,slate)
    for i in range(3):
        q = p+X*(3.25+i*.88)+Y*(3.6-i*3.61)
        h = 15-i*3
        profile(q,[(0,2.08),(h*.27,1.73),(h-.8,1.08),(h,1.46)],slate,10)
        for j in range(5):
            z = (h-1)*j/4
            drum(q+Z*z,2.24-j*.22,.48,brass,n=10)
            drum(q+Z*(z+.43),2.27-j*.22,.14,gold,n=10)
        drum(q+Z*h,1.08,.12,flame,n=10)
        for v in circle(6):
            rod(q+v*.78+Z*h,q+v*.42+Z*(h+1.24+v.x*.64),.33,flame,.03)
    furnace = p-X-Y*4.62
    drum(furnace,2.67,1.7,slate,2.14)
    drum(furnace+Z*1.7,2.24,.31,gold)
    drum(furnace+Z*2,1.94,.18,flame)
    for i,v in enumerate(circle(12)):
        rod(furnace+v*1.35+Z*2,furnace+v*.82+Z*(3.4+i%4*.44),.52,lamp,.04)


def garden(p):
    drum(p,8,.33,pool,n=24)
    for i,v in enumerate(circle(15)):
        drum(p+v*6.77+Z*.35,.7,.08,moss,n=9)
        if i%3==0:
            lotus(p+v*6.77+Z*.4,.92,pink)
    lotus(p+Z*.46,5.8,pink)
    halo(p+Y*2.77+Z*6,5.87)
    rng = Random(21)
    root = p-X*5+Y*3
    rod(root,root+Z*5,.69,wood,.37)
    for v in circle(12):
        q = root+v*rng.uniform(1,3.65)+Z*rng.uniform(6,10)
        rod(root+Z*4,q,.22,wood,.04)
        for u in circle(6):
            profile(q+u*1.1, [(-.81,.68),(0,1.32),(.89,.37)],rng.choice([pink,'c65871','f8989c']),6)
    for i in range(5):
        q = p+X*5+Y*(i*2-4)
        drum(q,.64,1.84,stone,.35,6)
        lampion(q+Z*2.3,.46)
        drum(q+Z*3,.83,.49,slate,.14,6)


def bastion(p):
    hall(p+Y,5,5,7.44,jade)
    for i,v in enumerate(circle(12)):
        if i==9:
            continue
        q = p+v*6.31
        drum(q,1.88,4.63,slate,1.64,8)
        drum(q+Z*4.39,1.8,.42,brass,n=8)
        for u in circle(6):
            drum(q+Z*4.8+u*1.36,.41,.76,stone,n=5)
        finial(q+Z*4.8,2.81+i%2)


def pearls(p,level):
    drum(p,8,1,slate,7.58,24)
    drum(p+Z,7.6,.14,pool,n=24)
    for v in circle(6):
        lotus(p+v*5.33+Z*1.14,2.23,'699acc')
    if level==2:
        gate(p+Y*2.84,5.3,11)
        roof(p+Y*2.84+Z*11.54,7.3,3,3.26,blue)
    for i in range(3):
        drum(p+Z*(1.2+i*.54),3.33-i*.66,.54,brass,2.82-i*.66)
    gem(p+Z*(3+level*1.63),2.47,pearl)


def market(p,level):
    for i,v in enumerate(circle(6)):
        q = p+v*6
        drum(q,2.14,1.32,wood,n=8)
        drum(q+Z*1.32,2.33,.23,brass,n=8)
        for u in circle(4):
            drum(q+u*1.75,.14,3.47,red,n=5)
        for j in range(12):
            a,b = [rad(tau*k/12) for k in (j,j+1)]
            c = (red,jade,blue)[i%3] if j%2 else ivory
            loft([[q+d*r+Z*z for d in (a,b)] for r,z in ((2.78,3),(2.78,3.62),(1.3,4.33),(.12,5.6))],c,False)
            drum(q+a*1.65+Z*1.57,.32,.56,(pink,lamp,moss)[j%3],.19,6)
        finial(q+Z*5.5,1.29)
    if level==2:
        hall(p,4.51,4.51,7.44,rust)
        finial(p+Z*9.67,3)


def shipyard(p):
    hall(p-X*4.6,3.43,5.7,4.47,blue)
    q = p+X*2.36
    keel = [q+Y*i+Z*(.36+i*i*.032) for i in range(-7,8)]
    for s in signs:
        rows = [[a+X*s*r*(1-(i-7)**2/51)+Z*z for i,a in enumerate(keel)]
                for r,z in ((.1,0),(2.14,.91),(2.83,2.2),(.01,2.2))]
        loft(rows,wood,False)
        cord(rows[1],.11,brass)
        cord(rows[2],.16,gold)
        for j in range(1,14,2):
            cord([row[j] for row in rows[:3]],.093,brass)
        rod(q+Y*s*6.9+Z*4,q+Z*14,.06,ivory)
    drum(q,.29,15.2,wood,.15)
    banner(q+Z*13,3.92,blue)
    def sail(u,t):
        return q+X*(.48+u*(4.42-1.6*t))+Z*(4.18+t*9.4+u*.88)+Y*(1-u*u)*1.43
    rows = [[sail(i/5,j/6) for i in range(-5,6)] for j in range(7)]
    loft(rows,'af4028',False)
    for r in (.83,1):
        cord([sail(.45*r*cos(tau*i/32),.5+.23*r*sin(tau*i/32))-Y*.09 for i in range(33)],.061,ivory)
    for s in signs:
        cord([sail(s*.24*sin(i*pi/8),.36+i*.035)-Y*.14 for i in range(9)],.083,gold)
    for s in signs:
        for i in range(3):
            crate = p-X*(3.34+i*1.13)+Y*s*5.25
            box(crate,1.08,1.13,1.17,wood)
            for t in signs:
                box(crate+X*t*.32,.12,1.22,1.24,brass)
    for row in rows:
        cord(row,.095,gold)
    for s in signs:
        cord([row[s*5+5] for row in rows],.13,ivory)
    coral(q-Y*6.8+Z*4,3.6,brass)


def reef(p,level):
    hall(p+Y*2.6,6.83,4.27,4.9,jade,level)
    for s in signs:
        for i in range(4):
            q = p+X*s*(3+i*1.41)-Y*(4.88-i*.75)
            h = 3.6+i*1.67+level
            drum(q,1.43,2.4,slate,1.04,8)
            rod(q+Z*2,q+Z*h-Y*1.8-X*s*1.7,1.05,steel,.025,6)
            drum(q+Z*2,1.21,.36,gold,n=8)
        if level==2:
            coral(p+X*s*6+Y*3,11,'c45453')


def lotus_pond(p,level):
    drum(p,8.2,.37,pool,n=24)
    drum(p,4.34,1.68,stone,4.04)
    for v in circle(8):
        drum(p+v*3.86,.34,6.14,red,.25)
        drum(p+v*3.86+Z*5.26,.49,.79,brass)
        if level==2:
            lotus(p+v*6.66+Z*.38,1.97,pink)
    lotus(p+Z*1.72,3.54,pink)
    for i in range(level):
        q = p+Z*(6+i*3)
        r = 6.14-i*2.17
        for j in range(16):
            rows = []
            for t in (0,.18,.44,.73,1):
                rows.append([q+rad(tau*k/16)*r*(1-.98*t)+Z*(3.92*t*t+(k%2)*.7*(1-t)) for k in (j,j+1)])
            loft(rows,moss,False)
            cord([a for a,b in rows],.099,gold)
            cord(rows[0],.14,brass)
    finial(q+Z*3.82,2.15)


def heart(p):
    lotus(p,7.77,jade)
    center = p+Z*9.36
    halo(center,6.4)
    halo(center,5.9,.71)
    gem(center,3.62,pearl)
    for s in signs:
        path = [p+X*s*(5.3+2.55*sin(t*pi))+Z*(t*13.4)+Y*1.4 for t in [i/16 for i in range(17)]]
        for j,(a,b) in enumerate(zip(path,path[1:])):
            rod(a,b,1.07-j*.06,brass,1.01-j*.06,8)
            if j%3==0:
                rod(a,a+X*s*1.38+Z*1.86,.44,gold,.03)
        gem(path[-1],.53,pearl)


def tower(q,r,h):
    drum(q,r,h,slate,r*.86,10)
    for z in (.72,h*.45,h-.32):
        drum(q+Z*z,r*1.03,.37,brass,n=10)
    for v in circle(10):
        rod(q+v*r*.91+Z*(h-2.14),q+v*r*.91+Z*(h-.66),.21,lamp,n=4)
    roof(q+Z*h,r*1.26,r*1.26,r*1.17,blue)


def fort(level):
    h = 2.8+level*1.07
    def rim(i,r=0):
        v = rad(i*tau/96)
        return X*v.x*(97+r)+Y*v.y*(72+r)
    for i in range(96):
        if i in (71,72):
            continue
        for z,r,c in ((-.6,2.4,slate),(1.72,1.93,stone),(h-.52,1.69,brass),(h,1.96,jade)):
            top = {slate:1.72,stone:h-.52,brass:h,jade:h+.36}[c]
            loft([[rim(j,k)+Z*height for j,k in ((i,-r),(i,r),(i+1,r),(i+1,-r))]
                  for height in (z,top)],c,caps=True)
        for z,r,c in ((1.85,2.1,brass),(h-.57,1.98,gold),(h+.24,2.12,brass)):
            rod(rim(i,r)+Z*z,rim(i+1,r)+Z*z,.14,c)
        if level>=2:
            q = rim(i+.5,1.88)
            top = q+Z*(h-.55)
            rod(q-Z*.43,top,.61,slate,.46,8)
            drum(top-Z*.28,.69,.32,brass,n=8)
            if level==3:
                outward = rad(tau*(i+.5)/96)
                pendant = top+outward*.57-Z*1.61
                rod(top,pendant,.07,brass)
                lampion(pendant,.37)
        for t in (0,.5):
            q = rim(i+t,1.24)+Z*(h+.35)
            rod(rim(i+t)+Z*(h+.62),rim(i+t+.5)+Z*(h+.62),.13,gold)
            drum(q,.85,.85,slate,.71,6)
            drum(q+Z*.85,.81,.19,brass,n=6)
        if i%4==0:
            rod(rim(i,2.35),rim(i,1.88)+Z*h,1,slate,.71,8)
        if i%12==0 and level>=2:
            tower(rim(i),3.52,h+3.45)
            if level==3:
                for s in signs:
                    banner(rim(i+s*.72)+Z*h,6,red)
    gate(-Y*72,6.4,h+1.6)
    for j in range(-4,5):
        rod(X*j*1.11-Y*72+Z*1.9,X*j*1.11-Y*72+Z*h,.17,wood)
    for z in (2.18,h-.65):
        box(-Y*72+Z*z,10,.5,.4,brass)
    if level>=2:
        for i in (71,73):
            tower(rim(i),3.26,h+1.77)
    if level==3:
        roof(-Y*72+Z*(h+2.1),8.36,3.73,3.5,jade)
        halo(-Y*73+Z*(h-.52),1.85)
        gem(-Y*73+Z*(h-.52),1.31,pearl)


def shrine(level):
    profile(O,[(-4,9.2),(.56,8.1),(1,8.55),(1.52,7.81)],slate,16)
    drum(Z*1.52,7.97,.41,brass,n=16)
    for i,v in enumerate(circle(10)):
        q = v*7.52+Z*1.86
        h = 4+(1+v.y)*level*2.9
        drum(q,.68,h,jade,.44,8)
        drum(q+Z*(h-.51),.83,.56,gold,n=8)
        gem(q+Z*(h+.48),.63,pearl)
    if level==2:
        halo(Y*4+Z*15,9.18)
        for s in signs:
            coral(X*s*7+Y*2+Z*2,11,brass)


def district(name,level):
    if name=='Fort':
        return fort(level)
    if name=='ForestNest':
        return shrine(level)
    base()
    p = Z*1.04
    if name=='TreantSapplings':
        hall(p+Y*2.4,7.8,4.7,5.52,jade)
        gate(p-Y*4.68,3.46,6.78)
        for s in signs:
            banner(p+X*s*6.9-Y*3,12.5,red)
            saber(p+X*s*4.96-Y*2,p+X*s*4.96-Y*2+Z*9.84)
        return
    single = {'Tavern':inn,'Shipyard':shipyard,'Blacksmith':forge,'SilentGarden':garden,
              'BloomingGrove':bastion,'WoodGuardian':heart}
    if name in single:
        return single[name](p)
    multi = {'MagicGuild':observatory,'TreantArches':arena,'RingOfStones':coral_temple,
             'AvengersGuild':honor,'WoodGuard':grotto,'UnicornGlade':keep,
             'MysticPond':pearls,'MarketPlace':market,'FaerieTree':reef,'HighCabins':lotus_pond}
    multi[name](p,level)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
source = (ROOT/'game/src/Town/SanctuaryCity.cs').read_text()
plots = re.findall(r'new\("(\w+)",(\d+),(-?\d+),(-?\d+),(\d+)\)',re.sub(r'\s+', '', source))
assert len(plots)==17
alternatives = []
for name,count,x,z,rise in plots+[('Fort',3,0,0,0),('ForestNest',2,30,-15,10)]:
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    for level in range(1,int(count)+1):
        model = Model()
        district(name,level)
        obj = model.save(group,f'{name}_{level}',(int(x),-int(z),int(rise)))
        if level<int(count):
            alternatives.append(obj)
        print(obj.name,len(model.faces))
out = ROOT/'game/assets/sanctuary/districts.glb'
bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_normals=True,
                          export_vertex_color='ACTIVE', export_materials='NONE')
for obj in alternatives:
    obj.hide_set(True)
    obj.hide_render = True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
        area.spaces.active.region_3d.view_distance=180
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('sanctuary_districts.blend')), compress=True)
