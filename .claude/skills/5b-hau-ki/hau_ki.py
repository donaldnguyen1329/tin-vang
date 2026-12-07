#!/usr/bin/env python3
"""
Bước 5b – phần chung (mọi bộ dựng đều dùng).

  moc-loi : dựng dòng thời gian lời moc-loi.json (cảnh, cụm phụ đề, từng chữ: giây nói)
            theo thứ tự: phụ đề .srt của HeyGen → khoảng lặng trong tiếng → ước tính âm tiết
  kiem    : kiểm số trên màn hình (so-tren-man-hinh.json do bộ dựng ghi) với kich-ban.json,
            chụp khung hình cuối mỗi cảnh, ghi phiếu video.json (kiểm theo schemas/video.schema.json)
  ghi-loi : bộ dựng lỗi / thiếu đồ nghề -> ghi video.json khong_dung kèm lý do

Cách chạy (từ thư mục gốc repo):
  python3 .claude/skills/5b-hau-ki/hau_ki.py moc-loi --thu-muc <thu_muc_ghi>
  python3 .claude/skills/5b-hau-ki/hau_ki.py kiem --thu-muc <thu_muc_ghi> --bo-dung wallstreet [--xem 2=dat:ghi chú ...]
  python3 .claude/skills/5b-hau-ki/hau_ki.py ghi-loi --thu-muc <thu_muc_ghi> --ly-do "<lý do>"

Mã thoát: 0 = đạt, 1 = không đạt, 2 = lỗi của chính script.
"""
import argparse
import datetime as dt
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
GOC = THU_MUC.parents[2]
SKILL4 = GOC / ".claude/skills/4-viet-kich-ban"
RE_SO = re.compile(r"\d+(?:[.,]\d+)*")
DOC_TOI_DA = 34          # cụm phụ đề tối đa bấy nhiêu ký tự (một dòng màn hình dọc)
LANG_CANH = 0.25         # khoảng lặng tối thiểu (giây) để làm ranh giới cảnh
SNAP = 0.9               # mốc câu lệch tối đa (giây) để bám vào một khoảng lặng
SCHEMA = GOC / "schemas/video.schema.json"
VN = dt.timezone(dt.timedelta(hours=7))
# Bảng tự kiểm mục 5 SKILL.md: code kiểm câu 1, 4; Claude xem ảnh kiem/ rồi điền câu 2, 3, 5, 6 bằng --xem
CAU_CLAUDE = {2: "phụ đề chữ số, khớp lúc nói", 3: "nguồn + giờ chốt ở cảnh có giá", 5: "không chữ lạ, logo",
              6: "chữ không che mặt người dẫn"}


def _Validator(schema):
    import jsonschema
    v = getattr(jsonschema, "Draft202012Validator", None)
    if v is not None:
        return v(schema)
    return jsonschema.Draft7Validator({k: x for k, x in schema.items() if k != "$id"})


def ghi_phieu(thu_muc, phieu):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    loi = [f"{'/'.join(str(x) for x in e.path) or '(gốc)'}: {e.message}" for e in _Validator(schema).iter_errors(phieu)]
    if loi:
        raise RuntimeError("video.json sai mẫu: " + "; ".join(loi[:5]))
    (thu_muc / "video.json").write_text(json.dumps(phieu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def phieu_loi(thu_muc, ly_do, bo_dung="wallstreet", phong_cach="mac_dinh"):
    kb = {}
    if (thu_muc / "kich-ban.json").exists():
        kb = json.loads((thu_muc / "kich-ban.json").read_text(encoding="utf-8"))
    ph = {"phien_ban_mau": "1.0", "ngay": kb.get("ngay"), "ma_lan_chay": kb.get("ma_lan_chay"),
          "dung_luc": dt.datetime.now(VN).isoformat(timespec="seconds"), "ket_qua": "khong_dung",
          "dong_trang_thai": f"Không dựng được · {ly_do}", "bo_dung": bo_dung, "phong_cach": phong_cach,
          "file_video": None, "thoi_luong_giay": None, "khung_hinh": None, "do_phan_giai": None,
          "cach_tinh_moc": None, "so_tren_man_hinh": [], "anh_kiem": [], "can_duyet": [ly_do], "tu_kiem": []}
    ghi_phieu(thu_muc, ph)
    print("KET_QUA=khong_dung\n  " + ph["dong_trang_thai"])
    return 1


def doc_xem(ds):
    kq = {}
    for x in ds or []:
        m = re.fullmatch(r"\s*(\d+)\s*=\s*(dat|khong)\s*(?::\s*(.*))?", x, re.S)
        if not m:
            raise ValueError(f"--xem sai dạng: {x!r} (đúng: '2=dat:ghi chú')")
        kq[int(m.group(1))] = (m.group(2) == "dat", (m.group(3) or "").strip() or None)
    return kq


def nap_skill4():
    spec = importlib.util.spec_from_file_location("kkb", SKILL4 / "kiem_kich_ban.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, m.doc_bang_thay_chu(SKILL4 / "references/cach-doc-so.md")


def thoi_luong(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def khoang_lang(p, nguong="-32dB", toi_thieu=0.12):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af",
                        f"silencedetect=noise={nguong}:d={toi_thieu}", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(s, e))


def doc_srt(p):
    cues = []
    for khoi in re.split(r"\n\s*\n", Path(p).read_text(encoding="utf-8").strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*)", khoi, re.S)
        if m:
            g = [int(x) for x in m.groups()[:8]]
            cues.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000,
                         " ".join(m.group(9).split())))
    return cues


# ---------------------------------------------------------------------------
# Cắt lời hiển thị thành cụm phụ đề, mỗi chữ biết mình ứng với bao nhiêu âm tiết đọc
# ---------------------------------------------------------------------------

# chữ mở đầu một vế: ưu tiên cắt trước những chữ này để cụm phụ đề không gãy giữa cụm từ
MO_VE = {"mua", "bán", "so", "cao", "thấp", "quy", "đang", "nhưng", "nên", "và", "để", "có", "là", "giá",
         "theo", "tăng", "giảm", "chưa", "trong", "trên", "khi", "vì", "cùng"}


# cặp chữ không tách đôi (số luôn đi liền đơn vị phía sau)
DINH = {"thế giới", "mua vào", "bán ra", "bảng giá", "vàng miếng", "vàng nhẫn", "giao ngay", "quy đổi",
        "thị trường", "kim hoàn", "thương hiệu", "hình thức", "hôm nay", "cao hơn", "thấp hơn", "bao nhiêu",
        "bản tin", "theo dõi", "hiện tại", "tách riêng", "khác nhau"}


def _cat_doi(tu):
    """Cắt một vế quá dài làm hai: ưu tiên trước chữ mở vế, hai nửa đều vừa một dòng, càng cân càng tốt."""
    dai = lambda a: len(" ".join(a))
    duoc = [k for k in range(1, len(tu)) if not RE_SO.search(tu[k - 1])
            and f"{tu[k - 1]} {tu[k]}".lower().strip(",.?:;!") not in DINH]
    ung = [k for k in duoc if dai(tu[:k]) <= DOC_TOI_DA and dai(tu[k:]) <= DOC_TOI_DA]
    mo = [k for k in ung if tu[k].lower() in MO_VE]
    pool = mo or ung or duoc or list(range(1, len(tu)))
    return min(pool, key=lambda k: max(dai(tu[:k]), dai(tu[k:])))


def cat_cum(text):
    cau = [x for x in re.split(r"(?<=[,.?:;!])\s+", text.strip()) if x]
    cum = []
    for c in cau:
        tu = c.split()
        hang = [tu]
        while any(len(" ".join(h)) > DOC_TOI_DA and len(h) > 1 for h in hang):
            i = next(i for i, h in enumerate(hang) if len(" ".join(h)) > DOC_TOI_DA and len(h) > 1)
            k = _cat_doi(hang[i])
            hang[i:i + 1] = [hang[i][:k], hang[i][k:]]
        cum += [" ".join(h) for h in hang]
    return cum


def am_tiet_tu(tu, kkb, bang):
    try:
        return kkb.dem_am_tiet(kkb.loi_doc(tu, bang))
    except ValueError:
        return max(1, kkb.dem_am_tiet(tu))


# ---------------------------------------------------------------------------

def moc_loi(thu_muc):
    kkb, bang = nap_skill4()
    kb = json.loads((thu_muc / "kich-ban.json").read_text(encoding="utf-8"))
    nd = json.loads((thu_muc / "nguoi-dan.json").read_text(encoding="utf-8"))
    if nd.get("ket_qua") != "da_dung":
        phieu_loi(thu_muc, f"clip người dẫn không đạt ({nd.get('dong_trang_thai')})")
        return 1
    if kb.get("ket_qua") != "da_viet":
        phieu_loi(thu_muc, f"kịch bản không đạt ({kb.get('ket_qua')})")
        return 1
    clip = thu_muc / (nd.get("file_clip") or "nguoi-dan.mp4")
    link_tai = (nd.get("heygen") or {}).get("link_tai")
    if not clip.exists() and link_tai:
        # 5a dựng xong mà chưa tải được về: tải lại từ link HeyGen (link có hạn)
        r = subprocess.run(["curl", "-fsSL", "--retry", "1", "-o", str(clip), link_tai], capture_output=True, text=True)
        if r.returncode != 0 or not clip.exists():
            clip.unlink(missing_ok=True)
    if not clip.exists():
        phieu_loi(thu_muc, "không có clip người dẫn trên máy và không tải lại được từ HeyGen")
        return 1
    dai = thoi_luong(clip)
    can_duyet = []

    # 1. Từng cảnh: chữ hiển thị → số âm tiết đọc
    canh = []
    for c in kb["canh"]:
        cums = []
        for x in cat_cum(c["loi_hien_thi"]):
            tu = [{"text": w, "am_tiet": am_tiet_tu(w, kkb, bang)} for w in x.split()]
            cums.append({"text": x, "tu": tu, "am_tiet": sum(t["am_tiet"] for t in tu)})
        tong = sum(x["am_tiet"] for x in cums)
        doc = kkb.dem_am_tiet(c["loi_doc"])
        if tong != doc:
            can_duyet.append(f"Cảnh {c['so_thu_tu']}: đếm âm tiết theo chữ ({tong}) khác lời đọc ({doc}); giờ trong cảnh có thể lệch nhẹ.")
        canh.append({"so_thu_tu": c["so_thu_tu"], "ma_nhip": c["ma_nhip"], "kieu_canh": c["kieu_canh"],
                     "cum": cums, "am_tiet": tong})
    N = sum(c["am_tiet"] for c in canh)

    # 2. Mốc: danh sách (số âm tiết đã nói, giây)
    srt = thu_muc / (nd.get("file_phu_de_srt") or "nguoi-dan.srt")
    lang = khoang_lang(clip)
    if srt.exists():
        cach = "theo_phu_de"
        cues = doc_srt(srt)
        moc, dem = [], 0
        for a, b, t in cues:
            moc.append((dem, a))
            dem += kkb.dem_am_tiet(t)
            moc.append((dem, b))
        if abs(dem - N) > max(3, N * 0.05):
            cach, can_duyet = "theo_khoang_lang", can_duyet + [f"Phụ đề HeyGen có {dem} âm tiết, kịch bản {N}: bỏ phụ đề, tính theo khoảng lặng."]
    else:
        cach = "theo_khoang_lang" if lang else "uoc_tinh"

    if cach != "theo_phu_de":
        noi_dau = lang[0][1] if lang and lang[0][0] < 0.05 else 0.0
        noi_cuoi = lang[-1][0] if lang and lang[-1][1] >= dai - 0.05 else dai
        trong = [(a, b) for a, b in lang if a > noi_dau + 0.1 and b < noi_cuoi - 0.1]
        moc = [(0, noi_dau), (N, noi_cuoi)]
        if cach == "uoc_tinh":
            can_duyet.append("Không có phụ đề, không đo được khoảng lặng: giờ chữ là ước tính theo âm tiết.")
        else:
            toc = lambda k: noi_dau + (noi_cuoi - noi_dau) * k / N
            dung = set()
            # ranh giới cảnh: khoảng lặng dài gần chỗ dự kiến nhất
            dem = 0
            for c in canh[:-1]:
                dem += c["am_tiet"]
                ung = [(abs((a + b) / 2 - toc(dem)), i) for i, (a, b) in enumerate(trong)
                       if b - a >= LANG_CANH and i not in dung]
                if ung and min(ung)[0] <= 2.5:
                    i = min(ung)[1]
                    dung.add(i)
                    moc += [(dem, trong[i][0]), (dem, trong[i][1])]
                else:
                    can_duyet.append(f"Không tìm thấy chỗ ngắt cuối cảnh {c['so_thu_tu']}: ước tính.")
            moc.sort()
            # trong cảnh: cuối mỗi câu (cụm kết bằng dấu câu) bám khoảng lặng gần nhất
            noi = lambda k: _noi(sorted(moc), k)
            dem = 0
            for c in canh:
                for x in c["cum"][:-1]:
                    dem += x["am_tiet"]
                    if not re.search(r"[,.?:;!]$", x["text"]):
                        continue
                    ung = [(abs((a + b) / 2 - noi(dem)), i) for i, (a, b) in enumerate(trong) if i not in dung]
                    if ung and min(ung)[0] <= SNAP:
                        i = min(ung)[1]
                        dung.add(i)
                        moc += [(dem, trong[i][0]), (dem, trong[i][1])]
                dem += c["cum"][-1]["am_tiet"]
            moc.sort()

    # 3. Gắn giờ cho từng chữ, cụm, cảnh (âm tiết thứ k bắt đầu lúc noi(k), có khoảng lặng thì nhảy qua)
    moc = sorted(set(moc))
    dem = 0
    for c in canh:
        for x in c["cum"]:
            for t in x["tu"]:
                t["bat_dau"] = round(_bat_dau(moc, dem), 3)
                dem += t["am_tiet"]
                t["ket_thuc"] = round(_ket_thuc(moc, dem), 3)
            x["bat_dau"], x["ket_thuc"] = x["tu"][0]["bat_dau"], x["tu"][-1]["ket_thuc"]
        c["bat_dau"], c["ket_thuc"] = c["cum"][0]["bat_dau"], c["cum"][-1]["ket_thuc"]

    lua_cuoi = round(dai - canh[-1]["ket_thuc"], 2)
    keo_dai = 1.0 if lua_cuoi < 0.4 else 0.0
    if keo_dai:
        can_duyet.append(f"Lời cuối dừng cách cuối clip {str(lua_cuoi).replace('.', ',')} giây: kéo dài cảnh kết thêm "
                         f"{str(keo_dai).replace('.', ',').removesuffix(',0')} giây bằng khung hình cuối.")
    kq = {"ngay": kb["ngay"], "ma_lan_chay": kb["ma_lan_chay"], "cach_tinh_moc": cach,
          "thoi_luong_clip": round(dai, 3), "keo_dai_cuoi_giay": keo_dai,
          "thoi_luong_video": round(dai + keo_dai, 3), "canh": canh, "can_duyet": can_duyet}
    (thu_muc / "moc-loi.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"KET_QUA=dat cach_tinh_moc={cach}")
    for c in canh:
        print(f"  cảnh {c['so_thu_tu']}: {c['bat_dau']:6.2f} – {c['ket_thuc']:6.2f} giây, {len(c['cum'])} cụm phụ đề")
    for x in can_duyet:
        print("  LƯU Ý - " + x)
    return 0


def _noi(moc, k):
    for (k0, t0), (k1, t1) in zip(moc, moc[1:]):
        if k0 <= k <= k1:
            return t0 if k1 == k0 else t0 + (t1 - t0) * (k - k0) / (k1 - k0)
    return moc[-1][1]


def _bat_dau(moc, k):   # nếu tại k có khoảng lặng (hai mốc cùng k) thì lấy mốc sau (lúc bắt đầu nói lại)
    cung = [t for kk, t in moc if kk == k]
    return max(cung) if cung else _noi(moc, k)


def _ket_thuc(moc, k):
    cung = [t for kk, t in moc if kk == k]
    return min(cung) if cung else _noi(moc, k)


# ---------------------------------------------------------------------------
# Kiểm số trên màn hình + phiếu
# ---------------------------------------------------------------------------

def lay_o(kb, duong):
    cur = kb
    for phan in duong.split("."):
        m = re.fullmatch(r"([a-z0-9_]+)(?:\[([a-z0-9_]+)\])?", phan)
        cur = cur[m.group(1)]
        if m.group(2) is not None:
            cur = cur[int(m.group(2))] if m.group(2).isdigit() else next(x for x in cur if x.get("ma") == m.group(2))
    return cur


def kiem(thu_muc, bo_dung, phong_cach, xem=None):
    xem = doc_xem(xem)
    kb = json.loads((thu_muc / "kich-ban.json").read_text(encoding="utf-8"))
    ml = json.loads((thu_muc / "moc-loi.json").read_text(encoding="utf-8"))
    so = json.loads((thu_muc / "so-tren-man-hinh.json").read_text(encoding="utf-8"))
    video = thu_muc / "video.mp4"
    loi, can_duyet = [], list(ml["can_duyet"])
    canh_ket = {c["so_thu_tu"]: c for c in ml["canh"]}

    for s in so:
        try:
            goc = str(lay_o(kb, s["o_goc"]))
        except Exception:
            loi.append(f"Số '{s['chuoi']}' (cảnh {s['canh']}): không tìm thấy ô gốc {s['o_goc']}.")
            s["dat"] = False
            continue
        so_hien = RE_SO.findall(s["chuoi"])
        la = [x for x in so_hien if x not in RE_SO.findall(goc)]
        s["dat"] = not la
        if la:
            loi.append(f"Cảnh {s['canh']}: số {', '.join(la)} trên màn hình không có trong {s['o_goc']} ('{goc}').")
        if s.get("so_chay"):
            chay = s["dung_yen_tu"] - s["xuat_hien"]
            dung_yen = s["ket_thuc"] - s["dung_yen_tu"]
            if chay > 1.0 + 1e-6:
                s["dat"] = False
                loi.append(f"Cảnh {s['canh']}: số chạy '{s['chuoi']}' chạy {chay:.2f} giây (> 1 giây).")
            if dung_yen < 1.5 - 1e-6:
                s["dat"] = False
                loi.append(f"Cảnh {s['canh']}: số '{s['chuoi']}' chỉ đứng yên {dung_yen:.2f} giây (< 1,5 giây).")

    # khung hình cuối mỗi cảnh để Claude xem
    anh = []
    (thu_muc / "kiem").mkdir(exist_ok=True)
    for i, c in enumerate(ml["canh"]):
        het = ml["canh"][i + 1]["bat_dau"] if i + 1 < len(ml["canh"]) else ml["thoi_luong_video"]
        t = max(0, het - 0.2)
        p = thu_muc / "kiem" / f"canh{c['so_thu_tu']}_cuoi.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", str(p)], check=True)
        anh.append(str(p.relative_to(thu_muc)))

    dai = thoi_luong(video)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "json", str(video)],
                       capture_output=True, text=True, check=True)
    st = json.loads(r.stdout)["streams"]
    v = next(x for x in st if x["codec_type"] == "video")
    co_tieng = any(x["codec_type"] == "audio" for x in st)
    if dai + 0.05 < ml["thoi_luong_clip"]:
        loi.append(f"Video {dai:.2f} giây ngắn hơn clip người dẫn {ml['thoi_luong_clip']} giây.")
    if not co_tieng:
        loi.append("Video không có tiếng.")

    # khung hình theo định dạng
    a, b = (int(x) for x in kb["dinh_dang"]["khung_hinh"].split(":"))
    if abs(v["width"] / v["height"] - a / b) > 0.01:
        loi.append(f"Video {v['width']}x{v['height']} không đúng khung {kb['dinh_dang']['khung_hinh']}.")

    tu_kiem = [{"cau": 1, "dat": not any(x.startswith("Video") for x in loi),
                "ghi_chu": f"{str(round(dai, 1)).replace('.', ',')} giây (clip {ml['thoi_luong_clip']}), "
                           f"{v['width']}x{v['height']}, {'có' if co_tieng else 'KHÔNG có'} tiếng"}]
    for k in (2, 3):
        tu_kiem.append({"cau": k, "dat": xem[k][0] if k in xem else None,
                        "ghi_chu": xem[k][1] if k in xem else f"chờ Claude xem ảnh kiem/ ({CAU_CLAUDE[k]})"})
    so_dat = sum(1 for s in so if s["dat"])
    tu_kiem.append({"cau": 4, "dat": so_dat == len(so), "ghi_chu": f"kiểm số {so_dat}/{len(so)} đạt"})
    for k in (5, 6):
        tu_kiem.append({"cau": k, "dat": xem[k][0] if k in xem else None,
                        "ghi_chu": xem[k][1] if k in xem else f"chờ Claude xem ảnh kiem/ ({CAU_CLAUDE[k]})"})
    for k, (dat, gc) in xem.items():
        if not dat:
            can_duyet.append(f"Hậu kỳ ({CAU_CLAUDE.get(k, k)}): {gc or 'chưa đạt'}")

    ket = "khong_dung" if loi else "da_dung"
    do_pg = f"{v['width']}x{v['height']}"
    phieu = {
        "phien_ban_mau": "1.0",
        "ngay": kb["ngay"], "ma_lan_chay": kb["ma_lan_chay"],
        "dung_luc": dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds"),
        "ket_qua": ket,
        "dong_trang_thai": (f"Đã dựng · {bo_dung} · {str(round(dai, 1)).replace('.', ',')} giây · {v['width']}×{v['height']}"
                            if not loi else f"Không dựng được · {loi[0]}"),
        "bo_dung": bo_dung, "phong_cach": phong_cach,
        "file_video": "video.mp4", "thoi_luong_giay": round(dai, 2), "khung_hinh": kb["dinh_dang"]["khung_hinh"],
        "do_phan_giai": do_pg, "cach_tinh_moc": ml["cach_tinh_moc"],
        "so_tren_man_hinh": so, "anh_kiem": anh,
        "can_duyet": list(dict.fromkeys(can_duyet + loi)), "tu_kiem": tu_kiem,
    }
    ghi_phieu(thu_muc, phieu)
    print("KET_QUA=" + ("dat" if not loi else "khong_dat"))
    print(f"  {phieu['dong_trang_thai']}")
    for s in so:
        print(f"  {'ĐẠT ' if s['dat'] else 'SAI '} cảnh {s['canh']}: '{s['chuoi']}' ← {s['o_goc']}"
              + (f" (chạy {s['dung_yen_tu'] - s['xuat_hien']:.2f}s, đứng yên {s['ket_thuc'] - s['dung_yen_tu']:.2f}s)" if s.get('so_chay') else ""))
    for x in loi:
        print("  LỖI - " + x)
    chua = [x["cau"] for x in tu_kiem if x["dat"] is None]
    if chua:
        print(f"  CLAUDE XEM - ảnh {', '.join(anh)}: câu {', '.join(map(str, chua))} của bảng tự kiểm; "
              "rồi chạy lại kiem với --xem '<câu>=dat' hoặc '<câu>=khong:<thấy gì>'.")
    return 1 if loi else 0


def main():
    ap = argparse.ArgumentParser(description="Bước 5b – phần chung")
    ap.add_argument("lenh", choices=["moc-loi", "kiem", "ghi-loi"])
    ap.add_argument("--thu-muc", required=True)
    ap.add_argument("--bo-dung", default="wallstreet")
    ap.add_argument("--phong-cach", default="mac_dinh")
    ap.add_argument("--xem", action="append")
    ap.add_argument("--ly-do")
    a = ap.parse_args()
    try:
        tm = Path(a.thu_muc)
        if a.lenh == "moc-loi":
            sys.exit(moc_loi(tm))
        if a.lenh == "ghi-loi":
            if not a.ly_do:
                ap.error("ghi-loi cần --ly-do")
            sys.exit(phieu_loi(tm, a.ly_do, a.bo_dung, a.phong_cach))
        sys.exit(kiem(tm, a.bo_dung, a.phong_cach, a.xem))
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"LỖI SCRIPT: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
