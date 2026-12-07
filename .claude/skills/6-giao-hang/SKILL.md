---
name: 6-giao-hang
description: Bước 6, bước cuối của bản tin vàng hằng ngày. Nén video của bước 5b, cất bản nén và các phiếu JSON lên Drive, tạo Google Doc của lần chạy, ghi Sheet "Tin Vàng – Nhật ký" (tab Giá, tab Lần chạy), gửi video kèm caption và các điểm cần xem kỹ vào chat, hỏi người duyệt chọn OK / Sửa / Bỏ rồi ghi lựa chọn lên Sheet; dọn video trên Drive cũ hơn số ngày trong settings. Cũng chạy khi lần chạy dừng giữa chừng (cất phiếu, ghi lỗi, báo người duyệt). Dùng khi skill tin-vang-hang-ngay gọi bước 6, khi người duyệt gọi tay ("giao thử", "chạy bước 6"), hoặc khi người duyệt trả lời duyệt một bản tin.
---

# Bước 6: Giao hàng

## Việc của bước này

Bước 6 không viết, không dựng gì. Bước này **cất, ghi sổ, gửi và hỏi duyệt**, theo quy tắc 4 CLAUDE.md. Mỗi lần chạy giao 4 thứ:

1. **Drive**: bản nén video + các phiếu JSON, trong `/<thư mục gốc>/<ngày>/<mã lần chạy>/`.
2. **Google Doc** của lần chạy (khung ở `mau-doc.md`).
3. **Sheet "Tin Vàng – Nhật ký"**: tab Giá (giá đã kiểm), tab Lần chạy (một dòng mới).
4. **Chat**: file video nén + tin nhắn (mẫu ở `references/tin-nhan-giao.md`), rồi câu hỏi duyệt OK / Sửa / Bỏ.

Bản gốc video **chỉ giữ trên máy chạy** (chốt 07-12). Video trên Drive giữ `settings.yaml > noi_giao.video_giu_ngay` ngày (hiện 15), sau đó bước 6 tự bỏ vào thùng rác.

Bước 6 **không**:
- sửa bất kỳ chữ hay con số nào. Mọi chữ, số chép nguyên từ phiếu các bước trước (quy tắc 1 CLAUDE.md);
- đăng video lên kênh nào (quy tắc 4);
- tự điền OK, tự chọn thay người duyệt, tự làm lại khi chưa có yêu cầu (quy tắc 3, 4);
- đưa bản gốc video lên Drive;
- xóa hay bỏ rác bất kỳ file nào ngoài video mp4 do hệ thống tạo trong thư mục gốc TinVang;
- ghi đè dòng cũ của tab Lần chạy (chỉ được điền cột duyệt của chính dòng mình).

## Đầu vào

Tất cả trong `<thu_muc_ghi>/` của lần chạy:

| Tên | Của bước | Dùng để |
|---|---|---|
| `data.json` | 1, 2 | tab Giá (`kiem_tra.gia[]`), dòng trạng thái bước 2, cờ `kiem_tra_ky_truoc_khi_dang`, `canh_bao` |
| `gia-hom-truoc.json` | 2 | cất lên Drive |
| `ban-tin.json` | 3 | Doc (bản tin, title dự phòng), dòng trạng thái |
| `kich-ban.json` | 4 | caption, Doc (kịch bản từng cảnh), dòng trạng thái |
| `nguoi-dan.json` | 5a | link HeyGen, mốc cảnh thật, `can_duyet` |
| `video.mp4`, `video.json`, `kiem/*.png`, `moc-loi.json` | 5b | video, dòng trạng thái, `can_duyet` |
| `config/settings.yaml > noi_giao` | | ID thư mục Drive, ID Sheet, tên tab, số ngày giữ video, mức nén |
| Từ skill tổng | | `ma_lan_chay`, giờ bắt đầu, `loai_ban` (`dau_tien` / `lam_lai`), `lam_lai_tu` (mã + lý do), `dung_o_buoc` (nếu dừng), `nhac_chua_duyet` (bản hôm trước chưa duyệt, nếu có), `duong_dan_ban_goc` (bản gốc trên máy chạy để đăng) |

Phiếu nào chưa có (lần chạy dừng sớm) thì bỏ phần dùng phiếu đó.

## Đầu ra

- Trên Drive, thư mục của lần chạy: `<ngay>-<ma_lan_chay>.mp4` (bản nén), `data.json`, `gia-hom-truoc.json`, `ban-tin.json`, `kich-ban.json`, `nguoi-dan.json`, `moc-loi.json`, `video.json`, `kiem/canh-*.png`, `giao-hang.json`. **Không cất**: video gốc, `nguoi-dan.mp4`, thư mục dựng tạm (`dung-*`), `bai-doc.txt`.
- Google Doc `Tin Vàng <ngay> · <ma_lan_chay>` trong cùng thư mục.
- Sheet: các dòng tab Giá, một dòng tab Lần chạy (24 cột, `references/cot-tab-lan-chay.md`).
- Chat: file video nén + tin nhắn + câu hỏi duyệt.
- `<thu_muc_ghi>/giao-hang.json`: phiếu kết quả cho skill tổng.

| Ô `giao-hang.json` | Nội dung |
|---|---|
| `ngay`, `ma_lan_chay`, `giao_luc` | giờ gửi tin nhắn, có múi giờ |
| `ket_qua` | `da_giao` / `da_bao_loi` (lần chạy dừng, đã cất phiếu và báo) / `giao_loi` (bước 6 hỏng) |
| `dung_gio` | `dung_gio` / `giao_tre` (so `lich_chay.gio_giao_muc_tieu`) |
| `link` | thư mục Drive, file video Drive, Doc, Sheet, HeyGen |
| `video_nen` | dung lượng MB, độ phân giải, thời lượng |
| `dong_sheet_lan_chay` | số dòng đã ghi, để điền cột duyệt |
| `da_don` | các file video đã bỏ rác lần này |
| `duyet` | `null` cho tới khi người duyệt trả lời; rồi `{lua_chon, ly_do, luc}` |

## Quy trình

### 1. Xác định kiểu giao

- `video.json` có `ket_qua = da_dung` → **giao đủ** (mục 2–8).
- Lần chạy dừng ở bước nào đó (skill tổng báo `dung_o_buoc`, hoặc phiếu cuối cùng có `ket_qua` không đạt) → **giao báo lỗi** (mục "Lần chạy dừng giữa chừng").
- Sheet có dòng Lần chạy cùng `ma_lan_chay` đã ghi rồi → không ghi lại dòng mới, chỉ gửi lại tin nhắn (tránh hai dòng cho một lần chạy khi chạy tiếp sau gián đoạn).

### 2. Nén video (code)

```bash
.venv/bin/python .claude/skills/6-giao-hang/giao_hang.py nen --thu-muc <thu_muc_ghi>
```

Code nén `video.mp4` theo `noi_giao.nen_video` (giữ khung, độ phân giải, tiếng), ra `video-nen.mp4`, và kiểm: thời lượng lệch gốc ≤ 0,1 giây, đúng khung, có tiếng, dung lượng ≤ mức tối đa. Không đạt thì gửi bản gốc vào chat (không lên Drive), ghi `can_duyet` "chưa nén được".

### 3. Cất lên Drive

- Tìm thư mục `<ngay>` dưới `noi_giao.drive_thu_muc_goc_id`; chưa có thì tạo. Trong đó tạo thư mục `<ma_lan_chay>`.
- Upload bản nén và các phiếu trong danh sách Đầu ra. JSON giữ nguyên định dạng (không đổi sang Google Docs).
- Lỗi thì thử lại 1 lần (quy tắc 2). Vẫn lỗi: vẫn làm mục 4–7 bằng những gì có, ghi `can_duyet` "chưa cất được lên Drive", `ket_qua: giao_loi`.

### 4. Tạo Google Doc

Theo `mau-doc.md`. Mọi chữ, số chép nguyên từ phiếu. Doc tạo trong thư mục của lần chạy.

### 5. Ghi Sheet

**Tab Giá** (chỉ khi bước 2 đạt; cột ở `cot-tab-gia`, nguồn số là `data.json > kiem_tra.gia[]`, số đã quy đổi):
- Mỗi loại giá một dòng, kể cả loại bị bỏ (để trống Mua vào / Bán ra, lý do ở Ghi chú).
- Ghi chú: ghi chú riêng của loại giá đó (đối chiếu khớp/lệch, nguồn thay thế, cờ biến động, Bid/Ask).
- **Bản làm lại trong ngày**: xóa các dòng cùng `Ngày` do hệ thống ghi, rồi ghi dòng của bản mới. Tab Giá chỉ giữ một bộ giá cho mỗi ngày, là bộ của bản giao sau cùng (bước 2 hôm sau so với giá này). Lịch sử đủ vẫn nằm trong `data.json` trên Drive.

**Tab Lần chạy**: thêm **một dòng mới** cuối bảng, theo `references/cot-tab-lan-chay.md`. Không bao giờ sửa dòng của lần chạy khác.

### 6. Dọn video cũ trên Drive

Tìm các file `.mp4` nằm dưới thư mục gốc TinVang, tạo trước hôm nay quá `noi_giao.video_giu_ngay` ngày → bỏ vào thùng rác. Chỉ mp4; JSON, Doc giữ mãi. Ghi danh sách vào `giao-hang.json > da_don`. Dọn lỗi thì bỏ qua, ghi `can_duyet`; không chặn việc giao.

### 7. Gửi vào chat

Gửi file `video-nen.mp4`, rồi tin nhắn theo `references/tin-nhan-giao.md`. Tin nhắn luôn có caption để chép và **các điểm cần xem kỹ đặt trước dòng link**. Có `kiem_tra_ky_truoc_khi_dang = true` thì điểm đó đứng đầu danh sách.

### 8. Hỏi duyệt và ghi lại (việc cuối cùng)

- Hỏi bằng bảng chọn: **OK** (đăng nguyên video) / **Sửa** / **Bỏ**. Không có bảng chọn thì hỏi bằng chữ, người duyệt gõ.
- Sửa hoặc Bỏ: bắt buộc một dòng lý do; chưa có thì hỏi lại đúng một câu.
- Ghi vào chính dòng Lần chạy của mình: Duyệt, Lý do, Duyệt lúc; cột "Tính vào tỷ lệ đạt" = "Có" nếu là bản đầu tiên trong ngày, "Không" nếu bản làm lại (quy tắc 5).
- **Sửa**: hỏi cần sửa gì, rồi báo skill tổng chạy lại từ đúng bước:

| Lý do | Chạy lại từ |
|---|---|
| Chữ, hình, bảng giá, hiệu ứng trên video | 5b (không tốn HeyGen) |
| Giọng, khẩu hình, đọc sai từ | 4 (nếu cần thêm luật đọc) → 5a (tốn HeyGen) → 5b |
| Title, insight, câu chữ bản tin | 3 (dùng phương án dự phòng nếu hợp) |
| Con số sai | Người duyệt đưa số đúng → ghi `data.json` (nguồn "người duyệt cung cấp") → chạy lại từ 2 |

- **Bỏ**: không làm lại, trừ khi người duyệt yêu cầu.
- Hết ngày chưa có câu trả lời: để trống. Sáng hôm sau skill tổng nhắc người duyệt trước khi chạy. Không bao giờ tự điền OK.
- Người duyệt trả lời trong chat mà Sheet đã có giá trị khác (người duyệt sửa tay): lấy Sheet làm chuẩn, báo người duyệt chỗ lệch.

## Lần chạy dừng giữa chừng

Khi bước 2 dừng (lệch giá, thiếu giá bắt buộc, hết lượt thử lại), hay bước 3, 4, 5a, 5b không đạt:

1. Cất lên Drive các phiếu đã có (thư mục của lần chạy như thường). Không tạo Doc.
2. **Không ghi tab Giá.**
3. Thêm dòng tab Lần chạy: Kết quả = `Dừng ở bước N`, cột của bước đó chép `dong_trang_thai` (lý do), các bước sau để trống. Cột duyệt để trống, không tính tỷ lệ.
4. Nhắn người duyệt: bước nào dừng, vì sao (chép `ly_do_dung` / `dong_trang_thai`), link thư mục Drive, và **đề xuất quét lại**. Chỉ chạy lại khi người duyệt đồng ý (quy tắc 2).

## Gọi tay

`chay_thu`: làm như thường nhưng giao vào thư mục gốc và Sheet có chữ "(THỬ)": ID ở `tai-khoan.yaml > noi_giao.thu` (`drive_thu_muc_goc_id`, `sheet_id`). Còn `CHƯA CÓ` thì tạo qua connector (thư mục "TinVang (THỬ)", bản sao Sheet thật tên "Tin Vàng – Nhật ký (THỬ)"), rồi nhắc người phụ trách ghi ID vào `tai-khoan.yaml`. Không ghi Sheet thật. Duyệt thử được ghi vào Sheet thử, không tính tỷ lệ.

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| `tai-khoan.yaml` thiếu ID Drive / Sheet (`CHƯA CÓ`) | Không ghi đâu cả, gửi video + tin nhắn vào chat, báo "chưa có ID Drive/Sheet" |
| Drive / Docs / Sheets không phản hồi | Thử lại 1 lần. Vẫn lỗi: giao phần còn lại, ghi `can_duyet`, `ket_qua: giao_loi` |
| Không nén được | Gửi bản gốc vào chat, không đưa bản gốc lên Drive |
| Không gửi được file vào chat (quá lớn) | Gửi tin nhắn kèm link video Drive |
| Tab Giá / Lần chạy đổi tên cột | Dừng ghi Sheet, báo; sửa `cot-tab-lan-chay.md` hoặc settings ở phiên sửa repo |
| Dọn video lỗi | Bỏ qua, ghi `can_duyet`; lần chạy sau dọn tiếp |
| Hôm nay đã có bản giao thành công mà skill tổng vẫn gọi | Không giao thêm; báo đã có bản (quy tắc 3) |

## Ví dụ và kiểm thử

- Bản thử 07-12 ở bản gốc (ngày mẫu 04-12): thư mục "TinVang (THỬ)", Sheet "Tin Vàng – Nhật ký (THỬ)", Doc mẫu. Mỗi bản cài có thư mục / Sheet thử riêng, ID ở `tai-khoan.yaml > noi_giao.thu`.
- Code (làm ở phiên cài repo, sau khi SKILL này được duyệt): `giao_hang.py` với `nen` (nén + kiểm), `dong-gia` (dựng các dòng tab Giá từ `data.json`), `dong-lan-chay` (dựng dòng tab Lần chạy từ các phiếu), `doc` (dựng nội dung Doc theo `mau-doc.md`), `phieu` (ghi, kiểm `giao-hang.json`). Claude chỉ đẩy kết quả của code lên Drive/Docs/Sheets, không tự gõ lại chữ hay số.
- `schemas/giao-hang.schema.json`, `examples/ngay-mau/giao-hang.json`, `test/kiem_thu_giao_hang.py`: cùng phiên với code.
