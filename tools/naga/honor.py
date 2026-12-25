"""Sanctuary skill data shared by both language packs. Preserve the legacy save key."""
import re
from pathlib import Path

SKILL = 'HERO_SKILL_DEPTHS_HUNTER'
ROOT = 'Text/Game/Skills/Unique/DepthsHunter'
PERKS = {
    'SAMURAI_CODE': ('MULTISHOT', 'Samurai Code', 'Кодекс самурая',
                     'First hits on retaliation grant half Honor, rounded down.',
                     'Первый удар по цели при ответной атаке приносит половину Чести с округлением вниз.'),
    'UNBROKEN_SPIRIT': ('SNIPE_DEAD', 'Unbroken Spirit', 'Несокрушимый дух',
                        'While Honor is active, Sanctuary troops take 10% less spell damage.',
                        'Пока действует Честь, войска Святилища получают на 10% меньше урона от заклинаний.'),
    'INNER_HARMONY': ('IMBUE_ARROW', 'Inner Harmony', 'Внутренняя гармония',
                      'Keep 20% of Honor on activation.', 'После активации сохраняется 20% Чести.'),
    'ETERNAL_EMPIRE': ('ABSOLUTE_LUCK', 'Eternal Empire', 'Вечная Империя',
                       'Start with 50 Honor. Tier IV lasts 50% longer.',
                       'Герой начинает бой с 50 очками Чести. Благословение IV уровня действует на 50% дольше.'),
}


def texts(ru=False):
    result = {}
    common = ('Войска Святилища получают Честь за первый удар по каждому вражескому отряду за раунд. '
              'В ход героя нажмите H, чтобы потратить всю Честь без потери хода. На один раунд: '
              '25/50/75/100 очков дают +2/3/4/5 защиты и +0/5/10/10% здоровья. '
              'От 75 очков щит возвращает 10% урона в ближнем бою, при 100 снижает инициативу нападающего на 15% до его хода.'
              if ru else
              'Sanctuary troops gain Honor on the first strike against each enemy stack per round. '
              'Press H on the hero’s turn to spend all Honor as a free action. For one round, '
              '25/50/75/100 points grant +2/3/4/5 defense and +0/5/10/10% health. '
              'At 75+ reflect 10% of melee damage. At 100 also slow attackers by 15% until their next turn.')
    result[f'{ROOT}/Common/Description.txt'] = common
    names = (['Базовая Честь', 'Продвинутая Честь', 'Искусная Честь', 'Абсолютная Честь'] if ru else
             ['Basic Honor', 'Advanced Honor', 'Expert Honor', 'Ultimate Honor'])
    for i, (name, gain, cap) in enumerate(zip(names, (10, 12, 15, 20), (50, 75, 100, 100)), 1):
        result[f'{ROOT}/{i}/Name.txt'] = name
        rule = f'За цель +{gain}, предел {cap}. ' if ru else f'+{gain} per target, cap {cap}. '
        result[f'{ROOT}/{i}/Description.txt'] = rule + common
    for key, (_, en_name, ru_name, en_desc, ru_desc) in PERKS.items():
        result[f'{ROOT}/{key}/Name.txt'] = ru_name if ru else en_name
        result[f'{ROOT}/{key}/Description.txt'] = ru_desc if ru else en_desc
    for index, name in enumerate(['Зал чести', 'Храм воинской доблести'] if ru else ['Hall of Honor', 'Temple of Valor']):
        path = f'Text/Game/TownBuildings/Naga/Special_{index}'
        result[path + '/Name.txt'] = name
        points = 10 * (index + 1)
        result[path + '/Description.txt'] = (
            f'Посетивший город герой Святилища начинает следующий бой с дополнительными очками Чести (+{points}). Действует только лучший бонус.'
            if ru else f'Visiting Sanctuary heroes gain {points} Honor for the next battle. Only the highest bonus applies.')
    result['Text/Game/Heroes/Specializations/Naga/Forest_Guardian/Description.txt'] = (
        'Пока действует Честь, войска Святилища наносят на 2% больше урона за каждый уровень героя.'
        if ru else 'While Honor is active, Sanctuary troops deal 2% more damage per hero level.')
    return result


ICON_DIR = 'Textures/HeroScreen/Naga/Honor'
RANKS = ('Honor1', 'Honor2', 'Honor3', 'Honor4')


def icon_refs(row, names):
    # The skill UI indexes Texture by mastery. Slot zero is empty for a
    # primary skill, and holds the disabled version for a perk.
    refs = ''.join(f'<Item href="/{ICON_DIR}/{name}.xdb#xpointer(/Texture)"/>' if name else '<Item/>'
                   for name in names)
    return re.sub(r'<Texture>.*?</Texture>', f'<Texture>{refs}</Texture>', row, count=1, flags=re.S)


def icon_files():
    source = Path(__file__).with_name('icons')
    for name in (*RANKS, *PERKS, *(p + '_grey' for p in PERKS)):
        yield f'{ICON_DIR}/{name}.dds', (source / f'{name}.dds').read_bytes()
        yield f'{ICON_DIR}/{name}.xdb', (
            f'<Texture><DestName href="{name}.dds"/><Type>TEXTURE_2D</Type>'
            '<ConversionType>CONVERT_TRANSPARENT</ConversionType><AddrType>CLAMP</AddrType>'
            '<Format>TF_8888</Format><Width>64</Width><Height>64</Height><NMips>1</NMips>'
            '<IsDXT>false</IsDXT><FlipY>false</FlipY></Texture>').encode()


def perk_rows(stock, extract_item):
    rows = []
    for key, (template, *_) in PERKS.items():
        item = extract_item(stock, f'<ID>HERO_SKILL_{template}</ID>')
        item = item.replace(f'<ID>HERO_SKILL_{template}</ID>', f'<ID>HERO_SKILL_{key}</ID>')
        item = item.replace('HERO_SKILL_AVENGER', SKILL).replace('HERO_CLASS_RANGER', 'HERO_CLASS_TIDEWARDEN')
        for field in ('Name', 'Description'):
            tag = field + 'FileRef'
            item = re.sub(f'<{tag}>.*?</{tag}>', f'<{tag}><Item href="/{ROOT}/{key}/{field}.txt"/></{tag}>', item, flags=re.S)
        if key == 'ETERNAL_EMPIRE':
            deps = ''.join(f'<Item>HERO_SKILL_{p}</Item>' for p in PERKS if p != key)
            classes = ''.join(f'<Item><Class>HERO_CLASS_{c}</Class><dependenciesIDs>{deps}</dependenciesIDs></Item>'
                              for c in ('TIDEWARDEN', 'WAVESINGER'))
            item = re.sub('<SkillPrerequisites>.*?</SkillPrerequisites>',
                          f'<SkillPrerequisites>{classes}</SkillPrerequisites>', item, flags=re.S)
        else:
            item = item.replace('SKILLTYPE_CLASS_PERK', 'SKILLTYPE_STANDART_PERK')
        rows.append(icon_refs(item, (key + '_grey', key)))
    return '\n'.join(rows)
