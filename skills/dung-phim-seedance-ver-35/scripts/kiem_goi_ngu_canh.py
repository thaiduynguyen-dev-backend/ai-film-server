#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm gói ngữ cảnh gửi Jenova trước khi hỏi tập N (ver 34). Chỉ ERROR hoặc ĐẠT.
C01 thiếu bảng · C02 SERIES thiếu mục/ô trống · C03 TAP_TOMTAT thiếu tập hoặc ô trống (tập < N phải đủ, kể cả ghi_chu_video; tập ≥ N: chỉ cần dàn ý)
C04 nhân vật thiếu NV_PROFILE hoặc NV_BIBLE (bộ trang phục phủ mọi tập 1..10) · C05 thiếu trạng thái cuối tập N-1 (≥ 3 dòng, có người và vật)
C06 thiếu yêu cầu riêng/YEU_CAU cho tập N · C07 BIMAT_SERIES thiếu · C08 LOI_JENOVA < 8 · C09 DAOCU thiếu phan_biet_en · C10 mâu thuẫn chưa có đề xuất
C11 địa điểm của tập đã quay thiếu ảnh/góc · C12 LUAT_THE_GIOI hoặc QUY_UOC_QUAY trống
Dùng: python kiem_goi_ngu_canh.py GOI.md --tap 5
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

TABLES = ["SERIES", "CAU_TRUC", "NV_PROFILE", "NV_BIBLE", "DIADIEM", "DAOCU", "BIMAT_SERIES", "TAP_TOMTAT", "TRANGTHAI_CUOI_TAP_TRUOC", "LUAT_THE_GIOI", "QUY_UOC_QUAY", "LOI_JENOVA", "MAU_THUAN_CAN_GIAI_QUYET", "YEU_CAU_RIENG_TAP"]
SERIES_KEYS = ["ten_phim", "logline", "the_loai_giong_dieu", "chu_de", "phong_cach_hinh_anh", "thi_truong", "the_gioi", "ngon_ngu_thoai", "so_tap", "thoi_luong_tap", "dieu_cam", "muc_nhay_cam", "chuan_thoai", "ket_cuc_du_kien", "quy_uoc_san_xuat"]
TOMTAT_FULL = ["ten", "dien_bien", "dia_diem", "bi_mat_moi", "dao_chieu", "thoai_mo", "cau_treo", "trang_thai"]


def run(spec, tap):
    E = []
    for t in TABLES:
        if not spec.get(t):
            E.append("C01 thiếu bảng %s" % t)
    sr = {str(r["muc"]): r.get("noi_dung") for r in spec.get("SERIES", [])}
    for k in SERIES_KEYS:
        if not sr.get(k) or len(str(sr[k])) < (2 if k == "so_tap" else 10):
            E.append("C02 SERIES thiếu hoặc quá ngắn: %s" % k)
    tt = {int(r["tap"]): r for r in spec.get("TAP_TOMTAT", []) if r.get("tap") not in (None, "")}
    total = int(re.search(r"\d+", str(sr.get("so_tap") or "10")).group())
    for n in range(1, total + 1):
        r = tt.get(n)
        if not r:
            E.append("C03 TAP_TOMTAT thiếu tập %d" % n)
            continue
        need = TOMTAT_FULL if n < tap else ["ten", "dien_bien", "dia_diem", "thoai_mo", "cau_treo"]
        for c in need:
            if not r.get(c):
                E.append("C03 tập %d: ô '%s' trống" % (n, c))
        if n < tap and str(r.get("trang_thai", "")).startswith("da_quay") and not r.get("ghi_chu_video"):
            E.append("C03 tập %d: đã quay nhưng thiếu ghi_chu_video (video thật khác kịch bản ở đâu)" % n)
    prof = {str(r["nhan_vat"]) for r in spec.get("NV_PROFILE", [])}
    bib = {}
    for r in spec.get("NV_BIBLE", []):
        bib.setdefault(str(r["nhan_vat"]), []).append(r)
    for p in sorted(prof):
        if p not in bib:
            E.append("C04 %s có NV_PROFILE nhưng thiếu NV_BIBLE (nhân vật phụ và nhóm đồng phục cũng cần một dòng)" % p)
    for p, rows in bib.items():
        cover = set()
        for r in rows:
            cover |= set(range(int(r["tap_tu"]), int(r["tap_den"]) + 1))
        appear = [int(x) for x in re.findall(r"\d+", str(next((q.get("tap_xuat_hien") for q in spec["NV_PROFILE"] if str(q["nhan_vat"]) == p), "")))]
        miss = [x for x in appear if x not in cover]
        if miss:
            E.append("C04 %s: tập %s xuất hiện nhưng chưa có bộ trang phục" % (p, miss))
    prev = [r for r in spec.get("TRANGTHAI_CUOI_TAP_TRUOC", []) if r.get("tap") == tap - 1]
    if tap > 1:
        kinds = {str(r["thuc_the"]) for r in prev}
        props = {str(r["id"]) for r in spec.get("DAOCU", [])}
        if len(prev) < 3 or not (kinds & {str(r["nhan_vat"]) for r in spec.get("NV_PROFILE", [])}) or not (kinds & props):
            E.append("C05 TRANGTHAI_CUOI_TAP_TRUOC tập %d: cần ≥ 3 dòng gồm cả người và đạo cụ" % (tap - 1))
        for r in prev:
            if r.get("x") in (None, "") and str(r["thuc_the"]) in {str(q["nhan_vat"]) for q in spec.get("NV_PROFILE", [])}:
                E.append("C05 %s thiếu vị trí (x, y)" % r["thuc_the"])
    if not [r for r in spec.get("YEU_CAU_RIENG_TAP", []) if r.get("tap") == tap]:
        E.append("C06 thiếu YEU_CAU_RIENG_TAP cho tập %d (ghi 'không có' nếu không có)" % tap)
    if len(spec.get("BIMAT_SERIES", [])) < 3:
        E.append("C07 BIMAT_SERIES quá ít")
    if len(spec.get("LOI_JENOVA", [])) < 8:
        E.append("C08 LOI_JENOVA cần ≥ 8 dòng")
    for r in spec.get("DAOCU", []):
        if not r.get("phan_biet_en"):
            E.append("C09 DAOCU %s thiếu phan_biet_en" % r["id"])
    for r in spec.get("MAU_THUAN_CAN_GIAI_QUYET", []):
        if not r.get("de_xuat"):
            E.append("C10 mâu thuẫn %s chưa có đề xuất" % r["id"])
    for r in spec.get("DIADIEM", []):
        done = {int(x) for x in re.findall(r"\d+", str(r.get("tap") or ""))}
        if done and min(done) < tap and not r.get("goc_phong"):
            E.append("C11 địa điểm %s thiếu goc_phong" % r["id"])
    for t in ("LUAT_THE_GIOI", "QUY_UOC_QUAY"):
        if spec.get(t) and any(not list(r.values())[0] for r in spec[t]):
            E.append("C12 %s có ô trống" % t)
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("goi"); ap.add_argument("--tap", type=int, required=True)
    a = ap.parse_args()
    spec = L.parse_tables(open(a.goi, encoding="utf-8").read())
    sys.exit(L.report(run(spec, a.tap), "gói ngữ cảnh cho tập %d ĐẠT" % a.tap))


if __name__ == "__main__":
    main()
