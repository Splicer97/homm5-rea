using System.Globalization;
using H5.Adventure.Map;
using H5.Adventure.State;

namespace H5.Adventure.Engine;

/// <summary>
/// The progress comment lines of an active objective (CObjective +0xb0, shown by 005b4e30 under the objective's
/// description). The formats are GameMechanics/RefTables/ObjectivesInfo ProgressCommentsFileRefs
/// (Text/Game/Objectives/Progress/*.txt): Momentary for the kinds without a numeric progress, and the specific
/// line for the kinds whose condition exposes one.
/// </summary>
public sealed partial class Adventure
{
    static string FillFormat(string fmt, params (string Name, object Value)[] values)
    {
        foreach (var (name, value) in values)
            fmt = fmt.Replace($"<value={name}>", Convert.ToString(value, CultureInfo.InvariantCulture) ?? "");
        return fmt;
    }

    /// <summary>The progress lines shown under an active objective's description; empty for any other state.</summary>
    public IReadOnlyList<string> ObjectiveProgressLines(ObjectiveRt o)
    {
        if (o.State != ObjActive || o.Kind < 0 || o.Kind >= KindNames.Length) return Array.Empty<string>();
        var formats = Db?.ObjectiveProgressFormats("OBJECTIVE_KIND_" + KindNames[o.Kind]) ?? Array.Empty<string>();
        if (formats.Count == 0) return Array.Empty<string>();
        string Generic() => formats[0];
        string Specific() => formats.Count > 1 ? formats[1] : formats[0];

        if (PlayerByIndex(o.Player) is not { } p) return Array.Empty<string>();
        var prm = o.Params;
        var lines = new List<string>();

        switch (o.Kind)
        {
            case KindCollectResources:
            {
                // 00b40b10: one line for a valid resource index 0..6; number = the player's purse, target = amount.
                int r = ObjInt(prm, 0, 0);
                if (r is < 0 or >= 7) return lines;
                int target = ObjInt(prm, 1, 1);
                lines.Add(FillFormat(Generic(), ("name", Db?.ResourceInfoName(r) ?? ""), ("number", p.Purse[r]), ("target_number", target)));
                return lines;
            }
            case KindKillCreatures:
            {
                // 00b455a0 / 00b427f0 / 00b42840: kills since the baseline, against the required count.
                var creature = KillCreature(o);
                if (creature == null) return lines;
                int target = ObjInt(prm, 1, 0);
                int number = Math.Max(0, KilledCount(p.Index, creature) - o.KillBase);
                string name = Core.Creatures.TryGetValue(creature, out var def) && def.Name.Length > 0 ? def.Name : creature;
                lines.Add(FillFormat(Generic(), ("name", name), ("number", number), ("target_number", target)));
                return lines;
            }
            case KindAssembleArmy:
            {
                // 00b44950 / 00b43c60: one line per required creature; number = the creature across the player's heroes.
                var need = ArmyRequirement(AsQuest(o));
                foreach (var (creature, target) in need)
                {
                    int number = S.Heroes.Where(h => h.Alive && h.Owner == p.Index)
                        .Sum(h => h.Army.Where(st => st != null && st.Creature == creature && st.Count > 0).Sum(st => st!.Count));
                    string name = Core.Creatures.TryGetValue(creature, out var def) && def.Name.Length > 0 ? def.Name : creature;
                    lines.Add(FillFormat(Specific(), ("name", name), ("number", number), ("target_number", target)));
                }
                return lines;
            }
            case KindAdvanceHeroes:
            {
                // 00b45420 / 00b425e0: (number, level, hero name) — the heroes at the level out of the required number.
                if (prm.Count == 0) { lines.Add(Generic()); return lines; }
                int target = Math.Max(1, ObjInt(prm, 0, 0));
                int level = prm.Count > 1 ? Math.Clamp(ObjInt(prm, 1, 0), 0, 40) : 1;
                string? heroName = prm.Count > 2 && prm[2].Length > 0 ? prm[2] : null;
                int number = S.Heroes.Count(h => h.Alive && h.Owner == p.Index && h.Level >= level &&
                    (heroName == null || h.DefId == heroName || h.Name == heroName));
                lines.Add(FillFormat(Specific(), ("number", number), ("target_number", target), ("level", level)));
                return lines;
            }
            case KindDefeatNeutrals:
            {
                // Every parameter names a monster object; the line counts those already gone.
                var names = prm.Where(n => n.Length > 0).ToList();
                if (names.Count == 0) { lines.Add(Generic()); return lines; }
                int number = names.Count(n => Map.Objects.Where(m => m.Kind == ObjectKind.Monster && m.Name == n)
                    .All(m => S.Obj(m.Index).Removed));
                lines.Add(FillFormat(Specific(), ("number", number), ("target_number", names.Count)));
                return lines;
            }
            case KindCaptureObject:
            {
                var names = prm.Where(n => n.Length > 0).ToList();
                if (names.Count == 0) { lines.Add(Generic()); return lines; }
                int number = names.Count(n => ObjectOwner(n) is var owner && owner >= 0 && Allied(owner, p.Index));
                lines.Add(FillFormat(Specific(), ("number", number), ("target_number", names.Count)));
                return lines;
            }
            default:
                // MANUAL and every kind without a numeric progress format: the generic "not yet completed" line.
                lines.Add(Generic());
                return lines;
        }
    }
}
