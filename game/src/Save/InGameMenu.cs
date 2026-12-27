using Godot;
using H5.Core.Ui;
using H5Reborn.Adventure;
using H5Reborn.Options;
using H5Reborn.Ui;

namespace H5Reborn.Save;

/// <summary>
/// The stock in-game menu on the adventure map (UI/EscMenu): Save Game, Load Game,
/// Options, Restart Mission, Main Menu, Quit To Desktop, Return To Game. Save is
/// disabled while the game cannot be saved (battle in progress, game over).
/// </summary>
public static class InGameMenu
{
    internal static UiScreen Create()
    {
        var menu = new UiScreen("UI/EscMenu.(WindowScreen).xdb") { MouseFilter = Control.MouseFilterEnum.Stop };
        if (menu.Find("EscPanel") is not { } panel || menu.Find("QuitToWindowsBtn") is not { } quit
            || panel.Window.Background is not { Kind: UiDrawableKind.SimpleTexture } paper
            || UiResources.Instance.Texture(paper.DdsPath) is not { } texture) return menu;

        // The Russian caption embeds a smaller font. Let the button state supply its normal style.
        quit.SetText(UiResources.StripMarkup(quit.OwnText));
        int extra = Mathf.CeilToInt(quit.MeasureText(0).X) + 8 - quit.Window.Rect.W;
        if (extra <= 0) return menu;

        // Keep the right anchor and the rolled ends. Stretch only the plain middle of the parchment.
        var rect = panel.Window.Rect;
        panel.Window.Placement.Size = (new Int2(rect.W + extra, rect.H), true);
        foreach (var button in panel.Window.Children.Where(w => w.Type == "WindowMSButton"))
            button.Placement.Size = (new Int2(button.Rect.W + extra, button.Rect.H), true);
        panel.Window.Background = null;
        panel.AddChild(new NinePatchRect
        {
            Texture = texture, RegionRect = new Rect2(0, 0, rect.W, rect.H),
            PatchMarginLeft = 104, PatchMarginRight = 80,
            AnchorRight = 1, AnchorBottom = 1, ShowBehindParent = true,
            MouseFilter = Control.MouseFilterEnum.Ignore,
        });
        return menu;
    }

    public static void Show(AdventureScreen screen, Action returnToMainMenu)
    {
        var layer = screen.DialogLayer;
        var menu = Create();
        menu.Name = "EscMenu";
        if (menu.Find("SaveBtn") is { } save) save.Enabled = SaveManager.CannotSave(screen) == null;
        // 00759d90: Surrender shown, and RestartMissionBtn hidden, only in a hot-seat game (byte 1 of the world's game-mode
        // record, world vf 0x14).
        bool hotSeat = screen.Session.IsHotSeat;
        if (menu.Find("Surrender") is { } surrender) surrender.Visible = hotSeat;
        if (hotSeat && menu.Find("RestartMissionBtn") is { } restart) restart.Visible = false;
        void Close() => menu.QueueFree();

        menu.Bus.On("return_to_game", Close);
        menu.Bus.On("save", () => { Close(); SaveLoadScreen.ShowInGame(screen, SaveLoadScreen.Mode.Save); });
        menu.Bus.On("load", () => { Close(); SaveLoadScreen.ShowInGame(screen, SaveLoadScreen.Mode.Load); });
        menu.Bus.On("options", () =>
        {
            Close();
            GameOptionsScreen? options = null;
            options = new GameOptionsScreen(() => options!.QueueFree()) { MouseFilter = Control.MouseFilterEnum.Stop };
            layer.AddChild(options);
        });
        // The stock confirmations: UI/EscMenu/RelatedTexts T_RESTART_MISSION_* and T_EXIT_TO_MAIN_MENU_* (00758460), and
        // UI/ExitGameQuestion T_HEADER / T_QUESTION for quitting, as in the combat Esc menu.
        menu.Bus.On("restart_mission", () => Ask(menu, EscTexts, "T_RESTART_MISSION_TITLE", "T_RESTART_MISSION_QUESTION", () => SaveManager.Restart(screen)));
        // 0075a6c0 `surrender`: the box SURRENDER_CONFIRM_CAPTION / SURRENDER_CONFIRM (playername = 004fdb60(player, 1));
        // yes (0075b040) posts the surrender command 0059f810(world, player, 0, 1) for the local player.
        menu.Bus.On("surrender", () =>
        {
            int me = screen.Session.Human.Index;
            string q = (UiGameRoot.RelatedTextAt(EscTexts, "SURRENDER_CONFIRM") ?? "").Replace("<value=playername>", screen.TeamPlayerName(me));
            MessageBoxes.YesNo(menu, UiGameRoot.RelatedTextAt(EscTexts, "SURRENDER_CONFIRM_CAPTION") ?? "", q, ok =>
            {
                if (!ok) return;
                Close();
                screen.Session.Apply(new H5.Adventure.Engine.SurrenderCmd { Player = me });
            });
        });
        menu.Bus.On("main_menu", () => Ask(menu, EscTexts, "T_EXIT_TO_MAIN_MENU_TITLE", "T_EXIT_TO_MAIN_MENU_QUESTION", () => { Close(); returnToMainMenu(); }));
        menu.Bus.On("exit_to_windows", () => Ask(menu, ExitTexts, "T_HEADER", "T_QUESTION", () => Cinematics.AfterGameSplash.ShowAndQuit(screen.GetTree())));
        layer.AddChild(menu);
    }

    const string EscTexts = "UI/EscMenu/RelatedTexts.(WindowRelatedTexts).xdb";
    const string ExitTexts = "UI/ExitGameQuestion/Texts.(WindowRelatedTexts).xdb";

    static void Ask(Control menu, string texts, string title, string question, Action yes) =>
        MessageBoxes.YesNo(menu, UiGameRoot.RelatedTextAt(texts, title) ?? "", UiGameRoot.RelatedTextAt(texts, question) ?? "", ok => { if (ok) yes(); });
}
