#!/usr/bin/env bash
# Cài thư viện cho skill wallstreet-explainer (chạy lại sau mỗi lần cập nhật plugin).
# Dùng: bash setup.sh [thư_mục_font]
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
command -v ffmpeg >/dev/null || { echo "Thiếu ffmpeg: cài ffmpeg (macOS: brew install ffmpeg) rồi chạy lại."; exit 1; }
command -v node >/dev/null || { echo "Thiếu Node.js."; exit 1; }
echo "== Node + Playwright"; npm install --no-audit --no-fund; npx playwright install chromium
echo "== Python"; python3 -m pip install -r requirements.txt
FONTS="${1:-$HOME/.wallstreet-explainer/fonts}"
mkdir -p "$FONTS"
printf '{\n  "fonts_dir": "%s"\n}\n' "$FONTS" > scripts/local.json
echo "== Xong. Thư mục font: $FONTS"
echo "   Bỏ font vào đó (MiSans, Alimama ShuHeiTi, Bebas Neue, Montserrat...; tên file theo kit/kit.css)."
