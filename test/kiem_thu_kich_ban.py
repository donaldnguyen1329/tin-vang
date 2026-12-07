#!/usr/bin/env python3
"""Kiểm thử kiem_kich_ban.py (bước 4): đổi số sang lời đọc đúng luật; phiếu đúng phải đạt, phiếu sai từng kiểu phải bị bắt.
Chạy từ thư mục gốc repo:  python3 test/kiem_thu_kich_ban.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
KIEM = GOC / ".claude/skills/4-viet-kich-ban/kiem_kich_ban.py"
BO = [
    ("ngày mẫu", GOC / "examples/ngay-mau/kich-ban.json", GOC / "examples/ngay-mau/ban-tin.json"),
    ("14h08", GOC / "test/kich-ban-1408.json", GOC / "test/ban-tin-1408.json"),
]
ds = []

# --- 1. Luật đọc số ---
DOC = [
    ("Giá vàng hôm nay sáng 04/12:", "Giá vàng hôm nay sáng bốn tháng mười hai:"),
    ("Tính từ ngày 28/11,", "Tính từ ngày hai mươi tám tháng mười một,"),
    ("131,5 triệu đồng/lượng", "một trăm ba mươi mốt phẩy năm triệu đồng một lượng"),
    ("giảm 2 triệu đồng/lượng (1,45%) so với hôm qua.", "giảm hai triệu đồng một lượng, tương đương một phẩy bốn mươi lăm phần trăm, so với hôm qua."),
    ("giảm 200 nghìn đồng/chỉ (1,46%).", "giảm hai trăm nghìn đồng một chỉ, tương đương một phẩy bốn mươi sáu phần trăm."),
    ("Vàng nhẫn SJC 9999", "Vàng nhẫn SJC bốn số chín"),
    ("3.643,10 USD/ounce", "ba nghìn sáu trăm bốn mươi ba phẩy một đô la Mỹ một ao-xơ"),
    ("3.676,00", "ba nghìn sáu trăm bảy mươi sáu"),
    ("(0,84%)", ", tương đương không phẩy tám mươi bốn phần trăm"),
    ("3.043 · 1.005 · 105 · 21 · 15 · 11", "ba nghìn không trăm bốn mươi ba · một nghìn không trăm linh năm · một trăm linh năm · hai mươi mốt · mười lăm · mười một"),
    ("0,05", "không phẩy không năm"),
    ("1.000.000", "một triệu"),
    ("Nghị định 24/2012/NĐ-CP", "Nghị định hai mươi bốn năm hai nghìn không trăm mười hai"),
    ("Thông tư 06/2024/TT-NHNN", "Thông tư sáu năm hai nghìn không trăm hai mươi bốn"),
    ("từ ngày 15/01/2025.", "từ ngày mười lăm tháng một năm hai nghìn không trăm hai mươi lăm."),
    ("Thông tư 06/2024 có hiệu lực", "Thông tư sáu năm hai nghìn không trăm hai mươi bốn có hiệu lực"),
]
for vao, mong in DOC:
    r = subprocess.run([sys.executable, str(KIEM), "--doc", vao], capture_output=True, text=True)
    ok = r.stdout.strip() == mong
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | đọc '{vao}'")
    if not ok:
        print(f"       ra: {r.stdout.strip()}\n     mong: {mong}")
    ds.append(ok)


# --- 2. Phiếu ---
def chay(kb, p_bt, sua_bt=None, dien=False):
    with tempfile.TemporaryDirectory() as t:
        pk = Path(t) / "kich-ban.json"; pk.write_text(json.dumps(kb, ensure_ascii=False), encoding="utf-8")
        pb = p_bt
        if sua_bt:
            b = json.loads(Path(p_bt).read_text(encoding="utf-8")); sua_bt(b)
            pb = Path(t) / "ban-tin.json"; pb.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(KIEM), "--kich-ban", str(pk), "--ban-tin", str(pb)] + (["--dien"] if dien else []),
                           capture_output=True, text=True)
        if r.returncode == 2:
            raise SystemExit(r.stderr)
        return r.returncode, r.stdout


def tinh_huong(ten, p_kb, p_bt, sua, mong_dat, chua=None, sua_bt=None, dien=False):
    kb = json.loads(Path(p_kb).read_text(encoding="utf-8")); sua(kb)
    ma, out = chay(kb, p_bt, sua_bt, dien)
    ok = (ma == 0) == mong_dat and (chua is None or chua in out)
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | {ten} -> {'đạt' if ma == 0 else 'không đạt'}")
    if not ok:
        print(out)
    return ok


def canh(kb, ma):
    return next(c for c in kb["canh"] if c["ma_nhip"] == ma)


for ten, pk, pb in BO:
    ds.append(tinh_huong(f"Phiếu đúng ({ten})", pk, pb, lambda k: None, True))
pk, pb = BO[1][1], BO[1][2]

ds.append(tinh_huong("Sửa lời hiển thị khác bản tin", pk, pb,
    lambda k: canh(k, "gia_hien_tai").update(loi_hien_thi=canh(k, "gia_hien_tai")["loi_hien_thi"].replace("Hiện tại", "Sáng nay")),
    False, "loi_hien_thi"))
ds.append(tinh_huong("Sửa tay lời đọc", pk, pb,
    lambda k: canh(k, "hook").update(loi_doc=canh(k, "hook")["loi_doc"].replace("năm ngày", "5 ngày")), False, "loi_doc"))
ds.append(tinh_huong("Số trên màn hình gõ sai (3.645,10 -> 3.645,1)", pk, pb,
    lambda k: canh(k, "the_gioi_chenh_lech")["chu_man_hinh"][1].update(noi_dung="3.645,1 USD/ounce"), False, "3.645,1"))
ds.append(tinh_huong("Chữ trên màn hình tự thêm ('giảm sâu 8 triệu')", pk, pb,
    lambda k: canh(k, "insight")["chu_man_hinh"][2].update(noi_dung="giảm sâu 8 triệu đồng/lượng (5,57%)"), False, "không nằm nguyên"))
ds.append(tinh_huong("Cảnh có giá thiếu giờ chốt", pk, pb,
    lambda k: canh(k, "insight").update(chu_man_hinh=[x for x in canh(k, "insight")["chu_man_hinh"] if x["vi_tri"] != "duoi"]),
    False, "giờ chốt"))
ds.append(tinh_huong("Kiểu cảnh không đúng định dạng", pk, pb,
    lambda k: canh(k, "insight").update(kieu_canh="bang_gia"), False, "kiểu cảnh phải là"))
ds.append(tinh_huong("Mã tư liệu chưa khai báo", pk, pb,
    lambda k: canh(k, "goc_nhin_huyk")["tu_lieu"].append({"vai_tro": "anh", "ma": "anh_ai_tu_tao"}), False, "anh_ai_tu_tao"))
ds.append(tinh_huong("Nhãn cố định không có trong định dạng", pk, pb,
    lambda k: canh(k, "ket")["chu_man_hinh"].append({"vi_tri": "tren", "noi_dung": "Inbox HuyK để đặt hàng", "lay_tu": ["nhan_co_dinh"]}),
    False, "nhãn cố định"))
ds.append(tinh_huong("Bảng giá thiếu một hãng", pk, pb,
    lambda k: k.update(bang_gia=[x for x in k["bang_gia"] if x["ma"] != "nhan_btmc"]), False, "bang_gia"))
ds.append(tinh_huong("Bảng giá sai mũi tên", pk, pb,
    lambda k: k["bang_gia"][0].update(mui_ten_ban_ra="tang"), False, "mui_ten"))
ds.append(tinh_huong("Thiếu cảnh góc nhìn HuyK", pk, pb,
    lambda k: k.update(canh=[c for c in k["canh"] if c["ma_nhip"] != "goc_nhin_huyk"]), False, "thứ tự nhịp"))
ds.append(tinh_huong("Caption không khớp title + dòng nguồn", pk, pb,
    lambda k: k.update(caption=k["title"]), False, "caption"))


def bt_khong_viet(b):
    b.update(ket_qua="khong_viet")
ds.append(tinh_huong("Bản tin khong_viet mà kịch bản vẫn viết", pk, pb, lambda k: None, False, "không phải da_viet", sua_bt=bt_khong_viet))

# --- Tin chính sách ở nhịp 4: lời có số hiệu văn bản, màn hình phải hiện tên báo ---
TIN = " Về chính sách, theo VnExpress, Thông tư 06/2024/TT-NHNN có hiệu lực từ ngày 15/01/2025."


def bt_co_tin(b):
    n = next(x for x in b["cac_nhip"] if x["ma"] == "insight"); n["loi"] += TIN
    b["loi_ban_tin"] = " ".join(x["loi"] for x in b["cac_nhip"])


def kb_co_tin(k, hien_bao):
    c = canh(k, "insight"); c["loi_hien_thi"] += TIN
    if hien_bao:
        c["chu_man_hinh"].append({"vi_tri": "duoi", "noi_dung": "VnExpress", "lay_tu": ["cac_nhip[insight].loi"]})


ds.append(tinh_huong("Có tin chính sách (số hiệu văn bản, ngày đủ), màn hình hiện tên báo", pk, pb,
    lambda k: kb_co_tin(k, True), True, sua_bt=bt_co_tin, dien=True))
ds.append(tinh_huong("Có tin chính sách nhưng màn hình thiếu tên báo", pk, pb,
    lambda k: kb_co_tin(k, False), False, "VnExpress", sua_bt=bt_co_tin, dien=True))

print(f"\n{sum(ds)}/{len(ds)} tình huống đạt")
sys.exit(0 if all(ds) else 1)
