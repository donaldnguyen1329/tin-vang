#!/usr/bin/env python3
"""
Bước 4 – điền lời đọc và kiểm phiếu kich-ban.json.

--dien (điền, rồi kiểm):
  - loi_doc của từng cảnh: đổi loi_hien_thi sang lời cho giọng máy theo references/cach-doc-so.md
  - am_tiet, giay_uoc_tinh từng cảnh; tong_am_tiet, tong_giay_uoc_tinh
  - mui_ten_mua_vao / mui_ten_ban_ra của bảng giá (theo chữ tăng / giảm / đứng giá)
  - thời lượng ngoài khoảng của định dạng: thêm 1 dòng vào can_duyet

Kiểm:
  - phiếu đúng mẫu schemas/kich-ban.schema.json; ngày, mã lần chạy, title, dòng nguồn khớp ban-tin.json
  - cảnh đúng thứ tự nhịp; loi_hien_thi đúng từng chữ với loi của nhịp
  - loi_doc đúng bằng lời code sinh; không còn chữ số, '/', '%', ngoặc
  - kiểu cảnh đúng bảng của định dạng; mã kiểu cảnh và mã tư liệu có trong kieu-canh.md
  - chữ trên màn hình: mỗi mẩu nằm nguyên trong ô ghi ở lay_tu (hoặc là nhãn cố định của định dạng);
    mọi con số có trong các ô đó; không từ cấm
  - cảnh có giá có giờ chốt trên màn hình; bảng giá chép nguyên ban-tin, đủ hãng
  - thời lượng (chỉ lưu ý)

Cách chạy (từ thư mục gốc repo):
  python3 .claude/skills/4-viet-kich-ban/kiem_kich_ban.py --kich-ban <thu_muc>/kich-ban.json --ban-tin <thu_muc>/ban-tin.json [--dien]
  python3 .claude/skills/4-viet-kich-ban/kiem_kich_ban.py --doc "chuỗi cần đổi"     (xem thử lời đọc)

Mã thoát: 0 = đạt, 1 = không đạt (in danh sách lỗi), 2 = lỗi của chính script.
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import jsonschema
    import yaml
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

THU_MUC = Path(__file__).resolve().parent
GOC = THU_MUC.parents[2]
RE_SO = re.compile(r"\d+(?:[.,]\d+)*")
RE_BUOC = re.compile(r"([a-z0-9_]+)(?:\[([a-z0-9_]+)\])?")

# ---------------------------------------------------------------------------
# Đọc số thành chữ
# ---------------------------------------------------------------------------

CHU_SO = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
DON_VI_NHOM = ["", "nghìn", "triệu", "tỷ"]


def _doc_ba_so(n, day_du):
    """Đọc nhóm 3 chữ số (0–999). day_du=True: nhóm đứng sau nhóm khác, đọc cả 'không trăm', 'linh'."""
    tram, chuc, dv = n // 100, (n // 10) % 10, n % 10
    w = []
    if day_du or tram > 0:
        w += [CHU_SO[tram], "trăm"]
    if chuc == 0:
        if dv > 0:
            if w:
                w.append("linh")
            w.append(CHU_SO[dv])
    elif chuc == 1:
        w.append("mười")
        if dv > 0:
            w.append("lăm" if dv == 5 else CHU_SO[dv])
    else:
        w += [CHU_SO[chuc], "mươi"]
        if dv == 1:
            w.append("mốt")
        elif dv == 5:
            w.append("lăm")
        elif dv > 0:
            w.append(CHU_SO[dv])
    return w


def doc_so_nguyen(n):
    if n == 0:
        return "không"
    nhom = []
    while n > 0:
        nhom.append(n % 1000)
        n //= 1000
    if len(nhom) > len(DON_VI_NHOM):
        raise ValueError("số quá lớn")
    w, da_co = [], False
    for i in range(len(nhom) - 1, -1, -1):
        g = nhom[i]
        if g == 0:
            continue
        w += _doc_ba_so(g, da_co)
        if DON_VI_NHOM[i]:
            w.append(DON_VI_NHOM[i])
        da_co = True
    return " ".join(w)


def doc_so(chuoi):
    """'3.643,10' -> 'ba nghìn sáu trăm bốn mươi ba phẩy một'. Dấu chấm phân cách nghìn, dấu phẩy thập phân."""
    nguyen, _, le = chuoi.partition(",")
    kq = doc_so_nguyen(int(nguyen.replace(".", "")))
    le = le.rstrip("0")
    if le:
        if le.startswith("0"):
            kq += " phẩy " + " ".join(CHU_SO[int(c)] for c in le)
        else:
            kq += " phẩy " + doc_so_nguyen(int(le))
    return kq


def doc_bang_thay_chu(duong_dan):
    bang, trong_muc = [], False
    for dong in Path(duong_dan).read_text(encoding="utf-8").splitlines():
        if dong.startswith("## "):
            trong_muc = dong.strip() == "## Bảng thay chữ"
            continue
        m = re.match(r"\|\s*`([^`]+)`\s*\|\s*`([^`]*)`\s*\|", dong) if trong_muc else None
        if m:
            bang.append((m.group(1), m.group(2)))
    return sorted(bang, key=lambda x: -len(x[0]))


def loi_doc(text, bang):
    s = text
    for viet, doc in bang:
        s = s.replace(viet, doc)
    # Số hiệu văn bản: '24/2012/NĐ-CP' -> '24 năm 2012' (bỏ ký hiệu khi đọc; màn hình giữ nguyên)
    s = re.sub(r"\b(\d+)/(\d{4})/[A-ZĐ][A-ZĐ0-9\-]*", r"\1 năm \2", s)
    # Ngày đủ: '15/01/2025' -> 'mười lăm tháng một năm hai nghìn không trăm hai mươi lăm'
    s = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b",
               lambda m: f"{doc_so_nguyen(int(m.group(1)))} tháng {doc_so_nguyen(int(m.group(2)))} năm {m.group(3)}", s)
    # Số hiệu không ký hiệu: 'Thông tư 06/2024' -> '06 năm 2024'
    s = re.sub(r"\b(\d+)/(\d{4})\b", r"\1 năm \2", s)
    s = re.sub(r"\b(\d{1,2})/(\d{1,2})\b",
               lambda m: f"{doc_so_nguyen(int(m.group(1)))} tháng {doc_so_nguyen(int(m.group(2)))}", s)
    s = re.sub(r"\s*\((\d+(?:,\d+)?)%\)", lambda m: f", tương đương {m.group(1)} phần trăm,", s)
    s = re.sub(r"(\d+(?:,\d+)?)%", r"\1 phần trăm", s)
    s = re.sub(r"\d+(?:\.\d{3})*(?:,\d+)?", lambda m: doc_so(m.group(0)), s)
    s = re.sub(r",\s*([,.;:?!])", r"\1", s)
    s = re.sub(r"(tương đương [^,]+ phần trăm),\s*$", r"\1", s)   # chỉ bỏ dấu phẩy do luật phần trăm thêm
    s = re.sub(r"\s+", " ", s).strip()
    con_lai = re.findall(r"[\d/%()]", s)
    if con_lai:
        raise ValueError(f"còn ký tự không đọc được {''.join(dict.fromkeys(con_lai))} trong: {s}")
    return s


def dem_am_tiet(text):
    return len(re.findall(r"[^\s,.;:?!\-–—]+", text))


# ---------------------------------------------------------------------------
# Đọc tài liệu của skill
# ---------------------------------------------------------------------------

def doc_dinh_dang(ma):
    p = THU_MUC / "references/dinh-dang" / f"{ma}.md"
    if not p.exists():
        raise FileNotFoundError(f"không có định dạng '{ma}' ({p.name})")
    text = p.read_text(encoding="utf-8")
    m = re.search(r"```yaml\n(.*?)```", text, re.S)
    thong_so = yaml.safe_load(m.group(1))
    nhip_canh = dict(re.findall(r"^\|\s*\d+\s*\|\s*`([a-z0-9_]+)`\s*\|\s*`([a-z0-9_]+)`", text, re.M))
    phan_nhan = text.split("## Nhãn cố định của định dạng", 1)
    nhan = re.findall(r'"([^"]+)"', phan_nhan[1]) if len(phan_nhan) > 1 else []
    return thong_so, nhip_canh, nhan


def doc_kieu_canh():
    text = (THU_MUC / "references/kieu-canh.md").read_text(encoding="utf-8")
    kc, tl = set(), set()
    muc = None
    for dong in text.splitlines():
        if dong.startswith("## "):
            muc = dong.strip()
            continue
        m = re.match(r"\|\s*`([a-z0-9_]+)`\s*\|", dong)
        if m:
            (kc if muc == "## Kiểu cảnh" else tl if muc == "## Tư liệu" else set()).add(m.group(1))
    return kc, tl


def doc_tu_cam():
    p = GOC / ".claude/skills/3-viet-ban-tin/references/quy-tac-viet.md"
    cam, trong_muc = [], False
    for dong in p.read_text(encoding="utf-8").splitlines():
        if dong.startswith("## "):
            trong_muc = dong.strip() == "## Từ và cụm từ cấm"
            continue
        if trong_muc and dong.lstrip().startswith("- ") and "Dùng có điều kiện" not in dong:
            cam += re.findall(r'"([^"]+)"', dong)
    return cam


def lay_o(obj, duong_dan):
    cur = obj
    for phan in duong_dan.split("."):
        m = RE_BUOC.fullmatch(phan)
        if not m or not isinstance(cur, dict) or m.group(1) not in cur:
            return None, f"không có ô '{phan}'"
        cur = cur[m.group(1)]
        if m.group(2) is not None:
            if not isinstance(cur, list):
                return None, f"'{m.group(1)}' không phải danh sách"
            tim = [x for x in cur if isinstance(x, dict) and x.get("ma") == m.group(2)]
            if not tim:
                return None, f"không có '{m.group(1)}[{m.group(2)}]'"
            cur = tim[0]
    return cur, None


def mui_ten(chu):
    if chu is None:
        return None
    if chu.startswith("tăng"):
        return "tang"
    if chu.startswith("giảm"):
        return "giam"
    if chu == "đứng giá":
        return "dung"
    return None


# ---------------------------------------------------------------------------

def dien(kb, bang_thay, thong_so):
    toc = float(thong_so["toc_do_doc_am_tiet_moi_giay"])
    tong = 0
    for c in kb["canh"]:
        c["loi_doc"] = loi_doc(c["loi_hien_thi"], bang_thay)
        c["am_tiet"] = dem_am_tiet(c["loi_doc"])
        c["giay_uoc_tinh"] = round(c["am_tiet"] / toc, 1)
        tong += c["am_tiet"]
    kb["tong_am_tiet"] = tong
    kb["tong_giay_uoc_tinh"] = round(tong / toc, 1)
    for x in kb["bang_gia"]:
        x["mui_ten_mua_vao"] = mui_ten(x.get("thay_doi_mua_vao"))
        x["mui_ten_ban_ra"] = mui_ten(x.get("thay_doi_ban_ra"))
    lo, hi = thong_so["thoi_luong_giay"]
    kb["can_duyet"] = [x for x in kb["can_duyet"] if not x.startswith("Thời lượng ước tính")]
    if not lo <= kb["tong_giay_uoc_tinh"] <= hi:
        kb["can_duyet"].append(f"Thời lượng ước tính {kb['tong_giay_uoc_tinh']} giây, ngoài khoảng {lo}–{hi} giây của định dạng.")


def kiem(kb, bt, schema, bang_thay, tu_cam):
    loi, luu_y = [], []
    for e in sorted(_Validator(schema).iter_errors(kb), key=lambda e: list(e.path))[:10]:
        loi.append(f"Sai mẫu tại {'/'.join(str(x) for x in e.path) or '(gốc)'}: {e.message}")
    if loi:
        return loi, luu_y

    if kb["ngay"] != bt["ngay"] or kb["ma_lan_chay"] != bt["ma_lan_chay"]:
        loi.append("ngay / ma_lan_chay không khớp ban-tin.json.")
    if bt["ket_qua"] != "da_viet":
        if kb["ket_qua"] == "da_viet":
            loi.append("Bản tin không phải da_viet mà kịch bản vẫn viết.")
        return loi, luu_y
    if kb["ket_qua"] != "da_viet":
        return loi, luu_y

    try:
        thong_so, nhip_canh, nhan = doc_dinh_dang(kb["dinh_dang"]["ma"])
    except FileNotFoundError as e:
        loi.append(str(e) + ".")
        return loi, luu_y
    if kb["dinh_dang"]["khung_hinh"] != thong_so["khung_hinh"] or list(kb["dinh_dang"]["thoi_luong_giay"]) != list(thong_so["thoi_luong_giay"]):
        loi.append("dinh_dang (khung hình / thời lượng) không khớp file định dạng.")
    kieu_canh, tu_lieu = doc_kieu_canh()

    if kb["title"] != bt["title"]:
        loi.append("title phải chép nguyên từ ban-tin.json.")
    if kb["dong_nguon"] != bt["dong_nguon"]:
        loi.append("dong_nguon phải chép nguyên từ ban-tin.json.")
    if kb["caption"] != f"{bt['title']}\n{bt['dong_nguon']}":
        loi.append("caption phải là title, xuống dòng, rồi dong_nguon.")

    # Cảnh và lời
    nhip = {n["ma"]: n for n in bt["cac_nhip"]}
    thu_tu_bt = [n["ma"] for n in bt["cac_nhip"]]
    thu_tu_kb = [c["ma_nhip"] for c in kb["canh"]]
    if thu_tu_kb != thu_tu_bt:
        loi.append(f"Các cảnh phải theo đúng thứ tự nhịp {thu_tu_bt}, đang là {thu_tu_kb}.")
    if [c["so_thu_tu"] for c in kb["canh"]] != list(range(1, len(kb["canh"]) + 1)):
        loi.append("so_thu_tu phải là 1, 2, 3, … theo thứ tự cảnh.")
    for n in thu_tu_bt:
        if n not in nhip_canh:
            loi.append(f"Định dạng {kb['dinh_dang']['ma']} thiếu cảnh cho nhịp '{n}'.")

    tong = 0
    for c in kb["canh"]:
        noi = f"cảnh {c['so_thu_tu']} ({c['ma_nhip']})"
        n = nhip.get(c["ma_nhip"])
        if n and c["loi_hien_thi"] != n["loi"]:
            loi.append(f"{noi}: loi_hien_thi phải chép nguyên loi của nhịp.")
        try:
            dung = loi_doc(c["loi_hien_thi"], bang_thay)
        except ValueError as e:
            loi.append(f"{noi}: không đổi được sang lời đọc – {e}. Thêm luật vào cach-doc-so.md.")
            dung = None
        if dung is not None and c["loi_doc"] != dung:
            loi.append(f"{noi}: loi_doc khác lời code sinh (chạy lại với --dien, không sửa tay).")
        if c["loi_doc"] and re.search(r"[\d/%()]", c["loi_doc"]):
            loi.append(f"{noi}: loi_doc còn chữ số hoặc ký hiệu.")
        if c["am_tiet"] is None or (c["loi_doc"] and c["am_tiet"] != dem_am_tiet(c["loi_doc"])):
            loi.append(f"{noi}: am_tiet chưa điền hoặc sai (chạy --dien).")
        else:
            tong += c["am_tiet"]
        if nhip_canh.get(c["ma_nhip"]) and c["kieu_canh"] != nhip_canh[c["ma_nhip"]]:
            loi.append(f"{noi}: kiểu cảnh phải là '{nhip_canh[c['ma_nhip']]}' theo định dạng, đang là '{c['kieu_canh']}'.")
        if c["kieu_canh"] not in kieu_canh:
            loi.append(f"{noi}: kiểu cảnh '{c['kieu_canh']}' không có trong kieu-canh.md.")
        for t in c["tu_lieu"]:
            if t["ma"] not in tu_lieu:
                loi.append(f"{noi}: mã tư liệu '{t['ma']}' không có trong kieu-canh.md.")

        # Chữ trên màn hình
        co_gio = c["hien_bang_gia"]
        for ch in c["chu_man_hinh"]:
            nd = ch["noi_dung"]
            if ch["lay_tu"] == ["nhan_co_dinh"]:
                if nd not in nhan:
                    loi.append(f"{noi}: '{nd}' ghi là nhãn cố định nhưng không có trong danh sách nhãn của định dạng.")
                continue
            gia_tri = []
            for p in ch["lay_tu"]:
                if p == "nhan_co_dinh":
                    gia_tri += nhan
                    continue
                v, e = lay_o(bt, p)
                if e or v is None:
                    loi.append(f"{noi}: lay_tu '{p}' – {e or 'ô trống'}.")
                    continue
                gia_tri.append(str(v))
            gop = " ".join(gia_tri).casefold()
            for mau in (x.strip() for x in nd.split(" · ")):
                if mau and mau.casefold() not in gop:
                    loi.append(f"{noi}: chữ trên màn hình '{mau}' không nằm nguyên trong ô {ch['lay_tu']}.")
            so_cho = set(RE_SO.findall(" ".join(gia_tri)))
            la = [s for s in RE_SO.findall(nd) if s not in so_cho]
            if la:
                loi.append(f"{noi}: con số {', '.join(la)} trên màn hình không có trong ô {ch['lay_tu']}.")
            if ch["vi_tri"] == "duoi" and re.search(r"\b\d{2}:\d{2}\b", nd):
                co_gio = True
            for t in tu_cam:
                if t.casefold() in nd.casefold():
                    loi.append(f"{noi}: chữ trên màn hình có cụm từ cấm '{t}'.")
        if c["ma_nhip"] == "insight":
            for bao in re.findall(r"(?:^|[.?!]\s+|Về chính sách,\s+)[Tt]heo ([^,]+),", c["loi_hien_thi"]):
                if not any(x["vi_tri"] == "duoi" and bao.strip() in x["noi_dung"] for x in c["chu_man_hinh"]):
                    loi.append(f"{noi}: có tin theo '{bao.strip()}' nhưng dòng 'duoi' chưa hiện tên nguồn này.")
        so_trong_loi = [s for s in RE_SO.findall(re.sub(r"\b\d{2}/\d{2}\b", "", c["loi_hien_thi"]))]
        if so_trong_loi and not co_gio:
            loi.append(f"{noi}: cảnh có giá nhưng màn hình chưa có giờ chốt (dòng 'duoi' có HH:MM hoặc bảng giá).")

    if kb["canh"] and kb["tong_am_tiet"] != tong:
        loi.append("tong_am_tiet không khớp tổng các cảnh (chạy --dien).")

    # Bảng giá
    if any(c["hien_bang_gia"] for c in kb["canh"]):
        goc = {x["ma"]: x for x in bt["bang_gia"]}
        if [x["ma"] for x in kb["bang_gia"]] != [x["ma"] for x in bt["bang_gia"]]:
            loi.append("bang_gia phải đủ các dòng của ban-tin.json, đúng thứ tự.")
        for x in kb["bang_gia"]:
            g = goc.get(x["ma"])
            if not g:
                continue
            for k, v in g.items():
                if x.get(k) != v:
                    loi.append(f"bang_gia {x['ma']}.{k} phải chép nguyên '{v}'.")
            for k in ("mua_vao", "ban_ra"):
                if x[f"mui_ten_{k}"] != mui_ten(x[f"thay_doi_{k}"]):
                    loi.append(f"bang_gia {x['ma']}: mui_ten_{k} sai (chạy --dien).")

    # Thời lượng
    lo, hi = thong_so["thoi_luong_giay"]
    if kb["tong_giay_uoc_tinh"] is not None and not lo <= kb["tong_giay_uoc_tinh"] <= hi:
        luu_y.append(f"Thời lượng ước tính {kb['tong_giay_uoc_tinh']} giây, ngoài khoảng {lo}–{hi} giây.")
    return loi, luu_y


def main():
    ap = argparse.ArgumentParser(description="Bước 4 – điền lời đọc và kiểm kich-ban.json")
    ap.add_argument("--kich-ban")
    ap.add_argument("--ban-tin")
    ap.add_argument("--dien", action="store_true")
    ap.add_argument("--doc", help="Chỉ in lời đọc của chuỗi này rồi thoát.")
    ap.add_argument("--schema", default=str(GOC / "schemas/kich-ban.schema.json"))
    a = ap.parse_args()
    try:
        bang_thay = doc_bang_thay_chu(THU_MUC / "references/cach-doc-so.md")
        if a.doc is not None:
            print(loi_doc(a.doc, bang_thay))
            sys.exit(0)
        if not (a.kich_ban and a.ban_tin):
            ap.error("cần --kich-ban và --ban-tin")
        p_kb = Path(a.kich_ban)
        kb = json.loads(p_kb.read_text(encoding="utf-8"))
        bt = json.loads(Path(a.ban_tin).read_text(encoding="utf-8"))
        schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
        tu_cam = doc_tu_cam()
    except SystemExit:
        raise
    except Exception as e:
        print(f"LỖI SCRIPT: {e}", file=sys.stderr)
        sys.exit(2)

    if a.dien and kb.get("ket_qua") == "da_viet" and kb.get("dinh_dang"):
        try:
            thong_so, _, _ = doc_dinh_dang(kb["dinh_dang"]["ma"])
            dien(kb, bang_thay, thong_so)
        except (ValueError, FileNotFoundError) as e:
            print("KET_QUA=khong_dat")
            print(f"  LỖI     - Không điền được: {e}")
            sys.exit(1)
        p_kb.write_text(json.dumps(kb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    loi, luu_y = kiem(kb, bt, schema, bang_thay, tu_cam)
    print("KET_QUA=" + ("khong_dat" if loi else "dat"))
    if kb.get("tong_giay_uoc_tinh") is not None:
        print(f"  Thời lượng ước tính: {kb['tong_giay_uoc_tinh']} giây ({kb['tong_am_tiet']} âm tiết)")
    for x in loi:
        print("  LỖI     - " + x)
    for x in luu_y:
        print("  LƯU Ý   - " + x)
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
