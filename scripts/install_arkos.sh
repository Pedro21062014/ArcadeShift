#!/usr/bin/env bash
# ArcadeShift Installer for R36S (ArkOS / dArkOS - RK3326 ARM64)
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_DIR="/opt/arcadeshift"
THEME_DEST="/roms/themes/ArcadeShift"

echo "=== Installing ArcadeShift for R36S (ArkOS) ==="
mkdir -p "$INSTALL_DIR" "$THEME_DEST" /etc/emulationstation /home/ark/.config/ppsspp/PSP/SYSTEM /home/ark/.config/mupen64plus /roms/psp /roms/n64

cp -r "$REPO_DIR/scripts" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/scripts/tf2_autodect.sh" "$INSTALL_DIR/scripts/tf2_inject_es.py" "$INSTALL_DIR/scripts/sync_catalog.py" "$INSTALL_DIR/scripts/build_full_img.sh"

# Install 640x480 ArcadeShift EmulationStation theme (includes PSP + N64 + TF-2)
cp -r "$REPO_DIR/theme/"* "$THEME_DEST/"

# Install exact button mapping matching Backup R36S.img
cp "$REPO_DIR/configs/r36s_arkos/es_input.cfg" /etc/emulationstation/es_input.cfg

# Install PSP (PPSSPP) tuned configs
cp "$REPO_DIR/configs/ppsspp/ppsspp.ini" /home/ark/.config/ppsspp/PSP/SYSTEM/ppsspp.ini
cp "$REPO_DIR/configs/ppsspp/controls.ini" /home/ark/.config/ppsspp/PSP/SYSTEM/controls.ini

# Install Nintendo 64 (Mupen64Plus) tuned configs
cp "$REPO_DIR/configs/n64/mupen64plus.cfg" /home/ark/.config/mupen64plus/mupen64plus.cfg
cp "$REPO_DIR/configs/n64/InputAutoCfg.ini" /home/ark/.config/mupen64plus/InputAutoCfg.ini

# Install udev hotplug rule for TF-2 automatic detection
if [[ -d /etc/udev/rules.d ]]; then
    cp "$REPO_DIR/scripts/udev/99-arcadeshift-tf2.rules" /etc/udev/rules.d/
    udevadm control --reload-rules || true
fi

# Run initial TF-2 detection immediately
"$INSTALL_DIR/scripts/tf2_autodect.sh" || true

echo "=== ArcadeShift installed! Restart EmulationStation and select Theme: ArcadeShift ==="
