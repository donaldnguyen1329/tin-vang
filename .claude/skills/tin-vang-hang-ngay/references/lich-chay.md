# Lịch chạy và đồ nghề trên máy chạy

Đọc khi cài lịch chạy, khi đổi giờ / ngày chạy, hoặc khi lần chạy báo thiếu đồ nghề. Hướng dẫn cài đầy đủ cho người mới: `SETUP.md` ở gốc repo.

Mỗi bản cài chạy trên **máy tính của người cài**, dùng tài khoản trong `config/tai-khoan.yaml`. Không có lịch trên đám mây (đám mây bị SJC, BTMC chặn).

## 1. Lịch chạy

| | |
|---|---|
| Máy | máy tính của người cài (bản gốc chạy trên macOS chip Apple), Claude Code trong app Claude |
| Giờ | `lich_chay.gio_chay` (mặc định 08:00), giờ Việt Nam; đặt riêng trong `tai-khoan.yaml` |
| Ngày | `lich_chay.ngay_chay` (mặc định Thứ 2 – Thứ 6); đặt riêng trong `tai-khoan.yaml` |
| Câu lệnh | "Chạy skill tin-vang-hang-ngay" |
| Bắt buộc chạy trên máy này | có (lịch cần trình duyệt trong app, file trên máy, FFmpeg, Chromium) |
| Duyệt tự động | **phải bật** (không thì lần chạy đứng chờ bấm Allow) |

Giờ chạy nên trước `gio_giao_muc_tieu` (09:00) ít nhất 45 phút, và không sớm hơn lúc SJC cập nhật giá trong ngày (thường 8h–8h35); chạy sớm quá thì bước 2 chờ thử lại.

Không nên chạy Thứ 7, Chủ nhật: thị trường thế giới nghỉ từ ~4h sáng Thứ 7 đến ~6h sáng Thứ 2 (giờ VN), Kitco không có giá mới, bước 2 sẽ dừng. Muốn chạy cuối tuần thì phải sửa bước 2 cho phép dùng giá đóng cửa Thứ 6 (phiên sửa repo).

Ngày lễ: lịch vẫn chạy; trang không cập nhật thì bước 2 dừng và báo như ngày thường.

## 2. Máy phải bật lúc tới giờ

Lịch chỉ chạy khi máy đang bật (không ngủ, không gập) và app Claude đang mở. Mỗi người tự chọn cách:

| Cách | Làm gì |
|---|---|
| Tự bật máy trước giờ chạy (bản gốc chọn cách này, 07-12) | Mở máy, mở app Claude trước giờ chạy; để máy bật tới khi nhận tin nhắn |
| Để máy tự thức (tùy chọn, macOS) | Cắm sạc, không gập máy; System Settings → Battery → Options → bật "Prevent automatic sleeping on power adapter when the display is off"; hẹn giờ thức: Terminal `sudo pmset repeat wakeorpoweron MTWRF 07:55:00` (người cài **tự gõ mật khẩu máy**, Claude không gõ); kiểm bằng `pmset -g sched` |

Không thoát app Claude (đóng cửa sổ thì được).

**Máy không bật lúc tới giờ**: hôm đó không có tin nhắn nào. Người duyệt mở máy, gõ "chạy bản tin vàng hôm nay". Nếu lịch tự chạy bù khi máy bật thì cũng được: skill tổng chạy bình thường, quá giờ giao mục tiêu ghi "Giao trễ"; không bao giờ có 2 bản vì skill tổng xem tab Lần chạy và lần chạy dở trước (mục 2 SKILL.md).

## 3. Đồ nghề máy cần có (mục 1 SKILL.md, `tong.py kiem-may`)

| Thứ | Bước cần | Cài trên Mac | Thiếu thì |
|---|---|---|---|
| Homebrew | (để cài các thứ dưới) | theo brew.sh; cần mật khẩu máy, người duyệt gõ | |
| Python 3 + PyYAML + jsonschema | 2, 3, 4, 5a, 5b, 6 | `brew install python`; `python3 -m pip install pyyaml jsonschema` (nếu báo "externally managed" thì dùng môi trường ảo `.venv` trong repo) | dừng bước 0 |
| Trình duyệt trong app Claude | 1 | có sẵn trong app; máy phải ở Việt Nam (IP Việt Nam) để đọc SJC, BTMC | bước 1 ghi `khong_doc_duoc`, bước 2 quyết |
| Node + Playwright + Chromium | 5b (bộ dựng wallstreet) | `brew install node`; Playwright theo `5b-hau-ki/references/bo-dung/wallstreet.md`; `npx playwright install chromium` | dừng bước 0 |
| FFmpeg | 5b, 6 (nén) | `brew install ffmpeg` | dừng bước 0 |
| Font của bộ dựng đang dùng | 5b | nằm trong repo (`bo-dung/<ma>/fonts/`), không cài vào máy | dừng bước 0 |
| Skill edit của bộ dựng (vd `wallstreet-explainer`) | 5b | chép vào `.claude/skills/` của repo | dừng bước 0 |
| Connector Google Sheets | 2, 6, skill tổng | app Claude → Connectors | không đọc được thì nhắn người duyệt, không chạy |
| Connector Google Drive, Docs | 6 | app Claude → Connectors | dừng bước 0 |
| Connector HeyGen (hoặc API key nếu connector không chạy trong lịch) | 5a | app Claude → Connectors | dừng bước 0 |
| `config/tai-khoan.yaml` có và không còn `CHƯA CÓ` ở ID Sheet, Drive, look avatar, giọng | 2, 5a, 6 | chép `tai-khoan.mau.yaml` rồi điền (SETUP.md) | dừng bước 0 |

Dừng ở bước 0 là để **không tốn lượt HeyGen** cho một lần chạy chắc chắn không ra video.

## 4. Cài lịch

1. Trong app Claude, tab Code, mở thư mục repo trên máy.
2. Tạo lịch (Scheduled task): tên ví dụ "Bản tin vàng 8h", giờ và ngày theo `tai-khoan.yaml > lich_chay`, bắt buộc chạy trên máy này, thư mục repo, câu lệnh ở mục 1, bật duyệt tự động. Cách bấm từng bước: `SETUP.md`, bước 8.
3. Làm mục 2 (máy bật lúc tới giờ).
4. App có thể lùi giờ chạy vài phút (tới ~15 phút) để chia tải; vẫn phải kịp trước giờ giao mục tiêu.

Theo dõi tuần đầu: lúc tới giờ BTMC và Vietcombank đã cập nhật chưa; lịch có chạy bù khi máy bật muộn không; mất bao lâu từ lúc chạy tới lúc giao (bản thử 07-12: ~13 phút, chưa tính thời gian HeyGen dựng clip).

## 5. Dung lượng máy

Bản gốc video mỗi lần chạy nằm trong `lan-chay/<ngay>/<ma>/` (~60 MB, cộng clip người dẫn, thư mục dựng tạm), khoảng 2–3 GB / tháng. Chưa có luật dọn; khi máy còn dưới 20 GB trống thì hỏi người duyệt dọn tháng cũ.
