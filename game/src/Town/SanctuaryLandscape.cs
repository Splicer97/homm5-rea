using Godot;

namespace H5Reborn.Town;

internal static partial class SanctuaryCity
{
    sealed partial class Mason
    {
        public void Rock(Vector3 p, Vector3 size, Color color, int seed)
        {
            var rng = new Random(seed);
            var low = p - Y * size.Y * .48f;
            var high = p + Y * size.Y * .58f;
            Vector3[] belt = new Vector3[9];
            for (int i = 0; i < 9; i++)
                belt[i] = p + (Rad(i, 9) * (.72f + rng.NextSingle() * .35f) + Y * (rng.NextSingle() - .5f) * .38f) * size;
            for (int i = 0; i < 9; i++)
            {
                var a = belt[i]; var b = belt[(i + 1) % 9];
                var u = a.Lerp(high, .7f); var v = b.Lerp(high, .7f);
                Quad(a, b, v, u, color);
                Tri(u, v, high, color.Lightened(.11f));
                Tri(low, a, b, color.Darkened(.22f));
            }
        }

        public void Tree(Vector3 p, float h, bool blossom, int seed)
        {
            var rng = new Random(seed);
            var bark = new Color("553f38");
            var crown = p + Y * h * .72f + X * (rng.NextSingle() - .5f) * h * .38f;
            var joint = p.Lerp(crown, .47f) - X * h * .07f;
            Tube(p, joint, h * .063f, h * .043f, bark);
            Tube(joint, crown, h * .043f, h * .02f, bark);
            for (int i = 0; i < 7; i++)
            {
                var v = Rad(i, 7);
                var twig = crown + v * (.18f + .16f * rng.NextSingle()) * h + Y * h * (i * .073f - .18f);
                Tube(i < 4 ? joint : crown, twig, h * .025f, .055f, bark, 4);
                var leaf = blossom ? new Color(i % 2 == 0 ? "d76285" : "ef9b9d") : new Color(i % 2 == 0 ? "286550" : "559450");
                for (int j = 0; j < 4; j++)
                {
                    var q = twig + Rad(j, 4) * h * .095f + Y * rng.NextSingle() * h * .12f;
                    Rock(q, new Vector3(.16f, .18f, .15f) * h, leaf.Darkened(.22f), rng.Next());
                    for (int l = 0; l < 22; l++)
                    {
                        var dir = Rad(rng.Next(80), 80);
                        float rise = rng.NextSingle() - .45f;
                        var bud = q + dir * h * (.085f + rng.NextSingle() * .068f) + Y * rise * h * .14f;
                        var tip = bud + (dir + Y * .24f) * (.037f + rng.NextSingle() * .07f) * h;
                        var wing = dir.Cross(Y) * h * .047f;
                        var tint = leaf.Lightened(.32f * rng.NextSingle());
                        tint.A = .35f;
                        Quad(bud - Y * .23f, bud + wing, tip, bud - wing, tint);
                        Quad(bud - dir * .24f, bud + Y * h * .052f, tip, bud - Y * h * .051f, tint);
                    }
                }
            }
        }
    }

    static void Landscape(TownScene3D scene)
    {
        var terrain = new Mason();
        var trees = new Mason();
        var rng = new Random(7319);
        // Keep one continuous embankment even before the player purchases a fort.
        Vector3 Shore(int i) => Mason.Rad(i, 144) * new Vector3(99, 0, 74);
        for (int i = 0; i < 144; i++)
        {
            var a = Shore(i); var b = Shore(i + 1);
            terrain.Quad(a - Y, b - Y, b + Y * 2, a + Y * 2, Slate);
            terrain.Quad(a + Y * 2, b + Y * 2, b * .92f + Y * 2, a * .92f + Y * 2, Stone);
            terrain.Quad(a * .92f + Y * 2, b * .92f + Y * 2, b * .92f - Y, a * .92f - Y, Bronze);
            var curb = a * .93f + Y * 2;
            terrain.Tube(curb + Y, b * .93f + Y * 3, .15f, .15f, Bronze, 4, false);
            terrain.Ring(curb, 0, 1.14f, .24f, .2f, Jade, 5);
            if (i % 3 == 0)
            {
                var v = a * .91f;
                terrain.Rock(v, new(5, 5, 4), Slate, i);
                if (v.Z < 32) trees.Tree(v, 5 + rng.NextSingle() * 6, i % 12 == 0, i);
                else
                {
                    terrain.Ring(curb, 1, 2.45f, .35f, .29f, Bronze, 6);
                    terrain.Orb(curb + Y * 2.5f, .49f, Ivory, 6);
                    trees.Rock(v + Y * 2.6f, new(3, 2, 2.7f), Leaf, i);
                }
            }
        }
        // Raised terraces meet at narrow stone streets, leaving a canal down the middle.
        foreach (var lot in Lots)
        {
            var p = lot.Position;
            var foot = p - Y * lot.Rise;
            terrain.Box(foot - Y, 22, lot.Rise + .72f, 21, Slate);
            terrain.Box(p - Y * .58f, 22.4f, .42f, 21.4f, Bronze);
            terrain.Box(p - Y * .17f, 22.6f, .2f, 21.6f, Stone);
            // A stone-and-jade lotus mosaic stays visible until the building's foundation covers it.
            terrain.Ring(p, .035f, .08f, 7.5f, 7.5f, Bronze, 32);
            terrain.Ring(p, .081f, .10f, 7.1f, 7.1f, Jade, 32);
            for (int j = 0; j < 12; j++)
            {
                var v = Mason.Rad(j, 12);
                var side = v.Cross(Y);
                var centre = p + Y * .115f;
                terrain.Quad(centre, centre + v * 3 + side * .76f, centre + v * 6.7f, centre + v * 3 - side * .76f, j % 2 == 0 ? Stone : Gold);
            }
            terrain.Ring(p, .12f, .15f, 1.3f, 1.3f, Bronze);
            foreach (int s in Signs)
            {
                var q = p + X * s * 9;
                terrain.Box(q - Y * .1f, 2.4f, .4f, 19, Jade);
                trees.Tree(q - Z * 7, 6 + rng.NextSingle() * 5, rng.Next(3) == 0, rng.Next());
                for (int j = -2; j < 4; j++)
                {
                    trees.Rock(q + Z * j * 2.35f + Y * .56f, new(1.7f, 2, 1.9f), Leaf, rng.Next());
                    terrain.Rock(q + X * s * 2.1f + Z * j * 3 - Y * lot.Rise * .47f, new(2.4f, lot.Rise * 1.35f, 3.8f), Slate, rng.Next());
                }
                var lamp = p + X * s * 6 + Z * 9;
                terrain.Spire(lamp, .67f, 2.8f);
                terrain.Orb(lamp + Y * 2, .46f, Ivory, 6);
            }
            foreach (var next in Lots)
            {
                var delta = next.Position - p;
                if (delta.X < 0 || (delta.X == 0 && delta.Z < 0) || delta.Length() > 32.1f) continue;
                var side = delta.Cross(Y).Normalized() * 2;
                var left = p + Y * .12f + delta * .32f;
                var right = p + Y * .12f + delta * .68f;
                for (int k = 0; k < 12; k++)
                {
                    Vector3 Span(float t) => left.Lerp(right, t) + Y * (1.55f * Mathf.Sin(t * Mathf.Pi));
                    var a = Span(k / 12f); var b = Span((k + 1) / 12f);
                    terrain.Quad(a - side, b - side, b + side, a + side, k % 2 == 0 ? Stone : Bronze);
                    foreach (int s in Signs)
                    {
                        terrain.Tube(a + side * s + Y, b + side * s + Y, .13f, .13f, Coral, 5, false);
                        if (k % 2 == 0) terrain.Ring(a + side * s, 0, 1.3f, .14f, .12f, Gold, 5);
                    }
                }
            }
        }
        // Axial approach from the sea gate to the central plaza.
        for (int j = 0; j < 12; j++)
        {
            var q = Z * (59.5f + j);
            float h = 4 - .17f * j;
            terrain.Box(q, 6, h, 1.04f, Stone);
            if (j % 3 == 0)
                foreach (int side in Signs) terrain.Spire(q + X * 3 * side + Y * h, .55f, 2);
        }
        // Sloping rock mass under the palace and a split waterfall into its forecourt.
        terrain.Ring(new(0, 0, -10), -4, 6, 36, 29, Slate, 28);
        for (int i = 0; i < 64; i++)
        {
            var v = Mason.Rad(i, 64);
            var p = v * 31 - Z * 10;
            float h = v.Z > .5f ? 6 : 11;
            terrain.Rock(p + Y * h * .35f, new(5, h * 1.6f, 5), i % 3 == 0 ? Stone : Slate, i);
            if (i % 2 == 0 && v.Z < .55f) trees.Tree(p + Y * h * .65f, 6 + rng.NextSingle() * 6, i % 8 == 0, i);
        }
        foreach (int s in Signs)
        {
            var p = new Vector3(s * 20, 0, 17);
            for (int i = -3; i <= 3; i++)
            {
                var q = p + X * i * 3 - Z * (Mathf.Abs(i) * .78f + 1.6f);
                float height = 18 - Mathf.Abs(i) * 1.8f;
                terrain.Rock(q + Y * 6, new(6, height, 6), Slate, rng.Next());
                if (Mathf.Abs(i) >= 2) trees.Tree(q + Y * (height * .47f + 5), 7, i < 0, rng.Next());
            }
            terrain.Box(p + Y * 14 - Z * 1.5f, 10, 1, 9, Slate);
            terrain.Box(p + Y * 15 - Z * 1.5f, 9, .15f, 9, Jade);
            Cascade(scene, p + Y * 15.25f + Z * 2.9f, 8, 15.25f);
            Cascade(scene, p + X * s * 5.6f + Y * 11 + Z * 1.3f, 2, 11);
            foreach (int side in Signs)
            {
                var bank = p + X * side * 7.7f + Z * 3;
                for (int j = 0; j < 20; j++)
                {
                    var q = bank + X * (rng.NextSingle() - .5f) * 2 + Y * rng.NextSingle() * 10;
                    terrain.Rock(q, new(2.6f, 3, 2.1f), Slate, rng.Next());
                    trees.Rock(q + Y * 1.2f, new(2.4f, 1.3f, 2.4f), Leaf, rng.Next());
                }
            }
            foreach (var q in new[] { p + Z * 7, new Vector3(s * 49, 10, 8), new Vector3(s * 29, 10, 46) })
                scene.AddChild(new OmniLight3D
                {
                    Position = Centre + q + Y * 4,
                    LightColor = q.Y < 1 ? new Color("56e8ff") : new Color("ffc166"),
                    LightEnergy = 4.5f,
                    OmniRange = 18,
                    OmniAttenuation = 1.5f
                });
        }
        // Ferns and trailing vines break up the bare basalt between the two cascades.
        for (int i = 0; i < 32; i++)
        {
            float x = rng.NextSingle() * 22 - 11;
            var p = new Vector3(x, 9, 21 - x * x * .013f);
            for (int j = 0; j < 7; j++)
            {
                var v = p + X * (rng.NextSingle() - .5f) * 2 + Z * rng.NextSingle() * 2 - Y * j * .96f;
                terrain.Rock(v, new(2.1f, 4.2f, 2.1f), Slate, rng.Next());
                if (rng.NextSingle() < .54f) trees.Rock(v + Z * 1.5f, new(1.38f, 1.4f, 1.3f), Leaf, rng.Next());
            }
        }
        // A few distant karst outcrops, with gaps of open sea between them.
        foreach (int i in new[] { 24, 26, 30, 31, 37, 39 })
        {
            var p = Mason.Rad(i, 42) * new Vector3(166, 0, 142);
            for (int j = 0; j < 21; j++)
            {
                var off = Mason.Rad(j, 21) * rng.NextSingle() * 21;
                var q = p + off;
                float h = 4 + (24 - off.Length()) * (.28f + rng.NextSingle() * .84f);
                terrain.Rock(q, new(7, h * 1.6f, 8), new Color("485e68"), rng.Next());
                for (int l = 0; l < 6; l++)
                {
                    var v = q + Mason.Rad(l, 6) * 3 + Y * (h * .62f + rng.NextSingle() * 3);
                    trees.Rock(v, new(4, 5, 4), new Color("315852"), rng.Next());
                }
            }
        }
        foreach (var mesh in new[] { terrain.Finish(), trees.Finish() })
        {
            mesh.Position = Centre;
            scene.AddChild(mesh);
        }
        scene.AddChild(new MeshInstance3D
        {
            Name = "Lagoon",
            Position = Centre,
            Mesh = new PlaneMesh { Size = new(2300, 2300) },
            MaterialOverride = new ShaderMaterial { Shader = new Shader { Code = """
                shader_type spatial;
                render_mode cull_disabled;
                varying vec2 p;
                void vertex(){p=VERTEX.xz;}
                void fragment(){
                    float d=length(p*vec2(.76,1.));
                    float t=TIME*.75;
                    float a=sin(p.y*2.2+sin(p.x*.9+t)+1.9*sin(p.x*.29+p.y*.47+t)+t)
                        +sin(p.y*.85-p.x*.12+sin(p.x*.32-p.y*.27-t));
                    float ripple=sin(p.x*.17+t)+cos(p.y*.34-t);
                    vec3 sea=mix(vec3(.006,.048,.095),vec3(.008,.26,.26),.82-.68*smoothstep(56.,115.,d)+.06*ripple);
                    sea+=vec3(.012,.065,.074)*a*.31;
                    sea+=vec3(.36,.3,.19)*smoothstep(1.76,2.,a)*(.16+.65*exp(-abs(p.x+44.)*.023));
                    sea+=vec3(.1,.32,.28)*(1.-smoothstep(.2,3.5,abs(d-77.+a*.5)));
                    float reflection=1.-smoothstep(.0,12.,abs(d-78.+a*.9));
                    sea*=1.-.56*reflection;
                    float gleam=pow(.5+.5*cos(48.*atan(p.x,p.y+.0001)+.72*a),9.);
                    sea+=vec3(.39,.21,.045)*gleam*reflection*(.55+.24*ripple);
                    float foam=length(vec2(abs(p.x)-20.,p.y-23.9)*vec2(.58,1.));
                    sea+=vec3(.48,.8,.83)*(1.-smoothstep(1.,4.7,foam+.7*a));
                    ALBEDO=sea*.48;
                    EMISSION=mix(sea*.5,vec3(.8,.47,.23),smoothstep(95.,295.,d));
                    ROUGHNESS=.69;
                }
                """ } }
        });
    }

    static void Cascade(TownScene3D scene, Vector3 crest, float width, float height)
    {
        var mesh = new SurfaceTool();
        mesh.Begin(Mesh.PrimitiveType.Triangles);
        void Point(float u, float v)
        {
            mesh.SetUV(new Vector2(u, v));
            mesh.AddVertex(new Vector3((u - .5f) * width * (1 + .12f * v), -height * v * v, 4 * v));
        }
        for (int i = 0; i < 18; i++)
        {
            float a = i / 18f, b = (i + 1) / 18f;
            Point(0, a); Point(1, a); Point(1, b); Point(0, a); Point(1, b); Point(0, b);
        }
        scene.AddChild(new MeshInstance3D
        {
            Position = Centre + crest,
            Mesh = mesh.Commit(),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            MaterialOverride = new ShaderMaterial { Shader = new Shader { Code = """
                shader_type spatial;
                render_mode unshaded,cull_disabled;
                void fragment(){
                    float x=UV.x+.016*sin(UV.y*8.-TIME*3.)*UV.y;
                    float t=UV.y*24.-TIME*12.;
                    float lace=sin(x*381.+sin(t)*.5)*.11+sin(x*176.+sin(t))*.16+cos(x*79.+sin(t))*.15+sin(x*31.+t)*.16;
                    lace+=.14*sin(x*11.+cos(t+x*98.));
                    float foam=smoothstep(.72,1.,UV.y)+1.-smoothstep(.0,.2,UV.y);
                    ALBEDO=mix(vec3(.015,.31,.43),vec3(.72,1.,1.),clamp(.45+lace+foam,.0,1.));
                    ALPHA=smoothstep(0.,.11,min(x,1.-x))*(.89+.14*lace);
                }
                """ } }
        });
        // Splash cloud at the foot of the fall, rising from an elliptical impact zone.
        if (width < 4) return;
        var spray = new GpuParticles3D
        {
            Position = Centre + crest + Z * 4 - Y * (height - .3f),
            Amount = 180,
            Lifetime = 1.28,
            Preprocess = 1.3,
            VisibilityAabb = new Aabb(new(-10, -2, -6), new(20, 9, 14)),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
                EmissionBoxExtents = new(width * .47f, .15f, .52f),
                Direction = Y + Z * .38f,
                Spread = 48,
                InitialVelocityMin = 1.2f,
                InitialVelocityMax = 5.8f,
                Gravity = new(0, -6, 0),
                ScaleMin = .4f,
                ScaleMax = 1.55f,
                ColorRamp = new GradientTexture1D { Gradient = new Gradient { Colors = [new Color(.82f, 1, 1, .62f), new Color(.8f, 1, 1, 0)] } }
            },
            DrawPass1 = new QuadMesh { Size = new(1.7f, 1.7f), Material = new ShaderMaterial { Shader = new Shader { Code = """
                shader_type spatial;
                render_mode unshaded, cull_disabled, depth_draw_never;
                void vertex(){
                    MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
                    VERTEX*=length(MODEL_MATRIX[0].xyz);
                }
                void fragment(){
                    ALBEDO=COLOR.rgb;
                    ALPHA=COLOR.a*(1.-smoothstep(.0,.5,distance(UV,vec2(.5))))*.39;
                }
                """ } } }
        };
        scene.AddChild(spray);
    }
}
