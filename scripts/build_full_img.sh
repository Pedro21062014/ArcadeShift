#!/usr/bin/env bash
# ArcadeShift Full Image Builder (System + All 40,818 Games from Backup R36S.img)
# Merges the lightweight ArcadeShift overlay onto a copy of your Backup R36S.img
# without modifying your original Google Drive backup!
#
# Usage:
#   bash scripts/build_full_img.sh /path/to/Backup_R36S.img /path/to/ArcadeShift_Full.img

set -euo pipefail

SRC_IMG="${1:-}"
OUT_IMG="${2:-ArcadeShift_Full.img}"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -z "$SRC_IMG" || ! -f "$SRC_IMG" ]]; then
    echo "Usage: bash scripts/build_full_img.sh <path/to/Backup_R36S.img> [output.img]"
    echo "Tip: download Backup R36S.img from Google Drive first (read-only)."
    exit 1
fi

echo "=== Copying backup image to $OUT_IMG (original stays untouched) ==="
cp "$SRC_IMG" "$OUT_IMG"

echo "=== Adding PSP and N64 emulator folders + ArcadeShift package (preserving all original files and games) ==="
MTOOLS_SKIP_CHECK=1 mmd -i "$OUT_IMG" ::/PSP 2>/dev/null || true
MTOOLS_SKIP_CHECK=1 mmd -i "$OUT_IMG" ::/N64 2>/dev/null || true
MTOOLS_SKIP_CHECK=1 mmd -i "$OUT_IMG" ::/ArcadeShift 2>/dev/null || true
MTOOLS_SKIP_CHECK=1 mcopy -o -i "$OUT_IMG" -s "$REPO_DIR/theme" "$REPO_DIR/scripts" "$REPO_DIR/configs" "$REPO_DIR/README.md" ::/ArcadeShift/

echo "=== Done! $OUT_IMG ready for deploy ==="
ls -lh "$OUT_IMG"
