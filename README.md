# Tin Vàng

Hệ thống tự làm video bản tin giá vàng buổi sáng (dọc 9:16), chạy bằng Claude Code trong app Claude trên máy tính của người dùng.

Một lần chạy đi qua các bước sau:
1. Đọc giá vàng SJC, DOJI, Bảo Tín Minh Châu, giá thế giới Kitco và tỷ giá Vietcombank.
2. Kiểm tra và đối chiếu số liệu.
3. Viết bản tin.
4. Viết kịch bản.
5. Dựng clip người dẫn trên HeyGen.
6. Hậu kỳ: chữ, bảng giá, phụ đề.
7. Giao lên Google Drive và Sheet, rồi gửi video vào chat để người duyệt chọn OK / Sửa / Bỏ.

Hệ thống không tự đăng lên kênh nào.

- **Cài đặt cho người mới:** [SETUP.md](SETUP.md)
- **Quy tắc cho Claude và cho người sửa repo:** [CLAUDE.md](CLAUDE.md)
- **Các bước:** `.claude/skills/<bước>/SKILL.md`
- **Cấu hình:** `config/settings.yaml` (dùng chung) và `config/tai-khoan.yaml` (riêng từng máy, không lên GitHub; mẫu `config/tai-khoan.mau.yaml`)

Repo công khai: ai cũng tải về và cài trên máy mình được, theo [SETUP.md](SETUP.md). Mỗi người dùng tài khoản HeyGen, Google của chính mình; không có tài khoản hay ID của ai trong repo.
