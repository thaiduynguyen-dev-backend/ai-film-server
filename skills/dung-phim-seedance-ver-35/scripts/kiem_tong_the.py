#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bảng tổng ver 34: chạy mọi kiểm trên spec cho từng clip, in bảng clip x nhóm kiểm. Chỉ ĐẠT/LỖI.
Nhóm: G gói (doc_goi_jenova) · V34 chi tiết (kiem_goi_v34) · H hình học · T ma trận · D diễn xuất · K kịch tính · P phòng
Dùng: python kiem_tong_the.py SPEC.md [--clip C] [--kich-ban f] [--tap-truoc spec_truoc.md] [--phong-prompt id=file ...] [--chi-tiet]
Prompt video, storyboard, ảnh: dùng kiem_v33.py cho từng clip (cổng 10 dòng).
"""
import argparse, io, os, sys, contextlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
import kiem_hinh_hoc as H, kiem_ma_tran as T, kiem_dien_xuat as D, kiem_kich_tinh as K, kiem_phong as P, kiem_goi_v34 as G

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip"); ap.add_argument("--kich-ban"); ap.add_argument("--tap-truoc")
    ap.add_argument("--phong-prompt", action="append", default=[]); ap.add_argument("--chi-tiet", action="store_true")
    a = ap.parse_args()
    spec = L.load_spec(a.spec)
    truoc = L.load_spec(a.tap_truoc) if a.tap_truoc else None
    pr = {}
    for x in a.phong_prompt:
        c, f = x.split("=", 1)
        pr[c] = open(f, encoding="utf-8").read()
    clips = [a.clip] if a.clip else sorted({str(s["clip"]) for s in spec["SHOT"] if s.get("nen") != 1})
    # G: bảng/cột/ô trống (chỉ md)
    g = []
    if a.spec.endswith(".md"):
        r = subprocess.run([sys.executable, os.path.join(HERE, "doc_goi_jenova.py"), a.spec], capture_output=True, text=True)
        g = [x for x in r.stdout.splitlines() if x.startswith("[ERROR]")]
    cols = ["G", "V34", "H", "T", "D", "K", "P"]
    res = {}
    for c in clips:
        v34 = G.run(spec, c, a.kich_ban, truoc)
        h, rr, _ = H.run(spec, c)
        res[c] = {"G": g if c == clips[0] else [], "V34": v34, "H": h, "T": T.run(spec) if c == clips[0] else [], "D": D.run(spec, c, {}), "K": K.run(spec, c), "P": (P.run(spec, pr) if pr and c == clips[0] else [])}
    print("%-8s " % "clip" + " ".join("%-5s" % x for x in cols))
    bad = 0
    for c in clips:
        print("%-8s " % c + " ".join("%-5s" % ("ĐẠT" if not res[c][x] else "LỖI(%d)" % len(res[c][x])) for x in cols))
        bad += sum(1 for x in cols if res[c][x])
    if a.chi_tiet or bad:
        for c in clips:
            for x in cols:
                for e in res[c][x]:
                    print("[ERROR] %s/%s %s" % (c, x, e.replace("[ERROR] ", "")))
    print("=> " + ("TOÀN TẬP ĐẠT" if not bad else "CÒN %d nhóm lỗi" % bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
