using Godot;

namespace H5Reborn.Town;

// All coordinates are relative to the centre of the lagoon, in Godot axes.
// The shared terrain, gardens and canals stay in place as the town grows.
internal static partial class SanctuaryCity
{
    static readonly Vector3 Centre = new(302, 43.6f, -289);
    static readonly Vector3 Y = Vector3.Up, X = Vector3.Right, Z = Vector3.Back;
    static readonly Color Jade = new("116064"), Gold = new("e5ad53"), Ivory = new("ffe6a3"),
        Slate = new("293944"), Stone = new("978978"), Wood = new("702f21"), Glass = new("54fff1"),
        Bronze = new("9b6036"), Coral = new("ba5141"), Indigo = new("274465"), Leaf = new("357557");
    record Lot(string Name, int Levels, int X, int Z, float Rise)
    {
        public Vector3 Position => new(X, Rise, Z);
    }
    static readonly Lot[] Lots =
    {
        new("MagicGuild",5,-45,-39,8),
        new("TreantArches",2,-21,-51,12),
        new("RingOfStones",2,22,-51,12),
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

    // Scale around the authored wall centre, keeping the gate at water level.
    internal static void PlaceOriginal(string name, Node3D model, int level)
    {
        if (name == "Fort")
        {
            var pivot = new Vector3(303, 43.6f, -289);
            var scale = new Vector3(2.42f, 1.05f, 1.83f);
            model.Transform = new Transform3D(Basis.FromScale(scale), Centre - pivot * scale) * model.Transform;
        }
        else if (name == "TownHall") model.Position += new Vector3(2, 5, -9);
        else if (name == "ForestNest")
        {
            model.Position += new Vector3(0, 5, -11);
            // The archive uses the same dragon at both levels. Add a crown of storm pearls on upgrade.
            if (level == 2)
            {
                var m = new Mason();
                var p = new Vector3(332, 54, -293);
                for (int i = 0; i < 8; i++)
                {
                    var q = p + Mason.Rad(i, 8) * 7;
                    m.Spire(q, 1, 6);
                    m.Orb(q + Y * 6, .75f, Glass);
                }
                m.Halo(p + Y * 18, 9, Gold);
                model.AddChild(m.Finish());
            }
        }
    }

    internal static void Populate(TownScene3D scene)
    {
        Landscape(scene);
        foreach (var lot in Lots)
        {
            var root = new Node3D { Name = lot.Name, Position = Centre + lot.Position };
            scene.AddChild(root);
            var b = new TownScene3D.Building { Name = lot.Name, Root = root, Generate = level => House(lot, level) };
            for (int i = 0; i <= lot.Levels; i++) b.Levels.Add((null, null, new()));
            scene.Buildings.Add(lot.Name, b);
        }
    }

    // One batched surface per building. All details are part of its silhouette and follow previews.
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
        public void Halo(Vector3 p, float r, Color color)
        {
            Vector3 At(int i) => p + (X * Mathf.Cos(i * Mathf.Tau / 40) + Y * Mathf.Sin(i * Mathf.Tau / 40)) * r;
            for (int i = 0; i < 40; i++)
            {
                Tube(At(i), At(i + 1), .19f, .19f, color, 5, false);
                if (i % 5 == 0) Orb(At(i), .38f, Glass, 6);
            }
        }
        static readonly Lazy<ShaderMaterial> FinishMaterial = new(() => new ShaderMaterial
        {
            Shader = new Shader { Code = """
                shader_type spatial;
                render_mode cull_disabled, diffuse_burley;
                varying vec3 p;
                varying vec3 local_n;
                void vertex(){
                    p = VERTEX;
                    local_n = NORMAL;
                    if(COLOR.a < .5){
                        VERTEX.xz += vec2(.10,.055)*sin(TIME*1.6+p.z*.55+p.y*.34);
                    }
                }
                float grain(vec2 x) {
                    vec3 a = fract(x.xyx*vec3(0.1031,0.1030,0.0973));
                    a += dot(a,a.yzx+33.33);
                    return fract((a.x+a.y)*a.z);
                }
                float noise2(vec2 uv) {
                    vec2 i=floor(uv);
                    vec2 f=fract(uv);
                    f=f*f*(3.-2.*f);
                    return mix(mix(grain(i),grain(i+vec2(1,0)),f.x),
                               mix(grain(i+vec2(0,1)),grain(i+1.),f.x),f.y);
                }
                void fragment(){
                    vec3 c=COLOR.rgb;
                    vec2 st=p.xz+p.y*vec2(.65,1.2);
                    vec3 n=abs(local_n);
                    vec2 plane=n.y>.81?p.xz:vec2(n.x>n.z?p.z:p.x,p.y);
                    float fleck=noise2(st*3.)+.7*noise2(st*9.)+.52*noise2(st*24.);
                    float patina=.39+.51*fleck;
                    float brass=smoothstep(.35,.68,c.r-c.b);
                    float lamp=smoothstep(.84,.98,c.g)*smoothstep(.88,.98,max(c.r,c.b));
                    vec3 base=pow(c,vec3(2.2));
                    float emboss=0.;
                    if(COLOR.a < .5){
                        // Wavering clusters of leaves and blossoms, translucent at the tips.
                        base*=.66+.57*noise2(st*5.);
                        base+=vec3(.024,.022,.005)*smoothstep(.6,.9,noise2(st*8.));
                    } else if (COLOR.a < .7) {
                        // Temple roofs: overlapping glaze courses with a curved lip.
                        float v=p.y*3.4+.12*sin(14.*(n.x>n.z?p.z:p.x));
                        float lip=fract(v);
                        patina*=.58+.58*smoothstep(.03,.93,lip);
                        base+=vec3(.025,.075,.065)*smoothstep(.80,.97,lip);
                        emboss=lip;
                    } else if(COLOR.a < .88) {
                        // Stagger the joints, and vary mineral tint per block.
                        vec2 blocks=plane*vec2(.53,1.28);
                        blocks.x+=.5*mod(floor(blocks.y),2.);
                        vec2 gap=abs(fract(blocks)-.5);
                        float face=1.-smoothstep(.41,.49,max(gap.x,gap.y));
                        patina*=(.55+.45*face)*(.73+.52*grain(floor(blocks)));
                        emboss=face;
                    } else if (brass>.3) {
                        patina*=.85+.22*sin(plane.y*15.+sin(plane.x*11.)*2.);
                    }
                    vec3 normal=FRONT_FACING ? NORMAL : -NORMAL;
                    NORMAL=normalize(normal+vec3(dFdx(emboss),dFdy(emboss),0.)*.16);
                    ALBEDO=base*patina;
                    METALLIC=.46*brass;
                    ROUGHNESS=.64-.39*brass;
                    EMISSION=ALBEDO*(.054+lamp*.84+brass*.16);
                    if (c.g>.96 && c.r<.52) {
                        float glint=pow(max(0.,dot(normal,normalize(vec3(-.5,.7,.5)))),9.);
                        float rim=pow(1.-clamp(dot(normal,VIEW),0.,1.),2.);
                        ALBEDO*=.33;
                        EMISSION=base*(.32+.34*normal.y+.72*rim)+vec3(1.,.98,.82)*(glint+.17*rim);
                        ROUGHNESS=.14;
                    }
                    float haze=smoothstep(99.,160.,length(p.xz*vec2(.8,1.)));
                    ALBEDO*=1.-.78*haze;
                    EMISSION=mix(EMISSION,vec3(.16,.27,.29),haze*.68);
                }
                """ }
        });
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
