using H5.Adventure.Engine;
using H5.Adventure.Map;
using H5.Adventure.State;

namespace H5.Adventure.Tests;

/// <summary>
/// The hero's stored walk path (CSetWalkPathCmd 004308f0 → IAdvMapMovable vf 0x18 = 008dd910; read back by Space through
/// vf 0x1c, 006049d0): it is hero state, kept after a move that ends short and saved with the game.
/// </summary>
[Collection("adv")]
public class WalkPathTests(Fixture f)
{
    static AdvResult Do(Engine.Adventure g, AdvCommand c) => g.Apply(c with { Player = g.Current.Index });

    /// <summary>The current player's hero and a reachable free tile a few steps away (no object on the way).</summary>
    static (HeroState H, Tile To, List<Tile> Path) HeroWithRoute(Engine.Adventure g)
    {
        foreach (var h in g.S.Heroes.Where(x => x.Alive && !x.Garrisoned && x.Owner == g.Current.Index))
        {
            h.MovePoints = h.MaxMovePoints = 100000;
            for (int d = 4; d <= 8; d++)
                foreach (var to in new[] { h.Pos.Offset(d, 0), h.Pos.Offset(-d, 0), h.Pos.Offset(0, d), h.Pos.Offset(0, -d) })
                {
                    if (!g.Map.Floor(to.Floor)!.InBounds(to.X, to.Y) || g.ObjectsAtTile(to).Any() || g.GuardAt(to, h) != null) continue;
                    var p = g.FindPath(h, to);
                    if (p is { Count: > 4 } && p.Skip(1).All(t => g.GuardAt(t, h) == null && !g.ObjectsAtTile(t).Any())) return (h, to, p);
                }
        }
        throw new InvalidOperationException("no free route on A2M1");
    }

    [Fact]
    public void ThePlottedPathIsStoredKeptAfterAShortMoveAndSaved()
    {
        var g = f.NewGame("A2M1");
        var (h, to, path) = HeroWithRoute(g);

        Assert.True(Do(g, new SetWalkPathCmd(h.Id, to)).Ok);
        Assert.Equal(path, h.WalkPath);

        // A move that ends short (movement for two steps) keeps the rest of the path from the hero's tile on.
        h.MovePoints = g.StepCost(h, path[0], path[1]) + g.StepCost(h, path[1], path[2]);
        var r = Do(g, new MoveHeroCmd(h.Id, to) { Route = h.WalkPath });
        Assert.True(r.Ok, r.Error);
        Assert.Equal(path[2], h.Pos);
        Assert.Equal(path.Skip(2).ToList(), h.WalkPath);

        // Saved with the game.
        var back = AdvState.Deserialize(g.S.Serialize());
        Assert.Equal(h.WalkPath, back.Hero(h.Id)!.WalkPath);

        // Walked to its end, the path is gone.
        h.MovePoints = 100000;
        Assert.True(Do(g, new MoveHeroCmd(h.Id, to) { Route = h.WalkPath }).Ok);
        Assert.Equal(to, h.Pos);
        Assert.Null(h.WalkPath);
    }

    [Fact]
    public void ARouteToTheHerosOwnTileClearsThePath()
    {
        var g = f.NewGame("A2M1");
        var (h, to, _) = HeroWithRoute(g);
        Assert.True(Do(g, new SetWalkPathCmd(h.Id, to)).Ok);
        Assert.NotNull(h.WalkPath);
        Assert.True(Do(g, new SetWalkPathCmd(h.Id, h.Pos)).Ok);
        Assert.Null(h.WalkPath);
        // No walk path: nothing in the saved hero (the state of games without routes is unchanged).
        Assert.DoesNotContain("WalkPath", g.S.Serialize());
    }

    [Fact]
    public void AttackingAMonsterConsumesTheStoredRoute()
    {
        var g = f.NewGame("A2M1");
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == g.Current.Index);
        h.MovePoints = h.MaxMovePoints = 5000;
        // Stand on a free tile next to a stack and plot the route onto its tile.
        MapObject m = null!;
        bool plotted = false;
        foreach (var cand in g.Map.Objects.Where(x => x.Kind == ObjectKind.Monster && !g.S.Obj(x.Index).Removed))
        {
            var fl = g.Map.Floor(cand.Pos.Floor)!;
            for (int dx = -1; dx <= 1 && !plotted; dx++)
                for (int dy = -1; dy <= 1 && !plotted; dy++)
                {
                    if ((dx == 0 && dy == 0) || !fl.InBounds(cand.Pos.X + dx, cand.Pos.Y + dy) || fl.IsBlocked(cand.Pos.X + dx, cand.Pos.Y + dy)) continue;
                    h.Pos = new Tile(cand.Pos.X + dx, cand.Pos.Y + dy, cand.Pos.Floor);
                    h.InBoat = false;
                    h.WalkPath = null;
                    if (!Do(g, new SetWalkPathCmd(h.Id, cand.Pos)).Ok || h.WalkPath == null) continue;
                    m = cand;
                    plotted = true;
                }
            if (plotted) break;
        }
        Assert.True(plotted);
        m.Mood = "MONSTER_MOOD_AGGRESSIVE";
        m.Courage = "MONSTER_COURAGE_ALWAYS_FIGHT";
        Assert.NotEqual(m.Pos, h.Pos);

        // The fight is met before walking onto the stack's tile (the last step is paid, 008dffd0 / 008dbb40);
        // the route ends there and is consumed, so no kept path or target marker stays after the battle.
        var r = Do(g, new MoveHeroCmd(h.Id, m.Pos) { Route = h.WalkPath });
        Assert.True(r.Ok, r.Error);
        Assert.Contains(r.Events, e => e is BattleRequested);
        Assert.NotEqual(m.Pos, h.Pos);
        Assert.Null(h.WalkPath);
    }
}
