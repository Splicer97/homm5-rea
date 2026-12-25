#!/usr/bin/env python3
"""Translate the Naga faction texts (English, from the mod) into Russian and add them to the embedded
Russian localisation overlay src/H5.Core/Localization/ru.pak. Uses the public translate.googleapis.com endpoint."""
import io, json, os, sys, time, urllib.parse, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAGA_PAK = os.path.join(ROOT, "game/mods/CrownOfTheDeep-Naga.pak")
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
    zn = zipfile.ZipFile(NAGA_PAK)
    keys = []
    for n in zn.namelist():
        low = n.lower()
        if not low.endswith('.txt'): continue
        if n.startswith('Text/') or n.startswith('new_creatures/') or n.startswith('UI/MPWait/PlayersList/Item/race_'):
            keys.append(n)
    print(f'{len(keys)} Naga text files to translate')
    # cache existing translations so reruns are cheap
    cache_path = os.path.join(ROOT, 'tools/naga/ru_cache.json')
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path, encoding='utf-8'))
    out = {}
    for i, n in enumerate(keys):
        src = dec(zn.read(n))
        ck = n
        if ck not in cache or cache[ck][0] != src:
            ru = translate(src)
            cache[ck] = [src, ru]
            if i % 10 == 0: json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        out[n] = cache[ck][1]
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
        'Text/Game/Skills/Unique/DepthsHunter/1/Name.txt': 'Охотник глубин (новичок)',
        'Text/Game/Skills/Unique/DepthsHunter/1/Description.txt': 'Уникальный навык Святилища. Позволяет герою Святилища выбрать одного заклятого врага в любом городе Святилища (выбор базового существа распространяется и на его улучшения). Все войска Святилища получат 40%-ный шанс нанести этому существу критический удар с двойным уроном. Чтобы сделать существо заклятым врагом, герою нужно убить две недельные популяции таких существ.',
        'Text/Game/Skills/Unique/DepthsHunter/2/Name.txt': 'Обученный охотник глубин',
        'Text/Game/Skills/Unique/DepthsHunter/2/Description.txt': 'Уникальный навык Святилища. Позволяет герою Святилища выбрать двух заклятых врагов в любом городе Святилища (выбор базового существа распространяется и на его улучшения). Все войска Святилища получат 40%-ный шанс нанести этому существу критический удар с двойным уроном. Чтобы сделать существо заклятым врагом, герою нужно убить две недельные популяции таких существ.',
        'Text/Game/Skills/Unique/DepthsHunter/3/Name.txt': 'Искусный охотник глубин',
        'Text/Game/Skills/Unique/DepthsHunter/3/Description.txt': 'Уникальный навык Святилища. Позволяет герою Святилища выбрать трёх заклятых врагов в любом городе Святилища (выбор базового существа распространяется и на его улучшения). Все войска Святилища получат 40%-ный шанс нанести этому существу критический удар с двойным уроном. Чтобы сделать существо заклятым врагом, герою нужно убить две недельные популяции таких существ.',
        'Text/Game/Skills/Unique/DepthsHunter/4/Name.txt': 'Безжалостный охотник глубин',
        'Text/Game/Skills/Unique/DepthsHunter/4/Description.txt': 'Уникальный навык Святилища. Позволяет герою Святилища выбрать четырёх заклятых врагов в любом городе Святилища (выбор базового существа распространяется и на его улучшения). Все войска Святилища получат 40%-ный шанс нанести этому существу критический удар с двойным уроном. Чтобы сделать существо заклятым врагом, герою нужно убить две недельные популяции таких существ.',
        'Text/Game/Skills/Unique/DepthsHunter/Common/Description.txt': 'Уникальный навык Святилища: выбранные заклятые враги получают двойной урон от войск Святилища.',
        'UI/FavoredEnemy/NagaCaption.txt': 'Алтарь глубин',
        'UI/FavoredEnemy/NagaDesc.txt': 'Алтарь глубин позволяет герою Святилища выбрать заклятого врага. Но сначала герою нужно победить две полные популяции этих существ.',
        'UI/FavoredEnemy/NagaChooseEnemy.txt': 'Выбрать своего заклятого врага',
        'Text/Game/TownBuildings/Naga/Special_0/Description.txt': 'Поддерживает способность «Охотник глубин». Позволяет выбирать заклятых врагов.',
        'Text/Game/TownBuildings/Naga/Special_1/Description.txt': '<color_default>Улучшение Алтаря глубин.<br>\r\n\r\n<color_bright>Поддерживает способность «Охотник глубин» и позволяет герою Святилища выбирать больше заклятых врагов.',
    }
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
