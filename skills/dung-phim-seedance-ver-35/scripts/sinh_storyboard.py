#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh prompt cho ChatGPT vẽ tờ STORYBOARD OUTLINE của một clip (ver 31, [GIẢ THUYẾT]: chưa chứng minh hiệu quả).

Dùng:  python sinh_storyboard.py --spec sb.json [--out sb_prompt.txt]

Tờ storyboard chỉ vẽ NGƯỜI và VẬT MỐC (một vật cố định, ví dụ cái bàn) để tham chiếu vị trí tương đối của nhân vật;
không vẽ tường, tranh, cửa, ghế, thảm. Một ô dọc 9:16 cho mỗi shot, xếp một hàng ngang; tỉ lệ ảnh theo số shot.
Đặc tả JSON:
  people [{name, cue}]   cue = nét hình dáng phân biệt (tóc, áo), không nói màu hay chi tiết mặt
  anchor                 vật mốc, ví dụ "long desk"
  panels [{text}]        mô tả từng ô theo thứ tự shot: cỡ cảnh, máy ở đâu, ai đứng đâu so với vật mốc và nhau, hướng quay, độ cao máy
Đính kèm khi nhờ ChatGPT: ảnh các nhân vật xuất hiện và ảnh bối cảnh có vật mốc (chỉ để nhận ra ai là ai).
"""
import argparse, json, sys

# tỉ lệ ảnh ngang theo số ô dọc 9:16 (khe trắng nhỏ giữa các ô)
RATIO = {1: "9:16 (portrait)", 2: "6:5", 3: "16:9", 4: "9:4", 5: "14:5", 6: "7:2", 7: "4:1", 8: "9:2"}


def build(sp):
    n = len(sp["panels"])
    ratio = RATIO.get(n, "%d:2 (about %.1f times as wide as tall)" % (round(n * 9 / 8.5 * 2), (9 * n + 0.5 * (n + 1)) / 17))
    cues = "; ".join("%s %s" % (p["name"], p["cue"]) for p in sp["people"])
    anchor = sp["anchor"]
    out = []
    out.append("Use the attached images only to tell the people apart. Do not copy their colours, lighting, textures or details.")
    out.append("")
    layout = ("a single portrait 9:16 panel" if n == 1 else "%d vertical 9:16 panels side by side in a single row" % n)
    out.append("Draw ONE storyboard sheet, aspect ratio %s, with %s, equal size, thin black panel borders, small white gutters, numbered 1 to %d in the top-left corner. Each panel shows one shot's camera angle." % (ratio, layout, n))
    out.append("")
    out.append("Style: extremely minimal black-outline blocking sketch on a plain white background, only thin clean contour lines. Draw ONLY the people and the %s and nothing else: no walls, no room, no floor, no windows, no doors, no pictures, no chairs, no carpet, no props except what a person holds. No colour, no shading, no hatching. MINIMUM DETAIL: faces are blank (no eyes, no nose, no mouth; profile views show only the plain outline of the face); hair is one smooth outline shape with no individual strands; no buttons, no pockets, no tie, no lapel stitching, no wrinkles, no ear detail, no beard texture, no shoes; hands are simple clean shapes; no line that does not show a position. People are plain silhouettes told apart only by shape: %s. The %s is drawn as a plain box outline (top edge and front edge only, no drawers, no legs, nothing on it) in every panel where any part of it is inside the frame." % (anchor, cues, anchor))
    out.append("")
    out.append("The %s is only a positioning landmark: in each panel show exactly who is in that shot, where they stand relative to each other and to the %s, which way each person faces, and the camera height." % (anchor, anchor))
    out.append("")
    for i, p in enumerate(sp["panels"], 1):
        out.append("Panel %d: %s" % (i, p["text"].strip()))
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    sp = json.load(open(a.spec, encoding="utf-8"))
    txt = build(sp)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt)
        print("Đã ghi %s" % a.out)
    else:
        sys.stdout.write(txt)


if __name__ == "__main__":
    main()
