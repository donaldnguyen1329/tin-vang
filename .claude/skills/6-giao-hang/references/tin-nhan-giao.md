# Mẫu tin nhắn giao trong chat

Chốt theo bản thử 07-12. Gửi file video nén trước, rồi tin nhắn, rồi câu hỏi duyệt (việc cuối cùng của lần chạy). Chữ, số chép nguyên từ phiếu.

## Giao đủ

```
[nếu có nhac_chua_duyet] ⏳ Bản <dd/mm> (mã <mã>, "<title>") chưa có lựa chọn duyệt. Trả lời ở đây "<mã>: OK / Sửa: … / Bỏ: …" hoặc chọn thẳng trên Sheet.

**Bản tin vàng sáng <dd/mm> đã xong** · mã <ma_lan_chay> · giao lúc <HH:MM>[ · GIAO TRỄ][ · bản làm lại từ <mã>]

[file video nén]

**Bản gốc để đăng** (nét nhất): `<duong_dan_ban_goc>`
File trong chat là bản nén để xem duyệt nhanh.

**Caption để đăng** (chép nguyên):
> <dòng title>
> <dòng nguồn>

**⚠️ Xem kỹ trước khi đăng (<n> điểm)**
1. <điểm>
2. <điểm>
(không có điểm nào: bỏ cả mục, thay bằng "Không có điểm nào cần xem kỹ.")

**Link:** [Google Doc](…) · [Video trên Drive](…) · [Thư mục Drive](…) · [Nhật ký](…) · [Clip người dẫn trên HeyGen](…)
```

Thứ tự điểm cần xem kỹ: cờ "kiểm tra kỹ trước khi đăng" của bước 2 đứng đầu (vd biến động > 3%), rồi các điểm của bước 3, 4, 5a, 5b. Viết bằng lời thường, ngắn.

## Câu hỏi duyệt

Bảng chọn một câu:
- Câu: "Bản tin vàng sáng <dd/mm> (mã <ma_lan_chay>): mày duyệt thế nào?"
- OK — Đăng nguyên video, không sửa gì
- Sửa — Gõ thêm một dòng lý do: sửa gì
- Bỏ — Gõ thêm một dòng lý do; chỉ làm lại khi mày yêu cầu

Không có bảng chọn (phiên chạy theo lịch không hiện được): hỏi bằng chữ "Trả lời OK / Sửa: <lý do> / Bỏ: <lý do>".

## Lần chạy dừng giữa chừng

```
[nếu có nhac_chua_duyet] ⏳ Bản <dd/mm> (mã <mã>, "<title>") chưa có lựa chọn duyệt. Trả lời ở đây "<mã>: OK / Sửa: … / Bỏ: …" hoặc chọn thẳng trên Sheet.

**Bản tin vàng sáng <dd/mm> chưa làm được** · mã <ma_lan_chay>

Dừng ở bước <N> · <tên bước>: <lý do, chép từ phiếu>
<nếu bước 2 lệch giá: hai con số và hai nguồn, chép từ ly_do_dung>

Các phiếu đã có ở [thư mục Drive](…). Tab Lần chạy đã ghi lỗi.
**Đề xuất:** quét lại <lúc nào / sau khi làm gì>. Mày đồng ý thì tao chạy lại.
```

Không hỏi OK / Sửa / Bỏ khi không có video.

## Người duyệt trả lời cho bản cũ chưa duyệt

Ghi vào dòng của bản đó trên tab Lần chạy (cột U–W, X). Người duyệt đã chọn trên Sheet thì lấy Sheet làm chuẩn.
