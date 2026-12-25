using System.IO.Compression;
using System.Text;
using System.Xml.Linq;

namespace H5.Tests;

/// <summary>
/// Crown of the Deep: the Naga pak gives the Sanctuary heroes their own two classes (Tide Warden / Wavesinger)
/// instead of the Preserve Ranger class, with Sanctuary-themed class skills and English class-name texts.
/// </summary>
public class NagaClassPackTests
{
    static string RepoRoot()
    {
        var root = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../.."));
        Assert.True(Directory.Exists(Path.Combine(root, "game", "mods")), root);
        return root;
    }

    sealed class NagaPakReader : IDisposable
    {
        readonly List<ZipArchive> _zips = new();
        public NagaPakReader(string dir)
        {
            var parts = Directory.GetFiles(dir, "CrownOfTheDeep-Naga-*.pak").OrderBy(p => p, StringComparer.Ordinal).ToList();
            if (parts.Count == 0 && File.Exists(Path.Combine(dir, "CrownOfTheDeep-Naga.pak")))
                parts.Add(Path.Combine(dir, "CrownOfTheDeep-Naga.pak"));
            Assert.NotEmpty(parts);
            foreach (var p in parts) _zips.Add(ZipFile.OpenRead(p));
        }
        public IEnumerable<ZipArchiveEntry> Entries => _zips.SelectMany(z => z.Entries);
        public ZipArchiveEntry? GetEntry(string name) => _zips.Select(z => z.GetEntry(name)).FirstOrDefault(e => e != null);
        public void Dispose() { foreach (var z in _zips) z.Dispose(); }
    }

    static NagaPakReader NagaPak() => new(Path.Combine(RepoRoot(), "game", "mods"));

    static string Decode(byte[] bytes)
    {
        if (bytes.Length >= 2 && bytes[0] == 0xFF && bytes[1] == 0xFE)
            return Encoding.Unicode.GetString(bytes, 2, bytes.Length - 2);
        return Encoding.UTF8.GetString(bytes).TrimStart('\uFEFF');
    }

    [Fact]
    public void NagaHeroesUseTheTwoSanctuaryClasses()
    {
        using var pak = NagaPak();
        var heroEntries = pak.Entries
            .Where(e => e.FullName.StartsWith("MapObjects/Naga/Naga") && e.FullName.EndsWith(".(AdvMapHeroShared).xdb"))
            .ToList();
        Assert.Equal(10, heroEntries.Count);
        var classes = new List<string>();
        foreach (var e in heroEntries)
        {
            using var s = e.Open();
            var root = XDocument.Load(s).Root!;
            classes.Add(root.Element("Class")?.Value.Trim() ?? "");
        }
        Assert.All(classes, c => Assert.Contains(c, new[] { "HERO_CLASS_TIDEWARDEN", "HERO_CLASS_WAVESINGER" }));
        Assert.Contains("HERO_CLASS_TIDEWARDEN", classes);
        Assert.Contains("HERO_CLASS_WAVESINGER", classes);
        Assert.DoesNotContain("HERO_CLASS_RANGER", classes);
        // The heroes' primary skill is the Sanctuary Honor, not the Sylvan Avenger.
        foreach (var e in heroEntries)
        {
            using var s = e.Open();
            var root = XDocument.Load(s).Root!;
            Assert.Equal("HERO_SKILL_DEPTHS_HUNTER", root.Element("PrimarySkill")?.Element("SkillID")?.Value.Trim());
        }
    }

    [Fact]
    public void NagaPackDefinesHonorSkillAndKeepsSylvanAvenger()
    {
        using var pak = NagaPak();
        var entry = pak.GetEntry("GameMechanics/RefTables/Skills.xdb");
        Assert.NotNull(entry);
        using var s = entry!.Open();
        var root = XDocument.Load(s).Root!;
        var items = root.Element("objects")!.Elements("Item").ToList();
        var depths = items.FirstOrDefault(i => i.Element("ID")?.Value == "HERO_SKILL_DEPTHS_HUNTER");
        Assert.NotNull(depths);
        var obj = depths!.Element("obj")!;
        Assert.Equal("SKILLTYPE_SKILL", obj.Element("SkillType")?.Value);
        Assert.Equal("HERO_CLASS_TIDEWARDEN", obj.Element("HeroClass")?.Value);
        var names = obj.Element("NameFileRef")!.Elements("Item").Select(i => i.Attribute("href")!.Value).ToList();
        Assert.Equal(4, names.Count);
        Assert.All(names, n => Assert.Contains("/Unique/DepthsHunter/", n));
        var perks = items.Where(i => i.Element("obj")?.Element("BasicSkillID")?.Value == "HERO_SKILL_DEPTHS_HUNTER").ToList();
        Assert.Equal(4, perks.Count);
        var seen = new HashSet<string>();
        foreach (var row in perks.Append(depths))
        {
            var refs = row.Element("obj")!.Element("Texture")!.Elements("Item").ToList();
            Assert.Equal(row == depths ? 5 : 2, refs.Count);
            if (row == depths) Assert.Null(refs[0].Attribute("href"));
            foreach (var texture in refs.Skip(row == depths ? 1 : 0))
            {
                var path = texture.Attribute("href")!.Value.Split('#')[0].TrimStart('/');
                Assert.StartsWith("Textures/HeroScreen/Naga/Honor/", path);
                Assert.True(seen.Add(path));
                using var xml = pak.GetEntry(path)!.Open();
                var dds = XDocument.Load(xml).Root!.Element("DestName")!.Attribute("href")!.Value;
                var image = pak.GetEntry("Textures/HeroScreen/Naga/Honor/" + dds);
                Assert.NotNull(image);
                Assert.Equal(128 + 64 * 64 * 4, image.Length);
            }
        }
        Assert.Equal(12, seen.Count);
        Assert.Null(pak.GetEntry("UI/FavoredEnemy/NagaDesc.txt"));
        // The original Sylvan skill stays untouched for Preserve.
        var sylvan = items.Single(i => i.Element("ID")?.Value == "HERO_SKILL_AVENGER");
        Assert.Contains("Skills/Avenger_1.xdb", sylvan.Element("obj")!.Element("Texture")!.ToString());
    }

    [Fact]
    public void NagaClassesHaveSanctuarySkillPoolsAndNames()
    {
        using var pak = NagaPak();
        var table = pak.GetEntry("GameMechanics/RefTables/HeroClass.xdb");
        Assert.NotNull(table);
        using var s = table!.Open();
        var root = XDocument.Load(s).Root!;
        var ids = root.Element("objects")!.Elements("Item").Select(i => i.Element("ID")!.Value).ToList();
        Assert.Contains("HERO_CLASS_TIDEWARDEN", ids);
        Assert.Contains("HERO_CLASS_WAVESINGER", ids);
        // The stock eight classes remain in the overridden table.
        foreach (var stock in new[] { "HERO_CLASS_KNIGHT", "HERO_CLASS_RANGER", "HERO_CLASS_WIZARD", "HERO_CLASS_DEMON_LORD",
                     "HERO_CLASS_NECROMANCER", "HERO_CLASS_WARLOCK", "HERO_CLASS_RUNEMAGE", "HERO_CLASS_BARBARIAN" })
            Assert.Contains(stock, ids);

        foreach (var cid in new[] { "HERO_CLASS_TIDEWARDEN", "HERO_CLASS_WAVESINGER" })
        {
            var item = root.Element("objects")!.Elements("Item").First(i => i.Element("ID")!.Value == cid);
            var obj = item.Element("obj")!;
            var skills = obj.Element("SkillsProbs")!.Elements("Item")
                .Select(i => i.Element("SkillID")!.Value).ToList();
            // The Naga racial skill (Honor, Sanctuary's own favoured-enemy skill) is in both class pools;
            // the Sylvan Avenger skill is not one of their class skills.
            Assert.Contains("HERO_SKILL_DEPTHS_HUNTER", skills);
            Assert.DoesNotContain("HERO_SKILL_AVENGER", skills);
            Assert.All(skills, s => Assert.StartsWith("HERO_SKILL_", s));
            var attrs = obj.Element("AttributeProbs")!.Elements().Select(a => int.Parse(a.Value)).Sum();
            Assert.Equal(100, attrs);
            var nameFile = obj.Element("NameFileRef")!.Attribute("href")!.Value;
            var textEntry = pak.GetEntry("GameMechanics/RefTables/" + nameFile);
            Assert.NotNull(textEntry);
            using var ts = textEntry!.Open();
            using var ms = new MemoryStream();
            ts.CopyTo(ms);
            var name = Decode(ms.ToArray()).Trim();
            Assert.Equal(cid == "HERO_CLASS_TIDEWARDEN" ? "Tide Warden" : "Wavesinger", name);
        }
    }
}
