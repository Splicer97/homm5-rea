using H5.Adventure.Engine;
using H5.Adventure.State;

namespace H5.Adventure.AI;

// The computer player's answer to a Sphinx riddle (exe 004e6d30, the Sphinx entry of the dialog handler): it never
// answers wrong, picks one of the three rewards (experience, artifact, gold) and calls the guarded vf 0xc itself.
public sealed partial class OriginalAdventureAI
{
    /// <summary>
    /// Answers a pending riddle of <paramref name="h"/>: the correct slot (004e6d30 never answers wrong), the best
    /// reward by <see cref="BestSphinxReward"/> and <c>MarkUsed</c> (the AI calls the Sphinx's guarded vf 0xc after the
    /// reward, so an AI-answered Sphinx is used).
    /// </summary>
    public void AnswerSphinx(Engine.Adventure g, AdventureAiStats st, HeroState h)
    {
        if (!h.Alive || g.Current.Index != h.Owner) return;
        int sphinx = -1;
        PendingRiddle? riddle = null;
        foreach (var (index, os) in g.S.Objects)
        {
            if (os.Riddle is not { } r || r.Hero != h.Id || os.SphinxUsed) continue;
            if (g.Map.Objects.ElementAtOrDefault(index) is not { Kind: H5.Adventure.Map.ObjectKind.Sphinx }) continue;
            sphinx = index;
            riddle = r;
            break;
        }
        if (riddle == null) return;
        int reward = BestSphinxReward(g, st, h, riddle);
        Send(g, new AnswerSphinxCmd(h.Id, sphinx, riddle.Correct, reward, MarkUsed: true) { Player = h.Owner });
    }

    /// <summary>
    /// The reward evaluator 004e6cd0 (00871ac0 / 004e6c60, not decoded): the three commands are built in the order
    /// experience, artifact, gold; ours values them with the AI's own functions — experience by the level value delta
    /// (<see cref="LevelValue"/>), artifact by <see cref="ArtifactItemValue"/>, gold by <see cref="ResourceValue"/> —
    /// and takes the first (in that order) with the strictly greatest value.
    /// </summary>
    public static int BestSphinxReward(Engine.Adventure g, AdventureAiStats st, HeroState h, PendingRiddle r)
    {
        long best = long.MinValue;
        int pick = 2;
        // 2 = experience (004e9540), 1 = artifact (004e95a0), 0 = gold (004e9410).
        foreach (int reward in new[] { 2, 1, 0 })
        {
            long v;
            if (reward == 2)
            {
                int exp0 = (int)Math.Min(int.MaxValue, h.Experience);
                int exp1 = (int)Math.Min(int.MaxValue, h.Experience + r.Experience);
                v = LevelValue(g, st, exp1) - LevelValue(g, st, exp0);
            }
            else if (reward == 1)
            {
                if (r.Artifact is not { Length: > 0 }) continue;
                v = ArtifactItemValue(g, st, r.Artifact);
            }
            else
            {
                var gold = new Purse();
                gold[Purse.Gold] = r.Gold;
                v = ResourceValue(g, h.Owner, gold);
            }
            if (v > best) { best = v; pick = reward; }
        }
        return pick;
    }

    /// <summary>Test hook: <see cref="AnswerSphinx"/>.</summary>
    public void AnswerSphinxForTest(Engine.Adventure g, HeroState h)
    {
        _stats ??= AdventureAiStats.Load(g.Core);
        AnswerSphinx(g, _stats, h);
    }
}
