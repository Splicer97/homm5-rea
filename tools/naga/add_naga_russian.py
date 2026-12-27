#!/usr/bin/env python3
"""Translate the Naga faction texts (English, from the mod) into Russian and add them to the embedded
Russian localisation overlay src/H5.Core/Localization/ru.pak. Uses the public translate.googleapis.com endpoint."""
import honor
import sanctuary
import pak_parts
import io, json, os, sys, time, urllib.parse, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAGA_DIR = os.path.join(ROOT, "game/mods")
RU_PAK = os.path.join(ROOT, "src/H5.Core/Localization/ru.pak")

def dec(b):
    if b[:2] == b'\xff\xfe': return b[2:].decode('utf-16-le')
    if b[:3] == b'\xef\xbb\xbf': return b[3:].decode('utf-8')
    return b.decode('utf-8', 'replace')

def translate(text):
    text = text.strip('\r\n')
    if not text.strip(): return text
    q = urllib.parse.quote(text)
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ru&dt=t&q=" + q
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                d = json.load(r)
            return "".join(seg[0] for seg in d[0]).strip()
        except Exception as e:
            if attempt == 3: raise
            time.sleep(2 * (attempt + 1))

def main():
    paths = pak_parts.read_paths(NAGA_DIR)
    if not paths: raise SystemExit('no CrownOfTheDeep-Naga pak parts found in ' + NAGA_DIR)
    zips = [zipfile.ZipFile(p) for p in paths]
    def read_entry(n):
        for z in zips:
            try: return z.read(n)
            except KeyError: pass
        raise KeyError(n)
    keys = []
    seen = set()
    for zn in zips:
        for n in zn.namelist():
            low = n.lower()
            if n in seen or not low.endswith('.txt'): continue
            if n.startswith('Text/') or n.startswith('new_creatures/') or n.startswith('UI/MPWait/PlayersList/Item/race_'):
                seen.add(n); keys.append(n)
    print(f'{len(keys)} Naga text files to translate')
    # cache existing translations so reruns are cheap
    cache_path = os.path.join(ROOT, 'tools/naga/ru_cache.json')
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path, encoding='utf-8'))
    out = {}
    custom = honor.texts(ru=True) | sanctuary.texts(ru=True)
    for i, n in enumerate(keys):
        if n in custom: continue
        src = dec(read_entry(n))
        ck = n
        if ck not in cache or cache[ck][0] != src:
            ru = translate(src)
            cache[ck] = [src, ru]
            if i % 10 == 0: json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        out[n] = cache[ck][1]
    for z in zips: z.close()
    json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # read existing ru.pak entries into memory
    zr = zipfile.ZipFile(RU_PAK)
    entries = {info.filename: zr.read(info) for info in zr.infolist() if not info.filename.endswith('/')}
    zr.close()
    for n, ru in out.items():
        # replace only the Naga paths (new keys or overriding the mod's English texts in the overlay)
        entries[n] = ru.encode('utf-8')
    # Russian overrides for a few names the machine translator renders awkwardly / must match the Russian UI
    manual = {
        'Text/Game/Towns/Types/naga.txt': 'Святилище',
        'Text/Game/Towns/Naga/Name.txt': 'Город Святилища',
        'UI/MPWait/PlayersList/Item/race_naga.txt': 'Святилище',
        'UI/MPWait/PlayersList/Item/race_tooltip_naga.txt': 'Святилище',
        'UI/RMGScreen/TemplateInfo/PlayerRace/Name_Naga.txt': 'Святилище',
        'GameMechanics/RefTables/Naga.txt': 'Святилище',
        'GameMechanics/RefTables/HeroClass/HeroClassTideWarden.txt': 'Страж прилива',
        'GameMechanics/RefTables/HeroClass/HeroClassWavesinger.txt': 'Песнопевец волн',
        'Text/Game/Heroes/Specializations/Naga/Elven_Volley/Name.txt': 'Залп глубин',
        'Text/Game/Heroes/Specializations/Naga/Talented_Warrior/Name.txt': 'Закалённый в боях',
        # Spring Spirit = дух родника/источника (not the season): keep it consistent with the
        # Sacred Spring dwelling ("Священный источник") and the other references to these units.
        'Text/Game/Creatures/Sanctuary/Water_Ghost/Water_Ghost.txt': 'Дух источника',
        'Text/Game/Creatures/Sanctuary/Water_Ghost/Water_Ghost_Desc.txt': 'Духи источника — это главные духи воды, связанные с чистейшими водами. Таким образом, их можно найти в источниках и водопадах, расположенных рядом с жилами или нексусами Водного Дракона. Часто вызываемые жречеством наг для участия в одном из обрядов очищения, они также охраняют воинов-наг на поле битвы, объединяясь с этими союзниками и обеспечивая им духовную и магическую защиту.',
        'Text/Game/Heroes/Specializations/Naga/Blade_Master/Description.txt': 'Духи источника, ледяные фантомы и кристальные призраки в армии героя получают +1 бонус к атаке и защите за каждые два уровня героя, начиная с уровня 1.',
        'Text/Game/Heroes/Specializations/Naga/Elven_Fury/Description.txt': 'Духи источника, каппы и мирмидоны в армии героя получают способность «Ярость».',
        # Sanctuary town-hall line: the stock Russian names/descriptions of the other factions
        # (Village Hall = Дом старейшин, Town Hall = Ратуша, City Hall = Магистрат, Capitol = Капитолий).
        'Text/Game/TownBuildings/Naga/Town_Hall/Village_Hall_Name.txt': 'Дом старейшин',
        'Text/Game/TownBuildings/Naga/Town_Hall/Town_Hall_Name.txt': 'Ратуша',
        'Text/Game/TownBuildings/Naga/Town_Hall/City_Hall_Name.txt': 'Магистрат',
        'Text/Game/TownBuildings/Naga/Town_Hall/Capitol_Name.txt': 'Капитолий',
        'Text/Game/TownBuildings/Naga/Town_Hall/Village_Hall_Description.txt': 'Дом старейшин открывает новые возможности для строительства и ежедневно приносит в казну 500 золотых.',
        'Text/Game/TownBuildings/Naga/Town_Hall/Town_Hall_Description.txt': '<color_default>Улучшение дома старейшин.<br>\r\n<color_bright>Ратуша открывает новые возможности для строительства и ежедневно приносит в казну 1000 золотых.',
        'Text/Game/TownBuildings/Naga/Town_Hall/City_Hall_Description.txt': '<color_default>Улучшение ратуши.<br>\r\n<color_bright>Магистрат открывает новые возможности для строительства и ежедневно приносит в казну 2000 золотых.',
        'Text/Game/TownBuildings/Naga/Town_Hall/Capitol_Description.txt': '<color_default>Улучшение магистрата.<br>\r\n<color_bright>Ежедневно капитолий приносит вашему королевству 4000 золотых.',
        **honor.texts(ru=True),
        **sanctuary.texts(ru=True),
    }
    for key in list(entries):
        if key.startswith('UI/FavoredEnemy/Naga'):
            del entries[key]
    for n, ru in manual.items(): entries[n] = ru.encode('utf-8')
    with zipfile.ZipFile(RU_PAK, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(entries):
            zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, entries[name])
    print('updated', RU_PAK, len(entries), 'entries', round(os.path.getsize(RU_PAK)/1e6, 2), 'MB')

if __name__ == '__main__':
    main()
