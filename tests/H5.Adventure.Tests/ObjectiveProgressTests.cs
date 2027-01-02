using H5.Adventure.Engine;
using H5.Adventure.Map;
using H5.Adventure.State;

namespace H5.Adventure.Tests;

/// <summary>
/// The progress comment lines of active objectives (CObjective +0xb0, 005b4e30): the ObjectivesInfo format per kind
/// with the condition's current values.
/// </summary>
[Collection("adv")]
public class ObjectiveProgressTests(Fixture f)
{
    static ObjectiveRt Obj(int player, int kind, params string[] prm) => new()
    {
        Name = "progress" + kind, Player = player, Kind = kind, State = Engine.Adventure.ObjActive, Visible = true,
        Params = prm.ToList(),
    };

    static string Fill(string fmt, params (string Name, object Value)[] values)
    {
        foreach (var (name, value) in values) fmt = fmt.Replace($"<value={name}>", Convert.ToString(value, System.Globalization.CultureInfo.InvariantCulture));
        return fmt;
    }

    string Format(string kindId, int index = 0)
    {
        var list = f.Db.ObjectiveProgressFormats(kindId);
        Assert.NotEmpty(list);
        return list[Math.Min(index, list.Count - 1)];
    }

    [Fact]
    public void ActiveManualAndUnnumberedObjectivesShowTheMomentaryLine()
    {
        var g = f.NewGame("A2M13");
        var manual = Obj(0, Engine.Adventure.KindManual);
        Assert.Equal(new[] { Format("OBJECTIVE_KIND_MANUAL") }, g.ObjectiveProgressLines(manual));

        // Only state 2 (active) has the comments object; unknown / completed / failed lines are absent.
        foreach (int state in new[] { Engine.Adventure.ObjUnknown, Engine.Adventure.ObjCompleted, Engine.Adventure.ObjFailed })
        {
            manual.State = state;
            Assert.Empty(g.ObjectiveProgressLines(manual));
        }
    }

    [Fact]
    public void CollectResourcesShowsThePurseAndTarget()
    {
        var g = f.NewGame("A2M13");
        var p = g.S.Players[0];
        p.Purse[0] = 17;
        var o = Obj(0, Engine.Adventure.KindCollectResources, "0", "25");
        var expected = Fill(Format("OBJECTIVE_KIND_COLLECT_RESOURCES"), ("name", f.Db.ResourceInfoName(0)), ("number", 17), ("target_number", 25));
        Assert.Equal(new[] { expected }, g.ObjectiveProgressLines(o));
        // An out-of-range resource index gives no line (count 00b40b10).
        o.Params = new List<string> { "9", "25" };
        Assert.Empty(g.ObjectiveProgressLines(o));
    }

    [Fact]
    public void KillCreaturesCountsKillsSinceTheBaseline()
    {
        var g = f.NewGame("A2M13");
        var p = g.S.Players[0];
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == p.Index);
        var c = f.Core.Creatures.Values.First(x => x.Stock && x.Number > 0 && x.Name.Length > 0);
        h.Kills[c.Id] = 9;
        var o = Obj(0, Engine.Adventure.KindKillCreatures, c.Number.ToString(), "6");
        o.KillBase = 4;
        var expected = Fill(Format("OBJECTIVE_KIND_KILL_CREATURES"), ("name", c.Name), ("number", 5), ("target_number", 6));
        Assert.Equal(new[] { expected }, g.ObjectiveProgressLines(o));
    }

    [Fact]
    public void AssembleArmyListsEachRequiredCreatureAcrossThePlayersHeroes()
    {
        var g = f.NewGame("A2M13");
        var p = g.S.Players[0];
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == p.Index);
        var creatures = f.Core.Creatures.Values.Where(x => x.Stock && x.Number > 0 && x.Name.Length > 0).Take(2).ToList();
        Assert.Equal(2, creatures.Count);
        h.Army = Army.Empty();
        h.Army[0] = new Stack(creatures[0].Id, 3);
        h.Army[1] = new Stack(creatures[1].Id, 1);
        // A second hero's stack adds to the player's total; an enemy hero's does not.
        var second = Fixture.SecondHero(g, h);
        second.Army = Army.Empty();
        second.Army[0] = new Stack(creatures[0].Id, 2);
        var o = Obj(0, Engine.Adventure.KindAssembleArmy, creatures[0].Number.ToString(), "9", creatures[1].Number.ToString(), "4");
        string fmt = Format("OBJECTIVE_KIND_ASSEMBLE_ARMY");
        Assert.Equal(new[]
        {
            Fill(fmt, ("name", creatures[0].Name), ("number", 5), ("target_number", 9)),
            Fill(fmt, ("name", creatures[1].Name), ("number", 1), ("target_number", 4)),
        }, g.ObjectiveProgressLines(o));
    }

    [Fact]
    public void AdvanceHeroesCountsHeroesAtTheLevel()
    {
        var g = f.NewGame("A2M13");
        var p = g.S.Players[0];
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == p.Index);
        h.Level = 5;
        var second = Fixture.SecondHero(g, h);
        second.Level = 2;
        second.DefId = "TEST_HERO_SECOND";
        second.Name = "Second";
        var o = Obj(0, Engine.Adventure.KindAdvanceHeroes, "2", "4");
        var expected = Fill(Format("OBJECTIVE_KIND_ADVANCE_HEROES", 1), ("number", 1), ("target_number", 2), ("level", 4));
        Assert.Equal(new[] { expected }, g.ObjectiveProgressLines(o));
        // A named hero narrows the count to that hero.
        o.Params = new List<string> { "1", "4", second.DefId };
        Assert.Equal(new[] { Fill(Format("OBJECTIVE_KIND_ADVANCE_HEROES", 1), ("number", 0), ("target_number", 1), ("level", 4)) }, g.ObjectiveProgressLines(o));
    }

    [Fact]
    public void DefeatNeutralsAndCaptureObjectCountTheListedTargets()
    {
        // A private copy of the map: naming an object must not touch the fixture's shared map.
        var map = f.Loader.Load(MapCatalog.Find(f.Fs, f.Install, "A2M1")!);
        var g = Engine.Adventure.NewGame(f.Db, map, GameSetup.AllPlayers(map, 0, 7)).Game;
        var p = g.S.Players[0];
        var monster = g.Map.Objects.First(o => o.Kind == ObjectKind.Monster);
        monster.Name = "progressMonster";
        var defeat = Obj(0, Engine.Adventure.KindDefeatNeutrals, monster.Name);
        string defeatFmt = Format("OBJECTIVE_KIND_DEFEAT_NEUTRALS", 1);
        Assert.Equal(new[] { Fill(defeatFmt, ("number", 0), ("target_number", 1)) }, g.ObjectiveProgressLines(defeat));
        g.S.Obj(monster.Index).Removed = true;
        Assert.Equal(new[] { Fill(defeatFmt, ("number", 1), ("target_number", 1)) }, g.ObjectiveProgressLines(defeat));

        var target = g.Map.Objects.First(o => o.Kind == ObjectKind.Mine);
        target.Name = "progressTarget";
        var capture = Obj(0, Engine.Adventure.KindCaptureObject, target.Name);
        string captureFmt = Format("OBJECTIVE_KIND_CAPTURE_OBJECT", 1);
        Assert.Equal(new[] { Fill(captureFmt, ("number", 0), ("target_number", 1)) }, g.ObjectiveProgressLines(capture));
        g.S.Obj(target.Index).Owner = p.Index;
        Assert.Equal(new[] { Fill(captureFmt, ("number", 1), ("target_number", 1)) }, g.ObjectiveProgressLines(capture));
    }
}
