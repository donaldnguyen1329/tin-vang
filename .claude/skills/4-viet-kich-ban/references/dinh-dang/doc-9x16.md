# Định dạng `doc-9x16` — video dọc, 45–90 giây

Bản đầu (chốt 04-12-2026): dọc 9:16 cho TikTok, Reels, Shorts; 45–90 giây tùy nội dung (đã chốt: 50 giây hay 90 giây đều ổn); 6 cảnh theo 6 nhịp của bản tin; hình lấy từ avatar, nền và tư liệu HuyK có sẵn trên công cụ dựng video (hiện là HeyGen).

Thông số code đọc (giữ đúng dạng khối dưới đây):

```yaml
ma: doc-9x16
khung_hinh: "9:16"
do_phan_giai: [1080, 1920]
thoi_luong_giay: [45, 90]   # ngoài khoảng chỉ là lưu ý
toc_do_doc_am_tiet_moi_giay: 4.5   # TẠM: đặt theo giọng đọc tin tiếng Việt thường gặp; chỉnh sau lần dựng HeyGen đầu tiên
```

## Bố cục màn hình

```
┌──────────────────┐
│  TRÊN            │  ~15%: nhãn cảnh / câu hỏi / ngày
│                  │
│  GIỮA            │  ~55%: con số lớn, bảng giá, người dẫn
│                  │
│  PHỤ ĐỀ          │  ~15%: lời hiển thị, chạy theo câu, suốt video
│  DƯỚI            │  ~8%: nguồn · giờ chốt, chữ nhỏ
└──────────────────┘
```

- **Phụ đề**: chạy suốt video, chữ trắng viền tối, lấy từ `loi_hien_thi` từng cảnh (nhiều người xem tắt tiếng).
- **Màu**: nền tối; con số chính màu vàng; mũi tên và chữ "tăng" xanh lá, "giảm" đỏ, "đứng giá" xám.
- **Chữ 3D, bật theo từ khóa** (cách dựng của ref Kiến Thức Kinh Tế): dùng cho con số lớn ở cảnh 1, 3, 4 nếu công cụ dựng làm được; không làm được thì chữ phẳng cỡ lớn.

## Nhịp → cảnh

| Cảnh | `ma_nhip` | `kieu_canh` | Tư liệu | TRÊN | GIỮA | DƯỚI |
|---|---|---|---|---|---|---|
| 1 | `hook` | `mo_bai_so_lon` | `nen_toi`, `anh_thoi_vang`, `nguoi_dan_huyk` (nửa dưới) | cụm "Giá vàng hôm nay sáng <dd/mm>" (phần trước dấu `:` của title) | phần sau dấu `:` của title, viết hoa, chữ lớn | nguồn · giờ của loại giá trong `insight.ma_loai_gia` |
| 2 | `gia_hien_tai` | `bang_gia` | `nen_toi`, người dẫn nhỏ ở góc hoặc chỉ giọng | nhãn "BẢNG GIÁ VÀNG" | bảng giá các loại trong nước của `bang_gia` (xem dưới) | `dong_nguon` đầy đủ, chữ nhỏ |
| 3 | `the_gioi_chenh_lech` | `nguoi_dan_va_so` | `nen_toi`, `nguoi_dan_huyk` | nhãn "THẾ GIỚI" | số thế giới + thay đổi (chép ở `loi` của nhịp); có câu chênh lệch thì thêm dòng chênh lệch | nguồn · giờ dòng `the_gioi` của `bang_gia`; có chênh lệch thì thêm cụm "chưa gồm thuế, phí" |
| 4 | `insight` | `cau_hoi_va_so` | `nen_toi`, `icon_dau_hoi`, `nguoi_dan_huyk` | câu hỏi (câu đầu của `loi`, kết thúc bằng `?`) | các cụm có số của câu trả lời, mỗi cụm 1 dòng | nguồn · giờ của loại giá trong `insight.ma_loai_gia`; có câu tin chính sách ("Theo <tên báo>, …") thì thêm tên báo, chép từ `loi` của nhịp |
| 5 | `goc_nhin_huyk` | `goc_nhin_xuong` | `nguoi_dan_xuong` | nhãn "GÓC NHÌN NGƯỜI LÀM NGHỀ" | — (chỉ người dẫn và phụ đề) | — |
| 6 | `ket` | `ket_logo` | `nen_toi`, `nguoi_dan_huyk` | — | nhãn "Bản tin giá vàng mỗi sáng" | câu "Giá có thể còn đổi trong ngày." chép từ `loi` |

Nhịp nào bản tin không có (không xảy ra với khung 6 nhịp hiện tại) thì bỏ cảnh đó. Bản tin có nhịp mà bảng này không có thì `khong_viet` (xem SKILL.md).

## Bảng giá (cảnh 2)

Theo mẫu Thư Viện Pháp Luật (ref 5): bảng tự dựng, các hãng ngang nhau.

- Mỗi dòng: tên loại · mua vào · bán ra · mũi tên thay đổi bán ra. Dòng phụ chữ nhỏ: nguồn · giờ (`HH:MM` của `gio_cap_nhat`).
- Thứ tự dòng đúng thứ tự `bang_gia`. Cùng cỡ chữ, cùng màu; không tô đậm hãng nào, kể cả hãng được đọc thành lời.
- Đơn vị giữ như `bang_gia` (triệu đồng/lượng). Bảng không đổi sang chỉ; lời đọc nhẫn theo chỉ đã nằm ở phụ đề.
- Dòng giá thế giới **không** hiện ở bảng cảnh 2; nó có ở cảnh 3.
- Ô thay đổi `null` (chưa có giá hôm trước): không mũi tên, không chữ.
- Câu lưu ý cuối bảng: "Giá có thể còn đổi trong ngày." (nhãn cố định).

## Nhãn cố định của định dạng

Chữ không có số, được dùng nguyên văn: "BẢNG GIÁ VÀNG", "THẾ GIỚI", "GÓC NHÌN NGƯỜI LÀM NGHỀ", "Bản tin giá vàng mỗi sáng", "Giá có thể còn đổi trong ngày.". Thêm nhãn mới thì thêm vào danh sách này (code kiểm chữ trên màn hình theo danh sách).
