# Tin Vàng: quy tắc dự án

Claude đọc file này mỗi lần làm việc trong repo, dù là lần chạy hằng ngày hay lần sửa code.
File chỉ chứa **quy tắc áp dụng cho mọi bước**. Quy tắc về nội dung (bản tin nói gì, phạm vi tin, nhận định, cách dẫn nguồn) nằm trong SKILL.md của bước tương ứng.

Mỗi thông tin chỉ nằm một chỗ:

| Loại thông tin | Nằm ở |
|---|---|
| Nguồn giá, ngưỡng lệch, giờ chạy mặc định, số lần thử lại | `config/settings.yaml` (dùng chung, có trên GitHub) |
| Tài khoản, ID HeyGen/Drive/Sheet, giờ / ngày chạy riêng của từng máy | `config/tai-khoan.yaml` (riêng từng người, không lên GitHub; mẫu `config/tai-khoan.mau.yaml`) |
| Mẫu "phiếu giao việc" (file JSON truyền giữa các bước) | `schemas/` |
| Cách làm từng bước và quy tắc nội dung | `.claude/skills/<bước>/SKILL.md` |
| Một ngày mẫu hoàn chỉnh để đối chiếu | `examples/ngay-mau/` |
| Hướng dẫn cài đặt cho người mới | `SETUP.md` |

Một thông số chỉ vào `settings.yaml` khi đạt ít nhất 1 trong 3 điều kiện:
1. Code đọc nó.
2. Từ 2 bước trở lên dùng nó.
3. Là ID / tài khoản của công cụ bên ngoài (HeyGen, Drive, Sheet, GitHub). Loại này nằm ở `tai-khoan.yaml`, không ở `settings.yaml`.

Code đọc `settings.yaml` rồi đè lên bằng `tai-khoan.yaml` (cùng tên khóa). Trong các SKILL.md, "`settings.yaml > noi_giao.sheet_id`" v.v. là giá trị sau khi đã gộp 2 file.

Không đạt điều kiện nào thì để trong SKILL.md (hoặc `references/`, hằng số trong code) của bước dùng nó.

## Dự án làm gì

Mỗi sáng hệ thống tự làm một video bản tin thị trường vàng, giao cho người duyệt trước 9h. Người duyệt xem, duyệt rồi tự đăng. Repo công khai trên GitHub (chủ dự án quyết định 07-12): không bao giờ đưa tài khoản, ID, email hay dữ liệu lần chạy lên repo.

Repo là một **khung**: mỗi người tải về, cài trên máy tính của mình, dùng tài khoản HeyGen, Google Drive / Sheet / Docs của mình (ghi trong `config/tai-khoan.yaml`), tự đặt lịch chạy. Cách cài: `SETUP.md`.

Hai vai trò (thường là cùng một người):
- **Người phụ trách**: người cài và giữ bản cài trên máy mình, quyết định cấu hình, chỉnh skill.
- **Người duyệt**: người nhận video mỗi sáng, chọn OK / Sửa / Bỏ và tự đăng.

Các ghi chú "chốt 04-12", "quyết định 07-12" trong repo là lúc quyết định ở bản gốc.

Lần chạy hằng ngày do Claude scheduled task gọi: "Chạy skill tin-vang-hang-ngay". Skill tổng gọi các bước theo đúng thứ tự:

1. `1-thu-thap`: lấy giá và tin, ghi `data.json`
2. `2-kiem-tra`: chạy `validate.py` để đối chiếu 2 nguồn và giá hôm qua, rồi tính tăng/giảm
3. `3-viet-ban-tin`: viết bản tin, ghi `ban-tin.json`
4. `4-viet-kich-ban`: viết kịch bản chia cảnh, ghi `kich-ban.json`
5a. `5a-dung-video`: dựng clip người dẫn đọc lời bằng công cụ ghi trong `settings.yaml` (hiện là HeyGen)
5b. `5b-hau-ki`: hậu kỳ (chữ, bảng giá, phụ đề) bằng bộ dựng ghi trong `settings.yaml`, ra mp4 hoàn chỉnh
6. `6-giao-hang`: nén video, lưu bản nén và JSON lên Drive, tạo Google Doc, ghi Sheet, gửi bản nén vào chat kèm đường dẫn bản gốc trên máy chạy, rồi hỏi duyệt

Mỗi bước chỉ đọc phiếu của bước trước và chỉ ghi phiếu của chính nó. Không bước nào làm việc của bước khác.

## Quy tắc

### 1. Không tự gõ số
- Mọi con số về giá, chênh lệch, phần trăm và tỷ giá phải chép nguyên từ `data.json` hoặc lấy từ kết quả của `validate.py`.
- Claude không tự tính nhẩm, làm tròn, đổi đơn vị hay ước lượng. Nếu bản tin cần một con số mà phiếu chưa có thì sửa `validate.py` để nó tính ra con số đó.
- Con số trong bản tin, kịch bản, video và Google Doc phải khớp từng chữ số với phiếu.
- Hiệu ứng số chạy được phép nếu con số dừng lại đúng chuỗi trong phiếu và đứng yên tới hết cảnh; số trung gian chỉ hiện trong lúc chạy.
- Khi người duyệt đưa ra con số đúng để sửa, con số đó được ghi vào `data.json` với nguồn là "người duyệt cung cấp", rồi chạy lại từ bước kiểm tra. Không sửa thẳng con số trong bản tin.

### 2. Lỗi số liệu thì dừng
Các trường hợp sau là lỗi số liệu:
- Hai nguồn lệch nhau quá ngưỡng ghi trong `settings.yaml`.
- Thiếu giá của một loại vàng bắt buộc theo dõi.
- Giá chưa được cập nhật trong ngày hôm nay.
- Một phiếu JSON không đúng mẫu trong `schemas/`.

Xử lý theo thứ tự:
1. **Nếu lỗi là "giá chưa cập nhật"**: tự thử lại, số lần và khoảng cách giữa các lần lấy từ `settings.yaml`.
2. **Nếu vẫn lỗi, hoặc gặp lỗi loại khác**: dừng cả lần chạy, không làm video. Ghi trạng thái lỗi vào tab "Lần chạy" và lưu các phiếu đã có lên Drive.
3. **Báo người duyệt**: nói rõ bước nào lỗi và vì sao, rồi **đề xuất quét lại**. Chỉ chạy lại khi người duyệt đồng ý.

Không làm tiếp bằng dữ liệu đoán, dữ liệu hôm qua hay một nguồn không có trong `settings.yaml`.
Thiếu `config/tai-khoan.yaml` hoặc file còn `CHƯA CÓ` ở ID cần dùng thì dừng ở bước kiểm máy, không gọi HeyGen.
Một công cụ (HeyGen, Drive, Docs, Sheets) không phản hồi thì thử lại 1 lần. Vẫn không được thì xử lý như lỗi số liệu.

### 3. Mỗi ngày một bản, hệ thống không tự làm thêm
- Trước khi chạy, xem tab "Lần chạy". Nếu hôm nay đã có bản giao thành công thì không chạy nữa, chỉ báo là đã có bản.
- Hệ thống không tự làm bản thứ hai, bản rút gọn hay bản dự phòng.
- Bản làm lại chỉ có khi người duyệt yêu cầu (chọn Sửa/Bỏ hoặc đồng ý quét lại). Mỗi bản làm lại là **một dòng mới** trong tab "Lần chạy", không ghi đè dòng cũ.

### 4. Giao video và duyệt
- Mỗi lần giao gồm 4 thứ: bản nén mp4 trên Drive (giữ số ngày ghi trong `settings.yaml`, hiện 15 ngày), link clip người dẫn trên công cụ dựng người dẫn (chưa có chữ, bảng giá), Google Doc, và bản nén gửi thẳng vào chat.
- Bản gốc để đăng giữ trên máy chạy; tin nhắn giao ghi đường dẫn tới bản gốc.
- Gửi xong mới hỏi duyệt, đây là việc cuối cùng của lần chạy. Người duyệt chọn **OK / Sửa / Bỏ**.
  - **OK** nghĩa là đăng nguyên video, không sửa gì.
  - **Sửa** hoặc **Bỏ** thì bắt buộc kèm một dòng lý do. Claude hỏi cần sửa gì rồi làm lại. Với Bỏ, chỉ làm lại khi người duyệt yêu cầu.
- Claude ghi lựa chọn và lý do lên tab "Lần chạy". Nếu chat và Sheet lệch nhau thì lấy Sheet làm chuẩn.
- Hết ngày mà chưa có lựa chọn thì để trống, sáng hôm sau nhắc người duyệt. Không bao giờ tự điền OK.
- Hệ thống không tự đăng lên bất kỳ kênh nào. Người duyệt tự đăng.

### 5. Đo tỷ lệ đạt
- Tỷ lệ đạt = số bản đầu tiên trong ngày được chọn OK / số bản đầu tiên trong ngày đã được duyệt.
- Bản làm lại vẫn được ghi nhưng không tính vào tỷ lệ. Bản chưa duyệt cũng không tính.
- Mốc để cân nhắc tự đăng: đủ 100 bản đầu tiên đã duyệt và tỷ lệ đạt trên 95%. Khi đạt mốc thì báo người duyệt. Việc tự đăng chỉ được thiết kế khi người phụ trách quyết định.

### 6. Chạy theo lịch thì không hỏi, không tự sửa
- Lần chạy hằng ngày không có ai ngồi xem. Gặp chỗ không rõ thì làm theo `settings.yaml` và SKILL.md. Nếu vẫn không rõ thì dừng và báo theo quy tắc 2, không đứng chờ câu trả lời.
- Ngoại lệ duy nhất là câu hỏi duyệt ở cuối, theo quy tắc 4, hỏi sau khi mọi thứ đã được giao xong.
- Lần chạy hằng ngày không sửa `CLAUDE.md`, `settings.yaml`, `tai-khoan.yaml`, `schemas/` hay bất kỳ SKILL.md nào.

### 7. Ngày giờ
- Múi giờ luôn là Asia/Ho_Chi_Minh.
- Ngày viết dạng `YYYY-MM-DD`, dùng cho tên thư mục Drive `/TinVang/<ngày>/`, tên file và cột ngày trong Sheet.

### 8. Bảo mật
Không ghi API key, mật khẩu hay token vào repo, phiếu JSON, Google Doc, Sheet hay chat.

## Quyền sửa

- **Bản gốc trên GitHub** (repo công khai của chủ dự án): chỉ chủ dự án đưa thay đổi lên. Người khác muốn góp thay đổi thì gửi cho chủ dự án.
- **Bản tải về trên máy mỗi người**: người phụ trách của máy đó được sửa mọi thứ cho hợp với mình (`CLAUDE.md`, `settings.yaml`, skill, code, lịch chạy). Sửa xong nên ghi lại đã sửa gì, vì sao; khi lấy bản mới từ GitHub thì chỗ đã sửa có thể bị đè, xem `SETUP.md` mục "Cập nhật".
- **tai-khoan.yaml**: chỉ người phụ trách của máy đó điền và sửa.
- Claude chỉ sửa các file trên trong phiên làm việc có người phụ trách ngồi cùng, không sửa trong lần chạy theo lịch (quy tắc 6).

## Khi sửa repo

- Người phụ trách có thể không lập trình. Claude viết toàn bộ code và skill, rồi giải thích thay đổi bằng lời thường: sửa gì, vì sao, ảnh hưởng tới bước nào.
- Đổi mẫu phiếu trong `schemas/` thì cập nhật luôn file mẫu trong `examples/ngay-mau/` và các SKILL.md đọc hoặc ghi phiếu đó.
- Thêm cấu hình mới thì đặt vào `settings.yaml` (dùng chung) hoặc `tai-khoan.yaml` (riêng từng máy: ID, tài khoản, lịch), không ghi cứng vào skill. Thêm khóa vào `tai-khoan.yaml` thì thêm luôn vào `tai-khoan.mau.yaml` và `test/tai-khoan-thu.yaml`.
- Lý do Sửa/Bỏ trong Sheet là đầu vào để cải thiện skill. Khi sửa skill thì xem các lý do này trước.
- Không đưa tên, email, ID tài khoản của người cụ thể vào file có trên GitHub; những thứ đó chỉ nằm ở `tai-khoan.yaml`.
- Viết bằng tiếng Việt. Tên file và thư mục viết không dấu, nối bằng gạch ngang.
