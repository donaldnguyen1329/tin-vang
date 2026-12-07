# Văn mẫu kịch bản chia cảnh

Kịch bản mẫu theo định dạng `doc-9x16`, dựng từ bản tin `test/ban-tin-1408.json` (số thật 14h08 ngày 04-12-2026; giá các ngày trước là **số giả lập**). Chọn bản này vì có đủ tăng/giảm, theo chỉ, chuỗi ngày, giá thế giới quy đổi. Phiếu đầy đủ: `test/kich-ban-1408.json`; phiếu ngày mẫu: `examples/ngay-mau/kich-ban.json`.

Phần Claude làm: kiểu cảnh, tư liệu, chữ trên màn hình (theo bảng của định dạng). Phần code làm (`kiem_kich_ban.py --dien`): lời đọc, âm tiết, giây, mũi tên bảng giá. Giây tính theo tốc độ tạm 4,5 âm tiết/giây.

**Title / caption:** Giá vàng hôm nay sáng 04/12: vàng miếng SJC giảm 5 ngày liên tiếp

---

### Cảnh 1 · `hook` · `mo_bai_so_lon` · ~3,8 giây

- **Tư liệu:** `nen_toi`, `anh_thoi_vang`, `nguoi_dan_huyk` (nửa dưới khung)
- **Trên:** Giá vàng hôm nay sáng 04/12
- **Giữa:** VÀNG MIẾNG SJC GIẢM 5 NGÀY LIÊN TIẾP
- **Dưới:** SJC · 13:10
- **Lời hiển thị (phụ đề):** Giá vàng hôm nay sáng 04/12: vàng miếng SJC giảm 5 ngày liên tiếp.
- **Lời đọc (giọng máy):** Giá vàng hôm nay sáng bốn tháng mười hai: vàng miếng SJC giảm năm ngày liên tiếp.

---

### Cảnh 2 · `gia_hien_tai` · `bang_gia` · ~21,1 giây

- **Tư liệu:** `nen_toi`, `nguoi_dan_huyk` (nhỏ ở góc)
- **Trên:** BẢNG GIÁ VÀNG
- **Giữa:** Giá có thể còn đổi trong ngày.
- **Dưới:** Nguồn: bảng giá công bố của SJC lúc 13:10, DOJI lúc 14:09, Bảo Tín Minh Châu lúc 13:12; giá thế giới Kitco (giá Ask) lúc 14:09. Quy đổi theo tỷ giá bán ra Vietcombank 26.350 đồng/USD, chưa gồm thuế, phí.
- **Bảng giá (giữa):**

| Loại | Mua vào | Bán ra | Thay đổi bán ra |
|---|---|---|---|
| Vàng miếng SJC<br>*SJC · 13:10* | 131,5 triệu đồng/lượng | 135,5 triệu đồng/lượng | ↓ giảm 2 triệu đồng/lượng (1,45%) |
| Vàng nhẫn SJC 9999<br>*SJC · 13:10* | 131,3 triệu đồng/lượng | 135,3 triệu đồng/lượng | ↓ giảm 2 triệu đồng/lượng (1,46%) |
| Vàng nhẫn DOJI 9999<br>*DOJI · 14:09* | 130,5 triệu đồng/lượng | 135,5 triệu đồng/lượng |  |
| Vàng nhẫn Bảo Tín Minh Châu 9999<br>*Bảo Tín Minh Châu · 13:12* | 130,7 triệu đồng/lượng | 135,7 triệu đồng/lượng |  |

- **Lời hiển thị (phụ đề):** Hiện tại, vàng miếng SJC mua vào 131,5 triệu đồng/lượng, bán ra 135,5 triệu đồng/lượng, giảm 2 triệu đồng/lượng (1,45%) so với hôm qua. Vàng nhẫn SJC 9999 mua vào 13,13 triệu đồng/chỉ, bán ra 13,53 triệu đồng/chỉ, giảm 200 nghìn đồng/chỉ (1,46%).
- **Lời đọc (giọng máy):** Hiện tại, vàng miếng SJC mua vào một trăm ba mươi mốt phẩy năm triệu đồng một lượng, bán ra một trăm ba mươi lăm phẩy năm triệu đồng một lượng, giảm hai triệu đồng một lượng, tương đương một phẩy bốn mươi lăm phần trăm, so với hôm qua. Vàng nhẫn SJC bốn số chín mua vào mười ba phẩy mười ba triệu đồng một chỉ, bán ra mười ba phẩy năm mươi ba triệu đồng một chỉ, giảm hai trăm nghìn đồng một chỉ, tương đương một phẩy bốn mươi sáu phần trăm.

---

### Cảnh 3 · `the_gioi_chenh_lech` · `nguoi_dan_va_so` · ~20,0 giây

- **Tư liệu:** `nen_toi`, `nguoi_dan_huyk`
- **Trên:** THẾ GIỚI
- **Giữa:** 3.645,10 USD/ounce / giảm 30,90 USD/ounce (0,84%) / quy đổi khoảng 115,8 triệu đồng/lượng / cao hơn 19,7 triệu đồng/lượng
- **Dưới:** Kitco · 14:09 · chưa gồm thuế, phí
- **Lời hiển thị (phụ đề):** Trên thị trường thế giới, giá vàng giao ngay ở mức 3.645,10 USD/ounce, giảm 30,90 USD/ounce (0,84%) so với hôm qua, quy đổi khoảng 115,8 triệu đồng/lượng, chưa gồm thuế phí. Vàng miếng SJC bán ra đang cao hơn 19,7 triệu đồng/lượng so với giá thế giới quy đổi.
- **Lời đọc (giọng máy):** Trên thị trường thế giới, giá vàng giao ngay ở mức ba nghìn sáu trăm bốn mươi lăm phẩy một đô la Mỹ một ao-xơ, giảm ba mươi phẩy chín đô la Mỹ một ao-xơ, tương đương không phẩy tám mươi bốn phần trăm, so với hôm qua, quy đổi khoảng một trăm mười lăm phẩy tám triệu đồng một lượng, chưa gồm thuế phí. Vàng miếng SJC bán ra đang cao hơn mười chín phẩy bảy triệu đồng một lượng so với giá thế giới quy đổi.

---

### Cảnh 4 · `insight` · `cau_hoi_va_so` · ~13,6 giây

- **Tư liệu:** `nen_toi`, `icon_dau_hoi`, `nguoi_dan_huyk`
- **Trên:** Sau 5 ngày giảm liên tiếp, vàng miếng SJC đã xuống bao nhiêu?
- **Giữa:** Tính từ ngày 28/11 / giảm 8 triệu đồng/lượng (5,57%) / từ đầu tuần là giảm 5 triệu đồng/lượng (3,56%)
- **Dưới:** SJC · 13:10
- **Lời hiển thị (phụ đề):** Sau 5 ngày giảm liên tiếp, vàng miếng SJC đã xuống bao nhiêu? Tính từ ngày 28/11, giá bán ra đã giảm 8 triệu đồng/lượng (5,57%), riêng từ đầu tuần là giảm 5 triệu đồng/lượng (3,56%).
- **Lời đọc (giọng máy):** Sau năm ngày giảm liên tiếp, vàng miếng SJC đã xuống bao nhiêu? Tính từ ngày hai mươi tám tháng mười một, giá bán ra đã giảm tám triệu đồng một lượng, tương đương năm phẩy năm mươi bảy phần trăm, riêng từ đầu tuần là giảm năm triệu đồng một lượng, tương đương ba phẩy năm mươi sáu phần trăm.

---

### Cảnh 5 · `goc_nhin_huyk` · `goc_nhin_xuong` · ~8,4 giây

- **Tư liệu:** `nguoi_dan_xuong`
- **Trên:** GÓC NHÌN NGƯỜI LÀM NGHỀ
- **Lời hiển thị = lời đọc:** Theo kinh nghiệm làm nghề của HuyK, khi đọc bảng giá nên nhìn cả hai chiều mua vào và bán ra, vì khoảng cách giữa hai con số đó là phần người mua chịu ngay khi giao dịch.

---

### Cảnh 6 · `ket` · `ket_logo` · ~3,6 giây

- **Tư liệu:** `nen_toi`, `nguoi_dan_huyk`
- **Giữa:** Bản tin giá vàng mỗi sáng
- **Dưới:** Giá có thể còn đổi trong ngày.
- **Lời hiển thị = lời đọc:** Giá có thể còn đổi trong ngày. Theo dõi HuyK để có bản tin sáng mai.

---

**Tổng:** 317 âm tiết đọc ≈ **70,4 giây**, trong khoảng 45–90 giây. Bản tin ngày mẫu (insight chênh lệch, chưa có giá hôm trước) ra khoảng 52 giây.
