#!/usr/bin/env python3
"""Build the App Store version of the web app into ios/App/www/.

- STORE = true  -> no Polar subscription, no trial, App Store brand name
- removes everything between POLAR_START / POLAR_END markers
- uses the bundled Cairo font (ios/App/www/fonts/Cairo.ttf) when it exists
"""
import re, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "index.html").read_text(encoding="utf-8")
out_dir = root / "ios" / "App" / "www"
out_dir.mkdir(parents=True, exist_ok=True)

html = src.replace("const STORE = false;", "const STORE = true;")
if "const STORE = true;" not in html:
    sys.exit("STORE flag not found")
html = re.sub(r"<!--POLAR_START-->.*?<!--POLAR_END-->", "", html, flags=re.S)
html = re.sub(r"/\*POLAR_START\*/.*?/\*POLAR_END\*/", "", html, flags=re.S)
html = html.replace("<title>فكّر تصبح غنياً</title>", "<title>الهدف الذهبي</title>")

font = out_dir / "fonts" / "Cairo.ttf"
local_font = ("<style>@font-face{font-family:'Cairo';src:url('fonts/Cairo.ttf') format('truetype');"
              "font-weight:200 1000;font-display:swap}</style>")
html = re.sub(r"<!--FONTS_START-->.*?<!--FONTS_END-->",
              local_font if font.exists() else "", html, flags=re.S)

for bad in ("polar", "TGR-", "BUY_URL"):
    if bad.lower() in html.lower():
        sys.exit(f"store build still contains '{bad}'")

(out_dir / "index.html").write_text(html, encoding="utf-8")
print("built", out_dir / "index.html", len(html), "bytes", "(local font)" if font.exists() else "(system font)")
