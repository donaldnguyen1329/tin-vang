# Cách đọc từng trang giá

Ghi theo lần chạy thử ngày 04-12-2026. Đường dẫn, tên dòng và đơn vị là bản chuẩn trong `config/settings.yaml`; file này chỉ mô tả **cách tìm** chúng trên trang. Trang đổi giao diện thì sửa file này (và settings nếu tên dòng đổi).

## SJC — `trang_nguon.sjc`

- Đường dẫn: trang **gia-vang-online**. Trang chủ `sjc.com.vn` có khung "Giá vàng SJC" nhưng bảng **luôn trống** khi đọc tự động; đừng dùng.
- Bảng: cột `LOẠI VÀNG | MUA | BÁN`.
- Dòng cần: `VÀNG SJC 1L, 10L, 1KG` (miếng), `VÀNG NHẪN SJC 99,99% 1 CHỈ, 2 CHỈ, 5 CHỈ` (nhẫn). Cẩn thận: ngay dưới có `VÀNG SJC 5 CHỈ` và `VÀNG NHẪN SJC 99,99% 0.5 CHỈ, 0.3 CHỈ` giá gần giống — không lấy nhầm.
- Đơn vị: dòng `Đơn vị tính: VNĐ / lượng` → `dong_tren_luong`. Số dạng `133,500,000`.
- Giờ: dòng `Cập nhật lúc: 08:33 04/12/2026` → chép `"08:33 04/12/2026"`, múi giờ `Asia/Ho_Chi_Minh`.
- Trên trang có dòng "Giá vàng Thế giới:" để trống; bỏ qua.
- Trên đám mây: bị Cloudflare chặn ("Sorry, you have been blocked").
- Trang chủ SJC có bảng "Tỷ giá ngoại tệ" nhưng số đã cũ; **không** lấy tỷ giá ở SJC.

## DOJI — `trang_nguon.doji`

- Trang dựng bảng bằng JavaScript: lúc mới mở bảng trống và ghi "Cập nhật ngày" không có giờ. Chờ 3–5 giây rồi đọc lại.
- Có 3 bảng, mỗi bảng có giờ riêng:
  - **BẢNG GIÁ VÀNG DOJI** — cột `STT | SẢN PHẨM | MUA VÀO | BÁN RA`. Dòng cần: `VÀNG MIẾNG SJC`, `NHẪN TRÒN 9999 HƯNG THỊNH VƯỢNG`. Đơn vị dưới bảng: `Nghìn VND/chỉ` → `nghin_dong_tren_chi`. Số dạng `13,350`.
  - **BẢNG GIÁ THẾ GIỚI** — cột `STT | SẢN PHẨM | GIÁ`. Dòng `VÀNG`, **một** giá (không chia mua/bán): chép vào `ban_ra_nguyen_van`, để `mua_vao_nguyen_van: null`. Đơn vị `USD/oz`. Số dạng `3,684.511`.
  - BẢNG GIÁ BẠC DOJI — bỏ qua.
- Giờ: `Cập nhật 04:46 ngày 04/12/2026` ở đầu **đúng bảng** đang lấy → chép `"04:46 ngày 04/12/2026"`, múi giờ `Asia/Ho_Chi_Minh`.
- Dòng `KIM TT/AVPL` có cùng giá với nhẫn — không lấy nhầm.
- Đọc được cả trên máy chạy lẫn trên đám mây.

## Bảo Tín Minh Châu — `trang_nguon.btmc`

- Bảng **BẢNG GIÁ VÀNG BTMC**, cột `Thương phẩm | Loại vàng | Hàm lượng | Mua vào | Bán ra`. Tên loại vàng có thể bị xuống dòng giữa chừng (vd `NHẪN TRÒN TRƠN BẢO TÍN` / `MINH CHÂU`); ghép lại trước khi so tên.
- Dòng cần: `NHẪN TRÒN TRƠN BẢO TÍN MINH CHÂU`, `VÀNG MIẾNG SJC`. Không lấy nhầm `VÀNG MIẾNG VRTL BẢO TÍN MINH CHÂU` (cùng giá với nhẫn) hay `ĐỒNG XU VRTL 0.1`.
- Đơn vị: dòng dưới bảng `ĐVT 1 = 1.000 VNĐ`, giá tính theo chỉ → `nghin_dong_tren_chi`. Số **không có dấu phân cách**, dạng `13090`.
- Ô "Liên hệ" ở một số dòng: chép nguyên chữ.
- Giờ: dòng `Cập nhật lúc 04/12/2026 10:51 ĐVT ...` **ngay dưới bảng vàng** → chép `"04/12/2026 10:51"`, múi giờ `Asia/Ho_Chi_Minh`. Bảng bạc bên dưới có giờ riêng; không lấy nhầm.
- Giá mua vào "VÀNG MIẾNG SJC" ở BTMC là giá BTMC mua lại, có thể thấp hơn SJC/DOJI cả triệu đồng (04-12: 13090 so với 13350). Không phải lỗi đọc.
- Trên đám mây: quá thời gian chờ ("upstream connect error ... connection timeout").

## Kitco — `trang_nguon.kitco`

- Khối **Precious Metals**, thẻ `Au Gold`: số đứng trước chữ `Bid` → `mua_vao_nguyen_van`; số đứng trước chữ `Ask` → `ban_ra_nguyen_van`. Dạng `$3,680.40` (giữ ký hiệu `$`). Không lấy nhầm `Low`, `High`, hay mức thay đổi `-51.50`.
- Đơn vị: nút đơn vị phải là `OZ` và tiền tệ `USD` (mặc định). Khác thì ghi `khong_tim_thay_dong` kèm lý do.
- Giờ: **lấy ở thẻ Gold**, chữ `Updated 11:57:00 AM` → chép `"11:57:00 AM"`. Giờ này hiện theo **múi giờ của trình duyệt**: máy chạy ghi `mui_gio: Asia/Ho_Chi_Minh`; trình duyệt đám mây ghi múi giờ mà công cụ trình duyệt báo (lần thử 04-12 là `Etc/UTC`). Thẻ không ghi ngày: ghi vào `ghi_chu` của loại giá rằng ngày lấy theo ngày đọc.
- **Không** dùng giờ ở bảng Value Calculator (`USD 12/03 - 23:57:00`) hay dòng ngày giờ đầu trang (`Friday, December 4, 2026 11:59:18 PM ET`): chạy thử 04-12 cho thấy hai chỗ này lệch nhau và lệch khác nhau giữa máy chạy và đám mây (cùng lúc, máy chạy hiện 23:57, đám mây hiện 18:47).
- Đọc được cả trên máy chạy lẫn trên đám mây.

## Vietcombank — `trang_nguon.vietcombank`

- Bảng **Tỷ giá ngoại tệ**, cột `Mã ngoại tệ | Tên ngoại tệ | Mua tiền mặt | Mua chuyển khoản | Bán`. Dòng `USD`, cột **Bán** → `ban_ra_nguyen_van`. Dạng `26,350.00`. Không lấy 2 cột mua.
- Giờ: `Tỷ giá được cập nhật lúc 10:57 ngày 04/12/2026` → chép `"10:57 ngày 04/12/2026"`, múi giờ `Asia/Ho_Chi_Minh`.
- Khung "Chuyển đổi ngoại tệ" phía trên có ô nhập số tiền; bỏ qua.
- Chưa thử trên đám mây.
