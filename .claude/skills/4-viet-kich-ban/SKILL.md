---
name: 4-viet-kich-ban
description: Bước 4 của bản tin vàng hằng ngày. Từ ban-tin.json (bước 3 đã viết), chia lời bản tin thành các cảnh theo một định dạng video (bản đầu: dọc 9:16, 45–90 giây tùy nội dung), gắn kiểu cảnh, tư liệu hình và chữ trên màn hình, đổi lời sang dạng đọc cho giọng máy, ước tính thời lượng; ghi ra kich-ban.json. Dùng khi skill tin-vang-hang-ngay gọi bước 4, khi người duyệt gọi tay ("viết thử kịch bản", "chạy bước 4"), hoặc khi người duyệt muốn thêm định dạng video, kiểu cảnh hay ref dựng hình mới.
---

# Bước 4: Viết kịch bản chia cảnh

## Việc của bước này

Bước 3 quyết **nói gì**. Bước 4 quyết **trông thế nào và đọc thế nào**:

1. Chia lời bản tin thành cảnh theo một **định dạng** (file trong `references/dinh-dang/`).
2. Mỗi cảnh: chọn **kiểu cảnh** (trong `references/kieu-canh.md`), **tư liệu** (người dẫn, nền, ảnh, icon) và **chữ trên màn hình**.
3. Đổi lời sang **lời đọc** cho giọng máy ("04/12" → "bốn tháng mười hai") bằng code, theo luật trong `references/cach-doc-so.md`.
4. Ước tính thời lượng từ lời đọc thật.

Kịch bản **không gắn với công cụ dựng video**. Tư liệu ghi bằng **mã tư liệu** (vd `nguoi_dan_xuong`, `nen_toi`); mã nào ứng với avatar, nền, ảnh nào trên HeyGen (hay công cụ khác sau này) là việc của bước 5, ghi ở `settings.yaml`.

Bước 4 **không**:
- đổi lời, thêm bớt câu, đổi thứ tự nhịp hay sửa bất kỳ con số nào của bản tin (quy tắc 1 CLAUDE.md). Lời trên màn hình và lời đọc đều đi ra từ `cac_nhip[].loi` của `ban-tin.json`;
- tự viết lời đọc: lời đọc do `kiem_kich_ban.py` sinh ra theo luật cố định;
- đọc `data.json` hay tìm số mới (việc của bước 1–3);
- gọi HeyGen, chọn ID avatar, giọng, template (việc của bước 5);
- ghi Sheet, Doc hay gửi chat (việc của bước 6).

## Đầu vào

| Tên | Lấy từ đâu | Gọi tay thì |
|---|---|---|
| `<thu_muc_ghi>/ban-tin.json` | bước 3 giao, `ket_qua = da_viet` | file người duyệt chỉ, hoặc `examples/ngay-mau/ban-tin.json` |
| định dạng dùng hôm nay | `settings.yaml > video.dinh_dang` (bản đầu `doc-9x16`; ô này thêm ở phiên skill 5, chưa có thì dùng `doc-9x16`) | như lần chạy thật, hoặc định dạng người duyệt chỉ |
| `references/dinh-dang/<ma>.md` | cùng thư mục skill | như lần chạy thật |
| `references/kieu-canh.md`, `references/cach-doc-so.md` | cùng thư mục skill | như lần chạy thật |
| `van-mau.md` | cùng thư mục skill | như lần chạy thật |

Chỉ dùng các phần sau của `ban-tin.json`: `ngay`, `ma_lan_chay`, `ket_qua`, `title`, `insight`, `cac_nhip[]`, `loi_ban_tin`, `bang_gia`, `dong_nguon`, `can_duyet`.

## Đầu ra

Một file `<thu_muc_ghi>/kich-ban.json`, đúng mẫu `schemas/kich-ban.schema.json`. Giao cho bước 5 (dựng video) và bước 6 (Google Doc).

| Ô | Nội dung |
|---|---|
| `ngay`, `ma_lan_chay`, `viet_luc` | chép từ `ban-tin.json`; giờ viết có múi giờ |
| `ket_qua` | `da_viet`, hoặc `khong_viet` khi bản tin không phải `da_viet` hoặc kiểm không đạt sau 3 lần |
| `dong_trang_thai` | một dòng ngắn cho tab Lần chạy, vd `Đã viết · dọc 9:16 · 6 cảnh · ~56 giây` |
| `dinh_dang` | mã định dạng, khung hình, khoảng thời lượng |
| `title`, `caption` | title chép nguyên; caption = title + dòng nguồn (để người duyệt dán khi đăng) |
| `canh[]` | các cảnh theo thứ tự (xem dưới) |
| `bang_gia` | chép nguyên `bang_gia` của bản tin, thêm `mui_ten` (tăng/giảm/đứng) cho từng ô thay đổi |
| `dong_nguon` | chép nguyên |
| `tong_am_tiet`, `tong_giay_uoc_tinh` | code tính |
| `can_duyet` | chép từ bản tin, thêm điểm của bước 4 |
| `tu_kiem` | kết quả bảng kiểm mục 6 |

Mỗi cảnh trong `canh[]`:

| Ô | Nội dung |
|---|---|
| `so_thu_tu`, `ma_nhip` | cảnh thứ mấy, ứng với nhịp nào của bản tin |
| `kieu_canh` | mã trong `kieu-canh.md` |
| `tu_lieu[]` | mỗi mục: vai trò (`nguoi_dan`, `nen`, `anh`, `icon`) + mã tư liệu |
| `chu_man_hinh[]` | mỗi mục: vị trí (`tren`, `giua`, `duoi`), nội dung, `lay_tu` (chữ này lấy từ ô nào của bản tin) |
| `hien_bang_gia` | `true` nếu cảnh hiện bảng giá |
| `loi_hien_thi` | chép nguyên `loi` của nhịp (phụ đề, Google Doc) |
| `loi_doc` | code sinh từ `loi_hien_thi`; bước 5 đưa cho giọng máy đọc |
| `am_tiet`, `giay_uoc_tinh` | code tính |

## Quy trình

### 1. Kiểm đầu vào

- `ban-tin.json` có `ket_qua` khác `da_viet`: ghi `kich-ban.json` với `ket_qua: khong_viet`, lý do vào `dong_trang_thai`, rồi dừng.
- Đọc file định dạng, `kieu-canh.md`, `cach-doc-so.md`, `van-mau.md` trước khi viết.

### 2. Ráp cảnh theo định dạng

File định dạng có bảng "nhịp → cảnh": mỗi nhịp của bản tin thành cảnh nào, kiểu cảnh nào, tư liệu nào, chữ trên màn hình lấy ở đâu. Làm đúng bảng đó; không thêm cảnh không có lời, không gộp hai nhịp nếu định dạng không cho.

### 3. Chữ trên màn hình

Theo luật của định dạng. `lay_tu` là đường dẫn tới ô trong `ban-tin.json`, vd `title`, `cac_nhip[insight].loi`, `bang_gia[sjc_mieng].gio_cap_nhat`, `dong_nguon` (trong `[...]` là `ma` của nhịp hoặc dòng bảng giá). Nhãn cố định của định dạng ghi `lay_tu: ["nhan_co_dinh"]`. Nhiều mẩu trên một dòng cách nhau bằng ` · `; mỗi mẩu phải nằm nguyên trong một ô của `lay_tu`.

Luật chung (mọi định dạng):
- Chữ có con số phải **chép nguyên chuỗi** từ bản tin (title, `loi`, `bang_gia`, `dong_nguon`), ghi ô gốc vào `lay_tu`. Được viết hoa, được cắt bớt chữ ở đầu/cuối cụm; không sửa giữa cụm, không đổi cách viết số.
- Chữ không có số (nhãn cố định như "Góc nhìn HuyK") lấy trong file định dạng.
- Cảnh nào có giá thì màn hình phải có **giờ chốt và nguồn** của giá đó (bảng giá có sẵn cột nguồn · giờ; cảnh khác thêm chữ nhỏ ở `duoi` chép từ `bang_gia`).
- Cảnh có tin chính sách ("Theo <tên báo>, …" ở nhịp 4) thì dòng `duoi` hiện tên báo đó (quy định A1: tin phải có nguồn).
- Mũi tên tăng/giảm lấy theo chữ "tăng"/"giảm"/"đứng giá" trong ô thay đổi; code gắn, Claude không tự đoán.
- Không chữ quảng cáo, không giá bán HuyK, không từ cấm (`3-viet-ban-tin/references/quy-tac-viet.md`).

### 4. Chọn tư liệu

Theo bảng trong file định dạng và `kieu-canh.md`. Chỉ dùng mã tư liệu đã có trong `kieu-canh.md`. Muốn dùng tư liệu mới (cảnh xưởng mới, ảnh mới) thì thêm mã vào `kieu-canh.md` ở phiên sửa repo, và thêm ID tương ứng vào `settings.yaml` cho bước 5.

### 5. Lời đọc và thời lượng (code)

Ghi `kich-ban.json` (để trống `loi_doc`, `am_tiet`, `giay_uoc_tinh`, `tong_*`), rồi chạy từ thư mục gốc repo:

```bash
.venv/bin/python .claude/skills/4-viet-kich-ban/kiem_kich_ban.py --kich-ban <thu_muc_ghi>/kich-ban.json --ban-tin <thu_muc_ghi>/ban-tin.json --dien
```

`--dien`: code sinh `loi_doc` từ `loi_hien_thi` theo `cach-doc-so.md`, đếm âm tiết, tính giây, gắn mũi tên bảng giá, rồi kiểm cả phiếu.

Thời lượng ngoài khoảng của định dạng (bản đầu 45–90 giây): **không sửa lời**, chỉ ghi lưu ý vào `can_duyet` kèm số giây. Bước 4 không có quyền rút lời.

### 6. Tự kiểm rồi ghi phiếu

Mã thoát `0` đạt, `1` không đạt (in danh sách lỗi), `2` lỗi của chính script. Không đạt thì sửa theo từng dòng lỗi rồi chạy lại; tối đa 3 lần, vẫn không đạt thì `ket_qua: khong_viet` (skill tổng xử lý như lỗi, quy tắc 2 CLAUDE.md). Dòng "LƯU Ý" không chặn, ghi vào `can_duyet`.

Bảng kiểm (code kiểm phần đo được, Claude tự kiểm phần còn lại, ghi vào `tu_kiem`):

1. Mỗi cảnh `loi_hien_thi` đúng từng chữ với `loi` của nhịp; ghép các cảnh ra đúng `loi_ban_tin`; đủ nhịp, đúng thứ tự?
2. `loi_doc` đúng bằng kết quả code sinh từ `loi_hien_thi`; không còn chữ số, ký hiệu `/`, `%`, ngoặc?
3. Mọi con số trên màn hình là chuỗi chép nguyên từ ô ghi trong `lay_tu`?
4. Cảnh có giá thì có nguồn và giờ chốt trên màn hình; cảnh có tin chính sách thì có tên báo?
5. `bang_gia` đúng từng chữ với bản tin, đủ các hãng, ngang nhau (cùng cỡ chữ, không tô đậm hãng nào)?
6. Kiểu cảnh và mã tư liệu có trong `kieu-canh.md`; đúng bảng của định dạng?
7. Không từ cấm, không chữ quảng cáo HuyK trên màn hình?
8. Thời lượng ước tính trong khoảng của định dạng (chỉ lưu ý)?

Gọi tay (`chay_thu`) thì hiện cho người duyệt bảng: cảnh, kiểu cảnh, tư liệu, chữ trên màn hình, lời đọc, giây; rồi tổng thời lượng và `can_duyet`. Không gọi bước 5.

## Thêm định dạng, kiểu cảnh, ref mới

Đây là chỗ người duyệt chỉnh khi học được cách dựng mới. Làm ở phiên sửa repo, không làm trong lần chạy hằng ngày (quy tắc 6 CLAUDE.md).

| Muốn | Làm |
|---|---|
| Định dạng mới (vd ngang 16:9 cho YouTube, bản 30 giây) | Chép `references/dinh-dang/doc-9x16.md` thành file mới, sửa khung hình, thời lượng, bảng nhịp → cảnh. Đổi `settings.yaml > video.dinh_dang` nếu muốn dùng hằng ngày |
| Kiểu cảnh mới | Thêm 1 dòng vào `kieu-canh.md`: mã, mô tả, dùng cho nhịp nào, chữ gì trên màn hình |
| Tư liệu mới (avatar, nền, clip xưởng, logo) | Thêm mã vào `kieu-canh.md` mục Tư liệu; thêm ID trên công cụ vào `settings.yaml` |
| Ghi chép từ ref mới | Thêm vào `references/ref-dung-hinh.md`: link, học được gì, áp vào định dạng / kiểu cảnh nào |
| Giọng máy đọc sai một từ | Thêm 1 dòng vào bảng thay chữ của `cach-doc-so.md`, chạy lại kiểm thử |

Đổi mẫu phiếu thì cập nhật schema, `examples/ngay-mau/kich-ban.json` và skill 5, 6 (CLAUDE.md, mục Khi sửa repo).

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| Bản tin có nhịp mà định dạng không có cảnh tương ứng | `khong_viet`, lý do "định dạng <ma> thiếu cảnh cho nhịp <ma_nhip>"; sửa file định dạng ở phiên sửa repo |
| Thiếu một hãng trong `bang_gia` (bước 2 bỏ) | Bảng giá chỉ hiện các hãng có; không ghi "thiếu" trên màn hình |
| Code không đổi được một cụm sang lời đọc | Lỗi, in cụm đó. Thêm luật vào `cach-doc-so.md` ở phiên sửa repo; không tự viết lời đọc bằng tay |
| Thời lượng vượt khoảng | Lưu ý trong `can_duyet`; không rút lời |
| Người duyệt chọn Sửa vì hình / chữ màn hình | Làm lại bước 4 (và 5) với lý do của người duyệt; không chạy lại bước 1–3 |

## Ví dụ và kiểm thử

- `van-mau.md`: kịch bản mẫu 6 cảnh từ bản tin 14h08, có lời đọc, ~70 giây.
- `examples/ngay-mau/kich-ban.json`: phiếu mẫu ngày 04-12 (insight chênh lệch), ~52 giây.
- `test/kich-ban-1408.json`: phiếu 14h08 (insight chuỗi ngày, có bảng giá tăng/giảm).
- `test/kiem_thu_kich_ban.py`: luật đọc số và các tình huống sai cho `kiem_kich_ban.py`. Chạy `.venv/bin/python test/kiem_thu_kich_ban.py` sau mỗi lần sửa code, `cach-doc-so.md`, `kieu-canh.md` hay file định dạng.
- Xem thử lời đọc của một câu: `.venv/bin/python .claude/skills/4-viet-kich-ban/kiem_kich_ban.py --doc "câu cần thử"`.
