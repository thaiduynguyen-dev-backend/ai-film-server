#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh prompt storyboard (ver 33) và bảng kiểm từng ô TỪ SPEC. Đây là bản chính; prompt của Jenova chỉ để đối chiếu.
Mỗi ô: cỡ cảnh, máy ở đâu (mét, độ cao, ống kính), hướng nhìn, chuyển động và điểm kết; người và vật thấy được (hình học tính ra),
trái/phải màn hình, tay trái/phải theo thân người; hậu cảnh từ trái sang phải. Vật không thấy thì không vẽ.
Sheet tối đa 6 ô; clip nhiều shot hơn thì tách sheet, ô cuối sheet trước lặp lại làm ô đầu sheet sau.
Dùng: python sinh_storyboard_v33.py SPEC.md --clip T4C04 [--out-dir DIR]
"""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

HEAD = """Use the attached images only to tell the people and places apart. Do not copy colours, lighting or textures.
Draw ONE storyboard sheet, aspect ratio {ratio}, with {n} vertical 9:16 panels side by side in a single row, all exactly equal in size and shape, thin black panel borders, small white gutters, numbered exactly 1 to {n} in the top-left corner of each panel, no duplicates and none missing. Clean black line art in black and white ONLY (no colour anywhere, including vases and objects), faceless characters ({chars}), backgrounds drawn in line art with correct perspective and the room's fixed objects, props drawn where stated. Every arm is attached to its owner's shoulder inside the frame; no limb appears from a frame corner. No shading, no text except the panel numbers.
{props}
"""


def ratio(n):
    from math import gcd
    a, b = 9 * n, 16
    g = gcd(a, b)
    return "%d:%d" % (a // g, b // g)


def side(sx):
    return "left" if sx < -0.33 else ("right" if sx > 0.33 else "centre")


def facing(huong, yaw):
    d = (float(huong) - yaw) % 360
    sect = int(((d + 22.5) % 360) // 45)
    return ["facing away from the camera", "facing away and toward the right of the frame", "facing the right edge of the frame (profile)",
            "facing toward the camera and toward the right of the frame", "facing the camera",
            "facing toward the camera and toward the left of the frame", "facing the left edge of the frame (profile)",
            "facing away and toward the left of the frame"][sect], d


def hand_phrase(who, s, d, kw, props):
    parts = []
    for fld, nm in (("tay_trai", "LEFT"), ("tay_phai", "RIGHT")):
        v = s.get(fld)
        if not v:
            continue
        if v in props:
            what = "on/holding the " + kw[v]
        elif v == "ban":
            what = "braced on the desk"
        elif v == "co":
            what = "at the throat"
        else:
            what = str(v)
        # LEFT/RIGHT theo thân người; nói thêm phía màn hình
        if 112 <= d <= 248:
            scr = "right" if nm == "LEFT" else "left"
        elif d <= 68 or d >= 292:
            scr = "left" if nm == "LEFT" else "right"
        elif d < 180:
            scr = "near" if nm == "RIGHT" else "far"
        else:
            scr = "near" if nm == "LEFT" else "far"
        parts.append("%s hand %s, %s side of the frame" % (nm, what, scr))
    return "; ".join(parts)


def build(spec, clip):
    pts = L.build_points(spec)
    lms = {str(l["id"]): l for l in spec["VATMOC"]}
    shots, states, _ = L.build_states(spec)
    people, props = L.people_ids(spec), L.prop_ids(spec)
    kw = {str(r["id"]): str(r.get("tu_khoa") or r["id"]) for r in spec["NHANVAT_DAOCU"]}
    cs = [s for s in shots if str(s["clip"]) == clip and s.get("nen") != 1]
    panels, checks = [], []
    for sh in cs:
        k = L.key(sh)
        st = states[k]
        c0, c1 = L.shot_cams(sh, pts)
        ent = []
        for e in people:
            s = st.get(e)
            if not s or s.get("x") is None:
                continue
            hz = L.head_z(spec, e, s.get("tu_the"))
            ok0, sx0, dp = c1.project((float(s["x"]), float(s["y"]), hz))
            ok1, sx1, dp1 = c0.project((float(s["x"]), float(s["y"]), hz))
            vis = ok0 or ok1 or c1.project((float(s["x"]), float(s["y"]), hz - 0.45))[0]
            if vis:
                ent.append((sx0 if sx0 is not None else sx1, e, s))
        for e in props:
            s = st.get(e)
            if not s or s.get("x") is None:
                continue
            ok, sx, dp = c1.project((float(s["x"]), float(s["y"]), float(s.get("z") or 0.78)))
            ok2 = c0.project((float(s["x"]), float(s["y"]), float(s.get("z") or 0.78)))[0]
            if ok or ok2:
                ent.append((sx if sx is not None else 0, e, s))
        ent.sort(key=lambda t: t[0])
        bg = []
        for lid, l in lms.items():
            f0, sx0, _ = L.landmark_visibility(c0, l)
            f1, sx1, _ = L.landmark_visibility(c1, l)
            if max(f0, f1) >= 0.15:
                bg.append(((sx1 if sx1 is not None else sx0), l["ten"], lid))
        bg.sort()
        lines, facts = [], []
        for sx, e, s in ent:
            if e in people:
                fc, d = facing(s.get("huong", 0), c1.yaw)
                posture = "seated" if str(s.get("tu_the", "")).startswith("ngoi") else "standing"
                partial = any(t == e + "~" for t in L.split(sh.get("nguoi_trong_khung")))
                ph = "" if partial else hand_phrase(e, s, d, kw, props)
                tx = "%s at the %s of the frame, %s, %s%s%s" % (e, side(sx), posture, fc, (" (" + ph + ")") if ph else "", " (only partly in frame, blurred at the edge)" if partial else "")
                lines.append(tx)
                facts.append("%s: %s, %s, %s; %s" % (e, side(sx), posture, fc, ph or "hands free"))
            else:
                stt = str(s.get("trang_thai_en") or "")
                if not stt:
                    sys.exit("Vật %s thiếu trang_thai_en ở shot %s s%s" % (e, k[0], k[1]))
                tx = "the %s (%s) at the %s of the frame" % (kw[e], stt, side(sx))
                lines.append(tx)
                facts.append("%s: %s of frame, %s, z=%.2f" % (kw[e], side(sx), stt, float(s.get("z") or 0)))
        bgtxt = ", then ".join(b[1] for b in bg) or "plain wall"
        mv = str(sh.get("chuyen_dong_en") or "").strip()
        end = str(sh.get("diem_ket_en") or "").strip()
        if not sh.get("co_canh_en") or not mv:
            sys.exit("Shot %s s%s thiếu co_canh_en hoặc chuyen_dong_en (prompt phải tiếng Anh)" % k)
        desc = "%s, camera %.1f m high, %s lens (%s)%s." % (sh.get("co_canh_en"), float(sh["cam_z"]), "%d mm" % float(sh["ong_kinh_mm"]), "%.0f degree horizontal view" % c0.h,
                                                             (", movement: %s%s" % (mv, (", ending on " + end) if end else "")) if mv else "")
        panels.append("Panel %d: %s In frame, from left to right: %s. Behind them, from left to right: %s." % (len(panels) + 1, desc, "; ".join(lines) or "empty desk", bgtxt))
        checks.append((k, facts, [b[1] for b in bg]))
    return cs, panels, checks, kw, props, people


def sheets(panels):
    out, i = [], 0
    while i < len(panels):
        chunk = panels[i:i + 6]
        out.append((i, chunk))
        if i + 6 >= len(panels):
            break
        i += 5  # ô cuối của sheet này lặp lại ở đầu sheet sau
    return out


def renum(p, n):
    return "Panel %d:%s" % (n, p.split(":", 1)[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip", required=True); ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()
    spec = L.load_spec(a.spec)
    cs, panels, checks, kw, props, people = build(spec, a.clip)
    chars = "; ".join(str(r.get("net_ve_en") or r["id"]) for r in spec["NHANVAT_DAOCU"] if r.get("loai") == "nhan_vat")
    usage = {}
    for _, facts, _ in checks:
        for f in facts:
            nm = f.split(":")[0]
            usage[nm] = usage.get(nm, 0) + 1
    pr = [kw[e] for e in props if usage.get(kw[e], 0) >= 2]
    props_line = ("Props, identical in every panel where they appear (never move them unless a panel says so): " + ", ".join(pr) + ".") if pr else ""
    os.makedirs(a.out_dir, exist_ok=True)
    for si, (start, chunk) in enumerate(sheets(panels), 1):
        n = len(chunk)
        txt = HEAD.format(ratio=ratio(n), n=n, chars=chars, props=props_line) + "\n" + "\n".join(renum(p, j + 1) for j, p in enumerate(chunk))
        f = os.path.join(a.out_dir, "storyboard_%s_sheet%d.txt" % (a.clip, si))
        open(f, "w", encoding="utf-8").write(txt + "\n")
        print("=== %s (%d ô, tỉ lệ %s) ===" % (f, n, ratio(n)))
        print(txt)
    print("\n=== BẢNG KIỂM ẢNH (xem từng ô) ===")
    for k, facts, bg in checks:
        print("Shot %d (ô):" % k[1])
        for f in facts:
            print("  - " + f)
        print("  - hậu cảnh trái→phải: " + (", ".join(bg) or "-"))


if __name__ == "__main__":
    main()
