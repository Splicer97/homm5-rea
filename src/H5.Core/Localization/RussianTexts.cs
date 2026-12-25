using System.Globalization;
using System.Runtime.CompilerServices;
using H5.Core.IO;

namespace H5.Core.Localization;

/// <summary>
/// Built-in Russian localisation overlay. The archive bundled into H5.Core carries the Russian text files
/// (Text/, UI/, DialogScenes/, Maps/, GameMechanics/…) and the Russian bitmap fonts (UI/Fonts/, bin/fonts/)
/// of Heroes V: Tribes of the East, so an English Steam/GOG install plays in Russian without touching the
/// install folder: the overlay is mounted on top of the install's archives (its entries always win).
/// Language choice: H5_LANG=ru|en overrides; otherwise the system UI language decides (Russian → overlay,
/// anything else → the install's own English texts).
/// </summary>
public static class RussianTexts
{
    const string ResourceName = "H5.Core.Localization.ru.pak";
    static readonly Lazy<byte[]> Pack = new(() =>
    {
        using var s = typeof(RussianTexts).Assembly.GetManifestResourceStream(ResourceName)
            ?? throw new InvalidOperationException($"Embedded resource {ResourceName} is missing");
        using var ms = new MemoryStream();
        s.CopyTo(ms);
        return ms.ToArray();
    });

    static readonly ConditionalWeakTable<PakFileSystem, object> Mounted = new();

    /// <summary>System language is Russian (ICU/OS locale; also the LANG env var on Unix when .NET has no culture).</summary>
    public static bool SystemIsRussian
    {
        get
        {
            var lang = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
            if (string.IsNullOrEmpty(lang) || lang == "iv") lang = CultureInfo.CurrentCulture.TwoLetterISOLanguageName;
            if (string.IsNullOrEmpty(lang) || lang == "iv")
            {
                var env = Environment.GetEnvironmentVariable("LANG") ?? Environment.GetEnvironmentVariable("LC_ALL") ?? "";
                if (env.StartsWith("ru", StringComparison.OrdinalIgnoreCase)) lang = "ru";
            }
            return string.Equals(lang, "ru", StringComparison.OrdinalIgnoreCase);
        }
    }

    /// <summary>H5_LANG=ru|en overrides the system language; otherwise Russian system language → Russian overlay.</summary>
    public static bool EnabledByDefault
    {
        get
        {
            var forced = Environment.GetEnvironmentVariable("H5_LANG");
            if (!string.IsNullOrWhiteSpace(forced))
                return forced.StartsWith("ru", StringComparison.OrdinalIgnoreCase);
            return SystemIsRussian;
        }
    }

    /// <summary>The h5r_language option value: "auto" (system language, default), "ru" or "en".</summary>
    public static bool EnabledForOption(string? option)
    {
        if (string.Equals(option, "ru", StringComparison.OrdinalIgnoreCase)) return true;
        if (string.Equals(option, "en", StringComparison.OrdinalIgnoreCase)) return false;
        return EnabledByDefault;
    }

    /// <summary>Mounts the bundled Russian overlay over <paramref name="fs"/> (once per file system).</summary>
    public static void Enable(PakFileSystem fs)
    {
        if (Mounted.TryGetValue(fs, out _)) return;
        Mounted.Add(fs, new object());
        fs.MountOverride(new MemoryRandomAccessSource(Pack.Value, "ru.pak"));
    }
}
