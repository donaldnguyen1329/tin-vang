# Tin 24h

Bước 1 gom tin; bước 3 quyết dùng tin nào và nói thế nào.

## Phạm vi (chốt 04-12-2026)

**Chỉ tin chính sách vàng trong nước**, ví dụ:
- Ngân hàng Nhà nước: quản lý thị trường vàng, cấp phép, sản xuất/nhập khẩu vàng miếng, đấu thầu, can thiệp bình ổn.
- Chính phủ, Bộ, Quốc hội: nghị định, thông tư, dự thảo, chỉ đạo liên quan vàng; thuế giao dịch vàng; sàn giao dịch vàng.
- Thanh tra, kiểm tra doanh nghiệp kinh doanh vàng; quy định hóa đơn, truy xuất nguồn gốc.

**Không lấy**: vĩ mô thế giới (Fed, USD…), địa chính trị, dòng tiền quốc tế, bài dự báo giá, bài tường thuật giá vàng hằng ngày, bài quảng cáo/khuyến mãi của doanh nghiệp vàng.

## Nguồn

Không giới hạn danh sách báo (chốt 04-12), nhưng phải là:
- báo điện tử chính thống của Việt Nam có giấy phép, hoặc
- trang của cơ quan nhà nước (Ngân hàng Nhà nước, Cổng thông tin Chính phủ, Bộ Tài chính…).

Không lấy: mạng xã hội, diễn đàn, blog, trang tổng hợp không ghi tác giả/nguồn.

## Cách tìm

1. Tìm web với vài cụm từ, vd "Ngân hàng Nhà nước vàng", "quản lý thị trường vàng", "nghị định vàng", "thuế giao dịch vàng".
2. Mở từng bài để lấy tiêu đề, giờ đăng và link gốc **trên chính trang bài**, không lấy từ đoạn trích của kết quả tìm kiếm.
3. Chỉ giữ bài có giờ đăng trong 24 giờ trước `thu_thap.bat_dau` (giờ Việt Nam). Bài không ghi giờ đăng thì bỏ.
4. Nhiều báo đưa cùng một sự kiện: giữ 1 bài, ưu tiên trang cơ quan nhà nước, rồi bài đăng sớm nhất.
5. Tối đa **5 tin**. Nhiều hơn thì giữ tin có tác động trực tiếp nhất tới người mua vàng.

Tin không cần đọc bằng trình duyệt; công cụ tìm và đọc web thường là đủ. Nhưng giờ đăng phải lấy trên trang bài, vì bản lưu đệm có thể cũ.

## Mỗi tin ghi

| Ô | Ghi gì |
|---|---|
| `tieu_de` | Tiêu đề bài, nguyên văn |
| `ten_bao` | Tên báo / cơ quan |
| `link` | Link bài gốc |
| `gio_dang_nguyen_van` | Giờ đăng đúng như trang ghi |
| `gio_dang` | Giờ đăng đổi về dạng `YYYY-MM-DDTHH:MM+07:00` |
| `tom_tat` | 1–2 câu **tự viết** nói bài nói gì. Không chép nguyên câu của báo. Không ghi giá vàng hay tỷ giá vào đây (số giá chỉ lấy từ phần `gia`). |

## Trạng thái

- `co_tin`: có ít nhất 1 tin.
- `khong_co_tin`: đã tìm, không có tin nào đạt.
- `khong_tim_duoc`: công cụ tìm web lỗi. Ghi lý do vào `ghi_chu`.

Ba trạng thái đều không làm dừng lần chạy.
