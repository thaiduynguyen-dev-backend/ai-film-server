#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cổng trước khi chạy video (ver 33, thêm dòng 11 của ver 34). Chạy mọi kiểm trên spec của một clip và in bảng ĐẠT/LỖI/BỎ QUA.
 1 ảnh đã duyệt (cần --xlsx)        2 prompt storyboard      3 hình học camera       4 ma trận kế thừa      5 diễn xuất
 6 kịch tính và nhịp               7 prompt video (M01-M19)  8 asset đính kèm đủ      9 giọng đúng người nói  10 độ dài ký tự
Dùng: python kiem_v33.py SPEC.md --clip T4C04 [--storyboard sb.txt] [--first-shot 1] [--prompt prompt.txt --total 15 [--cho-phep-tinh]]
      [--phong-prompt BietthuGocA=a.txt ...] [--xlsx FILE.xlsx]
"""
import argparse, io, os, re, subprocess, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
import kiem_goi_v34 as G34, kiem_hinh_hoc as H, kiem_ma_tran as T, kiem_dien_xuat as D, kiem_kich_tinh as K, kiem_phong as P, kiem_storyboard as S

HERE = os.path.dirname(os.path.abspath(__file__))


def images_ok(xlsx, names):
    from openpyxl import load_workbook
    wb = load_workbook(xlsx, data_only=True)
    ws = wb["Ảnh tham chiếu"]
    hdr = None
    st = {}
    for row in ws.iter_rows(values_only=True):
        if row and "Tên asset" in [str(c) for c in row if c]:
            hdr = [str(c) if c else "" for c in row]
            continue
        if hdr and row:
            d = dict(zip(hdr, row))
            nm = d.get("Tên asset")
            if nm:
                st[str(nm)] = str(d.get("Trạng thái") or "")
    bad = [n for n in names if not st.get(n, "").lower().startswith("đã duyệt")]
    return ["ảnh chưa duyệt hoặc không có: " + ", ".join(bad)] if bad else []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip", required=True)
    ap.add_argument("--storyboard"); ap.add_argument("--first-shot", type=int, default=1)
    ap.add_argument("--prompt"); ap.add_argument("--total", type=float); ap.add_argument("--cho-phep-tinh", action="store_true")
    ap.add_argument("--phong-prompt", action="append", default=[]); ap.add_argument("--xlsx")
    a = ap.parse_args()
    spec = L.load_spec(a.spec)
    pr = {}
    for x in a.phong_prompt:
        c, f = x.split("=", 1)
        pr[c] = open(f, encoding="utf-8").read()
    rows = []
    ptxt = open(a.prompt, encoding="utf-8").read() if a.prompt else None
    refs = set(re.findall(r"@([A-Za-z0-9]+)", ptxt.split("【Subjects")[0])) if ptxt else set()

    def add(i, name, errs, skip=False):
        rows.append((i, name, "BỎ QUA" if skip else ("ĐẠT" if not errs else "LỖI"), errs))

    if a.xlsx and ptxt:
        add(1, "ảnh đã duyệt", images_ok(a.xlsx, sorted(r for r in refs if not r.endswith("Voice"))))
    else:
        add(1, "ảnh đã duyệt", [], True)
    if a.storyboard:
        add(2, "prompt storyboard", S.run(spec, a.clip, open(a.storyboard, encoding="utf-8").read(), a.first_shot))
    else:
        add(2, "prompt storyboard", [], True)
    E, R, _ = H.run(spec, a.clip)
    add(3, "hình học camera và phòng", E + (P.run(spec, pr) if pr else []))
    add(4, "ma trận kế thừa", T.run(spec))
    add(5, "diễn xuất", D.run(spec, a.clip, {a.clip: ptxt} if ptxt else {}))
    add(6, "kịch tính và nhịp", K.run(spec, a.clip))
    add(11, "gói chi tiết ver 34 (G/K/B/N/S/A/H07+/M/E/D07+)", G34.run(spec, a.clip))
    if ptxt:
        cmd = [sys.executable, os.path.join(HERE, "kiem_mau_vang.py"), a.prompt] + (["--total", str(a.total)] if a.total else []) + (["--cho-phep-tinh"] if a.cho_phep_tinh else [])
        out = subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()
        errs = [x for x in out if x.startswith("[ERROR]")]
        add(7, "prompt video (M01-M19)", [e for e in errs if not re.search(r"M08|M17", e)])
        names = {str(r["ten_asset"]) for r in spec["NHANVAT_DAOCU"]}
        extra = [r for r in refs if not r.endswith("Voice") and not r.startswith("Storyboard") and not r.startswith("Bietthu") and r not in names]
        add(8, "asset đính kèm", ["@%s không có trong NHANVAT_DAOCU/ảnh phòng/storyboard" % r for r in extra])
        add(9, "giọng đúng người nói", [e for e in errs if "M17" in e])
        add(10, "độ dài ký tự", [e for e in errs if "M08" in e])
    else:
        for i, n in ((7, "prompt video (M01-M19)"), (8, "asset đính kèm"), (9, "giọng đúng người nói"), (10, "độ dài ký tự")):
            add(i, n, [], True)
    bad = 0
    for i, n, s, errs in rows:
        print("%2d. %-26s %s" % (i, n, s))
        for e in errs:
            print("      [ERROR] " + e)
        bad += 1 if s == "LỖI" else 0
    for r in R:
        print("[RỦI RO] " + r)
    print("=> " + ("CỔNG MỞ: đủ điều kiện chạy video" if bad == 0 else "CỔNG ĐÓNG: %d mục lỗi" % bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
