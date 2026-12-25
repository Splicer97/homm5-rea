# HoMM5: Crown of the Deep

**Crown of the Deep** is an **unofficial, fan-made expansion** for *Heroes of Might and Magic V:
Tribes of the East* — not an official Ubisoft/Nival product and not affiliated with or endorsed by
them. It is a personal fork of **[H5Reborn](https://github.com/ChocolateVS/homm5-rea)** by
[ChocolateVS](https://github.com/ChocolateVS), a from-scratch reimplementation of *Tribes of the
East* (3.1) on Godot 4 (C#/.NET 10), for Windows, Linux and macOS, with modern peer-to-peer and
online-lobby multiplayer. Many thanks to ChocolateVS for H5Reborn and the reverse-engineering work
it is built on.

On top of H5Reborn, this fork adds:

- **The Sanctuary faction (`TOWN_NAGA`)** — the Naga people; a new 9th town (the original eight factions
  are untouched) with 21 creatures, its own heroes, town buildings, 3D town interior, music and texts. Selecting Naga in
  a custom game turns your starting town into a Naga town. The faction's models, animations, textures,
  sounds, music and texts come from the fan-made **Sanctuary mod for Heroes of Might and Magic V** by
  **LordKhorne / Megapocalypse Team** (https://www.moddb.com/mods/snctuary-mod, also credited there:
  Zahar, Khorne, Nekross, Kyoshiro and Asderuki) — huge thanks to its authors, without their work this
  expansion would not exist.
- **Russian and English languages** — the client can run with Russian texts and Cyrillic bitmap fonts
  built in (chosen by the system language, or Options → H5Reborn → Game → Language); English uses the
  stock game texts plus the English translation of the Sanctuary mod.
- macOS support, the "HoMM5: Crown of the Deep" build name, fixed exit behaviour and custom-game
  faction selection.

**You need your own copy of the original game.** H5Reborn contains no original game assets: it reads
the game data (`data/*.pak`, music, video, maps…) at runtime from your installed copy. Point it at
the game folder with the `H5_GAME_DIR` environment variable or a `game_dir.txt` file next to the
executable; common GOG/Ubisoft/Steam (and Wine/Proton/Heroic/Lutris on Linux) locations are found
automatically.

With both a stock 3.1 install and a *Might & Magic: Heroes 5.5* install, H5Reborn asks at startup which one to
play (the last choice is preselected). Name the folders with `stock=<path>` and `mmh55=<path>` lines in
`game_dir.txt` if they are not found automatically; `--target=stock` / `--target=mmh55` (or `H5_TARGET`) skips the
question.

**Beta builds:** Windows x64 and Linux x64 archives are in [`beta/`](beta/). See
[`beta/README-BETA.md`](beta/README-BETA.md) for requirements and launch options.

## Building

Requirements: .NET 10 SDK and Godot 4.8 .NET (mono) edition. On macOS both have official
Apple Silicon / Intel builds; use the **.NET** edition of Godot (the standard one has no C#).

On macOS the game install is found through `H5_GAME_DIR`, a `game_dir.txt`, or the usual
Steam / GOG / Wine-prefix locations (CrossOver, Whisky, Heroic, Porting Kit).

Release exports use `game/export_presets.cfg` (presets "Windows Desktop", "Linux" and "macOS"),
e.g. `godot --headless --path game --export-release Linux ../build/linux/HoMM5-Crown-of-the-Deep.x86_64` (export templates for
4.8.stable.mono must be installed). The macOS preset produces a universal ad-hoc signed `build/macos/HoMM5 - Crown of the Deep.zip`:
`godot --headless --path game --export-release macOS "../build/macos/HoMM5 - Crown of the Deep.zip"`.

```sh
dotnet build H5Reborn.sln            # libraries, dedicated server, tools and tests
dotnet test H5Reborn.sln             # test suite (tests that need game data look for your install)
dotnet build game/H5Reborn.csproj    # the Godot client
```

Run the client from the Godot editor (open `game/project.godot`), or from the command line:
`godot --path game` (main menu) or `godot --path game -- --combat-vs-ai=0,3` (duel against the computer).
Dedicated server: `dotnet run --project src/H5.Server -- --port 27615`.

Documentation: [`docs/`](docs/) (architecture, display, multiplayer, file formats, rules audits).
