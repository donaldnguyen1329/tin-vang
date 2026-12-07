#!/usr/bin/env python3
"""
Skill tổng – phần code. Claude gọi Sheet / các bước con; code này chỉ quyết định và ghi nhật ký.

  kiem-may     : đồ nghề trên máy (Python, thư viện, Node, Playwright + Chromium, FFmpeg, font, skill edit)
                 và tai-khoan.yaml không còn "CHƯA CÓ" ở ID Sheet, Drive, HeyGen.
  xet-sheet    : mục 0 + 2 SKILL.md: có chạy không, nhắn người duyệt gì, loai_ban, bản chưa duyệt.
                 --hang là file JSON chép tab Lần chạy (danh sách dòng, có hoặc không có dòng tiêu đề).
  ma-lan-chay  : cấp mã lần chạy (xét cả tab Lần chạy và thư mục lan-chay/<ngay>/).
  nhat-ky      : mo | bat-dau-buoc | xong-buoc | dung | ket-thuc | kiem  – ghi lan-chay.json.
  chep-phieu   : làm lại – chép phiếu các bước trước bước chạy lại từ lần chạy cũ (references/lam-lai.md).

Cách chạy (từ thư mục gốc repo):
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py kiem-may
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py xet-sheet --kieu lich --hang <file>
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py nhat-ky mo --kieu lich --hang <file> \
        [--lam-lai-tu <mã cũ> --ly-do "<lý do>" --tu-buoc 5b]
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py nhat-ky bat-dau-buoc --thu-muc <thu_muc> --buoc 1
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py nhat-ky xong-buoc --thu-muc <thu_muc> --buoc 2 --ma-thoat 10
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py nhat-ky dung --thu-muc <thu_muc> --buoc 3 [--ly-do "..."]
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py nhat-ky ket-thuc --thu-muc <thu_muc> [--ket-qua khong_chay]
  .venv/bin/python .claude/skills/tin-vang-hang-ngay/tong.py chep-phieu --tu <thu_muc cũ> --den <thu_muc mới> --tu-buoc 5b|tiep

Mã thoát: 0 = đạt / chạy, 1 = không đạt / không chạy, 2 = lỗi của chính script.
Kết quả in dạng KHOA=giá_trị để Claude đọc.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import jsonschema
    import yaml
except ImportError as e:  # pragma: no cover
    print(f"THIẾU THƯ VIỆN: {e}. Cài: .venv/bin/python -m pip install pyyaml jsonschema", file=sys.stderr)
    sys.exit(2)

THU_MUC = Path(__file__).resolve().parent
GOC = THU_MUC.parents[2]
SCHEMA = GOC / "schemas/lan-chay.schema.json"
VN = dt.timezone(dt.timedelta(hours=7))
THU_TU = ["1", "2", "3", "4", "5a", "5b", "6"]
TEN_BUOC = {"0": "Chuẩn bị", "1": "Thu thập", "2": "Kiểm tra", "3": "Bản tin", "4": "Kịch bản",
            "5a": "Người dẫn", "5b": "Hậu kỳ", "6": "Giao hàng"}
# phiếu của từng bước, và ket_qua nghĩa là "đi tiếp"
PHIEU = {"1": "data.json", "2": "data.json", "3": "ban-tin.json", "4": "kich-ban.json",
         "5a": "nguoi-dan.json", "5b": "video.json", "6": "giao-hang.json"}
DAT = {"1": {"da_thu_thap"}, "2": {"dat"}, "3": {"da_viet"}, "4": {"da_viet"},
       "5a": {"da_dung"}, "5b": {"da_dung"}, "6": {"da_giao", "da_bao_loi"}}
MA_THOAT_2 = {0: "dat", 10: "cho_thu_lai", 20: "dung"}
# lam-lai.md mục 2: chạy từ bước N thì chép các phiếu này từ lần cũ
CHEP = {"1": [], "2": ["data.json"], "3": ["data.json", "gia-hom-truoc.json"]}
CHEP["4"] = CHEP["3"] + ["ban-tin.json"]
CHEP["5a"] = CHEP["4"] + ["kich-ban.json"]
CHEP["5b"] = CHEP["5a"] + ["nguoi-dan.json", "nguoi-dan.mp4", "nguoi-dan.srt"]
KHONG_BAT_BUOC = {"gia-hom-truoc.json", "nguoi-dan.srt", "nguoi-dan.mp4"}
COT = {"ngay": 0, "ma": 1, "loai": 2, "giao_luc": 5, "ket_qua": 8, "title": 19, "duyet": 20}


def _Validator(schema):
    v = getattr(jsonschema, "Draft202012Validator", None)
    if v is not None:
        return v(schema)
    return jsonschema.Draft7Validator({k: x for k, x in schema.items() if k != "$id"})


def bay_gio(s=None):
    if s:
        x = dt.datetime.fromisoformat(s)
        return x if x.tzinfo else x.replace(tzinfo=VN)
    return dt.datetime.now(VN).replace(microsecond=0)


def doc_json(p):
    p = Path(p)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


def ghi_json(p, x):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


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


def thu_muc_ngay(st, ngay, goc=None):
    return Path(goc or GOC) / st["lich_chay"]["thu_muc_lan_chay"] / ngay


def kiem_schema(x):
    loi = sorted(_Validator(json.loads(SCHEMA.read_text(encoding="utf-8"))).iter_errors(x), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path)) or '(gốc)'}: {e.message}" for e in loi]


def ghi_lan_chay(t, lc):
    loi = kiem_schema(lc)
    if loi:
        raise SystemExit(f"LỖI SCRIPT: lan-chay.json sai mẫu: {loi[:3]}")
    ghi_json(Path(t) / "lan-chay.json", lc)


# ---------------------------------------------------------------------------
# kiem-may
# ---------------------------------------------------------------------------
def kiem_may(st_path=None):
    thieu, co = [], []

    def ok(ten, dieu_kien, goi_y):
        (co if dieu_kien else thieu).append(ten if dieu_kien else f"{ten} ({goi_y})")

    ok(f"Python {sys.version.split()[0]} + PyYAML + jsonschema", sys.version_info >= (3, 9), "cần Python 3.9+")
    try:
        st = doc_settings(st_path)
        ok("settings.yaml đọc được", True, "")
        tk = Path(os.environ.get("TINVANG_TAI_KHOAN") or Path(st_path or GOC / "config/settings.yaml").parent / "tai-khoan.yaml")
        ok("tai-khoan.yaml (tài khoản riêng của máy này)", tk.exists(),
           "chép config/tai-khoan.mau.yaml thành config/tai-khoan.yaml rồi điền, xem SETUP.md")
    except Exception as e:  # noqa: BLE001
        st = None
        ok("settings.yaml đọc được", False, str(e)[:120])

    def lenh(*a):
        try:
            return subprocess.run(a, capture_output=True, text=True, timeout=30).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False

    ok("FFmpeg", lenh("ffmpeg", "-version"), "brew install ffmpeg")
    ok("ffprobe", lenh("ffprobe", "-version"), "đi kèm FFmpeg")
    ok("Node", lenh("node", "--version"), "brew install node")
    if st:
        bo = (st.get("video") or {}).get("hau_ki", {}).get("bo_dung")
        bd = GOC / ".claude/skills/5b-hau-ki/bo-dung" / str(bo)
        ok(f"bộ dựng {bo}", (bd / "dung.py").exists(), f"thiếu {bd.relative_to(GOC)}/dung.py")
        fonts = [f for d in ("fonts", "fonts-kit") for f in (bd / d).glob("**/*") if f.suffix.lower() in (".ttf", ".otf", ".woff", ".woff2")]
        ok(f"font bộ dựng {bo}", bool(fonts), f"thiếu font trong {bd.relative_to(GOC)}/fonts")
        if bo == "wallstreet":
            ws = GOC / ".claude/skills/wallstreet-explainer"
            ok("skill edit wallstreet-explainer", (ws / "SKILL.md").exists(), "chép vào .claude/skills/")
            ok("Playwright (node_modules)", (ws / "node_modules/playwright").exists() or (ws / "node_modules/playwright-core").exists(),
               "cd .claude/skills/wallstreet-explainer && npm install")
        cache = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home() / "Library/Caches/ms-playwright")
        ok("Chromium của Playwright", any(cache.glob("chromium*")), "npx playwright install chromium")
        ng = st.get("noi_giao") or {}
        hg = (st.get("video") or {}).get("heygen") or {}
        for ten, gt in [("noi_giao.sheet_id", ng.get("sheet_id")), ("noi_giao.drive_thu_muc_goc_id", ng.get("drive_thu_muc_goc_id")),
                        ("video.heygen.avatar_look_id", hg.get("avatar_look_id")), ("video.heygen.giong_doc_id", hg.get("giong_doc_id"))]:
            ok(ten, bool(gt) and "CHƯA CÓ" not in str(gt), "tai-khoan.yaml chưa điền (còn CHƯA CÓ)")
    for x in co:
        print(f"  có   : {x}")
    for x in thieu:
        print(f"  THIẾU: {x}")
    print("KET_QUA=" + ("dat" if not thieu else "thieu"))
    if thieu:
        print("LY_DO=Thiếu " + "; ".join(thieu))
    print("CLAUDE_KIEM_THEM=trình duyệt đọc giá; Google Sheets, Drive, Docs, HeyGen trả lời (mỗi cái một lệnh đọc nhẹ)")
    return 0 if not thieu else 1


# ---------------------------------------------------------------------------
# Tab Lần chạy
# ---------------------------------------------------------------------------
def doc_hang(p):
    """Đọc file chép tab Lần chạy: danh sách dòng (list) hoặc {"values": [...]}. Bỏ dòng tiêu đề, dòng trống."""
    x = doc_json(p)
    if x is None:
        raise SystemExit(f"LỖI SCRIPT: không đọc được {p}")
    if isinstance(x, dict):
        x = x.get("values") or x.get("hang") or []
    out = []
    for h in x:
        h = [("" if c is None else str(c)).strip() for c in h] + [""] * 24
        if not h[0] or h[0] == "Ngày":
            continue
        out.append(h[:24])
    return out


def la_thu(ma):
    return bool(re.search(r"-thu\d*$", ma or ""))


def la_da_giao(h):
    return h[COT["ket_qua"]].startswith("Đã giao")


def ma_tu_thu_muc(st, ngay, goc=None):
    d = thu_muc_ngay(st, ngay, goc)
    return [p.name for p in d.iterdir() if p.is_dir()] if d.exists() else []


def cap_ma(hang, st, ngay, kieu, goc=None):
    if kieu == "chay_thu":
        co = set(ma_tu_thu_muc(st, ngay, goc)) | {h[COT["ma"]] for h in hang}
        ma, i = f"{ngay}-thu", 2
        while ma in co:
            ma, i = f"{ngay}-thu{i}", i + 1
        return ma
    so = [0]
    for m in [h[COT["ma"]] for h in hang] + ma_tu_thu_muc(st, ngay, goc):
        k = re.fullmatch(re.escape(ngay) + r"-(\d{2,})", m or "")
        if k:
            so.append(int(k.group(1)))
    return f"{ngay}-{max(so) + 1:02d}"


def lan_chay_do(st, ngay, bay, goc=None):
    """Các lan-chay.json hôm nay chưa có ket_thuc: [(mã, bước đang ở, phút đã chạy, đang chạy thật?)]."""
    out = []
    d = thu_muc_ngay(st, ngay, goc)
    for p in sorted(d.glob("*/lan-chay.json")) if d.exists() else []:
        lc = doc_json(p)
        if not lc or lc.get("ket_thuc"):
            continue
        try:
            phut = (bay - dt.datetime.fromisoformat(lc["bat_dau"])).total_seconds() / 60
        except (KeyError, ValueError, TypeError):
            phut = 10 ** 6
        buoc = buoc_dang_o(lc)
        out.append({"ma": lc.get("ma_lan_chay") or p.parent.name, "buoc": buoc, "phut": round(phut),
                    "dang_chay": phut <= st["lich_chay"]["dang_chay_qua_phut"], "thu_muc": str(p.parent)})
    return out


def buoc_dang_o(lc):
    cb = lc.get("cac_buoc") or []
    return cb[-1]["buoc"] if cb else "0"


def nhac_chua_duyet(hang, ngay):
    truoc = sorted({h[COT["ngay"]] for h in hang if h[COT["ngay"]] < ngay and not la_thu(h[COT["ma"]])})
    if not truoc:
        return []
    gan = truoc[-1]
    giao = [h for h in hang if h[COT["ngay"]] == gan and la_da_giao(h) and not la_thu(h[COT["ma"]])]
    if not giao or giao[-1][COT["duyet"]]:
        return []
    h = giao[-1]
    return [{"ma_lan_chay": h[COT["ma"]], "ngay": gan, "title": h[COT["title"]] or None}]


def xet(hang, st, kieu, bay, goc=None):
    """Mục 0 + 2 SKILL.md. Trả dict: quyet_dinh chay|khong_chay, nhan (câu nhắn người duyệt hoặc None), ly_do, ..."""
    ngay = bay.strftime("%Y-%m-%d")
    kq = {"ngay": ngay, "kieu": kieu, "quyet_dinh": "chay", "nhan": None, "ly_do": None, "loai_ban": None,
          "nhac_chua_duyet": [], "lan_chay_do": []}
    if kieu == "lich" and bay.weekday() not in st["lich_chay"]["ngay_chay"]:
        kq.update(quyet_dinh="khong_chay", ly_do="ngay_khong_chay")
        return kq
    do = lan_chay_do(st, ngay, bay, goc)
    kq["lan_chay_do"] = do
    dang = [x for x in do if x["dang_chay"]]
    ngat = [x for x in do if not x["dang_chay"]]
    if dang:
        x = dang[0]
        kq.update(quyet_dinh="khong_chay", ly_do="dang_chay",
                  nhan=None if kieu == "lich" else f"Lần chạy {x['ma']} đang ở bước {x['buoc']} · {TEN_BUOC.get(x['buoc'], '')} (bắt đầu {x['phut']} phút trước).")
        return kq
    if ngat and kieu != "lam_lai":
        x = ngat[0]
        kq.update(quyet_dinh="khong_chay", ly_do="bi_ngat",
                  nhan=f"Lần chạy {x['ma']} bị ngắt ở bước {x['buoc']} · {TEN_BUOC.get(x['buoc'], '')} (máy ngủ, gập máy hoặc app đóng). "
                       f"Trả lời \"chạy tiếp\" để chạy tiếp từ bước đó.")
        return kq
    hom_nay = [h for h in hang if h[COT["ngay"]] == ngay and not la_thu(h[COT["ma"]])]
    giao = [h for h in hom_nay if la_da_giao(h)]
    kq["loai_ban"] = "lam_lai" if giao else "dau_tien"
    kq["nhac_chua_duyet"] = nhac_chua_duyet(hang, ngay)
    if kieu in ("lam_lai", "chay_thu"):
        return kq
    if giao:
        h = giao[-1]
        gio = h[COT["giao_luc"]][-5:] if h[COT["giao_luc"]] else "?"
        kq.update(quyet_dinh="khong_chay", ly_do="da_co_ban", nhan=f"Hôm nay đã có bản {h[COT['ma']]}, giao lúc {gio}.")
    elif hom_nay:
        h = hom_nay[-1]
        kq.update(quyet_dinh="khong_chay", ly_do="da_co_lan_dung",
                  nhan=f"Hôm nay lần chạy {h[COT['ma']]} đã dừng ({h[COT['ket_qua']]}). Trả lời \"quét lại\" nếu muốn chạy lại.")
    return kq


def in_xet(kq):
    print(f"KET_QUA={kq['quyet_dinh']}")
    for k in ("ly_do", "loai_ban", "nhan"):
        if kq.get(k):
            print(f"{k.upper()}={kq[k]}")
    print("JSON=" + json.dumps(kq, ensure_ascii=False))
    return 0 if kq["quyet_dinh"] == "chay" else 1


# ---------------------------------------------------------------------------
# nhat-ky
# ---------------------------------------------------------------------------
def mo(hang, st, kieu, bay, lam_lai_tu=None, may=None, goc=None):
    kq = xet(hang, st, kieu, bay, goc)
    if kq["quyet_dinh"] != "chay":
        return None, kq
    ngay = kq["ngay"]
    ma = cap_ma(hang, st, ngay, kieu, goc)
    t = thu_muc_ngay(st, ngay, goc) / ma
    t.mkdir(parents=True, exist_ok=False)
    lc = {"phien_ban_mau": "1.0", "ngay": ngay, "ma_lan_chay": ma, "kieu_goi": kieu, "may": may or __import__("platform").node() or "máy chạy",
          "bat_dau": bay.isoformat(timespec="seconds"), "loai_ban": kq["loai_ban"], "lam_lai_tu": lam_lai_tu,
          "cac_buoc": [], "lan_quet": 0, "dung_o_buoc": None, "ly_do_dung": None,
          "nhac_chua_duyet": kq["nhac_chua_duyet"], "ket_thuc": None, "ket_qua": None}
    ghi_lan_chay(t, lc)
    return t, kq


def doc_lc(t):
    lc = doc_json(Path(t) / "lan-chay.json")
    if not lc:
        raise SystemExit(f"LỖI SCRIPT: không có lan-chay.json trong {t}")
    return lc


def bat_dau_buoc(t, buoc, bay):
    lc = doc_lc(t)
    lan = sum(1 for b in lc["cac_buoc"] if b["buoc"] == buoc) + 1
    lc["cac_buoc"].append({"buoc": buoc, "bat_dau": bay.isoformat(timespec="seconds"), "ket_thuc": None,
                           "ket_qua": None, "dong_trang_thai": None, "lan": lan})
    if buoc == "1":
        lc["lan_quet"] = lan
    ghi_lan_chay(t, lc)
    print(f"KET_QUA=dat\nBUOC={buoc}\nLAN={lan}" + (f"\nLAN_QUET={lan}" if buoc == "1" else ""))
    return 0


def doc_ket_qua_buoc(t, buoc, ma_thoat=None):
    """(ket_qua, dong_trang_thai, ly_do) đọc từ phiếu của bước."""
    p = doc_json(Path(t) / PHIEU[buoc])
    if ma_thoat == 2:
        return "loi_script", None, "script lỗi (mã thoát 2)"
    if p is None:
        return "khong_co_phieu", None, f"không có phiếu {PHIEU[buoc]}"
    if buoc == "1":
        n = len(p.get("gia") or [])
        return "da_thu_thap", f"Đọc {n} giá · lần quét {p.get('lan_quet')}", None
    if buoc == "2":
        k = p.get("kiem_tra") or {}
        kl = k.get("ket_luan") or (MA_THOAT_2.get(ma_thoat) if ma_thoat is not None else None) or "khong_co_ket_luan"
        ly = "; ".join(map(str, k.get("ly_do_dung") or [])) or k.get("dong_trang_thai")
        return kl, k.get("dong_trang_thai"), ly
    kq = p.get("ket_qua") or "khong_co_ket_qua"
    return kq, p.get("dong_trang_thai"), p.get("dong_trang_thai") or (p.get("loi") and str(p["loi"])) or kq


def xong_buoc(t, buoc, bay, ma_thoat=None):
    lc = doc_lc(t)
    cb = [b for b in lc["cac_buoc"] if b["buoc"] == buoc and b["ket_thuc"] is None]
    if not cb:
        raise SystemExit(f"LỖI SCRIPT: bước {buoc} chưa có bat-dau-buoc")
    kq, dtt, ly = doc_ket_qua_buoc(t, buoc, ma_thoat)
    cb[-1].update(ket_thuc=bay.isoformat(timespec="seconds"), ket_qua=kq, dong_trang_thai=dtt)
    if buoc == "2" and kq == "cho_thu_lai":
        di = "thu_lai"
        cu = Path(t) / "data.json"
        if cu.exists():
            cu.rename(Path(t) / f"data-lan{lc['lan_quet']}.json")
    elif kq in DAT[buoc]:
        di = "tiep"
    else:
        di = "dung"
    ghi_lan_chay(t, lc)
    print(f"KET_QUA={kq}\nDI_TIEP={di}")
    if dtt:
        print(f"DONG_TRANG_THAI={dtt}")
    if di == "dung":
        print(f"LY_DO={ly}")
    if di == "thu_lai":
        st = doc_settings()
        print(f"CHO_PHUT={st['thu_lai_gia_chua_cap_nhat']['cach_nhau_phut']}\nLAN_QUET_TIEP={lc['lan_quet'] + 1}")
    return 0 if di != "dung" else 1


def dung(t, buoc, bay, ly_do=None):
    lc = doc_lc(t)
    if not ly_do and buoc in PHIEU:
        _, _, ly_do = doc_ket_qua_buoc(t, buoc)
    lc["dung_o_buoc"], lc["ly_do_dung"] = buoc, ly_do or "không rõ lý do"
    ghi_lan_chay(t, lc)
    print(f"KET_QUA=da_ghi\nDUNG_O_BUOC={buoc} · {TEN_BUOC.get(buoc, '')}\nLY_DO={lc['ly_do_dung']}")
    return 0


def ket_thuc(t, bay, ket_qua=None):
    lc = doc_lc(t)
    if not ket_qua:
        g = doc_json(Path(t) / "giao-hang.json") or {}
        ket_qua = g.get("ket_qua") or ("da_bao_loi" if lc.get("dung_o_buoc") else None)
        if not ket_qua:
            raise SystemExit("LỖI SCRIPT: chưa có giao-hang.json, cần --ket-qua")
    lc["ket_thuc"], lc["ket_qua"] = bay.isoformat(timespec="seconds"), ket_qua
    ghi_lan_chay(t, lc)
    phut = round((bay - dt.datetime.fromisoformat(lc["bat_dau"])).total_seconds() / 60, 1)
    print(f"KET_QUA={ket_qua}\nTONG_PHUT={str(phut).replace('.', ',')}")
    return 0


# ---------------------------------------------------------------------------
# chep-phieu
# ---------------------------------------------------------------------------
def buoc_chay_tiep(lc):
    """Bước đầu tiên chưa xong (theo THU_TU) của một lần chạy cũ."""
    xong = {b["buoc"] for b in lc.get("cac_buoc") or [] if b.get("ket_qua") in DAT.get(b["buoc"], set())}
    for b in THU_TU:
        if b not in xong:
            return b
    return None


def chep_phieu(tu, den, tu_buoc, bay):
    tu, den = Path(tu), Path(den)
    lc_cu = doc_json(tu / "lan-chay.json") or {}
    if tu_buoc == "tiep":
        tu_buoc = buoc_chay_tiep(lc_cu)
        if tu_buoc is None:
            print("KET_QUA=khong_can\nLY_DO=lần chạy cũ đã xong mọi bước")
            return 1
    if tu_buoc not in CHEP:
        print(f"KET_QUA=khong_dat\nLY_DO=không chạy lại từ bước {tu_buoc} được (chỉ 1, 2, 3, 4, 5a, 5b)")
        return 1
    thieu, da = [], []
    for f in CHEP[tu_buoc]:
        if (tu / f).exists():
            shutil.copy2(tu / f, den / f)
            da.append(f)
        elif f not in KHONG_BAT_BUOC:
            thieu.append(f)
    if thieu:
        print(f"KET_QUA=khong_dat\nLY_DO=lần chạy cũ thiếu {', '.join(thieu)}")
        return 1
    if tu_buoc == "2":
        d = doc_json(den / "data.json")
        d["kiem_tra"] = None
        ghi_json(den / "data.json", d)
    can_tai = None
    if tu_buoc == "5b" and not (den / "nguoi-dan.mp4").exists():
        nd = doc_json(den / "nguoi-dan.json") or {}
        can_tai = ((nd.get("heygen") or {}).get("link_tai")) or ((nd.get("heygen") or {}).get("link"))
    if lc_cu and not lc_cu.get("ket_thuc"):
        lc_cu["ket_thuc"], lc_cu["ket_qua"] = bay.isoformat(timespec="seconds"), "bi_ngat"
        ghi_lan_chay(tu, lc_cu)
        print(f"DANH_DAU_BI_NGAT={lc_cu.get('ma_lan_chay')}")
    print(f"KET_QUA=dat\nCHAY_TU_BUOC={tu_buoc}\nDA_CHEP={', '.join(da) or '(không)'}")
    if can_tai:
        print(f"CAN_TAI_CLIP={can_tai}")
    if tu_buoc in ("1", "2", "3", "4", "5a"):
        print("TON_HEYGEN=co")
    return 0


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lenh", choices=["kiem-may", "xet-sheet", "ma-lan-chay", "nhat-ky", "chep-phieu"])
    ap.add_argument("viec", nargs="?", choices=["mo", "bat-dau-buoc", "xong-buoc", "dung", "ket-thuc", "kiem"])
    ap.add_argument("--settings")
    ap.add_argument("--goc", help="thư mục gốc chứa lan-chay/ (kiểm thử)")
    ap.add_argument("--hang", help="file JSON chép tab Lần chạy")
    ap.add_argument("--kieu", choices=["lich", "tay", "lam_lai", "chay_thu"])
    ap.add_argument("--bay-gio", help="ISO, mặc định giờ máy (kiểm thử)")
    ap.add_argument("--thu-muc")
    ap.add_argument("--buoc", choices=["0"] + THU_TU)
    ap.add_argument("--ma-thoat", type=int)
    ap.add_argument("--ly-do")
    ap.add_argument("--ket-qua", choices=["da_giao", "da_bao_loi", "giao_loi", "khong_chay", "bi_ngat"])
    ap.add_argument("--lam-lai-tu")
    ap.add_argument("--tu-buoc")
    ap.add_argument("--may", default=None, help="tên máy chạy; bỏ trống thì lấy tên máy tính")
    ap.add_argument("--tu")
    ap.add_argument("--den")
    a = ap.parse_args()
    bay = bay_gio(a.bay_gio)
    try:
        if a.lenh == "kiem-may":
            return kiem_may(a.settings)
        st = doc_settings(a.settings)
        if a.lenh == "xet-sheet":
            return in_xet(xet(doc_hang(a.hang), st, a.kieu, bay, a.goc))
        if a.lenh == "ma-lan-chay":
            ma = cap_ma(doc_hang(a.hang), st, bay.strftime("%Y-%m-%d"), a.kieu or "tay", a.goc)
            print(f"MA_LAN_CHAY={ma}")
            return 0
        if a.lenh == "chep-phieu":
            return chep_phieu(a.tu, a.den, a.tu_buoc, bay)
        if a.viec == "mo":
            llt = None
            if a.lam_lai_tu:
                if not (a.ly_do and a.tu_buoc):
                    print("KET_QUA=khong_dat\nLY_DO=làm lại cần --ly-do và --tu-buoc")
                    return 1
                llt = {"ma_lan_chay": a.lam_lai_tu, "ly_do": a.ly_do, "chay_tu_buoc": a.tu_buoc}
            t, kq = mo(doc_hang(a.hang), st, a.kieu, bay, llt, a.may, a.goc)
            if t is None:
                return in_xet(kq)
            lc = doc_lc(t)
            print(f"KET_QUA=chay\nMA_LAN_CHAY={lc['ma_lan_chay']}\nTHU_MUC={t}\nLOAI_BAN={lc['loai_ban']}\n"
                  f"NHAC_CHUA_DUYET={json.dumps(lc['nhac_chua_duyet'], ensure_ascii=False)}")
            return 0
        if not a.thu_muc:
            print("LỖI SCRIPT: cần --thu-muc", file=sys.stderr)
            return 2
        if a.viec == "bat-dau-buoc":
            return bat_dau_buoc(a.thu_muc, a.buoc, bay)
        if a.viec == "xong-buoc":
            return xong_buoc(a.thu_muc, a.buoc, bay, a.ma_thoat)
        if a.viec == "dung":
            return dung(a.thu_muc, a.buoc, bay, a.ly_do)
        if a.viec == "ket-thuc":
            return ket_thuc(a.thu_muc, bay, a.ket_qua)
        if a.viec == "kiem":
            loi = kiem_schema(doc_lc(a.thu_muc))
            print("KET_QUA=" + ("dat" if not loi else "khong_dat"))
            for x in loi:
                print("  " + x)
            return 0 if not loi else 1
        print("LỖI SCRIPT: nhat-ky cần mo | bat-dau-buoc | xong-buoc | dung | ket-thuc | kiem", file=sys.stderr)
        return 2
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            return 2
        raise


if __name__ == "__main__":
    sys.exit(main())
