# Khung Google Doc mỗi lần chạy

Chốt theo bản thử 07-12. Mọi chữ, số chép nguyên từ phiếu; trong `<...>` là ô lấy từ đâu. Thứ tự xếp theo việc người duyệt cần khi duyệt: xem điểm cần soát → chép caption → mở link → đọc bản tin → dò kịch bản khi nghe.

Tên Doc: `Tin Vàng <ngay> · <ma_lan_chay>`

```
[TITLE]     Tin Vàng · Bản tin sáng <dd/mm/yyyy>
[SUBTITLE]  Mã lần chạy <ma_lan_chay> · <Bản đầu tiên | Bản làm lại từ <mã>: <lý do>> · Đã giao <giao_luc> · <Đúng giờ | Giao trễ>

[H2] 1. Cần xem kỹ trước khi đăng                      (chữ đỏ, đánh số)
     - nếu data.json kiem_tra_ky_truoc_khi_dang = true: đứng đầu, kèm từng câu trong canh_bao
     - can_duyet của ban-tin, kich-ban, nguoi-dan, video (bỏ câu trùng)
     - không có gì: "Không có điểm nào cần xem kỹ."

[H2] 2. Caption để đăng
     <kich-ban.caption>  (dòng title in đậm, dòng nguồn giữ nguyên)

[H2] 3. Link                                           (gạch đầu dòng)
     - Video (bản nén, giữ trên Drive <video_giu_ngay> ngày): <link file video Drive>
     - Bản gốc để đăng (trên máy chạy): <duong_dan_ban_goc>
     - Thư mục Drive của lần chạy (video + các phiếu JSON): <link thư mục>
     - Clip người dẫn trên HeyGen (chưa có chữ, bảng giá): <nguoi-dan.heygen.link>
     - Nhật ký (tab Lần chạy, tab Giá): <link Sheet>

[H2] 4. Bản tin
     <ban-tin.title>  (in đậm)
     Hook: <cac_nhip[hook].loi>
     Giá hiện tại: <cac_nhip[gia_hien_tai].loi>
     Thế giới và chênh lệch: <cac_nhip[the_gioi_chenh_lech].loi>
     Insight: <cac_nhip[insight].loi>
     Góc nhìn HuyK: <cac_nhip[goc_nhin_huyk].loi>
     Kết: <cac_nhip[ket].loi>
     Phương án title dự phòng (dùng khi chọn Sửa vì title): <phuong_an_du_phong[].title>, mỗi phương án một dòng

[H2] 5. Bảng giá                                       (gạch đầu dòng, các hãng ngang nhau)
     - <ten_hien_thi> · <nguon> <HH:MM> · mua vào <mua_vao> · bán ra <ban_ra> [· <thay_doi_mua_vao> / <thay_doi_ban_ra> nếu có]
     - dòng cuối nếu data.json chưa so hôm trước: "Chưa so với hôm trước: <gia_hom_truoc.ghi_chu>"

[H2] 6. Kịch bản chia cảnh (mốc giây theo clip thật)
     với mỗi cảnh:
     [H3] Cảnh <so_thu_tu> · <tên nhịp> · <tên kiểu cảnh> · <bat_dau>–<ket_thuc> giây
          (mốc lấy từ moc-loi.json; cảnh kết ghi thêm "(kéo dài N giây bằng khung cuối)" nếu 5b kéo)
          Màn hình: các chu_man_hinh[].noi_dung nối bằng " | " (bảng giá ghi "bảng giá <n> hãng", dòng nguồn ghi "dòng nguồn")
          Giọng máy đọc: <loi_doc>

[H2] 7. Trạng thái từng bước                           (gạch đầu dòng)
     - Bước 1 · Thu thập: <tóm tắt bước 1 do code dựng: số giá đọc được / tổng, nơi chạy, có tin 24h hay không>
     - Bước 2 · Kiểm tra: <data.kiem_tra.dong_trang_thai>
     - Bước 3 · Bản tin: <ban-tin.dong_trang_thai>
     - Bước 4 · Kịch bản: <kich-ban.dong_trang_thai>
     - Bước 5a · Người dẫn: <nguoi-dan.dong_trang_thai>
     - Bước 5b · Hậu kỳ: <video.dong_trang_thai> · kiểm số trên màn hình <đạt>/<tổng> đạt
```

Tên nhịp: hook → Hook; gia_hien_tai → Giá hiện tại; the_gioi_chenh_lech → Thế giới; insight → Insight; goc_nhin_huyk → Góc nhìn HuyK; ket → Kết.
Tên kiểu cảnh: mo_bai_so_lon → số lớn; bang_gia → bảng giá; nguoi_dan_va_so → người dẫn và số; cau_hoi_va_so → câu hỏi và số; goc_nhin_xuong → người dẫn; ket_logo → kết. Kiểu cảnh mới thì thêm vào đây.

Lần chạy dừng giữa chừng: không tạo Doc.
