# Văn mẫu bản tin

Giọng theo kênh NAK Tài Chính (ref nội dung đã chốt của A1.1): bản tin ngắn theo phiên, giọng đọc đều, câu ngắn; đi theo thứ tự giá hiện tại → vàng miếng → vàng nhẫn theo chỉ ("quanh … triệu đồng một chỉ"). HuyK thêm: dòng nguồn có giờ chốt, bảng giá tự dựng, một câu góc nhìn người làm nghề. Không cảm thán, không giật tít.

> Claude viết bản này theo quy định A1 và bộ ref A1.1 (lời thoại thật của NAK chưa được nghe, chỉ có title và cấu trúc). Người duyệt sửa giọng trực tiếp ở đây; bước 3 bắt chước bản này.

## Bản mẫu 1 — đầy đủ 6 nhịp

Số lấy từ `examples/ngay-mau/data.json` (đọc 12h00 ngày 04-12-2026, chưa có giá hôm trước nên không nói tăng/giảm). Insight chính: `chenh_lech` (loại duy nhất đủ điều kiện ngoài dự phòng cuối).

**Title:** Giá vàng hôm nay sáng 04/12: vàng miếng SJC cao hơn thế giới 20,72 triệu đồng/lượng

| Nhịp | Giây | Lời |
|---|---|---|
| `hook` | 0–3 | Giá vàng hôm nay sáng 04/12: vàng miếng SJC cao hơn thế giới 20,72 triệu đồng/lượng. |
| `gia_hien_tai` | 3–15 | Hiện tại, vàng miếng SJC mua vào 133,5 triệu đồng/lượng, bán ra 137,5 triệu đồng/lượng. Vàng nhẫn SJC 9999 mua vào 13,33 triệu đồng/chỉ, bán ra 13,73 triệu đồng/chỉ. |
| `the_gioi_chenh_lech` | 15–25 | Trên thị trường thế giới, giá vàng giao ngay đang ở mức 3.676,00 USD/ounce, quy đổi khoảng 116,78 triệu đồng/lượng, chưa gồm thuế phí. |
| `insight` | 25–38 | Mua một lượng vàng miếng SJC, bạn đang trả cao hơn giá thế giới bao nhiêu? Vàng miếng SJC bán ra 137,5 triệu đồng/lượng, so với giá thế giới quy đổi là cao hơn 20,72 triệu đồng/lượng. |
| `goc_nhin_huyk` | 38–46 | Ở góc nhìn người thợ kim hoàn, vàng nhẫn và vàng miếng cùng là vàng ròng, nhưng khác nhau ở thương hiệu và hình thức, nên bảng giá luôn tách riêng từng loại. |
| `ket` | 46–50 | Giá có thể còn đổi trong ngày. Theo dõi HuyK để có bản tin sáng mai. |

Nhịp 3 nói giá thế giới và giá quy đổi, không nói chênh lệch vì insight chính đã là chênh lệch; nhịp 4 nói chênh lệch, không đọc lại giá quy đổi (không lặp số).

**Bảng giá (cho bước 4 dựng, các hãng ngang nhau):**

| Loại | Nguồn · giờ | Mua vào | Bán ra |
|---|---|---|---|
| Vàng miếng SJC | SJC · 08:33 | 133,5 triệu đồng/lượng | 137,5 triệu đồng/lượng |
| Vàng nhẫn SJC 9999 | SJC · 08:33 | 133,3 triệu đồng/lượng | 137,3 triệu đồng/lượng |
| Vàng nhẫn DOJI 9999 | DOJI · 11:59 | 131 triệu đồng/lượng | 136 triệu đồng/lượng |
| Vàng nhẫn Bảo Tín Minh Châu 9999 | Bảo Tín Minh Châu · 10:51 | 130,9 triệu đồng/lượng | 135,9 triệu đồng/lượng |
| Giá vàng thế giới (giao ngay) | Kitco · 11:57 | 3.674,00 USD/ounce | 3.676,00 USD/ounce |

**Dòng nguồn (màn hình, caption):** Nguồn: bảng giá công bố của SJC lúc 08:33, DOJI lúc 11:59, Bảo Tín Minh Châu lúc 10:51; giá thế giới Kitco (giá Ask) lúc 11:57. Quy đổi theo tỷ giá bán ra Vietcombank 26.350 đồng/USD, chưa gồm thuế, phí.

**Phương án dự phòng:** `gia_ban_ra` — "Giá vàng hôm nay sáng 04/12: vàng miếng SJC bán ra 137,5 triệu đồng/lượng".

## Câu mẫu theo tình huống

Chữ trong `<…>` là chỗ chép nguyên `hien_thi` của phiếu.

| Tình huống | Câu mẫu |
|---|---|
| Có so hôm qua, giá đổi | Hiện tại, vàng miếng SJC mua vào `<mua_vao>`, bán ra `<ban_ra>`, `<thay_doi_ban_ra>` so với hôm qua. |
| Ngày so không phải hôm qua | … `<thay_doi_ban_ra>` so với ngày `<dd/mm của so_hom_truoc.ngay>`. |
| Đứng giá | Vàng miếng SJC giữ nguyên so với hôm qua, mua vào `<mua_vao>`, bán ra `<ban_ra>`. |
| Chưa có giá hôm trước | Chỉ đọc giá, không nói tăng/giảm (như bản mẫu 1). |
| Nhẫn theo chỉ, có so hôm qua | Vàng nhẫn SJC 9999 mua vào `<hien_thi_theo_chi.mua_vao>`, bán ra `<hien_thi_theo_chi.ban_ra>`, `<hien_thi_theo_chi.thay_doi_ban_ra>`. |
| Nguồn thay thế | Vàng miếng SJC, theo bảng giá DOJI, mua vào `<mua_vao>`, bán ra `<ban_ra>`. |
| Nhẫn SJC thiếu, dùng DOJI | Vàng nhẫn tròn 9999 của DOJI mua vào `<hien_thi_theo_chi.mua_vao>`, bán ra `<hien_thi_theo_chi.ban_ra>`. |
| Thế giới, có quy đổi | Trên thị trường thế giới, giá vàng giao ngay ở mức `<the_gioi.ban_ra>`, quy đổi khoảng `<hien_thi_the_gioi_quy_doi.ban_ra>`, chưa gồm thuế phí. |
| Thế giới có so hôm qua, có quy đổi | Trên thị trường thế giới, giá vàng giao ngay ở mức `<the_gioi.ban_ra>`, `<the_gioi.thay_doi_ban_ra>` so với hôm qua, quy đổi khoảng `<hien_thi_the_gioi_quy_doi.ban_ra>`, chưa gồm thuế phí. |
| Thế giới, không có tỷ giá | Trên thị trường thế giới, giá vàng giao ngay ở mức `<the_gioi.ban_ra>`. |
| Chênh lệch ở nhịp 3 (khi insight chính không phải chênh lệch) | Vàng miếng SJC bán ra đang `<theo_loai[sjc_mieng].hien_thi_ban_ra>` so với giá thế giới quy đổi. |
| Tin chính sách (cuối nhịp 4) | Về chính sách, theo `<ten_bao>`, `<tóm tắt 1 câu từ tom_tat>`. |
| Kết mời bình luận | Giá có thể còn đổi trong ngày. Bạn nghĩ sao về giá vàng sáng nay? Để lại bình luận và theo dõi HuyK để có bản tin sáng mai. |

## Câu góc nhìn HuyK mẫu

Một câu, không số, không khuyên mua (luật ở `references/quy-tac-viet.md`):
- Ở góc nhìn người thợ kim hoàn, vàng nhẫn và vàng miếng cùng là vàng ròng, nhưng khác nhau ở thương hiệu và hình thức, nên bảng giá luôn tách riêng từng loại.
- Theo kinh nghiệm làm nghề của HuyK, khi đọc bảng giá nên nhìn cả hai chiều mua vào và bán ra, vì khoảng cách giữa hai con số đó là phần người mua chịu ngay khi giao dịch.
- Theo kinh nghiệm làm nghề của HuyK, vàng giữ tại nhà nên cất kèm hóa đơn và bao bì gốc để thuận tiện khi giao dịch lại.
