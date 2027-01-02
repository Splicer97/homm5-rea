using System.Text.Json;
using System.Text.Json.Nodes;
using H5.Adventure.Engine;

namespace H5.Save;

/// <summary>
/// The start info kept by <see cref="AdventureSession.StartSetup"/> (H5_Game.exe game info +0x624:
/// the setup model with every slot's state, colour, race, hero and bonus, the difficulty and flags)
/// written into the save's client part. A loaded game restarts from the same slot choices, not just
/// from its map and difficulty. Campaign missions keep their carry-over in the campaign profile, so
/// CampaignExtras is not needed here.
/// </summary>
public static class StartInfo
{
    const int Version = 1;

    public static string? Write(GameSetup? setup) => ToJson(setup)?.ToJsonString();

    public static JsonObject? ToJson(GameSetup? setup)
    {
        if (setup == null) return null;
        var players = new JsonArray();
        foreach (var p in setup.Players)
            players.Add(new JsonObject
            {
                ["mapPlayer"] = p.MapPlayer, ["human"] = p.Human, ["race"] = p.Race,
                ["startHero"] = p.StartHero, ["bonus"] = p.Bonus,
            });
        return new JsonObject
        {
            ["version"] = Version, ["difficulty"] = setup.Difficulty, ["campaign"] = setup.Campaign,
            ["networked"] = setup.Networked, ["ghostMode"] = setup.GhostMode, ["players"] = players,
        };
    }

    public static GameSetup? Read(string? json)
    {
        if (string.IsNullOrWhiteSpace(json)) return null;
        try { return FromJson(JsonNode.Parse(json)); }
        catch (Exception e) when (e is JsonException or InvalidOperationException or FormatException) { return null; }
    }

    public static GameSetup? FromJson(JsonNode? node)
    {
        if (node is not JsonObject o) return null;
        int version = o["version"]?.GetValue<int>() ?? 0;
        if (version != Version || o["players"] is not JsonArray players) return null;
        var setup = new GameSetup
        {
            Difficulty = o["difficulty"]?.GetValue<int>() ?? 1,
            Campaign = o["campaign"]?.GetValue<bool>() ?? false,
            Networked = o["networked"]?.GetValue<bool>() ?? false,
            GhostMode = o["ghostMode"]?.GetValue<bool>() ?? false,
        };
        foreach (var item in players.OfType<JsonObject>())
            setup.Players.Add(new PlayerSetup
            {
                MapPlayer = item["mapPlayer"]?.GetValue<int>() ?? 0,
                Human = item["human"]?.GetValue<bool>() ?? false,
                Race = item["race"]?.GetValue<string>(),
                StartHero = item["startHero"]?.GetValue<string>(),
                Bonus = item["bonus"] is { } bonus ? bonus.GetValue<int>() : null,
            });
        return setup.Players.Count > 0 ? setup : null;
    }
}
