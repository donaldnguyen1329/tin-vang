---
name: 3-viet-ban-tin
description: Bước 3 của bản tin vàng hằng ngày. Từ phần kiem_tra trong data.json (bước 2 đã đạt), viết lời bản tin giá vàng buổi sáng theo khung 6 nhịp (hook là title có một insight bằng con số, giá hiện tại, thế giới và chênh lệch, đào sâu insight, góc nhìn HuyK, kết), kèm dòng nguồn và bảng giá cho màn hình; ghi ra ban-tin.json. Dùng khi skill tin-vang-hang-ngay gọi bước 3, hoặc khi người duyệt gọi tay ("viết thử bản tin", "chạy bước 3").
---

# Bước 3: Viết bản tin

## Việc của bước này

Biến các con số đã kiểm tra thành **lời bản tin** đọc khoảng 45–90 giây tùy nội dung, kèm title, dòng nguồn và bảng giá cho màn hình. Bản tin là tin đã xảy ra, có nguồn, trung lập, tự viết, không bán hàng.

Nguồn quy tắc: quy định tuyến A1 Điểm tin HuyK và bộ ref A1.1 (nội dung theo kênh NAK Tài Chính). Phần áp dụng cho bước này tóm ở `references/quy-tac-viet.md`.

Bước 3 **không**:
- tự tính, làm tròn, đổi đơn vị hay viết lại bất kỳ con số nào (quy tắc 1 CLAUDE.md). Mọi con số chép **nguyên chuỗi** có sẵn trong `kiem_tra`;
- đọc lại số nguyên văn của bước 1 (`gia[].so_chinh`);
- nêu nguyên nhân vĩ mô, địa chính trị, dự báo (chốt 04-12: chỉ insight bằng con số);
- tìm thêm tin, giá hay nguồn mới (việc của bước 1);
- chia cảnh, chọn hình, dựng bảng giá, định dạng video, đổi số sang lời đọc cho giọng máy (việc của bước 4);
- ghi Sheet, Doc hay gửi chat (việc của bước 6).

## Đầu vào

| Tên | Lấy từ đâu | Gọi tay thì |
|---|---|---|
| `<thu_muc_ghi>/data.json` | bước 2 giao, `kiem_tra.ket_luan = dat` | file người duyệt chỉ, hoặc `examples/ngay-mau/data.json` |
| `van-mau.md` | cùng thư mục skill | như lần chạy thật |
| `references/insight-va-title.md` | cùng thư mục skill | như lần chạy thật |
| `references/quy-tac-viet.md` | cùng thư mục skill | như lần chạy thật |

Chỉ dùng các phần sau của `data.json`:

| Phần | Dùng để |
|---|---|
| `ngay` | ngày trong title, dạng `dd/mm` |
| `kiem_tra.gia[]` (`ket_qua`, `nguon`, `la_nguon_thay_the`, `gio_cap_nhat`, `hien_thi`, `so_hom_truoc.ngay`, `canh_bao_bien_dong`) | lời đọc và bảng giá |
| `kiem_tra.gia[].hien_thi_theo_chi` | giá vàng nhẫn đọc theo chỉ (`validate.py` 1.1) |
| `kiem_tra.gia[].moc_so_sanh` | insight so đầu tuần, đầu tháng, chuỗi ngày (`validate.py` 1.1) |
| `kiem_tra.chenh_lech_trong_nuoc_the_gioi` | giá thế giới quy đổi ra VNĐ và chênh lệch trong nước – thế giới |
| `kiem_tra.kiem_tra_ky_truoc_khi_dang`, `canh_bao` | không lấy số có cờ làm title |
| `tin_24h` | câu tin chính sách, nếu có |

## Đầu ra

Một file `<thu_muc_ghi>/ban-tin.json`, đúng mẫu `schemas/ban-tin.schema.json`. Giao cho bước 4 (kịch bản chia cảnh, dựng bảng giá) và bước 6 (Google Doc).

| Ô | Nội dung |
|---|---|
| `ngay`, `ma_lan_chay`, `viet_luc` | chép từ `data.json`; giờ viết có múi giờ |
| `ket_qua` | `da_viet`, hoặc `khong_viet` khi `kiem_tra.ket_luan` không phải `dat` |
| `dong_trang_thai` | một dòng ngắn cho tab Lần chạy, vd `Đã viết · insight: chênh lệch TN–TG · 2 phương án dự phòng` |
| `title` | title đã chọn. Title vừa là caption, vừa là câu đọc đầu tiên |
| `insight` | mã loại insight, mã loại giá, các con số dùng (đường dẫn tới ô trong `kiem_tra`) |
| `phuong_an_du_phong` | tối đa 2 phương án (title + câu hỏi nhịp 4) còn lại, để người duyệt đổi khi chọn Sửa |
| `cac_nhip[]` | 6 nhịp theo thứ tự đọc: `ma`, `giay_goi_y`, `loi` (câu chữ), `so_dung` (đường dẫn từng con số tới ô trong `kiem_tra`) |
| `loi_ban_tin` | toàn văn lời đọc, ghép 6 nhịp |
| `bang_gia` | mọi loại giá trong nước + thế giới đạt kiểm tra, **các hãng ngang nhau**: tên, nguồn, giờ, chữ mua vào, bán ra, thay đổi (chép từ `hien_thi`). Để bước 4 dựng bảng giá; lời đọc không cần đọc hết bảng |
| `dong_nguon` | dòng nguồn trên màn hình và caption (không đọc thành lời) |
| `can_duyet` | các điểm người duyệt cần xem kỹ khi duyệt |
| `tu_kiem` | kết quả bảng kiểm ở mục 6 |

`so_dung` là để kiểm bằng code: mọi con số trong lời phải là chuỗi chép nguyên từ ô được ghi.

## Quy trình

### 1. Kiểm đầu vào

- `kiem_tra` là `null` hoặc `ket_luan` khác `dat`: ghi `ban-tin.json` với `ket_qua: khong_viet`, lý do vào `dong_trang_thai`, rồi dừng.
- Đọc `van-mau.md`, `references/insight-va-title.md`, `references/quy-tac-viet.md` trước khi viết.

### 2. Chọn các phần có mặt trong lời đọc

| Phần | Loại giá | Khi nào có |
|---|---|---|
| Vàng miếng | `sjc_mieng` | luôn có (bắt buộc, bước 2 đã đạt) |
| Vàng nhẫn | `nhan_sjc`, **đọc theo chỉ** | `ket_qua = dat`. Không đạt thì dùng `nhan_doji`, nói rõ tên hãng. Cả hai không đạt thì bỏ |
| Giá thế giới | `the_gioi`, **giá Ask** (`hien_thi.ban_ra`, `thay_doi_ban_ra`) | luôn có (bắt buộc) |
| Giá thế giới quy đổi VNĐ | `chenh_lech_trong_nuoc_the_gioi.hien_thi_the_gioi_quy_doi.ban_ra` | `tinh_duoc = true`; không tính được (thiếu tỷ giá) thì chỉ đọc USD |
| Chênh lệch | `chenh_lech_trong_nuoc_the_gioi`, dòng `sjc_mieng`, **chiều bán ra** | `tinh_duoc = true`; không tính được thì bỏ |
| Tin chính sách | `tin_24h` | `trang_thai = co_tin`; chọn **1** tin tác động trực tiếp nhất tới người mua vàng |

Giá thế giới đọc **giá Ask** (chốt 04-12, phiên skill 4) để số USD, số quy đổi và chênh lệch bán ra đi cùng một giá: chênh lệch bán ra do `validate.py` tính trên giá Ask quy đổi. Đọc Bid sẽ làm video có hai số quy đổi khác nhau.

Loại giá `ket_qua = bo_qua` không xuất hiện trong lời hay `bang_gia`. Không nói "hôm nay thiếu giá …".

Lời đọc chỉ đọc vàng miếng và nhẫn SJC (chốt 04-12). `bang_gia` vẫn chứa đủ các hãng đạt kiểm tra để màn hình trình bày ngang nhau, không tô đậm hãng nào.

### 3. Chọn insight và title

Làm theo `references/insight-va-title.md`:

1. Đi qua danh sách loại insight **theo thứ tự ưu tiên**, giữ các loại đủ điều kiện.
2. Bỏ loại nào dùng con số của loại giá có `canh_bao_bien_dong = true`.
3. Lấy tối đa 3 loại đầu, viết mỗi loại một title + một câu hỏi nhịp 4.
4. Loại đứng đầu là **insight chính**; 2 loại sau vào `phuong_an_du_phong`.

Title theo công thức kênh NAK: `Giá vàng hôm nay sáng <dd/mm>: <insight>`. Con số và ngày đặt ngay trong title.

### 4. Viết lời theo khung 6 nhịp

| # | `ma` | Giây gợi ý | Nội dung |
|---|---|---|---|
| 1 | `hook` | 0–3 | Đọc nguyên title |
| 2 | `gia_hien_tai` | 3–15 | Vàng miếng SJC mua vào, bán ra (theo lượng); vàng nhẫn SJC mua vào, bán ra (**theo chỉ**); thay đổi so với hôm qua nếu có |
| 3 | `the_gioi_chenh_lech` | 15–25 | Giá thế giới (Ask) và thay đổi, **kèm giá quy đổi VNĐ, chưa gồm thuế phí**; chênh lệch vàng miếng bán ra với thế giới quy đổi |
| 4 | `insight` | 25–38 | **Đào sâu insight chính bằng con số**: một câu hỏi + câu trả lời bằng số có sẵn (mẫu câu hỏi theo từng loại insight trong `references/insight-va-title.md`). Có tin chính sách thì thêm 1 câu ở cuối nhịp, mở bằng "Theo <ten_bao>, …" |
| 5 | `goc_nhin_huyk` | 38–46 | **1 câu góc nhìn HuyK của người làm nghề, không khuyên mua** |
| 6 | `ket` | 46–50 | "Giá có thể còn đổi trong ngày. Theo dõi HuyK để có bản tin sáng mai." (hoặc biến thể mời bình luận trong `van-mau.md`) |

Giây gợi ý chỉ để giữ nhịp viết; thời lượng thật do bước 4 tính theo lời đọc.

Không lặp số: con số dùng làm insight chính chỉ nói chi tiết ở nhịp 4 (và trong title). Nhịp 2, 3 nói các số còn lại; vd insight chính là chênh lệch thì nhịp 3 nói giá thế giới và giá quy đổi, không nói chênh lệch; nhịp 4 nói chênh lệch, không đọc lại giá quy đổi.

Cách nói (câu mẫu ở `van-mau.md`):
- **Con số**: chép nguyên chuỗi trong `hien_thi` / `hien_thi_theo_chi`. Trong title được bỏ phần phần trăm trong ngoặc; không sửa phần còn lại.
- **Nguồn thay thế** (`la_nguon_thay_the = true`): "Vàng miếng SJC, theo bảng giá DOJI, …".
- **Ngày so sánh**: `so_hom_truoc.ngay` là hôm qua thì "so với hôm qua"; ngày khác thì "so với ngày <dd/mm>".
- **Đứng giá**: `hien_thi.thay_doi_* = "đứng giá"` thì nói "giữ nguyên so với hôm qua".
- **Không có so hôm trước** (`so_hom_truoc = null`): chỉ đọc giá, không nói tăng hay giảm.
- **Số có cờ biến động**: vẫn đọc, không làm title hay insight, ghi vào `can_duyet`.
- **Không đọc tỷ giá.** Tỷ giá chỉ có trong `dong_nguon`.
- **Không nêu nguyên nhân**: câu hỏi nhịp 4 hỏi "bao nhiêu", "đã đi thế nào", không hỏi "vì sao".
- **Độ dài**: video 45–90 giây tùy nội dung là ổn (chốt 04-12). Lời bản tin khoảng 150–280 chữ; ngoài khoảng chỉ là lưu ý. Không rút số của phần bắt buộc để cho ngắn.

### 5. Bảng giá, dòng nguồn, điểm cần duyệt

`bang_gia`: một dòng cho mỗi loại giá đạt kiểm tra (trừ tỷ giá), theo thứ tự trong `kiem_tra.gia`. Mỗi dòng chép `ten_hien_thi`, `nguon`, `gio_cap_nhat`, `hien_thi.mua_vao`, `hien_thi.ban_ra`, `hien_thi.thay_doi_mua_vao`, `hien_thi.thay_doi_ban_ra`. Không thêm, không bớt chữ.

`dong_nguon` (màn hình và caption):
`Nguồn: bảng giá công bố của <nguồn> lúc <giờ>; …; giá thế giới <nguồn> (giá Ask) lúc <giờ>. Quy đổi theo tỷ giá bán ra Vietcombank <hien_thi tỷ giá>, chưa gồm thuế, phí.`
Giờ lấy phần `HH:MM` của `gio_cap_nhat`. Nhiều loại giá cùng nguồn, cùng giờ thì ghi nguồn đó một lần. Ghi đủ các nguồn trong `bang_gia`. Không có tỷ giá thì bỏ câu "Quy đổi …".

`can_duyet`, một câu cho mỗi trường hợp:
- có câu tin chính sách (vùng cần duyệt của A1);
- có số mang cờ biến động;
- có số lấy từ nguồn thay thế;
- vàng nhẫn đọc DOJI thay cho SJC.

### 6. Tự kiểm rồi ghi phiếu

Ghi `ban-tin.json` rồi chạy từ thư mục gốc repo:

```bash
.venv/bin/python .claude/skills/3-viet-ban-tin/kiem_ban_tin.py --ban-tin <thu_muc_ghi>/ban-tin.json --data <thu_muc_ghi>/data.json
```

Mã thoát `0` đạt, `1` không đạt (in danh sách lỗi), `2` lỗi của chính script. Không đạt thì sửa lời theo từng dòng lỗi rồi chạy lại; tối đa 3 lần, vẫn không đạt thì ghi `ket_qua: khong_viet` và lý do vào `dong_trang_thai` (skill tổng xử lý như lỗi, quy tắc 2 CLAUDE.md). Dòng "LƯU Ý" (vd độ dài) không chặn, ghi vào `can_duyet`.

Code kiểm phần đo được; Claude tự kiểm phần còn lại. Ghi kết quả từng câu vào `tu_kiem`:

1. Mọi con số trong `title`, `loi_ban_tin`, `bang_gia`, `dong_nguon` là chuỗi chép nguyên từ ô ghi trong `so_dung`?
2. Không có từ, cụm từ cấm trong `references/quy-tac-viet.md`?
3. Title đúng công thức, insight là con số, không phải lãi lỗ của người mua, không dự báo?
4. Mọi con số có mốc hoặc giờ, và nguồn của nó có trong `dong_nguon`?
5. Không có loại giá `bo_qua`; không đọc tỷ giá; không nêu nguyên nhân?
6. Title và nhịp 4 không dùng số có cờ biến động?
7. Câu góc nhìn HuyK: có, chỉ 1 câu, không con số, không dự báo, không khuyên mua bán, không nhắc sản phẩm hay giá bán HuyK?
8. `bang_gia` có đủ các hãng đạt kiểm tra, trình bày ngang nhau; không so sánh HuyK với tiệm khác?
9. Lời đọc trong khoảng độ dài ở mục 4 (chỉ lưu ý)?

Gọi tay (`che_do: chay_thu`) thì hiện cho người duyệt: title, lời 6 nhịp, `bang_gia`, `dong_nguon`, 2 phương án dự phòng, `can_duyet`. Không gọi bước 4.

## Xử lý sự cố

| Tình huống | Làm gì |
|---|---|
| Cần một con số mà `kiem_tra` chưa có | Không tự tính. Bỏ ý đó, ghi vào `dong_trang_thai`; sửa `validate.py` ở phiên sửa repo |
| Không tính được chênh lệch (thiếu tỷ giá) | Nhịp 3 chỉ đọc giá thế giới bằng USD; bỏ câu chênh lệch; insight `chenh_lech` không đủ điều kiện |
| `hien_thi_theo_chi` là `null` | Đọc nhẫn theo lượng (`hien_thi`), ghi `can_duyet` |
| `hien_thi` của một loại giá đạt bị thiếu (`null`) | Bỏ phần đó, ghi `can_duyet`. Nếu là vàng miếng hoặc thế giới thì `ket_qua: khong_viet` (lỗi phiếu bước 2) |
| Lời quá dài | Bỏ câu tin chính sách trước, rồi rút câu nối. Không bỏ nhịp |
| Người duyệt chọn Sửa và nêu lý do | Bản làm lại đọc lý do, dùng phương án dự phòng nếu lý do là title/insight; không sửa số (sửa số phải quay lại bước 2, quy tắc 1 CLAUDE.md) |

## Ví dụ

- `van-mau.md`: bản tin mẫu đầy đủ 6 nhịp (số ngày mẫu 04-12) và câu mẫu cho từng tình huống.
- `examples/ngay-mau/ban-tin.json`: phiếu mẫu ngày 04-12 (insight chênh lệch, chưa có giá hôm trước).
- `test/ban-tin-1408.json`: phiếu số 14h08 + tab Giá giả lập nhiều ngày (insight chuỗi ngày, có tăng/giảm, theo chỉ).
- `test/kiem_thu_ban_tin.py`: các tình huống cho `kiem_ban_tin.py`. Chạy sau mỗi lần sửa code hay `quy-tac-viet.md`.
