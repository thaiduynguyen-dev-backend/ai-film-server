#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đọc gói spec của Jenova (bảng markdown theo `references/v33-spec.md`) -> kiểm đủ bảng, đủ cột -> in báo cáo, ghi JSON.
Jenova chỉ để tham khảo; Claude sửa gói trước khi dùng. Bảng thiếu hoặc cột thiếu: báo để nhờ Jenova bổ sung hoặc Claude tự dựng.
Dùng: python doc_goi_jenova.py GOI.md [--out spec.json]
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

REQ = {
    "VATMOC": ["id", "ten", "loai", "x1", "y1", "x2", "y2", "z1", "z2", "mo_ta"],
    "PHONG_THUOCTINH": ["vat", "thuoc_tinh", "gia_tri"],
    "NHANVAT_DAOCU": ["id", "loai", "ten_asset", "tu_khoa", "phan_biet_en"],
    "SHOT": ["clip", "shot", "giay", "cam_x", "cam_y", "cam_z", "nhin_vao", "nghieng_do", "ong_kinh_mm", "co_canh", "chuyen_dong", "diem_ket", "nguoi_noi", "nguoi_trong_khung",
             "thay_duoc", "khong_duoc_thay", "co_canh_en", "chuyen_dong_en", "diem_ket_en", "y_do", "su_kien_dau_s",
             "co_canh_loai", "goc_may", "so_nguoi_trong_khung", "chuc_nang_kich_tinh", "ly_do_chon"],
    "MATRAN": ["clip", "shot", "thuc_the", "x", "y", "huong", "nhin", "tay_trai", "tay_phai", "trang_thai", "tu_the", "nguyen_nhan", "trang_thai_en"],
    "DIENXUAT": ["clip", "shot", "nhan_vat", "thoai", "cam_xuc", "nhin", "mat", "than", "tay", "chuyen_dong", "giong", "bat_dau_s", "ket_thuc_s", "phan_ung_nguoi_nghe",
                 "vi_dong", "hanh_dong_giua_thoai", "bien_doi_theo_giay"],
    "KICHTINH": ["clip", "muc_tieu", "tro_ngai", "buoc_ngoat", "bi_lo", "canh_cuoi", "am_thanh_moc"],
    "PHONG_ANH": ["id", "cam_x", "cam_y", "cam_z", "nhin_vao", "nghieng_do", "ong_kinh_mm", "khung", "thay_duoc", "khong_duoc_thay"],
    "DIPCHUYEN": ["clip", "shot", "nhan_vat", "tu_x", "tu_y", "den_x", "den_y", "bat_dau_s", "ket_thuc_s", "kieu", "duong_di_en", "ly_do"],
    "DUONGCAMXUC": ["clip", "giay_tu", "giay_den", "nhan_vat", "cam_xuc", "cuong_do"],
    "TRANGPHUC": ["clip", "nhan_vat", "bo_trang_phuc", "mo_ta_en"],
    "AMTHANH": ["clip", "shot", "am_thanh_en", "nguon", "giay"],
    "BIMAT": ["clip", "thong_tin_id", "nguoi_biet_moi", "kenh"],
    "NV_MOI": ["nhan_vat", "ten_asset", "tuoi_nhom", "goc_net_mat", "chieu_cao_build", "dau_hieu", "kinh_mat", "bo_trang_phuc", "mo_ta_en", "anh_sang"],
    "NOITAP": ["thuc_the", "vi_tri_x", "vi_tri_y", "tay_trai", "tay_phai", "trang_thai", "cung_dia_diem", "ly_do_cat"],
}
OPTIONAL_EMPTY = {"VATMOC": {"mo_ta"}, "MATRAN": {"x", "y", "huong", "nhin", "tay_trai", "tay_phai", "trang_thai", "tu_the", "nguyen_nhan", "trang_thai_en"},
                  "SHOT": {"cam_x", "cam_y", "cam_z", "nhin_vao", "nghieng_do", "ong_kinh_mm", "diem_ket", "diem_ket_en", "nguoi_noi", "nguoi_trong_khung", "thay_duoc", "khong_duoc_thay",
                           "co_canh_en", "chuyen_dong_en", "y_do", "su_kien_dau_s", "co_canh_loai", "goc_may", "so_nguoi_trong_khung", "chuc_nang_kich_tinh", "ly_do_chon", "co_canh", "chuyen_dong"},
                  "NHANVAT_DAOCU": {"phan_biet_en", "net_ve_en", "cao_dung", "cao_ngoi"}, "PHONG_ANH": {"thay_duoc", "khong_duoc_thay"}, "PHONG_THUOCTINH": set(),
                  "DIENXUAT": {"chuyen_dong", "phan_ung_nguoi_nghe"}, "NOITAP": {"tay_trai", "tay_phai", "ly_do_cat"}, "NV_MOI": {"dau_hieu"}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("goi"); ap.add_argument("--out")
    a = ap.parse_args()
    spec = L.parse_tables(open(a.goi, encoding="utf-8").read())
    spec.pop("SPEC", None)
    miss = []
    for t, cols in REQ.items():
        rows = spec.get(t)
        if not rows:
            if t != "NV_MOI":
                miss.append("thiếu bảng %s" % t)
            continue
        have = set(rows[0].keys())
        for c in cols:
            if c not in have:
                miss.append("bảng %s thiếu cột %s" % (t, c))
    for t, rows in spec.items():
        print("%-16s %d dòng" % (t, len(rows)))
        free = OPTIONAL_EMPTY.get(t)
        if free is None:
            continue
        for i, r in enumerate(rows, start=1):
            if t == "SHOT" and r.get("nen") == 1:
                continue
            for c in REQ.get(t, []):
                if c in r and c not in free and r[c] in (None, ""):
                    miss.append("bảng %s dòng %d: ô '%s' trống" % (t, i, c))
    if a.out:
        json.dump(spec, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Đã ghi " + a.out)
    sys.exit(L.report(["GÓI THIẾU: " + m for m in miss], "gói đủ bảng và cột"))


if __name__ == "__main__":
    main()
