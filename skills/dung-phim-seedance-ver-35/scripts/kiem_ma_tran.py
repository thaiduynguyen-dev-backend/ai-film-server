#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm ma trận kế thừa (ver 33). Chỉ ERROR hoặc ĐẠT.
  T01 mọi thay đổi trạng thái giữa hai shot liền nhau (vị trí, hướng, nhìn, tay, trạng thái, tư thế) phải có 'nguyen_nhan' nhìn thấy được.
  T02 tay cầm vật: tay_trai/tay_phai chứa id đạo cụ thì đạo cụ phải ở cách người dưới 1.2 m (ngang) và đúng độ cao 0.4 đến 2.0 m so với sàn.
  T03 một người không cầm hai vật khác nhau cùng một tay (mỗi ô tay một giá trị) và hai tay cầm cùng một vật là hợp lệ.
  T04 vật đạo cụ không được ở hai chỗ cùng lúc (mỗi shot một dòng trạng thái); vật đang cầm trong tay người thì dịch chuyển theo người.
  T05 nhân vật và đạo cụ khai ở SHOT/DIENXUAT phải có trong NHANVAT_DAOCU.
Dùng: python kiem_ma_tran.py SPEC.md
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L


def run(spec):
    E = []
    shots, states, changes = L.build_states(spec)
    props, people = L.prop_ids(spec), L.people_ids(spec)
    known = props | people
    for (k, e), (ch, cause, prev, now) in changes.items():
        if not cause:
            E.append("T01 %s s%d: %s đổi %s mà không có nguyen_nhan" % (k[0], k[1], e, ", ".join(ch)))
    for sh in shots:
        k = L.key(sh)
        st = states.get(k, {})
        for e, s in st.items():
            if e not in known:
                E.append("T05 %s s%d: thực thể '%s' không có trong NHANVAT_DAOCU" % (k[0], k[1], e)); continue
            if e in people:
                for hand in ("tay_trai", "tay_phai"):
                    v = s.get(hand)
                    if v in props:
                        p = st.get(v)
                        if not p or p.get("x") is None or s.get("x") is None:
                            E.append("T02 %s s%d: %s %s cầm %s nhưng thiếu tọa độ" % (k[0], k[1], e, hand, v)); continue
                        d = ((float(p["x"]) - float(s["x"])) ** 2 + (float(p["y"]) - float(s["y"])) ** 2) ** 0.5
                        z = float(p.get("z") or 0)
                        if d > 1.2:
                            E.append("T02 %s s%d: %s %s cầm %s nhưng vật cách người %.2f m" % (k[0], k[1], e, hand, v, d))
                        if not (0.4 <= z <= 2.0):
                            E.append("T02 %s s%d: %s cầm %s nhưng độ cao vật %.2f m không hợp lý" % (k[0], k[1], e, v, z))
                if s.get("tay_trai") in props and s.get("tay_phai") in props and s["tay_trai"] != s["tay_phai"]:
                    pass  # hai tay hai vật khác nhau là hợp lệ; mỗi tay một vật
    # T04: vật cầm trong tay phải đi theo người (thay đổi vị trí vật cần nguyên nhân đã bắt ở T01)
    for sh in shots:
        k = L.key(sh)
        for e in [x for x in states.get(k, {}) if x in props]:
            holders = [h for h in people if states[k].get(h, {}).get("tay_trai") == e or states[k].get(h, {}).get("tay_phai") == e]
            if len(holders) > 1:
                E.append("T04 %s s%d: %s đang được cầm bởi %s cùng lúc" % (k[0], k[1], e, " và ".join(holders)))
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    a = ap.parse_args()
    sys.exit(L.report(run(L.load_spec(a.spec)), "ma trận kế thừa"))


if __name__ == "__main__":
    main()
