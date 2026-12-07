---
name: 5b-hau-ki
description: Bước 5b của bản tin vàng hằng ngày. Từ clip người dẫn của bước 5a (nguoi-dan.mp4, nguoi-dan.json) và kịch bản của bước 4 (kich-ban.json), dựng lớp hậu kỳ (phụ đề bằng chữ số, chữ trên màn hình, bảng giá, số, chuyển nhịp hình) bằng một "bộ dựng" cắm vào, rồi xuất mp4 hoàn chỉnh và phiếu video.json. Dùng khi skill tin-vang-hang-ngay gọi bước 5b, khi người duyệt gọi tay ("dựng thử hậu kỳ", "chạy bước 5b"), khi người duyệt chọn Sửa vì chữ, hình, hiệu ứng, hoặc khi người duyệt muốn thử, thêm, đổi một skill edit / bộ dựng mới.
---

# Bước 5b: Hậu kỳ

## Việc của bước này

Bước 5a giao một clip người dẫn **sạch** (không phụ đề, không hiệu ứng). Bước 5b phủ lên clip đó mọi thứ người xem thấy ngoài người dẫn, rồi xuất **mp4 hoàn chỉnh** để người duyệt xem, duyệt và đăng.

5b **không phải một skill edit cụ thể**. 5b là **khung dựng chung**:

- Phần chung (mọi bộ dựng đều theo): nhận đầu vào, dựng **dòng thời gian lời** (chữ nào nói ở giây nào), kiểm số trên màn hình, ghi phiếu.
- Phần cắm vào: **bộ dựng**. Một bộ dựng = một skill edit / repo edit (vd `wallstreet-explainer`) + một file hướng dẫn trong `references/bo-dung/` + code nối (đổi kịch bản sang định dạng bộ dựng đó cần).

Người duyệt sẽ liên tục thử và thêm skill edit. Thêm, đổi, bỏ một bộ dựng **không đổi** phần chung, không đổi phiếu đầu vào, đầu ra. Bộ dựng nào đang dùng hằng ngày ghi ở `settings.yaml > video.hau_ki.bo_dung`.

Lựa chọn thẩm mỹ (màu, dải đen, số chạy, kiểu chữ…) là **của từng bộ dựng**, ghi trong file của bộ dựng đó, không phải luật chung của 5b.

Bước 5b **không**:
- sửa, thêm, bớt lời; không đổi bất kỳ con số nào (quy tắc 1 CLAUDE.md). Mọi chữ, số trên màn hình chép từ `kich-ban.json`;
- gọi HeyGen hay dựng lại người dẫn (việc của 5a). Clip hỏng giọng, khẩu hình thì báo, không tự gọi 5a;
- tự chọn bộ dựng khác với settings trong lần chạy hằng ngày;
- ghi Sheet, Doc, gửi chat (việc của bước 6).

## Đầu vào

| Tên | Lấy từ đâu | Gọi tay thì |
|---|---|---|
| `<thu_muc_ghi>/nguoi-dan.mp4`, `nguoi-dan.json` | bước 5a, `ket_qua = da_dung` | file người duyệt chỉ, hoặc clip mẫu cố định `test/nguoi-dan-mau.mp4` |
| `<thu_muc_ghi>/nguoi-dan.srt` | bước 5a, nếu có | như lần chạy thật |
| `<thu_muc_ghi>/kich-ban.json` | bước 4, `ket_qua = da_viet` | như trên |
| `settings.yaml > video.hau_ki` | bộ dựng, phong cách đang dùng | Người duyệt chỉ bộ dựng khác để thử |
| `references/bo-dung/<ma>.md` | hướng dẫn của bộ dựng đang dùng | |

## Đầu ra

Trong `<thu_muc_ghi>/`:

- `video.mp4`: video hoàn chỉnh, khung và độ phân giải theo định dạng (hiện dọc 9:16, 1080×1920).
- `moc-loi.json`: dòng thời gian lời (phần chung, mục 2), để tra lỗi.
- `video.json`: phiếu kết quả, đúng mẫu `schemas/video.schema.json`. Giao cho bước 6.

| Ô | Nội dung |
|---|---|
| `ngay`, `ma_lan_chay` | chép từ `kich-ban.json` |
| `dung_luc` | lúc xuất, có múi giờ |
| `ket_qua` | `da_dung` hoặc `khong_dung` |
| `dong_trang_thai` | một dòng cho tab Lần chạy, vd `Đã dựng · wallstreet · 52,2 giây · 1080×1920` |
| `bo_dung`, `phong_cach` | mã bộ dựng và phong cách đã dùng (để biết video làm bằng cái gì) |
| `file_video`, `thoi_luong_giay`, `khung_hinh`, `do_phan_giai` | |
| `cach_tinh_moc` | `theo_phu_de`, `theo_khoang_lang` hoặc `uoc_tinh` (mục 2) |
| `so_tren_man_hinh[]` | mỗi con số hiện lên: chuỗi, cảnh, giây xuất hiện, giây đứng yên, ô gốc trong kịch bản; kết quả kiểm |
| `can_duyet`, `tu_kiem` | |

## Quy trình

### 1. Kiểm đầu vào

- `nguoi-dan.json` không phải `da_dung`, hoặc `kich-ban.json` không phải `da_viet`: ghi `video.json` `khong_dung`, lý do vào `dong_trang_thai`, dừng.
- Đọc `settings.yaml > video.hau_ki`, rồi đọc `references/bo-dung/<ma>.md` của bộ dựng đó. Bộ dựng chưa cài trên máy (thiếu thư viện, thiếu font): `khong_dung`, lý do rõ thiếu gì.

### 2. Dựng dòng thời gian lời (phần chung, code)

```bash
.venv/bin/python .claude/skills/5b-hau-ki/hau_ki.py moc-loi --thu-muc <thu_muc_ghi>
```

Code ra `moc-loi.json`: với mỗi cảnh, giây bắt đầu, kết thúc; với mỗi **cụm phụ đề** (cắt từ `loi_hien_thi` theo dấu câu, không quá một dòng màn hình) và mỗi chữ: giây nói. Cách tính, theo thứ tự ưu tiên:

1. **Theo phụ đề** `nguoi-dan.srt` của HeyGen (chính xác nhất).
2. **Theo khoảng lặng** trong tiếng: chỗ ngắt nửa giây giữa các câu khớp ranh giới cảnh và câu (thử 06-12: khớp cả 6 cảnh); trong một câu, chia theo âm tiết.
3. **Ước tính** theo âm tiết từ đầu đến cuối clip. Ghi `can_duyet`.

Cụm phụ đề hiển thị **chữ số** (từ `loi_hien_thi`), nhưng giờ của nó lấy theo phần lời đọc tương ứng: code đổi từng cụm sang lời đọc bằng **đúng hàm của skill 4** (`kiem_kich_ban.py`), nên biết cụm đó ứng với những chữ nào giọng máy đã đọc.

Mọi bộ dựng dùng chung `moc-loi.json`. Bộ dựng không tự đoán giờ.

### 3. Dựng bằng bộ dựng đang dùng

Làm theo `references/bo-dung/<ma>.md`. Chung cho mọi bộ dựng:

- Code nối của bộ dựng đọc `kich-ban.json` + `moc-loi.json`, sinh đầu vào riêng của bộ dựng đó (vd bảng phân cảnh của wallstreet), theo **bảng kiểu cảnh → hiệu ứng** ghi trong file bộ dựng.
- Chữ trên màn hình lấy từ `chu_man_hinh`, `bang_gia`, `loi_hien_thi` của kịch bản; không chữ nào do Claude tự viết. Nhãn cố định lấy từ file định dạng của skill 4.
- Giữ nguyên tiếng của clip người dẫn.
- Kéo dài cảnh kết thêm khoảng 1 giây (khung hình cuối) nếu lời kết dính sát cuối clip (thử 06-12: lời kéo tới giây 51,0 / 51,2).

### 4. Kiểm số trên màn hình (phần chung, code)

```bash
.venv/bin/python .claude/skills/5b-hau-ki/hau_ki.py kiem --thu-muc <thu_muc_ghi>
```

Quy tắc 1 CLAUDE.md: số trên màn hình phải khớp từng chữ số với phiếu. Code kiểm:

1. Mọi con số bộ dựng định hiện có trong ô gốc của `kich-ban.json` (chép nguyên chuỗi, kiểu Việt: `3.676,00`, `134,9`).
2. **Số chạy** (nếu bộ dựng có và đang bật): số **dừng đúng chuỗi trong phiếu** và **đứng yên đến hết cảnh**, tối thiểu 1,5 giây. Số trung gian lúc chạy chỉ được hiện trong thời gian chạy (≤ 1 giây). *(Câu bổ sung CLAUDE.md cho số chạy đang chờ người duyệt quyết.)*
3. Chụp khung hình **cuối mỗi cảnh** từ video đã xuất; Claude đối chiếu số trên hình với `so_tren_man_hinh[]`.

Sai thì sửa ở code nối rồi dựng lại (5b chạy lại không tốn tiền). Tối đa 3 lần, vẫn sai thì `khong_dung`.

### 5. Tự kiểm rồi ghi phiếu

1. Video đủ dài (≥ độ dài clip người dẫn), đúng khung, có tiếng, tiếng không lệch hình?
2. Phụ đề hiện chữ số, đúng `loi_hien_thi`, khớp lúc nói (lệch ≤ 0,3 giây ở 3 chỗ Claude xem)?
3. Mỗi cảnh có giá thì có nguồn và giờ chốt trên màn hình (luật skill 4)?
4. Số trên màn hình đạt mục 4?
5. Không chữ lạ, không từ cấm, không logo, không chữ tiếng nước ngoài sót từ bộ dựng?
6. Chữ không che mặt người dẫn (Claude xem khung hình đầu, giữa, cuối mỗi cảnh)?

Code kiểm câu 1, 4 và ghi `video.json` (đúng mẫu `schemas/video.schema.json`). Câu 2, 3, 5, 6 để trống (`null`) tới khi Claude xem ảnh trong `kiem/`, rồi chạy lại `kiem` kèm `--xem '<câu>=dat'` hoặc `--xem '<câu>=khong:<thấy gì>'` (câu không đạt vào `can_duyet`).

Bộ dựng lỗi hẳn, máy thiếu đồ nghề: ghi phiếu bằng `hau_ki.py ghi-loi --thu-muc <thu_muc_ghi> --ly-do "<lý do>"`. Đầu vào không đạt (5a `khong_dung`, kịch bản không `da_viet`) thì `moc-loi` tự ghi phiếu `khong_dung`. 5a chưa tải được clip về thì `moc-loi` tự tải lại từ `nguoi-dan.json > heygen.link_tai`.

Gọi tay (`chay_thu`): gửi video vào chat kèm bảng ảnh khung hình từng cảnh. Không gọi bước 6.

## Thử, thêm, đổi bộ dựng (skill edit mới)

Làm ở phiên sửa repo có người phụ trách, không làm trong lần chạy hằng ngày (quy tắc 6 CLAUDE.md). Chi tiết: `references/them-bo-dung.md`. Tóm tắt:

1. **Đưa skill edit vào repo**: chép nguyên thư mục vào `.claude/skills/<ten-skill>/` (đọc giấy phép trước; không sửa bên trong để còn cập nhật bản mới). Mọi chỗ chỉnh cho tiếng Việt, cho bản tin để ở 5b.
2. **Viết file bộ dựng** `references/bo-dung/<ma>.md`: cài gì, bảng kiểu cảnh → hiệu ứng, các chỉnh tiếng Việt, lựa chọn thẩm mỹ đã chốt cho bộ dựng này, lỗi đã biết.
3. **Viết code nối** `bo-dung/<ma>/`.
4. **Dựng thử trên clip mẫu cố định** `test/nguoi-dan-mau.mp4` + kịch bản mẫu (không tốn HeyGen). Có thể dựng cùng một clip bằng nhiều bộ dựng để người duyệt so.
5. Người phụ trách đồng ý → đổi `settings.yaml > video.hau_ki.bo_dung`. Bộ dựng cũ giữ lại, quay lại được.

Học một mẫu video ref mới: xem `references/them-bo-dung.md` mục "Học mẫu" (mức 1: đổi phong cách trong bộ dựng có sẵn; mức 2: thêm hiệu ứng mới cho bộ dựng; mức 3: bộ dựng mới).

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| Thiếu `nguoi-dan.srt` | Mốc theo khoảng lặng (mục 2), ghi `cach_tinh_moc` |
| Bộ dựng lỗi giữa chừng | Xem file bộ dựng mục Lỗi đã biết; thử lại 1 lần; vẫn lỗi thì `khong_dung` |
| Số trên màn hình sai | Sửa code nối, dựng lại; không sửa số bằng tay trên video |
| Máy thiếu Node / trình duyệt / FFmpeg / font | `khong_dung`, ghi thiếu gì; cài ở phiên sửa repo |
| Người duyệt chọn Sửa vì chữ, hình, hiệu ứng | Chỉ chạy lại 5b (không tốn HeyGen) |
| Người duyệt chọn Sửa vì giọng, khẩu hình | Báo phải chạy lại 5a (tốn HeyGen) rồi 5b |

## Ví dụ và kiểm thử

- `test/nguoi-dan-mau.mp4`: clip người dẫn sạch dựng 06-12 (kịch bản ngày mẫu, 51,2 giây), dùng cố định để thử mọi bộ dựng. File này **không nằm trong git** (106 MB, quá giới hạn của GitHub): mỗi máy tự tạo clip của mình (SETUP.md, Phụ lục B).
- `examples/ngay-mau/video.json`: phiếu mẫu.
- `test/kiem_thu_hau_ki.py`: dòng thời gian lời (srt, khoảng lặng, ước tính), kiểm số (đúng, sai định dạng, số trung gian đứng yên, thiếu số), phiếu sai.
