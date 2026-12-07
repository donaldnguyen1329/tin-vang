#!/usr/bin/env python3
"""Kiểm thử hau_ki.py (bước 5b, phần chung): dòng thời gian lời (srt, khoảng lặng, ước tính),
kiểm số (đúng, sai định dạng, số chạy, thiếu ô gốc), video sai, phiếu sai. Không chạy bộ dựng (dựng thật
trên clip mẫu là bước riêng, xem SKILL 5b). Clip giả do FFmpeg tạo; clip mẫu test/nguoi-dan-mau.mp4 nếu có.
Chạy từ thư mục gốc repo:  .venv/bin/python test/kiem_thu_hau_ki.py"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
import os
os.environ["TINVANG_TAI_KHOAN"] = str(Path(__file__).resolve().parent / "tai-khoan-thu.yaml")  # tài khoản giả, không dùng tài khoản thật

GOC = Path(__file__).resolve().parent.parent
HK = GOC / ".claude/skills/5b-hau-ki/hau_ki.py"
KB_MAU = GOC / "examples/ngay-mau/kich-ban.json"
ND_MAU = GOC / "examples/ngay-mau/nguoi-dan.json"
CLIP_MAU = GOC / "test/nguoi-dan-mau.mp4"
sys.path.insert(0, str(GOC / ".claude/skills/5b-hau-ki"))
import hau_ki  # noqa: E402

ds = []
TMP = Path(tempfile.mkdtemp(prefix="kt5b-"))


def bao(ten, ok, chi_tiet=""):
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | {ten}" + (f"\n       {chi_tiet[-600:]}" if not ok and chi_tiet else ""))
    ds.append(bool(ok))


def chay(*args):
    r = subprocess.run([sys.executable, str(HK), *map(str, args)], capture_output=True, text=True, cwd=GOC)
    return r.returncode, r.stdout + r.stderr


def tao(ten, sua_kb=None, sua_nd=None):
    t = TMP / ten
    t.mkdir()
    kb = json.loads(KB_MAU.read_text(encoding="utf-8"))
    nd = json.loads(ND_MAU.read_text(encoding="utf-8"))
    nd.update(file_phu_de_srt=None)
    for sua, x in ((sua_kb, kb), (sua_nd, nd)):
        if sua:
            sua(x)
    (t / "kich-ban.json").write_text(json.dumps(kb, ensure_ascii=False), encoding="utf-8")
    (t / "nguoi-dan.json").write_text(json.dumps(nd, ensure_ascii=False), encoding="utf-8")
    return t, kb


def clip_gia(p, giay, w=90, h=160, tieng=True):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=gray:s={w}x{h}:d={giay}"]
    if tieng:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency=300:duration={giay}", "-shortest", "-c:a", "aac"]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "ultrafast", str(p)], check=True)


def ghi_srt(p, cues):
    def g(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    p.write_text("\n\n".join(f"{i}\n{g(a)} --> {g(b)}\n{x}" for i, (a, b, x) in enumerate(cues, 1)) + "\n", encoding="utf-8")


def doc(t, ten):
    p = t / ten
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


# --- 1. moc-loi ---
t, kb = tao("srt")
cues, mong, tg = [], [], 0.4
for c in kb["canh"]:
    d = len(c["loi_doc"].split()) / 4.5
    cues.append((tg, tg + d, c["loi_doc"]))
    mong.append((tg, tg + d))
    tg += d + 0.5
ghi_srt(t / "nguoi-dan.srt", cues)
json.loads((t / "nguoi-dan.json").read_text())
nd = doc(t, "nguoi-dan.json"); nd["file_phu_de_srt"] = "nguoi-dan.srt"
(t / "nguoi-dan.json").write_text(json.dumps(nd, ensure_ascii=False), encoding="utf-8")
clip_gia(t / "nguoi-dan.mp4", round(tg + 1, 1))
ma, out = chay("moc-loi", "--thu-muc", t)
ml = doc(t, "moc-loi.json")
lech = max(abs(c["bat_dau"] - a) + abs(c["ket_thuc"] - b) for c, (a, b) in zip(ml["canh"], mong)) if ml else 99
bao("có .srt: cach_tinh_moc theo_phu_de, cảnh khớp phụ đề (lệch ≤ 0,05 giây)", ma == 0 and ml["cach_tinh_moc"] == "theo_phu_de" and lech <= 0.05, out)
cum_ok = all(len(x["text"]) <= hau_ki.DOC_TOI_DA or len(x["text"].split()) == 1 for c in ml["canh"] for x in c["cum"])
bao("cụm phụ đề ≤ 34 ký tự, hiện chữ số (từ loi_hien_thi)", cum_ok and any("137,5" in x["text"] for c in ml["canh"] for x in c["cum"]))
tang = all(c["cum"][i]["ket_thuc"] <= c["cum"][i + 1]["bat_dau"] + 1e-6 for c in ml["canh"] for i in range(len(c["cum"]) - 1))
bao("giờ các cụm phụ đề tăng dần, không chồng nhau", tang)
bao("lời cuối cách cuối clip ≥ 0,4 giây → không kéo dài cảnh kết", ml["keo_dai_cuoi_giay"] == 0)

t, kb = tao("uoc-tinh")
clip_gia(t / "nguoi-dan.mp4", 52)
ma, out = chay("moc-loi", "--thu-muc", t)
ml = doc(t, "moc-loi.json")
bao("không .srt, tiếng liền (không khoảng lặng) → uoc_tinh, ghi can_duyet, kéo dài cảnh kết",
    ma == 0 and ml["cach_tinh_moc"] == "uoc_tinh" and ml["can_duyet"] and ml["keo_dai_cuoi_giay"] == 1.0, out)

t, kb = tao("nd-loi", sua_nd=lambda n: n.update(ket_qua="khong_dung", dong_trang_thai="Không dựng · HeyGen hết lượt"))
ma, out = chay("moc-loi", "--thu-muc", t)
bao("nguoi-dan.json khong_dung → video.json khong_dung, không dựng", ma == 1 and doc(t, "video.json")["ket_qua"] == "khong_dung", out)

t, kb = tao("kb-loi", sua_kb=lambda k: k.update(ket_qua="khong_viet"))
ma, out = chay("moc-loi", "--thu-muc", t)
bao("kich-ban.json khong_viet → video.json khong_dung", ma == 1 and doc(t, "video.json")["ket_qua"] == "khong_dung", out)

t, kb = tao("khong-clip", sua_nd=lambda n: n["heygen"].update(link_tai=None))
ma, out = chay("moc-loi", "--thu-muc", t)
bao("không có clip, không có link tải → khong_dung 'không có clip'", ma == 1 and "không có clip" in doc(t, "video.json")["dong_trang_thai"], out)

if CLIP_MAU.exists():
    t, kb = tao("clip-mau")
    (t / "nguoi-dan.mp4").symlink_to(CLIP_MAU)
    ma, out = chay("moc-loi", "--thu-muc", t)
    ml = doc(t, "moc-loi.json")
    do_tay = [(0.28, 6.22), (6.73, 19.81), (20.31, 29.03), (29.49, 40.53), (41.07, 49.26), (49.56, 51.2)]
    lech = max(max(abs(c["bat_dau"] - a), abs(c["ket_thuc"] - b)) for c, (a, b) in zip(ml["canh"], do_tay))
    bao("clip mẫu 06-12: theo_khoang_lang, 6 cảnh khớp số đo tay (≤ 0,1 giây), kéo dài cảnh kết 1 giây",
        ma == 0 and ml["cach_tinh_moc"] == "theo_khoang_lang" and lech <= 0.1 and ml["keo_dai_cuoi_giay"] == 1.0, out)
else:
    print("BỎ QUA | clip mẫu test/nguoi-dan-mau.mp4 không có trên máy")

# --- 2. kiem ---
t0, kb = tao("kiem-goc")
clip_gia(t0 / "nguoi-dan.mp4", 52)
chay("moc-loi", "--thu-muc", t0)
SO_DUNG = [
    {"canh": 1, "chuoi": "20,72", "o_goc": "canh[0].chu_man_hinh[1].noi_dung", "so_chay": True, "xuat_hien": 3.8, "dung_yen_tu": 4.7, "ket_thuc": 6.7},
    {"canh": 2, "chuoi": "137,5", "o_goc": "bang_gia[sjc_mieng].ban_ra", "so_chay": False, "xuat_hien": 7.0, "dung_yen_tu": 7.3, "ket_thuc": 20.3},
    {"canh": 2, "chuoi": "08:33", "o_goc": "bang_gia[sjc_mieng].gio_cap_nhat", "so_chay": False, "xuat_hien": 7.0, "dung_yen_tu": 7.3, "ket_thuc": 20.3},
    {"canh": 3, "chuoi": "3.676,00", "o_goc": "canh[2].chu_man_hinh[1].noi_dung", "so_chay": True, "xuat_hien": 21.0, "dung_yen_tu": 21.9, "ket_thuc": 29.0},
]


def kiem(ten, sua_so=None, video=None, xem=()):
    t = TMP / ten
    shutil.copytree(t0, t)
    so = json.loads(json.dumps(SO_DUNG))
    if sua_so:
        sua_so(so)
    (t / "so-tren-man-hinh.json").write_text(json.dumps(so, ensure_ascii=False), encoding="utf-8")
    clip_gia(t / "video.mp4", *(video or (53,)))
    ma, out = chay("kiem", "--thu-muc", t, *sum((["--xem", x] for x in xem), []))
    return ma, out, doc(t, "video.json")


ma, out, v = kiem("kiem-dung", xem=("2=dat", "3=dat", "5=dat", "6=dat"))
bao("số đúng chuỗi phiếu, số chạy ≤ 1 giây, đứng yên ≥ 1,5 giây → da_dung", ma == 0 and v["ket_qua"] == "da_dung" and all(s["dat"] for s in v["so_tren_man_hinh"]), out)
bao("phiếu video.json đúng mẫu, tu_kiem 6 câu đều đạt, có ảnh cuối mỗi cảnh",
    [x["cau"] for x in v["tu_kiem"]] == [1, 2, 3, 4, 5, 6] and all(x["dat"] for x in v["tu_kiem"]) and len(v["anh_kiem"]) == 6, out)

ma, out, v = kiem("kiem-chua-xem")
bao("không --xem: câu 2, 3, 5, 6 để null và nhắc Claude xem ảnh", ma == 0 and [x["cau"] for x in v["tu_kiem"] if x["dat"] is None] == [2, 3, 5, 6] and "CLAUDE XEM" in out, out)

ma, out, v = kiem("kiem-xem-khong", xem=("6=khong:chữ che cằm người dẫn ở cảnh 3",))
bao("Claude thấy chữ che mặt (--xem 6=khong) → ghi can_duyet", any("che cằm" in x for x in v["can_duyet"]), out)

for ten, sua in [
    ("số khác phiếu (137,6)", lambda s: s[1].update(chuoi="137,6")),
    ("số kiểu Anh (3,676.00)", lambda s: s[3].update(chuoi="3,676.00")),
    ("số chạy 1,3 giây", lambda s: s[0].update(dung_yen_tu=5.1)),
    ("số chỉ đứng yên 1 giây", lambda s: s[0].update(ket_thuc=5.7)),
    ("ô gốc không có trong kịch bản", lambda s: s[1].update(o_goc="bang_gia[vang_tay].ban_ra")),
]:
    ma, out, v = kiem("kiem-" + str(abs(hash(ten))), sua_so=sua)
    bao(f"{ten} → không đạt", ma == 1 and v["ket_qua"] == "khong_dung", out)

ma, out, v = kiem("kiem-ngan", video=(40,))
bao("video ngắn hơn clip người dẫn → không đạt", ma == 1 and "ngắn hơn" in " ".join(v["can_duyet"]), out)
ma, out, v = kiem("kiem-cam", video=(53, 90, 160, False))
bao("video không có tiếng → không đạt", ma == 1 and "không có tiếng" in " ".join(v["can_duyet"]), out)
ma, out, v = kiem("kiem-ngang", video=(53, 160, 90))
bao("video ngang (sai khung 9:16) → không đạt", ma == 1 and "khung" in " ".join(v["can_duyet"]), out)

# --- 3. ghi-loi, phiếu mẫu, phiếu sai ---
t, kb = tao("ghi-loi")
ma, out = chay("ghi-loi", "--thu-muc", t, "--ly-do", "máy thiếu Chromium")
bao("ghi-loi → video.json khong_dung đúng mẫu", ma == 1 and doc(t, "video.json")["dong_trang_thai"] == "Không dựng được · máy thiếu Chromium", out)

schema = json.loads((GOC / "schemas/video.schema.json").read_text(encoding="utf-8"))
mau = json.loads((GOC / "examples/ngay-mau/video.json").read_text(encoding="utf-8"))
va = hau_ki._Validator(schema)
bao("examples/ngay-mau/video.json đúng mẫu", not list(va.iter_errors(mau)))
for ten, sua in [("thiếu so_tren_man_hinh", lambda p: p.pop("so_tren_man_hinh")),
                 ("cach_tinh_moc lạ", lambda p: p.update(cach_tinh_moc="doan")),
                 ("da_dung mà tu_kiem chưa đủ", lambda p: p.update(tu_kiem=p["tu_kiem"][:2])),
                 ("số thiếu ô dat", lambda p: p["so_tren_man_hinh"][0].pop("dat"))]:
    x = json.loads(json.dumps(mau)); sua(x)
    bao(f"phiếu sai ({ten}) bị bắt", bool(list(va.iter_errors(x))))

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{sum(ds)}/{len(ds)} đạt")
sys.exit(0 if all(ds) else 1)
