#!/usr/bin/env bash
# skills/video-edit/scripts/edit_reels.sh
# Universal AI Viral Kurgu Motoru Çalıştırma Scripti (Herhangi bir marka, ürün veya içerik üretici için)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VIDEO_EDIT_DIR="$(cd "$SCRIPT_DIR/../../../video-edit" && pwd)"

TARGET="${1:-../projects/demo}"
BRAND="${2:-}"
COLOR="${3:-#34D399}"
TITLE="${4:-}"
EXTRA_FLAGS="${5:-}"

PYTHON_BIN="$VIDEO_EDIT_DIR/.venv/bin/python"
if [ ! -f "$PYTHON_BIN" ]; then
  PYTHON_BIN="python3"
fi

cd "$VIDEO_EDIT_DIR"

if [ -f "$TARGET" ]; then
  echo "🎬 Tekil video kurgusu başlatılıyor: $TARGET"
  "$PYTHON_BIN" -m core.viral_engine \
    --input "$TARGET" \
    ${BRAND:+--brand "$BRAND"} \
    --color "$COLOR" \
    ${TITLE:+--title "$TITLE"} \
    $EXTRA_FLAGS
else
  echo "📁 Proje klasörü kurgusu başlatılıyor: $TARGET"
  "$PYTHON_BIN" -m core.viral_engine \
    --folder "$TARGET" \
    ${BRAND:+--brand "$BRAND"} \
    --color "$COLOR" \
    ${TITLE:+--title "$TITLE"} \
    $EXTRA_FLAGS
fi
