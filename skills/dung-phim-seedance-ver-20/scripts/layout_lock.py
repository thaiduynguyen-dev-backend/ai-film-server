#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dựng khối LAYOUT LOCK (ver 18) từ Sổ bối cảnh và Sổ đồ vật: quan hệ vị trí bằng chữ, KHÔNG có tọa độ.

Dùng:
  python layout_lock.py --xlsx phim.xlsx --variant PreviewBackstage_Night_Intact

In ra: các dòng LAYOUT LOCK, câu thêm cho NEGATIVES, dòng Lighting của biến thể. `sinh_prompt.py` gọi hàm `build_lock` khi spec có `bien_the`.
Quy tắc dựng (mỗi dòng có nguồn trong sổ, không bịa):
  - vật CO_DINH có Hộp và Mặt tiếp cận: "chỗ cố định như trong ảnh; người chỉ đứng ở mặt <các mặt>; không ai đứng ở các mặt còn lại";
  - Vùng cấm đứng của biến thể: "không ai đứng hoặc đi qua: <tên vùng>";
  - vật Duy nhất có Vị trí đúng: "đúng một <vật> trong cả video, ở <vị trí đúng>; không nhân đôi, không chuyển chỗ trừ khi kịch bản có sự kiện".
Hiệu lực của khối này với Seedance là [CHƯA KIỂM CHỨNG]: so hai bản clip (có và không có) trước khi coi là chắc.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bo_canh_lib as L

SIDE = {"E": "east", "W": "west", "N": "north", "S": "south"}


def build_lock(variants, objects, ma):
    v = next((x for x in variants if x["ma"] == ma), None)
    if not v:
        return None
    lines, negs = [], []
    groups, ones = {}, []
    for o in objects:
        if o["bien_the"] and o["bien_the"] != ma:
            continue
        kws = L.split_kw(o["kw"])
        if not kws:
            continue
        name = kws[0]
        sides = "".join(s for s in "WENS" if s in o["mat"].upper())
        if o["loai"] == "CO_DINH" and o["hop"] and sides:
            groups.setdefault(sides, []).append(name)
        if o["duy_nhat"] in ("Có", "Co", "Yes") and o["vi_tri_dung"]:
            ones.append((name, L.split_kw(o["vi_tri_dung"])[0]))
            negs.append(f"no second {name}")
    for sides, names in groups.items():
        lst = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
        verb, pron = ("stays", "its") if len(names) == 1 else ("stay", "their")
        others = [s for s in "WENS" if s not in sides]
        txt = f"The {lst} {verb} fixed exactly as in the references; people stand only on {pron} {' and '.join(SIDE[s] for s in sides)} side"
        if len(sides) == 1:
            txt += f", never on {pron} {' or '.join(SIDE[s] for s in others)} side"
        lines.append(txt + ".")
    if ones:
        lst = ", ".join(f"one {n} ({w})" for n, w in ones)
        lines.append(f"There is exactly {lst} in the whole video; none is duplicated and none moves unless the action says so.")
    for rect in L.jparse(v["vung_cam"], []) or []:
        if len(rect) > 4:
            lines.append(f"Nobody stands or walks {rect[4]}.")
            negs.append(f"no one {rect[4]}")
    return {"lines": lines, "negs": negs, "lighting": v["lighting"], "variant": v}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--variant", required=True)
    a = ap.parse_args()
    from openpyxl import load_workbook
    wb = load_workbook(a.xlsx)
    r = build_lock(L.sheet_rows(wb, "Sổ bối cảnh") or [], L.sheet_rows(wb, "Sổ đồ vật") or [], a.variant)
    if not r:
        sys.exit(f"Không thấy biến thể {a.variant} trong Sổ bối cảnh")
    print("LAYOUT LOCK")
    print("\n".join(r["lines"]))
    print("\nNEGATIVES thêm:", ", ".join(r["negs"]) + ".")
    print("\n" + (r["lighting"] or "(biến thể chưa có Lighting)"))


if __name__ == "__main__":
    main()
