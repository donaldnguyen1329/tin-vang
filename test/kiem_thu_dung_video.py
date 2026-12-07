#!/usr/bin/env python3
"""Kiểm thử dung_video.py (bước 5a): ghép bài đọc, khớp mốc từ .srt, thiếu .srt, cảnh khác look, phiếu sai.
Không gọi HeyGen. Dùng clip giả (FFmpeg tạo) và clip mẫu test/nguoi-dan-mau.mp4 nếu có.
Chạy từ thư mục gốc repo:  .venv/bin/python test/kiem_thu_dung_video.py"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import os
os.environ["TINVANG_TAI_KHOAN"] = str(Path(__file__).resolve().parent / "tai-khoan-thu.yaml")  # tài khoản giả, không dùng tài khoản thật

import yaml

GOC = Path(__file__).resolve().parent.parent
SC = GOC / ".claude/skills/5a-dung-video/dung_video.py"
KB_MAU = GOC / "examples/ngay-mau/kich-ban.json"
CLIP_MAU = GOC / "test/nguoi-dan-mau.mp4"
sys.path.insert(0, str(GOC / ".claude/skills/5a-dung-video"))
import dung_video as dv  # noqa: E402

ds = []
TMP = Path(tempfile.mkdtemp(prefix="kt5a-"))


def bao(ten, ok, chi_tiet=""):
    print(f"{"ĐẠT " if ok else "HỎNG"} | {ten}" + (f"\n       {chi_tiet}" if not ok and chi_tiet else ""))
    ds.append(bool(ok))


def thu_muc(ten, sua_kb=None):
    t = TMP / ten
    t.mkdir()
    kb = json.loads(KB_MAU.read_text(encoding="utf-8"))
    if sua_kb:
        sua_kb(kb)
    (t / "kich-ban.json").write_text(json.dumps(kb, ensure_ascii=False), encoding="utf-8")
    return t


def chay(*args):
    r = subprocess.run([sys.executable, str(SC), *map(str, args)], capture_output=True, text=True, cwd=GOC)
    return r.returncode, r.stdout + r.stderr


def phieu(t):
    p = t / "nguoi-dan.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def clip_gia(p, giay, w=90, h=160):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=gray:s={w}x{h}:d={giay}",
                    "-f", "lavfi", "-i", f"sine=frequency=300:duration={giay}", "-shortest",
                    "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(p)], check=True)


def ghi_srt(p, cues):
    def g(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    p.write_text("\n\n".join(f"{i}\n{g(a)} --> {g(b)}\n{x}" for i, (a, b, x) in enumerate(cues, 1)) + "\n", encoding="utf-8")


def cues_theo_canh(kb, bat_dau=0.5, toc=4.5, nghi=0.5):
    """Mỗi cảnh = 1 cue (thời gian theo âm tiết), trả (cues, mốc mong đợi)."""
    cues, moc, t = [], [], bat_dau
    for c in kb["canh"]:
        d = len(dv.chu_tron(c["loi_doc"])) / toc
        cues.append((t, t + d, c["loi_doc"]))
        moc.append((t, t + d))
        t += d + nghi
    return cues, moc, t


# --- 1. chuan-bi ---
t = thu_muc("chuan-bi")
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
kb = json.loads((t / "kich-ban.json").read_text(encoding="utf-8"))
bai = (t / "bai-doc.txt").read_text(encoding="utf-8") if (t / "bai-doc.txt").exists() else ""
bao("chuẩn bị ngày mẫu: sẵn sàng, bai-doc.txt = các loi_doc ghép bằng dấu cách", ma == 0 and "KET_QUA=san_sang" in out
    and bai == " ".join(c["loi_doc"] for c in kb["canh"]), out)
gui = json.loads(re.search(r"GUI_HEYGEN=(.*)", out).group(1)) if "GUI_HEYGEN=" in out else {}
st = dv.doc_settings()
bao("thông số gửi HeyGen lấy từ settings (look, giọng), khung 9:16, xin .srt, tiêu đề có mã",
    gui.get("avatarId") == st["video"]["heygen"]["avatar_look_id"] and gui.get("voiceId") == st["video"]["heygen"]["giong_doc_id"]
    and gui.get("aspectRatio") == "9:16" and gui.get("caption") == {"file_format": "srt"}
    and gui.get("title") == f"Tin Vàng {kb['ngay']} {kb['ma_lan_chay']}", str(gui))

t = thu_muc("khong-viet", lambda k: k.update(ket_qua="khong_viet"))
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
bao("kịch bản khong_viet → phiếu khong_dung, không tạo bài đọc", ma == 1 and phieu(t)["ket_qua"] == "khong_dung"
    and not (t / "bai-doc.txt").exists(), out)

t = thu_muc("con-so", lambda k: k["canh"][1].update(loi_doc=k["canh"][1]["loi_doc"] + " 137,5"))
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
bao("lời đọc còn chữ số → khong_dung", ma == 1 and "chữ số" in phieu(t)["dong_trang_thai"], out)

t = thu_muc("ky-hieu", lambda k: k["canh"][2].update(loi_doc=k["canh"][2]["loi_doc"] + " (USD/oz)"))
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
bao("lời đọc còn ký hiệu ( / ) → khong_dung", ma == 1 and "ký hiệu" in phieu(t)["dong_trang_thai"], out)

tk2 = yaml.safe_load((GOC / "test/tai-khoan-thu.yaml").read_text(encoding="utf-8"))
tk2["video"]["tu_lieu"]["nguoi_dan_xuong"] = "look_khac_123"
p_st2 = TMP / "settings-look-khac" / "settings.yaml"; p_st2.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(GOC / "config/settings.yaml", p_st2)
(p_st2.parent / "tai-khoan.yaml").write_text(yaml.safe_dump(tk2, allow_unicode=True), encoding="utf-8")
os.environ.pop("TINVANG_TAI_KHOAN")
t = thu_muc("look-khac")
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json", "--settings", p_st2)
bao("cảnh góc nhìn dùng look khác → khong_dung, báo phải sửa skill", ma == 1 and "người dẫn khác nhau" in phieu(t)["dong_trang_thai"], out)

tk3 = yaml.safe_load((GOC / "test/tai-khoan-thu.yaml").read_text(encoding="utf-8"))
tk3["video"]["heygen"]["giong_doc_id"] = "CHƯA CÓ"
p_st3 = TMP / "settings-thieu-id" / "settings.yaml"; p_st3.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(GOC / "config/settings.yaml", p_st3)
(p_st3.parent / "tai-khoan.yaml").write_text(yaml.safe_dump(tk3, allow_unicode=True), encoding="utf-8")
t = thu_muc("thieu-id")
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json", "--settings", p_st3)
os.environ["TINVANG_TAI_KHOAN"] = str(GOC / "test/tai-khoan-thu.yaml")
bao("settings thiếu ID giọng → khong_dung 'settings thiếu ID HeyGen'", ma == 1 and "thiếu ID HeyGen" in phieu(t)["dong_trang_thai"], out)

# --- 2. moc-canh theo .srt ---
t = thu_muc("srt")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
kb = json.loads((t / "kich-ban.json").read_text(encoding="utf-8"))
cues, moc_mong, het = cues_theo_canh(kb)
ghi_srt(t / "nguoi-dan.srt", cues)
clip_gia(t / "nguoi-dan.mp4", round(het + 0.5, 1))
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "https://app.heygen.com/videos/abc", "--xem", "5=dat")
p = phieu(t)
lech = max(abs(c["bat_dau_giay"] - a) + abs(c["ket_thuc_giay"] - b) for c, (a, b) in zip(p["canh"], moc_mong)) if p else 99
bao("có .srt: mốc theo_phu_de, đúng từng cảnh (lệch ≤ 0,02 giây)", ma == 0 and p["ket_qua"] == "da_dung"
    and all(c["cach_tinh"] == "theo_phu_de" for c in p["canh"]) and lech <= 0.02, out)
bao("phiếu ghi link HeyGen, file .srt, tốc độ đọc thật, tu_kiem đủ 6 câu",
    p["heygen"]["video_id"] == "abc" and p["file_phu_de_srt"] == "nguoi-dan.srt" and p["toc_do_doc_thuc"]
    and [x["cau"] for x in p["tu_kiem"]] == [1, 2, 3, 4, 5, 6], json.dumps(p, ensure_ascii=False)[:400])
bao("clip giả 90x160 đúng khung 9:16", next(x for x in p["tu_kiem"] if x["cau"] == 2)["dat"] is True)

# .srt thiếu cảnh cuối → coi như bị cắt
t = thu_muc("srt-cut")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
ghi_srt(t / "nguoi-dan.srt", cues[:-1] + [(cues[-1][0], cues[-1][1], " ".join(cues[-1][2].split()[:-2]))])
clip_gia(t / "nguoi-dan.mp4", round(het + 0.5, 1))
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "x", "--xem", "5=dat")
bao("chữ cuối .srt không phải chữ cuối bài đọc → khong_dung (clip có thể bị cắt)", ma == 1 and phieu(t)["ket_qua"] == "khong_dung", out)

# .srt lời khác hẳn → bỏ .srt; clip giả không có khoảng lặng → ước tính
t = thu_muc("srt-khac")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
ghi_srt(t / "nguoi-dan.srt", [(0.5, 5, "xin chào các bạn đây là một bài khác hẳn"), (5, 10, "không liên quan gì tới bản tin")])
clip_gia(t / "nguoi-dan.mp4", 50)
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "x", "--xem", "5=dat")
p = phieu(t)
bao(".srt không khớp + không có khoảng lặng → mốc uoc_tinh, ghi can_duyet", ma == 0
    and all(c["cach_tinh"] == "uoc_tinh" for c in p["canh"]) and any("khớp" in x for x in p["can_duyet"]), out)

# sai khung
t = thu_muc("sai-khung")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
clip_gia(t / "nguoi-dan.mp4", 50, 160, 90)
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "x", "--xem", "5=dat")
bao("clip ngang 16:9 → khong_dung", ma == 1 and "khung" in phieu(t)["dong_trang_thai"], out)

# bài đọc bị sửa sau khi chuẩn bị
t = thu_muc("bai-doc-sua")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
(t / "bai-doc.txt").write_text("lời khác", encoding="utf-8")
clip_gia(t / "nguoi-dan.mp4", 50)
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "x", "--xem", "5=dat")
bao("bai-doc.txt không khớp loi_doc → khong_dung", ma == 1 and "bai-doc" in phieu(t)["dong_trang_thai"], out)

# chưa xem khung → câu 5 null, Claude được nhắc
t = thu_muc("chua-xem")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
clip_gia(t / "nguoi-dan.mp4", 50)
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "x")
c5 = next(x for x in phieu(t)["tu_kiem"] if x["cau"] == 5)
bao("không --xem: câu 5 để null, nhắc Claude xem ảnh kiem/nguoi-dan-giua.png", ma == 0 and c5["dat"] is None
    and "CLAUDE XEM" in out and (t / "kiem/nguoi-dan-giua.png").exists(), out)

# đã có clip → không gọi HeyGen lại
ma, out = chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
bao("đã có clip của chính lần chạy → KET_QUA=da_co_clip", ma == 0 and "KET_QUA=da_co_clip" in out, out)

# không tải được clip
t = thu_muc("khong-tai")
chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "abc", "--link", "x", "--link-tai", "https://files/abc.mp4")
p = phieu(t)
bao("không có clip trên máy → da_dung kèm link tải, mốc ước tính, can_duyet", ma == 0 and p["ket_qua"] == "da_dung"
    and p["heygen"]["link_tai"] and p["file_clip"] is None and p["can_duyet"], out)

# ghi-loi
t = thu_muc("ghi-loi")
ma, out = chay("ghi-loi", "--kich-ban", t / "kich-ban.json", "--ly-do", "HeyGen hết lượt")
bao("ghi-loi → phiếu khong_dung đúng mẫu, lý do ở dòng trạng thái", ma == 1 and phieu(t)["dong_trang_thai"] == "Không dựng · HeyGen hết lượt", out)

# --- 3. phiếu mẫu, phiếu sai ---
schema = json.loads((GOC / "schemas/nguoi-dan.schema.json").read_text(encoding="utf-8"))
mau = json.loads((GOC / "examples/ngay-mau/nguoi-dan.json").read_text(encoding="utf-8"))
v = dv._Validator(schema)
bao("examples/ngay-mau/nguoi-dan.json đúng mẫu", not list(v.iter_errors(mau)))
for ten, sua in [("thiếu ô canh", lambda p: p.pop("canh")),
                 ("cach_tinh lạ", lambda p: p["canh"][0].update(cach_tinh="doan")),
                 ("da_dung mà không có cảnh", lambda p: p.update(canh=[])),
                 ("ô thừa", lambda p: p.update(ghi_chu="x"))]:
    x = json.loads(json.dumps(mau)); sua(x)
    bao(f"phiếu sai ({ten}) bị bắt", bool(list(v.iter_errors(x))))

# --- 4. clip mẫu thật (nếu có trên máy) ---
if CLIP_MAU.exists():
    t = thu_muc("clip-mau")
    chay("chuan-bi", "--kich-ban", t / "kich-ban.json")
    (t / "nguoi-dan.mp4").symlink_to(CLIP_MAU)
    ma, out = chay("moc-canh", "--kich-ban", t / "kich-ban.json", "--video-id", "0000000000000000000000000000a001",
                   "--link", "https://app.heygen.com/videos/0000000000000000000000000000a001", "--xem", "5=dat")
    p = phieu(t)
    do_tay = [(0.28, 6.22), (6.73, 19.81), (20.31, 29.03), (29.49, 40.53), (41.07, 49.26), (49.56, 51.2)]
    lech = max(max(abs(c["bat_dau_giay"] - a), abs(c["ket_thuc_giay"] - b)) for c, (a, b) in zip(p["canh"], do_tay))
    bao("clip mẫu 06-12 (không .srt): mốc theo khoảng lặng khớp số đo tay (lệch ≤ 0,1 giây)", ma == 0
        and all(c["cach_tinh"] == "theo_khoang_lang" for c in p["canh"]) and lech <= 0.1, out)
else:
    print("BỎ QUA | clip mẫu test/nguoi-dan-mau.mp4 không có trên máy")

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{sum(ds)}/{len(ds)} đạt")
sys.exit(0 if all(ds) else 1)
