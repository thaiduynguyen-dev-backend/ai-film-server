#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thử đột biến cho prompt ảnh nhân vật ver 35. Dùng: python tests/chay_thu_ver35.py"""
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import spec_lib as L
import sinh_anh_nhan_vat_v35 as S, kiem_anh_nhan_vat_v35 as K

fails = []


def expect(name, errs, code):
    ok = any(code in e for e in errs) if code else not errs
    print(("OK   " if ok else "LỖI ") + name + ("" if ok else "  -> " + str(errs[:3])))
    if not ok:
        fails.append(name)


NV = L.parse_tables(open(os.path.join(ROOT, "assets", "mau_nv_moi.md"), encoding="utf-8").read())
txt, f = S.build(NV, "Marcus")
props = ["glove", "clutch", "pen", "folder", "silver ring"]
expect("gốc", K.run(txt, props), None)
expect("I01 thiếu ô 3", K.run(txt.replace("PANEL 3", "PANEL X"), props), "I01")
expect("I02 ô 2 có đầu", K.run(txt.replace("HEAD AND NECK ARE ABSENT", "head is visible"), props), "I02")
expect("I03 ô 3 không đầu", K.run(txt.replace("HEAD INCLUDED", "head cropped"), props), "I03")
expect("I04 ô 1 không 3/4", K.run(txt.replace("three-quarter", "frontal"), props), "I04")
expect("I05 nền không xám", K.run(txt.replace("mid-grey", "white"), props), "I05")
expect("I06 đồ tháo được", K.run(txt.replace("black leather oxford shoes", "black oxford shoes and a black glove"), props), "I06")
expect("I07 chữ Việt", K.run(txt + " áo", props), "I07")
expect("I08 thiếu dòng cấm", K.run(txt.replace("Nothing else is worn or held", "ok"), props), "I08")
expect("I09 kính không khai", K.run(txt.replace("Glasses are part of this person's fixed look and are worn in all three views. ", ""), props), "I09")
r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "sinh_anh_nhan_vat_v35.py"), "--nguon", os.path.join(ROOT, "assets", "goi_ngu_canh_valoisheir_den_tap4.md"), "--nhan-vat", "Marcus", "--out", "/tmp/x.txt"], capture_output=True, text=True)
print(("OK   " if r.returncode != 0 else "LỖI ") + "hồ sơ thiếu thì không sinh prompt")
if r.returncode == 0:
    fails.append("hồ sơ thiếu")
print("\n%d bài thử lỗi" % len(fails))
sys.exit(1 if fails else 0)
