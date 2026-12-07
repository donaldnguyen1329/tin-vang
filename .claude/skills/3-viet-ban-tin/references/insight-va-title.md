# Insight và title

Mỗi bản tin có **1 insight chính** bằng con số (theo kênh NAK Tài Chính, ref nội dung đã chốt của A1.1). Bước 3 viết tối đa 3 phương án theo thứ tự ưu tiên bên dưới, lấy phương án đầu làm insight chính, giữ 2 phương án sau làm dự phòng.

Insight xuất hiện ở 2 chỗ: **title** (cũng là câu hook đọc ở giây 0–3) và **nhịp 4** (giây 25–38: một câu hỏi + câu trả lời bằng con số).

**Muốn thêm kiểu title, hook hay insight mới:** thêm một dòng vào bảng, ghi rõ điều kiện, con số lấy ở ô nào, title mẫu, câu hỏi nhịp 4. Con số chưa có trong `kiem_tra` thì phải sửa `validate.py` trước (quy tắc 1 CLAUDE.md).

## Luật chung

- Chỉ insight bằng **con số** đã có trong `kiem_tra`. Không insight nguyên nhân (vĩ mô, Fed, USD, địa chính trị). Câu hỏi nhịp 4 hỏi "bao nhiêu", "đã đi thế nào", không hỏi "vì sao" (chốt 04-12).
- Không lấy con số của loại giá có `canh_bao_bien_dong = true`.
- Không insight lãi lỗ của người mua ("bắt đáy", "đu đỉnh", "cắt lỗ", "bốc hơi", "lỗ nặng"), không dự báo, không giật tít.
- "Từ đáy", "đỉnh" chỉ dùng khi có mốc cụ thể trong phiếu (đáy/đỉnh của tuần, tháng nào). Hiện `kiem_tra` chưa có mốc này nên **chưa dùng**.
- Title: `Giá vàng hôm nay sáng <dd/mm>: <insight>`. Con số trong title chép nguyên từ `hien_thi`, được bỏ phần trăm trong ngoặc.
- Giá thế giới dùng **giá Ask** (`ban_ra`), khớp với giá quy đổi và chênh lệch bán ra (chốt 04-12, phiên skill 4).

## Danh sách insight theo thứ tự ưu tiên

| # | Mã | Điều kiện | Con số lấy ở | Title mẫu | Câu hỏi + trả lời nhịp 4 |
|---|---|---|---|---|---|
| 1 | `chuoi_ngay` | Vàng miếng bán ra tăng (hoặc giảm) liên tiếp: `moc_so_sanh.chuoi_ngay.ban_ra.so_ngay` từ 3 trở lên | `gia[sjc_mieng].moc_so_sanh.chuoi_ngay.ban_ra` (`hien_thi`, `tu_ngay`, `hien_thi_thay_doi`) | `…: vàng miếng SJC giảm 5 ngày liên tiếp` | `Sau 5 ngày giảm liên tiếp, vàng miếng đã xuống bao nhiêu? Tính từ ngày <dd/mm của tu_ngay>, giá bán ra đã <hien_thi_thay_doi>.` |
| 2 | `so_dau_tuan` | Có `moc_so_sanh.dau_tuan`, ngày mốc **khác** ngày `so_hom_truoc` (không thì trùng insight số 4), thay đổi bán ra không phải "đứng giá" | `gia[sjc_mieng].moc_so_sanh.dau_tuan.hien_thi.thay_doi_ban_ra` | `…: vàng miếng SJC giảm 5 triệu đồng/lượng từ đầu tuần` | `Từ đầu tuần đến nay vàng miếng đi thế nào? Giá bán ra <dau_tuan.hien_thi.thay_doi_ban_ra>; còn so với đầu tháng là <dau_thang.hien_thi.thay_doi_ban_ra>.` |
| 3 | `so_dau_thang` | Có `moc_so_sanh.dau_thang`, ngày mốc khác ngày `so_hom_truoc` và khác mốc đầu tuần, không phải "đứng giá" | `gia[sjc_mieng].moc_so_sanh.dau_thang.hien_thi.thay_doi_ban_ra` | `…: vàng miếng SJC giảm 4,5 triệu đồng/lượng so với đầu tháng` | `So với đầu tháng, vàng miếng đang ở đâu? Giá bán ra <dau_thang.hien_thi.thay_doi_ban_ra>.` |
| 4 | `thay_doi_hom_truoc` | Vàng miếng có `so_hom_truoc` và bán ra không phải "đứng giá" | `gia[sjc_mieng].hien_thi.thay_doi_ban_ra`, `thay_doi_mua_vao` | `…: vàng miếng SJC giảm 2 triệu đồng/lượng` | `Sáng nay vàng miếng đổi bao nhiêu so với hôm qua? Mua vào <thay_doi_mua_vao>, bán ra <thay_doi_ban_ra>.` |
| 5 | `chenh_lech` | `chenh_lech_trong_nuoc_the_gioi.tinh_duoc = true` | `theo_loai[sjc_mieng].hien_thi_ban_ra` | `…: vàng miếng SJC cao hơn thế giới 20,72 triệu đồng/lượng` | `Mua một lượng vàng miếng SJC, bạn đang trả cao hơn giá thế giới bao nhiêu? Vàng miếng SJC bán ra <ban_ra>, so với giá thế giới quy đổi là <hien_thi_ban_ra>.` (giá quy đổi đã đọc ở nhịp 3, không đọc lại) |
| 6 | `the_gioi_thay_doi` | Thế giới có `so_hom_truoc` và Ask không phải "đứng giá" | `gia[the_gioi].hien_thi.thay_doi_ban_ra` | `…: giá thế giới giảm 30,90 USD/ounce` | `Qua đêm, giá thế giới đi thế nào? <thay_doi_ban_ra> so với hôm qua, hiện ở <ban_ra>.` |
| 7 | `gia_ban_ra` (dự phòng cuối) | Luôn dùng được | `gia[sjc_mieng].hien_thi.ban_ra` | `…: vàng miếng SJC bán ra 137,5 triệu đồng/lượng` | `Vàng miếng SJC sáng nay mua vào – bán ra bao nhiêu? Mua vào <mua_vao>, bán ra <ban_ra>.` |

Thứ tự ưu tiên: insight kể diễn biến qua nhiều ngày (1–3) trước, rồi thay đổi so với hôm qua, rồi chênh lệch (luôn có, nên đứng sau để không ngày nào cũng giống nhau).

Số trong cột mẫu chỉ để minh họa cách viết; lúc chạy luôn chép số của phiếu ngày đó. Ô `moc_so_sanh` (dòng 1–3) có từ `validate.py` 1.1: "đầu tuần" là giá cũ nhất trong tuần này (từ thứ 2) trước hôm nay, "đầu tháng" là giá cũ nhất trong tháng này trước hôm nay, chỉ so cùng nguồn. Khi tab Giá chưa đủ ngày, ô này trống và các dòng đó tự không đủ điều kiện.

## Ý tưởng để thêm sau (chưa dùng)

- Vàng nhẫn tăng/giảm khác vàng miếng.
- Khoảng cách mua vào – bán ra của vàng miếng mở rộng hoặc thu hẹp.
- Chênh lệch trong nước – thế giới so với hôm qua.
- Đỉnh/đáy của tuần, tháng (cần `validate.py` tính mốc).
