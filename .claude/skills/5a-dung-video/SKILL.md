---
name: 5a-dung-video
description: Bước 5a của bản tin vàng hằng ngày. Từ kich-ban.json (bước 4 đã viết), dựng clip người dẫn trên HeyGen: avatar đọc lời đọc của 6 cảnh trên nền của look, khung dọc theo định dạng, không phụ đề, không hiệu ứng; lấy mốc giây từng cảnh; ghi ra nguoi-dan.json và file clip để bước 5b hậu kỳ. Dùng khi skill tin-vang-hang-ngay gọi bước 5a, khi người duyệt gọi tay ("dựng thử video", "chạy bước 5a"), hoặc khi đổi avatar, giọng, công cụ dựng người dẫn.
---

# Bước 5a: Dựng clip người dẫn

## Việc của bước này

Video bản tin có 2 lớp. Bước 5a làm **lớp A**: người dẫn nói hết lời bản tin. Bước 5b làm **lớp B**: phụ đề, bảng giá, mũi tên, chữ số lớn, nhạc nền.

Bước 5a làm 4 việc:

1. Ghép lời đọc (`loi_doc`) của các cảnh thành một bài đọc, đúng thứ tự cảnh.
2. Gửi bài đọc cho HeyGen dựng **một clip liền**: avatar, giọng, khung hình lấy theo `settings.yaml` và định dạng của kịch bản.
3. Chờ HeyGen dựng xong, tải clip và file phụ đề rời (.srt) về thư mục làm việc.
4. Tính **mốc giây bắt đầu, kết thúc của từng cảnh** trong clip, ghi phiếu `nguoi-dan.json` cho bước 5b.

Bước 5a **không**:
- sửa, thêm, bớt bất kỳ chữ nào của lời đọc. Lời đọc do bước 4 sinh và đã kiểm (quy tắc 1 CLAUDE.md);
- in phụ đề lên hình. Phụ đề của HeyGen hiện chữ đọc ("một trăm ba mươi bảy phẩy năm") chứ không hiện chữ số, nên phụ đề do bước 5b làm từ `loi_hien_thi`;
- thêm chữ, bảng giá, ảnh, mũi tên, nhạc (việc của bước 5b);
- đổi avatar, giọng hay nền khác với `settings.yaml`;
- ghi Sheet, Doc hay gửi chat (việc của bước 6).

## Đầu vào

| Tên | Lấy từ đâu | Gọi tay thì |
|---|---|---|
| `<thu_muc_ghi>/kich-ban.json` | bước 4 giao, `ket_qua = da_viet` | file người duyệt chỉ, hoặc `examples/ngay-mau/kich-ban.json` |
| `config/settings.yaml > video` | repo: công cụ, look avatar, giọng, định dạng | như lần chạy thật |
| `references/heygen.md` | cùng thư mục skill: cách gọi HeyGen, tham số, lỗi hay gặp | như lần chạy thật |

Chỉ dùng các phần sau của `kich-ban.json`: `ngay`, `ma_lan_chay`, `ket_qua`, `dinh_dang`, `title`, `canh[].so_thu_tu`, `canh[].ma_nhip`, `canh[].tu_lieu` (vai trò `nguoi_dan`), `canh[].loi_doc`, `canh[].giay_uoc_tinh`, `tong_giay_uoc_tinh`.

## Đầu ra

Trong `<thu_muc_ghi>/`:

- `nguoi-dan.mp4`: clip người dẫn, khung dọc, không phụ đề, không hiệu ứng.
- `nguoi-dan.srt`: file phụ đề rời HeyGen trả kèm (chữ đọc, có mốc giờ). Chỉ dùng để tính mốc cảnh, **không** dùng làm phụ đề hiển thị.
- `nguoi-dan.json`: phiếu kết quả, đúng mẫu `schemas/nguoi-dan.schema.json`. Giao cho bước 5b (hậu kỳ) và bước 6 (tab Lần chạy, Drive).

| Ô | Nội dung |
|---|---|
| `ngay`, `ma_lan_chay` | chép từ `kich-ban.json` |
| `dung_luc` | lúc gửi HeyGen, có múi giờ |
| `ket_qua` | `da_dung`, hoặc `khong_dung` (kịch bản không phải `da_viet`, HeyGen lỗi sau 1 lần thử lại, hoặc clip không đạt kiểm) |
| `dong_trang_thai` | một dòng ngắn cho tab Lần chạy, vd `Đã dựng · HeyGen · 54,2 giây · 720p` |
| `cong_cu` | `heygen` |
| `heygen` | mã video HeyGen, link xem trên HeyGen, look avatar và giọng đã dùng |
| `file_clip`, `file_phu_de_srt` | tên file trong thư mục làm việc |
| `khung_hinh`, `do_phan_giai` | vd `9:16`, `720x1280` |
| `thoi_luong_giay` | độ dài clip thật |
| `toc_do_doc_thuc` | số âm tiết đọc / số giây thật; để chỉnh tốc độ tạm 4,5 trong file định dạng của skill 4 |
| `canh[]` | mỗi cảnh: `so_thu_tu`, `ma_nhip`, `bat_dau_giay`, `ket_thuc_giay`, `cach_tinh` (`theo_phu_de` hoặc `uoc_tinh`) |
| `can_duyet` | điểm người duyệt cần xem kỹ (vd mốc cảnh phải ước tính, clip dài ngoài khoảng) |
| `tu_kiem` | kết quả bảng kiểm mục 6 |

## Quy trình

### 1. Kiểm đầu vào

- `kich-ban.json` có `ket_qua` khác `da_viet`: ghi `nguoi-dan.json` với `ket_qua: khong_dung`, lý do vào `dong_trang_thai`, rồi dừng.
- **Đã có clip của chính lần chạy này** (`nguoi-dan.json` cùng `ma_lan_chay`, `ket_qua = da_dung`, file clip còn): **không gọi HeyGen lại**, báo "đã có clip", dừng. Mỗi lần gọi HeyGen tốn một lượt. Người duyệt chọn Sửa vì chữ hay hình thì chỉ chạy lại bước 5b.
- Đọc `settings.yaml > video` và `references/heygen.md`. Thiếu look avatar hoặc giọng (`CHƯA CÓ`) thì `khong_dung`, lý do "settings thiếu ID HeyGen".

### 2. Chuẩn bị bài đọc (code)

Chạy từ thư mục gốc repo:

```bash
.venv/bin/python .claude/skills/5a-dung-video/dung_video.py chuan-bi --kich-ban <thu_muc_ghi>/kich-ban.json
```

Code ghép `loi_doc` các cảnh theo đúng thứ tự, cách nhau một dấu cách, ghi ra `<thu_muc_ghi>/bai-doc.txt`, và kiểm: đủ cảnh, không còn chữ số hay ký hiệu, mọi cảnh dùng cùng một người dẫn. Claude **gửi nguyên nội dung file này** cho HeyGen, không gõ lại, không sửa.

Hiện mọi cảnh dùng chung một look (chốt 05-12), nên dựng một clip liền. Khi có cảnh dùng look khác (vd look trong xưởng cho cảnh góc nhìn HuyK), code sẽ báo và phải sửa skill ở phiên sửa repo để dựng nhiều clip.

### 3. Gửi HeyGen dựng clip

Theo `references/heygen.md`. Tóm tắt:

- avatar: `settings.yaml > video.heygen.avatar_look_id`; giọng: `video.heygen.giong_doc_id`;
- khung hình: `dinh_dang.khung_hinh` của kịch bản (hiện `9:16`);
- nền: nền có sẵn của look (không gửi nền khác);
- phụ đề: **chỉ xin file .srt rời, không in lên hình**;
- tiêu đề trên HeyGen: `Tin Vàng <ngay> <ma_lan_chay>`.

Ghi lại mã video HeyGen ngay khi có, để không mất dấu nếu lần chạy bị ngắt.

### 4. Chờ và tải về

- Hỏi trạng thái mỗi 30 giây, tối đa 20 phút.
- Xong: tải clip về `nguoi-dan.mp4` và file phụ đề về `nguoi-dan.srt`.
- HeyGen báo lỗi, hoặc quá 20 phút chưa xong: theo quy tắc 2 CLAUDE.md, **thử lại 1 lần** (tốn thêm một lượt). Vẫn lỗi thì `khong_dung`, ghi lý do HeyGen trả về.

### 5. Tính mốc cảnh và ghi phiếu (code)

```bash
.venv/bin/python .claude/skills/5a-dung-video/dung_video.py moc-canh --kich-ban <thu_muc_ghi>/kich-ban.json --thu-muc <thu_muc_ghi> --video-id <mã HeyGen> --link <link HeyGen>
```

Code đọc file .srt, khớp từng chữ của bài đọc với mốc giờ, ra `bat_dau_giay`, `ket_thuc_giay` của từng cảnh; đo độ dài clip, khung hình, tốc độ đọc thật; ghi `nguoi-dan.json` và kiểm phiếu. Không có file .srt hoặc khớp dưới 95% thì tính **theo khoảng lặng** trong tiếng (`cach_tinh: theo_khoang_lang`; thử 06-12 khớp cả 6 cảnh); không đo được khoảng lặng thì chia theo tỷ lệ âm tiết (`uoc_tinh`). Cả hai trường hợp ghi vào `can_duyet`.

Code chụp `kiem/nguoi-dan-giua.png`; Claude xem (câu 5 bảng kiểm) rồi chạy lại `moc-canh` kèm `--xem '5=dat'` hoặc `--xem '5=khong:<thấy gì>'`. Chưa tải được clip về thì thêm `--link-tai <link tải HeyGen trả>` để 5b tải lại.

HeyGen lỗi sau 1 lần thử lại, hoặc hết credit: ghi phiếu bằng code, không gõ tay:

```bash
.venv/bin/python .claude/skills/5a-dung-video/dung_video.py ghi-loi --kich-ban <thu_muc_ghi>/kich-ban.json --ly-do "<lý do HeyGen trả>" [--video-id <mã>] [--link <link>]
```

### 6. Tự kiểm

Mã thoát `0` đạt, `1` không đạt (in danh sách lỗi), `2` lỗi của chính script. Dòng "LƯU Ý" không chặn, ghi vào `can_duyet`.

Bảng kiểm (code kiểm phần đo được, Claude xem phần còn lại, ghi vào `tu_kiem`):

1. Bài đọc gửi HeyGen đúng từng chữ bằng các `loi_doc` ghép lại?
2. Clip đúng khung hình của định dạng (dọc 9:16)?
3. Clip có tiếng, độ dài khớp lời đọc (không bị cắt giữa chừng: chữ cuối của file .srt là chữ cuối của cảnh kết)?
4. Đủ mốc cho mọi cảnh, theo thứ tự, không chồng nhau, cảnh cuối kết thúc trong độ dài clip?
5. Không có phụ đề in trên hình, không có logo hay chữ lạ của HeyGen? (Claude xem 1 khung hình; gói Free có thể gắn logo HeyGen: ghi `can_duyet`)
6. Độ dài clip trong khoảng của định dạng (45–90 giây)? (chỉ lưu ý)

Gọi tay (`chay_thu`): **hỏi người duyệt trước khi gửi HeyGen** (tốn lượt). Dựng xong thì gửi clip vào chat, kèm bảng: cảnh, mốc giây, độ dài thật so với ước tính, tốc độ đọc thật. Không gọi bước 5b.

## Đổi avatar, giọng, công cụ

Làm ở phiên sửa repo, không làm trong lần chạy hằng ngày (quy tắc 6 CLAUDE.md).

| Muốn | Làm |
|---|---|
| Đổi look hoặc giọng | Tạo trên HeyGen, rồi sửa `settings.yaml > video.heygen` |
| Thêm look riêng cho một cảnh (vd trong xưởng) | Thêm ID vào `settings.yaml > video.tu_lieu`, sửa skill 5a để dựng nhiều clip rồi nối |
| Giọng đọc sai một từ (vd "SJC") | Thêm dòng vào bảng thay chữ ở `4-viet-kich-ban/references/cach-doc-so.md` (lời đọc sinh ở bước 4), không sửa ở 5a |
| Đổi công cụ dựng người dẫn | Thêm file hướng dẫn công cụ mới trong `references/`, đổi `settings.yaml > video.cong_cu`. Phiếu `nguoi-dan.json` giữ nguyên để 5b không phải sửa |

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| HeyGen hết lượt / hết credit | `khong_dung`, lý do "HeyGen hết lượt". Không thử lại (thử lại cũng hết). Báo người duyệt nạp |
| HeyGen báo giọng không dùng được với bộ máy đọc | Làm theo `references/heygen.md` mục Lỗi hay gặp |
| Clip ngắn hơn lời đọc (bị cắt) | `khong_dung`. Gói Free có thể giới hạn độ dài: báo người duyệt |
| Không tải được clip về (mạng chặn) | Ghi link HeyGen vào phiếu, `ket_qua: da_dung`, ghi `can_duyet`; bước 5b tải lại từ link |
| Không có file .srt | Mốc cảnh ước tính theo âm tiết, ghi `can_duyet` |
| Người duyệt chọn Sửa vì giọng, khẩu hình | Chạy lại 5a (tốn lượt) rồi 5b. Vì chữ, hình, bảng giá: chỉ chạy lại 5b |

## Ví dụ và kiểm thử

- `examples/ngay-mau/nguoi-dan.json`: phiếu mẫu từ video thử đầu tiên (có sau lần dựng thử).
- `test/kiem_thu_dung_video.py`: các tình huống cho `dung_video.py` (ghép bài đọc, khớp mốc từ .srt mẫu, thiếu .srt, cảnh khác look, phiếu sai). Chạy sau mỗi lần sửa code.
