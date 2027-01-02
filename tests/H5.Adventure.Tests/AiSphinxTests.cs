using H5.Adventure.AI;
using H5.Adventure.Engine;
using H5.Adventure.Map;
using H5.Adventure.State;

namespace H5.Adventure.Tests;

/// <summary>
/// AI answers to Sphinx riddles (004e6d30: never wrong, reward by the evaluator, guarded vf 0xc called so the Sphinx is
/// used).
/// </summary>
[Collection("adv")]
public class AiSphinxTests(Fixture f)
{
    [Fact]
    public void BestRewardPicksTheMostValuableOption()
    {
        var g = f.NewGame("A2M7");
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == g.Current.Index);
        var st = AdventureAiStats.Load(f.Core);
        PendingRiddle R(int exp, int gold, string? art) => new()
        {
            Hero = h.Id, Question = "q", Answers = new[] { "a", "b", "c" }, Correct = 1,
            Experience = exp, Gold = gold, Artifact = art,
        };
        Assert.Equal(0, OriginalAdventureAI.BestSphinxReward(g, st, h, R(0, 1000000, null)));
        Assert.Equal(2, OriginalAdventureAI.BestSphinxReward(g, st, h, R(1000000, 0, null)));
        Assert.Equal(1, OriginalAdventureAI.BestSphinxReward(g, st, h, R(0, 0, "BOOTS_OF_SPEED")));
    }

    [Fact]
    public void AnAiAnswersItsRiddleCorrectlyAndUsesTheSphinx()
    {
        var g = f.NewGame("A2M7");
        var p = g.Current;
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == p.Index);
        var sx = g.Map.Objects.First(o => o.Kind == ObjectKind.Sphinx);
        h.Pos = sx.ActiveTiles.FirstOrDefault(sx.Pos);
        g.InteractWithObject(h, sx.Index);
        var r = g.S.Obj(sx.Index).Riddle!;
        int gold = p.Purse[Purse.Gold];
        long exp = h.Experience;
        int reward = OriginalAdventureAI.BestSphinxReward(g, AdventureAiStats.Load(f.Core), h, r);
        new OriginalAdventureAI().AnswerSphinxForTest(g, h);
        Assert.Null(g.S.Obj(sx.Index).Riddle);
        Assert.True(g.S.Obj(sx.Index).SphinxUsed);
        if (reward == 0) Assert.Equal(gold + r.Gold, p.Purse[Purse.Gold]);
        else if (reward == 1) Assert.Contains(r.Artifact!, h.Artifacts.Concat(h.Backpack));
        else Assert.True(h.Experience > exp);
    }

    [Fact]
    public void AnAiTurnsAnswerToTheSphinxItVisits()
    {
        var g = f.NewGame("A2M7");
        var p = g.Current;
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == p.Index && !x.Garrisoned);
        foreach (var x in g.S.Heroes.Where(x => x.Owner == p.Index)) x.AiEnabled = x == h;
        h.InTown = -1; h.Garrisoned = false;
        var sx = g.Map.Objects.First(o => o.Kind == ObjectKind.Sphinx);
        foreach (var m in g.Map.Objects.Where(o => o.Kind == ObjectKind.Monster)) g.S.Obj(m.Index).Removed = true;
        var entrance = sx.ActiveTiles.FirstOrDefault(sx.Pos);
        // The Sphinx's approach is found from a walkable neighbour (the map's own hero may start elsewhere).
        var start = new[] { (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1) }
            .Select(d => entrance.Offset(d.Item1, d.Item2))
            .First(t => { h.Pos = t; return g.FindPath(h, entrance, guardRatio: true) is { Count: >= 2 }; });
        h.Pos = start;
        h.MovePoints = 1000;
        h.AiMoveTarget = entrance;
        new OriginalAdventureAI().PlayTurn(g, 7);
        Assert.True(g.S.Obj(sx.Index).SphinxUsed);
        Assert.Null(g.S.Obj(sx.Index).Riddle);
    }
}
