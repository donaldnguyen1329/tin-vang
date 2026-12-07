# Cột tab "Giá" – Google Sheet "Tin Vàng – Nhật ký"

Chốt 04-12-2026, phiên skill 1. Bước ghi lên Sheet là **skill 6**; skill 2 đọc tab này để lấy giá hôm qua.

## Quy tắc

- **Mỗi dòng = 1 ngày × 1 loại giá** (người duyệt chọn). Thêm loại giá chỉ cần thêm dòng, không thêm cột.
- **Chỉ ghi số đã qua kiểm tra** (bước 2 đạt). Lần chạy lỗi không ghi vào đây; số của lần lỗi vẫn nằm trong data.json trên Drive.
- Số trong tab là số **sau quy đổi của validate.py**, không phải chuỗi nguyên văn trên trang. Giá trong nước: đồng/lượng. Thế giới: USD/oz. Tỷ giá: đồng/USD.
- Loại giá thiếu trong ngày (không bắt buộc): vẫn ghi 1 dòng, để trống Mua vào/Bán ra, ghi lý do ở Ghi chú. Có vậy hôm sau skill 2 mới biết hôm qua thiếu chứ không phải quên ghi.
- Có bản làm lại trong ngày: chỉ giữ dòng của bản được giao cuối cùng? → **chưa chốt**, để phiên skill 6.

## Cột

| # | Tên cột | Lấy từ data.json | Ví dụ (04-12) |
|---|---|---|---|
| A | Ngày | `ngay` | 2026-12-04 |
| B | Mã lần chạy | `ma_lan_chay` | 2026-12-04-01 |
| C | Mã loại giá | `gia[].ma` | sjc_mieng |
| D | Loại giá | `gia[].ten_hien_thi` | Vàng miếng SJC |
| E | Mua vào | số chính, mua vào, sau quy đổi | 133500000 |
| F | Bán ra | số chính, bán ra, sau quy đổi | 137500000 |
| G | Đơn vị | theo loại giá | đồng/lượng |
| H | Giờ cập nhật trên trang | số chính, đổi về giờ Việt Nam | 2026-12-04 08:33 |
| I | Nguồn | `so_chinh.ten_nguon` | SJC |
| J | Nguồn thay thế | `so_chinh.la_nguon_thay_the` | Không |
| K | Link | `so_chinh.url` | https://sjc.com.vn/gia-vang-online |
| L | Đối chiếu: mua vào | đối chiếu, sau quy đổi | 133500000 |
| M | Đối chiếu: bán ra | đối chiếu, sau quy đổi | 137500000 |
| N | Nguồn đối chiếu | `doi_chieu.ten_nguon` | DOJI |
| O | Ghi chú | ghi chú thiếu/lệch/cờ của bước 2 | |

Với giá thế giới: E = Bid, F = Ask (Kitco). Với tỷ giá: E để trống, F = Vietcombank bán ra.
