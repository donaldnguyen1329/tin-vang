#!/usr/bin/env python3
"""
Bước 5a – dựng clip người dẫn (phần code; việc gọi HeyGen do Claude làm qua connector).

  chuan-bi : ghép loi_doc các cảnh thành bai-doc.txt, kiểm, in thông số gửi HeyGen.
             Kịch bản không đạt / thiếu ID HeyGen -> ghi nguoi-dan.json khong_dung.
             Đã có clip của chính lần chạy này -> KET_QUA=da_co_clip (không gọi HeyGen lại).
  moc-canh : sau khi tải clip (và .srt nếu có): tính mốc giây từng cảnh, đo clip, ghi nguoi-dan.json.
             Mốc theo thứ tự: phụ đề .srt -> khoảng lặng trong tiếng -> ước tính theo âm tiết.
  ghi-loi  : HeyGen lỗi sau 1 lần thử lại / hết credit -> ghi nguoi-dan.json khong_dung kèm lý do.

Cách chạy (từ thư mục gốc repo):
  .venv/bin/python .claude/skills/5a-dung-video/dung_video.py chuan-bi --kich-ban <thu_muc>/kich-ban.json
  .venv/bin/python .claude/skills/5a-dung-video/dung_video.py moc-canh --kich-ban <thu_muc>/kich-ban.json \
        --video-id <mã HeyGen> --link <link HeyGen> [--link-tai <link tải>] [--gui-luc <iso>] [--xem 5=dat:ghi chú]
  .venv/bin/python .claude/skills/5a-dung-video/dung_video.py ghi-loi --kich-ban <thu_muc>/kich-ban.json --ly-do "<lý do>"

Mã thoát: 0 = đạt, 1 = không đạt (đã ghi phiếu khong_dung), 2 = lỗi của chính script.
"""
import argparse
import datetime as dt
import difflib
import importlib.util
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

try:
    import jsonschema
    import yaml
except ImportError as e:  # pragma: no cover
    print(f"THIẾU THƯ VIỆN: {e}. Cài: pip install pyyaml jsonschema", file=sys.stderr)
    sys.exit(2)

THU_MUC = Path(__file__).resolve().parent
GOC = THU_MUC.parents[2]
SKILL4 = GOC / ".claude/skills/4-viet-kich-ban"
SKILL5B = GOC / ".claude/skills/5b-hau-ki"
SCHEMA = GOC / "schemas/nguoi-dan.schema.json"
VN = dt.timezone(dt.timedelta(hours=7))
LANG_CANH = 0.25      # khoảng lặng tối thiểu (giây) để làm ranh giới cảnh
KHOP_TOI_THIEU = 0.95  # tỷ lệ chữ khớp tối thiểu giữa bài đọc và .srt


def _Validator(schema):
    v = getattr(jsonschema, "Draft202012Validator", None)
    if v is not None:
        return v(schema)
    return jsonschema.Draft7Validator({k: x for k, x in schema.items() if k != "$id"})


def nap(ten, p):
    spec = importlib.util.spec_from_file_location(ten, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def bay_gio():
    return dt.datetime.now(VN).isoformat(timespec="seconds")


def doc_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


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


def so_viet(x, le=1):
    return f"{x:.{le}f}".replace(".", ",")


# ---------------------------------------------------------------------------
# Phiếu
# ---------------------------------------------------------------------------

def phieu_rong(kb, ly_do, gui_luc=None):
    return {
        "phien_ban_mau": "1.0",
        "ngay": kb.get("ngay"), "ma_lan_chay": kb.get("ma_lan_chay"),
        "dung_luc": gui_luc or bay_gio(),
        "ket_qua": "khong_dung",
        "dong_trang_thai": f"Không dựng · {ly_do}",
        "cong_cu": "heygen", "heygen": None,
        "file_clip": None, "file_phu_de_srt": None,
        "khung_hinh": None, "do_phan_giai": None, "thoi_luong_giay": None, "toc_do_doc_thuc": None,
        "canh": [], "can_duyet": [ly_do], "tu_kiem": [],
    }


def ghi_phieu(thu_muc, phieu):
    loi = [f"{'/'.join(str(x) for x in e.path) or '(gốc)'}: {e.message}"
           for e in _Validator(doc_json(SCHEMA)).iter_errors(phieu)]
    if loi:
        raise RuntimeError("nguoi-dan.json sai mẫu: " + "; ".join(loi[:5]))
    (Path(thu_muc) / "nguoi-dan.json").write_text(json.dumps(phieu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# chuan-bi
# ---------------------------------------------------------------------------

RE_KY_HIEU_LA = re.compile(r"[^\w\s,.;:?!\-–—'\"…]", re.UNICODE)


def ghep_bai_doc(kb):
    return " ".join(c["loi_doc"].strip() for c in sorted(kb["canh"], key=lambda c: c["so_thu_tu"]))


def kiem_bai_doc(kb, st):
    """Trả (lỗi, ID người dẫn dùng chung)."""
    loi = []
    canh = sorted(kb.get("canh") or [], key=lambda c: c["so_thu_tu"])
    if not canh:
        return ["kịch bản không có cảnh nào"], None
    if [c["so_thu_tu"] for c in canh] != list(range(1, len(canh) + 1)):
        loi.append("số thứ tự cảnh không liền nhau từ 1")
    tu_lieu = st["video"].get("tu_lieu") or {}
    ids = set()
    for c in canh:
        ld = (c.get("loi_doc") or "").strip()
        if not ld:
            loi.append(f"cảnh {c['so_thu_tu']} chưa có loi_doc")
            continue
        if re.search(r"\d", ld):
            loi.append(f"cảnh {c['so_thu_tu']}: lời đọc còn chữ số")
        la = set(RE_KY_HIEU_LA.findall(ld))
        if la:
            loi.append(f"cảnh {c['so_thu_tu']}: lời đọc còn ký hiệu {''.join(sorted(la))}")
        nd = [t["ma"] for t in c.get("tu_lieu", []) if t["vai_tro"] == "nguoi_dan"]
        for ma in nd:
            ids.add(tu_lieu.get(ma, f"<chưa có mã {ma}>"))
    if len(ids) > 1:
        loi.append("các cảnh dùng người dẫn khác nhau (" + ", ".join(sorted(ids))
                   + "): skill 5a hiện chỉ dựng một clip liền, phải sửa skill ở phiên sửa repo")
    return loi, (ids.pop() if len(ids) == 1 else None)


def chuan_bi(p_kb, p_st=None):
    kb = doc_json(p_kb)
    thu_muc = Path(p_kb).parent
    st = doc_settings(p_st)
    p_nd = thu_muc / "nguoi-dan.json"

    if p_nd.exists():
        nd = doc_json(p_nd)
        clip = thu_muc / (nd.get("file_clip") or "nguoi-dan.mp4")
        if nd.get("ma_lan_chay") == kb.get("ma_lan_chay") and nd.get("ket_qua") == "da_dung" and clip.exists():
            print("KET_QUA=da_co_clip")
            print(f"  Lần chạy {kb.get('ma_lan_chay')} đã có clip {clip.name}: không gọi HeyGen lại.")
            return 0

    if kb.get("ket_qua") != "da_viet":
        ghi_phieu(thu_muc, phieu_rong(kb, f"kịch bản không đạt ({kb.get('ket_qua')})"))
        print("KET_QUA=khong_dung\n  Kịch bản không phải da_viet.")
        return 1

    hg = st["video"].get("heygen") or {}
    thieu = [k for k in ("avatar_look_id", "giong_doc_id") if not hg.get(k) or "CHƯA" in str(hg.get(k))]
    if thieu:
        ghi_phieu(thu_muc, phieu_rong(kb, "settings thiếu ID HeyGen (" + ", ".join(thieu) + ")"))
        print("KET_QUA=khong_dung\n  settings thiếu ID HeyGen.")
        return 1

    loi, id_nd = kiem_bai_doc(kb, st)
    if id_nd and id_nd != hg["avatar_look_id"]:
        loi.append(f"mã người dẫn trong tu_lieu ({id_nd}) khác video.heygen.avatar_look_id")
    if loi:
        ghi_phieu(thu_muc, phieu_rong(kb, "bài đọc không đạt: " + "; ".join(loi)))
        print("KET_QUA=khong_dung")
        for x in loi:
            print("  LỖI - " + x)
        return 1

    bai = ghep_bai_doc(kb)
    (thu_muc / "bai-doc.txt").write_text(bai, encoding="utf-8")
    kkb = nap("kkb", SKILL4 / "kiem_kich_ban.py")
    gui = {
        "avatarId": hg["avatar_look_id"], "voiceId": hg["giong_doc_id"],
        "bo_may_doc": hg.get("bo_may_doc"),
        "aspectRatio": kb["dinh_dang"]["khung_hinh"],
        "caption": {"file_format": "srt"},
        "title": f"Tin Vàng {kb['ngay']} {kb['ma_lan_chay']}",
        "script": "<nguyên nội dung bai-doc.txt>",
    }
    print("KET_QUA=san_sang")
    print(f"  bai-doc.txt: {len(bai)} ký tự, {kkb.dem_am_tiet(bai)} âm tiết, {len(kb['canh'])} cảnh,"
          f" ước tính {kb.get('tong_giay_uoc_tinh')} giây")
    print("GUI_HEYGEN=" + json.dumps(gui, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------------------
# moc-canh
# ---------------------------------------------------------------------------

def chu_tron(s):
    """Tách chữ: chữ thường, bỏ dấu câu (giữ dấu tiếng Việt)."""
    s = unicodedata.normalize("NFC", s.lower())
    return re.findall(r"[^\W_]+(?:-[^\W_]+)*", s)


def moc_theo_srt(cues, canh_chu):
    """cues: [(bắt đầu, kết thúc, chữ)]; canh_chu: [[chữ của cảnh 1], ...].
    Trả (danh sách (bat_dau, ket_thuc) mỗi cảnh, tỷ lệ khớp, chữ cuối khớp?) hoặc (None, tỷ lệ, False)."""
    srt_tu = []
    for a, b, t in cues:
        w = chu_tron(t)
        for i, x in enumerate(w):
            srt_tu.append((x, a + (b - a) * i / len(w), a + (b - a) * (i + 1) / len(w)))
    bai, so_canh = [], []
    for k, ws in enumerate(canh_chu):
        bai += ws
        so_canh += [k] * len(ws)
    sm = difflib.SequenceMatcher(None, bai, [x[0] for x in srt_tu], autojunk=False)
    gan = {}
    for blk in sm.get_matching_blocks():
        for j in range(blk.size):
            gan[blk.a + j] = blk.b + j
    ty_le = len(gan) / max(1, len(bai))
    if ty_le < KHOP_TOI_THIEU:
        return None, ty_le, False
    moc = []
    for k in range(len(canh_chu)):
        chi = [gan[i] for i in range(len(bai)) if so_canh[i] == k and i in gan]
        if not chi:
            return None, ty_le, False
        moc.append((srt_tu[min(chi)][1], srt_tu[max(chi)][2]))
    cuoi_khop = (len(bai) - 1) in gan and gan[len(bai) - 1] == len(srt_tu) - 1
    return moc, ty_le, cuoi_khop


def moc_theo_lang(lang, dai, am_tiet):
    """Ranh giới cảnh = khoảng lặng ≥ LANG_CANH gần chỗ dự kiến (theo âm tiết) nhất, trong 2,5 giây."""
    noi_dau = lang[0][1] if lang and lang[0][0] < 0.05 else 0.0
    noi_cuoi = lang[-1][0] if lang and lang[-1][1] >= dai - 0.05 else dai
    trong = [(a, b) for a, b in lang if a > noi_dau + 0.1 and b < noi_cuoi - 0.1 and b - a >= LANG_CANH]
    N = sum(am_tiet)
    toc = lambda k: noi_dau + (noi_cuoi - noi_dau) * k / N
    ranh, dem, khong_thay, dung = [], 0, [], set()
    for i, n in enumerate(am_tiet[:-1]):
        dem += n
        ung = sorted((abs((a + b) / 2 - toc(dem)), j) for j, (a, b) in enumerate(trong) if j not in dung)
        if ung and ung[0][0] <= 2.5:
            j = ung[0][1]
            dung.add(j)
            ranh.append(trong[j])
        else:
            khong_thay.append(i + 1)
            t = toc(dem)
            ranh.append((t, t))
    moc, bd = [], noi_dau
    for a, b in ranh:
        moc.append((bd, a))
        bd = b
    moc.append((bd, noi_cuoi))
    return moc, khong_thay


def moc_uoc_tinh(dau, cuoi, am_tiet):
    N = sum(am_tiet)
    moc, dem = [], 0
    for n in am_tiet:
        moc.append((dau + (cuoi - dau) * dem / N, dau + (cuoi - dau) * (dem + n) / N))
        dem += n
    return moc


def do_clip(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                        "-of", "json", str(p)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next((x for x in j["streams"] if x["codec_type"] == "video"), None)
    return {"dai": float(j["format"]["duration"]), "w": v and v["width"], "h": v and v["height"],
            "tieng": any(x["codec_type"] == "audio" for x in j["streams"])}


def doc_xem(ds):
    """--xem '5=dat:ghi chú' / '5=khong:ghi chú' -> {5: (True, 'ghi chú')}"""
    kq = {}
    for x in ds or []:
        m = re.fullmatch(r"\s*(\d+)\s*=\s*(dat|khong)\s*(?::\s*(.*))?", x, re.S)
        if not m:
            raise ValueError(f"--xem sai dạng: {x!r} (đúng: '5=dat:ghi chú')")
        kq[int(m.group(1))] = (m.group(2) == "dat", (m.group(3) or "").strip() or None)
    return kq


def moc_canh(p_kb, video_id, link, link_tai=None, gui_luc=None, xem=None, p_st=None):
    kb = doc_json(p_kb)
    thu_muc = Path(p_kb).parent
    st = doc_settings(p_st)
    hg = st["video"]["heygen"]
    kkb = nap("kkb", SKILL4 / "kiem_kich_ban.py")
    hk = nap("hk", SKILL5B / "hau_ki.py")
    xem = doc_xem(xem)
    canh = sorted(kb["canh"], key=lambda c: c["so_thu_tu"])
    am_tiet = [kkb.dem_am_tiet(c["loi_doc"]) for c in canh]
    can_duyet, loi = [], []
    tu_kiem = {}

    # 1. Bài đọc: file gửi HeyGen đúng bằng các loi_doc ghép
    p_bai = thu_muc / "bai-doc.txt"
    bai_dung = p_bai.exists() and p_bai.read_text(encoding="utf-8") == ghep_bai_doc(kb)
    tu_kiem[1] = (bai_dung, "bai-doc.txt khớp loi_doc ghép" if bai_dung else "bai-doc.txt không khớp / không có")
    if not bai_dung:
        loi.append("bai-doc.txt không khớp lời đọc của kịch bản")

    heygen = {"video_id": video_id, "link": link, "link_tai": link_tai,
              "avatar_look_id": hg["avatar_look_id"], "giong_doc_id": hg["giong_doc_id"],
              "bo_may_doc": hg.get("bo_may_doc")}
    clip = thu_muc / "nguoi-dan.mp4"
    srt = thu_muc / "nguoi-dan.srt"

    if not clip.exists():
        # Không tải được clip: vẫn da_dung kèm link, 5b tải lại (SKILL 5a, Xử lý sự cố)
        dau, cuoi = 0.0, float(kb.get("tong_giay_uoc_tinh") or 0) or float(sum(am_tiet)) / 4.5
        moc = moc_uoc_tinh(dau, cuoi, am_tiet)
        can_duyet.append("Chưa tải được clip từ HeyGen về máy: bước 5b phải tải lại từ link; mốc cảnh đang là ước tính.")
        phieu = {
            "phien_ban_mau": "1.0", "ngay": kb["ngay"], "ma_lan_chay": kb["ma_lan_chay"],
            "dung_luc": gui_luc or bay_gio(), "ket_qua": "khong_dung" if loi else "da_dung",
            "dong_trang_thai": "Đã dựng · HeyGen · chưa tải clip về máy" if not loi else f"Không dựng · {loi[0]}",
            "cong_cu": "heygen", "heygen": heygen, "file_clip": None, "file_phu_de_srt": None,
            "khung_hinh": kb["dinh_dang"]["khung_hinh"], "do_phan_giai": None, "thoi_luong_giay": None,
            "toc_do_doc_thuc": None,
            "canh": [{"so_thu_tu": c["so_thu_tu"], "ma_nhip": c["ma_nhip"], "bat_dau_giay": round(a, 2),
                      "ket_thuc_giay": round(b, 2), "cach_tinh": "uoc_tinh"} for c, (a, b) in zip(canh, moc)],
            "can_duyet": can_duyet + loi,
            "tu_kiem": [{"cau": k, "dat": v[0], "ghi_chu": v[1]} for k, v in sorted(tu_kiem.items())],
        }
        ghi_phieu(thu_muc, phieu)
        print("KET_QUA=" + ("khong_dat" if loi else "dat") + " (chưa có clip trên máy)")
        return 1 if loi else 0

    do = do_clip(clip)
    dai = do["dai"]

    # 2. Khung hình
    kh = kb["dinh_dang"]["khung_hinh"]
    a, b = (int(x) for x in kh.split(":"))
    dung_khung = bool(do["w"]) and abs(do["w"] / do["h"] - a / b) < 0.01
    tu_kiem[2] = (dung_khung, f"{do['w']}x{do['h']}, cần {kh}")
    if not dung_khung:
        loi.append(f"clip {do['w']}x{do['h']} không đúng khung {kh}")

    # Mốc cảnh
    cach, moc, cuoi_khop = None, None, None
    if srt.exists():
        cues = hk.doc_srt(srt)
        moc, ty_le, cuoi_khop = moc_theo_srt(cues, [chu_tron(c["loi_doc"]) for c in canh])
        if moc:
            cach = "theo_phu_de"
        else:
            can_duyet.append(f"Phụ đề .srt của HeyGen chỉ khớp {round(ty_le * 100)}% chữ với bài đọc: bỏ phụ đề, tính mốc theo khoảng lặng.")
    else:
        can_duyet.append("HeyGen không trả file .srt: mốc cảnh tính theo khoảng lặng trong tiếng.")
    if not moc:
        lang = hk.khoang_lang(clip) if do["tieng"] else []
        if lang:
            moc, khong_thay = moc_theo_lang(lang, dai, am_tiet)
            cach = "theo_khoang_lang"
            for k in khong_thay:
                can_duyet.append(f"Không tìm thấy chỗ ngắt cuối cảnh {k}: mốc cảnh đó là ước tính.")
        else:
            moc = moc_uoc_tinh(0.0, dai, am_tiet)
            cach = "uoc_tinh"
            can_duyet.append("Không đo được khoảng lặng: mốc cảnh ước tính theo âm tiết.")

    # 3. Có tiếng, không bị cắt
    cuoi_loi = moc[-1][1]
    bi_cat = cuoi_khop is False and cach == "theo_phu_de"
    dat3 = do["tieng"] and not bi_cat and cuoi_loi <= dai + 0.05
    tu_kiem[3] = (dat3, ("có tiếng" if do["tieng"] else "KHÔNG có tiếng")
                  + (", chữ cuối .srt là chữ cuối cảnh kết" if cach == "theo_phu_de" and not bi_cat else "")
                  + (", chữ cuối .srt KHÔNG phải chữ cuối bài đọc (có thể bị cắt)" if bi_cat else ""))
    if not do["tieng"]:
        loi.append("clip không có tiếng")
    if bi_cat:
        loi.append("clip có thể bị cắt: chữ cuối của .srt không phải chữ cuối bài đọc")

    # 4. Mốc theo thứ tự, không chồng, trong độ dài clip
    dat4 = all(x[0] < x[1] for x in moc) and all(moc[i][1] <= moc[i + 1][0] + 1e-6 for i in range(len(moc) - 1)) \
        and moc[-1][1] <= dai + 0.05 and len(moc) == len(canh)
    tu_kiem[4] = (dat4, f"{len(moc)} cảnh, cảnh cuối kết thúc {so_viet(moc[-1][1], 2)} / clip {so_viet(dai, 2)} giây")
    if not dat4:
        loi.append("mốc cảnh không hợp lệ (chồng nhau / sai thứ tự / quá độ dài clip)")

    # 5. Khung hình: Claude xem (code chụp ảnh giữa clip)
    (thu_muc / "kiem").mkdir(exist_ok=True)
    anh = thu_muc / "kiem" / "nguoi-dan-giua.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{dai / 2:.2f}", "-i", str(clip), "-frames:v", "1", str(anh)], check=True)
    if 5 in xem:
        tu_kiem[5] = xem[5]
        if not xem[5][0]:
            can_duyet.append("Khung hình clip: " + (xem[5][1] or "có phụ đề / logo / chữ lạ"))
    else:
        tu_kiem[5] = (None, f"chờ Claude xem {anh.relative_to(thu_muc)}")

    # 6. Độ dài trong khoảng định dạng (chỉ lưu ý)
    tg = kb["dinh_dang"]["thoi_luong_giay"]
    trong_khoang = tg[0] <= dai <= tg[1]
    tu_kiem[6] = (trong_khoang, f"{so_viet(dai)} giây, khoảng {tg[0]}–{tg[1]}")
    if not trong_khoang:
        can_duyet.append(f"Clip dài {so_viet(dai)} giây, ngoài khoảng {tg[0]}–{tg[1]} giây của định dạng.")

    noi = cuoi_loi - moc[0][0]
    toc_do = round(sum(am_tiet) / noi, 2) if noi > 0 else None
    ket = "khong_dung" if loi else "da_dung"
    phieu = {
        "phien_ban_mau": "1.0", "ngay": kb["ngay"], "ma_lan_chay": kb["ma_lan_chay"],
        "dung_luc": gui_luc or bay_gio(), "ket_qua": ket,
        "dong_trang_thai": (f"Đã dựng · HeyGen · {so_viet(dai)} giây · {do['w']}×{do['h']}" if not loi
                            else f"Không dựng · {loi[0]}"),
        "cong_cu": "heygen", "heygen": heygen,
        "file_clip": clip.name, "file_phu_de_srt": srt.name if srt.exists() else None,
        "khung_hinh": kh, "do_phan_giai": f"{do['w']}x{do['h']}", "thoi_luong_giay": round(dai, 2),
        "toc_do_doc_thuc": toc_do,
        "canh": [{"so_thu_tu": c["so_thu_tu"], "ma_nhip": c["ma_nhip"], "bat_dau_giay": round(x, 2),
                  "ket_thuc_giay": round(y, 2), "cach_tinh": cach} for c, (x, y) in zip(canh, moc)],
        "can_duyet": list(dict.fromkeys(can_duyet + loi)),
        "tu_kiem": [{"cau": k, "dat": v[0], "ghi_chu": v[1]} for k, v in sorted(tu_kiem.items())],
    }
    ghi_phieu(thu_muc, phieu)
    print("KET_QUA=" + ("dat" if not loi else "khong_dat"))
    print(f"  {phieu['dong_trang_thai']} · mốc {cach} · tốc độ đọc {toc_do} âm tiết/giây")
    for c in phieu["canh"]:
        print(f"  cảnh {c['so_thu_tu']}: {c['bat_dau_giay']:6.2f} – {c['ket_thuc_giay']:6.2f} giây")
    for x in phieu["can_duyet"]:
        print("  LƯU Ý - " + x)
    if 5 not in xem:
        print(f"  CLAUDE XEM - {anh}: có phụ đề / logo / chữ lạ không? Rồi chạy lại với --xem '5=dat' hoặc '5=khong:<mô tả>'.")
    return 1 if loi else 0


def ghi_loi(p_kb, ly_do, video_id=None, link=None):
    kb = doc_json(p_kb)
    ph = phieu_rong(kb, ly_do)
    if video_id or link:
        st = doc_settings()["video"]["heygen"]
        ph["heygen"] = {"video_id": video_id, "link": link, "link_tai": None,
                        "avatar_look_id": st["avatar_look_id"], "giong_doc_id": st["giong_doc_id"],
                        "bo_may_doc": st.get("bo_may_doc")}
    ghi_phieu(Path(p_kb).parent, ph)
    print("KET_QUA=khong_dung\n  " + ph["dong_trang_thai"])
    return 1


def main():
    ap = argparse.ArgumentParser(description="Bước 5a – dựng clip người dẫn")
    ap.add_argument("lenh", choices=["chuan-bi", "moc-canh", "ghi-loi"])
    ap.add_argument("--kich-ban", required=True)
    ap.add_argument("--settings")
    ap.add_argument("--video-id")
    ap.add_argument("--link")
    ap.add_argument("--link-tai")
    ap.add_argument("--gui-luc")
    ap.add_argument("--ly-do")
    ap.add_argument("--xem", action="append")
    a = ap.parse_args()
    try:
        if a.lenh == "chuan-bi":
            sys.exit(chuan_bi(a.kich_ban, a.settings))
        if a.lenh == "moc-canh":
            if not a.video_id or not a.link:
                ap.error("moc-canh cần --video-id và --link")
            sys.exit(moc_canh(a.kich_ban, a.video_id, a.link, a.link_tai, a.gui_luc, a.xem, a.settings))
        if not a.ly_do:
            ap.error("ghi-loi cần --ly-do")
        sys.exit(ghi_loi(a.kich_ban, a.ly_do, a.video_id, a.link))
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"LỖI SCRIPT: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
