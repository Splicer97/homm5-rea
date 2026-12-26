using Godot;

namespace H5Reborn.Town;

internal static partial class SanctuaryCity
{
    sealed partial class Mason
    {
        // Swept ridge, curved hip rafters, hanging bells, glazed tiles and gilt fascia.
        public void Roof(Vector3 p, float w, float d, float h, Color tile, int sides = 4)
        {
            tile.A = .6f;
            Vector3 Corner(int i)
            {
                float t = (i + .5f) * Mathf.Tau / sides;
                return new Vector3(Mathf.Cos(t) * w, 0, Mathf.Sin(t) * d) / Mathf.Cos(Mathf.Pi / sides);
            }
            for (int i = 0; i < sides; i++)
            {
                var a = Corner(i); var b = Corner(i + 1);
                Vector3 Point(float u, float v)
                {
                    var q = a.Lerp(b, u);
                    var ridge = X * q.X * (sides == 4 ? .48f : .07f);
                    float sweep = Mathf.Pow(Mathf.Abs(2 * u - 1), 3);
                    return p + q.Lerp(ridge, v) + Y * h * (v * v + .32f * sweep * (1 - v) + v * .10f * sweep);
                }
                int count = Math.Max(4, (int)(a.DistanceTo(b) * 1.5f));
                for (int j = 0; j < count; j++)
                {
                    float l = (float)j / count, r = (float)(j + 1) / count;
                    var edge = Point(l, 0); var next = Point(r, 0);
                    Quad(edge, next, next - Y * .42f, edge - Y * .42f, Bronze);
                    Tube(edge, next, .115f, .115f, Gold, 4, false);
                    for (int k = 0; k < 4; k++)
                    {
                        float lo = k * .25f, hi = lo + .25f;
                        var v = Point(l, lo); var t = Point(l, hi);
                        Quad(v, Point(r, lo), Point(r, hi), t, j % 2 == 0 ? tile : tile.Darkened(.16f));
                        float rib = j == 0 ? .17f : .064f;
                        Tube(v, t, rib, rib, j == 0 ? Gold : tile.Lightened(.19f), 4, false);
                    }
                }
                var e = Point(0, 0);
                Tube(e, e + a.Normalized() * .65f + Y * .88f, .28f, .03f, Gold);
                Tube(e, e - Y * .95f, .046f, .046f, Gold, 4);
                Orb(e - Y * 1.04f, .23f, Ivory, 6);
                if (sides == 4 && i % 2 == 0) Tube(Point(0, 1), Point(1, 1), .23f, .23f, Gold);
            }
            if (sides == 4)
            {
                Box(p + Y * (h - .15f), w, .32f, .42f, Gold);
                foreach (int s in Signs)
                {
                    var q = p + Y * h + X * w * .46f * s;
                    Spire(q, .41f, 1.8f);
                    Tube(q, q + X * s * .85f + Y * .64f, .27f, .09f, Gold);
                }
            }
            else Spire(p + Y * (h - .2f), .7f, 2);
        }

        public void Hall(Vector3 p, float w, float d, float h, Color tile, int tiers = 1)
        {
            for (int j = 0; j < tiers; j++)
            {
                float x = w * .72f, z = d * .70f;
                Box(p, x * 2 + .55f, .52f, z * 2 + .55f, Bronze);
                Box(p + Y * .49f, x * 2, h - .5f, z * 2, Wood);
                foreach (int sign in Signs)
                {
                    var front = p + Z * sign * (z + .05f);
                    int n = (int)Mathf.Max(4, x * 1.7f);
                    for (int k = 0; k < n; k++)
                    {
                        float a = x * (2f * (k + .5f) / n - 1);
                        Box(front + X * a + Y * (h * .3f), 1.32f * x / n, h * .48f, .12f, k % 4 == 0 ? Glass : Ivory);
                    }
                    Box(front + Y * (h * .55f), 2 * x, .14f, .22f, Wood);
                    Box(front + Y * (h - .56f), 2 * x + .6f, .37f, .52f, Jade);
                    for (int k = -2; k <= 2; k++)
                    {
                        var v = front + X * x * k * .5f;
                        Ring(v, 0, h, .27f, .2f, Coral, 8);
                        Ring(v, h - .55f, h - .2f, .34f, .45f, Gold, 8);
                    }
                    for (int k = -2; k <= 2; k++)
                    {
                        var side = p + X * (x + .04f) * sign + Z * z * k * .36f;
                        Box(side + Y * h * .25f, .15f, h * .48f, z * .24f, k == 0 ? Glass : Ivory);
                        Box(side + Y * h * .48f, .19f, .11f, z * .25f, Bronze);
                    }
                    // Gilded plaque and fretwork below the projecting beams.
                    var crest = front + Y * (h - .71f) + Z * .37f * sign;
                    Box(crest - Y * .45f, 2, .97f, .18f, Bronze);
                    Box(crest - Y * .33f, 1.79f, .75f, .23f, Jade);
                    Orb(crest + Z * .15f * sign, .38f, Gold, 8);
                    for (int k = -3; k <= 3; k++)
                    {
                        var q = front + X * k * x * .26f + Y * h * .19f;
                        Box(q, x * .23f, .10f, .18f, Gold);
                        Tube(q - Y * .23f, q + Y * .23f, .053f, .053f, Gold, 4);
                    }
                }
                Roof(p + Y * h, w, d, w * .42f, tile);
                p += Y * (h + w * .29f); w *= .79f; d *= .8f; h *= .86f;
            }
        }

        public void Gate(Vector3 p, float width, float height)
        {
            foreach (int s in Signs)
            {
                var foot = p + X * (s * width);
                Ring(foot, 0, height, .62f, .44f, Coral, 8);
                Ring(foot, 0, 2, .86f, .7f, Slate, 8);
                Ring(foot, height - 1, height, .78f, .72f, Gold, 8);
                var end = foot + Y * height;
                Tube(end, end + X * s * 2 + Y * .9f, .62f, .33f, Jade);
                Orb(end - Y * 2.7f - X * s * .95f, .63f, Ivory);
            }
            Box(p + Y * (height - 2.2f), width * 2.55f, .51f, .74f, Coral);
            Box(p + Y * height, width * 2.25f, .76f, 1.3f, Jade);
            Box(p + Y * (height + .65f), width * 2.4f, .19f, 1.5f, Gold);
            Orb(p + Y * (height - .8f), 1, Gold);
        }

        public void Lotus(Vector3 p, float size, Color color)
        {
            for (int j = 0; j < 3; j++)
                for (int i = 0; i < 9; i++)
                {
                    var dir = Rad(i * 2 + j, 18);
                    Vector3 Petal(float t, float s)
                    {
                        float curve = Mathf.Sin(t * Mathf.Pi);
                        return p + size * (dir * ((1 - j * .21f) * t + .12f * curve) + Y * ((.32f + j * .31f) * t * t + s * s * .08f * curve)
                            + dir.Cross(Y) * (.32f * s * curve));
                    }
                    for (int k = 0; k < 5; k++) foreach (int s in Signs)
                    {
                        float a = k * .2f, b = a + .2f;
                        Quad(Petal(a, 0), Petal(a, s), Petal(b, s), Petal(b, 0), color.Lightened(k * .115f));
                        Tube(Petal(a, s), Petal(b, s), .055f, .05f, Gold, 4, false);
                    }
                }
            Orb(p + Y * size * .73f, size * .32f, Ivory);
        }
    }

    static Node3D House(Lot lot, int level)
    {
        var m = new Mason();
        var o = Vector3.Zero;
        bool up = level > 1;
        m.Ring(o, -.25f, .46f, 9.5f, 9, Slate, 8);
        m.Ring(o, .46f, .66f, 9, 9, Gold, 8);
        m.Ring(o, .66f, .96f, 9, 8.75f, Stone, 8);
        o += Y;
        for (int j = 0; j < 24; j++)
        {
            if (j is 5 or 6 or 7) continue;
            var a = Mason.Rad(j, 24) * 8.8f;
            var b = Mason.Rad(j + 1, 24) * 8.8f;
            m.Ring(a, .88f, 1.96f, .15f, .12f, Bronze, 5);
            m.Tube(a + Y * 1.78f, b + Y * 1.78f, .11f, .11f, Gold, 4, false);
            m.Tube(a + Y * 1.42f, b + Y * 1.42f, .07f, .07f, Jade, 4, false);
        }
        for (int i = 0; i < 5; i++) m.Box(Z * (7.7f + i * .54f), 5, 1.01f - i * .2f, .58f, Stone);
        switch (lot.Name)
        {
            case "MagicGuild": // astronomical observatory
                m.Hall(o, 7, 6, 6, Indigo, level);
                var peak = o + Y * (level switch { 1 => 9, 2 => 16, 3 => 22, 4 => 27, _ => 31 });
                m.Halo(peak + Y * 3, 3.8f, Gold);
                m.Orb(peak + Y * 3, 1.65f, Glass);
                break;
            case "TreantArches": // Kenshi arena and crossed blades
                m.Ring(o, 0, 2, 8, 7.8f, Bronze);
                m.Ring(o, 2, 2.1f, 6.6f, 6.6f, Slate);
                m.Hall(o - Z * 4 + Y, 7, 3, 5, Jade, level);
                foreach (int s in Signs)
                {
                    var grip = o + X * s * 5 + Z * 2;
                    var tip = o - X * s * 6 + Y * (up ? 18 : 13) + Z * 2;
                    m.Tube(grip, tip, .78f, .03f, new Color("b6e0e5"), 4);
                    var cross = grip.Lerp(tip, .2f);
                    var hilt = X * 1.7f + Y * s;
                    m.Tube(cross - hilt, cross + hilt, .26f, .26f, Gold);
                }
                break;
            case "RingOfStones": // coral shrine
                m.Ring(o, 0, 5, 6, 4, Coral, 10);
                m.Lotus(o + Y * 5, 7, new Color("d56578"));
                for (int i = 0; i < 7; i++)
                {
                    var v = Mason.Rad(i, 7) * 7;
                    m.Spire(v, 1, up ? 13 : 7);
                    if (up) m.Orb(v + Y * 13, .68f, Glass);
                }
                break;
            case "AvengersGuild": // ceremonial stairs under two lintels
                for (int i = 0; i < 12; i++) m.Box(o + Z * (6 - i), 10, i * .44f + .3f, 1.1f, Stone);
                m.Gate(o + Z * 3 + Y, 5, 9);
                m.Gate(o - Z * 3 + Y * 4, 6, 11);
                if (up) m.Roof(o - Z * 3 + Y * 16, 8, 4, 4, Coral);
                break;
            case "WoodGuard": // frozen spring
                m.Ring(o, 0, .3f, 8, 8, Glass);
                for (int i = 0; i < 11; i++)
                {
                    var d = Mason.Rad(i, 11);
                    var end = d * 7 + Y * (4 + (i * 7 % 5) + level * 2);
                    m.Tube(d * 5, end, 1.55f, 0, i % 2 == 0 ? new Color("74d1e6") : Indigo, 5);
                }
                m.Orb(Y * 8, 3, Glass);
                if (up) m.Halo(Y * 9, 5, Gold);
                break;
            case "UnicornGlade": // vaulted Myrmidon stronghold
                m.Box(o, 13, 6, 10, Slate);
                for (int j = 0; j < 3; j++) m.Box(o + Y * (1 + j * 2), 13.6f, .3f, 10.6f, Bronze);
                foreach (int s in Signs)
                {
                    var p = o + s * X * 5 + Z * 4;
                    m.Ring(p, 0, 8, 2.8f, 2.35f, Jade, 8);
                    m.Roof(p + Y * 8, 3, 3, 3, Indigo, 8);
                }
                m.Hall(o + Y * 6 - Z, 6, 4, 4, Indigo, level);
                break;
            case "Tavern": // lantern inn
                m.Hall(o - X * 2 - Z, 5, 5, 5, Coral, 2);
                m.Hall(o + X * 4 + Z * 2, 4, 3, 4, Jade);
                for (int j = -4; j <= 4; j++) m.Orb(new(j * 1.65f, 5 + j * j * .15f, 6), .61f, new Color("ffae59"));
                break;
            case "TreantSapplings":
                m.Hall(o - Z * 2, 8, 4, 5, Jade);
                m.Gate(o + Z * 5, 3.5f, 6);
                foreach (int s in Signs)
                {
                    m.Spire(o + X * s * 7 + Z * 3, .74f, 13);
                    m.Quad(new(s * 7, 12, 3), new(s * 4, 12, 3), new(s * 4, 8, 3), new(s * 7, 7, 3), Coral);
                }
                break;
            case "Blacksmith":
                m.Hall(o - X * 2, 5, 5, 4, Slate);
                for (int j = 0; j < 3; j++)
                {
                    var stack = o + X * (3 + j) + Z * (j * 3 - 3);
                    m.Ring(stack, 0, 13 - j * 2, 2.3f, 1.35f, Bronze, 8);
                    for (int i = 0; i < 4; i++)
                    {
                        float y = 1 + i * (10 - j * 2) / 3f;
                        float r = 2.45f - i * .26f;
                        m.Ring(stack, y, y + .4f, r, r, Jade, 8);
                        m.Ring(stack, y + .4f, y + .53f, r, r, Gold, 8);
                    }
                    m.Ring(stack, 12 - j * 2, 13 - j * 2, 1.6f, 1.7f, Slate, 8);
                    m.Ring(stack, 13 - j * 2, 13.2f - j * 2, 1, 1, new Color("ff9c40"));
                }
                var hearth = o + Z * 5;
                m.Ring(hearth, 0, 1.35f, 2.4f, 1.95f, Slate);
                m.Ring(hearth, 1.35f, 1.65f, 2, 2.18f, Gold);
                m.Ring(hearth, 1.65f, 1.75f, 1.8f, 1.8f, new Color("ff6521"));
                for (int i = 0; i < 8; i++)
                {
                    var v = Mason.Rad(i, 8);
                    m.Tube(hearth + Y * 1.7f + v, hearth + Y * (3.3f + i % 3 * .45f) + v * .6f, .68f, 0, new Color("ffba41"));
                }
                break;
            case "SilentGarden":
                m.Ring(o, 0, .3f, 8, 8, Jade);
                m.Lotus(o + Y * .3f, 6, new Color("ef779d"));
                m.Halo(o + Y * 6 - Z * 3, 6, Gold);
                m.Tree(o - X * 6 - Z * 3, 8, true, 17);
                break;
            case "BloomingGrove":
                for (int i = 0; i < 12; i++)
                {
                    var p = Mason.Rad(i, 12) * 6;
                    m.Ring(p, 0, 4, 2.1f, 1.65f, Slate, 6);
                    m.Spire(p + Y * 4, 1.3f, 3);
                }
                m.Hall(o, 5, 5, 7, Jade);
                break;
            case "MysticPond":
                m.Ring(o, 0, 1, 8, 7, Jade);
                for (int i = 0; i < 5; i++) m.Lotus(o + Y + Mason.Rad(i, 5) * 5, 2.6f, new Color("568eba"));
                if (up) m.Gate(o - Z, 5, 11);
                m.Orb(o + Y * (up ? 6 : 3), 2.6f, Glass);
                break;
            case "MarketPlace":
                for (int i = 0; i < 6; i++)
                {
                    var p = o + Mason.Rad(i, 6) * 6;
                    m.Ring(p, 0, 3, 2.1f, 2.1f, Wood, 8);
                    m.Roof(p + Y * 3, 3, 3, 2, i % 2 == 0 ? Coral : Jade, 8);
                }
                if (up) m.Hall(o, 4, 4, 7, Coral);
                break;
            case "Shipyard":
                m.Hall(o - X * 4, 3.5f, 6, 4, Indigo);
                var keel = o + X * 3;
                for (int i = -7; i < 7; i++)
                {
                    Vector3 Hull(int k, float side) => keel + Z * k + X * side * (1 - k * k / 52f) + Y * (1.9f + k * k * .047f);
                    foreach (int s in Signs)
                    {
                        var a = Hull(i, s * 2.7f); var b = Hull(i + 1, s * 2.7f);
                        m.Quad(a, b, keel + Z * (i + 1), keel + Z * i, Wood);
                        m.Tube(a, b, .14f, .14f, Gold);
                        m.Quad(a, b, Hull(i + 1, 0), Hull(i, 0), Bronze);
                    }
                }
                m.Spire(keel + Z * 7 + Y * 4, .67f, 2.4f);
                m.Tube(keel, keel + Y * 14, .35f, .2f, Bronze);
                for (int i = 0; i < 5; i++)
                {
                    var a = keel + Y * (3 + i * 2);
                    m.Quad(a - X * 3, a + X * 4, a + X * 4 + Y * 1.9f, a - X * 3 + Y * 1.9f, Coral);
                    m.Tube(a - X * 3, a + X * 4, .09f, .09f, Gold);
                }
                break;
            case "FaerieTree":
                m.Hall(o - Z * 2, 7, 4, 4, Jade, level);
                foreach (int s in Signs)
                    for (int i = 0; i < 4; i++)
                    {
                        var foot = o + X * s * (3 + i * 1.45f) + Z * 4;
                        m.Tube(foot, foot + Y * (4 + i * 2) - X * s * 2, 1.3f, 0, new Color("88a8ac"), 5);
                    }
                break;
            case "HighCabins":
                m.Ring(o, 0, 1, 8, 8, Jade);
                m.Ring(o, 1, 2, 5, 4, Stone);
                m.Roof(o + Y * 5, 6, 6, up ? 5 : 3, Leaf, 8);
                for (int j = 0; j < 6; j++)
                {
                    var v = Mason.Rad(j, 6);
                    m.Ring(v * 4, 0, 6, .35f, .3f, Coral);
                    if (up) m.Lotus(o + v * 7, 2.4f, new Color("ed8a82"));
                }
                break;
            case "WoodGuardian":
                m.Lotus(o, 8, Jade);
                m.Halo(o + Y * 10, 6.5f, Gold);
                m.Orb(o + Y * 10, 3.7f, Glass);
                foreach (int s in Signs) m.Spire(X * s * 7, 1.3f, 12);
                break;
            default: throw new InvalidOperationException(lot.Name);
        }
        var node = new Node3D { Name = $"{lot.Name}_{level}" };
        node.AddChild(m.Finish());
        return node;
    }
}
