using Godot;
using H5.Adventure.Engine;
using H5.Adventure.State;
using H5Reborn.Ui;

namespace H5Reborn.Town;

/// <summary>
/// Sanctuary Garden of Silence (TB_SPECIAL_6): a stock-styled town sub-screen (UI/GardenOfSilence) where a
/// Sanctuary hero may spend gold once a week for +2 Attack, Defence or Spell Power until the week ends.
/// </summary>
public sealed partial class SilentGardenScreen : TownSubScreen
{
    const string TextRoot = "Text/UI/GardenOfSilence/";

    public SilentGardenScreen(TownScreen owner) : base(owner, "UI/GardenOfSilence.(WindowScreen).xdb")
    {
        // Block clicks outside the panel from reaching the town scene behind the modal screen.
        var blocker = new ColorRect
        {
            Name = "Modal", AnchorRight = 1, AnchorBottom = 1, Color = new Color(0, 0, 0, 0),
            MouseFilter = MouseFilterEnum.Stop,
        };
        AddChild(blocker);
        MoveChild(blocker, 0);
        for (int row = 0; row < 2; row++)
            for (int i = 1; i <= 3; i++)
            {
                int r = row, path = i;
                if (Ui.Find($"Hero{r}_Path{path}") is { } button) button.Clicked += _ => Choose(r, path);
            }
        if (Ui.Find("Close") is { } close) close.Clicked += _ => Close();
    }

    static string Text(string name) => UiResources.Instance.Text(TextRoot + name + ".txt") ?? "";

    HeroState[] Heroes() => new[] { Owner.VisitingHero(), Owner.GarrisonHero() }
        .OfType<HeroState>()
        .Where(h => h.Town == "TOWN_NAGA" && h.Owner == Owner.Town.Owner)
        .ToArray();

    void Choose(int row, int path)
    {
        var heroes = Heroes();
        if (row >= heroes.Length) return;
        Apply(new GardenCmd(Owner.Town.Object, heroes[row].Id, path));
    }

    public override void Refresh()
    {
        base.Refresh();
        var game = Owner.Session.Game;
        var heroes = Heroes();
        Ui.Find("Body")?.SetValue("cost", H5.Adventure.Engine.Adventure.GardenCost.ToString());
        Ui.Find("Body")?.SetValue("gold", Text("Gold"));
        Ui.SetVisible("Empty", heroes.Length == 0);
        bool poor = game.Current.Purse[Purse.Gold] < H5.Adventure.Engine.Adventure.GardenCost;
        for (int row = 0; row < 2; row++)
        {
            var hero = row < heroes.Length ? heroes[row] : null;
            string prefix = $"Hero{row}_";
            Ui.SetVisible(prefix + "Name", hero != null);
            Ui.SetVisible(prefix + "Status", hero != null);
            for (int i = 1; i <= 3; i++) Ui.SetVisible($"{prefix}Path{i}", hero != null);
            if (hero == null) continue;
            Ui.Find(prefix + "Name")?.SetValue("hero", hero.Name);
            int selected = game.GardenPath(hero);
            if (selected is >= 1 and <= 3)
            {
                var status = Ui.Find(prefix + "Status");
                status?.SetText(Text("StatusChosen"));
                status?.SetValue("path", Text($"Path{selected}"));
                for (int i = 1; i <= 3; i++) Ui.SetVisible($"{prefix}Path{i}", false);
            }
            else
            {
                Ui.Find(prefix + "Status")?.SetText(Text(poor ? "StatusPoor" : "StatusReady"));
                for (int i = 1; i <= 3; i++)
                {
                    if (Ui.Find($"{prefix}Path{i}") is { } button) button.Enabled = !poor;
                    Ui.Find($"{prefix}Path{i}/Text")?.SetText(Text($"Path{i}"));
                }
            }
        }
        Ui.Find("Close/Text")?.SetText(Text("Close"));
    }
}
