#!/usr/bin/env python3
"""Kiểm thử giao_hang.py (bước 6): nén, dòng tab Giá, dòng tab Lần chạy, Doc + tin nhắn, phiếu giao-hang.json, duyệt.
Không gọi Drive / Sheets / Docs. Video giả do FFmpeg tạo.
Chạy từ thư mục gốc repo:  .venv/bin/python test/kiem_thu_giao_hang.py"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import os
os.environ["TINVANG_TAI_KHOAN"] = str(Path(__file__).resolve().parent / "tai-khoan-thu.yaml")  # tài khoản giả, không dùng tài khoản thật

import yaml

GOC = Path(__file__).resolve().parent.parent
GH = GOC / ".claude/skills/6-giao-hang/giao_hang.py"
MAU = GOC / "examples/ngay-mau"
sys.path.insert(0, str(GOC / ".claude/skills/6-giao-hang"))
import giao_hang  # noqa: E402

ds = []
TMP = Path(tempfile.mkdtemp(prefix="kt6-"))
LINK = ["--link", "thu_muc=https://drive/F", "--link", "doc=https://docs/D", "--link", "video=https://drive/V",
        "--link", "sheet=https://sheets/S"]


def bao(ten, ok, chi_tiet=""):
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | {ten}" + (f"\n       {str(chi_tiet)[-700:]}" if not ok and chi_tiet else ""))
    ds.append(bool(ok))


def chay(*args):
    r = subprocess.run([sys.executable, str(GH), *map(str, args)], capture_output=True, text=True, cwd=GOC)
    return r.returncode, r.stdout + r.stderr


def doc(t, ten):
    p = t / ten
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def video_gia(p, giay=6, w=90, h=160):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s={w}x{h}:d={giay}",
                    "-f", "lavfi", "-i", f"sine=frequency=300:duration={giay}", "-shortest",
                    "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(p)], check=True)


def lan(ma="2026-12-04-01", **them):
    x = {"phien_ban_mau": "1.0", "ngay": "2026-12-04", "ma_lan_chay": ma, "kieu_goi": "lich", "may": "máy chạy",
         "bat_dau": "2026-12-04T08:00:00+07:00", "loai_ban": "dau_tien", "lam_lai_tu": None, "cac_buoc": [], "lan_quet": 1,
         "dung_o_buoc": None, "ly_do_dung": None, "nhac_chua_duyet": [], "ket_thuc": None, "ket_qua": None}
    x.update(them)
    return x


def tao(ten, phieu=("data", "ban-tin", "kich-ban", "nguoi-dan", "video"), lc=None, sua=None):
    t = TMP / ten
    t.mkdir()
    for f in phieu:
        x = json.loads((MAU / f"{f}.json").read_text(encoding="utf-8"))
        if sua and f in sua:
            sua[f](x)
        (t / f"{f}.json").write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
    if lc:
        (t / "lan-chay.json").write_text(json.dumps(lc, ensure_ascii=False), encoding="utf-8")
    return t


# --- 1. nen ---
t = tao("nen")
video_gia(t / "video.mp4")
ma, out = chay("nen", "--thu-muc", t)
vn = doc(t, "video-nen.json")
bao("nén: ra video-nen.mp4 cùng khung, có tiếng, thời lượng lệch ≤ 0,1 giây", ma == 0 and (t / "video-nen.mp4").exists()
    and vn["dat"] and vn["do_phan_giai"] == "90x160", out)
ma, out = chay("nen", "--thu-muc", tao("nen-thieu"))
bao("nén: không có video.mp4 → không đạt", ma == 1, out)
st = giao_hang.doc_settings()
st["noi_giao"]["nen_video"]["toi_da_mb"] = 0.0001
p_st = TMP / "st-nho.yaml"; p_st.write_text(yaml.safe_dump(st, allow_unicode=True), encoding="utf-8")
t = tao("nen-to"); video_gia(t / "video.mp4")
ma, out = chay("nen", "--thu-muc", t, "--settings", p_st)
bao("nén: vượt dung lượng tối đa → nén lại crf +4 một lần, vẫn vượt thì không đạt", ma == 1 and doc(t, "video-nen.json")["crf"] == 31, out)

# --- 2. dong-gia ---
t = tao("gia")
ma, out = chay("dong-gia", "--thu-muc", t)
g = doc(t, "dong-gia.json")
data = json.loads((MAU / "data.json").read_text(encoding="utf-8"))
bao("tab Giá: 6 dòng × 15 cột, tiêu đề khớp settings cot_tab_gia", ma == 0 and len(g["hang"]) == 6
    and all(len(h) == 15 for h in g["hang"]) and all(v in g["tieu_de"] for v in st["noi_giao"]["cot_tab_gia"].values()), out)
so = {h[2]: h for h in g["hang"]}
kt = {x["ma"]: x for x in data["kiem_tra"]["gia"]}
bao("tab Giá: số chép nguyên từ kiem_tra.gia (sau quy đổi), không làm tròn",
    all(so[m][4] == (kt[m]["mua_vao"] if kt[m]["mua_vao"] is not None else "") and so[m][5] == kt[m]["ban_ra"] for m in so)
    and so["the_gioi"][12] == 3674.767, so)
bao("tab Giá: ghi chú thế giới có Bid/Ask + đối chiếu; SJC 'Đối chiếu bán ra khớp'; tỷ giá 'Chỉ lấy bán ra'",
    so["the_gioi"][14].startswith("Mua vào = Bid, bán ra = Ask") and "khớp" in so["sjc_mieng"][14]
    and so["ty_gia_usd"][14].startswith("Chỉ lấy bán ra"), [so[m][14] for m in so])


def bo_btmc(d):
    x = next(g for g in d["kiem_tra"]["gia"] if g["ma"] == "nhan_btmc")
    x.update(ket_qua="bo", ly_do="trang không mở được", mua_vao=None, ban_ra=None)
    y = next(g for g in d["kiem_tra"]["gia"] if g["ma"] == "sjc_mieng")
    y.update(la_nguon_thay_the=True, nguon="DOJI", canh_bao_bien_dong=True)


t = tao("gia-bo", sua={"data": bo_btmc})
chay("dong-gia", "--thu-muc", t)
so = {h[2]: h for h in doc(t, "dong-gia.json")["hang"]}
bao("tab Giá: loại bị bỏ vẫn có dòng, ô giá trống, lý do ở Ghi chú", so["nhan_btmc"][4] == "" and so["nhan_btmc"][5] == ""
    and "Bỏ: trang không mở được" in so["nhan_btmc"][14], so["nhan_btmc"])
bao("tab Giá: nguồn thay thế → cột J 'Có' + ghi chú; cờ biến động ghi chú", so["sjc_mieng"][9] == "Có"
    and "Nguồn thay thế" in so["sjc_mieng"][14] and "biến động" in so["sjc_mieng"][14], so["sjc_mieng"])
t = tao("gia-dung", sua={"data": lambda d: d["kiem_tra"].update(ket_luan="dung")})
ma, out = chay("dong-gia", "--thu-muc", t)
bao("tab Giá: bước 2 không đạt → không ghi", ma == 1 and not (t / "dong-gia.json").exists(), out)

# --- 3. dong-lan-chay ---
t = tao("lc", lc=lan())
ma, out = chay("dong-lan-chay", "--thu-muc", t, *LINK, "--giao-luc", "2026-12-04T08:47:00+07:00")
d = doc(t, "dong-lan-chay.json")["hang"]
bao("tab Lần chạy: 24 cột, Đầu tiên, Đã giao, Đúng giờ, giờ dạng YYYY-MM-DD HH:MM", ma == 0 and len(d) == 24
    and d[2] == "Đầu tiên" and d[8] == "Đã giao" and d[6] == "Đúng giờ" and d[4] == "2026-12-04 08:00" and d[5] == "2026-12-04 08:47", d)
bao("tab Lần chạy: cột bước chép dong_trang_thai từng phiếu; bước 1 do code dựng", d[10] == data["kiem_tra"]["dong_trang_thai"]
    and d[13].startswith("Đã dựng · HeyGen") and d[9].startswith("Đọc được 6/6 giá · máy chạy"), d[9:15])
bao("tab Lần chạy: link Drive/Doc/HeyGen, title; cột duyệt U–X để trống", d[16] == "https://drive/F" and d[17] == "https://docs/D"
    and "heygen.com" in d[18] and d[19].startswith("Giá vàng hôm nay") and d[20:] == ["", "", "", ""], d[16:])
chay("dong-lan-chay", "--thu-muc", t, *LINK, "--giao-luc", "2026-12-04T09:05:00+07:00")
bao("tab Lần chạy: giao 09:05 → Giao trễ", doc(t, "dong-lan-chay.json")["hang"][6] == "Giao trễ")

t = tao("lc-lam-lai", lc=lan("2026-12-04-02", loai_ban="lam_lai",
                            lam_lai_tu={"ma_lan_chay": "2026-12-04-01", "ly_do": "sửa màu bảng giá", "chay_tu_buoc": "5b"}))
chay("dong-lan-chay", "--thu-muc", t, *LINK)
d = doc(t, "dong-lan-chay.json")["hang"]
bao("tab Lần chạy: bản làm lại → 'Làm lại', cột D '<mã cũ>: <lý do>'", d[2] == "Làm lại" and d[3] == "2026-12-04-01: sửa màu bảng giá", d[:4])

t = tao("lc-dung", phieu=("data",), lc=lan(dung_o_buoc="2", ly_do_dung="SJC lệch DOJI 1.000.000 đồng/lượng ở chiều bán ra"),
        sua={"data": lambda x: x["kiem_tra"].update(ket_luan="dung", dong_trang_thai="Dừng · lệch giá")})
chay("dong-lan-chay", "--thu-muc", t, *LINK)
d = doc(t, "dong-lan-chay.json")["hang"]
bao("tab Lần chạy: dừng ở bước 2 → I 'Dừng ở bước 2', K = lý do, bước sau + Doc/HeyGen/title/duyệt trống",
    d[8] == "Dừng ở bước 2" and "lệch DOJI" in d[10] and d[11:15] == [""] * 4 and d[17:] == [""] * 7 and d[16] == "https://drive/F", d)

t = tao("lc-ky", lc=lan(), sua={"data": lambda x: x["kiem_tra"].update(kiem_tra_ky_truoc_khi_dang=True,
                                                                       canh_bao=["Vàng miếng SJC bán ra tăng 4,1% so với hôm trước"])})
chay("dong-lan-chay", "--thu-muc", t, *LINK)
d = doc(t, "dong-lan-chay.json")["hang"]
bao("tab Lần chạy: cờ 'kiểm tra kỹ' của bước 2 đứng đầu cột P, đánh số", d[15].startswith("3 điểm: (1) Kiểm tra kỹ trước khi đăng: Vàng miếng SJC"), d[15])

# --- 4. doc + tin nhắn ---
t = tao("doc", lc=lan(nhac_chua_duyet=[{"ma_lan_chay": "2026-12-03-01", "ngay": "2026-12-03", "title": "Giá vàng hôm nay sáng 03/12: x"}]))
ma, out = chay("doc", "--thu-muc", t, *LINK, "--giao-luc", "2026-12-04T08:47:00+07:00")
dm = (t / "doc.md").read_text(encoding="utf-8")
tn = (t / "tin-nhan.md").read_text(encoding="utf-8")
bao("Doc: đủ 7 mục theo mau-doc.md, tên Doc 'Tin Vàng <ngày> · <mã>'", ma == 0 and all(f"## {i}." in dm for i in range(1, 8))
    and "TEN_DOC=Tin Vàng 2026-12-04 · 2026-12-04-01" in out, out)
nguon = "".join((MAU / f"{f}.json").read_text(encoding="utf-8") for f in ("data", "ban-tin", "kich-ban", "nguoi-dan", "video")) \
    + json.dumps(lan(), ensure_ascii=False) + " 08:47"  # giờ giao truyền qua --giao-luc
so_doc = set(re.findall(r"\d+(?:[.,]\d+)*", re.sub(r"https?://\S+|/[\w/.\-]+|\d+(?:,\d+)?–\d+(?:,\d+)? giây", "", dm)))
la = sorted(x for x in so_doc if x not in nguon and x.replace(",", ".") not in nguon and not re.fullmatch(r"[1-7]|15|2026", x))
bao("Doc: mọi con số (trừ mốc giây cảnh) đều có trong phiếu (không số tự gõ)", not la, la)
bao("tin nhắn: nhắc bản hôm trước chưa duyệt đứng đầu; caption chép nguyên; điểm xem kỹ trước link; có đường dẫn bản gốc",
    tn.startswith("⏳ Bản 03/12 (mã 2026-12-03-01") and json.loads((MAU / "kich-ban.json").read_text())["caption"].split("\n")[1] in tn
    and tn.index("Xem kỹ") < tn.index("**Link:**") and "video.mp4`" in tn, tn[:500])
t = tao("doc-dung", phieu=("data",), lc=lan(dung_o_buoc="2", ly_do_dung="Giá thế giới chưa cập nhật sau 3 lần thử lại"))
ma, out = chay("doc", "--thu-muc", t, *LINK)
tn = (t / "tin-nhan.md").read_text(encoding="utf-8")
bao("dừng giữa chừng: không tạo Doc; tin nhắn 'chưa làm được', bước, lý do, đề xuất quét lại", not (t / "doc.md").exists()
    and "chưa làm được" in tn and "Dừng ở bước 2 · Kiểm tra: Giá thế giới chưa cập nhật" in tn and "Đề xuất:" in tn, tn)

# --- 5. phiếu + duyệt ---
t = tao("phieu", lc=lan())
video_gia(t / "video.mp4"); chay("nen", "--thu-muc", t)
ma, out = chay("phieu", "--thu-muc", t, "--ket-qua", "da_giao", *LINK, "--dong-sheet", "5", "--da-don", "2026-11-18-2026-11-18-01.mp4",
               "--giao-luc", "2026-12-04T08:47:00+07:00")
p = doc(t, "giao-hang.json")
bao("phiếu: da_giao, đúng giờ, link, video nén, dòng Sheet, file đã dọn, duyet null", ma == 0 and p["ket_qua"] == "da_giao"
    and p["dung_gio"] == "dung_gio" and p["link"]["doc"] == "https://docs/D" and p["video_nen"]["do_phan_giai"] == "90x160"
    and p["dong_sheet_lan_chay"] == 5 and p["da_don"] and p["duyet"] is None, out)
ma, out = chay("phieu", "--thu-muc", t, "--duyet", "Bỏ")
bao("duyệt Bỏ không lý do → bị từ chối, phải hỏi lại", ma == 1 and "can_ly_do" in out and doc(t, "giao-hang.json")["duyet"] is None, out)
ma, out = chay("phieu", "--thu-muc", t, "--duyet", "OK")
o = json.loads(re.search(r"O_DUYET=(.*)", out).group(1))
bao("duyệt OK bản đầu tiên → U 'OK', X 'Có'", ma == 0 and o[0] == "OK" and o[3] == "Có" and doc(t, "giao-hang.json")["duyet"]["lua_chon"] == "OK", out)
ma, out = chay("phieu", "--thu-muc", t, "--ket-qua", "da_giao", *LINK, "--dong-sheet", "5")
bao("ghi lại phiếu sau khi đã duyệt giữ nguyên lựa chọn duyệt", doc(t, "giao-hang.json")["duyet"]["lua_chon"] == "OK", out)
t = tao("phieu-ll", lc=lan("2026-12-04-02", loai_ban="lam_lai"))
chay("phieu", "--thu-muc", t, "--ket-qua", "da_giao", *LINK, "--dong-sheet", "6")
ma, out = chay("phieu", "--thu-muc", t, "--duyet", "Sửa", "--ly-do", "đổi title")
bao("duyệt bản làm lại → X 'Không' (không tính tỷ lệ đạt)", ma == 0 and json.loads(re.search(r"O_DUYET=(.*)", out).group(1))[3] == "Không", out)

schema = json.loads((GOC / "schemas/giao-hang.schema.json").read_text(encoding="utf-8"))
v = giao_hang._Validator(schema)
mau = json.loads((MAU / "giao-hang.json").read_text(encoding="utf-8"))
bao("examples/ngay-mau/giao-hang.json đúng mẫu", not list(v.iter_errors(mau)))
for ten, sua in [("Sửa không lý do", lambda x: x.update(duyet={"lua_chon": "Sửa", "ly_do": None, "luc": "2026-12-04T09:10:00+07:00"})),
                 ("lựa chọn lạ", lambda x: x.update(duyet={"lua_chon": "Được", "ly_do": None, "luc": "2026-12-04T09:10:00+07:00"})),
                 ("báo lỗi mà có duyệt", lambda x: x.update(ket_qua="da_bao_loi", duyet={"lua_chon": "OK", "ly_do": None, "luc": "2026-12-04T09:10:00+07:00"})),
                 ("thiếu link", lambda x: x.pop("link"))]:
    x = json.loads(json.dumps(mau)); sua(x)
    bao(f"phiếu sai ({ten}) bị bắt", bool(list(v.iter_errors(x))))

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{sum(ds)}/{len(ds)} đạt")
sys.exit(0 if all(ds) else 1)
