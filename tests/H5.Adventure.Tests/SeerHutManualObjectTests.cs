using H5.Adventure.Engine;
using H5.Adventure.Map;
using H5.Adventure.State;

namespace H5.Adventure.Tests;

/// <summary>
/// Seer Huts whose map record has AwardType AWARD_NONE (the stored Quest Kind defaults to OBJECTIVE_KIND_MANUAL):
/// 004f2b50 builds no objectives, so they are plain map objects driven by OBJECT_TOUCH Lua triggers. A2C2M4 has h1..h3,
/// A2S1 butar_hut and A2S3 hut. Visiting one must not open a Seer Hut box (no UNKNOWN_FORMAT quest) or accept a quest.
/// </summary>
[Collection("adv")]
public class SeerHutManualObjectTests(Fixture f)
{
    [Theory]
    [InlineData("A2C2M4")]
    [InlineData("A2S1")]
    [InlineData("A2S3")]
    public void AwardlessManualSeerHutIsAPlainObject(string mapId)
    {
        var g = f.NewGame(mapId);
        var p = g.Current;
        var h = g.S.Heroes.First(x => x.Alive && x.Owner == p.Index);
        var hut = g.Map.Objects.First(o => o.Kind == ObjectKind.SeerHut && o.Quest?.Objective.Kind == "OBJECTIVE_KIND_MANUAL" &&
                                            o.Quest.AwardType == "AWARD_NONE");
        Assert.False(Engine.Adventure.SeerHutHasQuest(hut));
        Assert.False(g.SeerQuestMet(h, hut.Index));
        Assert.False(g.Apply(new AcceptSeerQuestCmd(h.Id, hut.Index) { Player = p.Index }).Ok);
        Assert.False(g.Apply(new CompleteSeerQuestCmd(h.Id, hut.Index) { Player = p.Index }).Ok);

        h.Pos = hut.ActiveTiles.FirstOrDefault(hut.Pos);
        var ev = g.Apply(new MoveHeroCmd(h.Id, h.Pos) { Player = h.Owner }).Events.OfType<ObjectVisited>().ToList();
        Assert.Contains(ev, e => e.Object == hut.Index && e.What == hut.Shared.Type);
        Assert.DoesNotContain(ev, e => e.Object == hut.Index && e.What.StartsWith("seerhut"));
        Assert.DoesNotContain(p.Index, g.S.Obj(hut.Index).QuestTakenBy);
    }

    [Fact]
    public void AwardedSeerHutStillHasAQuest()
    {
        var g = f.NewGame("A2S4");
        var hut = g.Map.Objects.First(o => o.Kind == ObjectKind.SeerHut && o.Quest?.AwardType != "AWARD_NONE");
        Assert.True(Engine.Adventure.SeerHutHasQuest(hut));
    }
}
