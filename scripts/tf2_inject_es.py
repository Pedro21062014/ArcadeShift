#!/usr/bin/env python3
"""
ArcadeShift TF-2 Dynamic EmulationStation Injector
Scans a mounted TF-2 games card (/roms2), builds /roms2/gamelist.xml with
auto-discovered images and platform labels, and adds/removes a dedicated
<system name="tf2"> entry inside es_systems.cfg so the user sees the card
as a brand-new emulator with artwork and metadata right in the main carousel.
"""

import argparse
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ES_SYSTEMS_PATHS = [
    Path("/etc/emulationstation/es_systems.cfg"),
    Path("/home/ark/.emulationstation/es_systems.cfg"),
]

SUPPORTED_EXTS = {
    ".zip", ".7z", ".fba", ".nes", ".sfc", ".smc", ".gba", ".gbc", ".gb",
    ".md", ".bin", ".gen", ".sms", ".gg", ".pce", ".ngp", ".ngc", ".ws", ".wsc",
    ".a26", ".a52", ".a78", ".iso", ".cso", ".pbp", ".chd", ".cue", ".m3u",
}

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def find_es_systems(custom_path=None):
    if custom_path:
        return Path(custom_path)
    for p in ES_SYSTEMS_PATHS:
        if p.exists():
            return p
    return ES_SYSTEMS_PATHS[0]


def find_cover(rom_path: Path, mount_root: Path):
    """Look for matching boxart/screenshot in images/ subfolder or alongside ROM."""
    stem = rom_path.stem
    candidates = [
        rom_path.parent / "images" / f"{stem}{ext}" for ext in IMAGE_EXTS
    ] + [
        rom_path.parent / "images" / f"{stem}-image{ext}" for ext in IMAGE_EXTS
    ] + [
        rom_path.parent / f"{stem}{ext}" for ext in IMAGE_EXTS
    ]
    for c in candidates:
        if c.exists():
            return "./" + str(c.relative_to(mount_root)).replace("\\", "/")
    return ""


def build_gamelist(mount_root: Path):
    gamelist = ET.Element("gameList")
    count = 0
    for root, dirs, files in os.walk(mount_root):
        # Skip hidden / system / images folders
        dirs[:] = [d for d in sorted(dirs) if not d.startswith(".") and d.lower() not in {"images", "media", "system volume information", "$recycle.bin"}]
        for fname in sorted(files):
            fpath = Path(root) / fname
            if fpath.suffix.lower() not in SUPPORTED_EXTS:
                continue
            rel = "./" + str(fpath.relative_to(mount_root)).replace("\\", "/")
            plat = fpath.parent.name.upper()
            game = ET.SubElement(gamelist, "game")
            ET.SubElement(game, "path").text = rel
            ET.SubElement(game, "name").text = f"[{plat}] {fpath.stem}"
            ET.SubElement(game, "desc").text = f"Carregado automaticamente do cartão TF-2 ({plat})."
            img = find_cover(fpath, mount_root)
            if img:
                ET.SubElement(game, "image").text = img
            count += 1

    out_path = mount_root / "gamelist.xml"
    ET.indent(gamelist, space="  ")
    tree = ET.ElementTree(gamelist)
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path, count


def inject_system(es_path: Path, mount_root: Path):
    tree = ET.parse(es_path)
    root = tree.getroot()

    # Remove existing tf2 entry to avoid duplicates
    for sys_el in list(root.findall("system")):
        name_el = sys_el.find("name")
        if name_el is not None and name_el.text == "tf2":
            root.remove(sys_el)

    sys_el = ET.SubElement(root, "system")
    ET.SubElement(sys_el, "name").text = "tf2"
    ET.SubElement(sys_el, "fullname").text = "TF-2 Games Card"
    ET.SubElement(sys_el, "path").text = str(mount_root)
    ET.SubElement(sys_el, "extension").text = " ".join(sorted(e for e in SUPPORTED_EXTS))
    ET.SubElement(sys_el, "command").text = "/opt/arcadeshift/scripts/launch_tf2_rom.sh %ROM%"
    ET.SubElement(sys_el, "platform").text = "all"
    ET.SubElement(sys_el, "theme").text = "tf2"

    ET.indent(root, space="  ")
    tree.write(es_path, encoding="utf-8", xml_declaration=True)


def remove_system(es_path: Path):
    if not es_path.exists():
        return False
    tree = ET.parse(es_path)
    root = tree.getroot()
    removed = False
    for sys_el in list(root.findall("system")):
        name_el = sys_el.find("name")
        if name_el is not None and name_el.text == "tf2":
            root.remove(sys_el)
            removed = True
    if removed:
        ET.indent(root, space="  ")
        tree.write(es_path, encoding="utf-8", xml_declaration=True)
    return removed


def main():
    parser = argparse.ArgumentParser(description="Inject or remove TF-2 emulator entry in EmulationStation.")
    parser.add_argument("--action", choices=["add", "remove"], required=True)
    parser.add_argument("--mount", default="/roms2")
    parser.add_argument("--device", default="/dev/mmcblk1p1")
    parser.add_argument("--es-systems", default=None)
    args = parser.parse_args()

    es_path = find_es_systems(args.es_systems)
    mount_root = Path(args.mount)

    if args.action == "add":
        if not mount_root.exists():
            print(f"ERROR: Mount path {mount_root} does not exist.", file=sys.stderr)
            sys.exit(1)
        gamelist_path, count = build_gamelist(mount_root)
        print(f"Generated {gamelist_path} with {count} games from {args.device}.")
        if es_path.exists():
            inject_system(es_path, mount_root)
            print(f"Injected <system name='tf2'> into {es_path}.")
        else:
            print(f"NOTE: {es_path} not found; skipped XML injection (dry-run mode).")
    else:
        if remove_system(es_path):
            print(f"Removed <system name='tf2'> from {es_path}.")
        else:
            print("No TF-2 entry present.")


if __name__ == "__main__":
    main()
