#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm mặt bằng nhà nhiều phòng (ver 25, B09 đến B11). Chỉ ERROR hoặc ĐẠT. Không có tab 'Sổ mặt bằng' thì ĐẠT (phim một phòng).

Dùng:  python kiem_mat_bang.py --xlsx phim.xlsx
  B09 mỗi cửa (CUA) có hai phòng (PHONG) cùng nhà ở hai đầu, hai tường đối nhau (E-W, N-S), chiều mở, ảnh phía sau cửa có trong tab Ảnh tham chiếu và đã duyệt.
  B10 mỗi chuyến đi (DI) từ phòng A đến phòng B đi qua một cửa có thật nối đúng hai phòng đó (hoặc có phòng chung kề nhau theo chuỗi cửa).
  B11 mọi phòng cùng nhà dùng chung một Khối phong cách (không để trống, không khác nhau).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bo_canh_lib as L

OPP = {"E": "W", "W": "E", "N": "S", "S": "N"}


def check(wb):
    rows = L.sheet_rows(wb, "Sổ mặt bằng")
    if not rows:
        return []
    errs = []
    rooms = {(r["nha"], r["a"]): r for r in rows if r["loai"].upper() == "PHONG"}
    doors = {r["ma"]: r for r in rows if r["loai"].upper() == "CUA"}
    assets = L.image_assets(wb)
    for d in doors.values():
        for side in ("a", "b"):
            if (d["nha"], d[side]) not in rooms:
                errs.append(f"B09 cửa {d['ma']}: phòng '{d[side]}' (nhà {d['nha']}) chưa có dòng PHONG")
        ta, tb = d["tuong_a"].upper(), d["tuong_b"].upper()
        if OPP.get(ta) != tb:
            errs.append(f"B09 cửa {d['ma']}: tường {ta or 'trống'} của {d['a']} và tường {tb or 'trống'} của {d['b']} không đối nhau (E-W hoặc N-S)")
        if d["chieu_mo"] not in ("vào trong", "ra ngoài"):
            errs.append(f"B09 cửa {d['ma']}: thiếu chiều mở (vào trong hoặc ra ngoài)")
        if not d["anh"]:
            errs.append(f"B09 cửa {d['ma']}: thiếu ảnh phía sau cửa")
        elif d["anh"] not in assets:
            errs.append(f"B09 cửa {d['ma']}: ảnh '{d['anh']}' chưa có trong tab Ảnh tham chiếu")
        elif assets[d["anh"]] != "Đã duyệt":
            errs.append(f"B09 cửa {d['ma']}: ảnh '{d['anh']}' chưa duyệt")
    for t in (r for r in rows if r["loai"].upper() == "DI"):
        ok = any({x["a"], x["b"]} == {t["a"], t["b"]} for x in doors.values() if x["nha"] == t["nha"])
        if t["tuong_a"] and t["tuong_a"] in doors:   # chỉ định cửa cụ thể
            x = doors[t["tuong_a"]]
            ok = {x["a"], x["b"]} == {t["a"], t["b"]}
        if not ok:
            errs.append(f"B10 chuyến đi {t['ma']}: từ {t['a']} đến {t['b']} không có cửa nối trực tiếp trong mặt bằng (thêm cửa, hoặc đi qua phòng trung gian và tách thành hai chuyến)")
    houses = {}
    for r in rooms.values():
        houses.setdefault(r["nha"], set()).add(r["phong_cach"])
    for h, st in houses.items():
        if "" in st or len(st) > 1:
            errs.append(f"B11 nhà {h}: các phòng chưa dùng chung một Khối phong cách ({sorted(st)})")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    a = ap.parse_args()
    from openpyxl import load_workbook
    errs = check(load_workbook(a.xlsx))
    for e in errs:
        print("[ERROR] " + e)
    print("=> ĐẠT" if not errs else f"=> {len(errs)} lỗi")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
