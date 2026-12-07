#!/usr/bin/env python3
"""
Bước 2 – kiểm tra số liệu bản tin vàng.

Đọc data.json (bước 1 ghi), config/settings.yaml và giá hôm trước (tab Giá),
rồi ghi phần "kiem_tra" vào chính data.json.

Việc của file này (Claude KHÔNG tự làm các việc này):
  - đổi chuỗi số nguyên văn trên trang ra số (đồng/lượng, USD/oz, đồng/USD)
  - đổi giờ trên trang về giờ Việt Nam, xét "đã cập nhật hôm nay"
  - đối chiếu số chính với nguồn thứ hai
  - so với giá hôm trước cùng nguồn, tính tăng/giảm, gắn cờ biến động
  - tính giá thế giới quy đổi và chênh lệch trong nước – thế giới
  - viết sẵn chữ hiển thị ("135,5 triệu đồng/lượng") để bước 3 chép nguyên,
    kể cả chữ theo chỉ ("13,55 triệu đồng/chỉ") cho giá trong nước
  - tính mốc so sánh từ tab Giá: đầu tuần, đầu tháng, chuỗi ngày tăng/giảm liên tiếp
  - kết luận: dat / cho_thu_lai / dung

Cách chạy (từ thư mục gốc repo):
  python3 .claude/skills/2-kiem-tra/validate.py --data <thu_muc>/data.json \
      [--gia-hom-truoc <thu_muc>/gia-hom-truoc.json] [--settings config/settings.yaml] \
      [--schema schemas/data.schema.json]

Mã thoát: 0 = dat, 10 = cho_thu_lai, 20 = dung, 2 = lỗi của chính script.
Cần: Python 3.9+, PyYAML, jsonschema.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, date
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

try:
    import yaml
    import jsonschema
except ImportError as e:  # pragma: no cover
    print(f"THIẾU THƯ VIỆN: {e}. Cài: pip install pyyaml jsonschema", file=sys.stderr)
    sys.exit(2)
# jsonschema 4+ có Draft202012Validator; máy chỉ có bản 3.x (vd máy ảo của app Claude
# trên MacBook, Ubuntu 22.04) thì dùng Draft7Validator. Schema của repo chỉ dùng $defs,
# $ref (không kèm từ khóa khác), const, if/then/else nên hai chuẩn cho cùng kết quả.
# Bản 3.x còn ghép sai "$id" tương đối khi tìm "$ref" nên bỏ "$id" trước khi kiểm
# (mọi "$ref" của repo đều trỏ trong cùng file, "#/$defs/...").
def _Validator(schema):
    v = getattr(jsonschema, "Draft202012Validator", None)
    if v is not None:
        return v(schema)
    return jsonschema.Draft7Validator({k: x for k, x in schema.items() if k != "$id"})

PHIEN_BAN_VALIDATE = "1.1"   # 1.1 (phiên skill 3): hien_thi_theo_chi, moc_so_sanh
VN = ZoneInfo("Asia/Ho_Chi_Minh")
MA_THOAT = {"dat": 0, "cho_thu_lai": 10, "dung": 20}

DON_VI_SAU_QUY_DOI = {
    "trong_nuoc": "dong_tren_luong",
    "usd_tren_ounce": "usd_tren_ounce",
    "dong_tren_usd": "dong_tren_usd",
}
CHU_CHIEU = {"mua_vao": "mua vào", "ban_ra": "bán ra"}
CHU_DON_VI = {
    "dong_tren_luong": "đồng/lượng",
    "usd_tren_ounce": "USD/ounce",
    "dong_tren_usd": "đồng/USD",
}


# ---------------------------------------------------------------------------
# Đọc số và giờ nguyên văn
# ---------------------------------------------------------------------------

class LoiDoc(Exception):
    pass


class LoiKetNoi(Exception):
    pass


def doc_so(chuoi):
    """Đổi chuỗi số như trên trang ra Decimal. Trả None nếu chuỗi rỗng/None.
    Ném LoiDoc nếu chuỗi không phải số (vd "Liên hệ")."""
    if chuoi is None:
        return None
    s = str(chuoi).strip()
    if s == "":
        return None
    s = s.replace("$", "").replace("USD", "").replace(" ", "").replace(" ", "")
    if not re.fullmatch(r"[0-9][0-9.,]*", s):
        raise LoiDoc(f"không phải số: '{chuoi}'")
    co_phay, co_cham = "," in s, "." in s
    if co_phay and co_cham:
        # dấu đứng sau cùng là dấu thập phân
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif co_phay:
        nhom = s.split(",")
        if all(len(g) == 3 for g in nhom[1:]):
            s = s.replace(",", "")          # 133,500,000 / 13,350
        elif len(nhom) == 2:
            s = s.replace(",", ".")         # 3674,5
        else:
            raise LoiDoc(f"không rõ dấu phẩy: '{chuoi}'")
    elif co_cham:
        nhom = s.split(".")
        if len(nhom) > 2:
            if all(len(g) == 3 for g in nhom[1:]):
                s = s.replace(".", "")      # 133.500.000
            else:
                raise LoiDoc(f"không rõ dấu chấm: '{chuoi}'")
        # 1 dấu chấm: là dấu thập phân (các trang nguồn viết kiểu Anh)
    try:
        return Decimal(s)
    except InvalidOperation:
        raise LoiDoc(f"không đọc được số: '{chuoi}'")


RE_NGAY = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
RE_GIO = re.compile(r"(\d{1,2}):(\d{2})(?::(\d{2}))?\s*(AM|PM|am|pm|SA|CH)?")


def doc_gio(chuoi, mui_gio, doc_luc_iso):
    """Đổi giờ nguyên văn trên trang về datetime giờ Việt Nam.
    Trả (datetime_vn, ngay_suy_ra). ngay_suy_ra=True khi trang không ghi ngày
    và ngày được lấy theo lúc đọc."""
    if not chuoi:
        raise LoiDoc("trang không ghi giờ cập nhật")
    if not mui_gio:
        raise LoiDoc("thiếu múi giờ của giờ cập nhật")
    try:
        tz = ZoneInfo(mui_gio)
    except Exception:
        raise LoiDoc(f"múi giờ không hợp lệ: '{mui_gio}'")
    m_gio = RE_GIO.search(chuoi)
    if not m_gio:
        raise LoiDoc(f"không đọc được giờ: '{chuoi}'")
    gio, phut, giay = int(m_gio.group(1)), int(m_gio.group(2)), int(m_gio.group(3) or 0)
    ampm = (m_gio.group(4) or "").upper()
    if ampm in ("PM", "CH") and gio != 12:
        gio += 12
    if ampm in ("AM", "SA") and gio == 12:
        gio = 0
    m_ngay = RE_NGAY.search(chuoi)
    doc_luc = datetime.fromisoformat(doc_luc_iso).astimezone(tz)
    if m_ngay:
        d, mth, y = int(m_ngay.group(1)), int(m_ngay.group(2)), int(m_ngay.group(3))
        kq = datetime(y, mth, d, gio, phut, giay, tzinfo=tz)
        ngay_suy_ra = False
    else:
        kq = datetime(doc_luc.year, doc_luc.month, doc_luc.day, gio, phut, giay, tzinfo=tz)
        if kq > doc_luc + timedelta(minutes=10):
            kq -= timedelta(days=1)         # vd đọc lúc 00:05, trang ghi 11:57 PM
        ngay_suy_ra = True
    return kq.astimezone(VN), ngay_suy_ra


def trong_khung_nghi(thoi_diem_vn, khung):
    """thoi_diem_vn có nằm trong khung thị trường thế giới nghỉ cuối tuần không."""
    if not khung:
        return False

    def phut_trong_tuan(thu, gio_str):
        h, m = (int(x) for x in gio_str.split(":"))
        return thu * 1440 + h * 60 + m

    tu = phut_trong_tuan(khung["tu"]["thu"], khung["tu"]["gio"])
    den = phut_trong_tuan(khung["den"]["thu"], khung["den"]["gio"])
    x = phut_trong_tuan(thoi_diem_vn.weekday(), thoi_diem_vn.strftime("%H:%M"))
    if tu <= den:
        return tu <= x < den
    return x >= tu or x < den          # khung vắt qua cuối tuần


# ---------------------------------------------------------------------------
# Làm tròn và chữ hiển thị (bước 3 chép nguyên, không tự làm tròn)
# ---------------------------------------------------------------------------

def lam_tron(x, so_le=0):
    q = Decimal(1).scaleb(-so_le)
    return x.quantize(q, rounding=ROUND_HALF_UP)


def so_json(x, so_le):
    """Decimal -> số JSON (int nếu so_le = 0)."""
    if x is None:
        return None
    r = lam_tron(x, so_le)
    return int(r) if so_le == 0 else float(r)


def nhom_nghin(n_int):
    return f"{n_int:,}".replace(",", ".")


def chu_so(x, so_le_toi_da, giu_so_le=False):
    """Decimal -> chữ kiểu Việt: phần nghìn '.', thập phân ','.
    Mặc định bỏ số 0 thừa; giu_so_le=True thì giữ đủ so_le_toi_da chữ số."""
    r = lam_tron(abs(x), so_le_toi_da)
    nguyen = int(r)
    le = r - nguyen
    s = nhom_nghin(nguyen)
    phan_le = format(r, "f").split(".")[1] if so_le_toi_da > 0 else ""
    if giu_so_le and phan_le:
        s += "," + phan_le
    elif le != 0:
        s += "," + phan_le.rstrip("0")
    return ("-" if x < 0 else "") + s


def chu_dong(x):
    """Số đồng -> '135,5 triệu' / '650 nghìn' / '0 đồng'."""
    a = abs(x)
    if a >= 1_000_000:
        return chu_so(x / Decimal(1_000_000), 2) + " triệu"
    if a >= 1_000:
        return chu_so(x / Decimal(1_000), 0) + " nghìn"
    return chu_so(x, 0) + " đồng"


def chu_gia(x, don_vi):
    if x is None:
        return None
    if don_vi == "dong_tren_luong":
        return chu_dong(x) + " đồng/lượng"
    if don_vi == "usd_tren_ounce":
        return chu_so(x, 2, giu_so_le=True) + " USD/ounce"
    if don_vi == "dong_tren_usd":
        return chu_so(x, 0) + " đồng/USD"
    return str(x)


def chu_thay_doi(chenh, phan_tram, don_vi):
    if chenh is None:
        return None
    if chenh == 0:
        return "đứng giá"
    huong = "tăng" if chenh > 0 else "giảm"
    if don_vi == "dong_tren_luong":
        luong = chu_dong(abs(chenh)) + (" đồng/lượng" if abs(chenh) >= 1000 else "/lượng")
    elif don_vi == "usd_tren_ounce":
        luong = chu_so(abs(chenh), 2, giu_so_le=True) + " USD/ounce"
    else:
        luong = chu_so(abs(chenh), 0) + " đồng"
    return f"{huong} {luong} ({chu_so(abs(phan_tram), 2)}%)"


def phan_tram(moi, cu):
    if cu is None or moi is None or cu == 0:
        return None
    return (moi - cu) / cu * 100


def chu_theo_chi(x, chi_moi_luong):
    """Giá đồng/lượng -> chữ theo chỉ, vd '13,55 triệu đồng/chỉ'."""
    if x is None:
        return None
    return chu_dong(x / Decimal(str(chi_moi_luong))) + " đồng/chỉ"


def chu_thay_doi_theo_chi(chenh, pt, chi_moi_luong):
    """Thay đổi đồng/lượng -> chữ theo chỉ, vd 'giảm 200 nghìn đồng/chỉ (1,5%)'. Phần trăm giữ nguyên."""
    if chenh is None:
        return None
    if chenh == 0:
        return "đứng giá"
    huong = "tăng" if chenh > 0 else "giảm"
    a = abs(chenh) / Decimal(str(chi_moi_luong))
    luong = chu_dong(a) + (" đồng/chỉ" if a >= 1000 else "/chỉ")
    return f"{huong} {luong} ({chu_so(abs(pt), 2)}%)"


# ---------------------------------------------------------------------------
# Mốc so sánh từ tab Giá (đầu tuần, đầu tháng, chuỗi ngày) – chỉ cùng nguồn
# ---------------------------------------------------------------------------

def _moc(base, sc, dv, sl):
    res = {"ngay": base["ngay"].isoformat(), "nguon": base["nguon"],
           "mua_vao": so_json(base["mua_vao"], sl), "ban_ra": so_json(base["ban_ra"], sl), "hien_thi": {}}
    for c in ("mua_vao", "ban_ra"):
        if sc[c] is not None and base[c] is not None:
            ch, pt = sc[c] - base[c], phan_tram(sc[c], base[c])
            res[f"thay_doi_{c}"] = so_json(ch, sl)
            res[f"phan_tram_{c}"] = so_json(pt, 2)
            res["hien_thi"][f"thay_doi_{c}"] = chu_thay_doi(ch, pt, dv)
        else:
            res[f"thay_doi_{c}"] = None
            res[f"phan_tram_{c}"] = None
            res["hien_thi"][f"thay_doi_{c}"] = None
    return res


def _chuoi(dong, sc, c, ngay, dv, sl, lui_toi_da):
    """Số ngày liên tiếp giá chiều c đi cùng một hướng, tính cả hôm nay.
    dong: các dòng tab Giá cùng loại, cùng nguồn, xếp từ cũ đến mới. Hai dòng cách nhau quá
    lui_toi_da ngày thì coi là đứt chuỗi."""
    chuoi = [(d["ngay"], d[c]) for d in dong if d[c] is not None]
    if sc[c] is None or not chuoi:
        return None
    chuoi.append((ngay, sc[c]))
    huong = None
    n = 0
    i = len(chuoi) - 1
    while i > 0:
        (ng_moi, gia_moi), (ng_cu, gia_cu) = chuoi[i], chuoi[i - 1]
        if (ng_moi - ng_cu).days > lui_toi_da or gia_moi == gia_cu:
            break
        h = 1 if gia_moi > gia_cu else -1
        if huong is None:
            huong = h
        elif h != huong:
            break
        n += 1
        i -= 1
    if n == 0:
        return None
    tu_ngay, gia_tu = chuoi[i]
    ch, pt = sc[c] - gia_tu, phan_tram(sc[c], gia_tu)
    chu_huong = "tăng" if huong > 0 else "giảm"
    return {"huong": "tang" if huong > 0 else "giam", "so_ngay": n, "tu_ngay": tu_ngay.isoformat(),
            "gia_tu_ngay": so_json(gia_tu, sl), "thay_doi": so_json(ch, sl), "phan_tram": so_json(pt, 2),
            "hien_thi": f"{chu_huong} {n} ngày liên tiếp" if n >= 2 else f"{chu_huong} 1 ngày",
            "hien_thi_thay_doi": chu_thay_doi(ch, pt, dv)}


def moc_so_sanh(ds, ma, nguon, ngay, sc, dv, sl, lui_toi_da):
    dong = sorted((d for d in ds if d["ma"] == ma and d["nguon"] == nguon
                   and (d["mua_vao"] is not None or d["ban_ra"] is not None)), key=lambda d: d["ngay"])
    if not dong:
        return None
    dau_tuan = ngay - timedelta(days=ngay.weekday())
    dau_thang = ngay.replace(day=1)
    trong_tuan = [d for d in dong if dau_tuan <= d["ngay"] < ngay]
    trong_thang = [d for d in dong if dau_thang <= d["ngay"] < ngay]
    return {
        "dau_tuan": _moc(trong_tuan[0], sc, dv, sl) if trong_tuan else None,
        "dau_thang": _moc(trong_thang[0], sc, dv, sl) if trong_thang else None,
        "chuoi_ngay": {c: _chuoi(dong, sc, c, ngay, dv, sl, lui_toi_da) for c in ("mua_vao", "ban_ra")},
    }


# ---------------------------------------------------------------------------
# Quy đổi một lần đọc
# ---------------------------------------------------------------------------

def quy_doi_doc(doc, ma_loai, settings, ngay, lay_chieu):
    """Trả dict số đã quy đổi + danh sách lỗi đọc. Không ném lỗi."""
    he_so = settings["quy_doi"]["he_so_ve_dong_tren_luong"]
    dv = doc["don_vi_tren_trang"]
    loi = []
    if dv in he_so:
        k = Decimal(str(he_so[dv]))
        don_vi_ra = "dong_tren_luong"
    elif dv in ("usd_tren_ounce", "dong_tren_usd"):
        k = Decimal(1)
        don_vi_ra = dv
    else:
        k = None
        don_vi_ra = None
        loi.append(f"đơn vị '{dv}' không có trong settings")
    so = {}
    for chieu, khoa in (("mua_vao", "mua_vao_nguyen_van"), ("ban_ra", "ban_ra_nguyen_van")):
        try:
            v = doc_so(doc.get(khoa))
        except LoiDoc as e:
            loi.append(f"{chieu}: {e}")
            v = None
        if v is not None and k is not None:
            v = v * k
        so[chieu] = v
    try:
        gio_vn, ngay_suy_ra = doc_gio(doc.get("gio_cap_nhat_nguyen_van"), doc.get("mui_gio"), doc["doc_luc"])
    except LoiDoc as e:
        loi.append(f"giờ: {e}")
        gio_vn, ngay_suy_ra = None, False
    return {
        "trang": doc["trang"],
        "nguon": doc["ten_nguon"],
        "la_nguon_thay_the": doc.get("la_nguon_thay_the", False),
        "url": doc.get("url"),
        "don_vi": don_vi_ra,
        "mua_vao": so["mua_vao"],
        "ban_ra": so["ban_ra"],
        "gio": gio_vn,
        "ngay_suy_ra": ngay_suy_ra,
        "loi": loi,
    }


def so_le_theo_don_vi(dv):
    return {"dong_tren_luong": 0, "usd_tren_ounce": 3, "dong_tren_usd": 2}.get(dv, 3)


# ---------------------------------------------------------------------------
# Giá hôm trước (tab Giá)
# ---------------------------------------------------------------------------

def doc_gia_hom_truoc(duong_dan, settings, ngay_hom_nay):
    """Đọc file gia-hom-truoc.json (Claude chép nguyên các ô của tab Giá).
    Trả (danh_sach_dong, thong_tin)."""
    if not duong_dan:
        return [], {"co_du_lieu": False, "ghi_chu": "Không có file giá hôm trước (tab Giá chưa đọc được hoặc chưa có)."}
    p = Path(duong_dan)
    if not p.exists():
        return [], {"co_du_lieu": False, "ghi_chu": f"Không thấy file {p.name}."}
    raw = json.loads(p.read_text(encoding="utf-8"))
    if raw.get("loi_ket_noi"):
        # Sheets không phản hồi sau 1 lần thử lại: lỗi công cụ -> xử lý như lỗi số liệu (CLAUDE.md quy tắc 2)
        raise LoiKetNoi(f"không đọc được tab Giá: {raw['loi_ket_noi']}")
    hang = raw.get("hang") or []
    if not hang:
        return [], {"co_du_lieu": False, "ghi_chu": raw.get("ghi_chu") or "Tab Giá chưa có dòng nào."}
    cot = settings["noi_giao"]["cot_tab_gia"]
    tieu_de = [str(x).strip() for x in hang[0]]
    try:
        vi_tri = {k: tieu_de.index(v) for k, v in cot.items()}
    except ValueError as e:
        raise LoiDoc(f"tab Giá thiếu cột: {e}")
    ds = []
    for h in hang[1:]:
        def o(k):
            i = vi_tri[k]
            return h[i] if i < len(h) else None
        try:
            ngay = date.fromisoformat(str(o("ngay")).strip())
        except ValueError:
            continue
        if ngay >= ngay_hom_nay:
            continue
        try:
            mv = doc_so(o("mua_vao"))
            br = doc_so(o("ban_ra"))
        except LoiDoc:
            continue
        ds.append({
            "ngay": ngay,
            "ma": str(o("ma_loai_gia") or "").strip(),
            "nguon": str(o("nguon") or "").strip(),
            "mua_vao": mv,
            "ban_ra": br,
        })
    return ds, {"co_du_lieu": True, "ghi_chu": f"Đọc {len(ds)} dòng trước ngày {ngay_hom_nay.isoformat()} từ tab Giá."}


def tim_hom_truoc(ds, ma, nguon, ngay_hom_nay, lui_toi_da):
    ung_vien = [d for d in ds
                if d["ma"] == ma and d["nguon"] == nguon
                and (d["mua_vao"] is not None or d["ban_ra"] is not None)
                and (ngay_hom_nay - d["ngay"]).days <= lui_toi_da]
    if not ung_vien:
        return None
    return max(ung_vien, key=lambda d: d["ngay"])


# ---------------------------------------------------------------------------
# Kiểm tra từng loại giá
# ---------------------------------------------------------------------------

def kiem_tra_loai(muc, cau_hinh, settings, ngay, ds_hom_truoc, hien_tai_vn):
    kt = settings["kiem_tra"]
    ma = muc["ma"]
    bat_buoc = muc["bat_buoc"]
    lay_chieu = cau_hinh.get("lay_chieu", ["mua_vao", "ban_ra"])
    out = {
        "ma": ma,
        "ten_hien_thi": muc["ten_hien_thi"],
        "bat_buoc": bat_buoc,
        "ket_qua": "dat",
        "ly_do": None,
        "nguon": None, "trang": None, "la_nguon_thay_the": False, "url": None,
        "don_vi": None,
        "mua_vao": None, "ban_ra": None,
        "gio_cap_nhat": None, "ngay_suy_ra": False, "cap_nhat_hom_nay": False,
        "doi_chieu": None,
        "so_hom_truoc": None,
        "canh_bao_bien_dong": False,
        "hien_thi": {},
        "hien_thi_theo_chi": None,
        "moc_so_sanh": None,
    }
    loi_dung, canh_bao, ghi_chu = [], [], []

    def bo_hoac_dung(ket_qua, ly_do, la_loi_cap_nhat=False):
        out["ket_qua"] = ket_qua
        out["ly_do"] = ly_do
        if bat_buoc and not la_loi_cap_nhat:
            loi_dung.append(f"{muc['ten_hien_thi']}: {ly_do}")
        elif not bat_buoc:
            out["ket_qua"] = "bo_qua"
            ghi_chu.append(f"Bỏ {muc['ten_hien_thi']}: {ly_do}")

    if muc["trang_thai"] != "lay_duoc" or muc.get("so_chinh") is None:
        bo_hoac_dung("loi", f"bước 1 không lấy được ({muc['trang_thai']})")
        return out, loi_dung, canh_bao, ghi_chu, None

    sc = quy_doi_doc(muc["so_chinh"], ma, settings, ngay, lay_chieu)
    out.update({"nguon": sc["nguon"], "trang": sc["trang"], "la_nguon_thay_the": sc["la_nguon_thay_the"],
                "url": sc["url"], "don_vi": sc["don_vi"]})
    dv = sc["don_vi"]
    sl = so_le_theo_don_vi(dv)
    out["mua_vao"] = so_json(sc["mua_vao"], sl)
    out["ban_ra"] = so_json(sc["ban_ra"], sl)
    if sc["gio"]:
        out["gio_cap_nhat"] = sc["gio"].strftime("%Y-%m-%d %H:%M")
        out["ngay_suy_ra"] = sc["ngay_suy_ra"]
    if sc["la_nguon_thay_the"]:
        ghi_chu.append(f"{muc['ten_hien_thi']} dùng nguồn thay thế: giá tại {sc['nguon']}.")
    if sc["trang"] == "nguoi_duyet_cung_cap":
        ghi_chu.append(f"{muc['ten_hien_thi']}: số do người duyệt cung cấp.")

    # 1. đọc được số và giờ chưa
    thieu_chieu = [c for c in lay_chieu if sc[c] is None]
    if sc["loi"] or thieu_chieu:
        ly_do = "; ".join(sc["loi"] + [f"thiếu {c}" for c in thieu_chieu if not any(c in l for l in sc["loi"])])
        bo_hoac_dung("loi", ly_do)
        return out, loi_dung, canh_bao, ghi_chu, sc

    # 2. đã cập nhật hôm nay chưa
    hom_nay = sc["gio"].date() == ngay
    if hom_nay and sc["ngay_suy_ra"] and trong_khung_nghi(sc["gio"], kt.get("thi_truong_the_gioi_nghi")):
        hom_nay = False
        ly_do_cu = "thị trường thế giới đang nghỉ cuối tuần, trang không ghi ngày nên không chắc là giá hôm nay"
    else:
        ly_do_cu = f"giờ cập nhật trên trang là {out['gio_cap_nhat']}, chưa phải hôm nay"
    out["cap_nhat_hom_nay"] = hom_nay
    if not hom_nay:
        if sc["trang"] == "nguoi_duyet_cung_cap":
            pass  # số người duyệt đưa: không xét giờ trang
        elif bat_buoc:
            out["ket_qua"] = "chua_cap_nhat"
            out["ly_do"] = ly_do_cu
            return out, loi_dung, canh_bao, ghi_chu, sc
        else:
            bo_hoac_dung("bo_qua", ly_do_cu)
            return out, loi_dung, canh_bao, ghi_chu, sc
    elif sc["gio"] > hien_tai_vn + timedelta(minutes=10) and not sc["ngay_suy_ra"]:
        canh_bao.append(f"{muc['ten_hien_thi']}: giờ cập nhật {out['gio_cap_nhat']} ở sau lúc kiểm tra, xem lại giờ trên trang.")

    # 3. đối chiếu
    out["doi_chieu"] = doi_chieu(muc, cau_hinh, sc, settings, ngay, loi_dung, canh_bao, ghi_chu)

    # 4. so hôm trước (chỉ cùng nguồn)
    ht = tim_hom_truoc(ds_hom_truoc, ma, sc["nguon"], ngay, kt["so_hom_truoc_lui_toi_da_ngay"])
    if ht:
        sht = {"ngay": ht["ngay"].isoformat(), "nguon": ht["nguon"],
               "mua_vao": so_json(ht["mua_vao"], sl), "ban_ra": so_json(ht["ban_ra"], sl)}
        for c in ("mua_vao", "ban_ra"):
            if sc[c] is not None and ht[c] is not None:
                ch = sc[c] - ht[c]
                pt = phan_tram(sc[c], ht[c])
                sht[f"thay_doi_{c}"] = so_json(ch, sl)
                sht[f"phan_tram_{c}"] = so_json(pt, 2)
                out["hien_thi"][f"thay_doi_{c}"] = chu_thay_doi(ch, pt, dv)
            else:
                sht[f"thay_doi_{c}"] = None
                sht[f"phan_tram_{c}"] = None
        out["so_hom_truoc"] = sht
        chieu_bd = kt["bien_dong_so_theo_chieu"]
        pt_bd = sht.get(f"phan_tram_{chieu_bd}")
        if ma in kt["bien_dong_ap_dung_cho"] and pt_bd is not None and abs(pt_bd) > kt["bien_dong_canh_bao_phan_tram"]:
            out["canh_bao_bien_dong"] = True
            canh_bao.append(
                f"{muc['ten_hien_thi']}: {CHU_CHIEU[chieu_bd]} {chu_thay_doi(sc[chieu_bd] - ht[chieu_bd], phan_tram(sc[chieu_bd], ht[chieu_bd]), dv)} "
                f"so với {sht['ngay']}, vượt {kt['bien_dong_canh_bao_phan_tram']}%: kiểm tra kỹ trước khi đăng.")
        if (ngay - ht["ngay"]).days > 1:
            ghi_chu.append(f"{muc['ten_hien_thi']}: so với ngày {sht['ngay']} (gần nhất cùng nguồn {sc['nguon']}).")
    elif ds_hom_truoc:
        ghi_chu.append(f"{muc['ten_hien_thi']}: không có giá cùng nguồn {sc['nguon']} trong "
                       f"{kt['so_hom_truoc_lui_toi_da_ngay']} ngày trước, không tính tăng/giảm.")

    # 5. mốc so sánh (đầu tuần, đầu tháng, chuỗi ngày) – chỉ cùng nguồn
    out["moc_so_sanh"] = moc_so_sanh(ds_hom_truoc, ma, sc["nguon"], ngay, sc, dv, sl,
                                     kt["so_hom_truoc_lui_toi_da_ngay"])

    # 6. chữ hiển thị
    out["hien_thi"]["mua_vao"] = chu_gia(sc["mua_vao"], dv)
    out["hien_thi"]["ban_ra"] = chu_gia(sc["ban_ra"], dv)
    if dv == "dong_tren_luong":
        cml = settings["quy_doi"]["chi_moi_luong"]
        sht = out["so_hom_truoc"]
        tc = {"mua_vao": chu_theo_chi(sc["mua_vao"], cml), "ban_ra": chu_theo_chi(sc["ban_ra"], cml)}
        for c in ("mua_vao", "ban_ra"):
            if sht and sht.get(f"thay_doi_{c}") is not None:
                tc[f"thay_doi_{c}"] = chu_thay_doi_theo_chi(sc[c] - ht[c], phan_tram(sc[c], ht[c]), cml)
            else:
                tc[f"thay_doi_{c}"] = None
        out["hien_thi_theo_chi"] = tc
    if out["ket_qua"] == "dat" and loi_dung:
        out["ket_qua"] = "loi"
        out["ly_do"] = loi_dung[-1]
    return out, loi_dung, canh_bao, ghi_chu, sc


def doi_chieu(muc, cau_hinh, sc, settings, ngay, loi_dung, canh_bao, ghi_chu):
    kt = settings["kiem_tra"]
    ten = muc["ten_hien_thi"]
    if not cau_hinh.get("doi_chieu"):
        return None                       # settings không có nguồn đối chiếu
    dc_doc = muc.get("doi_chieu")
    if dc_doc is None:
        ghi_chu.append(f"{ten}: không có số đối chiếu (bước 1 không đọc được nguồn thứ hai).")
        return {"ket_qua": "khong_co", "ly_do": "bước 1 không đọc được nguồn đối chiếu"}
    dc = quy_doi_doc(dc_doc, muc["ma"], settings, ngay, None)
    dv = sc["don_vi"]
    sl = so_le_theo_don_vi(dv)
    res = {
        "nguon": dc["nguon"],
        "mua_vao": so_json(dc["mua_vao"], sl),
        "ban_ra": so_json(dc["ban_ra"], sl),
        "gio_cap_nhat": dc["gio"].strftime("%Y-%m-%d %H:%M") if dc["gio"] else None,
        "so_chieu": None, "so_chinh_dem_so": None, "so_doi_chieu_dem_so": None,
        "lech": None, "lech_phan_tram": None, "nguong": None,
        "ket_qua": None, "ly_do": None,
    }
    if dc["loi"] or dc["don_vi"] != dv:
        res["ket_qua"] = "khong_so"
        res["ly_do"] = "; ".join(dc["loi"]) or f"khác đơn vị ({dc['don_vi']} / {dv})"
        ghi_chu.append(f"{ten}: không đối chiếu được ({res['ly_do']}).")
        return res
    linh = sc["trang"] == "nguoi_duyet_cung_cap"

    if dv == "usd_tren_ounce":
        # Kitco: điểm giữa Bid/Ask; DOJI: 1 giá (ở ban_ra)
        hai = [x for x in (sc["mua_vao"], sc["ban_ra"]) if x is not None]
        a = sum(hai) / len(hai)
        b = dc["ban_ra"] if dc["ban_ra"] is not None else dc["mua_vao"]
        if b is None:
            res.update(ket_qua="khong_so", ly_do="nguồn đối chiếu không có số")
            return res
        if sc["gio"] and dc["gio"]:
            tre = abs((sc["gio"] - dc["gio"]).total_seconds()) / 60
        else:
            tre = None
        gan = tre is not None and tre <= kt["the_gioi_gan_nhau_toi_da_phut"]
        nguong = kt["lech_the_gioi_toi_da_phan_tram"] if gan else kt["lech_the_gioi_toi_da_phan_tram_khi_tre"]
        lech = a - b
        pt = abs(lech) / b * 100
        res.update(so_chieu="diem_giua_bid_ask", so_chinh_dem_so=so_json(a, 3), so_doi_chieu_dem_so=so_json(b, 3),
                   lech=so_json(lech, 3), lech_phan_tram=so_json(pt, 3),
                   nguong={"phan_tram": nguong, "hai_gio_cach_nhau_phut": None if tre is None else int(tre)})
        if pt > Decimal(str(nguong)):
            res["ket_qua"] = "lech_qua_nguong"
            res["ly_do"] = (f"Kitco (giữa Bid/Ask) {chu_so(a, 2)} so với {dc['nguon']} {chu_so(b, 2)} USD/oz, "
                            f"lệch {chu_so(pt, 2)}% > {chu_so(Decimal(str(nguong)), 2)}%")
            (canh_bao if linh else loi_dung).append(f"{ten}: {res['ly_do']}")
        else:
            res["ket_qua"] = "khop"
            if not gan:
                ghi_chu.append(f"{ten}: hai giờ cập nhật cách nhau "
                               f"{'không rõ' if tre is None else str(int(tre)) + ' phút'}, đối chiếu theo ngưỡng nới {nguong}%.")
        return res

    if dv == "dong_tren_luong":
        nguong = Decimal(str(kt["lech_trong_nuoc_toi_da_dong_tren_luong"]))
        chieu_so = kt["doi_chieu_trong_nuoc_theo_chieu"]
        res["so_chieu"] = chieu_so[0] if len(chieu_so) == 1 else "ca_hai"
        res["nguong"] = {"dong_tren_luong": int(nguong)}
        if dc["gio"] and dc["gio"].date() != ngay:
            res.update(ket_qua="khong_so", ly_do=f"số đối chiếu chưa cập nhật hôm nay ({res['gio_cap_nhat']})")
            ghi_chu.append(f"{ten}: {res['ly_do']}, không đối chiếu.")
            return res
        lech_max, chi_tiet = None, []
        for c in chieu_so:
            if sc[c] is None or dc[c] is None:
                continue
            l = sc[c] - dc[c]
            chi_tiet.append((c, l))
            if lech_max is None or abs(l) > abs(lech_max[1]):
                lech_max = (c, l)
        if lech_max is None:
            res.update(ket_qua="khong_so", ly_do="thiếu số ở chiều cần so")
            ghi_chu.append(f"{ten}: không đối chiếu được ({res['ly_do']}).")
            return res
        c, l = lech_max
        res.update(so_chinh_dem_so=so_json(sc[c], 0), so_doi_chieu_dem_so=so_json(dc[c], 0),
                   lech=so_json(l, 0), lech_phan_tram=so_json(abs(l) / dc[c] * 100, 3))
        if abs(l) > nguong:
            res["ket_qua"] = "lech_qua_nguong"
            res["ly_do"] = (f"{CHU_CHIEU[c]} {sc['nguon']} {nhom_nghin(int(sc[c]))} so với "
                            f"{dc['nguon']} {nhom_nghin(int(dc[c]))} đồng/lượng, lệch "
                            f"{nhom_nghin(int(abs(l)))} > {nhom_nghin(int(nguong))}")
            (canh_bao if linh else loi_dung).append(f"{ten}: {res['ly_do']}")
        else:
            res["ket_qua"] = "khop"
        return res

    if dv == "dong_tren_usd":
        nguong = Decimal(str(kt["lech_ty_gia_toi_da_phan_tram"]))
        if sc["ban_ra"] is None or dc["ban_ra"] is None:
            res.update(ket_qua="khong_so", ly_do="thiếu số bán ra")
            return res
        l = sc["ban_ra"] - dc["ban_ra"]
        pt = abs(l) / dc["ban_ra"] * 100
        res.update(so_chieu="ban_ra", so_chinh_dem_so=so_json(sc["ban_ra"], 2), so_doi_chieu_dem_so=so_json(dc["ban_ra"], 2),
                   lech=so_json(l, 2), lech_phan_tram=so_json(pt, 3), nguong={"phan_tram": float(nguong)})
        res["ket_qua"] = "lech_qua_nguong" if pt > nguong else "khop"
        if res["ket_qua"] == "lech_qua_nguong":
            res["ly_do"] = f"tỷ giá lệch {chu_so(pt, 2)}% > {nguong}%"
            ghi_chu.append(f"{ten}: {res['ly_do']}.")
        return res
    return res


# ---------------------------------------------------------------------------
# Chênh lệch trong nước – thế giới
# ---------------------------------------------------------------------------

def chenh_lech_tn_tg(ket_qua_loai, so_doc, settings):
    tg = ket_qua_loai.get("the_gioi")
    tygia = ket_qua_loai.get("ty_gia_usd")
    if not tg or tg["ket_qua"] != "dat":
        return {"tinh_duoc": False, "ly_do": "không có giá thế giới đạt kiểm tra"}
    if not tygia or tygia["ket_qua"] != "dat" or so_doc.get("ty_gia_usd") is None:
        return {"tinh_duoc": False, "ly_do": "không có tỷ giá đạt kiểm tra"}
    q = settings["quy_doi"]
    he_so = Decimal(str(q["gram_moi_luong"])) / Decimal(str(q["gram_moi_ounce"]))
    ty = so_doc["ty_gia_usd"]["ban_ra"]
    tgd = so_doc["the_gioi"]
    quy = {c: (tgd[c] * ty * he_so if tgd[c] is not None else None) for c in ("mua_vao", "ban_ra")}
    res = {
        "tinh_duoc": True, "ly_do": None,
        "cong_thuc": "USD/oz x tỷ giá Vietcombank bán ra x gram_moi_luong / gram_moi_ounce (chưa gồm thuế, phí)",
        "ty_gia": so_json(ty, 2),
        "the_gioi_quy_doi": {c: so_json(v, 0) for c, v in quy.items()},
        "hien_thi_the_gioi_quy_doi": {c: chu_gia(v, "dong_tren_luong") for c, v in quy.items()},
        "theo_loai": [],
    }
    for ma, kq in ket_qua_loai.items():
        if ma in ("the_gioi", "ty_gia_usd") or kq["ket_qua"] != "dat" or kq["don_vi"] != "dong_tren_luong":
            continue
        tn = so_doc[ma]
        dong = {"ma": ma, "ten_hien_thi": kq["ten_hien_thi"]}
        for c in ("mua_vao", "ban_ra"):
            if tn[c] is not None and quy[c] is not None:
                ch = tn[c] - quy[c]
                dong[c] = so_json(ch, 0)
                dong[f"hien_thi_{c}"] = ("cao hơn " if ch >= 0 else "thấp hơn ") + chu_dong(abs(ch)) + " đồng/lượng"
            else:
                dong[c] = None
                dong[f"hien_thi_{c}"] = None
        res["theo_loai"].append(dong)
    return res


# ---------------------------------------------------------------------------
# Chương trình chính
# ---------------------------------------------------------------------------

def doc_settings(p=None):
    """settings.yaml (dùng chung, có trên git) đè thêm tai-khoan.yaml (riêng từng người, không lên git).
    tai-khoan.yaml lấy theo biến môi trường TINVANG_TAI_KHOAN nếu có, không thì nằm cạnh settings.yaml."""
    import os
    p = Path(p)
    st = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    tk = Path(os.environ.get("TINVANG_TAI_KHOAN") or p.parent / "tai-khoan.yaml")
    if tk.exists():
        _gop(st, yaml.safe_load(tk.read_text(encoding="utf-8")) or {})
    return st


def _gop(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            _gop(a[k], v)
        else:
            a[k] = v


def main():
    ap = argparse.ArgumentParser(description="Bước 2 – kiểm tra data.json")
    ap.add_argument("--data", required=True)
    ap.add_argument("--settings", default="config/settings.yaml")
    ap.add_argument("--schema", default="schemas/data.schema.json")
    ap.add_argument("--gia-hom-truoc", default=None)
    ap.add_argument("--bay-gio", default=None, help="Chỉ dùng khi kiểm thử: giả lập giờ chạy (ISO).")
    args = ap.parse_args()

    p_data = Path(args.data)
    data = json.loads(p_data.read_text(encoding="utf-8"))
    settings = doc_settings(args.settings)
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
    hien_tai = datetime.fromisoformat(args.bay_gio).astimezone(VN) if args.bay_gio else datetime.now(VN)

    loi_dung, canh_bao, ghi_chu, can_thu_lai = [], [], [], []
    ket_qua_loai, so_doc = {}, {}
    thong_tin_ht = {"co_du_lieu": False, "ghi_chu": None}

    # A. phiếu bước 1 đúng mẫu chưa (kiểm với kiem_tra = null)
    ban_kiem = dict(data, kiem_tra=None)
    loi_mau = sorted(_Validator(schema).iter_errors(ban_kiem), key=lambda e: list(e.path))
    if loi_mau:
        for e in loi_mau[:5]:
            loi_dung.append(f"data.json sai mẫu tại {'/'.join(str(x) for x in e.path) or '(gốc)'}: {e.message}")

    if not loi_mau:
        ngay = date.fromisoformat(data["ngay"])
        cau_hinh_theo_ma = {c["ma"]: c for c in settings["loai_gia"]}
        # B. thiếu loại giá nào so với settings
        co_trong_phieu = {m["ma"] for m in data["gia"]}
        for c in settings["loai_gia"]:
            if c["ma"] not in co_trong_phieu:
                (loi_dung if c["bat_buoc"] else ghi_chu).append(f"Phiếu thiếu mục {c['ten_hien_thi']}.")
        # C. giá hôm trước
        try:
            ds_ht, thong_tin_ht = doc_gia_hom_truoc(args.gia_hom_truoc, settings, ngay)
        except LoiDoc as e:
            ds_ht, thong_tin_ht = [], {"co_du_lieu": False, "ghi_chu": f"Không đọc được tab Giá: {e}"}
        except LoiKetNoi as e:
            ds_ht, thong_tin_ht = [], {"co_du_lieu": False, "ghi_chu": str(e)}
            loi_dung.append(f"Google Sheets: {e}")
        if not thong_tin_ht["co_du_lieu"]:
            ghi_chu.append(f"Chưa so với hôm trước: {thong_tin_ht['ghi_chu']}")
        # D. từng loại giá
        for muc in data["gia"]:
            ch = cau_hinh_theo_ma.get(muc["ma"])
            if ch is None:
                ghi_chu.append(f"Bỏ mục '{muc['ma']}': không có trong settings.")
                continue
            kq, ld, cb, gc, sc = kiem_tra_loai(muc, ch, settings, ngay, ds_ht, hien_tai)
            ket_qua_loai[muc["ma"]] = kq
            if sc is not None:
                so_doc[muc["ma"]] = sc
            loi_dung += ld
            canh_bao += cb
            ghi_chu += gc
            if kq["ket_qua"] == "chua_cap_nhat":
                can_thu_lai.append(muc["ma"])

    # E. kết luận
    so_lan = settings["thu_lai_gia_chua_cap_nhat"]["so_lan"]
    lan_quet = data.get("lan_quet", 1)
    het_luot = lan_quet > so_lan
    if can_thu_lai and het_luot:
        for ma in can_thu_lai:
            kq = ket_qua_loai[ma]
            loi_dung.append(f"{kq['ten_hien_thi']}: {kq['ly_do']} (đã quét {lan_quet} lần)")
    if loi_dung:
        ket_luan = "dung"
    elif can_thu_lai:
        ket_luan = "cho_thu_lai"
    else:
        ket_luan = "dat"

    chenh = chenh_lech_tn_tg(ket_qua_loai, so_doc, settings) if ket_luan == "dat" else \
        {"tinh_duoc": False, "ly_do": "lần kiểm tra chưa đạt"}
    if ket_luan == "dat" and not chenh["tinh_duoc"]:
        ghi_chu.append(f"Không tính chênh lệch trong nước – thế giới: {chenh['ly_do']}.")

    # F. dòng trạng thái ngắn cho tab Lần chạy
    tong = len(settings["loai_gia"])
    dat = sum(1 for k in ket_qua_loai.values() if k["ket_qua"] == "dat")
    if ket_luan == "dung":
        dong = "Dừng: " + loi_dung[0]
        if len(loi_dung) > 1:
            dong += f" (+{len(loi_dung) - 1} lỗi khác)"
    elif ket_luan == "cho_thu_lai":
        ten = ", ".join(ket_qua_loai[m]["ten_hien_thi"] for m in can_thu_lai)
        dong = f"Chờ thử lại (lần quét {lan_quet}/{so_lan + 1}): {ten} chưa cập nhật hôm nay"
    else:
        dong = f"Đạt · {dat}/{tong} giá"
        bo = [k["ten_hien_thi"] for k in ket_qua_loai.values() if k["ket_qua"] == "bo_qua"]
        if bo:
            dong += " · bỏ " + ", ".join(bo)
        co = [k["ten_hien_thi"] for k in ket_qua_loai.values() if k["canh_bao_bien_dong"]]
        if co:
            dong += " · CỜ biến động: " + ", ".join(co)
        elif canh_bao:
            dong += " · có cảnh báo"

    data["kiem_tra"] = {
        "phien_ban_validate": PHIEN_BAN_VALIDATE,
        "chay_luc": hien_tai.isoformat(timespec="seconds"),
        "ket_luan": ket_luan,
        "dong_trang_thai": dong,
        "lan_quet": lan_quet,
        "so_lan_thu_lai_toi_da": so_lan,
        "can_thu_lai": can_thu_lai,
        "ly_do_dung": loi_dung,
        "kiem_tra_ky_truoc_khi_dang": bool(canh_bao),
        "canh_bao": canh_bao,
        "ghi_chu": ghi_chu,
        "gia_hom_truoc": thong_tin_ht,
        "gia": list(ket_qua_loai.values()),
        "chenh_lech_trong_nuoc_the_gioi": chenh,
    }

    # G. phiếu sau khi ghi phải đúng mẫu
    loi_sau = [] if loi_mau else list(_Validator(schema).iter_errors(data))
    if loi_sau:
        data["kiem_tra"]["ket_luan"] = "dung"
        msg = [f"kiem_tra sai mẫu tại {'/'.join(str(x) for x in e.path)}: {e.message}" for e in loi_sau[:5]]
        data["kiem_tra"]["ly_do_dung"] = msg
        data["kiem_tra"]["dong_trang_thai"] = "Dừng: lỗi validate.py – " + msg[0]
        data["kiem_tra"]["gia"] = []
        data["kiem_tra"]["chenh_lech_trong_nuoc_the_gioi"] = {"tinh_duoc": False, "ly_do": "lỗi validate.py"}
        ket_luan = "dung"

    p_data.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"KET_LUAN={ket_luan}")
    print(data["kiem_tra"]["dong_trang_thai"])
    for x in data["kiem_tra"]["ly_do_dung"]:
        print("  DỪNG  - " + x)
    for x in canh_bao:
        print("  CỜ    - " + x)
    for x in ghi_chu:
        print("  GHI   - " + x)
    sys.exit(MA_THOAT[ket_luan])


if __name__ == "__main__":
    main()
