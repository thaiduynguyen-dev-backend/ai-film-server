#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chạy thử bộ kiểm ver 33 trên spec mẫu tập 4: bản gốc phải ĐẠT; mỗi bản bị phá phải báo đúng mã lỗi.
Dùng: python tests/chay_thu_ver33.py
"""
import copy, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import spec_lib as L
import kiem_hinh_hoc as H, kiem_ma_tran as T, kiem_dien_xuat as D, kiem_kich_tinh as K, kiem_phong as P, kiem_storyboard as S
import sinh_storyboard_v33 as G

SPEC = L.load_spec(os.path.join(ROOT, "assets", "spec_mau_tap4.md"))
fails = []


def expect(name, errs, code):
    ok = any(code in e for e in errs) if code else not errs
    print(("OK   " if ok else "LỖI ") + name + ("" if ok else "  -> " + str(errs[:3])))
    if not ok:
        fails.append(name)


def mut(fn):
    s = copy.deepcopy(SPEC)
    fn(s)
    return s


expect("gốc: hình học", H.run(SPEC)[0], None)
expect("gốc: ma trận", T.run(SPEC), None)
expect("gốc: diễn xuất", D.run(SPEC), None)
expect("gốc: kịch tính", K.run(SPEC), None)
expect("gốc: bối cảnh", P.run(SPEC, {}), None)
cs, panels, checks, kw, props, people = G.build(SPEC, "T4C04")
txt = G.HEAD.format(ratio="9:4", n=4, chars="Chloe; Martha", props="Props, identical in every panel where they appear: folder.") + "\n" + "\n".join(G.renum(p, i + 1) for i, p in enumerate(panels))
expect("gốc: storyboard", S.run(SPEC, "T4C04", txt), None)

# 1 máy nhìn về phía cửa nhưng khai không được thấy cửa
def m1(s):
    for r in s["SHOT"]:
        if r["clip"] == "T4C04" and r["shot"] == 1:
            r["nhin_vao"] = "cua"
expect("máy quay về cửa mà khai không thấy cửa -> H01", H.run(mut(m1))[0], "H01")
# 2 ống kính hẹp làm mất người
def m2(s):
    for r in s["SHOT"]:
        if r["clip"] == "T4C04" and r["shot"] == 3:
            r["ong_kinh_mm"] = 85
expect("85 mm ở 1.4 m làm mất Martha -> H03", H.run(mut(m2))[0], "H03")
# 3 shot quá ngắn cho thoại
def m3(s):
    for r in s["SHOT"]:
        if r["clip"] == "T4C04" and r["shot"] == 4:
            r["giay"] = 3
expect("shot 3 s cho 10 từ -> H05", H.run(mut(m3))[0], "H05")
# 4 ví đổi chỗ không nguyên nhân
def m4(s):
    s["MATRAN"].append({"clip": "T4C04", "shot": 3, "thuc_the": "Vihop", "x": 2.5, "y": 3.2, "z": 0.78, "trang_thai": "mo", "nguyen_nhan": None})
expect("ví đổi chỗ không nguyên nhân -> T01", T.run(mut(m4)), "T01")
# 5 tay trái cầm vật ở xa
def m5(s):
    for r in s["MATRAN"]:
        if r["clip"] == "T4C03" and r["thuc_the"] == "Vihop":
            r["x"], r["y"] = 5.0, 0.5
        if r["clip"] == "T4C04" and r["shot"] == 1 and r["thuc_the"] == "Martha":
            r["tay_trai"] = "Vihop"
expect("Martha cầm ví đang cách xa 3 m -> T02", T.run(mut(m5)), "T02")
# 6 diễn xuất tay sai
def m6(s):
    for r in s["DIENXUAT"]:
        if r["shot"] == 3:
            r["tay"] = "LEFT hand lifts the folder"
expect("tay trái nhấc hồ sơ trong khi ma trận là tay phải -> D03", D.run(mut(m6)), "D03")
# 7 lặp giọng
def m7(s):
    for r in s["DIENXUAT"]:
        r["giong"] = "cold"; r["cam_xuc"] = "lạnh"
expect("lặp cảm xúc 3 shot -> D05", D.run(mut(m7)), "D05")
# 8 camera tĩnh
def m8(s):
    for r in s["SHOT"]:
        if r["clip"] == "T4C04" and r["shot"] == 2:
            r["chuyen_dong"] = "tĩnh"
expect("camera tĩnh -> K06", K.run(mut(m8)), "K06")
# 9 góc phòng sai mặt bàn
txtA = "wide view; the desk shows a PLAIN panelled front with no drawers; fireplace, portrait, bookshelf, windows, tall windows desk."
expect("prompt phòng A đủ mặt trơn", P.run(SPEC, {"BietthuGocA": txtA}), None if False else "P03")  # thiếu một số vật -> P03 hoặc đạt
expect("prompt phòng có la bàn -> P01", P.run(SPEC, {"BietthuGocA": "looking north at the fireplace"}), "P01")
# 10 storyboard 9 ô
expect("sheet 9 ô sai tỉ lệ -> S01", S.run(SPEC, "T4C04", txt.replace("9:4", "81:16").replace("1 to 4", "1 to 9")), "S01")
expect("storyboard có @ -> S02", S.run(SPEC, "T4C04", txt + " @Chloe"), "S02")
# 11 prompt video
KM = os.path.join(ROOT, "scripts", "kiem_mau_vang.py")
base = open(os.path.join(ROOT, "assets", "mau_vang_t4c04_clip_le_4s.txt"), encoding="utf-8").read()
def run_mv(t, total=4, extra=()):
    open("/tmp/_mv.txt", "w", encoding="utf-8").write(t)
    r = subprocess.run([sys.executable, KM, "/tmp/_mv.txt", "--total", str(total)] + list(extra), capture_output=True, text=True)
    return r.stdout.splitlines()
expect("clip lẻ 4 s gốc đạt", [x for x in run_mv(base) if x.startswith("[ERROR]")], None)
expect("giọng Chloe đính kèm thừa -> M17", run_mv(base.replace("@MarthaVoice is Martha's voice.", "@MarthaVoice is Martha's voice. @ChloeVoice is Chloe's voice.")), "M17")
expect("la bàn -> M14", run_mv(base.replace("looking toward the fireplace wall", "looking north")), "M14")
expect("Static camera -> M15", run_mv(base.replace("slow push-in ending on Martha's face", "Static camera")), "M15")
expect("push-in thiếu ending on -> M16", run_mv(base.replace("slow push-in ending on Martha's face", "slow push-in")), "M16")
print("\n%d bài thử lỗi" % len(fails))
sys.exit(1 if fails else 0)
