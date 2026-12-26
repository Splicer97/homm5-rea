using Godot;

namespace H5Reborn.Town;

// All coordinates are relative to the centre of the lagoon, in Godot axes.
// The shared terrain, gardens and canals stay in place as the town grows.
internal static partial class SanctuaryCity
{
    internal static readonly Vector3 Centre = new(302, 43.6f, -289);
    static readonly Vector3 Y = Vector3.Up, X = Vector3.Right, Z = Vector3.Back;
    static readonly Color Jade = new("254f48"), Gold = new("c79a5a"), Ivory = new("e1c49b"),
        Slate = new("394440"), Stone = new("968c78"),
        Bronze = new("9b6036"), Coral = new("885044"), Leaf = new("53623e");
    record Lot(string Name, int Levels, int X, int Z, float Rise)
    {
        public Vector3 Position => new(X, Rise, Z);
    }
    static readonly Lot[] Lots =
    {
        new("MagicGuild",5,-45,-39,8),
        new("TreantArches",2,-24,-53,18),
        new("RingOfStones",2,25,-53,18),
        new("AvengersGuild",2,47,-39,8),
        new("WoodGuard",2,-70,-20,6),
        new("UnicornGlade",2,70,-20,6),
        new("Tavern",1,-46,-8,6),
        new("TreantSapplings",1,48,-8,6),
        new("Blacksmith",1,-73,8,4),
        new("SilentGarden",1,73,8,4),
        new("BloomingGrove",1,-46,19,4),
        new("MysticPond",2,46,19,4),
        new("MarketPlace",2,-58,37,2),
        new("Shipyard",1,58,37,2),
        new("FaerieTree",2,-30,49,3),
        new("HighCabins",2,30,49,3),
        new("WoodGuardian",1,0,49,4)
    };

    internal static Node3D Palace(int level)
    {
        var palace = GD.Load<PackedScene>("res://assets/sanctuary/palace.glb").Instantiate<Node3D>();
        for (int tier = level + 1; tier <= 4; tier++)
            palace.GetNode<Node3D>($"Tier{tier}").Free();
        foreach (var mesh in palace.GetChildren().OfType<MeshInstance3D>())
            mesh.MaterialOverride = Mason.FinishMaterial.Value;
        palace.Position = Centre + new Vector3(0, 7, -11);
        palace.Scale = new Vector3(1.13f, 1.14f, 1.15f);
        return palace;
    }

    internal static void Populate(TownScene3D scene, Districts districts)
    {
        Landscape(scene);
        foreach (var lot in Lots)
        {
            var root = new Node3D { Name = lot.Name, Position = Centre + lot.Position };
            scene.AddChild(root);
            var b = new TownScene3D.Building { Name = lot.Name, Root = root, Generate = level => districts.House(lot.Name, level) };
            for (int i = 0; i <= lot.Levels; i++) b.Levels.Add((null, null, new()));
            scene.Buildings.Add(lot.Name, b);
        }
    }

    internal static ShaderMaterial Surface(string name, params string[] maps)
    {
        const string path = "res://assets/sanctuary/";
        var material = new ShaderMaterial { Shader = GD.Load<Shader>($"{path}{name}.gdshader") };
        foreach (var map in maps)
            material.SetShaderParameter(map, GD.Load<Texture2D>($"{path}{map}.png"));
        return material;
    }

    // The landscape and Blender buildings share the same vertex palette.
    sealed partial class Mason
    {
        // Batch vertex submission instead of crossing the managed/native boundary for each leaf.
        readonly List<Vector3> vertices = new();
        readonly List<Vector3> normals = new();
        readonly List<Color> colors = new();
        public static Vector3 Rad(int k, int n) => new(Mathf.Cos(k * Mathf.Tau / n), 0, Mathf.Sin(k * Mathf.Tau / n));
        void Tri(Vector3 a, Vector3 b, Vector3 c, Color color)
        {
            var normal = (c - a).Cross(b - a);
            if (normal.LengthSquared() < 1e-10f) return;
            if (color == Stone || color == Slate || color == Bronze) color.A = .8f;
            normal = normal.Normalized();
            vertices.Add(a); vertices.Add(b); vertices.Add(c);
            for (int i = 0; i < 3; i++) { normals.Add(normal); colors.Add(color); }
        }
        public void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color color)
        {
            Tri(a, b, c, color); Tri(a, c, d, color);
        }
        public void Tube(Vector3 a, Vector3 b, float r, float end, Color color, int n = 6, bool lid = true)
        {
            var axis = (b - a).Normalized();
            var u = axis.Cross(Mathf.Abs(axis.Y) > .95f ? Z : Y).Normalized();
            var v = u.Cross(axis);
            Vector3 At(int k) => u * Mathf.Cos(k * Mathf.Tau / n) + v * Mathf.Sin(k * Mathf.Tau / n);
            var f = u;
            for (int i = 1; i <= n; i++)
            {
                var g = At(i);
                Quad(a + f * r, a + g * r, b + g * end, b + f * end, color);
                if (lid) Tri(b, b + f * end, b + g * end, color);
                f = g;
            }
        }
        public void Ring(Vector3 o, float y, float top, float r, float end, Color color, int n = 16) =>
            Tube(o + Y * y, o + Y * top, r, end, color, n);
        public void Orb(Vector3 p, float r, Color color, int n = 12)
        {
            for (int i = 0; i < 8; i++)
            {
                float a = Mathf.Pi * i / 8, b = Mathf.Pi * (i + 1) / 8;
                Tube(p - Y * r * Mathf.Cos(a), p - Y * r * Mathf.Cos(b), r * Mathf.Sin(a), r * Mathf.Sin(b), color, n, false);
            }
        }
        public void Box(Vector3 p, float w, float h, float d, Color color)
        {
            var a = X * w * .5f; var b = Z * d * .5f; var t = Y * h;
            Quad(p - a - b + t, p + a - b + t, p + a + b + t, p - a + b + t, color);
            foreach (int s in Signs)
            {
                var f = p + s * b;
                Quad(f - a, f + a, f + a + t, f - a + t, color);
                f = p + s * a;
                Quad(f - b, f + b, f + b + t, f - b + t, color);
            }
        }
        public void Spire(Vector3 p, float r, float h)
        {
            Ring(p, 0, h * .25f, r, r * .75f, Bronze, 8);
            Ring(p, h * .25f, h * .34f, r * .9f, r, Gold, 8);
            Ring(p, h * .34f, h, r * .7f, 0, Gold, 8);
        }
        public static readonly Lazy<ShaderMaterial> FinishMaterial = new(() => Surface("architecture","craft","weather"));
        public MeshInstance3D Finish()
        {
            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = vertices.ToArray();
            arrays[(int)Mesh.ArrayType.Normal] = normals.ToArray();
            arrays[(int)Mesh.ArrayType.Color] = colors.ToArray();
            var mesh = new ArrayMesh();
            mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
            return new MeshInstance3D
            {
                Mesh = mesh,
                MaterialOverride = FinishMaterial.Value,
                CastShadow = GeometryInstance3D.ShadowCastingSetting.DoubleSided
            };
        }
    }
    static readonly int[] Signs = [-1, 1];
}
