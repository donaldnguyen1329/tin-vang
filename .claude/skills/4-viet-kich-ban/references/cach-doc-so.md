# Cách đọc số và chữ cho giọng máy

`kiem_kich_ban.py` đọc file này để sinh `loi_doc` từ `loi_hien_thi`. Claude **không** tự viết lời đọc. Màn hình, phụ đề và Google Doc vẫn dùng chữ số gốc; chỉ giọng máy nhận `loi_doc`.

Lời đọc chỉ **đổi cách viết**, không đổi giá trị: "131,5 triệu" và "một trăm ba mươi mốt phẩy năm triệu" là cùng một số. Code kiểm thử từng luật dưới đây.

**Giọng đọc sai một từ:** thêm 1 dòng vào bảng thay chữ, chạy lại `.venv/bin/python test/kiem_thu_kich_ban.py`.

## Thứ tự đổi

1. Thay chữ theo bảng thay chữ (cụm dài trước, cụm ngắn sau).
2. Số hiệu văn bản (tin chính sách) và ngày:
   - `24/2012/NĐ-CP` → "hai mươi bốn năm hai nghìn không trăm mười hai" (bỏ phần ký hiệu chữ khi đọc; màn hình, phụ đề giữ nguyên).
   - Ngày đủ `15/01/2025` → "mười lăm tháng một năm hai nghìn không trăm hai mươi lăm".
   - Số hiệu không ký hiệu `06/2024` → "sáu năm hai nghìn không trăm hai mươi bốn".
   - Ngày dạng `dd/mm` → "<ngày> tháng <tháng>": `04/12` → "bốn tháng mười hai"; `28/11` → "hai mươi tám tháng mười một".
3. Phần trăm trong ngoặc `(x%)` → ", tương đương <x> phần trăm," (bỏ dấu phẩy cuối nếu ngay sau là dấu câu): "giảm 2 triệu đồng/lượng (1,45%) so với hôm qua" → "giảm hai triệu đồng một lượng, tương đương một phẩy bốn mươi lăm phần trăm, so với hôm qua".
4. Phần trăm không ngoặc `x%` → "<x> phần trăm".
5. Số → chữ, theo luật đọc số.
6. Kiểm: lời đọc không còn chữ số, `/`, `%`, `(`, `)`. Còn thì báo lỗi kèm cụm đó.

## Luật đọc số

- Dấu chấm là phân cách nghìn (bỏ khi đọc), dấu phẩy là dấu thập phân (đọc "phẩy"). Đúng cách `validate.py` viết `hien_thi`.
- Số nguyên đọc kiểu Việt: "mốt" (21 → hai mươi mốt, trừ 11), "lăm" (15, 25 …, trừ 5 đứng một mình hay sau "trăm linh"), "linh" khi hàng chục là 0 (105 → một trăm linh năm), "không trăm" khi nhóm nghìn sau ít hơn 100 (3.043 → ba nghìn không trăm bốn mươi ba). Số 4 đọc "bốn".
- Phần thập phân: bỏ số 0 ở cuối khi đọc (giá trị không đổi): `3.643,10` → "ba nghìn sáu trăm bốn mươi ba phẩy một". Phần thập phân bắt đầu bằng 0 thì đọc từng chữ số: `0,05` → "không phẩy không năm". Còn lại đọc như số nguyên: `1,45` → "một phẩy bốn mươi lăm".
- Đơn vị lớn: nghìn, triệu, tỷ.

## Bảng thay chữ

Code đọc các dòng của bảng này. Cột "Viết" và "Đọc" để trong dấu `` ` ``. Phân biệt hoa thường.

| Viết | Đọc | Trạng thái |
|---|---|---|
| `9999` | `bốn số chín` | Đặt 04-12 |
| `đồng/lượng` | `đồng một lượng` | Đặt 04-12 |
| `đồng/chỉ` | `đồng một chỉ` | Đặt 04-12 |
| `USD/ounce` | `đô la Mỹ một ao-xơ` | TẠM, chờ thử giọng HeyGen |
| `đồng/USD` | `đồng một đô la Mỹ` | Phòng khi có; lời bản tin không đọc tỷ giá |
| ` – ` | `, ` | Đặt 04-12 |

## Chờ thử giọng HeyGen (chưa áp dụng)

Thử ở lần dựng HeyGen đầu tiên (phiên skill 5). Đọc sai thì chuyển lên bảng thay chữ.

| Viết | Cách đọc dự kiến |
|---|---|
| `SJC` | ét giê xê |
| `DOJI` | Đô-gi |
| `HuyK` | Huy Ka |
| `Kitco` | Kít-cô (lời hiện không đọc Kitco) |
