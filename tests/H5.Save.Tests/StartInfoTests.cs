using H5.Adventure.Engine;
using H5.Save;

namespace H5.Save.Tests;

/// <summary>The start info saved with a game so Restart Mission keeps the setup model's choices.</summary>
public class StartInfoTests
{
    static GameSetup Sample()
    {
        var s = new GameSetup { Difficulty = 3 };
        s.Players.Add(new PlayerSetup { MapPlayer = 0, Human = true, Race = "TOWN_ACADEMY", StartHero = "Hero1", Bonus = 2 });
        s.Players.Add(new PlayerSetup { MapPlayer = 2, Human = false, Race = null, StartHero = null, Bonus = 3 });
        return s;
    }

    [Fact]
    public void RoundTripsEverySlotsChoicesAndFlags()
    {
        var setup = Sample();
        setup.Networked = true; setup.GhostMode = true; setup.Campaign = true;
        var back = StartInfo.Read(StartInfo.Write(setup));
        Assert.NotNull(back);
        Assert.Equal(3, back!.Difficulty);
        Assert.True(back.Campaign);
        Assert.True(back.Networked);
        Assert.True(back.GhostMode);
        Assert.Equal(setup.Players.Select(p => (p.MapPlayer, p.Human, p.Race, p.StartHero, p.Bonus)),
            back.Players.Select(p => (p.MapPlayer, p.Human, p.Race, p.StartHero, p.Bonus)));
    }

    [Fact]
    public void RestartFromLoadedStartInfoKeepsTheChoicesWithANewSeed()
    {
        var back = StartInfo.Read(StartInfo.Write(Sample()))!;
        var again = back.Restart(99);
        Assert.Equal(99UL, again.Seed);
        Assert.Equal(3, again.Difficulty);
        Assert.Equal(back.Players.Select(p => (p.MapPlayer, p.Human, p.Race, p.StartHero, p.Bonus)),
            again.Players.Select(p => (p.MapPlayer, p.Human, p.Race, p.StartHero, p.Bonus)));
    }

    [Fact]
    public void MissingOrUnsupportedDataIsIgnored()
    {
        Assert.Null(StartInfo.Write(null));
        Assert.Null(StartInfo.Read(null));
        Assert.Null(StartInfo.Read(""));
        Assert.Null(StartInfo.Read("{broken"));
        Assert.Null(StartInfo.Read("{\"version\":99,\"players\":[]}"));
        Assert.Null(StartInfo.Read("{\"version\":1,\"players\":[]}"));
    }
}
