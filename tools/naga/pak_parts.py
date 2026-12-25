"""Helpers for the Crown of the Deep Naga pak split into GitHub-sized parts.

Each part is a normal zip/.pak archive; H5Reborn mounts all `CrownOfTheDeep-Naga-*.pak`
parts as overlays.  Keeping every part under GitHub's 100 MB file limit lets the pak
live in the repository without Git LFS.
"""
import glob
import os
import zipfile
import zlib

PREFIX = "CrownOfTheDeep-Naga"
MAX_PART_BYTES = 75_000_000


def part_paths(directory):
    return sorted(glob.glob(os.path.join(directory, PREFIX + "-*.pak")))


def read_paths(directory):
    """All Naga pak files in mount order: split parts, else a legacy single pak."""
    parts = part_paths(directory)
    if not parts:
        single = os.path.join(directory, PREFIX + ".pak")
        if os.path.exists(single):
            parts = [single]
    return parts


def write_split_parts(entries, out_dir, base=PREFIX, max_bytes=MAX_PART_BYTES):
    """Write `(name, data)` entries into `base-01.pak`, `base-02.pak`, ... under `out_dir`.

    Entries are sorted by path and packed in order while their compressed size stays under
    `max_bytes`; an entry is never split across archives.  Old `base-*.pak` files are removed.
    Returns the list of written paths.
    """
    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, base + "-*.pak")):
        os.remove(old)
    items = sorted(entries)
    parts = []
    cur = []
    cur_size = 0
    for name, data in items:
        # Estimate the actual deflated size (same level as the writer below) plus the zip headers.
        est = len(zlib.compress(data, 6)) + 160 + 2 * len(name.encode("utf-8"))
        if est + 64 > max_bytes:
            raise SystemExit(f"Naga pak entry too large for one part ({est} bytes): {name}")
        if cur and cur_size + est > max_bytes:
            parts.append(cur)
            cur = []
            cur_size = 0
        cur.append((name, data))
        cur_size += est
    if cur:
        parts.append(cur)
    width = max(2, len(str(len(parts))))
    paths = []
    total = 0
    for index, part in enumerate(parts, 1):
        path = os.path.join(out_dir, f"{base}-{index:0{width}d}.pak")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for name, data in part:
                zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                z.writestr(zi, data)
        size = os.path.getsize(path)
        if size > max_bytes:
            raise SystemExit(f"Naga pak part {path} is {size} bytes, over the {max_bytes} byte limit")
        total += size
        paths.append(path)
        print(f"wrote {path}: {len(part)} entries, {size / 1e6:.1f} MB")
    print(f"wrote {len(paths)} Naga pak part(s): {len(items)} entries, {total / 1e6:.1f} MB total")
    return paths
