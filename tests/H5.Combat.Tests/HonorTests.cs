using H5.Core.Data;

namespace H5.Combat.Tests;

[Collection("game")]
public class HonorTests(GameDataFixture f)
{
    Battle Fight(Mastery mastery = Mastery.Expert)
    {
        var b = f.Duel("CREATURE_PEASANT", 100, "CREATURE_PEASANT", 1000, 7, new Cell(4, 4), new Cell(5, 4));
        b.Begin();
        var hero = b.S.Heroes[0];
        hero.Present = true;
        hero.Town = b.S.Units[0].Town = Towns.Naga;
        hero.Skills.Add(new(Honor.Skill, mastery));
        b.S.Active = Actor.Hero(0);
        return b;
    }

    [Theory]
    [InlineData(Mastery.Basic, 10, 50)]
    [InlineData(Mastery.Advanced, 12, 75)]
    [InlineData(Mastery.Expert, 15, 100)]
    [InlineData(Mastery.Ultimate, 20, 100)]
    public void FirstStrikePerTargetPerFixedRound(Mastery mastery, int gain, int cap)
    {
        var b = Fight(mastery);
        var h = b.S.Heroes[0];
        var a = b.S.Units[0];
        var t = b.S.Units[1];
        b.S.Time = 0.1;
        b.EarnHonor(a, t, true);
        Assert.Equal(0, h.HonorPoints);
        b.EarnHonor(a, t, false);
        b.S.Time = 0.999;
        b.EarnHonor(a, t, false);
        Assert.Equal(gain, h.HonorPoints);
        b.S.Time = 1;
        h.Perks.Add(Honor.Code);
        b.EarnHonor(a, t, true);
        Assert.Equal(gain + gain / 2, h.HonorPoints);
        a.Summoned = true;
        b.S.Time++;
        b.EarnHonor(a, t, false);
        Assert.Equal(gain + gain / 2, h.HonorPoints);
        a.Summoned = false;
        for (int i = 0; i < 10; i++) { b.S.Time++; b.EarnHonor(a, t, false); }
        Assert.Equal(cap, h.HonorPoints);
    }

    [Theory]
    [InlineData(25, 2, 100)]
    [InlineData(50, 3, 105)]
    [InlineData(75, 4, 110)]
    [InlineData(100, 5, 110)]
    public void FreeActionRoundTripAndExpiry(int points, int defense, int hp)
    {
        var b = Fight();
        var h = b.S.Heroes[0];
        var a = b.S.Units[0];
        a.TopHealth = a.MaxHealthCache = a.BaseHealth = 100;
        int original = b.DefenceOf(a);
        var cmd = new ActivateHonorCmd { Side = 0 };
        Assert.False(b.Apply(cmd).Ok);
        h.HonorPoints = points;
        Assert.False(b.Apply(cmd with { Side = 1 }).Ok);
        Assert.True(b.Apply(MessageJson.DeserializeCommand(MessageJson.Serialize(cmd))).Ok);
        Assert.Equal(Actor.Hero(0), b.S.Active);
        Assert.Equal(0, h.HonorPoints);
        Assert.Equal(original + defense, b.DefenceOf(a));
        Assert.Equal(hp, a.TopHealth);
        Assert.Equal(hp, a.MaxHealthCache);
        Assert.Equal(points / 25, b.S.Clone().Heroes[0].HonorTier);
        h.HonorPoints = 50;
        Assert.False(b.Apply(cmd).Ok);
        b.S.Time += 1;
        b.ExpireHonor();
        Assert.Equal(original, b.DefenceOf(a));
        Assert.Equal(100, a.MaxHealthCache);
        Assert.Equal(100, a.TopHealth);
    }

    [Fact]
    public void OrdinaryAttackAndShieldUseCombatPipeline()
    {
        var b = Fight();
        var a = b.S.Units[0];
        var t = b.S.Units[1];
        var h = b.S.Heroes[0];
        h.HonorPoints = 100;
        h.Perks.AddRange([Honor.Empire, Honor.Harmony]);
        double start = b.S.Time;
        Assert.True(b.Apply(new ActivateHonorCmd { Side = 0 }).Ok);
        Assert.Equal(20, h.HonorPoints);
        Assert.Equal(start + 1.5, h.HonorUntil);
        b.S.Active = a.Id;
        var result = b.Apply(new AttackCmd(a.Id, t.Id) { Side = 0 });
        Assert.True(result.Ok, result.Error);
        Assert.Equal(35, h.HonorPoints);
        Assert.Contains("HONOR_FROST_SHIELD", MessageJson.Serialize(result.Events));
    }

    [Fact]
    public void SylvanCannotActivateHonor()
    {
        var b = Fight();
        var h = b.S.Heroes[0];
        h.Town = Towns.Sylvan;
        h.HonorPoints = 50;
        Assert.False(b.Apply(new ActivateHonorCmd { Side = 0 }).Ok);
    }
}
