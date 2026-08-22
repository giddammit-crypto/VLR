#!/usr/bin/env bash
# =============================================================================
# Art export pipeline for "Vladimirskaya Rus" (Clausewitz / HOI4).
#
# Converts the generated 16:9 PNG artwork into engine-ready .dds:
#   * gfx/interface/vld_frontend_bg.dds  -> 1920x1080, DXT1/BC1 (no alpha)
#   * gfx/loadingscreens/load_N.dds      -> 1920x1080, DXT1/BC1, no mipmaps
#   * gfx/loadingscreens/load_N_small.dds->  410x231,  DXT1/BC1, no mipmaps
#
# ImageMagick handles BC1/DXT1 natively. No alpha is used anywhere, so DXT1
# is the correct, smallest format (1024 KiB per 1080p screen).
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

GEN="generated_art"
OUT_BG="gfx/interface"
OUT_LS="gfx/loadingscreens"
mkdir -p "$OUT_BG" "$OUT_LS"

convert_dds () {  # src dst width height
    local src="$1" dst="$2" w="$3" h="$4"
    convert "$src" \
        -resize "${w}x${h}^"  \
        -gravity center -extent "${w}x${h}" \
        -define dds:compression=dxt1 \
        -define dds:mipmaps=0 \
        "$dst"
}

echo ">> Exporting main-menu background (1920x1080 DXT1)..."
convert_dds "$GEN/hero_menu_title.png" "$OUT_BG/vld_frontend_bg.dds" 1920 1080

echo ">> Exporting 8 loading screens (1920x1080 + 410x231 small)..."
for n in 1 2 3 4 5 6 7 8; do
    convert_dds "$GEN/load_${n}.png" "$OUT_LS/load_${n}.dds"      1920 1080
    convert_dds "$GEN/load_${n}.png" "$OUT_LS/load_${n}_small.dds" 410 231
    printf "   load_%s done\n" "$n"
done

# Remove the unused 9th placeholder screen (we ship exactly 8).
rm -f "$OUT_LS/load_9.dds" "$OUT_LS/load_9_small.dds"

echo ">> Done. Resulting assets:"
ls -la "$OUT_BG"/vld_frontend_bg.dds "$OUT_LS"/load_*.dds | awk '{print $5, $9}'
