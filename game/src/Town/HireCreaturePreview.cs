using Godot;
using H5.Assets.Model;
using H5.Core.Xdb;
using H5Reborn.Arena;
using H5Reborn.Render;

namespace H5Reborn.Town;

/// <summary>
/// The original hire screen's 3D scene: Arenas/Interface/Hero_hire (the war table with maps, papers, sword and
/// goblet) with the currently highlighted / selected creature standing on it, seen through its
/// Cameras/Interface/HireCreatures camera. Shown behind the UI/HireCreatures window in place of the town / map scene.
/// </summary>
public partial class HireCreaturePreview : SubViewportContainer
{
    const string ArenaPath = "Arenas/Interface/Hero_hire/Hero_hire.(ArenaDesc).xdb";
    const string CameraDir = "Cameras/Interface/HireCreatures/";
    // Centre of the table top in Hero_hire's mesh coordinates (Z up), converted to Godot below.
    static readonly System.Numerics.Vector3 TableTopMesh = new(291.475f, 306.8f, 22.25f);

    SubViewport _vp = null!;
    TownScene3D? _scene;
    Character? _creature;
    string? _current, _wanted;
    bool _ready, _hasCurrent;

    static Dictionary<string, string>? _cameras;

    public HireCreaturePreview(bool sanctuary = false)
    {
        Name = "HirePreview3D";
        AnchorRight = 1;
        AnchorBottom = 1;
        Stretch = true;
        MouseFilter = MouseFilterEnum.Ignore;
        _vp = new SubViewport
        {
            Name = "HirePreviewViewport", TransparentBg = sanctuary, OwnWorld3D = true, HandleInputLocally = false,
            PhysicsObjectPicking = false, GuiDisableInput = true,
        };
        AddChild(_vp);
    }

    public override void _Ready()
    {
        // The hire preview has no water of its own, so the town screen's water reflection clip (a process-wide shader
        // global) must not cut the war table / creature away (e.g. Naga/Rampart water sits above the table height and
        // turned the whole preview black).
        H5Reborn.Adventure.Water.SeaReflection.Suspend(true);
        TreeExiting += () => H5Reborn.Adventure.Water.SeaReflection.Suspend(false);
        _scene = new TownScene3D(Game.Instance.Fs.Exists(ArenaPath) ? ArenaPath : "Arenas/Interface/Hero_hire/Hero_hire.(ArenaDesc).xdb");
        _vp.AddChild(_scene);
        _ready = true;
        // Always establish a camera, including the empty / no-dwelling case, so the war table is visible rather
        // than whatever the arena's default camera sees (black).
        ShowCreature(_wanted);
    }

    /// <summary>Shows the given creature's animated model and its hire camera (null / unknown: empty table).</summary>
    public void ShowCreature(string? creatureId)
    {
        _wanted = creatureId;
        if (!_ready || _scene == null) return;
        if (_hasCurrent && _current == creatureId) return;
        _hasCurrent = true;
        _current = creatureId;
        if (_creature != null && IsInstanceValid(_creature)) { _creature.QueueFree(); _creature = null; }
        if (string.IsNullOrEmpty(creatureId) || CreatureModels.CharacterPathFor(creatureId) is not { } character || !Game.Instance.Fs.Exists(character))
        {
            _scene.SetCameraRecord(TableTopMesh + new System.Numerics.Vector3(-3f, -4f, 1f), new System.Numerics.Vector3(0.45f, 0.89f, -0.05f), 54.43f);
            return;
        }
        try
        {
            _creature = CharacterBuilder.Build(character);
            _creature.Name = "HireCreature";
            _creature.Position = ModelBuilder.ToGodot(TableTopMesh);
            _scene.AddChild(_creature);
            if (_creature.Has("idle00")) _creature.Play("idle00", loop: true);
            else if (_creature.Player.GetAnimationList().FirstOrDefault() is { } first)
                _creature.Play(first.Replace(Character.Lib, ""), loop: true);
        }
        catch (Exception e) { GD.PushWarning($"[H5] hire preview {creatureId}: {e.Message}"); }
        var (pos, dir, fov) = CameraFor(creatureId);
        _scene.SetCameraRecord(TableTopMesh + pos, dir, fov);
    }

    static Dictionary<string, string> Cameras()
    {
        if (_cameras != null) return _cameras;
        var map = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (var p in Game.Instance.Fs.Enumerate(CameraDir))
        {
            if (!p.EndsWith(".xdb", StringComparison.OrdinalIgnoreCase) || p.EndsWith("/HireCreatures.(Camera).xdb", StringComparison.OrdinalIgnoreCase)) continue;
            var file = p[(p.LastIndexOf('/') + 1)..];
            map.TryAdd(Norm(file), p);
        }
        return _cameras = map;
    }

    static string Norm(string s)
    {
        var sb = new System.Text.StringBuilder();
        foreach (char c in s)
            if (char.IsLetterOrDigit(c)) sb.Append(char.ToLowerInvariant(c));
        return sb.ToString();
    }

    /// <summary>The creature's own hire camera (Pos/Rot/FOV relative to the table centre), else the generic one.</summary>
    static (System.Numerics.Vector3 Pos, System.Numerics.Vector3 Forward, float Fov) CameraFor(string creatureId)
    {
        string? path = null;
        var candidates = new List<string>();
        if (CreatureModels.CharacterPathFor(creatureId) is { } ch)
            candidates.Add(System.IO.Path.GetFileName(ch).Replace(".(Character).xdb", ""));
        if (CreatureModels.VisualFor(creatureId) is { } vis)
            candidates.Add(System.IO.Path.GetFileName(vis).Replace(".(CreatureVisual).xdb", ""));
        candidates.Add(creatureId.Replace("CREATURE_", ""));
        foreach (var c in candidates)
        {
            foreach (var cam in new[] { c, c + ".", c + ".(Camera)" })
                if (Cameras().TryGetValue(Norm(cam), out path)) break;
            if (path != null) break;
        }
        path ??= CameraDir + "HireCreatures.(Camera).xdb";
        if (!Game.Instance.Fs.Exists(path)) return (new System.Numerics.Vector3(-3f, -4f, 1f), new System.Numerics.Vector3(0.45f, 0.89f, -0.05f), 54.43f);
        try
        {
            var root = Game.Instance.Xdb.Load(path).Root!;
            float F(string a, string b) => H5.Core.Data.XmlHelpers.FloatValue(root.Element(a)?.Element(b), 0);
            float G(string a, float d) => H5.Core.Data.XmlHelpers.FloatValue(root.Element(a), d);
            var pos = new System.Numerics.Vector3(F("Pos", "x"), F("Pos", "y"), F("Pos", "z"));
            float pitch = Mathf.DegToRad(F("Rot", "x")), yaw = Mathf.DegToRad(F("Rot", "y"));
            var dir = new System.Numerics.Vector3(-MathF.Sin(yaw) * MathF.Cos(pitch), MathF.Cos(yaw) * MathF.Cos(pitch), MathF.Sin(pitch));
            return (pos, dir, G("FOV", 54.4322f));
        }
        catch (Exception e)
        {
            GD.PushWarning($"[H5] hire camera {path}: {e.Message}");
            return (new System.Numerics.Vector3(-3f, -4f, 1f), new System.Numerics.Vector3(0.45f, 0.89f, -0.05f), 54.43f);
        }
    }
}
