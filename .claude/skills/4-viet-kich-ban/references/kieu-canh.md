# Kiểu cảnh và tư liệu

Thư viện dùng chung cho mọi định dạng. File định dạng chọn kiểu cảnh và tư liệu từ đây. **Thêm kiểu cảnh, tư liệu mới: thêm 1 dòng** (code kiểm mã theo hai bảng này).

## Kiểu cảnh

| Mã | Mô tả | Hợp với nhịp | Chữ trên màn hình | Học từ |
|---|---|---|---|---|
| `mo_bai_so_lon` | Nền tối, ảnh thỏi vàng, insight bằng chữ lớn (3D nếu làm được), người dẫn nói thẳng camera | `hook` | ngày (trên), insight (giữa) | Bộ ref A1.1; Kiến Thức Kinh Tế |
| `bang_gia` | Bảng giá tự dựng, giờ chốt, mũi tên tăng giảm, nguồn dưới bảng, các hãng ngang nhau | `gia_hien_tai` | bảng + dòng nguồn | Thư Viện Pháp Luật (ref 5) |
| `nguoi_dan_va_so` | Người dẫn + một hai con số lớn bật theo lúc đọc | `the_gioi_chenh_lech` | số + thay đổi; nguồn · giờ | Kiến Thức Kinh Tế |
| `cau_hoi_va_so` | Icon dấu hỏi khi đặt câu hỏi, rồi các con số trả lời hiện lần lượt | `insight` | câu hỏi (trên), số (giữa) | Kiến Thức Kinh Tế |
| `goc_nhin_xuong` | Người dẫn trong bối cảnh xưởng / tiệm HuyK, nhãn "góc nhìn" | `goc_nhin_huyk` | nhãn | Bộ ref A1.1 (khác biệt với kênh chỉ đọc giá) |
| `ket_logo` | Người dẫn, lời mời theo dõi, câu lưu ý giá. Không logo (05-12, quyết định 25); giữ tên mã để các bước sau không phải sửa | `ket` | nhãn + câu lưu ý | Bộ ref A1.1 |

## Tư liệu

Mã tư liệu là tên chung, không gắn công cụ. ID thật trên HeyGen (hay công cụ khác) ghi ở `settings.yaml > video.tu_lieu`, bước 5 đọc. Chưa có ID thì bước 5 xử lý (dùng nền trơn / bỏ ảnh), bước 4 vẫn ghi mã.

| Mã | Vai trò | Mô tả | Hiện có trên HeyGen (tài khoản bản gốc, xem 07-12-2026) |
|---|---|---|---|
| `nguoi_dan_huyk` | `nguoi_dan` | Người dẫn HuyK, khung chính | Look "Ban Tin Vang Daily Test -- 1" (digital twin, dọc, nền xưởng có sẵn) |
| `nguoi_dan_xuong` | `nguoi_dan` | Người dẫn trong bối cảnh xưởng | Cùng look với `nguoi_dan_huyk` (chốt 06-12: một look cho mọi cảnh) |
| `nen_toi` | `nen` | Nền tối trơn hoặc vân kim loại | Không dùng trên HeyGen (giữ nền của look); nền phần chữ do bộ dựng 5b lo |
| `anh_thoi_vang` | `anh` | Ảnh thỏi / nhẫn vàng, có quyền sử dụng | Chưa có. Ưu tiên ảnh HuyK tự chụp; 5b bỏ ảnh khi chưa có |
| `icon_dau_hoi` | `icon` | Icon dấu hỏi | Không cần trên HeyGen; 5b dựng bằng chữ "?" lớn |

Luật tư liệu (quy định A1): hình, ảnh tách nền, nhạc phải có quyền sử dụng. Không chụp lại bảng giá của trang khác. Ảnh nền AI chỉ để tham khảo nhịp; HuyK ưu tiên cảnh xưởng thật.
