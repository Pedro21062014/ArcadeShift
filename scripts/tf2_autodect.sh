#!/usr/bin/env bash
# ArcadeShift TF-1 / TF-2 Automatic Card Detector & Hotplug Mount
# Detects whether slot TF-2 (/dev/mmcblk1p1 or /dev/mmcblk1) contains games,
# mounts it read/write to /roms2, and calls tf2_inject_es.py so EmulationStation
# automatically shows "TF-2 GAMES" as a dedicated emulator with artwork!

set -euo pipefail

MOUNT_POINT="/roms2"
TF2_DEV=""
LOG_FILE="/var/log/arcadeshift-tf2.log"
INJECT_SCRIPT="/opt/arcadeshift/scripts/tf2_inject_es.py"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE" 2>/dev/null || echo "$*"
}

# Detect TF-2 block device (RK3326 / R36S standard: TF-1 is mmcblk0, TF-2 is mmcblk1)
if [[ -b /dev/mmcblk1p1 ]]; then
    TF2_DEV="/dev/mmcblk1p1"
elif [[ -b /dev/mmcblk1 ]]; then
    TF2_DEV="/dev/mmcblk1"
fi

if [[ -z "$TF2_DEV" ]]; then
    log "No TF-2 card detected. Removing TF-2 virtual emulator from ES if present."
    if mountpoint -q "$MOUNT_POINT"; then
        umount -l "$MOUNT_POINT" || true
    fi
    if [[ -f "$INJECT_SCRIPT" ]]; then
        python3 "$INJECT_SCRIPT" --action remove --mount "$MOUNT_POINT"
    fi
    exit 0
fi

log "Detected TF-2 device: $TF2_DEV"
mkdir -p "$MOUNT_POINT"

# Detect filesystem type (FAT32, exFAT, EXT4, NTFS)
FSTYPE=$(blkid -o value -s TYPE "$TF2_DEV" 2>/dev/null || echo "auto")
log "TF-2 filesystem type: $FSTYPE"

if ! mountpoint -q "$MOUNT_POINT"; then
    case "$FSTYPE" in
        vfat|fat32|fat16)
            mount -t vfat -o rw,utf8,umask=000 "$TF2_DEV" "$MOUNT_POINT"
            ;;
        exfat)
            mount -t exfat -o rw,umask=000 "$TF2_DEV" "$MOUNT_POINT"
            ;;
        ext4|ext3|ext2)
            mount -t "$FSTYPE" -o rw,noatime "$TF2_DEV" "$MOUNT_POINT"
            ;;
        ntfs)
            mount -t ntfs-3g -o rw,umask=000 "$TF2_DEV" "$MOUNT_POINT"
            ;;
        *)
            mount -o rw "$TF2_DEV" "$MOUNT_POINT"
            ;;
    esac
    log "Mounted $TF2_DEV on $MOUNT_POINT"
fi

# Inject TF-2 as a visible emulator entry in EmulationStation
if [[ -f "$INJECT_SCRIPT" ]]; then
    python3 "$INJECT_SCRIPT" --action add --mount "$MOUNT_POINT" --device "$TF2_DEV"
fi

log "TF-2 ready and registered as ArcadeShift emulator!"
