# Cột tab "Lần chạy" – Google Sheet "Tin Vàng – Nhật ký"

Chốt theo bản thử 07-12. Bước 6 ghi. Mỗi lần chạy (kể cả lần dừng giữa chừng, bản làm lại) = **một dòng mới**, không bao giờ ghi đè dòng khác (quy tắc 3 CLAUDE.md). Bước 6 chỉ quay lại dòng của chính mình để điền 3 cột duyệt (U, V, W) và cột X.

Skill tổng đọc tab này đầu mỗi lần chạy: hôm nay đã có dòng "Đã giao" thì không chạy (quy tắc 3); dòng hôm qua cột Duyệt trống thì nhắc người duyệt.

| # | Cột | Lấy từ | Ví dụ |
|---|---|---|---|
| A | Ngày | `ngay` | 2026-12-04 |
| B | Mã lần chạy | `ma_lan_chay` | 2026-12-04-01 |
| C | Loại bản | skill tổng | Đầu tiên (hôm nay chưa có dòng "Đã giao", kể cả quét lại sau một lần dừng) / Làm lại (hôm nay đã có dòng "Đã giao") |
| D | Làm lại từ | skill tổng: mã lần chạy trước + lý do Sửa/Bỏ | 2026-12-04-01: sửa màu bảng giá |
| E | Bắt đầu | skill tổng, `YYYY-MM-DD HH:MM` | 2026-12-04 08:00 |
| F | Giao lúc | lúc gửi tin nhắn | 2026-12-04 08:47 |
| G | Đúng giờ? | F so `lich_chay.gio_giao_muc_tieu` | Đúng giờ / Giao trễ |
| H | Nơi chạy | `data.thu_thap.noi_chay` | Máy chạy |
| I | Kết quả lần chạy | | Đã giao / Dừng ở bước N / Giao lỗi |
| J | Bước 1 · Thu thập | code dựng từ `data.json`: giá đọc được / tổng · nơi chạy · tin 24h | Đọc được 6/6 giá · máy chạy · không có tin chính sách 24h |
| K | Bước 2 · Kiểm tra | `data.kiem_tra.dong_trang_thai` | Đạt · 6/6 giá |
| L | Bước 3 · Bản tin | `ban-tin.dong_trang_thai` | |
| M | Bước 4 · Kịch bản | `kich-ban.dong_trang_thai` | |
| N | Bước 5a · Người dẫn | `nguoi-dan.dong_trang_thai` | |
| O | Bước 5b · Hậu kỳ | `video.dong_trang_thai` | |
| P | Cần xem kỹ trước khi đăng | gộp `canh_bao` (nếu `kiem_tra_ky_truoc_khi_dang`) + `can_duyet` các bước, đánh số, bỏ câu trùng | 4 điểm: (1) … (2) … |
| Q | Thư mục Drive | link thư mục của lần chạy | |
| R | Google Doc | link Doc | |
| S | Clip người dẫn (HeyGen) | `nguoi-dan.heygen.link` | |
| T | Title | `ban-tin.title` | |
| U | Duyệt | ô chọn OK / Sửa / Bỏ; người duyệt trả lời trong chat hoặc chọn thẳng trên Sheet | OK |
| V | Lý do Sửa/Bỏ | bắt buộc khi Sửa/Bỏ | |
| W | Duyệt lúc | | 2026-12-04 09:10 |
| X | Tính vào tỷ lệ đạt? | Có chỉ khi C = Đầu tiên, I = Đã giao và đã duyệt; Không nếu làm lại / bản thử | Có |

Dòng tiêu đề tô vàng nhạt, cố định; ô xuống dòng; cột P rộng.
Lần chạy dừng: I = "Dừng ở bước N", cột của bước dừng ghi lý do, các bước sau và R, S, T, U–X để trống.
