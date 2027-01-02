using H5.Adventure.State;

namespace H5.Adventure.Tests;

/// <summary>The hero's biography text (hero +0x78, IHero vf 0x26c = 00b4d4d0, shown by the hero screen's 006c1890).</summary>
[Collection("adv")]
public class HeroBiographyTests(Fixture f)
{
    [Fact]
    public void MapHeroWithOverrideBit2TakesItsOwnBiography()
    {
        // SFLB_CombineEditablesStep (009a9c40): OverrideMask bit 2 takes the map hero's BiographyFileRef (Editable +0x10),
        // which 009aa5f0 reads into the hero. A2S1's Kunyak (Stronghold Hero4, mask 3) uses the map's bio.txt.
        var map = f.Map("A2S1");
        var placed = map.Objects.Single(x => x.Hero != null && x.Pos.X == 81 && x.Pos.Y == 101 && x.Pos.Floor == 0);
        var g = f.NewGame("A2S1");
        var h = g.S.Heroes.Single(x => x.Pos.X == 81 && x.Pos.Y == 101 && x.Pos.Floor == 0);
        Assert.False(string.IsNullOrEmpty(h.Biography));
        // The map hero's own bio.txt text (localised), not a fixed English spelling.
        Assert.Equal(placed.Hero!.Biography, h.Biography);
        // Heroes without the bit keep null (the shared hero's Editable BiographyFileRef; not written to the state).
        Assert.Contains(g.S.Heroes, x => x.Biography == null);
    }
}
