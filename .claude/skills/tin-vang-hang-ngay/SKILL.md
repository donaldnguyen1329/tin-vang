---
name: tin-vang-hang-ngay
description: Skill tổng của bản tin vàng hằng ngày. Điều phối cả lần chạy - kiểm máy, đọc tab Lần chạy (hôm nay đã có bản chưa, bản hôm trước đã duyệt chưa), cấp mã lần chạy, gọi lần lượt các bước 1-thu-thap, 2-kiem-tra, 3-viet-ban-tin, 4-viet-kich-ban, 5a-dung-video, 5b-hau-ki, 6-giao-hang, thử lại khi giá chưa cập nhật, dừng và báo khi một bước hỏng, chạy lại từ đúng bước khi người duyệt chọn Sửa. Dùng khi lịch chạy trên máy chạy gọi "Chạy skill tin-vang-hang-ngay", khi người duyệt bảo "chạy bản tin vàng hôm nay", "quét lại", "chạy tiếp", hoặc khi người duyệt trả lời Sửa / Bỏ một bản tin.
---

# Skill tổng: bản tin vàng hằng ngày

## Việc của skill này

Skill tổng **không viết, không kiểm số, không dựng, không giao** gì. Skill tổng chỉ:

1. Quyết định **có chạy hay không** (ngày chạy, hôm nay đã có bản chưa, máy có đủ đồ nghề không).
2. Cấp cho mỗi bước **ngày, mã lần chạy, thư mục làm việc** và các thông tin bước đó cần.
3. Gọi các bước **đúng thứ tự** 1 → 2 → 3 → 4 → 5a → 5b → 6, đọc kết quả trong phiếu của từng bước để đi tiếp, thử lại hay dừng.
4. Ghi **nhật ký lần chạy** `lan-chay.json` sau mỗi bước, để chạy tiếp được khi bị ngắt.
5. Khi người duyệt trả lời **Sửa** hoặc **quét lại**: mở lần chạy mới, chạy lại từ đúng bước.

Mọi chữ, số đi ra cho người đều do bước 6 giao. Skill tổng chỉ nhắn trực tiếp cho người duyệt vài dòng ngắn: hôm nay đã có bản / đã có lần dừng, lần chạy trước bị ngắt, Sheet không đọc được.

Skill tổng **không**:
- làm thay việc của bất kỳ bước nào, kể cả khi bước đó lỗi (quy tắc 2 CLAUDE.md: dừng, báo, đề xuất);
- tự làm bản thứ hai trong ngày khi người duyệt chưa yêu cầu (quy tắc 3);
- hỏi người duyệt giữa lần chạy theo lịch, trừ câu hỏi duyệt cuối cùng của bước 6 (quy tắc 6);
- sửa `CLAUDE.md`, `settings.yaml`, `schemas/` hay bất kỳ SKILL.md nào trong lần chạy.

## Đầu vào

| Tên | Lấy từ đâu |
|---|---|
| Kiểu gọi | Câu lệnh gọi skill (bảng dưới) |
| `config/settings.yaml` | `lich_chay`, `thu_lai_gia_chua_cap_nhat`, `noi_giao` (ID Sheet, Drive), `video` |
| Tab **Lần chạy** trên Sheet | `noi_giao.sheet_id`, `sheet_tab_lan_chay` (cột: `6-giao-hang/references/cot-tab-lan-chay.md`) |
| `lan-chay.json` của lần chạy trước | khi chạy tiếp, làm lại |

| Kiểu gọi | Câu lệnh | Ai gọi |
|---|---|---|
| `lich` | "Chạy skill tin-vang-hang-ngay" | lịch 8h00 Thứ 2 – Thứ 6 trên máy chạy |
| `tay` | "chạy bản tin vàng hôm nay" | Người duyệt, khi không có bản nào hôm nay |
| `lam_lai` | Người duyệt chọn Sửa, hoặc đồng ý "quét lại" / "chạy tiếp" sau khi dừng | trong cuộc chat của lần chạy trước |
| `chay_thu` | "chạy thử bản tin vàng" | Người duyệt; giao vào Drive, Sheet có chữ "(THỬ)", mã `<ngay>-thu` |

## Đầu ra

- `<thu_muc_ghi>/lan-chay.json`: nhật ký lần chạy (mẫu `schemas/lan-chay.schema.json`). Bước 6 cất lên Drive cùng các phiếu khác. File này cũng là **dấu "đang chạy"**: lần chạy chưa có `ket_thuc` là lần chạy đang dở.
- Mọi phiếu và giao hàng còn lại (kể cả dòng tab Lần chạy) là của các bước con.

Các ô của `lan-chay.json`:

| Ô | Nội dung |
|---|---|
| `ngay`, `ma_lan_chay`, `kieu_goi`, `may` | `may`: tên máy chạy (máy chạy) |
| `bat_dau` | giờ bắt đầu, có múi giờ |
| `loai_ban` | `dau_tien` / `lam_lai` (mục 3) |
| `lam_lai_tu` | `null`, hoặc `{ma_lan_chay, ly_do, chay_tu_buoc}` |
| `cac_buoc[]` | mỗi bước: `buoc`, `bat_dau`, `ket_thuc`, `ket_qua` (chép ô `ket_qua` / mã thoát của bước), `dong_trang_thai`, `lan` (số lần gọi) |
| `lan_quet` | số lần đã gọi bước 1 |
| `dung_o_buoc`, `ly_do_dung` | `null` nếu chạy hết |
| `nhac_chua_duyet` | các bản của ngày chạy trước chưa có lựa chọn duyệt: mã, ngày, title |
| `ket_thuc`, `ket_qua` | `da_giao` / `da_bao_loi` / `khong_chay` (kèm lý do) |

## Quy trình

Múi giờ luôn Asia/Ho_Chi_Minh (quy tắc 7). Sau **mỗi** mục dưới đây, ghi lại `lan-chay.json` (từ mục 3 trở đi, khi đã có thư mục). Phiên làm việc dài, nếu Claude không còn nhớ đang ở đâu thì đọc `lan-chay.json` để biết bước nào đã xong.

Lệnh code (`T` = `.venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py`; mọi lệnh in `KHOA=giá_trị`; mã thoát 0 = đạt/chạy, 1 = không, 2 = lỗi script):

| Mục | Lệnh |
|---|---|
| 1 | `T kiem-may` → `KET_QUA=dat` / `thieu` + `LY_DO` |
| 2 | chép toàn bộ tab Lần chạy (mọi dòng, giữ nguyên ô) vào `lan-chay/<ngay>/tab-lan-chay.json` (một danh sách dòng), rồi `T xet-sheet --kieu <kiểu gọi> --hang <file đó>` → `KET_QUA=chay` / `khong_chay`, `NHAN` (câu nhắn người duyệt, nếu có), `LOAI_BAN`, `JSON` (có `nhac_chua_duyet`). Mục 0 cũng nằm trong lệnh này |
| 3 | `T nhat-ky mo --kieu <kiểu> --hang <file>` (làm lại thêm `--lam-lai-tu <mã cũ> --ly-do "<lý do người duyệt>" --tu-buoc <N>`) → `MA_LAN_CHAY`, `THU_MUC`, `LOAI_BAN`. Lệnh xét lại mục 2 trước khi mở, nên không bao giờ mở 2 lần chạy cùng lúc |
| 4–6 | trước mỗi bước `T nhat-ky bat-dau-buoc --thu-muc <thu_muc_ghi> --buoc <1…6>` (bước 1 in `LAN_QUET`); sau bước `T nhat-ky xong-buoc --thu-muc <thu_muc_ghi> --buoc <N>` (bước 2 thêm `--ma-thoat <mã của validate.py>`) → `DI_TIEP=tiep` / `thu_lai` (kèm `CHO_PHUT`; code đã đổi tên `data.json` thành `data-lan<n>.json`) / `dung` (kèm `LY_DO`) |
| 7 | `T nhat-ky dung --thu-muc <thu_muc_ghi> --buoc <N>` (lý do tự chép từ phiếu; bước 0 thì thêm `--ly-do "Thiếu …"`) |
| cuối | `T nhat-ky ket-thuc --thu-muc <thu_muc_ghi>` (đọc `giao-hang.json`; bước 6 hỏng thì `--ket-qua giao_loi`) → `TONG_PHUT` |
| 8 | sau `nhat-ky mo`: `T chep-phieu --tu <thu_muc cũ> --den <thu_muc mới> --tu-buoc <N>` (chạy tiếp: `--tu-buoc tiep`) → `CHAY_TU_BUOC`, `TON_HEYGEN=co` khi phải dựng lại 5a, `CAN_TAI_CLIP` khi thiếu clip |

### 0. Có chạy hôm nay không

- `lich`: hôm nay không nằm trong `lich_chay.ngay_chay` (hiện Thứ 2 – Thứ 6) thì kết thúc, không nhắn gì. Gọi tay thì chạy mọi ngày (cuối tuần bước 2 sẽ dừng vì giá thế giới chưa cập nhật; người duyệt biết vậy).

### 1. Kiểm máy (code)

```bash
.venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py kiem-may
```

Code kiểm: Python + PyYAML + jsonschema; Node, Playwright + Chromium, FFmpeg, font của bộ dựng đang dùng (`video.hau_ki.bo_dung`); `settings.yaml` đọc được, không còn `CHƯA CÓ` ở ID Sheet, Drive, HeyGen. Claude kiểm thêm phần code không kiểm được: có trình duyệt để đọc giá; công cụ Google Sheets, Drive, Docs, HeyGen trả lời (một lệnh đọc nhẹ mỗi cái).

Thiếu thứ gì thì **dừng trước khi gửi HeyGen** để khỏi mất lượt:
- Đã đọc được Sheet: làm tiếp mục 2–3 (cấp mã, thư mục), rồi gọi bước 6 giao báo lỗi `Dừng ở bước 0 · Chuẩn bị`, lý do ghi rõ thiếu gì.
- Sheet không đọc được: nhắn thẳng người duyệt (bước 6 cũng không ghi được Sheet), không mở dòng.

Chi tiết từng thứ và cách cài: `references/lich-chay.md`.

### 2. Xem hôm nay đã có gì

**a. Lần chạy dở trên máy.** Đọc các `lan-chay.json` trong `<repo>/<lich_chay.thu_muc_lan_chay>/<ngay>/`. Có lần chạy chưa có `ket_thuc`:
- bắt đầu chưa quá `lich_chay.dang_chay_qua_phut` phút → đang chạy thật: không mở lần mới; `lich` thì kết thúc không nhắn, gọi tay thì báo "lần chạy <mã> đang ở bước <N>";
- đã quá số phút đó → bị ngắt (máy ngủ, gập máy, app đóng): không tự chạy; nhắn người duyệt "Lần chạy <mã> bị ngắt ở bước <N>", đề xuất "chạy tiếp". Người duyệt đồng ý thì chạy theo mục 8.

**b. Tab Lần chạy.** Đọc toàn bộ tab. Công cụ không trả lời thì thử lại 1 lần; vẫn không được thì dừng, nhắn người duyệt "không đọc được Sheet Nhật ký", không chạy (không đọc được thì không biết hôm nay đã có bản chưa).

| Hôm nay trên Sheet đã có | `lich` / `tay` | `lam_lai` |
|---|---|---|
| Không có dòng nào | chạy | chạy |
| Dòng "Đã giao" | không chạy; nhắn 1 dòng "Hôm nay đã có bản <mã>, giao lúc <giờ>" | chạy |
| Chỉ có dòng "Dừng ở bước N" / "Giao lỗi" | không tự chạy lại (quy tắc 2: chỉ chạy lại khi người duyệt đồng ý); nhắn 1 dòng nhắc lần dừng đó | chạy |

**c. Bản chưa duyệt.** Xét **ngày chạy gần nhất trước hôm nay**: bản cuối cùng được giao ("Đã giao") mà cột Duyệt còn trống → ghi vào `nhac_chua_duyet`. Bước 6 đưa vào đầu tin nhắn hôm nay (mẫu ở `6-giao-hang/references/tin-nhan-giao.md`). Không hỏi riêng lúc đầu lần chạy.

### 3. Cấp mã, mở thư mục, mở dòng Sheet

- `ngay` = hôm nay, `YYYY-MM-DD`.
- `ma_lan_chay` = `<ngay>-<NN>`, NN = (số lớn nhất trong các mã hôm nay, xét cả tab Lần chạy và các thư mục trong `lan-chay/<ngay>/`) + 1, hai chữ số (`2026-12-08-01`, bản sau `-02`). Xét cả thư mục để lần chạy dừng mà chưa kịp ghi Sheet không bị trùng mã. `chay_thu`: `<ngay>-thu`.
- `thu_muc_ghi` = `<repo>/<lich_chay.thu_muc_lan_chay>/<ngay>/<ma_lan_chay>/`. Tạo mới; không bao giờ dùng lại thư mục của mã khác. Ghi ngay `lan-chay.json` (dấu "đang chạy").
- `loai_ban`:
  - `dau_tien` khi hôm nay **chưa có dòng "Đã giao"** (lần đầu, hoặc quét lại sau một lần dừng chưa ra video);
  - `lam_lai` khi hôm nay đã có dòng "Đã giao" (người duyệt chọn Sửa / Bỏ rồi yêu cầu làm lại).
  Lý do: tỷ lệ đạt (quy tắc 5) đo chất lượng **video đầu tiên được giao** trong ngày; lần dừng không có video nên không tính.

### 4. Bước 1 + 2, thử lại khi giá chưa cập nhật

```
lan_quet = 1
lặp:
  gọi 1-thu-thap   (ngay, ma_lan_chay, lan_quet, che_do = hang_ngay, thu_muc_ghi)
  gọi 2-kiem-tra   (thu_muc_ghi)   → đọc mã thoát của validate.py
  0  (đạt)          → sang mục 5
  10 (chờ thử lại)  → đổi tên data.json thành data-lan<lan_quet>.json (xong-buoc tự làm);
                      chờ thu_lai_gia_chua_cap_nhat.cach_nhau_phut phút;
                      lan_quet + 1; lặp lại
  20 (dừng) / 2     → dừng ở bước 2 (mục 7)
```

- Không tự giới hạn số lần: `validate.py` tự đổi thành dừng khi `lan_quet` vượt `so_lan`. Với settings hiện tại: 8h00, 8h10, 8h20, 8h30.
- Chờ bằng lệnh `sleep` trong máy (mỗi lệnh tối đa 10 phút). Không gọi công cụ nào khác trong lúc chờ.
- Bước 1 không bao giờ tự dừng; chỉ bước 2 quyết.

### 5. Bước 3 → 5b

Gọi lần lượt, mỗi bước với `thu_muc_ghi` (và `ngay`, `ma_lan_chay`, `che_do = hang_ngay`). Sau mỗi bước, đọc ô `ket_qua` trong phiếu của bước đó:

| Bước | Phiếu | Đi tiếp khi | Không đạt thì |
|---|---|---|---|
| 3-viet-ban-tin | `ban-tin.json` | `da_viet` | dừng ở bước 3 |
| 4-viet-kich-ban | `kich-ban.json` | `da_viet` | dừng ở bước 4 |
| 5a-dung-video | `nguoi-dan.json` | `da_dung` | dừng ở bước 5a |
| 5b-hau-ki | `video.json` | `da_dung` | dừng ở bước 5b |

- Mỗi bước tự thử lại theo SKILL.md của nó (bước 3, 4 tự sửa tối đa 3 lần; 5a thử lại HeyGen 1 lần; 5b dựng lại tối đa 3 lần). Skill tổng **không gọi lại** một bước đã báo không đạt.
- Lần chạy theo lịch: bước 5a **không hỏi** trước khi gửi HeyGen (việc hỏi chỉ dành cho gọi tay). Làm lại có chạy 5a thì hỏi người duyệt trước (mục 8).
- 5a dựng xong nhưng không tải được clip về (mạng chập chờn): 5a vẫn ghi `da_dung` kèm link; 5b tải lại từ link. 5b cũng không tải được thì dừng ở bước 5b; clip vẫn nằm trên HeyGen để "chạy tiếp" từ 5b, không tốn lượt mới.
- Quá `gio_giao_muc_tieu` (9h00) vẫn làm tiếp; bước 6 tự ghi "Giao trễ".

### 6. Bước 6 giao đủ

Gọi `6-giao-hang` với: `thu_muc_ghi`, `ma_lan_chay`, `bat_dau`, `loai_ban`, `lam_lai_tu`, `nhac_chua_duyet`, và **đường dẫn bản gốc** `<thu_muc_ghi>/video.mp4` (người duyệt đăng bằng bản gốc trên máy).

Bước 6 hỏi duyệt là việc cuối cùng. Ghi `lan-chay.json`: `ket_qua` theo `giao-hang.json`.

### 7. Dừng giữa chừng

Khi một bước dừng (mục 1, 4, 5):

1. Ghi `dung_o_buoc`, `ly_do_dung` (chép nguyên `ly_do_dung` / `dong_trang_thai` của phiếu bước đó) vào `lan-chay.json`.
2. **Không gọi các bước sau.**
3. Gọi `6-giao-hang` kiểu giao báo lỗi, kèm `dung_o_buoc`. Bước 6 cất phiếu lên Drive, ghi dòng Sheet "Dừng ở bước N", nhắn người duyệt lý do + đề xuất quét lại.
4. Bước 6 cũng hỏng → nhắn thẳng người duyệt bước nào dừng, vì sao, và bước 6 không giao được.

Chạy lại chỉ khi người duyệt đồng ý (quy tắc 2), theo mục 8.

### 8. Người duyệt trả lời: Sửa, Bỏ, quét lại, chạy tiếp

Câu trả lời đến trong cuộc chat của lần chạy (có thể nhiều giờ sau). Bước 6 ghi lựa chọn lên Sheet trước. Sau đó:

- **OK**: xong.
- **Bỏ**: không làm gì thêm, trừ khi người duyệt yêu cầu làm lại.
- **Sửa**, **quét lại** (sau dừng), **chạy tiếp** (sau khi bị ngắt hoặc dừng ở 5b vì không tải được clip): mở **lần chạy mới** (mục 3: mã mới, thư mục mới, dòng mới), chạy từ đúng bước theo `references/lam-lai.md`. Tóm tắt:

| Người duyệt nói | Chạy từ | Tốn HeyGen |
|---|---|---|
| Sửa chữ, hình, bảng giá, hiệu ứng | 5b | không |
| Sửa giọng, khẩu hình, đọc sai từ | (4 nếu thêm luật đọc ở phiên sửa repo) → 5a → 5b | **có, hỏi người duyệt trước khi gửi** |
| Sửa title, insight, câu chữ | 3 | có (vì lời đổi nên dựng lại 5a) — hỏi trước |
| Sửa con số | Người duyệt đưa số đúng → ghi `data.json` (nguồn "người duyệt cung cấp") → 2 | có — hỏi trước |
| Quét lại sau khi dừng | 1 | có |
| Chạy tiếp lần bị ngắt / dừng ở 5b | bước đầu tiên chưa xong trong `lan-chay.json` cũ | chỉ khi bước đó là 5a |

Phiếu của các bước **trước** bước chạy lại được chép từ thư mục lần chạy cũ trên máy. Không sửa phiếu cũ. Lần chạy cũ bị ngắt thì ghi `ket_thuc` + `ket_qua: bi_ngat` vào `lan-chay.json` cũ để nó không còn là dấu "đang chạy".

Câu trả lời mơ hồ (không rõ sửa gì): hỏi lại đúng một câu, theo bước 6.

## Lịch chạy

Mỗi bản cài chạy trên **máy tính của người cài** (Claude Code trong app Claude, trình duyệt trong app đọc đủ 5 trang), dùng tài khoản trong `config/tai-khoan.yaml`. Không có lịch nào trên đám mây.

- Giờ và ngày: `lich_chay.gio_chay`, `lich_chay.ngay_chay` (mặc định 8h00, Thứ 2 – Thứ 6; mỗi người đặt lại trong `tai-khoan.yaml` và lịch trong app). Cách cài: `references/lich-chay.md`, `SETUP.md`.
- Máy phải bật và app Claude phải mở lúc tới giờ. Máy tắt / gập / ngủ → hôm đó lịch không chạy (hoặc chạy bù khi mở máy), không có tin nhắn nào. Người duyệt mở máy, gõ "chạy bản tin vàng hôm nay" (kiểu `tay`); quá `gio_giao_muc_tieu` thì bước 6 ghi "Giao trễ".
- Hai máy cùng chạy lịch thì phải dùng 2 Sheet, 2 thư mục Drive riêng; dùng chung một Sheet sẽ làm hai máy chặn nhau (quy tắc 3).

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| Máy ngủ / gập / tắt giữa lần chạy | `lan-chay.json` không có `ket_thuc`. Lần gọi sau thấy quá hạn → báo người duyệt, đề xuất "chạy tiếp" (mục 2, 8) |
| Người duyệt gọi tay đúng lúc lịch đang chạy | Thấy `lan-chay.json` đang dở chưa quá hạn → không mở lần mới (mục 2a) |
| Máy thức muộn, lịch chạy bù sau 9h | Chạy bình thường, bước 6 ghi "Giao trễ" |
| Bước con báo lỗi của chính script (mã 2) | Xử lý như bước đó dừng; lý do "script lỗi: <dòng lỗi>" |
| Phiếu một bước không có / không đọc được | Dừng ở bước đó, lý do "không có phiếu <tên>" |
| HeyGen hết lượt | 5a ghi `khong_dung`; dừng ở 5a, bước 6 báo người duyệt nạp |
| Câu hỏi duyệt không hiện bảng chọn | Bước 6 hỏi bằng chữ; người duyệt gõ "OK" / "Sửa: …" / "Bỏ: …" |
| Người duyệt gọi khi đang có lần chạy dở | Không mở lần mới; báo lần chạy dở đang ở bước nào |

## Ví dụ và kiểm thử

- `examples/ngay-mau/lan-chay.json`: nhật ký mẫu ngày 04-12 (thử lại 1 lần ở bước 2, giao trễ).
- Code `tong.py` (phiên B cài repo, 07-12): `kiem-may`, `ma-lan-chay` (cấp mã từ các dòng tab Lần chạy đã chép), `xet-sheet` (bảng mục 2: chạy / không chạy / nhắn gì), `nhat-ky` (mo, bat-dau-buoc, xong-buoc, dung, ket-thuc, kiem), `chep-phieu` (chép phiếu từ lần chạy cũ khi làm lại). Mẫu nhật ký: `schemas/lan-chay.schema.json`.
- `test/kiem_thu_tong.py` (47 tình huống, `.venv/bin/python test/kiem_thu_tong.py`): các tình huống của mục 2 và 3 (không dòng, đã giao, đang chạy, quá hạn, dừng, làm lại), cấp mã (cả khi thư mục có mã mà Sheet chưa có), `loai_ban`, ngày không chạy, nhắc bản chưa duyệt qua cuối tuần (Thứ 2 nhắc bản Thứ 6).
