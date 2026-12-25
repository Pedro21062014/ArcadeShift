#!/usr/bin/env python3
"""
Convert cubegm/allfiles.lst (from Backup R36S.img) into EmulationStation gamelist.xml files.
Preserves all 40,818 games across 14 platforms with clean display names.
"""

import argparse
import os
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

PLATFORM_MAP = {
    "MAME": "arcade",
    "FC": "nes",
    "SFC": "snes",
    "GBA": "gba",
    "GB": "gb",
    "GBC": "gbc",
    "MD": "megadrive",
    "PCE": "pcengine",
    "SMS": "mastersystem",
    "GG": "gamegear",
    "WSC": "wonderswancolor",
    "NGPC": "ngpc",
    "PS": "psx",
    "PSP": "psp",
    "N64": "n64",
    "ATARI": "atari2600",
}


def convert_allfiles(allfiles_path: Path, out_dir: Path):
    by_system = defaultdict(list)
    with open(allfiles_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or "|" not in line:
                continue
            parts = line.split("|")
            rel_path = parts[0].strip()
            display = parts[1].strip() if len(parts) > 1 else Path(rel_path).stem
            src_sys = rel_path.split("/")[0].upper()
            target_sys = PLATFORM_MAP.get(src_sys, src_sys.lower())
            filename = rel_path.split("/", 1)[1] if "/" in rel_path else rel_path
            by_system[target_sys].append((filename, display, src_sys))

    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for sys_name, items in sorted(by_system.items()):
        sys_dir = out_dir / sys_name
        sys_dir.mkdir(parents=True, exist_ok=True)
        root = ET.Element("gameList")
        for filename, display, src_sys in items:
            g = ET.SubElement(root, "game")
            ET.SubElement(g, "path").text = f"./{filename}"
            ET.SubElement(g, "name").text = display
            ET.SubElement(g, "desc").text = f"Importado de Backup R36S.img ({src_sys})."
            img_name = Path(filename).stem + ".png"
            ET.SubElement(g, "image").text = f"./images/{img_name}"
            total += 1
        ET.indent(root, space="  ")
        ET.ElementTree(root).write(sys_dir / "gamelist.xml", encoding="utf-8", xml_declaration=True)
        print(f"  {sys_name:16s}: {len(items):5d} games -> {sys_dir / 'gamelist.xml'}")
    print(f"Total exported: {total} games")


def main():
    p = argparse.ArgumentParser(description="Convert Backup R36S.img allfiles.lst into ES gamelist.xml files.")
    p.add_argument("--input", required=True, help="Path to cubegm/allfiles.lst")
    p.add_argument("--output", default="/roms", help="Output ROMs root directory")
    args = p.parse_args()
    convert_allfiles(Path(args.input), Path(args.output))


if __name__ == "__main__":
    main()
