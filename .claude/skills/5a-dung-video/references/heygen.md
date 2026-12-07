# Gọi HeyGen để dựng clip người dẫn

Ghi theo công cụ HeyGen (connector) xem ngày 05-12-2026; tài khoản cập nhật 07-12-2026. HeyGen đổi công cụ thì sửa file này.

## Tài khoản

Mỗi bản cài dùng tài khoản HeyGen của người cài, nối qua connector HeyGen trong app Claude. Email, ID look, ID giọng nằm ở `config/tai-khoan.yaml > video.heygen` (và `video.tu_lieu`), không ghi ở đây. Cách lấy ID: `SETUP.md`, bước 5.
- Cần gói xuất được 1080p và không gắn logo HeyGen (bản gốc dùng gói Creator: 600 credit/tháng, video thử 06-12 đạt).
- Look: avatar người dẫn (digital twin hoặc avatar có sẵn), khung **dọc**. Một look cho mọi cảnh, kể cả cảnh góc nhìn HuyK (chốt 06-12).
- Giọng: giọng tiếng Việt của avatar; bộ máy đọc `heygen_voice`.
- Nền: nền có sẵn của look (chốt 05-12). Không gửi nền khác.

## Thứ tự gọi

1. **Xem bộ máy đọc của giọng**: công cụ `get_video_voice_capabilities` với giọng trong settings và ngôn ngữ tiếng Việt. Lấy bộ máy đọc (engine) được liệt kê; có `heygen_voice` thì dùng `heygen_voice`.
2. **Dựng clip**: công cụ `create_video_from_avatar`:

| Tham số | Giá trị |
|---|---|
| `avatarId` | `video.heygen.avatar_look_id` |
| `voiceId` | `video.heygen.giong_doc_id` |
| `script` | nguyên nội dung `bai-doc.txt` (không sửa) |
| `voiceSettings` | `engine_settings.engine_type` theo bước 1; tốc độ để mặc định 1 |
| `aspectRatio` | `dinh_dang.khung_hinh` của kịch bản (`9:16`) |
| `caption` | `{ "file_format": "srt" }`, **không** đặt `style` (để không in phụ đề lên hình) |
| `background` | không gửi (dùng nền của look) |
| `engine`, `resolution` | không gửi (để HeyGen chọn mặc định; gói Creator ra 1080p) |
| `title` | `Tin Vàng <ngay> <ma_lan_chay>` |

Không dùng `create_video_agent`, `text_to_video` hay các công cụ "dựng cảnh tự động": chúng tự viết lại lời hoặc thêm hình, sai quy tắc 1 CLAUDE.md.

3. **Chờ**: công cụ `get_video` với mã video, mỗi 30 giây, tối đa 20 phút. Khi xong, kết quả có link tải clip và link file phụ đề (`subtitle_url`).
4. **Không** gọi `show_video` trong lần chạy hằng ngày (clip còn qua 5b). Gọi tay thì được gửi clip vào chat để người duyệt xem.

## Lỗi hay gặp

| Lỗi | Làm gì |
|---|---|
| Bộ máy đọc không hợp với giọng | Chọn bộ máy khác trong danh sách ở bước 1, gửi lại một lần |
| Video lỗi "Voice engine not supported" sau khi dựng | Dựng lại một lần với bộ máy khác trong danh sách bước 1 (tốn thêm lượt) |
| Hết lượt / hết credit | Dừng, không thử lại, báo người duyệt |
| Look avatar báo không dùng được bộ dựng mặc định | Gửi lại một lần với `engine: { "type": "avatar_iii" }`, ghi `can_duyet` |

## Phát âm

Lời đọc đã được bước 4 đổi sang chữ ("SJC", "bốn số chín", "ao-xơ"...). Giọng đọc sai từ nào thì sửa bảng thay chữ ở `4-viet-kich-ban/references/cach-doc-so.md`, không sửa ở đây.

HeyGen có "brand glossary" (bảng phát âm riêng). Chưa dùng, để mọi luật đọc chỉ nằm một chỗ là skill 4.

## Mốc cảnh từ file phụ đề

File .srt chia bài đọc thành nhiều dòng ngắn, mỗi dòng có giờ bắt đầu và kết thúc. Code:
1. Tách bài đọc và file .srt thành từng chữ (bỏ dấu câu, chữ thường).
2. Gán cho mỗi chữ trong .srt một mốc giờ (chia đều thời gian của dòng chứa nó).
3. Cảnh N bắt đầu ở mốc của chữ đầu tiên thuộc cảnh N, kết thúc ở mốc chữ cuối cùng.
4. Khớp được dưới 95% số chữ thì bỏ, chuyển sang ước tính theo âm tiết.
