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
    [Fact]
    public void SanctuaryPackGrantsHonorInAdventureAndCombat()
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
        var map = new MapLoader(core, fs).Load(MapCatalog.Find(fs, install, "A2M1")!);
        var setup = GameSetup.AllPlayers(map, 2, 11);
        foreach (var player in setup.Players) player.Race = Towns.Naga;
        var g = Engine.Adventure.NewGame(db, map, setup).Game;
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
        var hero = g.CreatePendingBattle(5).Heroes[0];
        Assert.Equal(70, hero.HonorPoints);
        Assert.Empty(hero.FavoriteEnemies);
        Assert.Equal(0, hero.AvengerBrotherhoods);
        var result = g.Apply(new ResolveBattleCmd(0, h.Army.Live().Select(st => new ArmySlot(st.Creature, st.Count)).ToList(),
            new()) { Player = h.Owner });
        Assert.True(result.Ok, result.Error);
        Assert.Equal(0, h.NextBattleHonor);
    }
}
