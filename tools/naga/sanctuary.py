"""Sanctuary city records, shared by the faction pack and its Russian overlay."""
import xml.etree.ElementTree as ET

BASE = 'GameMechanics/TownBuildingSharedStats/Naga/'
TOWN = 'MapObjects/Naga.(AdvMapTownShared).xdb'
PLAN = 'UI/TownBuildNew/Towns/naga.(TownBuildDefinition).xdb'
GARDEN = BASE + 'Special_6/SilentGarden.xdb'


def texts(ru=False):
    result = {}
    root = 'Text/Game/TownBuildings/Naga/'
    for slot, en, name, effect, desc in [
        ('Special_2', 'Pearl Gardens', 'Жемчужные сады', 'Provides 3 gems and 500 gold each week.', 'В начале каждой недели приносит 3 самоцвета и 500 золота.'),
        ('Special_3', 'Tide Gates', 'Врата приливов', 'Retains the gardens’ income. Attackers lose 1 speed for the first two rounds of a siege.', 'Сохраняют доход Жемчужных садов. При осаде скорость нападающих снижена на 1 в первые два раунда.'),
        ('Special_4', 'Reef Bastion', 'Рифовый бастион', 'Increases weekly Shark Guard growth by 4.', 'Увеличивает еженедельный прирост акульих стражей на 4.'),
        ('Special_5', 'Dojo of a Thousand Blades', 'Додзё тысячи клинков', 'Increases weekly Kenshi growth by 1.', 'Увеличивает еженедельный прирост кэнси на 1.'),
        ('Special_6', 'Garden of Silence', 'Сад безмолвия', 'Once a week a visiting Sanctuary hero may spend 1000 gold for +2 Attack, Defence or Spell Power until the week ends.', 'Раз в неделю герой Наг может заплатить 1000 золота и получить +2 к нападению, защите или колдовству до конца недели.'),
        ('Grail', 'Heart of Shalassa', 'Сердце Шалассы', 'Requires a Tear of Asha. +5000 gold daily, +50% growth. Sanctuary heroes start with 25 extra Honor instead of the hall bonus.', 'Требуется Слеза Асхи. +5000 золота в день и +50% к приросту. Герои Наг получают 25 Чести в начале боя вместо бонуса Зала чести.'),
    ]:
        result[root + slot + '/Name.txt'] = name if ru else en
        result[root + slot + '/Description.txt'] = desc if ru else effect
    # The mod puts tier 5 in folder 4 and tier 4 in folder 5.
    for i, row in enumerate([
        ('Reef Outpost','Coral Fortress','Рифовая застава','Коралловая крепость','Shark Guards','акульих стражей'),
        ('Sacred Spring','Crystal Grotto','Священный источник','Хрустальный грот','Spring Spirits','духов источника'),
        ('Lotus Pond','Lake of a Thousand Lotuses','Лотосовый пруд','Озеро тысячи лотосов','Kappas','капп'),
        ('Coral Altar','Pearl Sanctuary','Коралловый алтарь','Жемчужное святилище','Coral Priestesses','коралловых жриц'),
        ('Undersea Barracks','Citadel of the Deep','Подводные казармы','Цитадель глубин','Myrmidons','мирмидонов'),
        ('Sunken Arena','Palace of Blades','Затонувшая арена','Дворец меча','Kenshi','кэнси'),
        ('Altar of Shalassa','Celestial Temple of Shalassa','Алтарь Шалассы','Небесный храм Шалассы','Kirin','киринов'),
    ], 1):
        path = root + f'Dwelling_{i}/'
        result[path+'Name.txt'], result[path+'Upgraded_Name.txt'] = row[2:4] if ru else row[:2]
        result[path+'Description.txt'] = f'Позволяет нанимать {row[5]}.' if ru else f'Allows recruitment of {row[4]}.'
        result[path+'Upgraded_Description.txt'] = (f'Позволяет нанимать {row[5]} и оба их улучшения.' if ru
                                                   else f'Allows recruitment of {row[4]} and both upgrades.')
    result.update(garden_texts(ru))
    return result


def garden_texts(ru=False):
    root = 'Text/UI/GardenOfSilence/'
    if ru:
        return {
            root + 'Title.txt': 'Сад безмолвия',
            root + 'Body.txt': '<body_bright><center>Меч +2 к нападению · Щит +2 к защите · Вода +2 к колдовству<br>Одно наставление до конца недели · <value=cost> <value=gold>',
            root + 'NoHero.txt': '<body_bright><center>Приведите в город героя Наг',
            root + 'HeroName.txt': '<h3_bright><center><value=hero>',
            root + 'Path1.txt': 'Меч',
            root + 'Path2.txt': 'Щит',
            root + 'Path3.txt': 'Вода',
            root + 'Close.txt': 'Назад',
            root + 'StatusChosen.txt': '<body_bright><center>Выбран путь: <value=path>',
            root + 'StatusPoor.txt': '<body_bright><center>Недостаточно золота',
            root + 'StatusReady.txt': '<body_bright><center>Выберите путь',
            root + 'Gold.txt': 'золота',
            root + 'ButtonFormat.txt': '<font face=Button size=14><color_header><center>',
        }
    return {
        root + 'Title.txt': 'Garden of Silence',
        root + 'Body.txt': '<body_bright><center>Blade +2 Attack · Stone +2 Defence · Water +2 Spell Power<br>One lesson until the week ends · <value=cost> <value=gold>',
        root + 'NoHero.txt': '<body_bright><center>Bring a Sanctuary hero to town',
        root + 'HeroName.txt': '<h3_bright><center><value=hero>',
        root + 'Path1.txt': 'Blade',
        root + 'Path2.txt': 'Stone',
        root + 'Path3.txt': 'Water',
        root + 'Close.txt': 'Return',
        root + 'StatusChosen.txt': '<body_bright><center>Chosen: <value=path>',
        root + 'StatusPoor.txt': '<body_bright><center>Not enough gold',
        root + 'StatusReady.txt': '<body_bright><center>Choose a path',
        root + 'Gold.txt': 'gold',
        root + 'ButtonFormat.txt': '<font face=Button size=14><color_header><center>',
    }


def _vec(x, y, set_=False):
    return f'<First><x>{x}</x><y>{y}</y></First><Second>{"true" if set_ else "false"}</Second>'


def _align(a, set_=False):
    return f'<First>{a}</First><Second>{"true" if set_ else "false"}</Second>'


def _placement(pos=(0, 0), pos_set=False, size=(0, 0), size_set=False,
               hor='EPA_LOW_END', hor_set=False, ver='EPA_LOW_END', ver_set=False,
               low=(0, 0), low_set=False, high=(0, 0), high_set=False):
    return f'''<Placement>
\t\t<Position>{_vec(*pos, pos_set)}</Position>
\t\t<VerAllign>{_align(ver, ver_set)}</VerAllign>
\t\t<HorAllign>{_align(hor, hor_set)}</HorAllign>
\t\t<Size>{_vec(*size, size_set)}</Size>
\t\t<LowerMargin>{_vec(*low, low_set)}</LowerMargin>
\t\t<UpperMargin>{_vec(*high, high_set)}</UpperMargin>
\t</Placement>'''


def _text_view(name, x, y, w, h, text_path=''):
    return f'''<WindowTextView ObjectRecordID="1090200">
\t\t\t<ClassTypeID>285694860</ClassTypeID>
\t\t\t<Shared href="/UI/Tavern/Tavern-TextViewShared.xdb#xpointer(/WindowTextViewShared)"/>
\t\t\t<Name>{name}</Name>
\t\t\t<TooltipFileRef href=""/>
\t\t\t<Visible>true</Visible>
\t\t\t<Priority>0</Priority>
\t\t\t<GameMessageReactions/>
\t\t\t{_placement(pos=(x, y), pos_set=True, size=(w, h), size_set=True)}
\t\t\t<Enabled>true</Enabled>
\t\t\t<TextString>
\t\t\t\t<ForegroundTextString>
\t\t\t\t\t<ClassTypeID>285694787</ClassTypeID>
\t\t\t\t\t<Shared>
\t\t\t\t\t\t<ForegroundTextStringShared>
\t\t\t\t\t\t\t<TextStringFileRef href=""/>
\t\t\t\t\t\t\t<Position>
\t\t\t\t\t\t\t\t<Position>{_vec(0, 0)}</Position>
\t\t\t\t\t\t\t\t<VerAllign>{_align('EPA_LOW_END')}</VerAllign>
\t\t\t\t\t\t\t\t<HorAllign>{_align('EPA_LOW_END')}</HorAllign>
\t\t\t\t\t\t\t\t<Size>{_vec(0, 0)}</Size>
\t\t\t\t\t\t\t\t<LowerMargin>{_vec(0, 0)}</LowerMargin>
\t\t\t\t\t\t\t\t<UpperMargin>{_vec(0, 0)}</UpperMargin>
\t\t\t\t\t\t\t</Position>
\t\t\t\t\t\t\t<FormatStringFileRef href=""/>
\t\t\t\t\t\t</ForegroundTextStringShared>
\t\t\t\t\t</Shared>
\t\t\t\t\t<TextStringFileRef href="{('/' + text_path) if text_path else ''}"/>
\t\t\t\t</ForegroundTextString>
\t\t\t</TextString>
\t\t\t<relatedTexts/>
\t\t\t<relatedTextures/>
\t\t\t<Flags><SuperActive>false</SuperActive></Flags>
\t\t\t<TextFileRef href=""/>
\t\t\t<ResizeOnTextSet>false</ResizeOnTextSet>
\t\t\t<ResizeWidthOnTextSet>false</ResizeWidthOnTextSet>
\t\t\t<TextFormat/>
\t\t</WindowTextView>'''


def _button(name, x, y, w=60, h=40, shared='Button'):
    return f'''<WindowMSButton ObjectRecordID="1090210">
\t\t\t<ClassTypeID>285694855</ClassTypeID>
\t\t\t<Shared href="{shared}.(WindowMSButtonShared).xdb#xpointer(/WindowMSButtonShared)"/>
\t\t\t<Name>{name}</Name>
\t\t\t<TooltipFileRef href=""/>
\t\t\t<Visible>true</Visible>
\t\t\t<Priority>2</Priority>
\t\t\t<GameMessageReactions/>
\t\t\t{_placement(pos=(x, y), pos_set=True, size=(w, h), size_set=True)}
\t\t\t<Enabled>true</Enabled>
\t\t\t<TextString/>
\t\t\t<relatedTexts/>
\t\t\t<relatedTextures/>
\t\t\t<Flags><SuperActive>false</SuperActive></Flags>
\t\t\t<ButtonStates>
\t\t\t\t<Item>
\t\t\t\t\t<MessageOnEnterState/>
\t\t\t\t\t<CommandsOnEnterState><Commands/><Reversable>false</Reversable></CommandsOnEnterState>
\t\t\t\t\t<CommandsOnRightClick><Commands/><Reversable>false</Reversable></CommandsOnRightClick>
\t\t\t\t\t<commandsOnLDblKlick><Commands/><Reversable>false</Reversable></commandsOnLDblKlick>
\t\t\t\t\t<WaitVisual>false</WaitVisual>
\t\t\t\t\t<ReverseCommands>false</ReverseCommands>
\t\t\t\t\t<Name/>
\t\t\t\t</Item>
\t\t\t</ButtonStates>
\t\t\t<ButtonGroupID>0</ButtonGroupID>
\t\t\t<AutoChangeState>false</AutoChangeState>
\t\t\t<PushEffect><Commands/><Reversable>false</Reversable></PushEffect>
\t\t\t<State>0</State>
\t\t\t<TextFileRef href=""/>
\t\t\t<TextFormat/>
\t\t</WindowMSButton>'''


def _button_shared(w, h, record_id):
    def bg(tex):
        return (f'<BackgroundSimpleScallingTexture ObjectRecordID="{record_id}">'
                f'<ClassTypeID>285694784</ClassTypeID>'
                f'<Texture href="/Textures/Interface/CommonBoxes/button_ok/{tex}.xdb#xpointer(/Texture)"/>'
                f'<Color>-1</Color><Size><x>{w}</x><y>{h}</y></Size></BackgroundSimpleScallingTexture>')
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<WindowMSButtonShared ObjectRecordID="{record_id}">
\t<Crap>false</Crap>
\t<Children>
\t\t<Item>
\t\t\t<WindowStaticText ObjectRecordID="{record_id + 1}">
\t\t\t\t<ClassTypeID>554818304</ClassTypeID>
\t\t\t\t<Shared href="/UI/CommonBoxes/selectiontext.(windowstatictextshared).xdb#xpointer(/WindowStaticTextShared)"/>
\t\t\t\t<Name>Text</Name>
\t\t\t\t<TooltipFileRef href=""/>
\t\t\t\t<Visible>true</Visible>
\t\t\t\t<Priority>2</Priority>
\t\t\t\t<GameMessageReactions/>
\t\t\t\t{_placement(hor='EPA_MARGIN', hor_set=True, ver='EPA_MARGIN', ver_set=True, low_set=True, high_set=True)}
\t\t\t\t<Enabled>true</Enabled>
\t\t\t\t<TextString>
\t\t\t\t\t<ForegroundTextString>
\t\t\t\t\t\t<ClassTypeID>285694787</ClassTypeID>
\t\t\t\t\t\t<Shared>
\t\t\t\t\t\t\t<ForegroundTextStringShared>
\t\t\t\t\t\t\t\t<TextStringFileRef href=""/>
\t\t\t\t\t\t\t\t<Position>
\t\t\t\t\t\t\t\t\t<Position>{_vec(0, 0)}</Position>
\t\t\t\t\t\t\t\t\t<VerAllign>{_align('ERA_CENTER', True)}</VerAllign>
\t\t\t\t\t\t\t\t\t<HorAllign>{_align('ERA_CENTER', True)}</HorAllign>
\t\t\t\t\t\t\t\t\t<Size>{_vec(0, 0)}</Size>
\t\t\t\t\t\t\t\t\t<LowerMargin>{_vec(0, 0)}</LowerMargin>
\t\t\t\t\t\t\t\t\t<UpperMargin>{_vec(0, 0)}</UpperMargin>
\t\t\t\t\t\t\t\t</Position>
\t\t\t\t\t\t\t\t<FormatStringFileRef href="/Text/UI/GardenOfSilence/ButtonFormat.txt"/>
\t\t\t\t\t\t\t</ForegroundTextStringShared>
\t\t\t\t\t\t</Shared>
\t\t\t\t\t\t<TextStringFileRef href=""/>
\t\t\t\t\t</ForegroundTextString>
\t\t\t\t</TextString>
\t\t\t\t<relatedTexts/>
\t\t\t\t<relatedTextures/>
\t\t\t\t<Flags><SuperActive>false</SuperActive></Flags>
\t\t\t</WindowStaticText>
\t\t</Item>
\t</Children>
\t<Background/>
\t<Foreground/>
\t<Flags><Transparent>false</Transparent></Flags>
\t{_placement(size=(w, h))}
\t<ActiveArea/>
\t<IgnoreDblClick>false</IgnoreDblClick>
\t<ActiveMask/>
\t<VisualStates>
\t\t<Item>
\t\t\t<Normal>
\t\t\t\t<Background>{bg('Normal')}</Background>
\t\t\t\t<Foreground/>
\t\t\t\t<TextString/>
\t\t\t\t<OnEnterSubState><Commands/><Reversable>false</Reversable></OnEnterSubState>
\t\t\t\t<TextFormat/>
\t\t\t</Normal>
\t\t\t<MouseOver>
\t\t\t\t<Background>{bg('Normal')}</Background>
\t\t\t\t<Foreground>{bg('Highlight')}</Foreground>
\t\t\t\t<TextString/>
\t\t\t\t<OnEnterSubState><Commands/><Reversable>false</Reversable></OnEnterSubState>
\t\t\t\t<TextFormat/>
\t\t\t</MouseOver>
\t\t\t<Pushed>
\t\t\t\t<Background>{bg('Pushed')}</Background>
\t\t\t\t<Foreground/>
\t\t\t\t<TextString/>
\t\t\t\t<OnEnterSubState><Commands/><Reversable>false</Reversable></OnEnterSubState>
\t\t\t\t<TextFormat/>
\t\t\t</Pushed>
\t\t\t<Disabled>
\t\t\t\t<Background>{bg('Disabled')}</Background>
\t\t\t\t<Foreground/>
\t\t\t\t<TextString/>
\t\t\t\t<OnEnterSubState><Commands/><Reversable>false</Reversable></OnEnterSubState>
\t\t\t\t<TextFormat/>
\t\t\t</Disabled>
\t\t\t<DefaultSubState>BST_NORMAL</DefaultSubState>
\t\t\t<VisualOnEnterState><Commands/><Reversable>false</Reversable></VisualOnEnterState>
\t\t</Item>
\t</VisualStates>
\t<TriggerMode>BCST_ON_RELEASE</TriggerMode>
</WindowMSButtonShared>'''


def garden_ui(out):
    # Original-style Garden of Silence screen (UI/GardenOfSilence): the stock Box2p parchment panel
    # with the three path buttons per Sanctuary hero in its two choice areas. All captions live in
    # Text/UI/GardenOfSilence.
    ui = 'UI/GardenOfSilence'
    out[ui + '/Button.(WindowMSButtonShared).xdb'] = _button_shared(60, 40, 1090211).encode('utf-8')
    out[ui + '/ButtonWide.(WindowMSButtonShared).xdb'] = _button_shared(97, 49, 1090215).encode('utf-8')

    title = f'''<WindowStaticText ObjectRecordID="1090201">
\t\t\t<ClassTypeID>554818304</ClassTypeID>
\t\t\t<Shared href="/UI/CommonBoxes/title.(windowstatictextshared).xdb#xpointer(/WindowStaticTextShared)"/>
\t\t\t<Name>Title</Name>
\t\t\t<TooltipFileRef href=""/>
\t\t\t<Visible>true</Visible>
\t\t\t<Priority>2</Priority>
\t\t\t<GameMessageReactions/>
\t\t\t{_placement(pos=(51, 45), pos_set=True)}
\t\t\t<Enabled>true</Enabled>
\t\t\t<TextString>
\t\t\t\t<ForegroundTextString>
\t\t\t\t\t<ClassTypeID>285694787</ClassTypeID>
\t\t\t\t\t<Shared href="/UI/CommonBoxes/title_foregroundtextstringshared.xdb#xpointer(/ForegroundTextStringShared)"/>
\t\t\t\t\t<TextStringFileRef href="/Text/UI/GardenOfSilence/Title.txt"/>
\t\t\t\t</ForegroundTextString>
\t\t\t</TextString>
\t\t\t<relatedTexts/>
\t\t\t<relatedTextures/>
\t\t\t<Flags><SuperActive>false</SuperActive></Flags>
\t\t</WindowStaticText>'''

    children = [
        title,
        _text_view('Body', 60, 95, 406, 80, 'Text/UI/GardenOfSilence/Body.txt'),
        _text_view('Empty', 60, 180, 406, 30, 'Text/UI/GardenOfSilence/NoHero.txt'),
    ]
    for row in range(2):
        box_x = 60 + row * 205
        children.append(_text_view(f'Hero{row}_Name', box_x + 5, 268, 180, 20, 'Text/UI/GardenOfSilence/HeroName.txt'))
        children.append(_text_view(f'Hero{row}_Status', box_x + 5, 336, 180, 20))
        for i in range(1, 4):
            children.append(_button(f'Hero{row}_Path{i}', box_x + 5 + (i - 1) * 62, 292))
    children.append(_button('Close', 214, 390, 97, 49, 'ButtonWide'))

    items = '\n'.join(f'\t\t\t<Item>{child}</Item>' for child in children)
    panel_shared = f'''<WindowSimpleShared ObjectRecordID="1090202">
\t\t<Crap>false</Crap>
\t\t<Children>
{items}
\t\t</Children>
\t\t<Background href="/UI/CommonBoxes/Box2p/back.(backgroundsimpletexture).xdb#xpointer(/BackgroundSimpleTexture)"/>
\t\t<Foreground/>
\t\t<Flags><Transparent>false</Transparent></Flags>
\t\t{_placement(size=(526, 465))}
\t\t<ActiveArea/>
\t\t<IgnoreDblClick>false</IgnoreDblClick>
\t\t<ActiveMask/>
\t</WindowSimpleShared>'''

    panel = f'''<?xml version="1.0" encoding="UTF-8"?>
<WindowSimple ObjectRecordID="1090203">
\t<ClassTypeID>285700801</ClassTypeID>
\t<Shared>
\t\t{panel_shared}
\t</Shared>
\t<Name>GardenPanel</Name>
\t<TooltipFileRef href=""/>
\t<Visible>true</Visible>
\t<Priority>0</Priority>
\t<GameMessageReactions/>
\t{_placement(hor='EPA_CENTER', hor_set=True, ver='EPA_CENTER', ver_set=True, size=(526, 465), size_set=True)}
\t<Enabled>true</Enabled>
\t<TextString/>
\t<relatedTexts/>
\t<relatedTextures/>
\t<Flags><SuperActive>false</SuperActive></Flags>
</WindowSimple>'''
    out[ui + '/Panel.(WindowSimple).xdb'] = panel.encode('utf-8')

    screen_shared = f'''<?xml version="1.0" encoding="UTF-8"?>
<WindowScreenShared ObjectRecordID="1090204">
\t<Crap>false</Crap>
\t<Children>
\t\t<Item href="GardenOfSilence/Panel.(WindowSimple).xdb#xpointer(/WindowSimple)"/>
\t</Children>
\t<Background/>
\t<Foreground/>
\t<Flags><Transparent>false</Transparent></Flags>
\t{_placement(size=(1024, 768), size_set=True)}
\t<ActiveArea/>
\t<IgnoreDblClick>false</IgnoreDblClick>
\t<ActiveMask/>
</WindowScreenShared>'''
    out[ui + '.(WindowScreenShared).xdb'] = screen_shared.encode('utf-8')

    screen = f'''<?xml version="1.0" encoding="UTF-8"?>
<WindowScreen ObjectRecordID="1090205">
\t<ClassTypeID>285694848</ClassTypeID>
\t<Shared href="GardenOfSilence.(WindowScreenShared).xdb#xpointer(/WindowScreenShared)"/>
\t<Name/>
\t<TooltipFileRef href=""/>
\t<Visible>true</Visible>
\t<Priority>0</Priority>
\t<GameMessageReactions/>
\t{_placement(size=(1024, 768), size_set=True)}
\t<Enabled>true</Enabled>
\t<TextString/>
\t<relatedTexts/>
\t<relatedTextures/>
\t<Flags><SuperActive>false</SuperActive></Flags>
\t<DeletedMessageReactionsFakeField>0</DeletedMessageReactionsFakeField>
\t<CommandSequiences/>
\t<TooltipContext>0</TooltipContext>
\t<HorAlign>ALIGN_SCREEN</HorAlign>
\t<VerAlign>ALIGN_SCREEN</VerAlign>
</WindowScreen>'''
    out[ui + '.(WindowScreen).xdb'] = screen.encode('utf-8')


def building_icons(out):
    # Reuse Sanctuary insignia instead of advertising Sylvan luck on the Tide Gates.
    for rel, icon in {
        'Special_0/AvengersGuild.xdb': 'Honor1',
        'Special_1/AvengersBrotherhood.xdb': 'Honor3',
        'Special_3/SparklingFountain.xdb': 'Honor4',
        'Special_4/BloomingGrove.xdb': 'UNBROKEN_SPIRIT',
        'Special_5/TreantSamplings.xdb': 'SAMURAI_CODE',
        'Grail/WoodGuardian.xdb': 'ETERNAL_EMPIRE',
    }.items():
        node = ET.fromstring(out[BASE+rel])
        node.find('Icon').set('href', f'/Textures/HeroScreen/Naga/Honor/{icon}.xdb#xpointer(/Texture)')
        out[BASE+rel] = ET.tostring(node, encoding='utf-8', xml_declaration=True)


def fix_dwellings(out):
    """The mod swapped the Preserve tier-4 and tier-5 dwelling files, so their costs and prerequisites
    followed the folders instead of the Naga tiers. Put the tier-4 price on TB_DWELLING_4 (Myrmidons)
    and the tier-5 price on TB_DWELLING_5 (Coral Priestesses); models, icons and texts already match."""
    def set_cost(node, cost):
        c = node.find('Cost')
        for key, value in cost.items():
            c.find(key).text = str(value)

    def set_deps(node, hrefs):
        deps = node.find('dependencies')
        deps.clear()
        for href in hrefs:
            ET.SubElement(deps, 'Item', {'href': href})

    def link(path):
        return '/' + path + '#xpointer(/TownBuildingSharedStats)'

    tier4 = {'Wood': 0, 'Ore': 10, 'Mercury': 0, 'Crystal': 3, 'Sulfur': 0, 'Gem': 3, 'Gold': 1500}
    tier4_upg = {'Wood': 0, 'Ore': 10, 'Mercury': 0, 'Crystal': 5, 'Sulfur': 0, 'Gem': 5, 'Gold': 4000}
    tier5 = {'Wood': 5, 'Ore': 0, 'Mercury': 0, 'Crystal': 5, 'Sulfur': 0, 'Gem': 5, 'Gold': 2000}
    tier5_upg = {'Wood': 5, 'Ore': 5, 'Mercury': 0, 'Crystal': 5, 'Sulfur': 0, 'Gem': 10, 'Gold': 6000}
    magic_guild = link(BASE + 'MagicGuild/Magic_Guild_1.xdb')
    for rel, cost, deps in [
        ('Dwelling_5/UnicornGlade.xdb', tier4, [magic_guild]),
        ('Dwelling_5/UnicornArena.xdb', tier4_upg, [link(BASE + 'Dwelling_5/UnicornGlade.xdb')]),
        ('Dwelling_4/RingOfStones.xdb', tier5, []),
        ('Dwelling_4/Stonehedge.xdb', tier5_upg, [link(BASE + 'Dwelling_4/RingOfStones.xdb')]),
    ]:
        node = ET.fromstring(out[BASE + rel])
        set_cost(node, cost)
        set_deps(node, deps)
        out[BASE + rel] = ET.tostring(node, encoding='utf-8', xml_declaration=True)


def apply(out):
    def save(path, node):
        out[path] = ET.tostring(node, encoding='utf-8', xml_declaration=True)

    def link(path):
        return {'href': '/' + path + '#xpointer(/TownBuildingSharedStats)'}

    fix_dwellings(out)
    garden = ET.fromstring(out[BASE+'Special_4/BloomingGrove.xdb'])
    garden.set('ObjectRecordID', '1090006')
    for tag in ('NameFileRef', 'DescriptionFileRef'):
        ref = garden.find(tag)
        ref.set('href', ref.get('href').replace('Special_4', 'Special_6'))
    for tag, value in {'Type':'TB_SPECIAL_6', 'ModObjectName':'SilentGarden', 'UIObjectName':'Special_6',
                       'DevLevelNeeded':'9', 'Cost/Gold':'1500', 'Cost/Crystal':'0', 'Cost/Gem':'3'}.items():
        garden.find(tag).text = value
    garden.find('dependencies/Item').attrib = link(BASE+'Special_3/SparklingFountain.xdb')
    garden.find('Icon').set('href', '/Textures/HeroScreen/Naga/Honor/INNER_HARMONY.xdb#xpointer(/Texture)')
    save(GARDEN, garden)
    building_icons(out)
    town = ET.fromstring(out[TOWN])
    ET.SubElement(town.find('buildings'), 'Item', link(GARDEN))
    save(TOWN, town)
    plan = ET.fromstring(out[PLAN])
    # The mod's plan also had the swapped dwellings: tier 4 in the tier-5 cell and vice versa.
    # Put TB_DWELLING_4 (Myrmidons) in the standard tier-4 cell (3,4), TB_DWELLING_5 (Coral Priestesses)
    # in the free cell (4,5), and keep the Garden of Silence at (4,4) under the upgraded Pearl Gardens.
    for building_type, x, y in (('TB_DWELLING_4', '3', '4'), ('TB_DWELLING_5', '4', '5')):
        for item in plan.findall(f"slots/Item[BuildingType='{building_type}']/buildings/Item"):
            item.find('XSlotPos').text = x
            item.find('YSlotPos').text = y
    slot = ET.SubElement(plan.find('slots'), 'Item')
    ET.SubElement(slot, 'BuildingType').text = 'TB_SPECIAL_6'
    cell = ET.SubElement(ET.SubElement(slot, 'buildings'), 'Item')
    ET.SubElement(cell, 'Upgrade').text = 'BLD_UPG_1'
    arrow = ET.SubElement(plan.find('arrows'), 'Item')
    for record, y in ((cell, '4'), (arrow, '3')):
        ET.SubElement(record, 'XSlotPos').text = '4'
        ET.SubElement(record, 'YSlotPos').text = y
    ET.SubElement(arrow, 'Length').text = '1'
    save(PLAN, plan)
    garden_ui(out)
    out.update({k:v.encode() for k,v in texts().items()})
