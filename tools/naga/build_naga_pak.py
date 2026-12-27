#!/usr/bin/env python3
"""Build the Crown of the Deep Naga faction pak from the Sanctuary mod (new faction TOWN_NAGA,
leaving Sylvan / TOWN_PRESERVE untouched).

Inputs (outside the repo, see the README in this folder):
  --stock   the Steam/GOG ToTE Data folder (data.pak, texts.pak)
  --mod     Sanctuary_mod.pak extracted from Sanktuarium.exe
  --alt     [Sanctuary]T2&T3alt.pak (optional)
  --eng     Sanktuarium ENG.pak (optional, English texts)
Output:
  mods/CrownOfTheDeep-Naga-01.pak, -02.pak, ... (parts under GitHub's 100 MB limit;
  H5Reborn mounts all of them as overlays)
"""
import honor
import sanctuary
import pak_parts
import argparse, io, os, re, zipfile

CREATURE_MAP = {
    'CREATURE_PIXIE': 'CREATURE_NAGA_PIXIE',
    'CREATURE_SPRITE': 'CREATURE_NAGA_SPRITE',
    'CREATURE_DRYAD': 'CREATURE_NAGA_DRYAD',
    'CREATURE_BLADE_JUGGLER': 'CREATURE_NAGA_BLADE_JUGGLER',
    'CREATURE_WAR_DANCER': 'CREATURE_NAGA_WAR_DANCER',
    'CREATURE_BLADE_SINGER': 'CREATURE_NAGA_BLADE_SINGER',
    'CREATURE_WOOD_ELF': 'CREATURE_NAGA_WOOD_ELF',
    'CREATURE_GRAND_ELF': 'CREATURE_NAGA_GRAND_ELF',
    'CREATURE_SHARP_SHOOTER': 'CREATURE_NAGA_SHARP_SHOOTER',
    'CREATURE_DRUID': 'CREATURE_NAGA_DRUID',
    'CREATURE_DRUID_ELDER': 'CREATURE_NAGA_DRUID_ELDER',
    'CREATURE_HIGH_DRUID': 'CREATURE_NAGA_HIGH_DRUID',
    'CREATURE_UNICORN': 'CREATURE_NAGA_UNICORN',
    'CREATURE_WAR_UNICORN': 'CREATURE_NAGA_WAR_UNICORN',
    'CREATURE_WHITE_UNICORN': 'CREATURE_NAGA_WHITE_UNICORN',
    'CREATURE_TREANT': 'CREATURE_NAGA_TREANT',
    'CREATURE_TREANT_GUARDIAN': 'CREATURE_NAGA_TREANT_GUARDIAN',
    'CREATURE_ANGER_TREANT': 'CREATURE_NAGA_ANGER_TREANT',
    'CREATURE_GREEN_DRAGON': 'CREATURE_NAGA_GREEN_DRAGON',
    'CREATURE_GOLD_DRAGON': 'CREATURE_NAGA_GOLD_DRAGON',
    'CREATURE_RAINBOW_DRAGON': 'CREATURE_NAGA_RAINBOW_DRAGON',
}
CREATURE_RE = re.compile(r'\b(' + '|'.join(sorted(CREATURE_MAP, key=len, reverse=True)) + r')\b')
TOWN_PRESERVE_DIR = 'GameMechanics/Creature/Creatures/Preserve/'
TOWN_NAGA_DIR = 'GameMechanics/Creature/Creatures/Naga/'
BLD_PRESERVE = 'GameMechanics/TownBuildingSharedStats/Preserve/'
BLD_NAGA = 'GameMechanics/TownBuildingSharedStats/Naga/'
# Crown of the Deep: two Sanctuary hero classes instead of the Preserve Ranger every hero inherited.
NAGA_HERO_CLASSES = {
    'NagaDiraya': 'HERO_CLASS_TIDEWARDEN', 'NagaElleshar': 'HERO_CLASS_TIDEWARDEN',
    'NagaGillion': 'HERO_CLASS_TIDEWARDEN', 'NagaMetlirn': 'HERO_CLASS_TIDEWARDEN',
    'NagaNadaur': 'HERO_CLASS_TIDEWARDEN',
    'NagaHeam': 'HERO_CLASS_WAVESINGER', 'NagaIldar': 'HERO_CLASS_WAVESINGER',
    'NagaItil': 'HERO_CLASS_WAVESINGER', 'NagaLinaas': 'HERO_CLASS_WAVESINGER',
    'NagaOssir': 'HERO_CLASS_WAVESINGER',
}
NAGA_CLASS_SKILLS = {
    'HERO_CLASS_TIDEWARDEN': [('HERO_SKILL_DEPTHS_HUNTER', 10), ('HERO_SKILL_DEFENCE', 15), ('HERO_SKILL_OFFENCE', 12),
        ('HERO_SKILL_LEADERSHIP', 10), ('HERO_SKILL_LOGISTICS', 10), ('HERO_SKILL_LUCK', 10), ('HERO_SKILL_LEARNING', 8),
        ('HERO_SKILL_WAR_MACHINES', 8), ('HERO_SKILL_LIGHT_MAGIC', 6), ('HERO_SKILL_DESTRUCTIVE_MAGIC', 5),
        ('HERO_SKILL_SORCERY', 3), ('HERO_SKILL_SUMMONING_MAGIC', 3)],
    'HERO_CLASS_WAVESINGER': [('HERO_SKILL_DEPTHS_HUNTER', 10), ('HERO_SKILL_SUMMONING_MAGIC', 15), ('HERO_SKILL_SORCERY', 12),
        ('HERO_SKILL_LEARNING', 12), ('HERO_SKILL_LIGHT_MAGIC', 10), ('HERO_SKILL_DESTRUCTIVE_MAGIC', 10),
        ('HERO_SKILL_DEFENCE', 10), ('HERO_SKILL_LOGISTICS', 8), ('HERO_SKILL_LUCK', 5), ('HERO_SKILL_OFFENCE', 4),
        ('HERO_SKILL_WAR_MACHINES', 2), ('HERO_SKILL_DARK_MAGIC', 2)],
}
NAGA_CLASS_ATTRS = {'HERO_CLASS_TIDEWARDEN': (30, 40, 10, 20), 'HERO_CLASS_WAVESINGER': (10, 25, 35, 30)}
NAGA_CLASS_NAMES = {
    'HERO_CLASS_TIDEWARDEN': ('HeroClass/HeroClassTideWarden.txt', 'Tide Warden'),
    'HERO_CLASS_WAVESINGER': ('HeroClass/HeroClassWavesinger.txt', 'Wavesinger'),
}


def naga_hero_class_xdb(stock_xdb):
    def item(cid):
        name_file, _ = NAGA_CLASS_NAMES[cid]
        probs = ''.join('\n\t\t\t\t\t<Item>\n\t\t\t\t\t\t<SkillID>%s</SkillID>\n\t\t\t\t\t\t<Prob>%d</Prob>\n\t\t\t\t\t</Item>' % (s, p)
                        for s, p in NAGA_CLASS_SKILLS[cid])
        o, d, sp, k = NAGA_CLASS_ATTRS[cid]
        return ('\n\t\t<Item>\n\t\t\t<ID>%s</ID>\n\t\t\t<obj>\n'
                '\t\t\t\t<NameFileRef href="%s"/>\n'
                '\t\t\t\t<SkillsProbs>%s\n\t\t\t\t</SkillsProbs>\n'
                '\t\t\t\t<AttributeProbs>\n\t\t\t\t\t<OffenceProb>%d</OffenceProb>\n'
                '\t\t\t\t\t<DefenceProb>%d</DefenceProb>\n\t\t\t\t\t<SpellpowerProb>%d</SpellpowerProb>\n'
                '\t\t\t\t\t<KnowledgeProb>%d</KnowledgeProb>\n\t\t\t\t</AttributeProbs>\n'
                '\t\t\t\t<PreferredSpellsFromSpellShop/>\n\t\t\t</obj>\n\t\t</Item>' % (cid, name_file, probs, o, d, sp, k))
    if 'HERO_CLASS_TIDEWARDEN' not in stock_xdb:
        stock_xdb = stock_xdb.replace('</objects>', item('HERO_CLASS_TIDEWARDEN') + item('HERO_CLASS_WAVESINGER') + '\n\t</objects>')
    return stock_xdb


NAGA_DEPTHS_HUNTER = honor.SKILL


def naga_skills_xdb(stock_xdb):
    if NAGA_DEPTHS_HUNTER in stock_xdb:
        return stock_xdb
    item = extract_item(stock_xdb, '<ID>HERO_SKILL_AVENGER</ID>')
    item = item.replace('<ID>HERO_SKILL_AVENGER</ID>', f'<ID>{NAGA_DEPTHS_HUNTER}</ID>', 1)
    item = item.replace('/Text/Game/Skills/Unique/Avenger/', '/Text/Game/Skills/Unique/DepthsHunter/')
    item = item.replace('<HeroClass>HERO_CLASS_RANGER</HeroClass>', '<HeroClass>HERO_CLASS_TIDEWARDEN</HeroClass>')
    item = honor.icon_refs(item, (None, *honor.RANKS))
    return stock_xdb.replace('</objects>', item + '\n' + honor.perk_rows(stock_xdb, extract_item) + '\n\t</objects>')


def repair_xdb(data):
    """Fix malformed XML in a few mod files (the original parser tolerated it, System.Xml does not)."""
    if not data.lstrip().startswith(b'<?xml'): return data
    try:
        import xml.etree.ElementTree as ET
        ET.fromstring(data.decode('utf-8'))
        return data
    except Exception:
        pass
    try:
        import xml.etree.ElementTree as ET
        s = data.decode('utf-8')
        s = re.sub(r'<([A-Za-z0-9_:.-]+)"/>', r'<\1/>', s)   # <Effect"/> -> <Effect/>
        if '</Models>' not in s and '<WindAffected>' in s:
            s = s.replace('<WindAffected>', '</Models>\n\t<WindAffected>', 1)
        ET.fromstring(s)
        return s.encode('utf-8')
    except Exception:
        return data


def fix_dds_model_alpha(data):
    """The Sanctuary mod's creature/hero textures were converted as DXT5/DXT3 with an empty alpha channel:
    the RGB is there but every texel has alpha 0, so H5Reborn's AM_ALPHA_TEST materials draw them invisible.
    Make the coloured texels opaque (alpha 255) and write the corrected texture as uncompressed RGBA8 DDS."""
    if len(data) < 128 or data[:4] != b'DDS ': return data
    import struct
    h, w = struct.unpack_from('<II', data, 12)
    fourcc = data[84:88]
    if fourcc not in (b'DXT5', b'DXT3'): return data
    bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4)
    block = 16
    if 128 + bw * bh * block > len(data): return data
    out = bytearray(w * h * 4)
    modified = 0
    def c565(v):
        r = (v >> 11) & 31; g = (v >> 5) & 63; b = v & 31
        return ((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2))
    for by in range(bh):
        for bx in range(bw):
            o = 128 + (by * bw + bx) * block
            b = data[o:o + block]
            if fourcc == b'DXT5':
                a0, a1 = b[0], b[1]
                if a0 > a1:
                    tab = [a0, a1] + [((6 - i) * a0 + (i + 1) * a1) // 7 for i in range(6)]
                else:
                    tab = [a0, a1] + [((4 - i) * a0 + (i + 1) * a1) // 5 for i in range(4)] + [0, 255]
                bits = int.from_bytes(b[2:8], 'little')
                alphas = [(bits >> (3 * i)) & 7 for i in range(16)]
                alphas = [tab[x] for x in alphas]
            else:
                alphas = [((b[i // 2] >> (4 * (i % 2))) & 0xF) * 17 for i in range(16)]
            c0, c1 = struct.unpack_from('<HH', b, 8)
            r0, g0, b0 = c565(c0); r1, g1, b1 = c565(c1)
            pal = [(r0, g0, b0, alphas[0]), (r1, g1, b1, alphas[0])]
            if c0 > c1:
                cols = [c565(c0), c565(c1),
                        tuple((2 * a + b_) // 3 for a, b_ in zip(c565(c0), c565(c1))),
                        tuple((a + 2 * b_) // 3 for a, b_ in zip(c565(c0), c565(c1)))]
            else:
                cols = [c565(c0), c565(c1),
                        tuple((a + b_) // 2 for a, b_ in zip(c565(c0), c565(c1))), (0, 0, 0)]
            idx = int.from_bytes(b[12:16], 'little')
            for i in range(16):
                px, py = bx * 4 + (i % 4), by * 4 + (i // 4)
                if px >= w or py >= h: continue
                ci = (idx >> (2 * i)) & 3
                r, g, bl = cols[ci]
                a = alphas[i]
                if a == 0 and (r or g or bl):
                    a = 255; modified += 1
                p = (py * w + px) * 4
                # The DDS masks below are the standard BGRA layout: memory order is blue, green, red, alpha.
                out[p:p + 4] = bytes((bl, g, r, a))
    if modified < 16: return data
    return dds_rgba8_bytes(w, h, out)


def dds_rgba8_bytes(w, h, bgra):
    import struct
    hdr = bytearray(128)
    hdr[0:4] = b'DDS '
    struct.pack_into('<I', hdr, 4, 124)
    struct.pack_into('<I', hdr, 8, 0x1007)
    struct.pack_into('<I', hdr, 12, h)
    struct.pack_into('<I', hdr, 16, w)
    struct.pack_into('<I', hdr, 20, w * 4)
    struct.pack_into('<I', hdr, 28, 1)
    struct.pack_into('<I', hdr, 76, 32)
    struct.pack_into('<I', hdr, 80, 0x41)
    struct.pack_into('<I', hdr, 88, 32)
    struct.pack_into('<I', hdr, 92, 0x00ff0000)
    struct.pack_into('<I', hdr, 96, 0x0000ff00)
    struct.pack_into('<I', hdr, 100, 0x000000ff)
    struct.pack_into('<I', hdr, 104, 0xff000000)
    struct.pack_into('<I', hdr, 108, 0x1000)
    return bytes(hdr) + bytes(bgra)


def opaque_nonzero_dds_alpha(data):
    """Make every non-transparent texel of an uncompressed BGRA8 DDS opaque, keeping alpha-0 cutouts."""
    if len(data) < 128 or data[:4] != b'DDS ' or data[84:88] != b'\x00\x00\x00\x00': return data
    import struct
    h, w = struct.unpack_from('<II', data, 12)
    end = 128 + w * h * 4
    if w <= 0 or h <= 0 or len(data) < end: return data
    out = bytearray(data)
    for p in range(128, end, 4):
        if out[p + 3]: out[p + 3] = 255
    return bytes(out)


def upscale_dds_2x(data):
    """Scale an uncompressed 32-bit BGRA DDS (the mod's 64x64 town icons) to 128x128 for the kingdom overview."""
    import struct
    if len(data) < 128 or data[:4] != b'DDS ': return None
    h, w = struct.unpack_from('<II', data, 12)
    if w <= 0 or h <= 0 or len(data) < 128 + w * h * 4: return None
    src = data[128:128 + w * h * 4]
    nw, nh = w * 2, h * 2
    out = bytearray(nw * nh * 4)
    def sample(x, y, c):
        x = 0 if x < 0 else w - 1 if x >= w else x
        y = 0 if y < 0 else h - 1 if y >= h else y
        return src[(y * w + x) * 4 + c]
    for y in range(nh):
        sy = (y + 0.5) * 0.5 - 0.5
        y0 = int(sy // 1); fy = sy - y0
        if fy < 0: y0 -= 1; fy += 1
        y1 = y0 + 1
        for x in range(nw):
            sx = (x + 0.5) * 0.5 - 0.5
            x0 = int(sx // 1); fx = sx - x0
            if fx < 0: x0 -= 1; fx += 1
            x1 = x0 + 1
            w00 = (1 - fx) * (1 - fy); w10 = fx * (1 - fy); w01 = (1 - fx) * fy; w11 = fx * fy
            o = (y * nw + x) * 4
            for c in range(4):
                v = sample(x0, y0, c) * w00 + sample(x1, y0, c) * w10 + sample(x0, y1, c) * w01 + sample(x1, y1, c) * w11
                out[o + c] = max(0, min(255, int(v + 0.5)))
    return dds_rgba8_bytes(nw, nh, out)


def texture_xdb(dest_name, src_name, width, height, template):
    s = template
    s = re.sub(r'<SrcName href="[^"]*"/>', f'<SrcName href="{src_name}"/>', s)
    s = re.sub(r'<DestName href="[^"]*"/>', f'<DestName href="{dest_name}"/>', s)
    s = re.sub(r'<Width>\d+</Width>', f'<Width>{width}</Width>', s)
    s = re.sub(r'<Height>\d+</Height>', f'<Height>{height}</Height>', s)
    return s.encode('utf-8')

def is_model_texture(name):
    low = name.lower()
    if not low.endswith('.dds'): return False
    if any(k in low for k in ('/effects/', '/animset/', '/icon_and_text/', '/particles/', '/textures/')): return False
    if name.startswith('new_creatures/sanctuary/'):
        return '/icon_and_text/' not in low
    if name.startswith('Characters/Heroes/Sanktuarium/'):
        return True
    if name.startswith('Characters/Creatures/Sanctuary/') or name.startswith('Characters/Creatures/Sanktuary/'):
        return True
    if name.startswith('new_buildings/sanctuary/'):
        return True
    return False

def patch_creatures(s: str) -> str:
    s = CREATURE_RE.sub(lambda m: CREATURE_MAP[m.group(1)], s)
    return s.replace('TOWN_PRESERVE', 'TOWN_NAGA')


def extract_item(text, marker):
    """Extract the whole <Item>...</Item> block containing marker, balancing nested <Item> tags."""
    i = text.index(marker)
    start = text.rfind('<Item>', 0, i)
    pos = start
    depth = 0
    while True:
        o = text.find('<Item>', pos)
        c = text.find('</Item>', pos)
        if c < 0: raise ValueError('unbalanced Item')
        if o >= 0 and o < c:
            depth += 1; pos = o + len('<Item>')
        else:
            depth -= 1; pos = c + len('</Item>')
            if depth == 0:
                return text[start:pos]

def patch_generic(s: str) -> str:
    # building stats, hero/creature XML: old creature ids -> Naga ids, town -> Naga, paths Preserve -> Naga
    s = patch_creatures(s)
    s = s.replace('/Text/Game/TownBuildings/Preserve/', '/Text/Game/TownBuildings/Naga/')
    s = s.replace('/UI/TownHall/preserve/', '/UI/TownHall/naga/')
    s = s.replace('/Text/Game/Heroes/Persons/Preserve/', '/Text/Game/Heroes/Persons/Naga/')
    s = s.replace('/Text/Game/Heroes/Specializations/Preserve/', '/Text/Game/Heroes/Specializations/Naga/')
    s = s.replace('/Textures/HeroScreen/Specializations/Preserve/', '/Textures/HeroScreen/Specializations/Naga/')
    s = s.replace('/Textures/Icons/Heroes/Preserve/', '/Textures/Icons/Heroes/Naga/')
    s = s.replace('/GameMechanics/TownBuildingSharedStats/Preserve/', '/' + BLD_NAGA)
    return s

STOCK_DIR = ''

def zlib_zip(name, entry, zs_data):
    """Read an entry from a2p1-data.pak if present, else from data.pak."""
    p = os.path.join(STOCK_DIR, name)
    if os.path.exists(p):
        z = zipfile.ZipFile(p)
        try: return z.read(entry).decode('utf-8')
        except KeyError: pass
    return zs_data.read(entry).decode('utf-8')


def lotus_markers(schemes_xml):
    """Add the ninth faction after the stock fallback slot (8). Reuse the installed
    sign rig and capture glow, with our own emblem for both the mesh and particles."""
    from pathlib import Path
    palette = dict(RED='02Red', BLUE='07Blue', GREEN='05Green', YELLOW='04Yellow',
                   ORANGE='03Orange', TEAL='06Azure', PURPLE='08Violet', BROWN='01Brown')
    root = 'Effects/_(Effect)/Buildings/Capture/Sanctuary/'
    entries = {}
    def sign(folder, icon, colour):
        glow = palette[colour]
        base = folder + colour
        entries[base + '.dds'] = (Path(__file__).parent / 'icons' / f'{icon}_{colour}.dds').read_bytes()
        entries[base + '.xdb'] = f'''<Texture><DestName href="{colour}.dds"/>
<ConversionType>CONVERT_ORDINARY</ConversionType><Width>128</Width><Height>128</Height></Texture>'''.encode()
        entries[base + '-effect.xdb'] = f'''<Effect>
<Instances><Item href="#n:inline(ParticleInstance)"><ParticleInstance>
<Particle href="/Effects/_(Particle)/Buildings/Capture/Possession.xdb#xpointer(/Particle)"/>
<EndCycle>2</EndCycle><CycleCount>0</CycleCount>
<Textures>{'<Item/>' * 9}<Item href="{colour}.xdb#xpointer(/Texture)"/><Item/>
<Item href="/Textures/Effects/BuildingsCapture/Glow/{glow}.xdb#xpointer(/Texture)"/></Textures>
</ParticleInstance></Item></Instances>
<Models><Item href="#n:inline(ModelInstance)"><ModelInstance>
<Model href="{colour}-model.xdb#xpointer(/Model)"/>
<SkelAnim href="/_(BasicSkelAnim)/Buildings/Capture/Sign.(BasicSkelAnim).xdb#xpointer(/BasicSkelAnim)"/>
<CycleCount>0</CycleCount></ModelInstance></Item></Models><Duration>2.5</Duration></Effect>'''.encode()
        entries[base + '-model.xdb'] = f'''<Model>
<Materials><Item href="#n:inline(Material)"><Material>
<Texture href="{colour}.xdb#xpointer(/Texture)"/><LightingMode>L_SELFILLUM</LightingMode>
<Effect>M_GENERIC</Effect><AlphaMode>AM_TRANSPARENT</AlphaMode></Material></Item></Materials>
<Skeleton href="/_(Model)/Effects/Buildings/Capture/Academy/02Red-skel.xdb#xpointer(/Skeleton)"/>
<Geometry href="/_(Model)/Effects/Buildings/Capture/Academy/02Red-geom.xdb#xpointer(/Geometry)"/></Model>'''.encode()

    for colour in palette:
        sign(root, 'Lotus', colour)
    # Stock PCOLOR_TEAL points both Haven and Sylvan to the Haven cross.
    sylvan = 'Effects/_(Effect)/Buildings/Capture/Sylvan/'
    sign(sylvan, 'Sylvan', 'TEAL')

    def add_scheme(match):
        block, colour = match.group(0), match.group(1)
        if colour not in palette:
            return block
        end = block.index('</schemes>')
        items = re.findall(r'<Item>.*?</Item>', block[block.index('<schemes>'):end], re.S)
        if len(items) != 9:
            raise ValueError(f'Unexpected scheme count for {colour}: {len(items)}')
        banner = re.sub(r'<PossesionMarker href="[^"]*"', f'<PossesionMarker href="/{root}{colour}-effect.xdb#xpointer(/Effect)"', items[1])
        if colour == 'TEAL':
            tree = items[1].replace('Buildings/Capture/Haven/06Azure.xdb', 'Buildings/Capture/Sylvan/TEAL-effect.xdb')
            block = block[:end].replace(items[1], tree, 1) + block[end:]
            end = block.index('</schemes>')
        return block[:end] + '\n\t\t\t\t\t' + banner + '\n\t\t\t\t' + block[end:]

    schemes_xml = re.sub(r'<ID>PCOLOR_([A-Z]+)</ID>.*?</obj>', add_scheme, schemes_xml, flags=re.S)
    entries['UI/RefTables/PlayerColourSchemes.xdb'] = schemes_xml.encode()
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock', required=True)
    ap.add_argument('--mod', required=True)
    ap.add_argument('--alt')
    ap.add_argument('--eng')
    ap.add_argument('--out', default='game/mods/CrownOfTheDeep-Naga.pak',
                    help='output base path; parts are written next to it as <base>-NN.pak')
    a = ap.parse_args()

    global STOCK_DIR
    STOCK_DIR = a.stock
    zs_data = zipfile.ZipFile(os.path.join(a.stock, 'data.pak'))
    zs_text = zipfile.ZipFile(os.path.join(a.stock, 'texts.pak'))
    stock_data = {n.lower() for n in zs_data.namelist()}
    stock_text = {n.lower() for n in zs_text.namelist()}
    zmod = zipfile.ZipFile(a.mod)
    zalt = zipfile.ZipFile(a.alt) if a.alt else None
    zeng = zipfile.ZipFile(a.eng) if a.eng else None

    out = {}
    def add(name, data):
        out[name] = data

    # Layered view of the mod: mod pak, then alt overrides, then eng text overrides.
    mod_layers = [zmod] + ([zalt] if zalt else [])
    def mod_get(name):
        for z in reversed(mod_layers):
            try: return z.read(name)
            except KeyError: pass
        return None
    def text_get(name):
        # eng patch is the English translation of the mod's Polish texts
        if zeng:
            try: return zeng.read(name)
            except KeyError: pass
        try: return zmod.read(name)
        except KeyError: return None

    # ---- 1. generic new assets from the mod + alt patch (paths the stock game does not have)
    skip_prefixes = (
        'Text/', 'new_creatures/sanctuary/',  # texts handled below (but new_creatures assets outside icon_and_text are copied)
    )
    for z in mod_layers:
        for info in z.infolist():
            n = info.filename
            if n.endswith('/'): continue
            low = n.lower()
            if low in stock_data: continue  # stock overrides: handled below / skipped on purpose
            if n.startswith('Text/') or n.startswith('GameMechanics/RefTables/') or n.startswith('UI/TownBuildNew/BuildingsHolder/'):
                continue
            data = z.read(info)
            if n.lower().endswith('.xdb'): data = repair_xdb(data)
            add(n, data)

    # ---- 2. creatures: 21 Naga creatures under new ids and paths
    creatures_xdb = zs_data.read('GameMechanics/RefTables/Creatures.xdb').decode('utf-8')
    new_items = []
    for m in re.finditer(r'<Item>\s*<ID>(CREATURE_[^<]+)</ID>\s*<Obj href="([^"]+)"', creatures_xdb):
        old_id, href = m.group(1), m.group(2)
        if old_id not in CREATURE_MAP: continue
        src_path = href.split('#')[0].lstrip('/')
        raw = mod_get(src_path)
        if raw is None:
            raise SystemExit(f'creature source missing in mod: {src_path}')
        dest = TOWN_NAGA_DIR + src_path[len(TOWN_PRESERVE_DIR):]
        add(dest, patch_creatures(raw.decode('utf-8')).encode('utf-8'))
        new_items.append((CREATURE_MAP[old_id], dest))
    creatures_xdb = creatures_xdb.replace('</objects>', ''.join(
        f'\n\t\t<Item>\n\t\t\t<ID>{cid}</ID>\n\t\t\t<Obj href="/{path}#xpointer(/Creature)"/>\n\t\t</Item>'
        for cid, path in new_items) + '\n\t</objects>')
    add('GameMechanics/RefTables/Creatures.xdb', creatures_xdb.encode('utf-8'))

    # ---- 3. town building stats + town shared
    for z in [zmod]:
        for info in z.infolist():
            n = info.filename
            if not n.startswith(BLD_PRESERVE): continue
            dest = BLD_NAGA + n[len(BLD_PRESERVE):]
            add(dest, patch_generic(z.read(info).decode('utf-8')).encode('utf-8'))
    raw = zmod.read('MapObjects/Preserve.(AdvMapTownShared).xdb').decode('utf-8')
    raw = raw.replace('<Type>TOWN_PRESERVE</Type>', '<Type>TOWN_NAGA</Type>')
    raw = raw.replace('/Text/Game/Towns/Haven/Name.txt', '/Text/Game/Towns/Naga/Name.txt')
    raw = raw.replace('Preserve/Icon55x55', 'Naga/Icon55x55').replace('Preserve/IconWithFort55x55', 'Naga/IconWithFort55x55')
    # The Sanctuary mod left the AdvMapTownExterior <Model/> empty and wrapped the map model in an Effect
    # (MapObjects/sanctuary_fort.(Effect).xdb) instead. H5Reborn draws the exterior's <Model> directly.
    def exterior_model(m):
        return m.group(0).replace('<Model/>', '<Model href="/_(Model)/sanctuary_fort.xdb#xpointer(/Model)"/>')
    raw = re.sub(r'<AdvMapTownExterior.*?</AdvMapTownExterior>', exterior_model, raw, flags=re.S)
    raw = patch_generic(raw)
    add('MapObjects/Naga.(AdvMapTownShared).xdb', raw.encode('utf-8'))
    # TOWN_ANY shared group: append the Naga town shared
    anyx = zs_data.read('MapObjects/_(AdvMapSharedGroup)/Towns/any.xdb').decode('utf-8')
    anyx = anyx.replace('</links>', '\t\t<Item href="/MapObjects/Naga.(AdvMapTownShared).xdb#xpointer(/AdvMapTownShared)"/>\n\t</links>')
    add('MapObjects/_(AdvMapSharedGroup)/Towns/any.xdb', anyx.encode('utf-8'))
    # non-hero map objects of Preserve go to Naga (icons, shared monsters etc.), hero shared files are rewritten below
    for info in zmod.infolist():
        n = info.filename
        if not n.startswith('MapObjects/Preserve/') or n.endswith('/'): continue
        if n.endswith('.(AdvMapHeroShared).xdb'): continue
        add('MapObjects/Naga/' + n[len('MapObjects/Preserve/'):], zmod.read(info))

    # ---- 4. heroes under new ids
    hero_links = []
    for info in zmod.infolist():
        n = info.filename
        if not (n.startswith('MapObjects/Preserve/') and n.endswith('.(AdvMapHeroShared).xdb')): continue
        base = n[len('MapObjects/Preserve/'):-len('.(AdvMapHeroShared).xdb')]
        new_base = 'Naga' + base
        raw = zmod.read(info).decode('utf-8')
        raw = raw.replace('TOWN_PRESERVE', 'TOWN_NAGA')
        raw = re.sub(r'<InternalName>[^<]+</InternalName>', f'<InternalName>{new_base}</InternalName>', raw)
        cls = NAGA_HERO_CLASSES.get(new_base, 'HERO_CLASS_TIDEWARDEN')
        raw = re.sub(r'<Class>[^<]*</Class>', f'<Class>{cls}</Class>', raw)
        raw = raw.replace('<SkillID>HERO_SKILL_AVENGER</SkillID>', f'<SkillID>{NAGA_DEPTHS_HUNTER}</SkillID>')
        raw = patch_generic(raw)
        add(f'MapObjects/Naga/{new_base}.(AdvMapHeroShared).xdb', raw.encode('utf-8'))
        hero_links.append(f'\t\t<Item href="/MapObjects/Naga/{new_base}.(AdvMapHeroShared).xdb#xpointer(/AdvMapHeroShared)"/>')
    anyh = zs_data.read('MapObjects/_(AdvMapSharedGroup)/Heroes/Any.xdb').decode('utf-8')
    anyh = anyh.replace('</links>', '\n'.join(hero_links) + '\n\t</links>')
    add('MapObjects/_(AdvMapSharedGroup)/Heroes/Any.xdb', anyh.encode('utf-8'))
    # Crown of the Deep: two Sanctuary hero classes (Tide Warden / Wavesinger).
    add('GameMechanics/RefTables/HeroClass.xdb',
        naga_hero_class_xdb(zs_data.read('GameMechanics/RefTables/HeroClass.xdb').decode('utf-8')).encode('utf-8'))
    for cid, (rel, en) in NAGA_CLASS_NAMES.items():
        add('GameMechanics/RefTables/' + rel, b'\xff\xfe' + en.encode('utf-16-le'))
    add('GameMechanics/RefTables/Skills.xdb',
        naga_skills_xdb(zs_data.read('GameMechanics/RefTables/Skills.xdb').decode('utf-8')).encode('utf-8'))
    # ---- 5. UI: town build definition, town hall icons, race icon/texts
    raw = zmod.read('UI/TownBuildNew/Towns/preserve.(TownBuildDefinition).xdb')
    add('UI/TownBuildNew/Towns/naga.(TownBuildDefinition).xdb', raw)
    for info in zmod.infolist():
        n = info.filename
        if n.startswith('UI/TownHall/preserve/') and not n.endswith('/'):
            add('UI/TownHall/naga/' + n[len('UI/TownHall/preserve/'):], zmod.read(info))
        if n.startswith('Textures/HeroScreen/Specializations/Preserve/') and not n.endswith('/'):
            add('Textures/HeroScreen/Specializations/Naga/' + n[len('Textures/HeroScreen/Specializations/Preserve/'):], zmod.read(info))
    # race icon: mod overrides Rampart.(Texture), copy as Naga.(Texture)
    dds = zmod.read('Textures/Interface/MPWait/PlayersList/Item/Races/Rampart.(Texture).dds')
    txd = zmod.read('Textures/Interface/MPWait/PlayersList/Item/Races/Rampart.(Texture).xdb').decode('utf-8')
    txd = txd.replace('Rampart.(Texture).dds', 'Naga.(Texture).dds').replace('Rampart.(Texture).xdb', 'Naga.(Texture).xdb')
    add('Textures/Interface/MPWait/PlayersList/Item/Races/Naga.(Texture).dds', dds)
    add('Textures/Interface/MPWait/PlayersList/Item/Races/Naga.(Texture).xdb', txd.encode('utf-8'))
    # related textures/texts tables get the Naga entry
    rt = zs_data.read('UI/MPWait/PlayersList/Item/Races.(WindowRelatedTextures).xdb').decode('utf-8')
    rt = rt.replace('</textures>',
        '\t\t<Item>\n\t\t\t<TextureName>race_naga</TextureName>\n'
        '\t\t\t<Texture href="/Textures/Interface/MPWait/PlayersList/Item/Races/Naga.(Texture).xdb#xpointer(/Texture)"/>\n'
        '\t\t</Item>\n\t</textures>')
    add('UI/MPWait/PlayersList/Item/Races.(WindowRelatedTextures).xdb', rt.encode('utf-8'))
    rx = zs_data.read('UI/MPWait/PlayersList/Item/Races.(WindowRelatedTexts).xdb').decode('utf-8')
    rx = rx.replace('</texts>',
        '\t\t<Item>\n\t\t\t<TextName>race_naga</TextName>\n\t\t\t<text href="race_naga.txt"/>\n\t\t</Item>\n'
        '\t\t<Item>\n\t\t\t<TextName>race_tooltip_naga</TextName>\n\t\t\t<text href="race_tooltip_naga.txt"/>\n\t\t</Item>\n\t</texts>')
    add('UI/MPWait/PlayersList/Item/Races.(WindowRelatedTexts).xdb', rx.encode('utf-8'))
    add('UI/MPWait/PlayersList/Item/race_naga.txt', b'Sanctuary')
    add('UI/MPWait/PlayersList/Item/race_tooltip_naga.txt', b'Sanctuary')

    # ---- 6. TownTypesInfo.xdb: append TOWN_NAGA entry cloned from TOWN_PRESERVE
    tti = zs_data.read('GameMechanics/RefTables/TownTypesInfo.xdb').decode('utf-8')
    if '<ID>TOWN_PRESERVE</ID>' not in tti: raise SystemExit('TOWN_PRESERVE not in TownTypesInfo.xdb')
    naga_item = extract_item(tti, '<ID>TOWN_PRESERVE</ID>').replace('<ID>TOWN_PRESERVE</ID>', '<ID>TOWN_NAGA</ID>')
    naga_item = naga_item.replace('/Text/Game/Towns/Types/preserve.txt', '/Text/Game/Towns/Types/naga.txt')
    naga_item = naga_item.replace('/Text/Game/TownBuildings/Preserve/', '/Text/Game/TownBuildings/Naga/')
    naga_item = naga_item.replace('<NeutralCreature>CREATURE_PIXIE</NeutralCreature>', '<NeutralCreature>CREATURE_NAGA_PIXIE</NeutralCreature>')
    # Naga kingdom-overview / town-info icons: upscale the mod's own 64x64 Sanctuary town icons to the 128x128
    # stock size (level 1/2 without fort, 3/4 with fort) instead of showing Sylvan's castles.
    for i in range(1, 5):
        naga_item = naga_item.replace(f'TownsIcons/Sylvan_{i}.(Texture).xdb', f'TownsIcons/Naga_{i}.(Texture).xdb')
    tti = tti.replace('</objects>', naga_item + '\n\t</objects>')
    add('GameMechanics/RefTables/TownTypesInfo.xdb', tti.encode('utf-8'))
    icon_plain = zmod.read('MapObjects/Preserve/Icon55x55.(Texture).dds')
    icon_fort = zmod.read('MapObjects/Preserve/IconWithFort55x55.(Texture).dds')
    icon_tpl = zs_data.read('UI/MissionObjectives/KingdomOverview/TownsIcons/Sylvan_1.(Texture).xdb').decode('utf-8')
    for i in (1, 2, 3, 4):
        scaled = upscale_dds_2x(icon_fort if i >= 3 else icon_plain)
        if scaled is None: raise SystemExit('cannot scale Naga town icon')
        base = f'UI/MissionObjectives/KingdomOverview/TownsIcons/Naga_{i}.(Texture)'
        add(base + '.dds', scaled)
        add(base + '.xdb', texture_xdb(f'Naga_{i}.(Texture).dds', f'/UI/MissionObjectives/KingdomOverview/Naga_{i}.tga', 128, 128, icon_tpl))

    # ---- 6b. player colour schemes and the Sanctuary possession marker
    out.update(lotus_markers(zs_data.read('UI/RefTables/PlayerColourSchemes.xdb').decode('utf-8')))

    # ---- 7. race music: new descriptors + TableRaceMusic entry
    music_map = {
        'Sounds/_(Music)/Towns/Sylvan.(Music).xdb': 'Sounds/_(Music)/Towns/Naga.(Music).xdb',
        'Sounds/_(Music)/Tavern-Themes/Sylvan.xdb': 'Sounds/_(Music)/Tavern-Themes/Naga.xdb',
        'Sounds/_(Music)/Dwellings/Sylvan.xdb': 'Sounds/_(Music)/Dwellings/Naga.xdb',
        'Sounds/_(Music)/Battle-Themes/Sylvan.xdb': 'Sounds/_(Music)/Battle-Themes/Naga.xdb',
        'Sounds/_(Music)/Seige-Battle/Sylvan.xdb': 'Sounds/_(Music)/Seige-Battle/Naga.xdb',
    }
    for src, dst in music_map.items():
        data = zmod.read(src)
        if 'Tavern' in src: data = data.replace(b'Tavern-Sylvan.ogg', b'SanctuaryTavern-Themes.ogg')
        add(dst, data)
    trm = zs_data.read('Sounds/_(Music)/TableRaceMusic.xdb').decode('utf-8')
    if '<race>TOWN_PRESERVE</race>' not in trm: raise SystemExit('TOWN_PRESERVE not in TableRaceMusic.xdb')
    naga_music = extract_item(trm, '<race>TOWN_PRESERVE</race>').replace('<race>TOWN_PRESERVE</race>', '<race>TOWN_NAGA</race>')
    naga_music = naga_music.replace('Towns/Sylvan.(Music).xdb', 'Towns/Naga.(Music).xdb')
    naga_music = naga_music.replace('Tavern-Themes/Sylvan.xdb', 'Tavern-Themes/Naga.xdb')
    naga_music = naga_music.replace('Dwellings/Sylvan.xdb', 'Dwellings/Naga.xdb')
    naga_music = naga_music.replace('Battle-Themes/Sylvan.xdb', 'Battle-Themes/Naga.xdb')
    naga_music = naga_music.replace('Seige-Battle/Sylvan.xdb', 'Seige-Battle/Naga.xdb')
    trm = trm.replace('</objects>', naga_music + '\n\t</objects>')
    add('Sounds/_(Music)/TableRaceMusic.xdb', trm.encode('utf-8'))

    # ---- 7b. random map generator: Naga among the player race choices and a race preset
    try:
        gui = zlib_zip('a2p1-data.pak', 'UI/UIGameRoot.(UIGameRoot).xdb', zs_data)
    except KeyError:
        gui = zs_data.read('UI/UIGameRoot.(UIGameRoot).xdb').decode('utf-8')
    for r in range(1, 9):
        m = re.search(rf'<Param>EP_RACE_PLAYER_{r}</Param>', gui)
        if not m: continue
        it_start = gui.rfind('<Item>', 0, m.start())
        items_start = gui.find('<Items>', m.end())
        items_end = gui.find('</Items>', items_start)
        item = ('\n\t\t\t\t\t<Item>\n'
                '\t\t\t\t\t\t<TextFileRef href="RMGScreen/TemplateInfo/PlayerRace/Name_Naga.txt"/>\n'
                '\t\t\t\t\t\t<InternalTextFileRef href=""/>\n'
                '\t\t\t\t\t</Item>\n\t\t\t\t')
        gui = gui[:items_end] + item + gui[items_end:]
    add('UI/UIGameRoot.(UIGameRoot).xdb', gui.encode('utf-8'))
    add('UI/RMGScreen/TemplateInfo/PlayerRace/Name_Naga.txt', b'Sanctuary')
    # RMGPresetTable: append the Naga race preset cloned from RACE_PRESERVE
    rmgp = zs_data.read('GameMechanics/RefTables/RMGPresetTable.xdb').decode('utf-8')
    item = extract_item(rmgp, '<ID>RACE_PRESERVE</ID>')
    naga_item = item.replace('<ID>RACE_PRESERVE</ID>', '<ID>RACE_NAGA</ID>')
    naga_item = naga_item.replace('<Name href="Preserve.txt"/>', '<Name href="Naga.txt"/>')
    naga_item = naga_item.replace('/MapObjects/Preserve.(AdvMapTownShared).xdb', '/MapObjects/Naga.(AdvMapTownShared).xdb')
    naga_heroes = [n[len('MapObjects/Preserve/'):-len('.(AdvMapHeroShared).xdb')]
                   for n in zmod.namelist() if n.startswith('MapObjects/Preserve/') and n.endswith('.(AdvMapHeroShared).xdb')]
    pool = '\n'.join(f'\t\t\t\t<Item href="/MapObjects/Naga/Naga{h}.(AdvMapHeroShared).xdb#xpointer(/AdvMapHeroShared)"/>' for h in sorted(naga_heroes))
    naga_item = re.sub(r'<HeroPool>.*?</HeroPool>', '<HeroPool>\n' + pool + '\n\t\t\t</HeroPool>', naga_item, flags=re.S)
    # Insert before the __RACE_COUNT item so the Naga preset lands at index 11 (after TOWN_STRONGHOLD = 10).
    rc = rmgp.find('<ID>__RACE_COUNT</ID>')
    rc_start = rmgp.rfind('<Item>', 0, rc)
    rmgp = rmgp[:rc_start] + naga_item + '\n\t\t' + rmgp[rc_start:]
    add('GameMechanics/RefTables/RMGPresetTable.xdb', rmgp.encode('utf-8'))
    add('GameMechanics/RefTables/Naga.txt', b'Sanctuary')

    # ---- 8. texts: map Preserve paths to Naga, new paths kept, stock overrides skipped
    layered_texts = {}
    for z in ([zmod] + ([zeng] if zeng else [])):
        for info in z.infolist():
            n = info.filename
            if n.endswith('/') or not (n.startswith('Text/') or n.startswith('new_creatures/')):
                continue
            if n.startswith('new_creatures/') and '/icon_and_text/' not in n:
                continue  # non-text assets were copied above
            layered_texts[n] = z.read(info)  # later layers overwrite earlier ones
        if z is not zeng and zeng: pass
    # Make sure eng overrides mod for texts: the loop order mod then eng does that.
    for n, raw in layered_texts.items():
        low = n.lower()
        dest = n
        if n.startswith('Text/Game/TownBuildings/Preserve/'):
            dest = 'Text/Game/TownBuildings/Naga/' + n[len('Text/Game/TownBuildings/Preserve/'):]
        elif n.startswith('Text/Game/Heroes/Persons/Preserve/'):
            dest = 'Text/Game/Heroes/Persons/Naga/' + n[len('Text/Game/Heroes/Persons/Preserve/'):]
        elif n.startswith('Text/Game/Heroes/Specializations/Preserve/'):
            dest = 'Text/Game/Heroes/Specializations/Naga/' + n[len('Text/Game/Heroes/Specializations/Preserve/'):]
        elif n == 'Text/Game/Towns/Types/preserve.txt':
            dest = 'Text/Game/Towns/Types/naga.txt'
        elif n.startswith('Text/Game/Towns/Preserve/'):
            dest = 'Text/Game/Towns/Naga/' + n[len('Text/Game/Towns/Preserve/'):]
        elif n.startswith('new_creatures/'):
            dest = n
        elif low in stock_text:
            continue  # do not override stock Preserve/Sylvan or other texts
        add(dest, raw)
    # a few texts referenced by our generated XML but missing from the mod text set
    add('Text/Game/Towns/Naga/Name.txt', 'Sanctuary City'.encode('utf-8'))
    add('Text/Game/Towns/Types/naga.txt', 'Sanctuary'.encode('utf-8'))
    # Sanctuary-flavoured class/specialization labels instead of the Preserve ones the mod inherited.
    add('Text/Game/Heroes/Specializations/Naga/Elven_Volley/Name.txt', b'\xff\xfe' + 'Volley of the Depths'.encode('utf-16-le'))
    add('Text/Game/Heroes/Specializations/Naga/Talented_Warrior/Name.txt', b'\xff\xfe' + 'Battle-Hardened'.encode('utf-16-le'))
    for path, data in honor.icon_files():
        add(path, data)
    sanctuary.apply(out)
    for path, text in honor.texts().items():
        add(path, text.encode('utf-8'))

    # A few Sanctuary hero folders ship a truncated 32x32 Duncan-DunkanMetall_DS instead of the stock 256x256 metal
    # atlas (sword, shield, armour plates). Use the stock texture for those, as the model expects.
    import struct as _struct
    stock_metall = zs_data.read('Characters/Heroes/DS/Duncan-DunkanMetall_DS.(Texture).dds')
    stock_metall_xdb = zs_data.read('Characters/Heroes/DS/Duncan-DunkanMetall_DS.(Texture).xdb')
    replaced_metal = 0
    for n in list(out):
        if n.startswith('Characters/Heroes/Sanktuarium/') and n.endswith('/Duncan-DunkanMetall_DS.(Texture).dds'):
            b = out[n]
            if len(b) >= 128 and b[:4] == b'DDS ' and (_struct.unpack_from('<II', b, 12)[1] < 128):
                out[n] = stock_metall
                xdb_n = n[:-4] + '.xdb'
                if xdb_n in out: out[xdb_n] = stock_metall_xdb
                replaced_metal += 1
    if replaced_metal: print('restored stock metal textures:', replaced_metal)

    # Spring Spirit (Water_Ghost, the Dryad model) ships a 60%-alpha main texture with AM_TRANSPARENT.
    # In H5Reborn it reads as an unloaded ghost sprite; make the main body opaque with alpha-test cutouts
    # (the texture's alpha-0 shapes are branches/hair masks), while keeping the add/plant materials as they are.
    spring_mat = 'Characters/Creatures/Sanctuary/Water_Ghost/T1_Dryad-Pixie_Main_M.(Material).xdb'
    spring_tex = 'Characters/Creatures/Sanctuary/Water_Ghost/T1_Dryad-pixie.(Texture).dds'
    if spring_mat in out:
        out[spring_mat] = out[spring_mat].replace(b'<AlphaMode>AM_TRANSPARENT</AlphaMode>', b'<AlphaMode>AM_ALPHA_TEST</AlphaMode>')

    # ---- write output (repair model textures with an empty alpha channel first)
    fixed_tex = 0
    for name in list(out):
        if is_model_texture(name):
            fixed = fix_dds_model_alpha(out[name])
            if name == spring_tex:
                fixed = opaque_nonzero_dds_alpha(fixed)
            if fixed is not out[name] and fixed != out[name]:
                out[name] = fixed; fixed_tex += 1
    print('fixed model textures:', fixed_tex)
    out_dir = os.path.dirname(os.path.abspath(a.out))
    base = os.path.basename(a.out)
    if base.endswith('.pak'):
        base = base[:-4]
    pak_parts.write_split_parts(out.items(), out_dir, base=base)
    # The old single-file pak would duplicate every entry when mounted with the parts.
    legacy = os.path.join(out_dir, base + '.pak')
    if os.path.exists(legacy):
        os.remove(legacy)
        print('removed legacy single pak', legacy)

if __name__ == '__main__':
    main()
