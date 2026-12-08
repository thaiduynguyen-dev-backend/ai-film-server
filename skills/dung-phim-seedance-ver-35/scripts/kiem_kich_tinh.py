#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm khung kịch tính và nhịp (ver 33). Chỉ ERROR hoặc ĐẠT. Kiểm cấu trúc; gay cấn thật sự là việc của người xem.
  K01 mỗi clip có đủ KICHTINH: muc_tieu, tro_ngai, buoc_ngoat, bi_lo, canh_cuoi, am_thanh_moc.
  K02 sự kiện đầu tiên (thoại hoặc su_kien_dau_s của shot 1) trong 1.5 s đầu clip.
  K03 thoại cuối kết thúc cách hết clip không quá 1.5 s (khoảng lặng cuối).
  K04 không có 3 shot liền nhau cùng cỡ cảnh.
  K05 số giây trung bình mỗi shot từ 2 đến 5.5.
  K06 mỗi shot có chuyen_dong là chuyển động thật (push, pull, dolly, handheld, pan, tilt, tracking, follow, truck...) hoặc ghi 'tĩnh vì ...'.
  K07 mỗi shot có y_do (chức năng kịch tính).
  K08 clip 4 đến 15 s.
Dùng: python kiem_kich_tinh.py SPEC.md [--clip T4C04]
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

MOVE = re.compile(r"push|pull|dolly|handheld|cầm tay|pan\b|lia|tilt|tracking|follow|truck|trượt|đẩy|kéo|đi theo|orbit|crane", re.I)
KT = ["muc_tieu", "tro_ngai", "buoc_ngoat", "bi_lo", "canh_cuoi", "am_thanh_moc"]


def run(spec, clip=None):
    E = []
    shots = [s for s in sorted(spec["SHOT"], key=L.key) if s.get("nen") != 1 and (not clip or str(s["clip"]) == clip)]
    clips = sorted({str(s["clip"]) for s in shots})
    kt = {str(r["clip"]): r for r in spec.get("KICHTINH", [])}
    dl = {}
    for r in spec.get("DIENXUAT", []):
        dl.setdefault(str(r["clip"]), []).append(r)
    for c in clips:
        cs = [s for s in shots if str(s["clip"]) == c]
        tot = sum(float(s["giay"]) for s in cs)
        if not L.clip_duration_ok(tot):
            E.append("K08 %s: tổng %.1f s, phải 4 đến 15 s" % (c, tot))
        if not 2 <= tot / len(cs) <= 5.5:
            E.append("K05 %s: trung bình %.1f s/shot, ngoài 2 đến 5.5" % (c, tot / len(cs)))
        row = kt.get(c)
        if not row:
            E.append("K01 %s: thiếu dòng KICHTINH" % c)
        else:
            for f in KT:
                if row.get(f) in (None, ""):
                    E.append("K01 %s: KICHTINH thiếu %s" % (c, f))
        first = []
        if cs[0].get("su_kien_dau_s") not in (None, ""):
            first.append(float(cs[0]["su_kien_dau_s"]))
        for r in dl.get(c, []):
            if r.get("bat_dau_s") is not None:
                first.append(float(r["bat_dau_s"]))
        if not first or min(first) > 1.5:
            E.append("K02 %s: sự kiện đầu tiên ở %s s, phải trong 1.5 s đầu" % (c, ("%.1f" % min(first)) if first else "?"))
        ends = [float(r["ket_thuc_s"]) for r in dl.get(c, []) if r.get("ket_thuc_s") is not None]
        if ends and tot - max(ends) > 1.5:
            E.append("K03 %s: im lặng cuối %.1f s sau thoại cuối, tối đa 1.5 s" % (c, tot - max(ends)))
        for i in range(2, len(cs)):
            a, b, d = (str(cs[j].get("co_canh") or "").strip().lower() for j in (i - 2, i - 1, i))
            if a and a == b == d:
                E.append("K04 %s: shot %d, %d, %d cùng cỡ cảnh '%s'" % (c, i - 1, i, i + 1, a))
        for s in cs:
            mv = str(s.get("chuyen_dong") or "")
            if not (MOVE.search(mv) or mv.lower().startswith("tĩnh vì")):
                E.append("K06 %s s%d: chuyen_dong '%s' không phải chuyển động máy (ghi 'tĩnh vì ...' nếu cố ý)" % (c, s["shot"], mv))
            if not str(s.get("y_do") or "").strip():
                E.append("K07 %s s%d: thiếu y_do" % (c, s["shot"]))
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip")
    a = ap.parse_args()
    sys.exit(L.report(run(L.load_spec(a.spec), a.clip), "kịch tính và nhịp"))


if __name__ == "__main__":
    main()
