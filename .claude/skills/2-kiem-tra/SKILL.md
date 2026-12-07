---
name: 2-kiem-tra
description: Bước 2 của bản tin vàng hằng ngày. Chạy validate.py trên data.json của bước 1 để đổi số và giờ trên trang ra số chuẩn, xét giá đã cập nhật hôm nay chưa, đối chiếu 2 nguồn, so với giá hôm trước ở tab Giá, tính tăng/giảm và chênh lệch trong nước – thế giới, rồi kết luận đạt / chờ thử lại / dừng. Dùng khi skill tin-vang-hang-ngay gọi bước 2, hoặc khi người duyệt gọi tay ("kiểm tra thử phiếu giá", "chạy bước 2").
---

# Bước 2: Kiểm tra số liệu

## Việc của bước này

Mọi con số đi vào bản tin đều đi qua `validate.py`. Bước 2 chỉ làm 3 việc:

1. Chép giá hôm trước từ tab **Giá** vào file `gia-hom-truoc.json` (chép nguyên ô, không lọc, không tính).
2. Chạy `validate.py`.
3. Báo kết luận cho skill tổng (hoặc cho người duyệt, nếu gọi tay).

`validate.py` tự ghi phần `kiem_tra` vào `data.json`. Claude **không**:
- tự đổi đơn vị, tính nhẩm, làm tròn hay sửa bất kỳ con số nào trong `data.json` hoặc `kiem_tra`;
- tự phán "số này hợp lý" để bỏ qua kết luận `dung` của `validate.py`;
- sửa `validate.py`, `settings.yaml` hay schema trong lần chạy hằng ngày (quy tắc 6 CLAUDE.md);
- ghi Sheet, Doc hay gửi chat (việc của bước 6);
- chờ rồi gọi lại bước 1 khi phải thử lại (việc của skill tổng).

## Đầu vào

| Tên | Lấy từ đâu | Gọi tay thì |
|---|---|---|
| `<thu_muc_ghi>/data.json` | bước 1 ghi, ô `kiem_tra` đang `null` | file người duyệt chỉ, hoặc `examples/ngay-mau/data.json` |
| tab Giá trên Sheet | `settings.yaml > noi_giao` (`sheet_id`, `sheet_tab_gia`) | như lần chạy thật |
| `config/settings.yaml` | repo | repo |

## Đầu ra

- `data.json` có thêm phần `kiem_tra`, đúng mẫu `schemas/data.schema.json`. Phần này giao cho bước 3 (viết bản tin), skill tổng (quyết định đi tiếp / thử lại / dừng) và bước 6 (chép lên Sheet).
- `<thu_muc_ghi>/gia-hom-truoc.json`: bản chép tab Giá, để tra lỗi. Bước 6 cất lên Drive cùng các phiếu khác.

Các ô quan trọng trong `kiem_tra`:

| Ô | Dùng để |
|---|---|
| `ket_luan` | `dat` → làm tiếp bước 3. `cho_thu_lai` → skill tổng chờ rồi gọi lại bước 1. `dung` → dừng cả lần chạy, báo người duyệt. |
| `dong_trang_thai` | Một dòng ngắn, bước 6 chép lên cột bước 2 của tab Lần chạy. |
| `ly_do_dung`, `canh_bao`, `ghi_chu` | Lý do dừng / cờ "kiểm tra kỹ trước khi đăng" / phần thiếu, bỏ, nguồn thay thế. |
| `gia[]` | Từng loại giá: số đã quy đổi, giờ cập nhật giờ VN, đối chiếu, so hôm trước, `hien_thi` (chữ viết sẵn). |
| `gia[].hien_thi_theo_chi` | Giá trong nước viết sẵn theo chỉ ("13,53 triệu đồng/chỉ", "giảm 200 nghìn đồng/chỉ (1,46%)"). Bước 3 dùng cho vàng nhẫn. |
| `gia[].moc_so_sanh` | Mốc từ tab Giá, chỉ cùng nguồn: `dau_tuan`, `dau_thang`, `chuoi_ngay` (tăng/giảm bao nhiêu ngày liên tiếp). Bước 3 dùng làm insight. |
| `chenh_lech_trong_nuoc_the_gioi` | Giá thế giới quy đổi ra đồng/lượng và chênh lệch với từng loại giá trong nước. |

Bước 3 chép số và chữ trong `hien_thi` **nguyên văn**; không tự viết lại "135,5 triệu" từ số 135500000.

## Quy trình

### 1. Lấy giá hôm trước

Đọc `noi_giao` trong `settings.yaml`.

- `sheet_id` là `"CHƯA CÓ"`: bỏ qua bước này, không tạo `gia-hom-truoc.json`. `validate.py` sẽ ghi chú "chưa so với hôm trước" và vẫn chạy tiếp.
- Có `sheet_id`: đọc **toàn bộ** tab `sheet_tab_gia` bằng công cụ Google Sheets (dòng tiêu đề và mọi dòng bên dưới). Ghi ra `<thu_muc_ghi>/gia-hom-truoc.json`:

```json
{
  "doc_luc": "2026-12-05T08:12:00+07:00",
  "sheet_id": "<sheet_id>",
  "tab": "Giá",
  "hang": [ ["Ngày", "Mã lần chạy", "Mã loại giá", "..."], ["2026-12-04", "..."] ]
}
```

  `hang` là các ô **đúng như Sheet trả về**, dòng 1 là tiêu đề. Không lọc dòng, không bỏ cột, không đổi định dạng số. Việc chọn ngày nào, nguồn nào để so là của `validate.py`.
- Sheets không phản hồi: thử lại 1 lần. Vẫn không được thì ghi file với `"loi_ket_noi": "<mô tả lỗi>"` và `"hang": []`. `validate.py` sẽ kết luận `dung` (quy tắc 2 CLAUDE.md).

### 2. Chạy validate.py

Từ thư mục gốc repo:

```bash
.venv/bin/python .claude/skills/2-kiem-tra/validate.py \
  --data <thu_muc_ghi>/data.json \
  --gia-hom-truoc <thu_muc_ghi>/gia-hom-truoc.json
```

Bỏ `--gia-hom-truoc` nếu bước 1 không tạo file. Không dùng `--bay-gio` (chỉ để kiểm thử).

Mã thoát: `0` đạt, `10` chờ thử lại, `20` dừng, `2` lỗi của chính script (thiếu thư viện, file không đọc được).

### 3. Báo kết luận

- **Đạt (0)**: báo skill tổng đi tiếp bước 3. Nếu `kiem_tra_ky_truoc_khi_dang` là `true` thì nhắc trong báo cáo, để bước 6 nhắc người duyệt khi hỏi duyệt.
- **Chờ thử lại (10)**: báo skill tổng các loại giá trong `can_thu_lai`. Skill tổng chờ theo `thu_lai_gia_chua_cap_nhat` rồi gọi lại bước 1 với `lan_quet` tăng 1. Lần quét cuối mà vẫn chưa cập nhật thì `validate.py` tự đổi thành `dung`.
- **Dừng (20)**: báo skill tổng dừng, kèm `dong_trang_thai` và `ly_do_dung`. Việc ghi tab Lần chạy, cất phiếu lên Drive, báo người duyệt và đề xuất quét lại là của skill tổng / bước 6.
- **Lỗi script (2)**: xử lý như dừng, lý do "validate.py lỗi: <dòng lỗi>". Không tự kiểm tra bằng tay thay script.

Gọi tay: sau khi chạy, hiện cho người duyệt `dong_trang_thai` và một bảng ngắn mỗi loại giá: kết quả, mua vào, bán ra (lấy ở `hien_thi`), giờ cập nhật, đối chiếu, thay đổi so hôm trước. Rồi liệt kê `ly_do_dung`, `canh_bao`, `ghi_chu`. Không gọi bước 3.

## Kiểm tra làm những gì

Chi tiết nằm trong `validate.py`; ngưỡng nằm trong `settings.yaml > kiem_tra`. Tóm tắt để người đọc hiểu kết quả:

| Kiểm tra | Không đạt thì |
|---|---|
| Phiếu bước 1 đúng mẫu | Dừng |
| Đổi được chuỗi số và giờ trên trang | Loại bắt buộc: dừng. Loại khác: bỏ phần đó |
| Giá cập nhật hôm nay (giờ trên trang, đổi về giờ VN) | Loại bắt buộc: chờ thử lại, hết lượt thì dừng. Loại khác: bỏ phần đó |
| Kitco không ghi ngày: lấy ngày theo lúc đọc; trong khung thị trường nghỉ cuối tuần thì coi là chưa cập nhật | Như dòng trên |
| SJC miếng: đối chiếu tiệm khác, **chỉ chiều bán ra**, lệch tối đa 500.000đ/lượng | Dừng |
| Thế giới: Kitco (giữa Bid/Ask) so DOJI. Hai giờ cập nhật cách nhau ≤ 2 tiếng: tối đa 0,3%; xa hơn: tối đa 1,5% | Dừng |
| Số đối chiếu không có / chưa cập nhật hôm nay | Không dừng, ghi chú "không đối chiếu được" |
| Biến động so hôm trước > 3% (bán ra), mọi loại giá | Không dừng, gắn cờ kiểm tra kỹ |
| So hôm trước: chỉ cùng nguồn, lùi tối đa 7 ngày | Không có thì không tính tăng/giảm, ghi chú |
| Mốc đầu tuần (giá cũ nhất từ thứ 2 tuần này), đầu tháng (giá cũ nhất tháng này), chuỗi ngày liên tiếp: chỉ cùng nguồn; hai dòng cách nhau quá 7 ngày thì đứt chuỗi | Không có thì để trống, không dừng |
| Số do người duyệt cung cấp | Không xét giờ trang; lệch đối chiếu chỉ cảnh báo, không dừng |

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| `THIẾU THƯ VIỆN` (mã 2) | Chạy `pip install pyyaml jsonschema` một lần rồi chạy lại. Không cài được thì dừng, báo lỗi. |
| Dừng vì lệch đối chiếu | Không tự chọn số nào đúng. Báo người duyệt cả hai số (có trong `ly_do_dung`) và đề xuất quét lại. |
| Người duyệt đưa số đúng để sửa | Ghi vào `data.json` theo mục "Người duyệt đưa con số để sửa" của skill 1 (`trang: nguoi_duyet_cung_cap`), đặt `kiem_tra` về `null`, rồi chạy lại bước 2. |
| Tab Giá đổi tên cột | `validate.py` báo thiếu cột → sửa `noi_giao.cot_tab_gia` trong settings (người phụ trách), không sửa tay trong lần chạy. |
| Thấy cần một con số mới cho bản tin | Không tự tính. Ghi lại để sửa `validate.py` ở phiên sửa repo (quy tắc 1 CLAUDE.md). |

## Ví dụ và kiểm thử

- `examples/ngay-mau/data.json`: phiếu ngày mẫu sau bước 2 (chưa có tab Giá nên chưa so hôm trước, chưa có mốc).
- `test/data-1408-da-kiem.json`: phiếu 14h08 sau bước 2 với tab Giá giả lập nhiều ngày (có so hôm trước, mốc đầu tuần, đầu tháng, chuỗi 5 ngày giảm).
- `test/kiem_thu_validate.py`: 24 tình huống (giá cũ, hết lượt thử lại, đọc nhầm dòng, đọc nhầm giá bạc, DOJI trễ, Chủ nhật, nửa đêm, thiếu nguồn, chạy đám mây, Sheets lỗi, chữ theo chỉ, mốc đầu tuần/đầu tháng, chuỗi ngày, thứ 2, đổi nguồn…). Chạy `.venv/bin/python test/kiem_thu_validate.py` sau mỗi lần sửa `validate.py` hay ngưỡng.
