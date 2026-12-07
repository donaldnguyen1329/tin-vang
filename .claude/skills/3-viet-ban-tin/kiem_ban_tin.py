#!/usr/bin/env python3
"""
Bước 3 – kiểm phiếu ban-tin.json bằng code (bảng kiểm câu 1–2 và các phần đo được của câu 3–9).

Kiểm:
  - phiếu đúng mẫu schemas/ban-tin.schema.json; ngày, mã lần chạy khớp data.json
  - mọi đường dẫn so_dung trỏ tới ô có thật trong data.json
  - mọi con số trong title, lời từng nhịp, phương án dự phòng là con số có trong các ô so_dung
    của chính chỗ đó (cộng ngày dd/mm của bản tin và "9999");
    con số trong bang_gia, dong_nguon phải có ở đâu đó trong kiem_tra
  - không có từ, cụm từ cấm (đọc từ references/quy-tac-viet.md)
  - đủ 6 nhịp đúng thứ tự; hook = title; loi_ban_tin = các nhịp ghép lại
  - title đúng công thức và đúng ngày; insight không dùng số của loại giá có cờ biến động
  - câu góc nhìn HuyK: 1 câu, không con số
  - không đọc tỷ giá; không nhắc loại giá bị bỏ; bang_gia đủ các loại đạt kiểm tra (trừ tỷ giá)
  - độ dài lời đọc (chỉ cảnh báo)

Cách chạy (từ thư mục gốc repo):
  python3 .claude/skills/3-viet-ban-tin/kiem_ban_tin.py --ban-tin <thu_muc>/ban-tin.json --data <thu_muc>/data.json

Mã thoát: 0 = đạt, 1 = không đạt (in danh sách lỗi), 2 = lỗi của chính script.
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

try:
    import jsonschema
except ImportError as e:  # pragma: no cover
    print(f"THIẾU THƯ VIỆN: {e}. Cài: pip install jsonschema", file=sys.stderr)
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

THU_TU_NHIP = ["hook", "gia_hien_tai", "the_gioi_chenh_lech", "insight", "goc_nhin_huyk", "ket"]
# Chỉ lưu ý, không chặn. Video 45–90 giây tùy nội dung (chốt 04-12, phiên skill 4);
# thời lượng thật do bước 4 đo theo âm tiết đọc.
DO_DAI_AM_TIET = (150, 280)
RE_SO = re.compile(r"\d+(?:[.,]\d+)*")
RE_BUOC = re.compile(r"([a-z0-9_]+)(?:\[([a-z0-9_]+)\])?")


# ---------------------------------------------------------------------------

def doc_tu_cam(duong_dan):
    """Lấy các cụm trong ngoặc kép ở mục 'Từ và cụm từ cấm' của quy-tac-viet.md.
    Dòng 'Dùng có điều kiện' trả riêng (chỉ cảnh báo)."""
    cam, dieu_kien, trong_muc = [], [], False
    for dong in Path(duong_dan).read_text(encoding="utf-8").splitlines():
        if dong.startswith("## "):
            trong_muc = dong.strip() == "## Từ và cụm từ cấm"
            continue
        if not trong_muc or not dong.lstrip().startswith("- "):
            continue
        cum = re.findall(r'"([^"]+)"', dong)
        (dieu_kien if "Dùng có điều kiện" in dong else cam).extend(cum)
    return cam, dieu_kien


def lay_o(data, duong_dan):
    """Đi theo đường dẫn 'kiem_tra.gia[sjc_mieng].hien_thi.ban_ra'. Trả (giá trị, lỗi)."""
    cur = data
    for phan in duong_dan.split("."):
        m = RE_BUOC.fullmatch(phan)
        if not m or not isinstance(cur, dict) or m.group(1) not in cur:
            return None, f"không có ô '{phan}'"
        cur = cur[m.group(1)]
        khoa = m.group(2)
        if khoa is not None:
            if not isinstance(cur, list):
                return None, f"'{m.group(1)}' không phải danh sách"
            if khoa.isdigit():
                i = int(khoa)
                if i >= len(cur):
                    return None, f"'{m.group(1)}[{khoa}]' vượt số phần tử"
                cur = cur[i]
            else:
                tim = [x for x in cur if isinstance(x, dict) and x.get("ma") == khoa]
                if not tim:
                    return None, f"không có '{m.group(1)}[{khoa}]'"
                cur = tim[0]
    return cur, None


def cac_so(text):
    return RE_SO.findall(text or "")


def tat_ca_chu(x):
    """Mọi chuỗi và số nằm trong x (đệ quy)."""
    if isinstance(x, dict):
        for v in x.values():
            yield from tat_ca_chu(v)
    elif isinstance(x, list):
        for v in x:
            yield from tat_ca_chu(v)
    elif isinstance(x, (str, int, float)) and not isinstance(x, bool):
        yield str(x)


def chuan(s):
    return re.sub(r"\s+", " ", (s or "").strip()).rstrip(".")


# ---------------------------------------------------------------------------

def kiem(bt, data, schema, tu_cam, tu_dieu_kien):
    loi, canh_bao = [], []

    for e in sorted(_Validator(schema).iter_errors(bt), key=lambda e: list(e.path))[:10]:
        loi.append(f"Sai mẫu tại {'/'.join(str(x) for x in e.path) or '(gốc)'}: {e.message}")
    if loi:
        return loi, canh_bao

    if bt["ngay"] != data.get("ngay") or bt["ma_lan_chay"] != data.get("ma_lan_chay"):
        loi.append("ngay / ma_lan_chay không khớp data.json.")
    kt = data.get("kiem_tra") or {}
    if bt["ket_qua"] == "khong_viet":
        if kt.get("ket_luan") == "dat":
            loi.append("Bước 2 đã đạt mà bước 3 ghi khong_viet.")
        return loi, canh_bao
    if kt.get("ket_luan") != "dat":
        loi.append("Bước 2 chưa đạt mà bước 3 vẫn viết bản tin.")
        return loi, canh_bao

    gia = {g["ma"]: g for g in kt.get("gia", [])}
    d = date.fromisoformat(bt["ngay"])
    so_ngay = {f"{d.day:02d}", f"{d.month:02d}", str(d.day), str(d.month), "9999"}
    so_kiem_tra = set()
    for s in tat_ca_chu(kt):
        so_kiem_tra.update(cac_so(s))

    def so_cho_phep(duong_dan_list, noi):
        cho = set(so_ngay)
        for p in duong_dan_list:
            v, e = lay_o(data, p)
            if e:
                loi.append(f"{noi}: so_dung '{p}' – {e}.")
                continue
            if v is None:
                loi.append(f"{noi}: so_dung '{p}' trỏ tới ô trống (null).")
                continue
            for s in tat_ca_chu(v):
                cho.update(cac_so(s))
        return cho

    def kiem_so(text, cho, noi):
        la = [t for t in cac_so(text) if t not in cho]
        if la:
            loi.append(f"{noi}: con số {', '.join(dict.fromkeys(la))} không có trong các ô so_dung.")

    # Title + insight
    ins = bt["insight"]
    cho_ins = so_cho_phep(ins["so_dung"], "insight")
    dd_mm = f"{d.day:02d}/{d.month:02d}"
    if not bt["title"].startswith(f"Giá vàng hôm nay sáng {dd_mm}: "):
        loi.append(f"Title phải bắt đầu bằng 'Giá vàng hôm nay sáng {dd_mm}: '.")
    kiem_so(bt["title"], cho_ins, "title")
    for p in ins["so_dung"]:
        m = re.match(r"kiem_tra\.gia\[([a-z0-9_]+)\]", p)
        if m and gia.get(m.group(1), {}).get("canh_bao_bien_dong"):
            loi.append(f"Insight dùng số của {gia[m.group(1)]['ten_hien_thi']} đang có cờ biến động.")
    for i, pa in enumerate(bt["phuong_an_du_phong"], 1):
        cho = so_cho_phep(pa["so_dung"], f"phương án dự phòng {i}")
        kiem_so(pa["title"], cho, f"phương án dự phòng {i} – title")
        kiem_so(pa["cau_hoi_nhip_4"], cho, f"phương án dự phòng {i} – câu hỏi")

    # Nhịp
    nhip = bt["cac_nhip"]
    ma_nhip = [n["ma"] for n in nhip]
    if ma_nhip != THU_TU_NHIP:
        loi.append(f"Các nhịp phải đúng thứ tự {THU_TU_NHIP}, đang là {ma_nhip}.")
    for n in nhip:
        cho = so_cho_phep(n["so_dung"], f"nhịp {n['ma']}")
        kiem_so(n["loi"], cho, f"nhịp {n['ma']}")
    theo_ma = {n["ma"]: n for n in nhip}
    if "hook" in theo_ma and chuan(theo_ma["hook"]["loi"]) != chuan(bt["title"]):
        loi.append("Nhịp hook phải đọc đúng title.")
    if chuan(bt["loi_ban_tin"]) != chuan(" ".join(n["loi"] for n in nhip)):
        loi.append("loi_ban_tin không khớp các nhịp ghép lại.")
    gn = theo_ma.get("goc_nhin_huyk")
    if gn:
        if cac_so(gn["loi"]):
            loi.append("Câu góc nhìn HuyK không được có con số.")
        if len(re.findall(r"[.!?](\s|$)", gn["loi"].strip())) > 1:
            loi.append("Góc nhìn HuyK chỉ được 1 câu.")
        if not re.search(r"HuyK|người thợ kim hoàn|người làm nghề", gn["loi"]):
            canh_bao.append("Câu góc nhìn HuyK không mở bằng 'Theo kinh nghiệm làm nghề của HuyK' / 'Ở góc nhìn người thợ kim hoàn'.")

    # Từ cấm
    van_ban = " ".join([bt["title"], bt["loi_ban_tin"]] +
                       [pa["title"] + " " + pa["cau_hoi_nhip_4"] for pa in bt["phuong_an_du_phong"]]).lower()
    for t in tu_cam:
        if t.lower() in van_ban:
            loi.append(f"Có cụm từ cấm: '{t}'.")
    for t in tu_dieu_kien:
        if re.search(rf"\b{re.escape(t.lower())}\b", van_ban):
            canh_bao.append(f"Có từ dùng có điều kiện '{t}': chỉ được dùng khi có mốc cụ thể.")

    # Tỷ giá, loại bị bỏ, bảng giá, dòng nguồn
    ty = (gia.get("ty_gia_usd") or {}).get("hien_thi", {}).get("ban_ra")
    if ty and ty.split(" ")[0] in bt["loi_ban_tin"]:
        loi.append("Lời bản tin đọc tỷ giá (chỉ được ghi ở dòng nguồn).")
    for g in gia.values():
        if g["ket_qua"] == "bo_qua" and g["ten_hien_thi"] in bt["loi_ban_tin"]:
            loi.append(f"Lời bản tin nhắc {g['ten_hien_thi']} đã bị bỏ ở bước 2.")
    can_co = [g["ma"] for g in gia.values() if g["ket_qua"] == "dat" and g["ma"] != "ty_gia_usd"]
    co = [x["ma"] for x in bt["bang_gia"]]
    if co != can_co:
        loi.append(f"bang_gia phải có đúng các loại đạt kiểm tra theo thứ tự {can_co}, đang là {co}.")
    for x in bt["bang_gia"]:
        g = gia.get(x["ma"])
        if not g:
            continue
        for k in ("mua_vao", "ban_ra", "thay_doi_mua_vao", "thay_doi_ban_ra"):
            if x[k] != g["hien_thi"].get(k):
                loi.append(f"bang_gia {x['ma']}.{k} phải chép nguyên '{g['hien_thi'].get(k)}'.")
        if x["nguon"] != g["nguon"] or x["gio_cap_nhat"] != g["gio_cap_nhat"]:
            loi.append(f"bang_gia {x['ma']}: nguồn / giờ không khớp kiem_tra.")
    la = [t for t in cac_so(bt["dong_nguon"]) if t not in so_kiem_tra]
    if la:
        loi.append(f"dong_nguon: con số {', '.join(la)} không có trong kiem_tra.")
    for x in bt["bang_gia"]:
        if x["nguon"] not in bt["dong_nguon"]:
            loi.append(f"dong_nguon thiếu nguồn {x['nguon']}.")

    # Độ dài (chỉ cảnh báo)
    am_tiet = len(bt["loi_ban_tin"].split())
    if not DO_DAI_AM_TIET[0] <= am_tiet <= DO_DAI_AM_TIET[1]:
        canh_bao.append(f"Lời đọc {am_tiet} chữ, ngoài khoảng {DO_DAI_AM_TIET[0]}–{DO_DAI_AM_TIET[1]}.")
    return loi, canh_bao


def main():
    goc = Path(__file__).resolve().parents[3]
    ap = argparse.ArgumentParser(description="Bước 3 – kiểm ban-tin.json")
    ap.add_argument("--ban-tin", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--schema", default=str(goc / "schemas/ban-tin.schema.json"))
    ap.add_argument("--quy-tac", default=str(Path(__file__).parent / "references/quy-tac-viet.md"))
    a = ap.parse_args()
    try:
        bt = json.loads(Path(a.ban_tin).read_text(encoding="utf-8"))
        data = json.loads(Path(a.data).read_text(encoding="utf-8"))
        schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
        tu_cam, tu_dk = doc_tu_cam(a.quy_tac)
    except Exception as e:
        print(f"LỖI SCRIPT: {e}", file=sys.stderr)
        sys.exit(2)
    loi, canh_bao = kiem(bt, data, schema, tu_cam, tu_dk)
    print("KET_QUA=" + ("khong_dat" if loi else "dat"))
    for x in loi:
        print("  LỖI     - " + x)
    for x in canh_bao:
        print("  LƯU Ý   - " + x)
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
