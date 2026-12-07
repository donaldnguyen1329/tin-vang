# Làm lại: chạy lại từ đúng bước

Dùng khi người duyệt chọn Sửa, đồng ý quét lại sau một lần dừng, hoặc bảo "chạy tiếp" một lần chạy bị ngắt. Mỗi lần làm lại là **một lần chạy mới**: mã mới, thư mục mới, dòng tab Lần chạy mới (quy tắc 3 CLAUDE.md). Không sửa phiếu, thư mục hay dòng Sheet của lần cũ (trừ cột duyệt, do bước 6 điền).

## 1. Chọn bước chạy lại

| Người duyệt nói (lý do Sửa) | Chạy từ | Ghi chú |
|---|---|---|
| Chữ trên màn hình, phụ đề, bảng giá, màu, hiệu ứng, cắt cảnh | **5b** | Không tốn HeyGen. Nếu lý do cần đổi kịch bản (chữ màn hình lấy từ ô khác, thêm cảnh) thì là việc của phiên sửa repo, không làm trong lần làm lại |
| Giọng đọc sai một từ ("SJC", "ao-xơ"…) | **4** → 5a → 5b | Chỉ đúng khi bảng thay chữ ở `cach-doc-so.md` đã được thêm (phiên sửa repo). Chưa thêm thì báo người duyệt: làm lại bây giờ giọng vẫn đọc sai |
| Giọng, khẩu hình, cử động của người dẫn | **5a** → 5b | Tốn 1 lượt HeyGen |
| Title, insight, câu chữ bản tin | **3** → 4 → 5a → 5b | Bước 3 dùng phương án dự phòng nếu lý do là title/insight. Tốn 1 lượt HeyGen |
| Con số sai | Người duyệt đưa số đúng → ghi `data.json` theo skill 1 (`trang: nguoi_duyet_cung_cap`), đặt `kiem_tra` về `null` → **2** → 3 → … | Không sửa số ở bản tin. Tốn 1 lượt HeyGen |
| Quét lại (sau khi dừng ở bước 1–2) | **1** | |
| Chạy tiếp (lần cũ bị ngắt, hoặc dừng ở 5b vì không tải được clip) | bước đầu tiên chưa xong trong `lan-chay.json` cũ | Dừng ở 5b: chạy từ 5b, dùng link HeyGen trong `nguoi-dan.json` |
| Không rõ sửa gì | hỏi lại đúng một câu | |

Lý do chạm nhiều lớp (vd "đổi title và màu bảng giá"): chạy từ bước sớm nhất.

**Trước khi chạy lại một lần có bước 5a**: hỏi người duyệt một câu "Làm lại sẽ dựng lại người dẫn trên HeyGen (tốn 1 lượt). Chạy nhé?" — làm lại là việc người duyệt đang ngồi trong chat, khác lần chạy theo lịch.

## 2. Chuẩn bị thư mục lần chạy mới

1. Mở lần chạy mới theo mục 3 SKILL.md. `lam_lai_tu = {ma_lan_chay: <mã cũ>, ly_do: <lý do người duyệt>, chay_tu_buoc: <N>}`. Cột D tab Lần chạy: `<mã cũ>: <lý do>`.
2. Chép vào thư mục mới **các phiếu của những bước trước bước N** (code `tong.py chep-phieu`):

| Chạy từ | Chép từ lần cũ |
|---|---|
| 1 | không chép gì |
| 2 | `data.json` (đã đặt `kiem_tra` về `null`, có số người duyệt đưa) |
| 3 | `data.json`, `gia-hom-truoc.json` |
| 4 | như trên + `ban-tin.json` |
| 5a | như trên + `kich-ban.json` |
| 5b | như trên + `nguoi-dan.json`, `nguoi-dan.mp4`, `nguoi-dan.srt` (nếu có) |

   Chép từ thư mục lần cũ trên máy. Thiếu `nguoi-dan.mp4` thì tải lại từ link HeyGen trong `nguoi-dan.json`. Lần cũ bị ngắt thì ghi `ket_thuc`, `ket_qua: bi_ngat` vào `lan-chay.json` cũ.
3. Phiếu chép sang giữ nguyên nội dung, kể cả `ma_lan_chay` cũ bên trong; mỗi bước chạy lại ghi phiếu mới với mã mới. Bước 6 cất lên Drive bộ phiếu của thư mục mới.
4. Đi tiếp từ bước N theo mục 4–6 SKILL.md, như lần chạy thường.

## 3. Loại bản

- Hôm nay chưa có dòng "Đã giao" (lần trước dừng giữa chừng) → `dau_tien`. Video đầu tiên được giao trong ngày mới tính tỷ lệ đạt.
- Hôm nay đã có dòng "Đã giao" → `lam_lai`, không tính tỷ lệ đạt (quy tắc 5).

## 4. Làm lại nhiều lần

Không giới hạn số lần làm lại trong ngày (người duyệt quyết mỗi lần). Mỗi lần một dòng. Tab Giá luôn giữ bộ giá của bản giao sau cùng (bước 6).
