using H5.AdvNet;
using H5.Adventure.Map;

namespace H5.AdvNet.Tests;

/// <summary>
/// Custom-game faction list rules with Crown of the Deep's ninth faction and RMG / previously converted maps.
/// </summary>
public class CustomGameRaceListTests
{
    [Fact]
    public void RmgMapsOfferEveryAvailableFaction()
    {
        var lm = Env.Maps.Load(new AdvNetSettings { Map = "A2M1" });
        bool hasNaga = lm.Db.Buildings.ContainsKey("TOWN_NAGA");
        var expected = CustomGameSetup.AllRaces.Where(r => r != "TOWN_NAGA" || hasNaga).ToList();

        // A2M1 has fixed-race Haven towns: without the RMG flag the player only gets the authored faction (+ Naga).
        var fixedSetup = new CustomGameSetup(lm.Map, lm.Db, "Me", false);
        Assert.DoesNotContain("TOWN_ACADEMY", fixedSetup.Slots[0].Races);

        // A random map / saved RMG map lets the player pick every faction; Adventure.Setup converts the start town.
        lm.Map.IsRmgMap = true;
        var rmg = new CustomGameSetup(lm.Map, lm.Db, "Me", false);
        Assert.Equal(expected, rmg.Slots[0].Races);
    }

    [Fact]
    public void FactionListUsesTheAuthoredTownTypeAfterAConversion()
    {
        var lm = Env.Maps.Load(new AdvNetSettings { Map = "A2M1" });
        var town = lm.Map.Objects.First(o => o.Kind == ObjectKind.Town && o.Owner == 0
            && o.PlacedTownType is { Length: > 0 } t && t != "TOWN_RANDOM_TYPE");
        string authored = town.PlacedTownType!;
        // Simulate an earlier game converting the town in memory.
        town.TownType = authored == "TOWN_HEAVEN" ? "TOWN_ACADEMY" : "TOWN_HEAVEN";

        var setup = new CustomGameSetup(lm.Map, lm.Db, "Me", false);
        var races = setup.Slots[0].Races;
        Assert.Contains(authored, races);
        Assert.DoesNotContain(town.TownType, races);
    }
}
