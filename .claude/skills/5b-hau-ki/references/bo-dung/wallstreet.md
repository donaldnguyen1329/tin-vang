# Bộ dựng `wallstreet` (skill wallstreet-explainer)

Bộ dựng đầu tiên được đưa vào để thử (05-12). Các lựa chọn dưới đây **chỉ áp cho bộ dựng này**, không phải luật chung của 5b.

## Nguồn

- Skill `wallstreet-explainer` (bản được gửi 05-12, gốc: repo HeyChengC), giấy phép MIT. Chép nguyên vào `.claude/skills/wallstreet-explainer/`, không sửa bên trong.
- Cách làm: mỗi khung hình là một trang web (HTML/CSS/JS) vẽ trong trình duyệt Chromium, chụp lại rồi ghép bằng FFmpeg. Vẽ được gần như mọi đồ họa 2D.
- Cần trên máy chạy: Node, Playwright + Chromium, FFmpeg, Python 3 (numpy, Pillow), font có dấu tiếng Việt. Skill có `setup.sh`.
- Thử 05-12 trên máy đám mây: dựng 39 giây video 720p mất khoảng 1,5 phút.

## Lựa chọn đã chốt cho bộ dựng này (06-12)

| Mục | Chốt |
|---|---|
| Dải đen dưới cùng (~18%, chừa chỗ tiêu đề và nút của TikTok) | **Giữ** |
| Số chạy (số tăng dần tới giá trị) | **Có**, với điều kiện 5b mục 4: dừng đúng chuỗi trong phiếu, đứng yên tới hết cảnh |
| Nhạc nền | Chưa (để sau) |
| Màu, nền | Đang dùng nền tối + chữ số vàng kim `#e3b341` như bản thử 05-12. chưa chốt, có thể đổi |

## Chỉnh cho tiếng Việt và cho bản tin (để ở 5b, không sửa trong skill gốc)

1. **Font**: skill gốc dùng font tiếng Trung (Bebas Neue, MiSans, Alimama), không có dấu tiếng Việt. Thay bằng font Google có dấu (giấy phép OFL, đóng kèm repo): số lớn → Anton; tiêu đề → Montserrat; chữ thường, phụ đề → Roboto (hoặc Be Vietnam Pro nếu có).
2. **Cách viết số**: skill gốc viết số kiểu Anh (`3600`, `134.9`) và tự sinh số trung gian khi chạy. Code nối phải đưa **chuỗi nguyên** từ phiếu (`3.676,00 USD/ounce`), và nếu dùng số chạy thì định dạng số lúc chạy theo kiểu Việt (dấu chấm nghìn, dấu phẩy thập phân) và dừng đúng chuỗi phiếu.
3. **Chữ lớn tách từng ký tự**: hiệu ứng chữ lớn (`vp-words`) xếp lệch từng ký tự kiểu chữ Hán, làm chữ Việt dính ("CHẾ TÁC" thành "CHẾTÁC"). Dùng chế độ giữ nguyên từ, hoặc mỗi từ một khối.
4. **Luật phụ đề tiếng Trung** (12–14 chữ một dòng) không dùng: phụ đề theo cụm của `moc-loi.json`.
5. **Video người dẫn quay dọc**: skill viết cho video ngang. Cắt khung người dẫn 1080×1574 (bỏ phần dưới) để phủ kín vùng hình, khai báo `host.h = 1574`, `faceY` theo vị trí mặt (clip 06-12: đầu ở khoảng 35–50% chiều cao gốc).
6. **Lỗi `box.json`**: skill báo lỗi khi không có tách nền người dẫn, dù video vẫn xuất đủ. Code nối tạo file rỗng hoặc bỏ qua lỗi này có kiểm độ dài video.
7. **Kéo dài cảnh kết** khoảng 1 giây bằng khung hình cuối.

## Cách bộ dựng này làm (bản 1, dựng thử đạt 06-12, đã duyệt)

Dùng **phần lõi** của wallstreet: ghép khung người dẫn, phụ đề theo giờ, chụp từng khung bằng Chromium, xuất bằng FFmpeg. Các cảnh có chữ, số thì **tự vẽ** trong `bo-dung/wallstreet/huyk.js` + `huyk.css` (cảnh gốc của wallstreet viết số kiểu Anh, tách chữ từng ký tự). Không sửa file nào của skill gốc.

File trong `.claude/skills/5b-hau-ki/bo-dung/wallstreet/`:

| File | Việc |
|---|---|
| `dung.py` | code nối: dựng thư mục phim, cắt khung người dẫn, sinh `timeline.json` + `film.js` từ `kich-ban.json` + `moc-loi.json`, xuất, ghép tiếng, ghi `so-tren-man-hinh.json` |
| `huyk.js` | 4 cảnh riêng `hk-so`, `hk-bang`, `hk-hoi`, `hk-host`; số chạy kiểu Việt dừng đúng chuỗi phiếu |
| `huyk.css` | màu, chữ, phụ đề tiếng Việt |
| `fonts/` | Anton, Roboto, Montserrat (OFL) |
| `fonts-kit/` | font Việt đặt tên theo font gốc của wallstreet (để phần lõi không vỡ chữ) |

Chạy (sau `hau_ki.py moc-loi`):

```bash
.venv/bin/python .claude/skills/5b-hau-ki/bo-dung/wallstreet/dung.py --thu-muc <thu_muc_ghi> [--h 1080] [--workers 2]
.venv/bin/python .claude/skills/5b-hau-ki/bo-dung/wallstreet/dung.py --thu-muc <thu_muc_ghi> --chi-anh 4.5,16,28   # chỉ xem ảnh
```

## Bảng kiểu cảnh (skill 4) → cảnh của bộ dựng

| Kiểu cảnh | Cảnh | Trên màn hình |
|---|---|---|
| `mo_bai_so_lon` | `hk-so` | nhãn trên (`tren`); chữ trước số; **số chạy** (số đầu tiên trong `giua`); đơn vị; nguồn · giờ (`duoi`) |
| `bang_gia` | `hk-bang` | nền xưởng mờ, người dẫn tròn góc phải; tiêu đề, đơn vị; mỗi hãng một dòng (tên, nguồn · giờ, mua vào, bán ra), hiện khi người dẫn nhắc tên, hãng không nhắc hiện nối tiếp; `giua` + dòng nguồn ở dưới. Bỏ `the_gioi`. Không số chạy |
| `nguoi_dan_va_so` | `hk-so` | như mở bài; `giua` thứ hai thành dòng số phụ (vd quy đổi) |
| `cau_hoi_va_so` | `hk-hoi` | câu hỏi (`tren`) trong thẻ có dấu ?; mỗi `giua` một thẻ số chạy, thẻ cuối viền vàng |
| `goc_nhin_xuong` | `hk-host` | nhãn trên; giữa cảnh phóng to một lần |
| `ket_logo` và kiểu chưa có | `hk-host` | nhãn `giua` ở giữa trên; `duoi` ở dưới; không logo |

Vị trí: chữ, số đặt ở **35% trên** (tường trống); nguồn ở y ≈ 1236; phụ đề y ≈ 1322; dải đen dưới 1574 để trống.

## Lỗi đã biết, mẹo

| Việc | Xử lý |
|---|---|
| Wallstreet kiểm tên tham số, báo "模板里没有 … 这个字段" | khóa lồng bên trong phải bắt đầu bằng `_`; `dung.py` tự đổi (hàm `ngam`) |
| Lỗi 404 `box.json` làm xuất video báo "worker 0" | `dung.py` ghi `assets/cut/host/box.json` = `null` |
| Cảnh dài > 8 giây không có điểm nhấn | wallstreet chỉ nhắc, không chặn (cảnh 2 bảng giá ~13 giây) |
| Bảng giá hai đơn vị khác nhau | chưa vẽ được: `dung.py` báo lỗi |
| Ảnh minh họa mẫu của skill (`kit/assets/ph/`) | không dùng (không rõ quyền) |
| Xuất 52 giây 1080p | ~3 phút trên máy 2 nhân |
