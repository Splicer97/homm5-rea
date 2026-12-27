# Bake original beveled lotus signs at the resolution of the H5 possession textures.
# Run godot --headless --script tools/naga/lotus.gd before build_naga_pak.py.
extends SceneTree

func _init():
    var palette = {
        "RED":"f60818", "BLUE":"1147e8", "GREEN":"25bc16", "YELLOW":"ffe613",
        "ORANGE":"ff8a0b", "TEAL":"85ccff", "PURPLE":"78199a", "BROWN":"75411d"
    }
    var folder = get_script().resource_path.get_base_dir()
    if not bake(folder, "lotus.svg", "Lotus_", palette): return
    if not bake(folder, "sylvan_teal.svg", "Sylvan_", {"TEAL": palette.TEAL}): return
    quit()

func bake(folder, svg, prefix, palette):
    var mask = Image.new()
    var path = folder.path_join(svg)
    if mask.load_svg_from_string(FileAccess.get_file_as_string(path), 2.0) != OK:
        quit(1)
        return false
    for key in palette:
        var tint = Color(palette[key])
        var icon = mask.duplicate()
        for y in icon.get_height():
            for x in icon.get_width():
                var p = mask.get_pixel(x, y)
                if p.a == 0: continue
                var color = tint * minf(1, p.r * 1.5)
                color = color.lerp(Color.WHITE, maxf(0, p.r - 0.68) * 1.45)
                icon.set_pixel(x, y, Color(color.b, color.g, color.r, p.a))
        icon.fix_alpha_edges()
        icon.resize(128, 128, Image.INTERPOLATE_LANCZOS)
        # DDS_HEADER, uncompressed BGRA8, matching build_naga_pak.dds_rgba8_bytes.
        var file = FileAccess.open(folder.path_join("icons/" + prefix + key + ".dds"), FileAccess.WRITE)
        if file == null:
            quit(1)
            return false
        file.store_buffer("DDS ".to_ascii_buffer())
        for field in [124, 0x1007, 128, 128, 512, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                32, 0x41, 0, 32, 0xff0000, 0xff00, 0xff, 0xff000000, 0x1000, 0, 0, 0, 0]:
            file.store_32(field)
        file.store_buffer(icon.get_data())
        file.close()
    return true
