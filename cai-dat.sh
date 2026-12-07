#!/usr/bin/env bash
# Cài đồ nghề cho repo Tin Vàng trên macOS. Chạy ở thư mục gốc repo:  bash cai-dat.sh
# Chạy lại nhiều lần không sao. Không cài gì cần mật khẩu: thiếu Homebrew / FFmpeg / Node
# thì script dừng và in lệnh để bạn tự chạy (SETUP.md, bước 2).
set -e
cd "$(dirname "$0")"

thieu=0
for lenh in python3 ffmpeg ffprobe node npm; do
  if ! command -v "$lenh" >/dev/null 2>&1; then echo "THIẾU: $lenh"; thieu=1; fi
done
if [ "$thieu" = 1 ]; then
  echo
  echo "Cài bằng Homebrew rồi chạy lại script này:"
  echo "  brew install python ffmpeg node"
  echo "(Chưa có Homebrew: xem https://brew.sh – lệnh cài cần mật khẩu máy, bạn tự gõ.)"
  exit 1
fi

echo "== 1. Môi trường Python riêng (.venv) + thư viện"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt
.venv/bin/python --version

echo "== 2. Node + Playwright + Chromium cho bộ dựng hậu kỳ (wallstreet)"
( cd .claude/skills/wallstreet-explainer && npm install --no-audit --no-fund --silent && npx playwright install chromium )

echo "== 3. File tài khoản riêng"
if [ -f config/tai-khoan.yaml ]; then
  echo "Đã có config/tai-khoan.yaml (giữ nguyên)."
else
  cp config/tai-khoan.mau.yaml config/tai-khoan.yaml
  echo "Đã tạo config/tai-khoan.yaml từ mẫu. Điền theo SETUP.md, bước 5–6."
fi

echo "== 4. Kiểm máy"
.venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py kiem-may || true
echo
echo "Xong phần cài. Dòng THIẾU còn lại (nếu có) là ID tài khoản chưa điền: làm tiếp SETUP.md."
