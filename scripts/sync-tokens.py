#!/usr/bin/env python3
"""Copy the engine's generated design-token stylesheet into assets/css/tokens.css.

Usage: scripts/sync-tokens.py [path/to/sharplight-tokens.css]
  (default: ../sharplight/src/Sharplight.DesignTokens/wwwroot/sharplight-tokens.css, generated from design/tokens.json
  by tools/design-tokens; see the engine's docs/design-tokens.md)
The site's colours, fonts, radii, spacing and the five accent palettes come only from these --sl-* properties;
assets/css/site.css maps them to short aliases and never repeats a token value.
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (
    ROOT.parent / "sharplight" / "src" / "Sharplight.DesignTokens" / "wwwroot" / "sharplight-tokens.css")
text = src.read_text()
if "--sl-color-accent" not in text:
    sys.exit(f"{src}: not a Sharplight token stylesheet")
dst = ROOT / "assets" / "css" / "tokens.css"
dst.write_text(text)
print(f"{src} -> {dst.relative_to(ROOT)} ({len(text.splitlines())} lines)")
