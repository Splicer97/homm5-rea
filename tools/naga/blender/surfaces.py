"""Generate periodic data textures with Blender's bundled Python and NumPy.

Values are raw linear masks, with no sRGB transform. Keep the import lossless
and mipmapped. These are inputs to the Sanctuary shaders, not colour images.
"""
from pathlib import Path
import struct
import zlib
import numpy as np

OUT = Path(__file__).resolve().parents[3] / 'game/assets/sanctuary'
rng = np.random.default_rng(535)
N = 1024
y, x = np.indices((N,N), dtype=np.float32) / N
tau = 2*np.pi


def save(name, *channels):
    def chunk(tag, data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    data = np.uint8(np.clip(np.stack(channels,-1)*255+.5,0,255))
    raw = b''.join(b'\0'+row.tobytes() for row in data)
    header = struct.pack('>IIBBBBB',N,N,8,2,0,0,0)
    (OUT/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)
                                      +chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))


def smooth(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)


def noise(nx,ny=None,u=x,v=y):
    ny = ny or nx
    grid = rng.uniform(-1,1,(ny,nx)).astype('f')
    a,b = u*nx,v*ny
    i,j = np.floor(a).astype('i'),np.floor(b).astype('i')
    f,g = smooth(a-i),smooth(b-j)
    def row(k):
        return grid[k%ny,i%nx]*(1-f)+grid[k%ny,(i+1)%nx]*f
    return row(j)*(1-g)+row(j+1)*g


def edge(u):
    return .5-abs(u%1-.5)


# Weathering, fractured mineral veins, and dense foliage.
grain = rng.normal(0,.044,x.shape)
cloud = sum(noise(4<<i)*.37**(i*.54) for i in range(8))
warp = .024*cloud
strata = noise(9,24,x+warp,y+warp)+.45*noise(38,93)+.28*noise(135)
vein = smooth((.055-abs(strata+.43*cloud))/.055)
rock = .54+.18*cloud+.19*strata-.23*vein+grain
leaves = noise(37,49)+.57*noise(93,107)+.3*noise(256)
canopy = .43+.17*cloud+.14*leaves+.23*smooth((leaves-.13)*5)+grain
save('weather',rock,.5+cloud*.31,canopy)

# Dressed stone with broken mortar, overlapping glazed tiles, varnished timber.
row = y*12+warp*.45
col = x*7+.5*np.floor(row)+.014*cloud
chip = .021*noise(98)+.016*noise(228)
joint = np.minimum(edge(row),edge(col)*1.7)+chip
tint = rng.uniform(-.11,.11,(12,7))[np.floor(row).astype('i')%12,np.floor(col).astype('i')%7]
brick = (.17+.45*smooth(joint/.09)+.09*np.exp(-((joint-.085)/.034)**2)
         +tint+.13*cloud+grain+.12*strata)
flute = x*12
lip = (y*14+.21*np.cos(tau*flute))%1
tile = (.33+.19*np.cos(tau*flute)+.28*lip+.28*np.exp(-((lip-.91)/.065)**2)
        -.18*smooth((.14-lip)/.09)+.065*cloud+grain*.42)
cut = x+.019*noise(5,3)+.004*noise(18,6)
wood = (.5+.13*np.sin(104*tau*cut)+.16*noise(87,6,cut,y)+.14*noise(34,4)
        -.27*np.exp(-((edge(x*9))/.026)**2)+grain*.6)
save('craft',brick,tile,wood)

# Periodic short waves. RG = horizontal slopes, B = turbulent foam.
swell = noise(6,12)*.41+noise(17,35)*.24+noise(36,80)*.14+noise(81,160)*.055
waves = np.sin(tau*(y*19+swell*.9))*.13+swell
def slope(axis, scale):
    return .5+(np.roll(waves,1,axis)-np.roll(waves,-1,axis))*scale
save('currents',slope(1,5),slope(0,2.7),.49+.26*noise(21,46)+.21*noise(56,83)+.14*noise(145))
