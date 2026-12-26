using H5.Adventure.Data;
using H5.Adventure.Engine;
using H5.Adventure.Map;
using H5.Adventure.State;
using H5.Core.Data;
using H5.Core.IO;
using H5.Combat;

namespace H5.Adventure.Tests;

public class HonorIntegrationTests
{
    static Engine.Adventure SanctuaryGame(bool checkPlan = false)
    {
        var install = GameInstall.Locate();
        using var fs = PakFileSystem.OpenInstall(install);
        var mods = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../../game/mods"));
        var parts = Directory.GetFiles(mods, "CrownOfTheDeep-Naga-*.pak").OrderBy(p => p, StringComparer.Ordinal).ToList();
        if (parts.Count == 0 && File.Exists(Path.Combine(mods, "CrownOfTheDeep-Naga.pak")))
            parts.Add(Path.Combine(mods, "CrownOfTheDeep-Naga.pak"));
        Assert.NotEmpty(parts);
        foreach (var part in parts) fs.MountOverride(new FileRandomAccessSource(part));
        var core = GameDatabase.Load(fs);
        var db = AdventureDb.Load(core, fs);
        if (checkPlan)
        {
            var plan = new H5.Core.Xdb.XdbLoader(fs).Load("UI/TownBuildNew/Towns/naga.(TownBuildDefinition).xdb").Root!;
            var cells = new Dictionary<(string,int),(int X,int Y)>();
            foreach (var slot in plan.Element("slots")!.Elements("Item"))
                foreach (var cell in slot.Element("buildings")!.Elements("Item"))
                    cells.Add(((string)slot.Element("BuildingType")!, MapLoader.UpgradeLevel((string)cell.Element("Upgrade")!)),
                        ((int)cell.Element("XSlotPos")!, (int)cell.Element("YSlotPos")!));
            var links = new HashSet<(int,int,int)>();
            foreach (var d in db.Buildings[Towns.Naga])
            {
                var to = cells[(d.Type,d.Level)];
                foreach (var dep in d.Dependencies)
                {
                    var from = cells[dep];
                    if (from == to) continue;
                    Assert.Equal(from.X, to.X);
                    Assert.True(to.Y > from.Y);
                    links.Add((from.X,from.Y,to.Y-from.Y));
                }
            }
            var arrows = plan.Element("arrows")!.Elements("Item").Select(a =>
                ((int)a.Element("XSlotPos")!, (int)a.Element("YSlotPos")!, (int)a.Element("Length")!));
            Assert.Equal(links.Order(), arrows.Order());
        }
        var map = new MapLoader(core, fs).Load(MapCatalog.Find(fs, install, "A2M1")!);
        var setup = GameSetup.AllPlayers(map, 2, 11);
        foreach (var player in setup.Players) player.Race = Towns.Naga;
        var g = Engine.Adventure.NewGame(db, map, setup).Game;
        return g;
    }

    [Fact]
    public void ConstructAndRecruitInSanctuary()
    {
        var g = SanctuaryGame(checkPlan: true);
        var h = g.S.Heroes.First(x => x.Owner == g.Current.Index && x.InTown >= 0);
        var t = g.S.Town(h.InTown)!;
        var p = g.Current;
        p.Purse = new(new Resources(999,999,999,999,999,999,999999));
        var defs = g.Db.Buildings[Towns.Naga];
        Assert.Equal(39, defs.Count);
        foreach (var d in defs)
            Assert.Equal(d.DependencyPaths.Count, d.Dependencies.Count);
        Assert.Equal(1, t.MaxLevel.GetValueOrDefault("TB_SPECIAL_6"));
        Engine.Adventure.BagAdd(h, Engine.Adventure.GrailArtifact);
        t.Built.Clear();
        t.Built["TB_TOWN_HALL"] = 1;
        Array.Clear(t.Garrison);
        Array.Clear(t.Available);

        while (true)
        {
            t.BuiltToday = false;
            t.BuildCounter = g.TownBuildPeriod(t);
            var d = defs.FirstOrDefault(b => b.Level == t.Level(b.Type) + 1 && g.BuildCheck(t, b.Type, p.Purse) == BuildDenial.CanBuild);
            if (d == null) break;
            var gold = p.Purse[Purse.Gold];
            var r = g.Apply(new BuildCmd(t.Object, d.Type) { Player = p.Index });
            Assert.True(r.Ok, r.Error);
            Assert.Equal(d.Level, t.Level(d.Type));
            Assert.Equal(gold - d.Cost.Gold, p.Purse[Purse.Gold]);
            Assert.True(t.BuiltToday);
        }
        foreach (var d in defs)
        {
            if (d.Type == "TB_SHIPYARD" && !g.TownShipyardHasWater(t.Object)) continue;
            Assert.True(t.Level(d.Type) >= d.Level, $"{d.Type} {d.Level} {g.BuildCheck(t, d.Type, p.Purse)}");
        }
        for (int tier = 1; tier <= 7; tier++)
        {
            var r = g.Apply(new RecruitCmd(t.Object, tier, 1) { Player = p.Index });
            Assert.True(r.Ok, $"Tier {tier} {r.Error}");
        }
        if (t.Level("TB_SHIPYARD") == 0)
        {
            var coast = g.S.Towns.First(x => g.TownShipyardHasWater(x.Object));
            coast.Type = Towns.Naga;
            coast.Owner = p.Index;
            coast.Built["TB_SHIPYARD"] = 0;
            coast.MaxLevel["TB_SHIPYARD"] = 1;
            coast.BuiltToday = false;
            coast.BuildCounter = g.TownBuildPeriod(coast);
            var r = g.Apply(new BuildCmd(coast.Object, "TB_SHIPYARD") { Player = p.Index });
            Assert.True(r.Ok, r.Error);
        }
        var inc = new Purse();
        g.MysticPond(t, inc);
        Assert.Equal(3, inc[Purse.Gem]);
        Assert.Equal(500, inc[Purse.Gold]);
        Assert.True(g.SiegeFor(t).TideGates);
        int attack = g.HeroAttack(h), before = p.Purse[Purse.Gold];
        var cmd = new GardenCmd(t.Object, h.Id, 1) { Player = p.Index };
        Assert.True(g.Apply(cmd).Ok);
        Assert.False(g.Apply(cmd).Ok);
        Assert.Equal(before - 1000, p.Purse[Purse.Gold]);
        Assert.Equal(attack + 2, g.HeroAttack(h));
        g.S.Day += 7;
        Assert.Equal(attack, g.HeroAttack(h));
    }

    [Fact]
    public void SanctuaryPackGrantsHonorInAdventureAndCombat()
    {
        var g = SanctuaryGame();
        var h = g.S.Heroes.First(x => x.Owner == g.Current.Index && x.InTown >= 0);
        Assert.Equal(Towns.Naga, h.Town);
        Assert.True(h.MasteryOf(Honor.Skill) > Mastery.None);
        Assert.Equal(0, Engine.Adventure.FavoriteEnemiesMax(h));
        string original = h.Class;
        foreach (var cls in new[] { "HERO_CLASS_TIDEWARDEN", "HERO_CLASS_WAVESINGER" })
        {
            h.Class = cls;
            var open = g.OpenPerks(h);
            Assert.Contains(Honor.Code, open);
            Assert.Contains(Honor.Spirit, open);
            Assert.Contains(Honor.Harmony, open);
            Assert.DoesNotContain(Honor.Empire, open);
        }
        h.Class = original;
        h.Skills.RemoveAll(s => s.SkillId == Honor.Skill);
        h.Skills.Add(new(Honor.Skill, Mastery.Expert));
        h.Perks.AddRange([Honor.Code, Honor.Spirit, Honor.Harmony]);
        Assert.Contains(Honor.Empire, g.OpenPerks(h));
        h.Perks.Add(Honor.Empire);
        h.FavoriteEnemies.Add("CREATURE_PEASANT"); // legacy save
        var home = g.S.Town(h.InTown)!;
        home.Built["TB_SPECIAL_0"] = 2;
        Engine.Adventure.VisitHonorHall(h, home);
        var enemy = g.S.Towns.First(t => t.Owner >= 0 && t.Owner != h.Owner);
        g.S.Battle = new PendingBattle
        {
            AttackerHero = h.Id, DefenderObject = enemy.Object, Where = enemy.Pos,
            DefenderArmy = new() { new State.Stack("CREATURE_PEASANT", 1) }, Siege = true,
        };
        enemy.Built["TB_FORT"] = 2;
        enemy.Built["TB_SPECIAL_2"] = 2;
        var state = g.CreatePendingBattle(5);
        var hero = state.Heroes[0];
        Assert.True(state.Siege?.TideGates);
        var battle = new Battle(g.Db.Core, state);
        var unit = state.Units.First(u => u.Side == 0 && u.Kind == UnitKind.Creature);
        var speed = battle.SpeedOf(unit);
        state.Time = 2;
        Assert.Equal(speed + 1, battle.SpeedOf(unit));
        home.Built["TB_GRAIL"] = 1;
        Assert.Equal(75, g.CreatePendingBattle(5).Heroes[0].HonorPoints);
        Assert.Equal(70, hero.HonorPoints);
        Assert.Empty(hero.FavoriteEnemies);
        Assert.Equal(0, hero.AvengerBrotherhoods);
        var result = g.Apply(new ResolveBattleCmd(0, h.Army.Live().Select(st => new ArmySlot(st.Creature, st.Count)).ToList(),
            new()) { Player = h.Owner });
        Assert.True(result.Ok, result.Error);
        Assert.Equal(0, h.NextBattleHonor);
    }
}
