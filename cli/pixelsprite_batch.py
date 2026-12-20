#!/usr/bin/env python3
"""Draw a batch of original sprites from small recipes using only Python."""
import argparse
import json
import re
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_colors(path):
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    colors = []
    if path.suffix.lower() == ".gpl":
        if not lines or lines.pop(0) != "GIMP Palette":
            raise ValueError(f"{path.name} is missing its GIMP Palette header")
        for line in lines:
            if line.startswith(("#", "Name:", "Columns:")):
                continue
            parts = line.split()[:3]
            if len(parts) != 3 or any(not re.fullmatch(r"[0-9]{1,3}", v) or int(v) > 255 for v in parts):
                raise ValueError(f"Invalid RGB triplet in {path.name}")
            colors.append("".join(f"{int(v):02X}" for v in parts))
    else:
        for line in lines:
            if not re.fullmatch(r"#?[a-fA-F0-9]{6}", line):
                raise ValueError(f"Invalid hex color in {path.name}")
            colors.append(line[-6:].upper())
    if not 1 <= len(colors) <= 256:
        raise ValueError(f"{path.name} must have 1 to 256 colors")
    return colors


def palettes(folder):
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".hex", ".gpl") and p.is_file())
    if not files:
        raise ValueError("No .hex or .gpl files found")
    groups = {}
    for path in files:
        colors = read_colors(path)
        item = groups.setdefault(path.stem, dict(name=path.stem, colors=colors, files=[]))
        if colors != item["colors"]:
            raise ValueError(f"Palette formats disagree for {path.stem}")
        item["files"].append(path.name)
    return groups


def shape(kind, x, y):
    """Return a color role on a 32 by 32 grid. Mirror across the center."""
    d = abs(x - 15.5)
    if kind == "potion":
        r = d*d + (y-19)**2
        if 2 <= y <= 5 and d < 4:
            return 1 if x < 16 else 2
        if 6 <= y <= 7 and d < 6:
            return 3
        if (8 <= y <= 11 and d < 4) or r < 111:
            if (x == 9 and 14 <= y <= 18) or (x, y) in ((18, 21), (19, 20), (12, 24)):
                return 3
            if y >= 17 + (x // 4) % 2:
                return 1 if y < 23 else 2
            return 2 if x > 17 else 3
    elif kind == "shield":
        if 3+d*.28 <= y <= 29-d*.95 and d <= 12-(max(0, y-12)*.18):
            if d > 9 or y < 6+d*.28 or y > 25-d*.95:
                return 1
            if d + abs(y-14)*.62 < 4.8:
                return 3 if x < 16 else 1
            return 2
    elif kind == "ship":
        if 3 <= y <= 23 and d < min((y-1)*.52, 5):
            if d*d+(y-13)**2 < 10:
                return 2
            return 1 if y < 8 or y > 21 else 3
        if 4 <= d <= 12 and 8+d <= y <= 21+d*.33:
            return 1 if y > 14+d*.65 else 2
        if 24 <= y <= 29 and d <= (30-y)*.57:
            return 3 if d < 1 else 1
    return None


def sprite(spec, groups):
    name, kind = spec["name"], spec["kind"]
    scale = spec.get("scale", 1)
    if not isinstance(name, str) or not re.fullmatch("[a-z][a-z0-9_-]{0,63}", name) or name == "atlas":
        raise ValueError("Use a short lowercase sprite name other than atlas")
    if kind not in ("ship", "shield", "potion") or type(scale) is not int or not 1 <= scale <= 8:
        raise ValueError("Use ship, shield or potion and an integer scale of 1 to 8")
    colors = groups[spec["palette"]]["colors"]
    roles = spec["roles"]
    if len(roles) != 4 or any(type(i) is not int or not 0 <= i < len(colors) for i in roles):
        raise ValueError("Supply four valid color indexes for ink, accent, shade and light")
    swatches = [bytes.fromhex(colors[i]) + b"\xff" for i in roles]
    pixels = []
    for y in range(32):
        for x in range(32):
            index = shape(kind, x, y)
            if index is None and any(shape(kind, x+dx, y+dy) is not None for dx, dy in ((0,1),(0,-1),(1,0),(-1,0))):
                index = 0
            pixels.append(swatches[index] if index is not None else bytes(4))
    size = 32*scale
    return name, size, b"".join(pixels[(y//scale)*32+x//scale] for y in range(size) for x in range(size))


def png(w, h, rgba):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))

    header = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    rows = b"".join(b"\0"+rgba[i:i+w*4] for i in range(0, len(rgba), w*4))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def write_sprite(out, name, side, rgba):
    (out / f"{name}.png").write_bytes(png(side, side, rgba))
    # Both opaque formats use black under transparent pixels. Rows are multiples of four.
    rgb = b"".join(rgba[i:i+3] for i in range(0, len(rgba), 4))
    (out / f"{name}.ppm").write_bytes(f"P6\n{side} {side}\n255\n".encode("ascii") + rgb)
    header = struct.pack("<2sIHHI", b"BM", 54+len(rgb), 0, 0, 54)
    dib = struct.pack("<IiiHHIIiiII", 40, side, -side, 1, 24, 0, len(rgb), 2835, 2835, 0, 0)
    bgr = b"".join(rgb[i:i+3][::-1] for i in range(0, len(rgb), 3))
    (out / f"{name}.bmp").write_bytes(header+dib+bgr)


def run(args):
    groups = palettes(args.palettes)
    inputs = sorted(args.input.glob("*.json")) if args.input.is_dir() else [args.input]
    if not 1 <= len(inputs) <= 32:
        raise ValueError("Choose one recipe or a folder of 1 to 32 recipes")
    items = [sprite(json.loads(path.read_text(encoding="utf-8-sig")), groups) for path in inputs]
    if len(set(name for name, _, _ in items)) != len(items):
        raise ValueError("Recipes must use distinct sprite names")
    pad = args.padding
    w = sum(s+pad for _, s, _ in items)+pad
    h = max(s for _, s, _ in items)+2*pad
    atlas = bytearray(w*h*4)
    frames = []
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    x = pad
    for name, size, rgba in items:
        write_sprite(out, name, size, rgba)
        for y in range(size):
            start = ((y+pad)*w+x)*4
            atlas[start:start+size*4] = rgba[y*size*4:(y+1)*size*4]
        frames.append(dict(name=name, x=x, y=pad, w=size, h=size))
        x += size+pad
    (out / "atlas.png").write_bytes(png(w, h, atlas))
    report = dict(palettes=list(groups.values()), count=len(groups))
    sheet = dict(image="atlas.png", width=w, height=h, padding=pad, origin="top-left", frames=frames)
    for filename, data in (("01_palette_report.json", report), ("02_atlas_manifest.json", sheet)):
        (out / filename).write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    sets = "palette" if len(groups) == 1 else "palettes"
    sprites = "sprite" if len(items) == 1 else "sprites"
    print(f"Checked {len(groups)} {sets}. Wrote {len(items)} {sprites} and a {w} x {h} atlas.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["demo"], default="demo")
    parser.add_argument("--input", type=Path, default=ROOT / "examples")
    parser.add_argument("--palettes", type=Path, default=ROOT / "palettes")
    parser.add_argument("--padding", type=int, choices=range(33), default=2, metavar="0-32")
    parser.add_argument("--out", type=Path, default=Path("_demo_out"))
    try:
        run(parser.parse_args())
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
