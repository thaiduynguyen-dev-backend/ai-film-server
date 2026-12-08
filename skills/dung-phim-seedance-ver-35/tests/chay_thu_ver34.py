#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thử đột biến cho bộ kiểm ver 34 (kiem_goi_v34, doc_goi_jenova). Bản gốc ĐẠT; mỗi bản phá phải báo đúng mã.
Dùng: python tests/chay_thu_ver34.py   (và chay_thu_ver33.py cho bộ kiểm ver 33)
"""
import copy, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import spec_lib as L
import kiem_goi_v34 as G

SPEC = L.load_spec(os.path.join(ROOT, "assets", "spec_mau_tap4.md"))
fails = []


def expect(name, errs, code):
    ok = any(code in e for e in errs) if code else not errs
    print(("OK   " if ok else "LỖI ") + name + ("" if ok else "  -> " + str(errs[:3])))
    if not ok:
        fails.append(name)


def mut(fn, **kw):
    s = copy.deepcopy(SPEC)
    fn(s)
    return G.run(s, "T4C04", **kw)


def shot(s, n):
    return next(x for x in s["SHOT"] if x["clip"] == "T4C04" and x["shot"] == n)


def dx(s, n):
    return next(x for x in s["DIENXUAT"] if x["clip"] == "T4C04" and x["shot"] == n)


expect("gốc", G.run(SPEC, "T4C04"), None)
expect("G03 thiếu goc_may", mut(lambda s: shot(s, 2).update(goc_may="")), "G03")
expect("G04 ly_do_chon quá ngắn", mut(lambda s: shot(s, 2).update(ly_do_chon="đẹp")), "G04")
expect("G05 cỡ cảnh ngoài danh sách", mut(lambda s: shot(s, 2).update(co_canh_loai="big")), "G05")
expect("G06 thoại không có shot", mut(lambda s: dx(s, 2).update(shot=9)), "G06")
expect("K12 thoại quá 15 từ", mut(lambda s: dx(s, 3).update(thoai="one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen")), "K12")
expect("K13 hai người nói một shot", mut(lambda s: dx(s, 3).update(nhan_vat="Chloe")), "K13")
with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
    f.write('"St. Jude\'s Orphanage. 2004."\n"Shut your mouth! That name is dead!"\n"I kept the originals. Every single page."\n"Five million, Chloe. Or Julian gets the original copy tonight."\nMARTHA: "And one more thing."\n')
expect("K10/K11 kịch bản: dòng thiếu", G.run(SPEC, "T4C04", kich_ban=f.name), "K11")
s2 = copy.deepcopy(SPEC); dx(s2, 3)["thoai"] = "I kept every page."
expect("K10 thoại sai nguyên văn", G.run(s2, "T4C04", kich_ban=f.name), "K10")
expect("B01 trang phục lệch bible", mut(lambda s: next(r for r in s["TRANGPHUC"] if r["nhan_vat"] == "Chloe").update(bo_trang_phuc="Gala-Emerald")), "B01")
expect("B02 hai bút không phân biệt", mut(lambda s: (s["NHANVAT_DAOCU"].append({"id": "Butmay", "loai": "dao_cu", "ten_asset": "Butmay", "tu_khoa": "fountain pen", "phan_biet_en": ""}))), "B02")
expect("B03 đồ tháo được trong ảnh nhân vật", mut(lambda s: next(r for r in s["NHANVAT_DAOCU"] if r["id"] == "Chloe").update(net_ve_en="Chloe: long curly hair, holding a clutch")), "B03")
expect("N01 thiếu lý do cắt", mut(lambda s: s["NOITAP"][0].update(cung_dia_diem="khong")), "N01")
expect("N02 NOITAP lệch ma trận", mut(lambda s: s["NOITAP"][1].update(vi_tri_y=1.0)), "N02")
prev = copy.deepcopy(SPEC)
s3 = copy.deepcopy(SPEC); s3["NOITAP"][0]["vi_tri_x"] = 5.0
expect("N01 lệch cuối tập trước", G.run(s3, "T4C04", truoc=prev), "N01")
s4 = copy.deepcopy(SPEC); s4["NOITAP"] = s4["NOITAP"][:1]
expect("N03 thiếu thực thể", G.run(s4, "T4C04", truoc=prev), "N03")
expect("S01 bí mật lộ sớm", mut(lambda s: s["BIMAT_SERIES"][0].update(tap_som_nhat=6, tap_muon_nhat=8)), "S01")
expect("S02 bi_lo không có BIMAT", mut(lambda s: s.update(BIMAT=[])), "S02")
expect("S03 người biết không có mặt", mut(lambda s: s["BIMAT"][0].update(nguoi_biet_moi="Elena", kenh="thoai")), "S03")
expect("A01 có nhạc", mut(lambda s: s["AMTHANH"][0].update(am_thanh_en="soft piano music")), "A01")
expect("A02 ít tiếng động", mut(lambda s: s.update(AMTHANH=s["AMTHANH"][:1])), "A02")
expect("A03 shot thiếu âm thanh", mut(lambda s: s.update(AMTHANH=[r for r in s["AMTHANH"] if r["shot"] != 3])), "A03")
expect("H07 cỡ cảnh sai khoảng cách", mut(lambda s: shot(s, 3).update(co_canh_loai="ecu")), "H07")
expect("H08 góc máy sai độ nghiêng", mut(lambda s: shot(s, 2).update(goc_may="top_down")), "H08")
expect("H09 số người sai", mut(lambda s: shot(s, 1).update(so_nguoi_trong_khung=3)), "H09")
expect("H10 hai người cận không qua vai", mut(lambda s: shot(s, 1).update(goc_may="ngang_mat")), "H10")
expect("H11 ba shot cùng cỡ", mut(lambda s: shot(s, 3).update(co_canh_loai="mcu")), "H11")
expect("H12 shot cuối chỉ thiết lập", mut(lambda s: shot(s, 4).update(chuc_nang_kich_tinh="thiet_lap")), "H12")
expect("H13 qua vai thiếu người gần máy", mut(lambda s: shot(s, 3).update(goc_may="qua_vai")), "H13")
expect("M01 chuyển động ngoài shot", mut(lambda s: s["DIPCHUYEN"][0].update(bat_dau_s=8.0, ket_thuc_s=9.0)), "M01")
expect("M02 tốc độ phi lý", mut(lambda s: s["DIPCHUYEN"][1].update(den_x=3.0, den_y=0.9, ket_thuc_s=4.4)), "M02")
expect("M03 điểm đến lệch ma trận", mut(lambda s: s["DIPCHUYEN"][0].update(den_y=3.0)), "M03")
expect("M04 xuyên bàn", mut(lambda s: s["DIPCHUYEN"][1].update(tu_y=1.5, den_y=4.0, ket_thuc_s=9)), "M04")
def m5(s):
    next(r for r in s["MATRAN"] if r["clip"] == "T4C04" and r["shot"] == 3 and r["thuc_the"] == "Martha").update(y=3.0)
    s.update(DIPCHUYEN=[r for r in s["DIPCHUYEN"] if r["nhan_vat"] != "Martha" or r["shot"] != 3])


expect("M05 đổi vị trí không DIPCHUYEN", mut(m5), "M05")
expect("E01 thiếu đường cảm xúc", mut(lambda s: s.update(DUONGCAMXUC=[])), "E01")
expect("E02 hai đoạn liền y hệt", mut(lambda s: s["DUONGCAMXUC"][1].update(cam_xuc="cold control", cuong_do=3)), "E02")
expect("E03 không biến chuyển", mut(lambda s: [r.update(cuong_do=3) for r in s["DUONGCAMXUC"]]), "E03")
expect("E04 cường độ sai", mut(lambda s: s["DUONGCAMXUC"][0].update(cuong_do=9)), "E04")
expect("D08 thiếu mốc giây", mut(lambda s: dx(s, 2).update(bien_doi_theo_giay="she looks scared")), "D08")
expect("D09 nhin không có trong spec", mut(lambda s: dx(s, 2).update(nhin="Nobody")), "D09")
# doc_goi_jenova: ô trống
src = open(os.path.join(ROOT, "assets", "spec_mau_tap4.md"), encoding="utf-8").read().replace("| Chloe | nhan_vat | ChloeScarlet |", "| Chloe | nhan_vat | |", 1)
with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
    f.write(src)
out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "doc_goi_jenova.py"), f.name], capture_output=True, text=True).stdout
print(("OK   " if "ten_asset" in out and "trống" in out else "LỖI ") + "G03 doc_goi: ô trống bắt buộc")
if not ("ten_asset" in out and "trống" in out):
    fails.append("doc_goi trống")

# ---- gói ngữ cảnh ----
import kiem_goi_ngu_canh as C
CTX = L.parse_tables(open(os.path.join(ROOT, "assets", "goi_ngu_canh_valoisheir_den_tap4.md"), encoding="utf-8").read())


def cm(fn, tap=5):
    c = copy.deepcopy(CTX)
    fn(c)
    return C.run(c, tap)


expect("ngữ cảnh: gốc", C.run(CTX, 5), None)
expect("C01 thiếu bảng", cm(lambda c: c.pop("LOI_JENOVA")), "C01")
expect("C02 SERIES trống", cm(lambda c: c["SERIES"][1].update(noi_dung="")), "C02")
expect("C03 thiếu tập 3", cm(lambda c: c.update(TAP_TOMTAT=[r for r in c["TAP_TOMTAT"] if r["tap"] != 3])), "C03")
expect("C03 thiếu ghi_chu_video", cm(lambda c: c["TAP_TOMTAT"][3].update(ghi_chu_video="")), "C03")
expect("C04 thiếu trang phục", cm(lambda c: c.update(NV_BIBLE=[r for r in c["NV_BIBLE"] if r["bo"] != "Silk-Scarlet"])), "C04")
expect("C05 thiếu trạng thái cuối", cm(lambda c: c.update(TRANGTHAI_CUOI_TAP_TRUOC=c["TRANGTHAI_CUOI_TAP_TRUOC"][:2])), "C05")
expect("C06 thiếu yêu cầu tập 5", cm(lambda c: c.update(YEU_CAU_RIENG_TAP=[])), "C06")
expect("C09 thiếu phan_biet", cm(lambda c: c["DAOCU"][0].update(phan_biet_en="")), "C09")
expect("C10 mâu thuẫn chưa đề xuất", cm(lambda c: c["MAU_THUAN_CAN_GIAI_QUYET"][0].update(de_xuat="")), "C10")
print("\n%d bài thử lỗi" % len(fails))
sys.exit(1 if fails else 0)
