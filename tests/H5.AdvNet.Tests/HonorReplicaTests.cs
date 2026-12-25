using H5.Combat;
using H5.Core.Data;
using System.Text.Json.Nodes;

namespace H5.AdvNet.Tests;

public class HonorReplicaTests
{
    [Fact]
    public void FreeActivationKeepsBothReplicasOnTheSameHeroTurn()
    {
        var core = Env.Maps.Db.Core;
        var state = BattleSetup.Create(core,
            new ArmySetup { Army = { new ArmySlot("CREATURE_PEASANT", 50) } },
            new ArmySetup { Army = { new ArmySlot("CREATURE_PEASANT", 50) } },
            37, obstacles: Array.Empty<Cell>(), skipTactics: true);
        var h = state.Heroes[0];
        h.Present = true;
        h.Town = state.Units[0].Town = Towns.Naga;
        h.Skills.Add(new(Honor.Skill, Mastery.Expert));
        h.HonorPoints = 75;
        var host = new NetBattle(core, state, [0, 1], 0, new GreedyBattleAI(), 0);
        var clients = host.Start().Values.Select(v => new BattleReplica(core, v["start"]!.AsObject())).ToArray();
        void Send(BattleCommand cmd)
        {
            var updates = new List<JsonObject>();
            Assert.Null(host.ApplyHuman(host.Battle.SideToAct!.Value, cmd, updates, 10));
            foreach (var client in clients)
            {
                foreach (var update in updates) client.Apply(update);
                Assert.False(client.Desynced);
            }
        }
        for (int i = 0; i < 10 && state.Active != Actor.Hero(0); i++) Send(new DefendCmd(state.Active!.Value));
        Assert.Equal(Actor.Hero(0), state.Active);
        Send(new ActivateHonorCmd());
        Assert.All(clients, client =>
        {
            Assert.Equal(Actor.Hero(0), client.Battle.State.Active);
            Assert.Equal(3, client.Battle.State.Heroes[0].HonorTier);
        });
    }
}
