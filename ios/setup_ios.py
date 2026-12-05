#!/usr/bin/env python3
"""Creates the iOS resources (app icon, launch colour, localized app names).
Pure Python (no extra packages) so it runs on any build machine."""
import json, math, pathlib, struct, zlib

res = pathlib.Path(__file__).resolve().parent / "App" / "Resources"
assets = res / "Assets.xcassets"
icon_dir = assets / "AppIcon.appiconset"
color_dir = assets / "LaunchBackground.colorset"
for d in (icon_dir, color_dir):
    d.mkdir(parents=True, exist_ok=True)

def write_json(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")

# ---------- icon 1024x1024: golden target with a star ----------
S = 1024; cx, cy = 512, 540
BG = (20, 17, 11); GOLD = (224, 180, 76); GOLD2 = (245, 210, 122)
rings = [(330, 38, GOLD), (230, 38, GOLD2), (130, 38, GOLD)]

def star_contains(x, y, R=48, r=20):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    inside = False; j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]; xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside

rows = []
for y in range(S):
    row = bytearray([0])
    for x in range(S):
        dist = math.hypot(x - cx, y - cy)
        glow = max(0.0, 1 - dist / 520) * 30
        c = (int(BG[0] + glow), int(BG[1] + glow * 0.8), int(BG[2] + glow * 0.3))
        for R, w, col in rings:
            if R - w <= dist <= R:
                c = col
        if dist <= 55:
            c = BG if star_contains(x + 0.5, y + 0.5) else GOLD2
        row += bytes(c)
    rows.append(bytes(row))

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))
(icon_dir / "icon-1024.png").write_bytes(png)
write_json(icon_dir / "Contents.json", {"images": [{"filename": "icon-1024.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}], "info": {"author": "xcode", "version": 1}})
write_json(color_dir / "Contents.json", {"colors": [{"color": {"color-space": "srgb", "components": {"alpha": "1.000", "red": "0x14", "green": "0x11", "blue": "0x0B"}}, "idiom": "universal"}], "info": {"author": "xcode", "version": 1}})
write_json(assets / "Contents.json", {"info": {"author": "xcode", "version": 1}})

# ---------- localized app name on the home screen ----------
for lang, name in (("ar", "الهدف الذهبي"), ("en", "Golden Goal"), ("de", "Goldenes Ziel")):
    d = res / f"{lang}.lproj"; d.mkdir(parents=True, exist_ok=True)
    (d / "InfoPlist.strings").write_text(f'CFBundleDisplayName = "{name}";\nCFBundleName = "{name}";\n', encoding="utf-8")

print("iOS resources written to", res)
