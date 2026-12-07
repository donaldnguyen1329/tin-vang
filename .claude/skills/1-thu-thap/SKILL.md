---
name: 1-thu-thap
description: Bước 1 của bản tin vàng hằng ngày. Đọc giá vàng (SJC miếng, nhẫn SJC/DOJI/BTMC, giá thế giới, tỷ giá USD) và tin chính sách vàng trong nước 24h qua, ghi ra data.json. Dùng khi skill tin-vang-hang-ngay gọi bước 1, hoặc khi người duyệt gọi tay để quét thử ("quét giá vàng thử", "chạy bước 1").
---

# Bước 1: Thu thập giá và tin

## Việc của bước này

Đọc số trên các trang nguồn và chép **nguyên văn** vào `data.json`. Chỉ vậy.

Bước 1 **không**:
- đổi đơn vị, làm tròn, tính tăng/giảm (việc của `validate.py`, bước 2);
- phán giá đúng/sai, đã cập nhật hay chưa, có dừng hay không (việc của bước 2);
- chọn tin nào lên bản tin (việc của bước 3).

Gặp trang không đọc được hay thiếu dòng thì **ghi rõ trạng thái rồi đi tiếp**. Bước 1 không bao giờ tự dừng lần chạy.

## Đầu vào

| Tên | Lấy từ đâu | Gọi tay thì |
|---|---|---|
| `ngay` | skill tổng | ngày hôm nay, giờ Asia/Ho_Chi_Minh, dạng `YYYY-MM-DD` |
| `ma_lan_chay` | skill tổng | `<ngay>-thu` |
| `lan_quet` | skill tổng (1 = lần đầu, 2–4 = lần thử lại) | `1` |
| `che_do` | skill tổng: `hang_ngay` | `chay_thu` |
| `thu_muc_ghi` | skill tổng | thư mục làm việc hiện tại |
| `config/settings.yaml` | repo | repo |

## Đầu ra

Một file `<thu_muc_ghi>/data.json`, đúng mẫu `schemas/data.schema.json` (phần bước 1). Ô `kiem_tra` để `null`; bước 2 điền.

Gọi tay (`che_do: chay_thu`) thì sau khi ghi file, hiện cho người duyệt một bảng ngắn: loại giá, mua vào, bán ra, nguồn, giờ trên trang, trạng thái. Không ghi Sheet, không gọi bước 2.

## Quy trình

### 1. Đọc settings

Đọc `config/settings.yaml`, các phần `trang_nguon` và `loai_gia`. Danh sách loại giá, thứ tự nguồn, tên dòng và đơn vị **chỉ lấy từ đây**, không tự thêm nguồn.

### 2. Chọn công cụ đọc

Giá **phải đọc bằng trình duyệt**, theo thứ tự:
1. Trình duyệt trong app Claude trên máy chạy (đọc được cả 5 trang).
2. Nếu không có (máy tắt, app đóng): trình duyệt đám mây. Chỉ đọc được các trang có `doc_duoc_tren_dam_may: true`; các trang còn lại ghi `khong_doc_duoc` với lý do "chạy trên đám mây, trang chặn".

**Cấm** lấy giá bằng công cụ đọc web dạng tóm tắt hay bộ nhớ đệm (WebFetch, Exa…): chạy thử 04-12 cho thấy chúng trả bảng trống hoặc **bảng giá cũ từ tháng 8 mà không báo**. Ghi công cụ đã dùng vào `thu_thap.cong_cu_doc`.

### 3. Đọc từng trang một lần

Mở mỗi trang trong `trang_nguon` **một lần**, lấy toàn bộ chữ của trang, rồi tìm các dòng cần cho mọi loại giá. Cách đọc riêng từng trang (bảng nào, giờ cập nhật nằm đâu, múi giờ, lỗi hay gặp): xem `references/cach-doc-tung-trang.md`. **Đọc file này trước khi mở trang.**

Trang chưa hiện số (bảng trống) thì chờ vài giây đọc lại, tối đa 3 lần, rồi mới kết luận `khong_doc_duoc`.

### 4. Điền từng loại giá

Với mỗi mục trong `loai_gia`:

1. **Số chính**: đi theo danh sách `nguon` từ trên xuống, lấy nguồn đầu tiên tìm thấy đúng dòng. Nếu không phải nguồn đầu danh sách thì `la_nguon_thay_the: true`.
2. **Đối chiếu**: trong danh sách `doi_chieu`, lấy nguồn đầu tiên **khác trang** với số chính và tìm thấy dòng. Không có thì để `null`.
3. Ghi mỗi lần thử vào `cac_lan_thu` (trang nào, kết quả gì), kể cả lần thành công.
4. `trang_thai`: `lay_duoc` nếu có số chính; ngược lại `khong_doc_duoc` (mọi trang đều không mở được / bảng trống) hoặc `khong_tim_thay_dong` (mở được nhưng không có dòng đúng tên).

Quy tắc chép số:
- Chép **đúng chuỗi trên trang**, kể cả dấu phẩy, dấu chấm, ký hiệu `$`. Ví dụ `"133,500,000"`, `"13,350"`, `"$3,680.40"`.
- Ô trên trang ghi chữ (vd "Liên hệ") hoặc trống thì chép đúng chữ đó hoặc để `null`.
- Tên dòng phải khớp `dong` trong settings (bỏ qua khác biệt xuống dòng và khoảng trắng). Không khớp thì không lấy dòng "gần giống"; ghi `khong_tim_thay_dong` và chép tên các dòng đang có vào `ghi_chu` để người sửa settings biết.
- Giờ cập nhật: chép nguyên chuỗi trên trang vào `gio_cap_nhat_nguyen_van` và ghi múi giờ của chuỗi đó vào `mui_gio`. Không tự đổi giờ.

### 5. Tin 24h

Làm theo `references/tin-24h.md`. Tin không bắt buộc: không có tin nào vẫn ghi phiếu bình thường.

### 6. Ghi phiếu

1. Điền `ghi_chu_thieu`: mỗi loại giá không `lay_duoc`, mỗi số chính là nguồn thay thế, mỗi loại giá thiếu đối chiếu (trừ loại settings để `doi_chieu: []`) — mỗi điều một câu ngắn.
2. Ghi `data.json`.
3. Kiểm phiếu đúng mẫu `schemas/data.schema.json`. Sai mẫu thì sửa phiếu cho đúng; không sửa được thì vẫn ghi và nêu lỗi trong `ghi_chu_thieu` (bước 2 sẽ xử lý theo quy tắc 2 CLAUDE.md).

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| Một trang không mở được | Ghi vào `cac_lan_thu`, chuyển nguồn kế tiếp. Không thử công cụ khác ngoài mục 2. |
| Trang mở được nhưng giờ cập nhật là ngày cũ | Vẫn chép số và giờ như thường. Bước 2 quyết. |
| Không có trình duyệt nào | Mọi loại giá `khong_doc_duoc`, lý do "không có trình duyệt". Vẫn ghi phiếu. |
| Người duyệt đưa con số để sửa | Ghi số chính với `trang: nguoi_duyet_cung_cap`, `url: null`, `cong_cu_doc: nguoi_duyet_cung_cap`, giờ là lúc người duyệt đưa. Rồi chạy lại từ bước 2. |

## Ví dụ

Phiếu mẫu đầy đủ (số thật đọc ngày 04-12-2026): `examples/ngay-mau/data.json`.
