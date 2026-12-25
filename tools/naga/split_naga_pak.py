#!/usr/bin/env python3
"""Split an existing game/mods/CrownOfTheDeep-Naga.pak into parts below GitHub's 100 MB limit.

Reads the single pak and writes CrownOfTheDeep-Naga-01.pak, -02.pak, ... into the same
directory (or --out-dir), removing the single pak only when --remove-src is passed.
"""
import argparse
import os
import zipfile

import pak_parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="game/mods/CrownOfTheDeep-Naga.pak")
    ap.add_argument("--out-dir", default="game/mods")
    ap.add_argument("--max-bytes", type=int, default=pak_parts.MAX_PART_BYTES)
    ap.add_argument("--remove-src", action="store_true")
    a = ap.parse_args()
    with zipfile.ZipFile(a.src) as z:
        entries = [(info.filename, z.read(info)) for info in z.infolist() if not info.filename.endswith("/")]
    pak_parts.write_split_parts(entries, a.out_dir, max_bytes=a.max_bytes)
    if a.remove_src:
        os.remove(a.src)
        print("removed", a.src)


if __name__ == "__main__":
    main()
