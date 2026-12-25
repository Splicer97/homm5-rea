using H5.Core.Data;

namespace H5.Combat;

// Keep the serialized skill key so existing Sanctuary heroes retain their mastery.
public static class Honor
{
    public const string Skill = "HERO_SKILL_DEPTHS_HUNTER";
    public const string Code = "HERO_SKILL_SAMURAI_CODE";
    public const string Spirit = "HERO_SKILL_UNBROKEN_SPIRIT";
    public const string Harmony = "HERO_SKILL_INNER_HARMONY";
    public const string Empire = "HERO_SKILL_ETERNAL_EMPIRE";

    public static int Capacity(HeroState h) => h.Town != Towns.Naga ? 0 : h.SkillLevel(Skill) switch
    {
        Mastery.Basic => 50, Mastery.Advanced => 75, Mastery.Expert or Mastery.Ultimate => 100, _ => 0
    };

    internal static int Gain(Mastery m) => m switch
    {
        Mastery.Basic => 10, Mastery.Advanced => 12, Mastery.Expert => 15, Mastery.Ultimate => 20, _ => 0
    };
}

public sealed partial class Battle
{
    public bool CanActivateHonor(int side) =>
        side is 0 or 1 && S.Phase == BattlePhase.Combat && S.Active == Actor.Hero(side)
        && S.Heroes[side] is { Present: true, Fled: false, HonorPoints: >= 25, HonorTier: 0 } h
        && Honor.Capacity(h) > 0;

    // S.Time is measured in initiative-10 turns. A target, not the attacking stack,
    // owns the stamp: multi-strikes and splitting an army cannot farm one target.
    internal void EarnHonor(Unit attacker, Unit target, bool retaliation)
    {
        if (attacker.Town != Towns.Naga || attacker.Side == target.Side || attacker.Kind != UnitKind.Creature
            || attacker.Summoned || attacker.IsClone || target.Kind != UnitKind.Creature
            || target.Summoned || target.IsClone || Controller(attacker) != attacker.Side) return;
        var h = S.Heroes[attacker.Side];
        int cap = Honor.Capacity(h);
        if (!h.Present || cap == 0 || (retaliation && !h.HasPerk(Honor.Code))) return;
        int round = 1 + (int)Math.Floor(S.Time + 1e-9);
        if (target.HonorRound == round) return;
        target.HonorRound = round;
        int gain = Honor.Gain(h.SkillLevel(Honor.Skill));
        h.HonorPoints = Math.Min(cap, h.HonorPoints + (retaliation ? gain / 2 : gain));
    }

    string? DoHonor(ActivateHonorCmd cmd)
    {
        if (!CanActivateHonor(cmd.Side)) return "Honor is unavailable";
        var h = S.Heroes[cmd.Side];
        h.HonorTier = Math.Min(4, h.HonorPoints / 25);
        h.HonorPoints = h.HasPerk(Honor.Harmony) ? h.HonorPoints / 5 : 0;
        h.HonorUntil = S.Time + (h.HonorTier == 4 && h.HasPerk(Honor.Empire) ? 1.5 : 1);
        RefreshHonorHealth(cmd.Side);
        Emit(new AbilityTriggered(Actor.Hero(cmd.Side), Honor.Skill, Actor.Hero(cmd.Side)));
        return null; // Free action: do not advance ATB.
    }

    int HonorLevel(Unit u) => u.Town == Towns.Naga && u.Kind == UnitKind.Creature
        ? S.Heroes[u.Side].HonorTier : 0;

    internal void ExpireHonor()
    {
        foreach (var h in S.Heroes)
            if (h.HonorTier > 0 && S.Time + 1e-9 >= h.HonorUntil)
            {
                h.HonorTier = 0;
                h.HonorUntil = null;
                RefreshHonorHealth(h.Side);
            }
    }

    void RefreshHonorHealth(int side)
    {
        foreach (var u in S.Units)
        {
            if (u.Side != side || u.Town != Towns.Naga || u.Kind != UnitKind.Creature) continue;
            int old = u.MaxHealthCache;
            RefreshHealth(u);
            // Preserve the wound on the top creature, never resurrect or kill on expiry.
            if (u.Count > 0 && old > 0)
                u.TopHealth = Math.Clamp(u.TopHealth + u.MaxHealthCache - old, 1, u.MaxHealthCache);
        }
    }

    void HonorShield(Unit attacker, Unit target, int lost)
    {
        int tier = HonorLevel(target);
        if (tier < 3 || lost <= 0 || attacker.Side == target.Side || !attacker.Alive || attacker.Kind != UnitKind.Creature) return;
        DealPerkElementalDamage(attacker, lost * 0.1, "SPELL_ICE_BOLT", target.Id, "HONOR_FROST_SHIELD");
        if (tier == 4 && attacker.Alive)
            attacker.HonorSlowed = true;
    }
}
