using System.IO.Compression;
using System.Text;
using H5.Core.Localization;

namespace H5.Tests;

/// <summary>The bundled Russian overlay (H5.Core.Localization.ru.pak) carries the corrected translations.</summary>
public class LocalizationOverlayTests
{
    static ZipArchive Pak()
    {
        var asm = typeof(RussianTexts).Assembly;
        var stream = asm.GetManifestResourceStream("H5.Core.Localization.ru.pak");
        Assert.NotNull(stream);
        return new ZipArchive(stream!, ZipArchiveMode.Read);
    }

    static string ReadText(ZipArchive zip, string path)
    {
        var entry = zip.GetEntry(path);
        Assert.NotNull(entry);
        using var s = entry!.Open();
        using var ms = new MemoryStream();
        s.CopyTo(ms);
        var bytes = ms.ToArray();
        // The overlay's text files are UTF-16LE with BOM (sometimes UTF-8): decode both.
        if (bytes.Length >= 2 && bytes[0] == 0xFF && bytes[1] == 0xFE)
            return Encoding.Unicode.GetString(bytes, 2, bytes.Length - 2);
        var utf8 = Encoding.UTF8.GetString(bytes);
        return utf8.Length > 0 && utf8[0] == '\uFEFF' ? utf8[1..] : utf8;
    }

    [Fact]
    public void QuitGameUsesDefaultMenuFont()
    {
        using var pak = Pak();
        var text = ReadText(pak, "UI/EscMenu/QuitToWindows.txt").Trim();
        Assert.Equal("Выйти из игры", text);
    }

    [Fact]
    public void QuitGameConfirmationIsPlatformIndependent()
    {
        using var pak = Pak();
        Assert.Equal("Выход из игры", ReadText(pak, "UI/ExitGameQuestion/Header.txt").Trim());
        Assert.Equal("Вы точно хотите выйти из игры?", ReadText(pak, "UI/ExitGameQuestion/Question.txt").Trim());
    }

    [Fact]
    public void TavernHeroClassNamesAreRussian()
    {
        using var pak = Pak();
        Assert.Equal("Рейнджер", ReadText(pak, "GameMechanics/RefTables/HeroClass/HeroClassRanger.txt").Trim());
        Assert.Equal("Маг", ReadText(pak, "GameMechanics/RefTables/HeroClass/HeroClassWizard.txt").Trim());
    }

    [Fact]
    public void NagaClassesAndSpecializationsAreRussianAndNotElven()
    {
        using var pak = Pak();
        Assert.Equal("Страж прилива", ReadText(pak, "GameMechanics/RefTables/HeroClass/HeroClassTideWarden.txt").Trim());
        Assert.Equal("Песнопевец волн", ReadText(pak, "GameMechanics/RefTables/HeroClass/HeroClassWavesinger.txt").Trim());
        Assert.Equal("Залп глубин", ReadText(pak, "Text/Game/Heroes/Specializations/Naga/Elven_Volley/Name.txt").Trim());
        Assert.Equal("Закалённый в боях", ReadText(pak, "Text/Game/Heroes/Specializations/Naga/Talented_Warrior/Name.txt").Trim());
        Assert.Equal("Базовая Честь", ReadText(pak, "Text/Game/Skills/Unique/DepthsHunter/1/Name.txt").Trim());
        Assert.Contains("Святилища", ReadText(pak, "Text/Game/Skills/Unique/DepthsHunter/1/Description.txt"));
        Assert.DoesNotContain("Лесного Союза", ReadText(pak, "Text/Game/Skills/Unique/DepthsHunter/1/Description.txt"));
    }
}
