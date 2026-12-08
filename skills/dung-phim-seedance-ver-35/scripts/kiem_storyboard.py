#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm prompt storyboard so với spec (ver 33). Chỉ ERROR hoặc ĐẠT. Kiểm prompt, không kiểm ảnh.
  S01 số ô = số shot của sheet, tối đa 6; tỉ lệ sheet đúng 9N:16; có 'numbered exactly 1 to N' và 'no duplicates'.
  S02 không có '@', không từ la bàn, không có tiếng Việt (ký tự có dấu).
  S03 đen trắng ('black and white'), mặt trống ('faceless'), 'attached to its owner's shoulder'.
  S04 mỗi ô: người thấy được (hình học) phải được nhắc tên; người không thấy thì không được nhắc.
  S05 mỗi ô: đạo cụ thấy được phải được nhắc (từ khóa); đạo cụ không thấy thì không được nhắc.
  S06 có dòng 'Props, identical in every panel' khi một đạo cụ xuất hiện ở từ 2 ô trở lên.
  S07 mỗi ô có 'camera ... m high', 'mm lens' và hậu cảnh 'Behind them'.
Dùng: python kiem_storyboard.py SPEC.md --clip T4C04 PROMPT.txt [--first-shot 1]
  (--first-shot: shot đầu của sheet này, dùng khi clip tách nhiều sheet)
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
from sinh_storyboard_v33 import ratio, build


def run(spec, clip, text, first=1, nmax=6):
    E = []
    cs, panels, checks, kw, props, people = build(spec, clip)
    n_expected = min(nmax, len(cs) - (first - 1))
    segs = re.split(r"(?m)^Panel (\d+):", text)
    pan = {int(segs[i]): segs[i + 1] for i in range(1, len(segs) - 1, 2)}
    if len(pan) != n_expected:
        E.append("S01 prompt có %d ô, cần %d (shot %d..%d)" % (len(pan), n_expected, first, first + n_expected - 1))
    if n_expected > nmax:
        E.append("S01 quá %d ô một sheet" % nmax)
    exp = {ratio(n_expected), "%d:16" % (9 * n_expected)}
    m = re.search(r"aspect ratio ([0-9]+:[0-9]+)", text)
    if not m or m.group(1) not in exp:
        E.append("S01 tỉ lệ sheet phải là %s" % ratio(n_expected))
    if not re.search(r"numbered exactly 1 to %d\b" % n_expected, text) or "no duplicates" not in text:
        E.append("S01 thiếu 'numbered exactly 1 to %d' hoặc 'no duplicates'" % n_expected)
    if "@" in text:
        E.append("S02 prompt storyboard có '@'")
    if L.COMPASS.search(text):
        E.append("S02 có từ la bàn: " + L.COMPASS.search(text).group(0))
    if re.search(r"[À-ỹ]", text):
        E.append("S02 còn ký tự tiếng Việt trong prompt")
    for need, label in (("black and white", "black and white"), ("faceless", "faceless"), ("attached to its owner's shoulder", "attached to its owner's shoulder")):
        if need not in text:
            E.append("S03 thiếu '%s'" % label)
    used = {}
    for j in range(1, n_expected + 1):
        idx = first - 1 + j - 1
        if idx >= len(cs):
            break
        k, facts, _ = checks[idx]
        body = pan.get(j, "")
        visible_people = {f.split(":")[0] for f in facts if f.split(":")[0] in people}
        visible_props = {f.split(":")[0] for f in facts if f.split(":")[0] in set(kw.values())}
        for p in people:
            ment = re.search(r"\b%s\b" % re.escape(p), body) is not None
            if p in visible_people and not ment:
                E.append("S04 ô %d (shot %d): %s thấy được trong khung nhưng prompt không nhắc" % (j, k[1], p))
            if p not in visible_people and ment:
                E.append("S04 ô %d (shot %d): %s không thấy trong khung nhưng prompt nhắc" % (j, k[1], p))
        for pid in props:
            w = kw[pid]
            ment = re.search(r"\b%s\b" % re.escape(w), body, re.I) is not None
            if w in visible_props and not ment:
                E.append("S05 ô %d (shot %d): đạo cụ %s thấy được nhưng prompt không nhắc" % (j, k[1], w))
            if w not in visible_props and ment:
                E.append("S05 ô %d (shot %d): đạo cụ %s không thấy được nhưng prompt nhắc" % (j, k[1], w))
            if w in visible_props:
                used[w] = used.get(w, 0) + 1
        if not (re.search(r"camera [0-9.]+ m high", body) and re.search(r"[0-9]+ mm lens", body) and "Behind them" in body):
            E.append("S07 ô %d: thiếu 'camera ... m high', 'mm lens' hoặc 'Behind them'" % j)
    if any(v >= 2 for v in used.values()) and "Props, identical in every panel" not in text:
        E.append("S06 thiếu dòng 'Props, identical in every panel where they appear'")
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip", required=True); ap.add_argument("prompt"); ap.add_argument("--first-shot", type=int, default=1)
    a = ap.parse_args()
    sys.exit(L.report(run(L.load_spec(a.spec), a.clip, open(a.prompt, encoding="utf-8").read(), a.first_shot), "prompt storyboard"))


if __name__ == "__main__":
    main()
