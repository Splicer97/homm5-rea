using H5.Adventure.Engine;
using H5.Adventure.Map;
using H5.Adventure.State;
using H5.Core.Data;

namespace H5.Adventure.Tests;

/// <summary>
/// Crown of the Deep: a faction chosen in the custom-game setup converts the player's fixed-race map towns, and the
/// map keeps its authored race/type so reusing the map (or listing its factions again) does not lose it.
/// </summary>
[Collection("adv")]
public class TownRaceConversionTests(Fixture f)
{
    static AdvMap FreshMap(Fixture f)
    {
        var r = MapCatalog.Find(f.Fs, f.Install, "A2M1");
        Assert.NotNull(r);
        return f.Loader.Load(r!);
    }

    [Fact]
    public void ChosenFactionConvertsFixedStartTowns()
    {
        var map = FreshMap(f);
        map.IsRmgMap = true;
        var mapPlayer = map.Players.First(p => p.Active && p.CanBeHuman);
        var placed = map.Objects.First(o => o.Kind == ObjectKind.Town && o.Owner == mapPlayer.Index
            && o.PlacedTownType is { Length: > 0 } t && t != "TOWN_RANDOM_TYPE");
        string original = placed.PlacedTownType!;
        string target = f.Db.SharedGroup("TOWN_ANY")
            .Select(p => f.Db.Catalog.Get(p).TownType ?? "")
            .First(t => t.Length > 0 && t != original && t != "TOWN_RANDOM_TYPE");
        var setup = GameSetup.SinglePlayer(map, 7, mapPlayer.Index);
        setup.Players.Single(p => p.MapPlayer == mapPlayer.Index).Race = target;

        var (game, _) = Engine.Adventure.NewGame(f.Db, map, setup);

        var owned = game.S.Towns.Where(t => t.Owner == mapPlayer.Index).ToList();
        Assert.NotEmpty(owned);
        Assert.All(owned, t => Assert.Equal(target, t.Type));
        // The authored type stays on the map object for the custom-game faction list.
        Assert.Equal(original, placed.PlacedTownType);
        // The shared object and its footprint follow the new faction.
        var shared = f.Db.SharedGroup("TOWN_ANY").First(p => f.Db.Catalog.Get(p).TownType == target);
        Assert.Equal(shared, placed.SharedPath);
        Assert.Equal(target, placed.TownType);
    }

    [Fact]
    public void StockMapKeepsItsAuthoredTownRaceWhenAnotherRaceIsChosen()
    {
        var map = FreshMap(f);
        var mapPlayer = map.Players.First(p => p.Active && p.CanBeHuman);
        var town = map.Objects.First(o => o.Kind == ObjectKind.Town && o.Owner == mapPlayer.Index
            && o.PlacedTownType is { Length: > 0 } t && t != "TOWN_RANDOM_TYPE");
        string original = town.PlacedTownType!;
        string target = f.Db.SharedGroup("TOWN_ANY")
            .Select(p => f.Db.Catalog.Get(p).TownType ?? "")
            .First(t => t.Length > 0 && t != original && t != "TOWN_RANDOM_TYPE");
        var setup = GameSetup.SinglePlayer(map, 7, mapPlayer.Index);
        setup.Players.Single(p => p.MapPlayer == mapPlayer.Index).Race = target;

        var (game, _) = Engine.Adventure.NewGame(f.Db, map, setup);

        Assert.All(game.S.Towns.Where(t => t.Owner == mapPlayer.Index), t => Assert.Equal(original, t.Type));
        Assert.Equal(target, game.S.Players.Single(p => p.Index == mapPlayer.Index).Race);
        Assert.Equal(original, town.TownType);
    }

    [Fact]
    public void SecondGameOnTheSameMapStartsFromTheAuthoredTowns()
    {
        var map = FreshMap(f);
        map.IsRmgMap = true;
        var mapPlayer = map.Players.First(p => p.Active && p.CanBeHuman);
        var town = map.Objects.First(o => o.Kind == ObjectKind.Town && o.Owner == mapPlayer.Index
            && o.PlacedTownType is { Length: > 0 } t && t != "TOWN_RANDOM_TYPE");
        string original = town.PlacedTownType!;
        string target = f.Db.SharedGroup("TOWN_ANY")
            .Select(p => f.Db.Catalog.Get(p).TownType ?? "")
            .First(t => t.Length > 0 && t != original && t != "TOWN_RANDOM_TYPE");

        var first = GameSetup.SinglePlayer(map, 7, mapPlayer.Index);
        first.Players.Single(p => p.MapPlayer == mapPlayer.Index).Race = target;
        Journey(first);
        Assert.Equal(target, town.TownType);

        // The same map object reused by a second new game: the authored town is restored before conversion.
        var second = GameSetup.SinglePlayer(map, 8, mapPlayer.Index);
        second.Players.Single(p => p.MapPlayer == mapPlayer.Index).Race = original;
        var (game2, _) = Engine.Adventure.NewGame(f.Db, map, second);
        Assert.Equal(original, town.TownType);
        Assert.Equal(original, town.PlacedTownType);
        Assert.All(game2.S.Towns.Where(t => t.Owner == mapPlayer.Index), t => Assert.Equal(original, t.Type));

        void Journey(GameSetup s) => Engine.Adventure.NewGame(f.Db, map, s);
    }
}
