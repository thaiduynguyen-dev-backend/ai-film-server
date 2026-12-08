#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cắt sheet storyboard thành từng ô để xem kỹ (ver 33).
Tìm các đường viền dọc đen; không đủ thì chia đều. Ghi panel_1.png ... và in bảng kiểm nếu có --spec/--clip.
Dùng: python cat_panel.py SHEET.png N [--out-dir DIR] [--spec SPEC.md --clip T4C04]
"""
import argparse, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def find_cuts(arr, n):
    h, w = arr.shape
    dark = (arr < 90).mean(axis=0)
    cols = np.where(dark > 0.55)[0]
    groups, cur = [], []
    for c in cols:
        if cur and c - cur[-1] > 3:
            groups.append(cur); cur = []
        cur.append(c)
    if cur:
        groups.append(cur)
    centers = [int(np.mean(g)) for g in groups]
    return centers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet"); ap.add_argument("n", type=int)
    ap.add_argument("--out-dir", default="."); ap.add_argument("--spec"); ap.add_argument("--clip")
    a = ap.parse_args()
    im = Image.open(a.sheet).convert("RGB")
    g = np.asarray(im.convert("L"))
    cen = find_cuts(g, a.n)
    w = im.width
    boxes = []
    if len(cen) == 2 * a.n:
        for i in range(a.n):
            boxes.append((cen[2 * i], cen[2 * i + 1]))
    else:
        pw = w / a.n
        boxes = [(int(i * pw), int((i + 1) * pw)) for i in range(a.n)]
        print("Không tìm đủ viền (%d đường); chia đều." % len(cen))
    os.makedirs(a.out_dir, exist_ok=True)
    for i, (x0, x1) in enumerate(boxes, 1):
        p = os.path.join(a.out_dir, "panel_%d.png" % i)
        im.crop((x0, 0, x1, im.height)).save(p)
        print("%s  %dx%d  tỉ lệ %.3f (chuẩn 0.5625)" % (p, x1 - x0, im.height, (x1 - x0) / im.height))
    if a.spec and a.clip:
        import spec_lib as L
        from sinh_storyboard_v33 import build
        _, _, checks, _, _, _ = build(L.load_spec(a.spec), a.clip)
        for j, (k, facts, bg) in enumerate(checks[:a.n], 1):
            print("Ô %d (shot %d):" % (j, k[1]))
            for f in facts:
                print("  - " + f)
            print("  - hậu cảnh trái→phải: " + (", ".join(bg) or "-"))


if __name__ == "__main__":
    main()
