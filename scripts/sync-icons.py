#!/usr/bin/env python3
"""Copy the Sharplight icon set (24 x 24 stroke paths) from the engine's design tokens into _data/icons.json.

Usage: scripts/sync-icons.py [path/to/sharplight/design/icons.json]   (default: ../sharplight/design/icons.json)
_includes/icon.html draws them ({% include icon.html name="bolt" %}); styling (1.8 px stroke, round caps) is in site.css.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "sharplight" / "design" / "icons.json"
icons = {i["name"]: i["path"] for i in json.loads(src.read_text())["icons"] if i["set"] == "icon"}
(ROOT / "_data" / "icons.json").write_text(json.dumps(icons, indent=1, sort_keys=True) + "\n")
print(f"{len(icons)} icons -> _data/icons.json")
