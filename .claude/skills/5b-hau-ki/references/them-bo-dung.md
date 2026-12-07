# Thêm, thử, đổi bộ dựng

Một **bộ dựng** = skill/repo edit + file hướng dẫn `references/bo-dung/<ma>.md` + code nối `bo-dung/<ma>/`. 5b gọi bộ dựng ghi ở `settings.yaml > video.hau_ki.bo_dung`.

## Hợp đồng mọi bộ dựng phải theo

- **Nhận**: clip người dẫn sạch, `kich-ban.json`, `moc-loi.json` (5b dựng sẵn), phong cách trong settings.
- **Giao**: `video.mp4` (khung, độ phân giải theo định dạng của skill 4, giữ tiếng gốc) + danh sách số đã hiện (`so_tren_man_hinh`) để 5b kiểm.
- **Không**: tự viết chữ, tự đổi số, tự đoán giờ lời nói, gọi dịch vụ ngoài tốn tiền mà chưa ghi trong file bộ dựng.

## Thêm một skill edit mới (vd repo mới tìm được)

1. Người duyệt gửi skill (file .zip hoặc thư mục). Claude đọc toàn bộ: làm gì, cần cài gì, giấy phép, có gọi dịch vụ ngoài không.
2. Chép nguyên vào `.claude/skills/<ten-skill>/`. Không sửa bên trong.
3. Viết `references/bo-dung/<ma>.md` theo mẫu file `wallstreet.md`: nguồn, cần cài gì, lựa chọn thẩm mỹ đã chốt, chỉnh tiếng Việt, bảng kiểu cảnh → hiệu ứng, lỗi đã biết.
4. Viết code nối `bo-dung/<ma>/`: đọc kịch bản + `moc-loi.json`, sinh đầu vào cho skill đó, gọi dựng, trả video + danh sách số.
5. Dựng thử trên `test/nguoi-dan-mau.mp4` + kịch bản mẫu. Chạy `kiem` của 5b. Gửi người duyệt video + bảng khung hình.
6. Người phụ trách đồng ý thì đổi settings. Muốn so: dựng cùng clip bằng 2 bộ dựng, gửi cả hai.

## Học mẫu video ref

Người duyệt gửi video hoặc link mẫu. Claude tách khung hình (bố cục, cỡ chữ, màu, nhịp xuất hiện, chuyển cảnh), ghi vào `4-viet-kich-ban/references/ref-dung-hinh.md`, rồi xếp mức:

| Mức | Mẫu khác thế nào | Làm |
|---|---|---|
| 1 | Cùng kiểu hiệu ứng, khác màu, font, cỡ, nền | Thêm một phong cách trong file bộ dựng đang có |
| 2 | Có hiệu ứng bộ dựng chưa có | Viết thêm hiệu ứng trong bộ dựng đó |
| 3 | Cần thứ bộ dựng không làm được (cắt nhiều cảnh quay, 3D, ảnh AI…) | Tìm skill/công cụ khác → bộ dựng mới |

Bố cục khác hẳn (chữ ở đâu, cảnh chia thế nào) là định dạng mới ở skill 4, không phải ở 5b.
