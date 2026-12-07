# Cài đặt Tin Vàng trên máy của bạn

Tài liệu này dành cho người **mới tải repo về** và muốn hệ thống chạy trên máy mình, bằng tài khoản của mình.

Sau khi cài xong, mỗi sáng máy của bạn sẽ tự làm:
- đọc giá vàng;
- viết bản tin;
- dựng video người dẫn trên **HeyGen của bạn**;
- hậu kỳ;
- cất lên **Google Drive và Sheet của bạn**;
- gửi video vào chat để bạn duyệt.

Không ai khác cần chia sẻ tài khoản cho bạn.

Thời gian cài lần đầu: khoảng 1–2 giờ, phần lớn là chờ cài phần mềm và tạo avatar trên HeyGen.

> Bạn không cần biết lập trình. Mọi chỗ cần làm trong repo, bạn có thể nhờ Claude (tab **Code** trong app Claude, mở đúng thư mục repo). Mỗi bước dưới đây có câu mẫu để nhờ Claude.

---

## Mục lục

0. Cần chuẩn bị gì
1. Tải repo về máy
2. Cài phần mềm nền (Homebrew, Python, FFmpeg, Node)
3. Cài đồ nghề của repo (`cai-dat.sh`)
4. Nối app Claude với Google và HeyGen
5. Chuẩn bị HeyGen: avatar, giọng, lấy ID
6. Tạo thư mục Drive và Sheet nhật ký, lấy ID
7. Chạy thử một bản
8. Cài lịch chạy hằng ngày
9. Dùng hằng ngày
10. Cập nhật bản mới từ GitHub
11. Chỉnh cho hợp với mình
12. Gặp sự cố
13. Phụ lục: cấu trúc Sheet, clip mẫu, các file cấu hình

---

## 0. Cần chuẩn bị gì

| Thứ | Yêu cầu | Ghi chú |
|---|---|---|
| Máy tính | **macOS** (bản gốc chạy trên MacBook chip Apple) | Windows / Linux chưa thử. Các lệnh trong tài liệu này viết cho Mac. |
| Ở đâu | Máy nằm ở **Việt Nam** (IP Việt Nam) | Trang SJC và Bảo Tín Minh Châu chặn truy cập từ nước ngoài / đám mây. |
| Ổ đĩa | Còn trống ít nhất **20 GB** | Mỗi lần chạy giữ bản gốc video và thư mục dựng tạm trên máy, có thể gần 1 GB một lần. Xem mục 12, "Đầy ổ đĩa". |
| App Claude | App Claude cho máy tính (desktop), gói trả phí có **Claude Code** (tab Code) và **Scheduled tasks** | Tải ở claude.ai/download. |
| Tài khoản GitHub | Được chủ dự án mời vào repo `tin-vang` (repo riêng tư) | Xem bước 1. |
| Tài khoản Google | Gmail / Google Workspace có Google Drive, Sheets, Docs | Dùng tài khoản của bạn. |
| Tài khoản HeyGen | Gói xuất được **1080p** và **không gắn logo** HeyGen (bản gốc dùng gói Creator) | Mỗi video tốn credit, xem bước 5. |
| Mật khẩu máy | Bạn tự gõ khi cài Homebrew | Không bao giờ gõ mật khẩu vào chat với Claude. |

---

## 1. Tải repo về máy

Repo `donaldnguyen1329/tin-vang` là repo **riêng tư (private)**:
- chỉ người được chủ dự án mời mới thấy và tải được;
- người khác mở link sẽ thấy lỗi 404.

1. Gửi tên tài khoản GitHub của bạn cho chủ dự án.
2. Chủ dự án mời bạn vào repo: Settings → Collaborators → Add people.
3. Mở email mời, hoặc vào github.com/notifications, rồi bấm **Accept invitation**.
4. Tải repo về. Cách dễ nhất là dùng **GitHub Desktop**:
   - cài từ desktop.github.com;
   - đăng nhập GitHub;
   - chọn File → Clone repository → `donaldnguyen1329/tin-vang`;
   - chọn nơi lưu, ví dụ thư mục `TinVang` trong thư mục người dùng.

   Hoặc dùng Terminal, nếu đã có `gh` (bước 2):
   ```bash
   gh auth login
   ```
   ```bash
   mkdir -p ~/TinVang && cd ~/TinVang && gh repo clone donaldnguyen1329/tin-vang
   ```

Từ đây gọi thư mục vừa tải về là **thư mục repo**, ví dụ `~/TinVang/tin-vang`.

---

## 2. Cài phần mềm nền

Mở **Terminal** (Spotlight: gõ "Terminal").

1. **Homebrew**, trình cài phần mềm cho Mac:
   - Kiểm tra bằng `brew --version`. Có số phiên bản hiện ra là đã có, bỏ qua bước này.
   - Chưa có thì làm theo hướng dẫn ở https://brew.sh. Lệnh cài sẽ hỏi **mật khẩu máy**: bạn tự gõ, chữ không hiện ra khi gõ là bình thường.
   - Cài xong, Homebrew in thêm 2 dòng lệnh "Next steps". Chạy cả 2 dòng đó.
2. **Python, FFmpeg, Node** (và `gh` nếu muốn dùng Terminal với GitHub):
   ```bash
   brew install python ffmpeg node gh
   ```
3. Kiểm tra. Mỗi lệnh phải in ra số phiên bản:
   ```bash
   python3 --version; ffmpeg -version | head -1; node --version
   ```

---

## 3. Cài đồ nghề của repo

Trong Terminal, đi vào thư mục repo rồi chạy script cài:
```bash
cd ~/TinVang/tin-vang
```
```bash
bash cai-dat.sh
```

Script làm 4 việc:
1. Tạo môi trường Python riêng `.venv` và cài thư viện trong `requirements.txt` (PyYAML, jsonschema).
2. Cài Playwright và Chromium cho bộ dựng hậu kỳ. Bước này tải khoảng 150 MB.
3. Tạo `config/tai-khoan.yaml` từ mẫu `config/tai-khoan.mau.yaml`, nếu chưa có.
4. Chạy kiểm máy `tong.py kiem-may`.

Lúc này kiểm máy sẽ còn báo **THIẾU** 4 ID: Sheet, Drive, look HeyGen, giọng HeyGen. Đó là đúng, vì bạn điền chúng ở bước 5–6.

> Mọi lệnh Python của repo đều gọi bằng `.venv/bin/python`, không gọi bằng `python3`. `python3` có sẵn trên Mac là bản cũ và thiếu thư viện.

---

## 4. Nối app Claude với Google và HeyGen

1. Mở app Claude, đăng nhập tài khoản Claude của bạn.
2. Vào **Settings → Connectors** và bật 4 connector, đăng nhập bằng **tài khoản của bạn**:
   - **Google Drive**
   - **Google Sheets**
   - **Google Docs**
   - **HeyGen**
3. Vào tab **Code** và mở thư mục repo (chọn thư mục `~/TinVang/tin-vang`).
4. Kiểm tra bằng cách gõ cho Claude:
   > Kiểm tra connector: liệt kê 3 file gần đây trên Google Drive của tôi, và cho tôi biết số credit còn lại trên HeyGen. Chỉ đọc, không tạo gì.

   Claude trả lời được cả hai là xong.

5. Kiểm tra trình duyệt trong app. Gõ:
   > Mở https://sjc.com.vn/gia-vang-online và https://btmc.vn/ bằng trình duyệt trong app, cho tôi biết có thấy bảng giá không.

   Không thấy bảng giá thì thường là do máy không ở Việt Nam, hoặc đang bật VPN. Tắt VPN rồi thử lại.

> **Không bao giờ** dán API key, token hay mật khẩu vào chat, vào repo hay vào `tai-khoan.yaml`. Connector trong app đã lo phần đăng nhập.

---

## 5. Chuẩn bị HeyGen: avatar, giọng, lấy ID

Bước 5a của hệ thống gửi lời đọc lên HeyGen để dựng clip người dẫn. Bạn cần 2 thứ trên **tài khoản HeyGen của bạn**:

1. **Avatar người dẫn ("look")**, khung **dọc** (9:16).
   - Có thể là digital twin của chính bạn (quay video mẫu theo hướng dẫn của HeyGen) hoặc một avatar có sẵn.
   - Bản gốc dùng một look cho mọi cảnh, với nền có sẵn của look.
2. **Giọng đọc tiếng Việt**, thường là giọng mặc định của avatar đó.

Lấy ID và ghi vào file tài khoản. Gõ cho Claude (tab Code, thư mục repo):
> Dùng connector HeyGen, liệt kê các avatar look và giọng tiếng Việt trong tài khoản của tôi (tên + ID). Tôi chọn look "<tên look>" và giọng "<tên giọng>". Ghi ID vào config/tai-khoan.yaml: video.heygen.avatar_look_id, video.heygen.giong_doc_id, và video.tu_lieu.nguoi_dan_huyk, video.tu_lieu.nguoi_dan_xuong (bằng avatar_look_id). Ghi email HeyGen của tôi vào video.heygen.tai_khoan. Không tạo video nào.

**Credit:** mỗi video người dẫn dài khoảng 50–70 giây.
- Xem credit trước và sau lần chạy thử ở bước 7 để biết một video tốn bao nhiêu.
- Một tháng chạy Thứ 2 – Thứ 6 là khoảng 22 video, cộng thêm vài bản làm lại.
- Hết credit thì bước 5a dừng và báo, không hỏng gì khác.

---

## 6. Tạo thư mục Drive và Sheet nhật ký, lấy ID

Bạn cần 2 bộ nơi giao trên Google của bạn: **bộ thật** dùng hằng ngày, và **bộ thử** dùng khi chạy thử.

| | Bộ thật | Bộ thử |
|---|---|---|
| Thư mục Drive | `TinVang` | `TinVang (THỬ)` |
| Google Sheet (nằm trong thư mục) | `Tin Vàng – Nhật ký` | `Tin Vàng – Nhật ký (THỬ)` |

Mỗi Sheet có 2 tab, **Lần chạy** và **Giá**, đúng cột và định dạng ở Phụ lục A. Nên để Claude tạo qua connector: connector chỉ sửa được file do chính nó tạo, nên tạo bằng Claude thì về sau Claude ghi, dọn được. Gõ cho Claude:
> Làm bước 6 trong SETUP.md: tạo trên Google Drive của tôi thư mục "TinVang" và trong đó Sheet "Tin Vàng – Nhật ký" có 2 tab "Lần chạy" và "Giá" đúng Phụ lục A (tiêu đề, định dạng, ô chọn, vi_VN, giờ Việt Nam). Rồi làm y hệt một bộ thử "TinVang (THỬ)" / "Tin Vàng – Nhật ký (THỬ)". Ghi 4 ID vào config/tai-khoan.yaml (noi_giao.drive_thu_muc_goc_id, noi_giao.sheet_id, noi_giao.thu.drive_thu_muc_goc_id, noi_giao.thu.sheet_id).

Sau đó điền nốt `nguoi_phu_trach.ten` trong `config/tai-khoan.yaml` (tên bạn) và chạy lại kiểm máy:
```bash
.venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py kiem-may
```
Phải ra `KET_QUA=dat`.

---

## 7. Chạy thử một bản

1. **Kiểm thử code** (không tốn HeyGen, không đụng Drive / Sheet; dùng tài khoản giả `test/tai-khoan-thu.yaml`):
   ```bash
   for t in validate ban_tin kich_ban dung_video hau_ki giao_hang tong; do .venv/bin/python test/kiem_thu_$t.py | tail -1; done
   ```
   Cả 7 dòng phải báo "đạt". Bộ `dung_video` và `hau_ki` có dòng "BỎ QUA | clip mẫu …" nếu bạn chưa có clip mẫu. Như vậy là bình thường, xem Phụ lục B.

2. **Chạy thử cả chuỗi** vào bộ thử. Trong tab Code, gõ:
   > chạy thử bản tin vàng

   Claude sẽ:
   - đọc giá, viết bản tin và kịch bản;
   - **hỏi bạn trước khi gửi lên HeyGen** (vì tốn credit), rồi dựng clip người dẫn và hậu kỳ;
   - giao vào thư mục `TinVang (THỬ)` và Sheet thử;
   - gửi video vào chat và hỏi **OK / Sửa / Bỏ**.

   Toàn bộ mất khoảng 15–30 phút, tùy HeyGen dựng nhanh hay chậm.

3. Xem video. Có chỗ chưa ưng thì chọn **Sửa** kèm một dòng lý do: Claude làm lại từ đúng bước.

---

## 8. Cài lịch chạy hằng ngày

Chỉ cài lịch sau khi đã có một bản thử bạn chấp nhận.

1. Chọn giờ và ngày chạy, ghi vào `config/tai-khoan.yaml`:
   ```yaml
   lich_chay:
     gio_chay: "08:00"            # nên trước giờ giao mục tiêu (09:00) ít nhất 45 phút
     ngay_chay: [0, 1, 2, 3, 4]   # 0 = Thứ 2 ... 6 = Chủ nhật; không nên chạy Thứ 7, CN
   ```
   Không nên chạy sớm hơn khoảng 8h: SJC thường cập nhật giá trong ngày khoảng 8h–8h35, chạy sớm quá thì bước 2 phải chờ thử lại.

2. Nhờ Claude tạo lịch. Trong tab Code, gõ:
   > Cài lịch chạy theo SETUP.md bước 8: tên "Bản tin vàng 8h", giờ và ngày theo config/tai-khoan.yaml > lich_chay, chạy trên máy này, trong thư mục repo, câu lệnh: cd vào thư mục repo, đọc CLAUDE.md, rồi "Chạy skill tin-vang-hang-ngay".

   Hoặc tự tạo trong app: thanh bên trái → **Scheduled** → New task. Điền như sau:
   - tên;
   - giờ, ngày;
   - thư mục repo;
   - câu lệnh như trên.

3. **Bật duyệt tự động** cho lịch: chế độ quyền **Auto** (Automatically approve). Không bật thì mỗi sáng lần chạy sẽ đứng chờ bạn bấm Allow.

4. Lúc tới giờ, máy phải **đang bật** và app Claude **đang mở**. Có 2 cách:
   - Tự bật máy và mở app Claude trước giờ chạy. Bản gốc làm cách này.
   - Để máy tự thức (Mac):
     - cắm sạc, không gập máy;
     - vào System Settings → Battery → Options, bật "Prevent automatic sleeping on power adapter when the display is off";
     - hẹn giờ thức bằng lệnh dưới đây trong Terminal (tự gõ mật khẩu máy), rồi kiểm bằng `pmset -g sched`:
       ```bash
       sudo pmset repeat wakeorpoweron MTWRF 07:55:00
       ```

   Không thoát app Claude. Đóng cửa sổ thì được.

5. App có thể lùi giờ chạy tới khoảng 15 phút để chia tải, ví dụ đặt 8h00 thì có thể chạy lúc 8h12. Như vậy là bình thường.

Nhiều người cùng cài thì **mỗi người một Drive, một Sheet riêng** (bước 6). Không trỏ 2 máy vào cùng một Sheet: skill tổng xem Sheet để quyết định có chạy hay không, nên 2 máy sẽ chặn nhau.

---

## 9. Dùng hằng ngày

- Sau giờ chạy khoảng 15–40 phút, chat nhận được tin nhắn gồm:
  - video nén để xem;
  - caption để đăng;
  - các điểm "cần xem kỹ";
  - đường dẫn **bản gốc trên máy** (bản nét nhất, dùng để đăng);
  - link Doc, Drive, Sheet.
- Trả lời bằng bảng chọn **OK / Sửa / Bỏ**:
  - **OK**: đăng nguyên video;
  - **Sửa** hoặc **Bỏ**: bắt buộc kèm 1 dòng lý do.

  Không thấy bảng chọn thì gõ "OK", "Sửa: …" hoặc "Bỏ: …".
- Nhận tin "chưa làm được" (dừng giữa chừng): đọc lý do, trả lời "quét lại" nếu muốn chạy lại.
- Quá giờ giao mà không có tin gì: máy chưa chạy (tắt, gập, app đóng). Mở máy, vào tab Code ở thư mục repo, gõ "chạy bản tin vàng hôm nay".
- Hệ thống **không tự đăng** lên kênh nào. Bạn tự đăng.
- Lý do Sửa / Bỏ được ghi lên Sheet. Đó là đầu vào để chỉnh skill về sau, nên ghi cụ thể.

---

## 10. Cập nhật bản mới từ GitHub

Khi chủ dự án báo có bản mới:
```bash
cd ~/TinVang/tin-vang && git pull
```
```bash
bash cai-dat.sh
```
Hoặc bấm **Fetch / Pull** trong GitHub Desktop rồi chạy lại `bash cai-dat.sh`.

- `config/tai-khoan.yaml` **không bị đè**, vì file này không nằm trên GitHub.
- Bạn đã sửa file nào khác (skill, `settings.yaml`) mà bản mới cũng sửa đúng chỗ đó thì `git pull` sẽ báo xung đột. Gõ cho Claude:
  > git pull báo xung đột, giúp tôi giữ thay đổi của tôi và nhận phần mới
- Sau khi cập nhật, chạy lại kiểm thử ở bước 7.1 cho chắc.

---

## 11. Chỉnh cho hợp với mình

Bản tải về là của bạn: bạn được sửa mọi thứ. Nhờ Claude sửa trong tab Code, nói rõ muốn đổi gì.

| Muốn đổi | Nằm ở |
|---|---|
| Giờ / ngày chạy | `config/tai-khoan.yaml > lich_chay`, rồi sửa lịch trong app (Scheduled) cho khớp |
| Avatar, giọng HeyGen | `config/tai-khoan.yaml > video.heygen`, `video.tu_lieu` |
| Nơi giao (Drive, Sheet) | `config/tai-khoan.yaml > noi_giao` |
| Nguồn giá, ngưỡng lệch, thời gian chờ thử lại, mức nén video, số ngày giữ video trên Drive | `config/settings.yaml` |
| Giọng văn, cách viết, tên thương hiệu trong bản tin (hiện là "HuyK") | `.claude/skills/3-viet-ban-tin/` (`van-mau.md`, `references/quy-tac-viet.md`), `.claude/skills/4-viet-kich-ban/` |
| Màu, chữ, hiệu ứng hậu kỳ | `.claude/skills/5b-hau-ki/bo-dung/wallstreet/` |
| Quy tắc chung cho mọi bước | `CLAUDE.md` |

Sửa skill hay code xong thì chạy lại kiểm thử ở bước 7.1. Ghi lại mình đã sửa gì, để lúc cập nhật bản mới (bước 10) còn biết.

---

## 12. Gặp sự cố

| Gặp gì | Làm gì |
|---|---|
| `kiem-may` báo THIẾU FFmpeg / Node / Chromium | Chạy lại `bash cai-dat.sh`, rồi làm theo dòng THIẾU |
| `kiem-may` báo THIẾU `tai-khoan.yaml` hoặc còn `CHƯA CÓ` | Làm lại bước 5–6 |
| `python3: No module named yaml` | Bạn gọi nhầm `python3`. Dùng `.venv/bin/python` |
| Bước 1 không đọc được SJC / BTMC | Tắt VPN; máy phải ở Việt Nam; thử mở trang bằng trình duyệt trong app (bước 4.5) |
| Bước 2 dừng vì "giá chưa cập nhật" | Bình thường khi chạy quá sớm, hoặc vào Thứ 7 / CN / ngày lễ. Đợi rồi trả lời "quét lại" |
| HeyGen hết credit | Nạp credit, rồi trả lời "chạy tiếp" |
| Connector Google / HeyGen không trả lời | App Claude → Settings → Connectors: đăng nhập lại |
| Lịch không chạy | Máy có bật và app có mở lúc tới giờ không? Lịch có ở chế độ Auto không? Xem Scheduled → lịch → các lần chạy |
| Lần chạy đứng chờ bấm Allow | Lịch chưa ở chế độ Auto (bước 8.3) |
| Đầy ổ đĩa | Mỗi lần chạy để lại `lan-chay/<ngày>/` trên máy, có thể gần 1 GB, phần lớn là thư mục dựng tạm `dung-*`. Xóa các ngày cũ đã đăng xong (giữ `video.mp4` nếu còn cần) |
| Muốn hỏi chung | Trong tab Code ở thư mục repo, hỏi Claude. Claude đọc `CLAUDE.md` và các skill nên biết hệ thống chạy thế nào |

---

## 13. Phụ lục

### A. Cấu trúc Sheet nhật ký

Sheet có **ngôn ngữ / vùng `vi_VN`** và **múi giờ `Asia/Ho_Chi_Minh`** (Google có thể hiện là Asia/Saigon). Dòng 1 của mỗi tab là tiêu đề: nền vàng nhạt, chữ đậm, cố định (freeze).

**Tab "Lần chạy"**: 24 cột, A → X, đúng thứ tự và đúng chữ:

`Ngày`, `Mã lần chạy`, `Loại bản`, `Làm lại từ`, `Bắt đầu`, `Giao lúc`, `Đúng giờ?`, `Nơi chạy`, `Kết quả lần chạy`, `Bước 1 · Thu thập`, `Bước 2 · Kiểm tra`, `Bước 3 · Bản tin`, `Bước 4 · Kịch bản`, `Bước 5a · Người dẫn`, `Bước 5b · Hậu kỳ`, `Cần xem kỹ trước khi đăng`, `Thư mục Drive`, `Google Doc`, `Clip người dẫn (HeyGen)`, `Title`, `Duyệt`, `Lý do Sửa/Bỏ`, `Duyệt lúc`, `Tính vào tỷ lệ đạt?`

- Mọi ô định dạng **chữ (Plain text)** và tự xuống dòng; cột P rộng khoảng 360px.
- Cột U (Duyệt) có ô chọn: `OK`, `Sửa`, `Bỏ`.

**Tab "Giá"**: 15 cột, A → O:

`Ngày`, `Mã lần chạy`, `Mã loại giá`, `Loại giá`, `Mua vào`, `Bán ra`, `Đơn vị`, `Giờ cập nhật trên trang`, `Nguồn`, `Nguồn thay thế`, `Link`, `Đối chiếu: mua vào`, `Đối chiếu: bán ra`, `Nguồn đối chiếu`, `Ghi chú`

- Cột E, F, L, M có định dạng số **`#,##0.###`**. Định dạng này giúp đọc lại số không bị nhầm (`133.500.000,`; `3.674,767`), nên **đừng đổi**.

Chi tiết từng cột: `.claude/skills/6-giao-hang/references/cot-tab-lan-chay.md` và `cot-tab-gia.md`.

### B. Clip mẫu `test/nguoi-dan-mau.mp4` là gì

- Đây là **một clip người dẫn HeyGen thật** (khoảng 100 MB), chỉ dùng để **kiểm thử và thử hậu kỳ mà không tốn credit HeyGen**: dựng lại bước 5b trên một clip có sẵn, kiểm mốc cảnh, thử bộ dựng mới.
- Lần chạy hằng ngày **không dùng** clip này.
- Clip không có trên GitHub vì quá giới hạn 100 MB một file. Thiếu clip thì kiểm thử chỉ "BỎ QUA" vài mục, mọi thứ khác vẫn chạy.
- Muốn có clip của riêng bạn: sau lần chạy thử đầu tiên ở bước 7, chép clip người dẫn của lần đó vào `test/`:
  ```bash
  cp "$(ls -d lan-chay/*/*/ | tail -1)nguoi-dan.mp4" test/nguoi-dan-mau.mp4
  ```

### C. Các file cấu hình

| File | Có trên GitHub? | Chứa gì | Ai sửa |
|---|---|---|---|
| `config/settings.yaml` | có | Thông số dùng chung: nguồn giá, ngưỡng, quy đổi, định dạng video, nén, giờ chạy mặc định | người phụ trách của từng máy (bản của mình); chủ dự án (bản gốc) |
| `config/tai-khoan.mau.yaml` | có | Mẫu file tài khoản | chủ dự án |
| `config/tai-khoan.yaml` | **không** | ID HeyGen, Drive, Sheet, email, lịch riêng của máy này | bạn |
| `test/tai-khoan-thu.yaml` | có | Tài khoản giả cho kiểm thử | không cần sửa |
| `lan-chay/` | **không** | Thư mục làm việc của các lần chạy, bản gốc video | hệ thống tự ghi |

Code đọc `settings.yaml` rồi đè lên bằng `tai-khoan.yaml`: khóa nào có trong `tai-khoan.yaml` thì giá trị ở đó được dùng.
