# Sanctuary town models

Run Blender from the repository root with factory settings. Each generator writes its editable scene here and the corresponding GLB to `game/assets/sanctuary/`. Back up manual edits before regenerating.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/naga/blender/districts.py
blender -b --factory-startup --python-exit-code 1 -P tools/naga/blender/palace.py
blender -b --factory-startup --python-exit-code 1 -P tools/naga/blender/coast.py
blender -b --factory-startup --python-exit-code 1 -P tools/naga/blender/gate_steles.py
godot --headless --path game --import
dotnet build game/H5Reborn.csproj
```

## Editing the districts

In `sanctuary_districts.blend`, each collection contains the interchangeable levels of one building. Only the highest level starts visible. Use the Outliner to isolate another level. The palace, landscape and archive dragon are separate.

- Preserve each object name (`ModObjectName_level`), its origin and the `Tint` vertex attribute. Apply rotations and scale before export. The game places the local meshes using the lot definitions in `SanctuaryCity.cs`. Moving a whole object in Blender only changes the layout preview.
- Export all 35 meshes, including hidden levels, to `districts.glb` with normals, active vertex colors and no materials. The alpha channel selects the shader treatment, including roof tiles, masonry, brocade, lanterns and water.
- The palace uses four additive meshes instead. The generator saves the editable scene before baking the materials and joining each tier for Godot.

For an in-game check, run the .NET Godot client with the game data configured and an existing output directory.

```sh
mkdir -p /tmp/sanctuary-check
godot --path game -- --target=stock --adventure=A2M1 --adventure-close-boxes --town-open --town-unplaced=TOWN_NAGA --town-build-all --town-shots=/tmp/sanctuary-check --town-goto=focus-MagicGuild+focus-Tavern+focus-Shipyard
```

## Sanctuary surfaces

Run `blender -b --factory-startup -P tools/naga/blender/surfaces.py` before the Godot import to regenerate the three 1024² linear maps. The script also runs in Python with NumPy. Keep mipmaps enabled, lossless compression and the channels independent.

| Map | Red | Green | Blue |
| --- | --- | --- | --- |
| craft | masonry relief | overlapping roof tiles | timber grain |
| weather | mineral veins | cloud and weathering mask | foliage |
| currents | wave slope X | wave slope Z | foam and waterfall streaks |

The shader reads vertex alpha as a material tag. Keep the thresholds in `architecture.gdshader` aligned with `districts.py`, `palace.py` and the landscape builder. The lagoon uses a mirrored viewport through the game’s SeaReflection component. Its surface belongs to SeaLayer so the mirror never samples itself.
