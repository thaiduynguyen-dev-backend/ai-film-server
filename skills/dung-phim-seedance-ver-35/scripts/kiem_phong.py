#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm bộ ảnh bối cảnh hai góc phòng (ver 33). Chỉ ERROR hoặc ĐẠT. Ảnh vẫn phải xem bằng mắt; script chỉ kiểm sơ đồ và prompt.
  P01 prompt ảnh phòng không có từ la bàn (north, south, east, west).
  P02 mỗi vật mốc phải được ít nhất một trong các góc nhìn thấy (>=15%).
  P03 mỗi vật mốc thấy được trong một góc (>=15%) phải được nhắc trong prompt của góc đó (theo từ khóa trong tên).
  P04 mặt bàn quay về phía máy: nếu là mặt trơn thì prompt phải có 'plain' và 'no drawers'/'without drawers'; nếu là mặt ngăn kéo thì prompt phải có 'drawer'.
  P05 thay_duoc khai của PHONG_ANH phải khớp hình học (>=15%).
Dùng: python kiem_phong.py SPEC.md [--prompt BietthuGocA=file.txt --prompt BietthuGocB=file.txt]
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L


def run(spec, prompts):
    E = []
    pts = L.build_points(spec)
    lms = {str(l["id"]): l for l in spec["VATMOC"]}
    attrs = {(r["vat"], r["thuoc_tinh"]): r["gia_tri"] for r in spec.get("PHONG_THUOCTINH", [])}
    cover = {lid: False for lid in lms}
    for v in spec.get("PHONG_ANH", []):
        vid = str(v["id"])
        sh = dict(v); sh["cam_x"], sh["cam_y"], sh["cam_z"] = v["cam_x"], v["cam_y"], v["cam_z"]
        cam = L.cam_from_shot(sh, pts)
        vis = {lid: L.landmark_visibility(cam, l)[0] for lid, l in lms.items()}
        for lid, f in vis.items():
            if f >= 0.15:
                cover[lid] = True
        for lid in L.split(v.get("thay_duoc")):
            if lid in vis and vis[lid] < 0.15:
                E.append("P05 %s: khai thấy %s nhưng hình học chỉ thấy %.0f%%" % (vid, lid, vis[lid] * 100))
        p = prompts.get(vid)
        if p is None:
            continue
        if L.COMPASS.search(p):
            E.append("P01 %s: prompt có từ la bàn: %s" % (vid, L.COMPASS.search(p).group(0)))
        low = p.lower()
        for lid, f in vis.items():
            if f >= 0.15:
                words = [w for w in re.findall(r"[a-z]{4,}", lms[lid]["ten"].lower()) if w not in ("with", "tall", "full", "height", "double")]
                if words and not any(w in low for w in words):
                    E.append("P03 %s: %s thấy được trong góc này nhưng prompt không nhắc (%s)" % (vid, lid, "/".join(words)))
        ban = lms.get("ban")
        if ban:
            cx, cy = (float(ban["x1"]) + float(ban["x2"])) / 2, (float(ban["y1"]) + float(ban["y2"])) / 2
            tgt = attrs.get(("ban", "mat_tron_huong_ve"))
            if tgt and tgt in pts:
                dx, dy = pts[tgt][0] - cx, pts[tgt][1] - cy
                plain_faces_cam = (cam.x - cx) * dx + (cam.y - cy) * dy > 0
                if plain_faces_cam:
                    if "plain" not in low or not re.search(r"(no|without) drawers", low):
                        E.append("P04 %s: mặt bàn quay về máy là mặt TRƠN; prompt phải ghi 'plain' và 'no drawers'" % vid)
                elif "drawer" not in low:
                    E.append("P04 %s: mặt bàn quay về máy là mặt NGĂN KÉO; prompt phải ghi 'drawer'" % vid)
    for lid, ok in cover.items():
        if not ok:
            E.append("P02 %s: không góc nào trong PHONG_ANH thấy được vật này" % lid)
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--prompt", action="append", default=[])
    a = ap.parse_args()
    pr = {}
    for x in a.prompt:
        c, f = x.split("=", 1)
        pr[c] = open(f, encoding="utf-8").read()
    sys.exit(L.report(run(L.load_spec(a.spec), pr), "bối cảnh"))


if __name__ == "__main__":
    main()
