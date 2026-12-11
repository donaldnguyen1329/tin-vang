#!/usr/bin/env python3
"""
Bộ dựng wallstreet – code nối.
Đọc kich-ban.json + moc-loi.json + nguoi-dan.mp4, dựng thư mục phim cho skill wallstreet-explainer,
xuất video.mp4 (có tiếng) và so-tren-man-hinh.json để hau_ki.py kiểm.

  python3 .claude/skills/5b-hau-ki/bo-dung/wallstreet/dung.py --thu-muc <thu_muc_ghi> [--h 1080] [--chi-anh 3,20,35]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

DAY = Path(__file__).resolve().parent
GOC = DAY.parents[4]
WS = GOC / ".claude/skills/wallstreet-explainer"
RE_SO = re.compile(r"\d+(?:[.,]\d+)*")
FPS = 25
CAT_H = 1574          # khung người dẫn dọc cắt còn 1080×1574 (phần dưới là dải đen)
FACE_Y = 850          # mặt người dẫn trong clip (đo trên clip 06-12)
CHAY_GIAY = 0.9       # số chạy mất bao lâu (khớp huyk.js)
DUNG_YEN_TOI_THIEU = 1.5   # số phải đứng yên ít nhất chừng này trước khi hết cảnh (hau_ki.py kiểm)


def chay(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode:
        raise RuntimeError(f"lệnh lỗi ({r.returncode}): {' '.join(map(str, cmd))[:200]}")
    return r


# ---------------------------------------------------------------------------

class Moc:
    """Tra giờ một chữ trong cảnh, và mã câu (beat) của wallstreet."""

    def __init__(self, ml):
        self.canh = ml["canh"]
        self.beat = []        # (mã, cụm, số cảnh)
        n = 0
        for c in self.canh:
            for x in c["cum"]:
                n += 1
                x["id"] = f"b{n:02d}"
                self.beat.append((x["id"], x, c["so_thu_tu"]))

    def c(self, so):
        return next(c for c in self.canh if c["so_thu_tu"] == so)

    def tu(self, so, chu, lan=1):
        """Giờ bắt đầu nói chuỗi `chu` (một hoặc nhiều chữ liền nhau) trong cảnh `so`."""
        tus = [t for x in self.c(so)["cum"] for t in x["tu"]]
        dich = chu.lower().split()
        gap = 0
        for i in range(len(tus) - len(dich) + 1):
            if all(tus[i + j]["text"].lower().strip(",.?:;!") .startswith(dich[j].strip(",.?:;!")) for j in range(len(dich))):
                gap += 1
                if gap == lan:
                    return tus[i]["bat_dau"]
        return None

    def beat_dau(self, so):
        return self.c(so)["cum"][0]["id"]


def tach_so(s):
    """'VÀNG MIẾNG SJC CAO HƠN THẾ GIỚI 20,72 TRIỆU ĐỒNG/LƯỢNG' → (trước, số, sau)."""
    m = RE_SO.search(s)
    if not m:
        return s, None, ""
    return s[:m.start()].strip(), m.group(0), s[m.end():].strip()


def timeline(moc, dai):
    beats = []
    for bid, x, _ in moc.beat:
        chars, text = [], x["text"]
        pos = 0
        for t in x["tu"]:
            i = text.index(t["text"], pos)
            for k in range(pos, i):                       # dấu cách: giờ của chữ sau
                chars.append([text[k], t["bat_dau"]])
            L = len(t["text"])
            for k in range(L):
                chars.append([t["text"][k], round(t["bat_dau"] + (t["ket_thuc"] - t["bat_dau"]) * k / L, 3)])
            pos = i + L
        beats.append({"id": bid, "text": text, "start": x["bat_dau"], "end": x["ket_thuc"], "wav": None, "chars": chars})
    return {"fps": FPS, "duration": dai, "pre": 0, "title": None, "beats": beats}


# ---------------------------------------------------------------------------
# Bảng kiểu cảnh (skill 4) → cảnh wallstreet. Trả (cảnh, danh sách số trên màn hình)
# ---------------------------------------------------------------------------

def kip_dung_yen(ta, c):
    """Số chạy hiện khi người dẫn nói tới nó; nếu số nằm cuối câu thì kéo sớm lên để còn đứng yên
    DUNG_YEN_TOI_THIEU giây trước khi hết cảnh (quy tắc 1 CLAUDE.md, mục 4 SKILL 5b), không sớm hơn đầu cảnh."""
    muon_nhat = c["ket_thuc"] - CHAY_GIAY - DUNG_YEN_TOI_THIEU - 0.1
    return round(max(min(ta, muon_nhat), c["bat_dau"] + 0.2), 3)


def chu(c, vi_tri, thu=0):
    ds = [(i, x) for i, x in enumerate(c["chu_man_hinh"]) if x["vi_tri"] == vi_tri]
    return ds[thu] if len(ds) > thu else (None, None)


def canh_mo_bai(c, ci, m, kb):
    so_c = c["so_thu_tu"]
    _, tr = chu(c, "tren")
    gi, g = chu(c, "giua")
    _, du = chu(c, "duoi")
    truoc, so, sau = tach_so(g["noi_dung"])
    ta = kip_dung_yen((m.tu(so_c, so) or m.c(so_c)["bat_dau"] + 1) - 0.15, m.c(so_c))
    nhan = [{"text": truoc, "y": 236, "size": 46, "at": m.tu(so_c, truoc.split()[0]) or m.c(so_c)["bat_dau"] + .5}]
    if sau:
        nhan.append({"text": sau, "y": 552, "size": 54, "at": ta + 0.5})
    sc = {"scene": "hk-so", "says": c["ma_nhip"], "tren": tr and tr["noi_dung"], "duoi": du and du["noi_dung"],
          "so": {"chuoi": so, "at": ta, "y": 300, "size": 236}, "nhan": nhan, "zoom": 1.0}
    return sc, [{"canh": so_c, "chuoi": so, "o_goc": f"canh[{ci}].chu_man_hinh[{gi}].noi_dung", "so_chay": True, "xuat_hien": ta}]


def canh_bang_gia(c, ci, m, kb, nen):
    so_c = c["so_thu_tu"]
    _, tr = chu(c, "tren")
    _, gi = chu(c, "giua")
    _, du = chu(c, "duoi")
    dong, so, t_truoc = [], [], m.c(so_c)["bat_dau"] + 0.25
    don_vi = None
    for x in kb["bang_gia"]:
        if x["ma"] == "the_gioi":          # skill 4: cảnh 2 chỉ hiện giá trong nước
            continue
        mua, ban = RE_SO.search(x["mua_vao"]).group(0), RE_SO.search(x["ban_ra"]).group(0)
        dv = x["mua_vao"][RE_SO.search(x["mua_vao"]).end():].strip()
        don_vi = don_vi or dv
        if dv != don_vi:
            raise ValueError(f"bảng giá có hai đơn vị ({don_vi}, {dv}): bộ dựng chưa vẽ được")
        ten_goc = re.sub(r"\s*9999$", "", x["ten_hien_thi"])
        t = m.tu(so_c, ten_goc)
        t = max(t - 0.1, t_truoc) if t is not None else t_truoc + 0.45
        t_truoc = t
        dong.append({"ten": x["ten_hien_thi"], "gio": f"{x['nguon']} · {x['gio_cap_nhat'][-5:]}", "mua": mua, "ban": ban,
                     "at": round(t, 3), "hl": x["ma"] == "sjc_mieng"})
        so += [{"canh": so_c, "chuoi": mua, "o_goc": f"bang_gia[{x['ma']}].mua_vao", "so_chay": False, "xuat_hien": t},
               {"canh": so_c, "chuoi": ban, "o_goc": f"bang_gia[{x['ma']}].ban_ra", "so_chay": False, "xuat_hien": t},
               {"canh": so_c, "chuoi": x["gio_cap_nhat"][-5:], "o_goc": f"bang_gia[{x['ma']}].gio_cap_nhat", "so_chay": False, "xuat_hien": t}]
    sc = {"scene": "hk-bang", "says": c["ma_nhip"], "tieu_de": tr["noi_dung"], "don_vi": f"Đơn vị: {don_vi}",
          "dong": dong, "note": gi and gi["noi_dung"], "fine": du and du["noi_dung"], "noteAt": t_truoc + 0.6, "nen": nen}
    return sc, so


def canh_so(c, ci, m, kb):
    so_c = c["so_thu_tu"]
    _, tr = chu(c, "tren")
    g1i, g1 = chu(c, "giua", 0)
    g2i, g2 = chu(c, "giua", 1)
    _, du = chu(c, "duoi")
    _, so, sau = tach_so(g1["noi_dung"])
    ta = kip_dung_yen((m.tu(so_c, so) or m.c(so_c)["bat_dau"] + 1) - 0.15, m.c(so_c))
    nhan = [{"text": sau, "y": 548, "size": 54, "at": ta + 0.5}] if sau else []
    ds = [{"canh": so_c, "chuoi": so, "o_goc": f"canh[{ci}].chu_man_hinh[{g1i}].noi_dung", "so_chay": True, "xuat_hien": ta}]
    dong = []
    if g2:
        tr2, so2, sau2 = tach_so(g2["noi_dung"])
        t2 = m.tu(so_c, tr2.split()[0]) if tr2 else m.tu(so_c, so2)
        dong.append({"truoc": tr2 + " ", "so": so2, "sau": " " + sau2, "y": 626, "at": t2})
        ds.append({"canh": so_c, "chuoi": so2, "o_goc": f"canh[{ci}].chu_man_hinh[{g2i}].noi_dung", "so_chay": False, "xuat_hien": t2})
    sc = {"scene": "hk-so", "says": c["ma_nhip"], "tren": tr and tr["noi_dung"], "duoi": du and du["noi_dung"],
          "so": {"chuoi": so, "at": ta, "y": 296, "size": 236}, "nhan": nhan, "dong": dong, "zoom": 1.0}
    return sc, ds


def canh_hoi(c, ci, m, kb):
    so_c = c["so_thu_tu"]
    _, tr = chu(c, "tren")
    _, du = chu(c, "duoi")
    the, ds = [], []
    k = 0
    while True:
        gi, g = chu(c, "giua", k)
        if not g:
            break
        truoc, so, sau = tach_so(g["noi_dung"])
        lan = 2 if (m.tu(so_c, so, 2) is not None) else 1
        t = kip_dung_yen((m.tu(so_c, so, lan) or m.tu(so_c, so) or m.c(so_c)["bat_dau"] + 2) - 0.15, m.c(so_c))
        the.append({"nhan": truoc, "so": so, "don_vi": sau, "at": t, "chay": True})
        ds.append({"canh": so_c, "chuoi": so, "o_goc": f"canh[{ci}].chu_man_hinh[{gi}].noi_dung", "so_chay": True, "xuat_hien": t})
        k += 1
    if the:
        the[-1]["hl"] = True
    sc = {"scene": "hk-hoi", "says": c["ma_nhip"], "hoi": tr["noi_dung"], "the": the, "theY": 470,
          "duoi": du and du["noi_dung"], "zoom": 1.0}
    return sc, ds


def canh_host(c, ci, m, kb, zoom):
    _, tr = chu(c, "tren")
    _, gi = chu(c, "giua")
    _, du = chu(c, "duoi")
    sc = {"scene": "hk-host", "says": c["ma_nhip"], "tren": (tr or gi or {}).get("noi_dung"), "trenGiua": not tr and bool(gi),
          "duoi": du and du["noi_dung"], "zoom": zoom}
    return sc, []


def ngam(v, sau=False):
    """Khóa của các mục lồng bên trong thêm dấu _ (máy kiểm tham số của wallstreet bỏ qua các khóa này)."""
    if isinstance(v, list):
        return [ngam(x, True) for x in v]
    if isinstance(v, dict):
        return {(("_" + k) if sau else k): ngam(x, True) for k, x in v.items()} if sau else {k: (x if k == "zoom" else ngam(x, True) if isinstance(x, (dict, list)) else x) for k, x in v.items()}
    return v


def dung_phim(kb, ml, m, nen):
    ds_canh, ds_so = [], []
    for ci, c in enumerate(kb["canh"]):
        k = c["kieu_canh"]
        so_c = c["so_thu_tu"]
        if k == "mo_bai_so_lon":
            sc, so = canh_mo_bai(c, ci, m, kb)
        elif k == "bang_gia":
            sc, so = canh_bang_gia(c, ci, m, kb, nen)
        elif k == "nguoi_dan_va_so":
            sc, so = canh_so(c, ci, m, kb)
        elif k == "cau_hoi_va_so":
            sc, so = canh_hoi(c, ci, m, kb)
        elif k == "goc_nhin_xuong":
            cum = m.c(so_c)["cum"]
            sc, so = canh_host(c, ci, m, kb, [{"at": f"@{cum[len(cum) // 2]['id']}", "s": 1.16}])
        else:   # ket_logo và kiểu cảnh chưa có trong bảng: người dẫn + nhãn
            sc, so = canh_host(c, ci, m, kb, 1.08)
        if ci + 1 < len(kb["canh"]):
            sc["until"] = "@" + m.beat_dau(kb["canh"][ci + 1]["so_thu_tu"])
        ds_canh.append(sc)
        ds_so += so
    # giờ kết thúc mỗi cảnh (để kiểm số đứng yên)
    ket = {}
    for i, c in enumerate(ml["canh"]):
        ket[c["so_thu_tu"]] = ml["canh"][i + 1]["bat_dau"] if i + 1 < len(ml["canh"]) else ml["thoi_luong_video"]
    for s in ds_so:
        s["xuat_hien"] = round(s["xuat_hien"], 3)
        s["dung_yen_tu"] = round(s["xuat_hien"] + (CHAY_GIAY if s["so_chay"] else 0.28), 3)
        s["ket_thuc"] = round(ket[s["canh"]], 3)
    return ds_canh, ds_so


FILM = """// SINH TỰ ĐỘNG bởi bo-dung/wallstreet/dung.py – không sửa tay.
window.ready=(async()=>{
const F=await FB.init({counts:['assets/clips/counts.json'],fonts:KIT.FONTS,subMax:999});
const K=await KIT.use(F);
await KIT_VERT.use(K,{skin:'dark',pattern:'gold',brand:'',
 host:{name:'host',fps:%(fps)d,w:1080,h:%(h)d,cx:540,faceY:%(face)d,bright:1.04}});
KIT_VPRO.theme({accent:'#e3b341',bg:'assets/img/xuong.jpg'});
await K.film(%(list)s);
return K.go();
})();
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu-muc", required=True)
    ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--chi-anh", help="chỉ xuất ảnh ở các giây này (xem thử), không xuất video")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    tm = Path(a.thu_muc).resolve()
    kb = json.loads((tm / "kich-ban.json").read_text(encoding="utf-8"))
    ml = json.loads((tm / "moc-loi.json").read_text(encoding="utf-8"))
    nd = json.loads((tm / "nguoi-dan.json").read_text(encoding="utf-8"))
    clip = tm / (nd.get("file_clip") or "nguoi-dan.mp4")
    if not WS.exists():
        raise SystemExit(f"THIẾU: chưa cài skill wallstreet-explainer ở {WS}")

    phim = tm / "dung-wallstreet"
    if phim.exists():
        # "fonts" là liên kết tới fonts-kit/ hoặc fonts/: tạo lại mỗi lần, để thêm fonts-kit/ sau vẫn nhận
        for x in ["index.html", "film.js", "timeline.json", "lib", "hk-fonts", "huyk.css", "huyk.js", "fonts"]:
            p = phim / x
            shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink(missing_ok=True)
    (phim / "assets/clips/host").mkdir(parents=True, exist_ok=True)
    (phim / "assets/img").mkdir(parents=True, exist_ok=True)
    (phim / "assets/cut/host").mkdir(parents=True, exist_ok=True)
    (phim / "assets/cut/host/box.json").write_text("null")        # không tách nền người dẫn (tránh lỗi 404 box.json)
    (phim / "lib").mkdir()
    for f in list((WS / "kit").glob("*.js")) + list((WS / "kit").glob("*.css")) + [WS / "scripts" / x for x in ("film_base.js", "moves.js", "stage25d.js")]:
        shutil.copy(f, phim / "lib" / f.name)
    if not (phim / "assets/kit").exists() and (WS / "kit/assets").exists():
        shutil.copytree(WS / "kit/assets", phim / "assets/kit")
    shutil.copytree(DAY / "fonts", phim / "hk-fonts")
    shutil.copy(DAY / "huyk.css", phim)
    shutil.copy(DAY / "huyk.js", phim)
    fonts = phim / "fonts"
    if not fonts.exists():
        fonts.symlink_to(DAY / "fonts-kit") if (DAY / "fonts-kit").exists() else fonts.symlink_to(DAY / "fonts")

    # khung hình người dẫn (cắt dọc 1080×1574), làm một lần
    host = phim / "assets/clips/host"
    if not any(host.iterdir()):
        chay(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", f"fps={FPS},crop=1080:{CAT_H}:0:0", "-q:v", "2",
              str(host / "%04d.jpg")])
    n = len(list(host.glob("*.jpg")))
    (phim / "assets/clips/counts.json").write_text(json.dumps({"host": n}))
    nen = phim / "assets/img/xuong.jpg"
    if not nen.exists():
        chay(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(clip), "-frames:v", "1", "-vf", f"crop=1080:{CAT_H}:0:0", str(nen)])

    m = Moc(ml)
    (phim / "timeline.json").write_text(json.dumps(timeline(m, ml["thoi_luong_video"]), ensure_ascii=False))
    ds, so = dung_phim(kb, ml, m, "assets/img/xuong.jpg")
    (phim / "film.js").write_text(FILM % {"fps": FPS, "h": CAT_H, "face": FACE_Y,
                                          "list": json.dumps([ngam(x) for x in ds], ensure_ascii=False, indent=1)}, encoding="utf-8")
    idx = (phim / "lib/../index.html")
    html = ('<!doctype html><html lang="vi"><head><meta charset="UTF-8"><title>film</title>'
            '<link rel="stylesheet" href="lib/kit.css"><link rel="stylesheet" href="lib/vert.css"><link rel="stylesheet" href="lib/vpro.css">'
            '<link rel="stylesheet" href="film.css"><link rel="stylesheet" href="huyk.css"></head><body><main id="stage"></main>'
            '<script>window.STAGE={w:1080,h:1920}</script><script src="lib/stage25d.js"></script><script src="lib/film_base.js"></script>'
            '<script src="lib/moves.js"></script><script src="lib/kit.js"></script><script src="lib/vert.js"></script>'
            '<script src="lib/vpro.js"></script><script src="huyk.js"></script><script src="film.js"></script></body></html>')
    idx.write_text(html, encoding="utf-8")
    shutil.copy(WS / "starter-v/film.css", phim / "film.css")
    (tm / "so-tren-man-hinh.json").write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding="utf-8")

    render = WS / "scripts/render.mjs"
    if a.chi_anh:
        chay(["node", str(render), "--dir", str(phim), "--stills", a.chi_anh])
        print("ẢNH:", phim / "out")
        return
    chay(["node", str(render), "--dir", str(phim), "--video", "--h", str(a.h), "--workers", str(a.workers)])
    hinh = phim / "out" / f"visual_{a.h}.mp4"
    dai = ml["thoi_luong_video"]
    # ghép tiếng gốc của người dẫn; phần kéo dài cuối là im lặng
    chay(["ffmpeg", "-v", "error", "-y", "-i", str(hinh), "-i", str(clip), "-map", "0:v", "-map", "1:a",
          "-c:v", "copy", "-af", "apad", "-t", f"{dai:.3f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
          str(tm / "video.mp4")])
    print("KET_QUA=da_dung", tm / "video.mp4")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"LỖI BỘ DỰNG: {e}", file=sys.stderr)
        sys.exit(2)
