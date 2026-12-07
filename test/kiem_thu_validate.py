#!/usr/bin/env python3
"""Kiểm thử validate.py bằng các tình huống giả lập, dựa trên phiếu thật đọc 14h08 ngày 04-12-2026.
Chạy từ thư mục gốc repo:  python3 test/kiem_thu_validate.py"""
import copy, json, subprocess, sys, tempfile
from pathlib import Path
import os
os.environ["TINVANG_TAI_KHOAN"] = str(Path(__file__).resolve().parent / "tai-khoan-thu.yaml")  # tài khoản giả, không dùng tài khoản thật

GOC = Path(__file__).resolve().parent.parent
VALIDATE = GOC / ".claude/skills/2-kiem-tra/validate.py"
MAU = json.loads((GOC / "test/data-1408.json").read_text(encoding="utf-8"))
HT = str(GOC / "test/gia-hom-truoc-gia-lap.json")


def gia(d, ma):
    return next(g for g in d["gia"] if g["ma"] == ma)


def chay(d, bay_gio="2026-12-04T14:15:00+07:00", ht=HT):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "data.json"
        p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        cmd = [sys.executable, str(VALIDATE), "--data", str(p), "--bay-gio", bay_gio,
               "--settings", str(GOC / "config/settings.yaml"), "--schema", str(GOC / "schemas/data.schema.json")]
        if ht:
            cmd += ["--gia-hom-truoc", ht]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 2:
            raise SystemExit(r.stderr)
        return json.loads(p.read_text(encoding="utf-8"))["kiem_tra"], r.stdout


def tinh_huong(ten, sua, mong_doi, kiem=None, **kw):
    d = copy.deepcopy(MAU)
    sua(d)
    kt, out = chay(d, **kw)
    ok = kt["ket_luan"] == mong_doi and (kiem is None or kiem(kt))
    print(f"{'ĐẠT ' if ok else 'HỎNG'} | {ten}\n       -> {kt['ket_luan']}: {kt['dong_trang_thai']}")
    if not ok:
        print(out)
    return ok


def kq(kt, ma):
    return next(g for g in kt["gia"] if g["ma"] == ma)


ds = []

ds.append(tinh_huong("Phiếu thật 14h08, có giá hôm trước", lambda d: None, "dat",
                     lambda kt: kt["chenh_lech_trong_nuoc_the_gioi"]["tinh_duoc"]))

ds.append(tinh_huong("Không có file giá hôm trước (Sheet chưa có)", lambda d: None, "dat",
                     lambda kt: all(g["so_hom_truoc"] is None for g in kt["gia"]), ht=None))


def sjc_cu(d):
    gia(d, "sjc_mieng")["so_chinh"]["gio_cap_nhat_nguyen_van"] = "16:20 03/12/2026"
ds.append(tinh_huong("8h00: SJC miếng vẫn giờ hôm qua, lần quét 1", sjc_cu, "cho_thu_lai",
                     lambda kt: kt["can_thu_lai"] == ["sjc_mieng"]))


def sjc_cu_het_luot(d):
    sjc_cu(d); d["lan_quet"] = 4
ds.append(tinh_huong("SJC miếng vẫn cũ ở lần quét 4 (hết 3 lượt thử lại)", sjc_cu_het_luot, "dung"))


def lech_sjc(d):
    gia(d, "sjc_mieng")["doi_chieu"]["ban_ra_nguyen_van"] = "13,650"
ds.append(tinh_huong("Đối chiếu SJC miếng bán ra lệch 1 triệu (đọc nhầm dòng)", lech_sjc, "dung"))


def lech_sjc_mua(d):
    gia(d, "sjc_mieng")["doi_chieu"]["mua_vao_nguyen_van"] = "12,900"
ds.append(tinh_huong("Mua vào lệch 2,5 triệu (tiệm khác giá mua) – không so chiều mua", lech_sjc_mua, "dat"))


def doc_nham_bac(d):
    g = gia(d, "the_gioi")["so_chinh"]; g["mua_vao_nguyen_van"] = "$43.13"; g["ban_ra_nguyen_van"] = "$43.38"
ds.append(tinh_huong("Kitco đọc nhầm giá bạc", doc_nham_bac, "dung"))


def doji_tre_lech_1(d):
    g = gia(d, "the_gioi")["doi_chieu"]; g["gio_cap_nhat_nguyen_van"] = "04:46 ngày 04/12/2026"; g["ban_ra_nguyen_van"] = "3,684.511"
ds.append(tinh_huong("DOJI thế giới trễ 9 tiếng, lệch ~1,1% -> ngưỡng nới 1,5%", doji_tre_lech_1, "dat"))


def doji_gan_lech_1(d):
    gia(d, "the_gioi")["doi_chieu"]["ban_ra_nguyen_van"] = "3,684.511"
ds.append(tinh_huong("DOJI thế giới cùng giờ, lệch ~1,1% > 0,3%", doji_gan_lech_1, "dung"))


def chu_nhat(d):
    d["ngay"] = "2026-12-06"
    for g in d["gia"]:
        for k in ("so_chinh", "doi_chieu"):
            x = g.get(k)
            if x:
                x["doc_luc"] = "2026-12-06T08:01:00+07:00"
                if x["gio_cap_nhat_nguyen_van"] and "/" in x["gio_cap_nhat_nguyen_van"]:
                    x["gio_cap_nhat_nguyen_van"] = x["gio_cap_nhat_nguyen_van"].replace("04/12", "06/12")
    gia(d, "the_gioi")["so_chinh"]["gio_cap_nhat_nguyen_van"] = "04:59:58 AM"
ds.append(tinh_huong("Chủ nhật 8h: Kitco 'Updated 04:59:58 AM' (giá thứ 7) -> không chắc hôm nay",
                     chu_nhat, "cho_thu_lai", lambda kt: kt["can_thu_lai"] == ["the_gioi"],
                     bay_gio="2026-12-06T08:02:00+07:00"))


def nua_dem(d):
    g = gia(d, "the_gioi")["so_chinh"]
    g["doc_luc"] = "2026-12-04T00:05:00+07:00"; g["gio_cap_nhat_nguyen_van"] = "11:58:00 PM"
ds.append(tinh_huong("Đọc Kitco lúc 00:05, trang ghi 11:58 PM -> là giờ hôm trước",
                     nua_dem, "cho_thu_lai", lambda kt: kq(kt, "the_gioi")["gio_cap_nhat"] == "2026-12-03 23:58",
                     bay_gio="2026-12-04T00:06:00+07:00"))


def btmc_cu(d):
    gia(d, "nhan_btmc")["so_chinh"]["gio_cap_nhat_nguyen_van"] = "03/12/2026 16:30"
ds.append(tinh_huong("Nhẫn BTMC chưa cập nhật (không bắt buộc) -> bỏ, vẫn đạt", btmc_cu, "dat",
                     lambda kt: kq(kt, "nhan_btmc")["ket_qua"] == "bo_qua"))


def lien_he(d):
    gia(d, "nhan_doji")["so_chinh"]["ban_ra_nguyen_van"] = "Liên hệ"
ds.append(tinh_huong("Nhẫn DOJI ô bán ra ghi 'Liên hệ' -> bỏ", lien_he, "dat",
                     lambda kt: kq(kt, "nhan_doji")["ket_qua"] == "bo_qua"))


def thieu_ty_gia(d):
    g = gia(d, "ty_gia_usd"); g["trang_thai"] = "khong_doc_duoc"; g["so_chinh"] = None
ds.append(tinh_huong("Thiếu tỷ giá -> đạt, không tính chênh lệch trong nước – thế giới", thieu_ty_gia, "dat",
                     lambda kt: not kt["chenh_lech_trong_nuoc_the_gioi"]["tinh_duoc"]))


def nham_don_vi(d):
    gia(d, "nhan_sjc")["so_chinh"]["ban_ra_nguyen_van"] = "13,530,000"
ds.append(tinh_huong("Nhẫn SJC đọc nhầm (13,53 triệu thay vì 135,3 triệu) -> cờ biến động", nham_don_vi, "dat",
                     lambda kt: kq(kt, "nhan_sjc")["canh_bao_bien_dong"] and kt["kiem_tra_ky_truoc_khi_dang"]))


def thieu_sjc(d):
    g = gia(d, "sjc_mieng"); g["trang_thai"] = "khong_doc_duoc"; g["so_chinh"] = None; g["doi_chieu"] = None
ds.append(tinh_huong("Không đọc được SJC miếng ở cả 3 trang", thieu_sjc, "dung"))


def dam_may(d):
    g = gia(d, "sjc_mieng")
    g["so_chinh"] = copy.deepcopy(g["doi_chieu"]); g["so_chinh"]["la_nguon_thay_the"] = True; g["doi_chieu"] = None
    for m in ("nhan_sjc", "nhan_btmc"):
        x = gia(d, m); x["trang_thai"] = "khong_doc_duoc"; x["so_chinh"] = None
ds.append(tinh_huong("Chạy đám mây: SJC miếng lấy ở DOJI, không đối chiếu, thiếu 2 nhẫn", dam_may, "dat",
                     lambda kt: kq(kt, "sjc_mieng")["la_nguon_thay_the"] and kq(kt, "sjc_mieng")["so_hom_truoc"] is None))


def sai_mau(d):
    del d["tin_24h"]
ds.append(tinh_huong("Phiếu sai mẫu (thiếu tin_24h)", sai_mau, "dung"))


def linh_sua(d):
    gia(d, "sjc_mieng")["so_chinh"].update(trang="nguoi_duyet_cung_cap", ten_nguon="người duyệt cung cấp", url=None,
                                            cong_cu_doc="nguoi_duyet_cung_cap", ban_ra_nguyen_van="136,500,000")
ds.append(tinh_huong("Người duyệt đưa số sửa, lệch DOJI 1 triệu -> không dừng, chỉ cảnh báo", linh_sua, "dat",
                     lambda kt: kt["kiem_tra_ky_truoc_khi_dang"]))

p_loi = Path(tempfile.gettempdir()) / "ht-loi.json"
p_loi.write_text(json.dumps({"loi_ket_noi": "Sheets không phản hồi (đã thử lại 1 lần)", "hang": []}, ensure_ascii=False))
ds.append(tinh_huong("Google Sheets không phản hồi khi đọc tab Giá", lambda d: None, "dung", ht=str(p_loi)))

# --- Phiên skill 3: chữ theo chỉ, mốc đầu tuần / đầu tháng / chuỗi ngày ---
HT_NHIEU = str(GOC / "test/gia-hom-truoc-nhieu-ngay.json")


def moc(kt, ma):
    return kq(kt, ma)["moc_so_sanh"]

ds.append(tinh_huong("Nhẫn SJC viết theo chỉ, thay đổi theo chỉ", lambda d: None, "dat",
                     lambda kt: kq(kt, "nhan_sjc")["hien_thi_theo_chi"] == {
                         "mua_vao": "13,13 triệu đồng/chỉ", "ban_ra": "13,53 triệu đồng/chỉ",
                         "thay_doi_mua_vao": "giảm 200 nghìn đồng/chỉ (1,5%)",
                         "thay_doi_ban_ra": "giảm 200 nghìn đồng/chỉ (1,46%)"}
                     and kq(kt, "the_gioi")["hien_thi_theo_chi"] is None))

ds.append(tinh_huong("Tab Giá nhiều ngày: vàng miếng giảm 5 ngày liên tiếp, mốc đầu tuần 30-11, đầu tháng 01-12",
                     lambda d: None, "dat",
                     lambda kt: moc(kt, "sjc_mieng")["chuoi_ngay"]["ban_ra"]["hien_thi"] == "giảm 5 ngày liên tiếp"
                     and moc(kt, "sjc_mieng")["chuoi_ngay"]["ban_ra"]["tu_ngay"] == "2026-11-28"
                     and moc(kt, "sjc_mieng")["chuoi_ngay"]["ban_ra"]["hien_thi_thay_doi"] == "giảm 8 triệu đồng/lượng (5,57%)"
                     and moc(kt, "sjc_mieng")["dau_tuan"]["ngay"] == "2026-11-30"
                     and moc(kt, "sjc_mieng")["dau_tuan"]["hien_thi"]["thay_doi_ban_ra"] == "giảm 5 triệu đồng/lượng (3,56%)"
                     and moc(kt, "sjc_mieng")["dau_thang"]["ngay"] == "2026-12-01"
                     and moc(kt, "the_gioi")["chuoi_ngay"]["mua_vao"]["so_ngay"] == 1
                     and moc(kt, "nhan_doji") is None, ht=HT_NHIEU))


def thu_hai(d):
    d["ngay"] = "2026-11-30"
    for g in d["gia"]:
        for k in ("so_chinh", "doi_chieu"):
            x = g.get(k)
            if x:
                x["doc_luc"] = "2026-11-30T08:01:00+07:00"
                if x["gio_cap_nhat_nguyen_van"] and "/" in x["gio_cap_nhat_nguyen_van"]:
                    x["gio_cap_nhat_nguyen_van"] = x["gio_cap_nhat_nguyen_van"].replace("04/12", "30/11")
    gia(d, "the_gioi")["so_chinh"]["gio_cap_nhat_nguyen_van"] = "07:55:00 AM"
ds.append(tinh_huong("Thứ 2 (30-11): không có mốc đầu tuần; đầu tháng là 27-11; chuỗi 1 ngày",
                     thu_hai, "dat",
                     lambda kt: moc(kt, "sjc_mieng")["dau_tuan"] is None and moc(kt, "sjc_mieng")["dau_thang"]["ngay"] == "2026-11-27"
                     and moc(kt, "sjc_mieng")["chuoi_ngay"]["ban_ra"]["hien_thi"] == "giảm 1 ngày",
                     bay_gio="2026-11-30T08:05:00+07:00", ht=HT_NHIEU))


def doi_nguon(d):
    g = gia(d, "sjc_mieng")
    g["so_chinh"] = copy.deepcopy(g["doi_chieu"]); g["so_chinh"]["la_nguon_thay_the"] = True; g["doi_chieu"] = None
ds.append(tinh_huong("Vàng miếng lấy ở DOJI (nguồn thay thế): không so mốc với giá SJC trong tab Giá",
                     doi_nguon, "dat", lambda kt: moc(kt, "sjc_mieng") is None, ht=HT_NHIEU))

print(f"\n{sum(ds)}/{len(ds)} tình huống đạt")
sys.exit(0 if all(ds) else 1)
