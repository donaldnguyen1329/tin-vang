#!/usr/bin/env python3
"""Kiểm thử kiem_ban_tin.py (bước 3): phiếu đúng phải đạt, phiếu sai từng kiểu phải bị bắt.
Chạy từ thư mục gốc repo:  python3 test/kiem_thu_ban_tin.py"""
import copy, json, subprocess, sys, tempfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
KIEM = GOC / ".claude/skills/3-viet-ban-tin/kiem_ban_tin.py"
BO = [
    ("ngày mẫu", GOC / "examples/ngay-mau/ban-tin.json", GOC / "examples/ngay-mau/data.json"),
    ("14h08 + tab Giá nhiều ngày", GOC / "test/ban-tin-1408.json", GOC / "test/data-1408-da-kiem.json"),
]


def chay(bt, p_data, sua_data=None):
    with tempfile.TemporaryDirectory() as t:
        pb = Path(t) / "ban-tin.json"
        pb.write_text(json.dumps(bt, ensure_ascii=False), encoding="utf-8")
        pd = p_data
        if sua_data:
            d = json.loads(Path(p_data).read_text(encoding="utf-8")); sua_data(d)
            pd = Path(t) / "data.json"; pd.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(KIEM), "--ban-tin", str(pb), "--data", str(pd)], capture_output=True, text=True)
        if r.returncode == 2:
            raise SystemExit(r.stderr)
        return r.returncode, r.stdout


def nhip(bt, ma):
    return next(n for n in bt["cac_nhip"] if n["ma"] == ma)


def ghep(bt):
    bt["loi_ban_tin"] = " ".join(n["loi"] for n in bt["cac_nhip"])


def tinh_huong(ten, p_bt, p_data, sua, mong_dat, chua=None, sua_data=None):
    bt = json.loads(Path(p_bt).read_text(encoding="utf-8"))
    sua(bt)
    ma, out = chay(bt, p_data, sua_data)
    ok = (ma == 0) == mong_dat and (chua is None or chua in out)
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | {ten} -> {'đạt' if ma == 0 else 'không đạt'}")
    if not ok:
        print(out)
    return ok


ds = []
for ten, pb, pd in BO:
    ds.append(tinh_huong(f"Phiếu đúng ({ten})", pb, pd, lambda b: None, True))

pb, pd = BO[1][1], BO[1][2]


def sai_so(b):
    n = nhip(b, "gia_hien_tai"); n["loi"] = n["loi"].replace("135,5", "135,7"); ghep(b)
ds.append(tinh_huong("Gõ sai một con số trong lời (135,5 -> 135,7)", pb, pd, sai_so, False, "135,7"))


def tu_tinh(b):
    n = nhip(b, "insight"); n["loi"] = n["loi"].replace("(5,57%)", "(khoảng 5,6%)"); ghep(b)
ds.append(tinh_huong("Tự làm tròn phần trăm (5,57% -> 5,6%)", pb, pd, tu_tinh, False, "5,6"))


def tu_cam(b):
    n = nhip(b, "goc_nhin_huyk"); n["loi"] = "Theo kinh nghiệm làm nghề của HuyK, đây là thời điểm thuận lợi, nên mua vào."; ghep(b)
ds.append(tinh_huong("Câu góc nhìn khuyên mua", pb, pd, tu_cam, False, "nên mua"))


def bat_day(b):
    b["phuong_an_du_phong"][0]["title"] = "Giá vàng hôm nay sáng 04/12: bắt đáy được chưa?"
ds.append(tinh_huong("Title dự phòng dùng hook 'bắt đáy'", pb, pd, bat_day, False, "bắt đáy"))


def goc_nhin_co_so(b):
    n = nhip(b, "goc_nhin_huyk"); n["loi"] = "Ở góc nhìn người thợ kim hoàn, vàng 9999 là vàng ròng."; ghep(b)
ds.append(tinh_huong("Câu góc nhìn HuyK có con số", pb, pd, goc_nhin_co_so, False, "không được có con số"))


def thieu_nhip(b):
    b["cac_nhip"] = [n for n in b["cac_nhip"] if n["ma"] != "goc_nhin_huyk"]; ghep(b)
ds.append(tinh_huong("Thiếu nhịp góc nhìn HuyK", pb, pd, thieu_nhip, False))


def hook_khac_title(b):
    nhip(b, "hook")["loi"] = "Chào buổi sáng, cùng điểm tin giá vàng."; ghep(b)
ds.append(tinh_huong("Hook không đọc title", pb, pd, hook_khac_title, False, "hook"))


def doc_ty_gia(b):
    n = nhip(b, "the_gioi_chenh_lech"); n["loi"] += " Tỷ giá Vietcombank bán ra 26.350 đồng/USD."; ghep(b)
ds.append(tinh_huong("Đọc tỷ giá thành lời", pb, pd, doc_ty_gia, False, "tỷ giá"))


def sai_duong_dan(b):
    nhip(b, "insight")["so_dung"].append("kiem_tra.gia[sjc_mieng].moc_so_sanh.dau_nam")
ds.append(tinh_huong("so_dung trỏ tới ô không có", pb, pd, sai_duong_dan, False, "dau_nam"))


def bang_gia_thieu(b):
    b["bang_gia"] = [x for x in b["bang_gia"] if x["ma"] != "nhan_btmc"]
ds.append(tinh_huong("Bảng giá thiếu một hãng đạt kiểm tra", pb, pd, bang_gia_thieu, False, "bang_gia"))


def co_bien_dong(d):
    next(g for g in d["kiem_tra"]["gia"] if g["ma"] == "sjc_mieng")["canh_bao_bien_dong"] = True
ds.append(tinh_huong("Insight dùng số đang có cờ biến động", pb, pd, lambda b: None, False, "cờ biến động",
                     sua_data=co_bien_dong))


def sai_ngay(b):
    b["title"] = b["title"].replace("04/12", "05/12"); nhip(b, "hook")["loi"] = b["title"] + "."; ghep(b)
ds.append(tinh_huong("Title sai ngày", pb, pd, sai_ngay, False, "04/12"))

print(f"\n{sum(ds)}/{len(ds)} tình huống đạt")
sys.exit(0 if all(ds) else 1)
