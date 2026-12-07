#!/usr/bin/env python3
"""Kiểm thử tong.py (skill tổng): xét tab Lần chạy (mục 0, 2), cấp mã (mục 3), loai_ban, nhắc bản chưa duyệt,
nhật ký lan-chay.json (mục 4–7), chép phiếu khi làm lại (lam-lai.md). Không gọi Sheet / HeyGen.
Chạy từ thư mục gốc repo:  .venv/bin/python test/kiem_thu_tong.py"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
import os
os.environ["TINVANG_TAI_KHOAN"] = str(Path(__file__).resolve().parent / "tai-khoan-thu.yaml")  # tài khoản giả, không dùng tài khoản thật

GOC = Path(__file__).resolve().parent.parent
TONG = GOC / ".claude/skills/tin-vang-hang-ngay/tong.py"
MAU = GOC / "examples/ngay-mau"
sys.path.insert(0, str(TONG.parent))
import tong  # noqa: E402

ds = []
TMP = Path(tempfile.mkdtemp(prefix="kt-tong-"))
TIEU_DE = ["Ngày", "Mã lần chạy", "Loại bản", "Làm lại từ", "Bắt đầu", "Giao lúc", "Đúng giờ?", "Nơi chạy",
           "Kết quả lần chạy"] + [""] * 15


def bao(ten, ok, chi_tiet=""):
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | {ten}" + (f"\n       {str(chi_tiet)[-700:]}" if not ok and chi_tiet else ""))
    ds.append(bool(ok))


def dong(ngay, ma, ket_qua="Đã giao", giao="", title="", duyet="", loai="Đầu tiên"):
    h = [""] * 24
    h[0], h[1], h[2], h[5], h[8], h[19], h[20] = ngay, ma, loai, giao, ket_qua, title, duyet
    return h


def sheet(ten, *hang):
    p = TMP / f"{ten}.json"
    p.write_text(json.dumps([TIEU_DE, *hang], ensure_ascii=False), encoding="utf-8")
    return p


def goc_moi(ten):
    g = TMP / ten
    (g / "lan-chay").mkdir(parents=True)
    return g


def chay(*args):
    r = subprocess.run([sys.executable, str(TONG), *map(str, args)], capture_output=True, text=True, cwd=GOC)
    out = r.stdout + r.stderr
    kv = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l and l.split("=", 1)[0].isupper())
    return r.returncode, kv, out


# Thứ 2 08-12-2026, Thứ 6 04-12, Thứ 7 05-12
T2, T6, T7 = "2026-12-08T08:00:00+07:00", "2026-12-04T08:00:00+07:00", "2026-12-05T08:00:00+07:00"

# --- mục 0: ngày không chạy ---
g = goc_moi("t7")
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", sheet("rong"), "--bay-gio", T7, "--goc", g)
bao("lịch Thứ 7 → không chạy, không nhắn", ma == 1 and kv.get("LY_DO") == "ngay_khong_chay" and "NHAN" not in kv, out)
ma, kv, out = chay("xet-sheet", "--kieu", "tay", "--hang", sheet("rong"), "--bay-gio", T7, "--goc", g)
bao("gọi tay Thứ 7 → vẫn chạy", ma == 0 and kv["KET_QUA"] == "chay", out)

# --- mục 2b: tab Lần chạy ---
g = goc_moi("b")
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", sheet("rong"), "--bay-gio", T2, "--goc", g)
bao("không dòng nào → chạy, loai_ban dau_tien", ma == 0 and kv.get("LOAI_BAN") == "dau_tien", out)
s_giao = sheet("giao", dong("2026-12-08", "2026-12-08-01", giao="2026-12-08 08:47", duyet="OK"))
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", s_giao, "--bay-gio", "2026-12-08T10:00:00+07:00", "--goc", g)
bao("đã có dòng Đã giao → không chạy, nhắn 'đã có bản … 08:47'", ma == 1 and kv.get("LY_DO") == "da_co_ban"
    and "2026-12-08-01" in kv.get("NHAN", "") and "08:47" in kv.get("NHAN", ""), out)
ma, kv, out = chay("xet-sheet", "--kieu", "tay", "--hang", s_giao, "--bay-gio", "2026-12-08T10:00:00+07:00", "--goc", g)
bao("gọi tay khi đã có bản → cũng không chạy", ma == 1 and kv.get("LY_DO") == "da_co_ban", out)
ma, kv, out = chay("xet-sheet", "--kieu", "lam_lai", "--hang", s_giao, "--bay-gio", "2026-12-08T10:00:00+07:00", "--goc", g)
bao("làm lại khi đã có bản → chạy, loai_ban lam_lai", ma == 0 and kv.get("LOAI_BAN") == "lam_lai", out)
s_dung = sheet("dung", dong("2026-12-08", "2026-12-08-01", ket_qua="Dừng ở bước 2"))
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", s_dung, "--bay-gio", T2, "--goc", g)
bao("chỉ có dòng Dừng → không tự chạy lại, nhắn đề xuất quét lại", ma == 1 and kv.get("LY_DO") == "da_co_lan_dung"
    and "quét lại" in kv.get("NHAN", ""), out)
ma, kv, out = chay("xet-sheet", "--kieu", "lam_lai", "--hang", s_dung, "--bay-gio", T2, "--goc", g)
bao("quét lại sau lần dừng → chạy, loai_ban vẫn dau_tien", ma == 0 and kv.get("LOAI_BAN") == "dau_tien", out)
s_thu = sheet("thu", dong("2026-12-08", "2026-12-08-thu", giao="2026-12-08 07:30"))
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", s_thu, "--bay-gio", T2, "--goc", g)
bao("dòng bản thử (-thu) không tính là đã có bản", ma == 0 and kv.get("LOAI_BAN") == "dau_tien", out)

# --- mục 2a: lần chạy dở trên máy ---
g = goc_moi("do")
st = tong.doc_settings()
d = g / "lan-chay/2026-12-08/2026-12-08-01"
d.mkdir(parents=True)
lc = {"phien_ban_mau": "1.0", "ngay": "2026-12-08", "ma_lan_chay": "2026-12-08-01", "kieu_goi": "lich", "may": "máy chạy",
      "bat_dau": T2, "loai_ban": "dau_tien", "lam_lai_tu": None,
      "cac_buoc": [{"buoc": "1", "bat_dau": T2, "ket_thuc": T2, "ket_qua": "da_thu_thap", "dong_trang_thai": None, "lan": 1},
                   {"buoc": "2", "bat_dau": T2, "ket_thuc": T2, "ket_qua": "dat", "dong_trang_thai": None, "lan": 1},
                   {"buoc": "3", "bat_dau": T2, "ket_thuc": None, "ket_qua": None, "dong_trang_thai": None, "lan": 1}],
      "lan_quet": 1, "dung_o_buoc": None, "ly_do_dung": None, "nhac_chua_duyet": [], "ket_thuc": None, "ket_qua": None}
(d / "lan-chay.json").write_text(json.dumps(lc, ensure_ascii=False), encoding="utf-8")
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", sheet("rong"), "--bay-gio", "2026-12-08T08:30:00+07:00", "--goc", g)
bao("đang chạy (30 phút) + lịch → không mở lần mới, không nhắn", ma == 1 and kv.get("LY_DO") == "dang_chay" and "NHAN" not in kv, out)
ma, kv, out = chay("xet-sheet", "--kieu", "tay", "--hang", sheet("rong"), "--bay-gio", "2026-12-08T08:30:00+07:00", "--goc", g)
bao("đang chạy + gọi tay → báo đang ở bước 3", ma == 1 and "bước 3" in kv.get("NHAN", ""), out)
qua = f"2026-12-08T{8 + (st['lich_chay']['dang_chay_qua_phut'] + 5) // 60:02d}:{(st['lich_chay']['dang_chay_qua_phut'] + 5) % 60:02d}:00+07:00"
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", sheet("rong"), "--bay-gio", qua, "--goc", g)
bao("quá hạn dang_chay_qua_phut → bị ngắt, nhắn đề xuất 'chạy tiếp'", ma == 1 and kv.get("LY_DO") == "bi_ngat"
    and "chạy tiếp" in kv.get("NHAN", "") and "bước 3" in kv.get("NHAN", ""), out)
ma, kv, out = chay("xet-sheet", "--kieu", "lam_lai", "--hang", sheet("rong"), "--bay-gio", qua, "--goc", g)
bao("chạy tiếp (lam_lai) lần bị ngắt → chạy", ma == 0, out)

# --- mục 3: cấp mã ---
g = goc_moi("ma")
ma, kv, out = chay("ma-lan-chay", "--hang", sheet("rong"), "--bay-gio", T2, "--goc", g)
bao("cấp mã: ngày trống → -01", kv.get("MA_LAN_CHAY") == "2026-12-08-01", out)
ma, kv, out = chay("ma-lan-chay", "--hang", s_giao, "--bay-gio", T2, "--goc", g)
bao("cấp mã: Sheet có -01 → -02", kv.get("MA_LAN_CHAY") == "2026-12-08-02", out)
(g / "lan-chay/2026-12-08/2026-12-08-03").mkdir(parents=True)
ma, kv, out = chay("ma-lan-chay", "--hang", s_giao, "--bay-gio", T2, "--goc", g)
bao("cấp mã: thư mục có -03 mà Sheet chưa có → -04", kv.get("MA_LAN_CHAY") == "2026-12-08-04", out)
s_ngay_khac = sheet("ngay-khac", dong("2026-12-04", "2026-12-04-07"))
ma, kv, out = chay("ma-lan-chay", "--hang", s_ngay_khac, "--bay-gio", T2, "--goc", goc_moi("ma2"))
bao("cấp mã: mã ngày khác không tính", kv.get("MA_LAN_CHAY") == "2026-12-08-01", out)
ma, kv, out = chay("ma-lan-chay", "--kieu", "chay_thu", "--hang", sheet("rong"), "--bay-gio", T2, "--goc", g)
bao("cấp mã chạy thử → <ngay>-thu", kv.get("MA_LAN_CHAY") == "2026-12-08-thu", out)

# --- mục 2c: nhắc bản chưa duyệt ---
s_t6 = sheet("t6", dong("2026-12-03", "2026-12-03-01", title="Cũ", duyet=""),
             dong("2026-12-04", "2026-12-04-01", title="Bản 1", duyet="Sửa"),
             dong("2026-12-04", "2026-12-04-02", title="Vàng nhẫn vượt SJC", duyet="", loai="Làm lại"))
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", s_t6, "--bay-gio", T2, "--goc", goc_moi("nhac"))
j = json.loads(kv.get("JSON", "{}"))
bao("Thứ 2 nhắc bản cuối Thứ 6 chưa duyệt (không nhắc ngày cũ hơn)", ma == 0 and j.get("nhac_chua_duyet") ==
    [{"ma_lan_chay": "2026-12-04-02", "ngay": "2026-12-04", "title": "Vàng nhẫn vượt SJC"}], out)
s_ok = sheet("t6ok", dong("2026-12-04", "2026-12-04-01", title="Bản 1", duyet="OK"),
             dong("2026-12-04", "2026-12-04-02", ket_qua="Dừng ở bước 2"))
ma, kv, out = chay("xet-sheet", "--kieu", "lich", "--hang", s_ok, "--bay-gio", T2, "--goc", goc_moi("nhac2"))
bao("bản giao cuối đã duyệt (lần sau là Dừng) → không nhắc", json.loads(kv["JSON"])["nhac_chua_duyet"] == [], out)

# --- nhật ký: mở, các bước, thử lại bước 2, dừng, kết thúc ---
g = goc_moi("nk")
ma, kv, out = chay("nhat-ky", "mo", "--kieu", "lich", "--hang", s_t6, "--bay-gio", T2, "--goc", g)
t = Path(kv.get("THU_MUC", TMP / "khong"))
lc = tong.doc_json(t / "lan-chay.json") or {}
bao("mở: tạo thư mục <ngay>/<mã>, lan-chay.json đúng mẫu, chưa ket_thuc", ma == 0 and t.name == "2026-12-08-01"
    and lc.get("ket_thuc") is None and not tong.kiem_schema(lc) and lc["nhac_chua_duyet"][0]["ma_lan_chay"] == "2026-12-04-02", out)
ma, kv, out = chay("xet-sheet", "--kieu", "tay", "--hang", s_t6, "--bay-gio", "2026-12-08T08:05:00+07:00", "--goc", g)
bao("mở xong thì lần gọi khác thấy 'đang chạy'", kv.get("LY_DO") == "dang_chay", out)
ma, kv, out = chay("nhat-ky", "mo", "--kieu", "lich", "--hang", s_t6, "--bay-gio", T2, "--goc", g)
bao("mở lần 2 cùng lúc → không mở", ma == 1, out)

data = json.loads((MAU / "data.json").read_text(encoding="utf-8"))
chay("nhat-ky", "bat-dau-buoc", "--thu-muc", t, "--buoc", "1", "--bay-gio", T2)
d1 = dict(data, kiem_tra=dict(data["kiem_tra"], ket_luan="cho_thu_lai", dong_trang_thai="Chờ thử lại · BTMC chưa cập nhật"))
(t / "data.json").write_text(json.dumps(d1, ensure_ascii=False), encoding="utf-8")
chay("nhat-ky", "xong-buoc", "--thu-muc", t, "--buoc", "1", "--bay-gio", "2026-12-08T08:01:00+07:00")
chay("nhat-ky", "bat-dau-buoc", "--thu-muc", t, "--buoc", "2", "--bay-gio", "2026-12-08T08:01:00+07:00")
ma, kv, out = chay("nhat-ky", "xong-buoc", "--thu-muc", t, "--buoc", "2", "--ma-thoat", "10", "--bay-gio", "2026-12-08T08:02:00+07:00")
bao("bước 2 mã 10 → DI_TIEP=thu_lai, đổi tên data-lan1.json, chờ theo settings", ma == 0 and kv.get("DI_TIEP") == "thu_lai"
    and (t / "data-lan1.json").exists() and not (t / "data.json").exists()
    and kv.get("CHO_PHUT") == str(st["thu_lai_gia_chua_cap_nhat"]["cach_nhau_phut"]) and kv.get("LAN_QUET_TIEP") == "2", out)
ma, kv, out = chay("nhat-ky", "bat-dau-buoc", "--thu-muc", t, "--buoc", "1", "--bay-gio", "2026-12-08T08:10:00+07:00")
bao("quét lần 2 → LAN_QUET=2", kv.get("LAN_QUET") == "2", out)
(t / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
chay("nhat-ky", "xong-buoc", "--thu-muc", t, "--buoc", "1", "--bay-gio", "2026-12-08T08:11:00+07:00")
chay("nhat-ky", "bat-dau-buoc", "--thu-muc", t, "--buoc", "2", "--bay-gio", "2026-12-08T08:11:00+07:00")
ma, kv, out = chay("nhat-ky", "xong-buoc", "--thu-muc", t, "--buoc", "2", "--ma-thoat", "0", "--bay-gio", "2026-12-08T08:12:00+07:00")
bao("bước 2 đạt → DI_TIEP=tiep, chép dòng trạng thái", kv.get("DI_TIEP") == "tiep" and kv.get("DONG_TRANG_THAI") == "Đạt · 6/6 giá", out)
chay("nhat-ky", "bat-dau-buoc", "--thu-muc", t, "--buoc", "3", "--bay-gio", "2026-12-08T08:12:00+07:00")
bt = json.loads((MAU / "ban-tin.json").read_text(encoding="utf-8"))
(t / "ban-tin.json").write_text(json.dumps(dict(bt, ket_qua="khong_viet", dong_trang_thai="Không viết · 3 lần sửa vẫn sai số"),
                                           ensure_ascii=False), encoding="utf-8")
ma, kv, out = chay("nhat-ky", "xong-buoc", "--thu-muc", t, "--buoc", "3", "--bay-gio", "2026-12-08T08:20:00+07:00")
bao("bước 3 khong_viet → DI_TIEP=dung, lý do chép dòng trạng thái", ma == 1 and kv.get("DI_TIEP") == "dung"
    and "3 lần sửa" in kv.get("LY_DO", ""), out)
ma, kv, out = chay("nhat-ky", "dung", "--thu-muc", t, "--buoc", "3", "--bay-gio", "2026-12-08T08:20:00+07:00")
lc = tong.doc_json(t / "lan-chay.json")
bao("dừng: ghi dung_o_buoc 3 + lý do từ phiếu", lc["dung_o_buoc"] == "3" and "3 lần sửa" in lc["ly_do_dung"], out)
ma, kv, out = chay("nhat-ky", "ket-thuc", "--thu-muc", t, "--bay-gio", "2026-12-08T08:22:00+07:00")
lc = tong.doc_json(t / "lan-chay.json")
bao("kết thúc không có giao-hang.json mà đã dừng → da_bao_loi, 22 phút", lc["ket_qua"] == "da_bao_loi"
    and lc["ket_thuc"] and kv.get("TONG_PHUT") == "22,0" and not tong.kiem_schema(lc), out)
bao("lan_quet = 2, bước 1 và 2 mỗi bước 2 lần", lc["lan_quet"] == 2 and [b["lan"] for b in lc["cac_buoc"]] == [1, 1, 2, 2, 1], lc["cac_buoc"])
ma, kv, out = chay("nhat-ky", "bat-dau-buoc", "--thu-muc", TMP / "khong-co", "--buoc", "1")
bao("nhật ký trên thư mục không có lan-chay.json → mã 2", ma == 2, out)
ma, kv, out = chay("nhat-ky", "xong-buoc", "--thu-muc", t, "--buoc", "4", "--bay-gio", T2)
bao("xong-buoc khi chưa bat-dau-buoc → mã 2", ma == 2, out)
d5 = goc_moi("nk5") / "x"
d5.mkdir()
tong.ghi_json(d5 / "lan-chay.json", dict(lc, ket_thuc=None, ket_qua=None, dung_o_buoc=None, ly_do_dung=None, cac_buoc=[]))
chay("nhat-ky", "bat-dau-buoc", "--thu-muc", d5, "--buoc", "5a", "--bay-gio", T2)
ma, kv, out = chay("nhat-ky", "xong-buoc", "--thu-muc", d5, "--buoc", "5a", "--bay-gio", T2)
bao("bước 5a không có phiếu → dừng, lý do 'không có phiếu nguoi-dan.json'", kv.get("DI_TIEP") == "dung"
    and "nguoi-dan.json" in kv.get("LY_DO", ""), out)

# --- chép phiếu khi làm lại ---
cu = TMP / "cu"
cu.mkdir()
for f in ("data", "ban-tin", "kich-ban", "nguoi-dan", "video"):
    shutil.copy(MAU / f"{f}.json", cu / f"{f}.json")
(cu / "gia-hom-truoc.json").write_text("[]", encoding="utf-8")
(cu / "nguoi-dan.mp4").write_bytes(b"\0")
tong.ghi_json(cu / "lan-chay.json", dict(lc, ket_thuc=None, ket_qua=None, dung_o_buoc=None, ly_do_dung=None, cac_buoc=[
    {"buoc": b, "bat_dau": T2, "ket_thuc": T2, "ket_qua": k, "dong_trang_thai": None, "lan": 1}
    for b, k in [("1", "da_thu_thap"), ("2", "dat"), ("3", "da_viet"), ("4", "da_viet"), ("5a", "da_dung")]]))


def moi(ten):
    p = TMP / ten
    p.mkdir()
    return p


m = moi("lam-5b")
ma, kv, out = chay("chep-phieu", "--tu", cu, "--den", m, "--tu-buoc", "5b", "--bay-gio", T2)
bao("làm lại từ 5b: chép data, giá hôm trước, bản tin, kịch bản, người dẫn + clip; không chép video.json",
    ma == 0 and all((m / f).exists() for f in ("data.json", "gia-hom-truoc.json", "ban-tin.json", "kich-ban.json", "nguoi-dan.json",
                                               "nguoi-dan.mp4")) and not (m / "video.json").exists() and "TON_HEYGEN" not in kv, out)
m = moi("lam-3")
ma, kv, out = chay("chep-phieu", "--tu", cu, "--den", m, "--tu-buoc", "3", "--bay-gio", T2)
bao("làm lại từ 3: chỉ chép data + giá hôm trước, báo tốn HeyGen", sorted(p.name for p in m.iterdir()) ==
    ["data.json", "gia-hom-truoc.json"] and kv.get("TON_HEYGEN") == "co", out)
m = moi("lam-2")
ma, kv, out = chay("chep-phieu", "--tu", cu, "--den", m, "--tu-buoc", "2", "--bay-gio", T2)
bao("làm lại từ 2: data.json có kiem_tra = null", tong.doc_json(m / "data.json")["kiem_tra"] is None
    and tong.doc_json(cu / "data.json")["kiem_tra"] is not None, out)
m = moi("lam-1")
ma, kv, out = chay("chep-phieu", "--tu", cu, "--den", m, "--tu-buoc", "1", "--bay-gio", T2)
bao("quét lại từ 1: không chép gì", ma == 0 and not list(m.iterdir()), out)
lc_cu = tong.doc_json(cu / "lan-chay.json")
bao("lần cũ chưa ket_thuc → ghi bi_ngat", lc_cu["ket_qua"] == "bi_ngat" and lc_cu["ket_thuc"], lc_cu)
tong.ghi_json(cu / "lan-chay.json", dict(lc_cu, ket_thuc=None, ket_qua=None))
(cu / "nguoi-dan.mp4").unlink()
m = moi("tiep")
ma, kv, out = chay("chep-phieu", "--tu", cu, "--den", m, "--tu-buoc", "tiep", "--bay-gio", T2)
bao("chạy tiếp: bước đầu chưa xong = 5b; thiếu clip → báo CAN_TAI_CLIP link HeyGen", kv.get("CHAY_TU_BUOC") == "5b"
    and kv.get("CAN_TAI_CLIP", "").startswith("http"), out)
cu2 = TMP / "cu2"
cu2.mkdir()
shutil.copy(MAU / "data.json", cu2 / "data.json")
ma, kv, out = chay("chep-phieu", "--tu", cu2, "--den", moi("lam-4"), "--tu-buoc", "4", "--bay-gio", T2)
bao("làm lại từ 4 mà lần cũ thiếu ban-tin.json → không đạt", ma == 1 and "ban-tin.json" in kv.get("LY_DO", ""), out)
ma, kv, out = chay("chep-phieu", "--tu", cu, "--den", moi("lam-6"), "--tu-buoc", "6", "--bay-gio", T2)
bao("làm lại từ 6 → không cho", ma == 1, out)

# --- phiếu mẫu + kiem-may ---
lm = json.loads((MAU / "lan-chay.json").read_text(encoding="utf-8"))
bao("phiếu mẫu examples/ngay-mau/lan-chay.json đúng mẫu", not tong.kiem_schema(lm), tong.kiem_schema(lm))
bao("phiếu mẫu: thử lại 1 lần ở bước 2, giao trễ", lm["lan_quet"] == 2 and
    [b["ket_qua"] for b in lm["cac_buoc"] if b["buoc"] == "2"] == ["cho_thu_lai", "dat"] and lm["ket_qua"] == "da_giao"
    and lm["cac_buoc"][-1]["ket_thuc"] > "2026-12-04T09:00", lm["cac_buoc"])
sai = dict(lm, dung_o_buoc="3", ly_do_dung=None)
bao("schema: dừng mà không có lý do → sai", bool(tong.kiem_schema(sai)))
sai = dict(lm, kieu_goi="lam_lai", lam_lai_tu=None)
bao("schema: làm lại mà không có lam_lai_tu → sai", bool(tong.kiem_schema(sai)))
ma, kv, out = chay("kiem-may")
bao("kiem-may chạy được, in KET_QUA dat/thieu", kv.get("KET_QUA") in ("dat", "thieu") and ma in (0, 1), out)
st_gia = TMP / "chua-co" / "settings.yaml"; st_gia.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(GOC / "config/settings.yaml", st_gia)
(st_gia.parent / "tai-khoan.yaml").write_text((GOC / "test/tai-khoan-thu.yaml").read_text(encoding="utf-8").replace(
    'avatar_look_id: "look_thu_0001"', 'avatar_look_id: "CHƯA CÓ"'), encoding="utf-8")
_tk = os.environ.pop("TINVANG_TAI_KHOAN")
ma, kv, out = chay("kiem-may", "--settings", st_gia)
bao("kiem-may: look HeyGen CHƯA CÓ → thiếu", ma == 1 and "avatar_look_id" in kv.get("LY_DO", ""), out)
shutil.copy(GOC / "config/settings.yaml", st_gia.parent / "settings.yaml"); (st_gia.parent / "tai-khoan.yaml").unlink()
ma, kv, out = chay("kiem-may", "--settings", st_gia)
bao("kiem-may: không có tai-khoan.yaml → thiếu, chỉ cách chép mẫu", ma == 1 and "tai-khoan.mau.yaml" in kv.get("LY_DO", ""), out)
os.environ["TINVANG_TAI_KHOAN"] = _tk

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{sum(ds)}/{len(ds)} đạt")
sys.exit(0 if all(ds) else 1)
