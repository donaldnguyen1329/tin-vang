#!/usr/bin/env python3
"""
Bước 6 – giao hàng (phần code). Code dựng sẵn mọi chữ, số đi ra cho người; Claude chỉ đẩy kết quả lên
Drive / Docs / Sheets / chat, không gõ lại chữ hay số (quy tắc 1 CLAUDE.md).

  nen           : nén video.mp4 -> video-nen.mp4 theo settings noi_giao.nen_video, kiểm (thời lượng, khung, tiếng, dung lượng)
  dong-gia      : dựng các dòng tab Giá từ data.json > kiem_tra.gia[] -> dong-gia.json (chỉ khi bước 2 đạt)
  dong-lan-chay : dựng một dòng tab Lần chạy (24 cột) từ các phiếu + lan-chay.json -> dong-lan-chay.json
  doc           : dựng nội dung Google Doc (doc.md, theo mau-doc.md) và tin nhắn giao (tin-nhan.md)
  phieu         : ghi / kiểm giao-hang.json; với --duyet: ghi lựa chọn duyệt, in 4 ô U–X để ghi lên Sheet

Cách chạy (từ thư mục gốc repo), xem SKILL.md:
  .venv/bin/python .claude/skills/6-giao-hang/giao_hang.py nen --thu-muc <thu_muc>
  .venv/bin/python .claude/skills/6-giao-hang/giao_hang.py dong-gia --thu-muc <thu_muc>
  .venv/bin/python .claude/skills/6-giao-hang/giao_hang.py dong-lan-chay --thu-muc <thu_muc> --link thu_muc=<url> --link doc=<url>
  .venv/bin/python .claude/skills/6-giao-hang/giao_hang.py doc --thu-muc <thu_muc> --link video=<url> --link thu_muc=<url> --link doc=<url>
  .venv/bin/python .claude/skills/6-giao-hang/giao_hang.py phieu --thu-muc <thu_muc> --ket-qua da_giao --link ... --dong-sheet 5 [--da-don <tên file> ...]
  .venv/bin/python .claude/skills/6-giao-hang/giao_hang.py phieu --thu-muc <thu_muc> --duyet Sửa --ly-do "<lý do>"

Mã thoát: 0 = đạt, 1 = không đạt, 2 = lỗi của chính script.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    import jsonschema
    import yaml
except ImportError as e:  # pragma: no cover
    print(f"THIẾU THƯ VIỆN: {e}. Cài: pip install pyyaml jsonschema", file=sys.stderr)
    sys.exit(2)

THU_MUC = Path(__file__).resolve().parent
GOC = THU_MUC.parents[2]
SCHEMA = GOC / "schemas/giao-hang.schema.json"
VN = dt.timezone(dt.timedelta(hours=7))

TIEU_DE_GIA = ["Ngày", "Mã lần chạy", "Mã loại giá", "Loại giá", "Mua vào", "Bán ra", "Đơn vị",
               "Giờ cập nhật trên trang", "Nguồn", "Nguồn thay thế", "Link", "Đối chiếu: mua vào",
               "Đối chiếu: bán ra", "Nguồn đối chiếu", "Ghi chú"]
TIEU_DE_LAN_CHAY = ["Ngày", "Mã lần chạy", "Loại bản", "Làm lại từ", "Bắt đầu", "Giao lúc", "Đúng giờ?",
                    "Nơi chạy", "Kết quả lần chạy", "Bước 1 · Thu thập", "Bước 2 · Kiểm tra", "Bước 3 · Bản tin",
                    "Bước 4 · Kịch bản", "Bước 5a · Người dẫn", "Bước 5b · Hậu kỳ", "Cần xem kỹ trước khi đăng",
                    "Thư mục Drive", "Google Doc", "Clip người dẫn (HeyGen)", "Title", "Duyệt", "Lý do Sửa/Bỏ",
                    "Duyệt lúc", "Tính vào tỷ lệ đạt?"]
DON_VI = {"dong_tren_luong": "đồng/lượng", "usd_tren_ounce": "USD/oz", "dong_tren_usd": "đồng/USD"}
NOI_CHAY = {"may_chay": "Máy chạy", "dam_may": "Đám mây"}
TEN_BUOC = {"0": "Chuẩn bị", "1": "Thu thập", "2": "Kiểm tra", "3": "Bản tin", "4": "Kịch bản",
            "5a": "Người dẫn", "5b": "Hậu kỳ", "6": "Giao hàng"}
COT_BUOC = {"1": 9, "2": 10, "3": 11, "4": 12, "5a": 13, "5b": 14}     # chỉ số cột (A = 0)
TEN_NHIP = {"hook": "Hook", "gia_hien_tai": "Giá hiện tại", "the_gioi_chenh_lech": "Thế giới và chênh lệch",
            "insight": "Insight", "goc_nhin_huyk": "Góc nhìn HuyK", "ket": "Kết"}
TEN_NHIP_NGAN = {"hook": "Hook", "gia_hien_tai": "Giá hiện tại", "the_gioi_chenh_lech": "Thế giới",
                 "insight": "Insight", "goc_nhin_huyk": "Góc nhìn HuyK", "ket": "Kết"}
TEN_KIEU_CANH = {"mo_bai_so_lon": "số lớn", "bang_gia": "bảng giá", "nguoi_dan_va_so": "người dẫn và số",
                 "cau_hoi_va_so": "câu hỏi và số", "goc_nhin_xuong": "người dẫn", "ket_logo": "kết"}
DUYET = {"ok": "OK", "sua": "Sửa", "sửa": "Sửa", "bo": "Bỏ", "bỏ": "Bỏ"}


def _Validator(schema):
    v = getattr(jsonschema, "Draft202012Validator", None)
    if v is not None:
        return v(schema)
    return jsonschema.Draft7Validator({k: x for k, x in schema.items() if k != "$id"})


def doc_json(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def ghi_json(p, x):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def doc_settings(p=None):
    """settings.yaml (dùng chung, có trên git) đè thêm tai-khoan.yaml (riêng từng người, không lên git).
    tai-khoan.yaml lấy theo biến môi trường TINVANG_TAI_KHOAN nếu có, không thì nằm cạnh settings.yaml."""
    import os
    p = Path(p or GOC / "config/settings.yaml")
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


def gio_vn(iso):
    """ISO có múi giờ -> 'YYYY-MM-DD HH:MM' giờ Việt Nam."""
    return dt.datetime.fromisoformat(iso).astimezone(VN).strftime("%Y-%m-%d %H:%M") if iso else ""


def bay_gio():
    return dt.datetime.now(VN).isoformat(timespec="seconds")


def so_viet(x, le=1):
    s = f"{x:.{le}f}".rstrip("0").rstrip(".") if le else str(round(x))
    return s.replace(".", ",")


def doc_links(ds):
    kq = {}
    for x in ds or []:
        k, _, v = x.partition("=")
        if k not in ("thu_muc", "video", "doc", "sheet", "heygen") or not v:
            raise ValueError(f"--link sai: {x!r} (đúng: thu_muc|video|doc|sheet|heygen=<url>)")
        kq[k] = v
    return kq


class Phieu:
    """Các phiếu của một lần chạy (phiếu nào chưa có thì None)."""

    def __init__(self, thu_muc):
        t = Path(thu_muc)
        self.t = t
        self.data = doc_json(t / "data.json")
        self.ban_tin = doc_json(t / "ban-tin.json")
        self.kich_ban = doc_json(t / "kich-ban.json")
        self.nguoi_dan = doc_json(t / "nguoi-dan.json")
        self.video = doc_json(t / "video.json")
        self.moc_loi = doc_json(t / "moc-loi.json")
        self.lan_chay = doc_json(t / "lan-chay.json") or {}
        kt = (self.data or {}).get("kiem_tra") or {}
        self.kiem_tra = kt
        self.ngay = (self.data or self.kich_ban or self.lan_chay or {}).get("ngay")
        self.ma = self.lan_chay.get("ma_lan_chay") or (self.data or {}).get("ma_lan_chay") or t.name

    def giao_du(self):
        return bool(self.video and self.video.get("ket_qua") == "da_dung") and not self.lan_chay.get("dung_o_buoc")

    def dung_o_buoc(self):
        """Bước dừng: lan-chay.json ghi, hoặc phiếu cuối cùng không đạt. Trả (bước, lý do) hoặc (None, None)."""
        lc = self.lan_chay
        if lc.get("dung_o_buoc") is not None:
            return str(lc["dung_o_buoc"]), lc.get("ly_do_dung") or ""
        kt = self.kiem_tra
        if self.data is not None and kt and kt.get("ket_luan") != "dat":
            return "2", "; ".join(kt.get("ly_do_dung") or []) or kt.get("dong_trang_thai", "")
        for b, ph, ok in (("3", self.ban_tin, "da_viet"), ("4", self.kich_ban, "da_viet"),
                          ("5a", self.nguoi_dan, "da_dung"), ("5b", self.video, "da_dung")):
            if ph is not None and ph.get("ket_qua") != ok:
                return b, ph.get("dong_trang_thai", "")
        return None, None

    def buoc1(self):
        d = self.data
        if not d:
            return ""
        gia = d.get("gia") or []
        doc_duoc = sum(1 for g in gia if g.get("trang_thai") == "lay_duoc")
        noi = {"may_chay": "máy chạy", "dam_may": "đám mây"}.get((d.get("thu_thap") or {}).get("noi_chay"), "?")
        tin = d.get("tin_24h") or {}
        so_tin = len(tin.get("danh_sach") or [])
        tin_txt = (f"{so_tin} tin chính sách 24h" if so_tin else
                   "không có tin chính sách 24h" if tin.get("trang_thai") == "khong_co_tin" else "chưa tìm tin 24h")
        return f"Đọc được {doc_duoc}/{len(gia)} giá · {noi} · {tin_txt}"

    def can_duyet(self, them=()):
        ds = []
        kt = self.kiem_tra
        if kt.get("kiem_tra_ky_truoc_khi_dang"):
            ds += ["Kiểm tra kỹ trước khi đăng: " + x for x in (kt.get("canh_bao") or [])] or ["Kiểm tra kỹ trước khi đăng (bước 2 gắn cờ)."]
        for ph in (self.ban_tin, self.kich_ban, self.nguoi_dan, self.video):
            ds += (ph or {}).get("can_duyet") or []
        ds += list(them)
        return list(dict.fromkeys(x.strip() for x in ds if x and x.strip()))


# ---------------------------------------------------------------------------
# nen
# ---------------------------------------------------------------------------

def do_video(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height",
                        "-of", "json", str(p)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next((x for x in j["streams"] if x["codec_type"] == "video"), {})
    return {"dai": float(j["format"]["duration"]), "mb": int(j["format"]["size"]) / 1e6,
            "w": v.get("width"), "h": v.get("height"), "tieng": any(x["codec_type"] == "audio" for x in j["streams"])}


def nen(thu_muc, p_st=None):
    t = Path(thu_muc)
    cfg = doc_settings(p_st)["noi_giao"]["nen_video"]
    goc, ra = t / "video.mp4", t / "video-nen.mp4"
    if not goc.exists():
        print("KET_QUA=khong_dat\n  Không có video.mp4.")
        return 1
    g = do_video(goc)
    crf = int(cfg["crf"])
    for lan in range(2):
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(goc), "-c:v", "libx264", "-preset", cfg["preset"],
               "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", f"{cfg['tieng_kbps']}k",
               "-movflags", "+faststart"]
        if not cfg.get("giu_do_phan_giai", True):
            cmd += ["-vf", "scale=-2:1280"]
        subprocess.run(cmd + [str(ra)], check=True)
        n = do_video(ra)
        if n["mb"] <= cfg["toi_da_mb"] or lan == 1:
            break
        crf += 4      # vượt mức tối đa: nén lại crf +4 một lần
    loi = []
    if abs(n["dai"] - g["dai"]) > 0.1:
        loi.append(f"thời lượng bản nén {n['dai']:.2f} giây lệch bản gốc {g['dai']:.2f} giây")
    if cfg.get("giu_do_phan_giai", True) and (n["w"], n["h"]) != (g["w"], g["h"]):
        loi.append(f"bản nén {n['w']}x{n['h']} khác bản gốc {g['w']}x{g['h']}")
    if not n["tieng"]:
        loi.append("bản nén không có tiếng")
    if n["mb"] > cfg["toi_da_mb"]:
        loi.append(f"bản nén {so_viet(n['mb'])} MB vượt mức tối đa {cfg['toi_da_mb']} MB")
    ket = {"mb": round(n["mb"], 2), "do_phan_giai": f"{n['w']}x{n['h']}", "thoi_luong_giay": round(n["dai"], 2),
           "crf": crf, "goc_mb": round(g["mb"], 1), "dat": not loi, "loi": loi}
    ghi_json(t / "video-nen.json", ket)
    print("KET_QUA=" + ("dat" if not loi else "khong_dat"))
    print(f"  video-nen.mp4: {so_viet(n['mb'])} MB (gốc {so_viet(g['mb'])} MB), {n['w']}x{n['h']}, {so_viet(n['dai'], 2)} giây, crf {crf}")
    for x in loi:
        print("  LỖI - " + x)
    return 0 if not loi else 1


# ---------------------------------------------------------------------------
# dong-gia
# ---------------------------------------------------------------------------

def so_o(x):
    """Số cho ô Sheet: số nguyên giữ int, số lẻ giữ nguyên (không làm tròn)."""
    if x is None:
        return ""
    return int(x) if float(x).is_integer() else x


def ghi_chu_gia(g, kt):
    phan = []
    if g["ma"] == "the_gioi":
        phan.append("Mua vào = Bid, bán ra = Ask")
    if g["ma"] == "ty_gia_usd":
        phan.append("Chỉ lấy bán ra")
    if g.get("ket_qua") != "dat":
        phan.append(f"Bỏ: {g.get('ly_do') or g.get('ket_qua')}")
    if g.get("la_nguon_thay_the"):
        phan.append(f"Nguồn thay thế: giá của {g.get('nguon')}")
    dc = g.get("doi_chieu")
    if dc:
        chieu = "điểm giữa Bid/Ask" if dc.get("so_chieu") == "diem_giua_bid_ask" else \
            {"ban_ra": "bán ra", "mua_vao": "mua vào"}.get(dc.get("so_chieu"), dc.get("so_chieu"))
        kq = {"khop": "khớp", "lech": "LỆCH"}.get(dc.get("ket_qua"), dc.get("ket_qua"))
        if dc.get("lech_phan_tram") is not None and g["ma"] == "the_gioi":
            phan.append(f"Đối chiếu {kq} ({chieu}, lệch {so_viet(dc['lech_phan_tram'], 3)}%)")
        elif dc.get("lech") is not None:
            phan.append(f"Đối chiếu {chieu} {kq} (lệch {so_viet(dc['lech'], 0) if float(dc['lech']).is_integer() else so_viet(dc['lech'], 3)})")
        elif dc.get("ly_do"):
            phan.append(f"Đối chiếu: {dc['ly_do']}")
    elif g["ma"] not in ("ty_gia_usd",) and g.get("ket_qua") == "dat":
        phan.append("Không có nguồn đối chiếu")
    if g.get("canh_bao_bien_dong"):
        phan.append("Cờ biến động > ngưỡng so hôm trước: kiểm tra kỹ")
    if g.get("ngay_suy_ra"):
        phan.append(f"{g.get('nguon')} không ghi ngày, ngày lấy theo lúc đọc")
    ten = g.get("ten_hien_thi", "")
    phan += [x[len(ten) + 2:] if x.startswith(ten + ": ") else x for x in (kt.get("ghi_chu") or []) if x.startswith(ten + ":")]
    return ". ".join(phan)


def dong_gia(thu_muc):
    ph = Phieu(thu_muc)
    kt = ph.kiem_tra
    if not kt or kt.get("ket_luan") != "dat":
        print("KET_QUA=khong_ghi\n  Bước 2 chưa đạt: không ghi tab Giá.")
        return 1
    hang = []
    for g in kt["gia"]:
        dc = g.get("doi_chieu") or {}
        hang.append([ph.data["ngay"], ph.data["ma_lan_chay"], g["ma"], g["ten_hien_thi"],
                     so_o(g.get("mua_vao")), so_o(g.get("ban_ra")), DON_VI.get(g.get("don_vi"), g.get("don_vi") or ""),
                     g.get("gio_cap_nhat") or "", g.get("nguon") or "", "Có" if g.get("la_nguon_thay_the") else "Không",
                     g.get("url") or "", so_o(dc.get("mua_vao")), so_o(dc.get("ban_ra")), dc.get("nguon") or "",
                     ghi_chu_gia(g, kt)])
    ghi_json(Path(thu_muc) / "dong-gia.json", {"ngay": ph.data["ngay"], "tieu_de": TIEU_DE_GIA, "hang": hang})
    print(f"KET_QUA=dat\n  dong-gia.json: {len(hang)} dòng ngày {ph.data['ngay']}")
    return 0


# ---------------------------------------------------------------------------
# dong-lan-chay
# ---------------------------------------------------------------------------

def dung_gio(giao_luc, st, chay_thu):
    if chay_thu:
        return "Bản thử, không xét"
    muc = st["lich_chay"]["gio_giao_muc_tieu"]
    g = dt.datetime.fromisoformat(giao_luc).astimezone(VN)
    h, m = (int(x) for x in muc.split(":"))
    return "Đúng giờ" if (g.hour, g.minute) <= (h, m) else "Giao trễ"


def danh_so(ds):
    return f"{len(ds)} điểm: " + " ".join(f"({i}) {x}" for i, x in enumerate(ds, 1)) if ds else "Không có"


def lam_dong_lan_chay(ph, links, giao_luc, st, them_cd=(), ket_qua_giao=None):
    lc = ph.lan_chay
    chay_thu = lc.get("kieu_goi") == "chay_thu" or str(ph.ma).endswith("-thu")
    buoc, ly_do = ph.dung_o_buoc()
    d = [""] * 24
    d[0], d[1] = ph.ngay or "", ph.ma
    d[2] = {"dau_tien": "Đầu tiên", "lam_lai": "Làm lại"}.get(lc.get("loai_ban"), "Đầu tiên")
    llt = lc.get("lam_lai_tu")
    d[3] = f"{llt['ma_lan_chay']}: {llt['ly_do']}" if llt else ""
    d[4] = gio_vn(lc.get("bat_dau") or ((ph.data or {}).get("thu_thap") or {}).get("bat_dau"))
    d[5] = gio_vn(giao_luc)
    d[6] = dung_gio(giao_luc, st, chay_thu) if not buoc else ""
    d[7] = NOI_CHAY.get(((ph.data or {}).get("thu_thap") or {}).get("noi_chay"), "Máy chạy")
    d[9] = ph.buoc1()
    d[10] = ph.kiem_tra.get("dong_trang_thai", "")
    for b, ph_b in (("3", ph.ban_tin), ("4", ph.kich_ban), ("5a", ph.nguoi_dan), ("5b", ph.video)):
        d[COT_BUOC[b]] = (ph_b or {}).get("dong_trang_thai", "")
    if buoc:
        d[8] = f"Dừng ở bước {buoc}"
        if buoc in COT_BUOC:
            thu_tu = list(COT_BUOC)
            d[COT_BUOC[buoc]] = ly_do or d[COT_BUOC[buoc]]
            for b in thu_tu[thu_tu.index(buoc) + 1:]:
                d[COT_BUOC[b]] = ""
        elif buoc == "0":
            d[9] = f"Dừng trước bước 1: {ly_do}"
            for b in COT_BUOC.values():
                if b != 9:
                    d[b] = ""
        d[15] = danh_so(ph.can_duyet(them_cd)) if ph.can_duyet(them_cd) else ""
        d[16] = links.get("thu_muc", "")
    else:
        d[8] = "Giao lỗi" if ket_qua_giao == "giao_loi" else "Đã giao"
        d[15] = danh_so(ph.can_duyet(them_cd))
        d[16] = links.get("thu_muc", "")
        d[17] = links.get("doc", "")
        d[18] = links.get("heygen") or ((ph.nguoi_dan or {}).get("heygen") or {}).get("link") or ""
        d[19] = (ph.ban_tin or {}).get("title") or ""
    if chay_thu:
        d[23] = "Không (bản thử)"
    return d


def dong_lan_chay(thu_muc, links, giao_luc=None, them_cd=(), ket_qua_giao=None, p_st=None):
    ph = Phieu(thu_muc)
    st = doc_settings(p_st)
    giao_luc = giao_luc or bay_gio()
    d = lam_dong_lan_chay(ph, links, giao_luc, st, them_cd, ket_qua_giao)
    ghi_json(Path(thu_muc) / "dong-lan-chay.json", {"tieu_de": TIEU_DE_LAN_CHAY, "hang": d, "giao_luc": giao_luc})
    print(f"KET_QUA=dat\n  dong-lan-chay.json: {d[1]} · {d[8]} · {d[6] or '-'}")
    return 0


# ---------------------------------------------------------------------------
# doc + tin nhắn
# ---------------------------------------------------------------------------

def ddmm(ngay, nam=False):
    y, m, d = ngay.split("-")
    return f"{d}/{m}/{y}" if nam else f"{d}/{m}"


def lam_doc(ph, links, giao_luc, st, them_cd=()):
    lc, bt, kb, nd, v, ml = ph.lan_chay, ph.ban_tin, ph.kich_ban, ph.nguoi_dan or {}, ph.video or {}, ph.moc_loi or {}
    chay_thu = lc.get("kieu_goi") == "chay_thu" or str(ph.ma).endswith("-thu")
    llt = lc.get("lam_lai_tu")
    loai = f"Bản làm lại từ {llt['ma_lan_chay']}: {llt['ly_do']}" if llt else \
        ("Bản làm lại" if lc.get("loai_ban") == "lam_lai" else "Bản đầu tiên")
    L = [f"# Tin Vàng · Bản tin sáng {ddmm(ph.ngay, True)}", "",
         f"*Mã lần chạy {ph.ma} · {loai} · Đã giao {gio_vn(giao_luc)} · {dung_gio(giao_luc, st, chay_thu)}*", ""]
    cd = ph.can_duyet(them_cd)
    L += ["## 1. Cần xem kỹ trước khi đăng", ""]
    L += [f"{i}. {x}" for i, x in enumerate(cd, 1)] if cd else ["Không có điểm nào cần xem kỹ."]
    L += ["", "## 2. Caption để đăng", ""]
    cap = (kb.get("caption") or "").split("\n")
    L += [f"**{cap[0]}**", ""] + [x for x in cap[1:]] + [""]
    giu = st["noi_giao"]["video_giu_ngay"]
    heygen = links.get("heygen") or (nd.get("heygen") or {}).get("link") or ""
    L += ["## 3. Link", "",
          f"- Video (bản nén, giữ trên Drive {giu} ngày): {links.get('video', '')}",
          f"- Bản gốc để đăng (trên máy chạy): {ph.t.resolve() / 'video.mp4'}",
          f"- Thư mục Drive của lần chạy (video + các phiếu JSON): {links.get('thu_muc', '')}",
          f"- Clip người dẫn trên HeyGen (chưa có chữ, bảng giá): {heygen}",
          f"- Nhật ký (tab Lần chạy, tab Giá): {links.get('sheet', '')}", ""]
    L += ["## 4. Bản tin", "", f"**{bt['title']}**", ""]
    nhip = {x["ma"]: x["loi"] for x in bt["cac_nhip"]}
    for ma in TEN_NHIP:
        if ma in nhip:
            L += [f"{TEN_NHIP_NGAN[ma] if ma != 'the_gioi_chenh_lech' else 'Thế giới và chênh lệch'}: {nhip[ma]}", ""]
    du = [x["title"] for x in bt.get("phuong_an_du_phong") or []]
    if du:
        L += ["Phương án title dự phòng (dùng khi chọn Sửa vì title):", ""] + [f"- {x}" for x in du] + [""]
    L += ["## 5. Bảng giá", ""]
    for g in bt["bang_gia"]:
        s = f"- {g['ten_hien_thi']} · {g['nguon']} {g['gio_cap_nhat'][-5:]} · mua vào {g['mua_vao'] or '—'} · bán ra {g['ban_ra'] or '—'}"
        if g.get("thay_doi_mua_vao") or g.get("thay_doi_ban_ra"):
            s += f" · {g.get('thay_doi_mua_vao') or '—'} / {g.get('thay_doi_ban_ra') or '—'}"
        L.append(s)
    ght = ph.kiem_tra.get("gia_hom_truoc") or {}
    if not ght.get("co_du_lieu", True):
        L.append(f"- Chưa so với hôm trước: {ght.get('ghi_chu', '')}")
    L += ["", "## 6. Kịch bản chia cảnh (mốc giây theo clip thật)", ""]
    moc = {c["so_thu_tu"]: c for c in ml.get("canh") or []} or \
        {c["so_thu_tu"]: {"bat_dau": c["bat_dau_giay"], "ket_thuc": c["ket_thuc_giay"]} for c in nd.get("canh") or []}
    so_canh = len(kb["canh"])
    for c in kb["canh"]:
        m = moc.get(c["so_thu_tu"])
        gio = f" · {so_viet(m['bat_dau'])}–{so_viet(m['ket_thuc'])} giây" if m else ""
        if c["so_thu_tu"] == so_canh and ml.get("keo_dai_cuoi_giay"):
            gio += f" (kéo dài {so_viet(ml['keo_dai_cuoi_giay'])} giây bằng khung cuối)"
        L += [f"### Cảnh {c['so_thu_tu']} · {TEN_NHIP_NGAN.get(c['ma_nhip'], c['ma_nhip'])} · "
              f"{TEN_KIEU_CANH.get(c['kieu_canh'], c['kieu_canh'])}{gio}", ""]
        mh = []
        for x in c["chu_man_hinh"]:
            mh.append("dòng nguồn" if x["lay_tu"] == ["dong_nguon"] else x["noi_dung"])
        if c.get("hien_bang_gia"):
            mh.append(f"bảng giá {len(kb['bang_gia'])} hãng")
        L += [f"Màn hình: {' | '.join(mh)}", "", f"Giọng máy đọc: {c['loi_doc']}", ""]
    so = v.get("so_tren_man_hinh") or []
    L += ["## 7. Trạng thái từng bước", "",
          f"- Bước 1 · Thu thập: {ph.buoc1()}",
          f"- Bước 2 · Kiểm tra: {ph.kiem_tra.get('dong_trang_thai', '')}",
          f"- Bước 3 · Bản tin: {bt.get('dong_trang_thai', '')}",
          f"- Bước 4 · Kịch bản: {kb.get('dong_trang_thai', '')}",
          f"- Bước 5a · Người dẫn: {nd.get('dong_trang_thai', '')}",
          f"- Bước 5b · Hậu kỳ: {v.get('dong_trang_thai', '')} · kiểm số trên màn hình "
          f"{sum(1 for s in so if s.get('dat'))}/{len(so)} đạt", ""]
    return "\n".join(L)


def nhac(lc):
    out = []
    for x in lc.get("nhac_chua_duyet") or []:
        out += [f"⏳ Bản {ddmm(x['ngay'])} (mã {x['ma_lan_chay']}, \"{x.get('title') or ''}\") chưa có lựa chọn duyệt. "
                f"Trả lời ở đây \"{x['ma_lan_chay']}: OK / Sửa: … / Bỏ: …\" hoặc chọn thẳng trên Sheet.", ""]
    return out


def lam_tin_nhan(ph, links, giao_luc, st, them_cd=()):
    lc = ph.lan_chay
    buoc, ly_do = ph.dung_o_buoc()
    L = nhac(lc)
    if buoc:
        L += [f"**Bản tin vàng sáng {ddmm(ph.ngay)} chưa làm được** · mã {ph.ma}", "",
              f"Dừng ở bước {buoc} · {TEN_BUOC.get(buoc, buoc)}: {ly_do}", ""]
        if buoc == "2":
            L += [f"- {x}" for x in ph.kiem_tra.get("ly_do_dung") or []] + [""]
        L += [f"Các phiếu đã có ở [thư mục Drive]({links.get('thu_muc', '')}). Tab Lần chạy đã ghi lỗi.",
              f"**Đề xuất:** quét lại {'sau 10–15 phút (trang có thể chưa cập nhật)' if buoc in ('1', '2') else 'sau khi xem lý do ở trên'}. "
              "Mày đồng ý thì tao chạy lại."]
        return "\n".join(L)
    chay_thu = lc.get("kieu_goi") == "chay_thu" or str(ph.ma).endswith("-thu")
    tre = dung_gio(giao_luc, st, chay_thu) == "Giao trễ"
    llt = lc.get("lam_lai_tu")
    L += [f"**Bản tin vàng sáng {ddmm(ph.ngay)} đã xong** · mã {ph.ma} · giao lúc "
          f"{dt.datetime.fromisoformat(giao_luc).astimezone(VN):%H:%M}" + (" · GIAO TRỄ" if tre else "")
          + (f" · bản làm lại từ {llt['ma_lan_chay']}" if llt else ""), "",
          "[file video nén]", "",
          f"**Bản gốc để đăng** (nét nhất): `{ph.t.resolve() / 'video.mp4'}`",
          "File trong chat là bản nén để xem duyệt nhanh.", "",
          "**Caption để đăng** (chép nguyên):"]
    L += [f"> {x}" for x in (ph.kich_ban.get("caption") or "").split("\n")] + [""]
    cd = ph.can_duyet(them_cd)
    if cd:
        L += [f"**⚠️ Xem kỹ trước khi đăng ({len(cd)} điểm)**"] + [f"{i}. {x}" for i, x in enumerate(cd, 1)]
    else:
        L += ["Không có điểm nào cần xem kỹ."]
    heygen = links.get("heygen") or ((ph.nguoi_dan or {}).get("heygen") or {}).get("link") or ""
    L += ["", f"**Link:** [Google Doc]({links.get('doc', '')}) · [Video trên Drive]({links.get('video', '')}) · "
              f"[Thư mục Drive]({links.get('thu_muc', '')}) · [Nhật ký]({links.get('sheet', '')}) · "
              f"[Clip người dẫn trên HeyGen]({heygen})"]
    return "\n".join(L)


def doc_lenh(thu_muc, links, giao_luc=None, them_cd=(), p_st=None):
    ph = Phieu(thu_muc)
    st = doc_settings(p_st)
    giao_luc = giao_luc or bay_gio()
    t = Path(thu_muc)
    if ph.giao_du():
        (t / "doc.md").write_text(lam_doc(ph, links, giao_luc, st, them_cd), encoding="utf-8")
    (t / "tin-nhan.md").write_text(lam_tin_nhan(ph, links, giao_luc, st, them_cd), encoding="utf-8")
    ten = f"Tin Vàng {ph.ngay} · {ph.ma}"
    print("KET_QUA=dat")
    print(f"  {'doc.md (tên Doc: ' + ten + '), ' if ph.giao_du() else ''}tin-nhan.md")
    print(f"TEN_DOC={ten}")
    return 0


# ---------------------------------------------------------------------------
# phieu
# ---------------------------------------------------------------------------

def ghi_phieu(t, ph):
    loi = [f"{'/'.join(str(x) for x in e.path) or '(gốc)'}: {e.message}"
           for e in _Validator(doc_json(SCHEMA)).iter_errors(ph)]
    if loi:
        raise RuntimeError("giao-hang.json sai mẫu: " + "; ".join(loi[:5]))
    ghi_json(Path(t) / "giao-hang.json", ph)


def phieu(thu_muc, ket_qua, links, dong_sheet=None, da_don=(), giao_luc=None, them_cd=(), p_st=None):
    t = Path(thu_muc)
    ph = Phieu(t)
    st = doc_settings(p_st)
    giao_luc = giao_luc or (doc_json(t / "dong-lan-chay.json") or {}).get("giao_luc") or bay_gio()
    vn = doc_json(t / "video-nen.json")
    chay_thu = ph.lan_chay.get("kieu_goi") == "chay_thu" or str(ph.ma).endswith("-thu")
    links = dict(links)
    links.setdefault("heygen", ((ph.nguoi_dan or {}).get("heygen") or {}).get("link"))
    out = {
        "phien_ban_mau": "1.0", "ngay": ph.ngay, "ma_lan_chay": ph.ma, "giao_luc": giao_luc,
        "ket_qua": ket_qua,
        "dung_gio": None if ket_qua == "da_bao_loi" else
        ("dung_gio" if dung_gio(giao_luc, st, False) == "Đúng giờ" else "giao_tre"),
        "chay_thu": chay_thu,
        "link": {k: links.get(k) for k in ("thu_muc", "video", "doc", "sheet", "heygen")},
        "video_nen": {k: vn[k] for k in ("mb", "do_phan_giai", "thoi_luong_giay")} if vn and vn.get("dat") else None,
        "dong_sheet_lan_chay": dong_sheet,
        "da_don": list(da_don),
        "can_duyet": ph.can_duyet(them_cd),
        "duyet": None,
    }
    cu = doc_json(t / "giao-hang.json")
    if cu and cu.get("duyet"):
        out["duyet"] = cu["duyet"]
    ghi_phieu(t, out)
    print(f"KET_QUA=dat\n  giao-hang.json: {ket_qua} · {out['dung_gio'] or '-'} · dòng Sheet {dong_sheet}")
    return 0


def duyet(thu_muc, lua_chon, ly_do=None, luc=None):
    t = Path(thu_muc)
    ph = doc_json(t / "giao-hang.json")
    if not ph:
        print("KET_QUA=khong_dat\n  Chưa có giao-hang.json.")
        return 1
    lc = DUYET.get(lua_chon.strip().lower())
    if not lc:
        print(f"KET_QUA=khong_dat\n  Lựa chọn '{lua_chon}' không phải OK / Sửa / Bỏ.")
        return 1
    if lc in ("Sửa", "Bỏ") and not (ly_do or "").strip():
        print(f"KET_QUA=can_ly_do\n  {lc} bắt buộc một dòng lý do: hỏi lại người duyệt đúng một câu.")
        return 1
    luc = luc or bay_gio()
    ph["duyet"] = {"lua_chon": lc, "ly_do": (ly_do or "").strip() or None, "luc": luc}
    ghi_phieu(t, ph)
    lan = doc_json(t / "lan-chay.json") or {}
    if ph.get("chay_thu"):
        x = "Không (bản thử)"
    else:
        x = "Có" if lan.get("loai_ban", "dau_tien") == "dau_tien" and ph["ket_qua"] == "da_giao" else "Không"
    o = [lc, ph["duyet"]["ly_do"] or "", gio_vn(luc), x]
    print("KET_QUA=dat")
    print(f"  dòng Sheet {ph.get('dong_sheet_lan_chay')}: U–X = {o}")
    print("O_DUYET=" + json.dumps(o, ensure_ascii=False))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Bước 6 – giao hàng")
    ap.add_argument("lenh", choices=["nen", "dong-gia", "dong-lan-chay", "doc", "phieu"])
    ap.add_argument("--thu-muc", required=True)
    ap.add_argument("--settings")
    ap.add_argument("--link", action="append")
    ap.add_argument("--giao-luc")
    ap.add_argument("--them-can-duyet", action="append", default=[])
    ap.add_argument("--ket-qua", choices=["da_giao", "da_bao_loi", "giao_loi"])
    ap.add_argument("--dong-sheet", type=int)
    ap.add_argument("--da-don", action="append", default=[])
    ap.add_argument("--duyet")
    ap.add_argument("--ly-do")
    a = ap.parse_args()
    try:
        links = doc_links(a.link)
        if a.lenh == "nen":
            sys.exit(nen(a.thu_muc, a.settings))
        if a.lenh == "dong-gia":
            sys.exit(dong_gia(a.thu_muc))
        if a.lenh == "dong-lan-chay":
            sys.exit(dong_lan_chay(a.thu_muc, links, a.giao_luc, a.them_can_duyet, a.ket_qua, a.settings))
        if a.lenh == "doc":
            sys.exit(doc_lenh(a.thu_muc, links, a.giao_luc, a.them_can_duyet, a.settings))
        if a.duyet:
            sys.exit(duyet(a.thu_muc, a.duyet, a.ly_do))
        if not a.ket_qua:
            ap.error("phieu cần --ket-qua (hoặc --duyet)")
        sys.exit(phieu(a.thu_muc, a.ket_qua, links, a.dong_sheet, a.da_don, a.giao_luc, a.them_can_duyet, a.settings))
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"LỖI SCRIPT: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
