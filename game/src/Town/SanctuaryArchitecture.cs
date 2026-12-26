using Godot;

namespace H5Reborn.Town;

internal static partial class SanctuaryCity
{
    // One library per town screen. Keep the mesh resources, not the 35 scene
    // nodes: previews, highlights and picking must only see the selected tier.
    internal sealed class Districts
    {
        readonly Dictionary<string, Mesh> meshes;

        public Districts()
        {
            var library = GD.Load<PackedScene>("res://assets/sanctuary/districts.glb").Instantiate<Node3D>();
            meshes = library.GetChildren().OfType<MeshInstance3D>()
                .ToDictionary(part => part.Name.ToString(), part => part.Mesh);
            library.Free();
        }

        public Node3D House(string name, int level)
        {
            var key = $"{name}_{level}";
            var root = new Node3D { Name = key };
            root.AddChild(new MeshInstance3D
            {
                Mesh = meshes[key],
                MaterialOverride = Mason.FinishMaterial.Value,
                CastShadow = GeometryInstance3D.ShadowCastingSetting.DoubleSided
            });
            return root;
        }

        // The archive dragon stays animated in arena space. Mount the shrine
        // locally so it follows the dragon's building level and highlight.
        public void AddShrine(Node3D dragon, int level)
        {
            dragon.Position += new Vector3(0, 5, -11);
            var shrine = House("ForestNest", level);
            shrine.Position = dragon.Transform.AffineInverse() * (Centre + new Vector3(30, 10, -15));
            dragon.AddChild(shrine);
        }
    }
}
