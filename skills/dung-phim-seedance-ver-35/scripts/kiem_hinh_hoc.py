#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm hình học camera (ver 33). Chỉ ERROR hoặc ĐẠT; điều chưa chắc in thành RỦI RO (không tính lỗi).
  H01 vật trong 'khong_duoc_thay' không được lọt vào khung (cả đầu lẫn cuối chuyển động máy).
  H02 vật trong 'thay_duoc' phải thấy được (>=15% mẫu của vật nằm trong khung ở đầu hoặc cuối).
  H03 'nguoi_trong_khung': người thấy được mà không khai (hoặc khai mà không thấy) là lỗi; hậu tố ~ = có thể lọt một phần, không bắt buộc.
  H04 người nói phải nằm trong khung (không ~).
  H05 thời lượng shot >= 1 + số từ/3 (nếu shot có thoại); clip 4 đến 15 s.
  H06 hai shot liền nhau cùng clip, máy ở hai phía đối nhau của đường nối hai người (cách đường >=0.6 m) là lỗi trừ khi shot có cat_duong=1.
  RỦI RO: máy nằm ngoài phòng, máy cách cửa dưới 1.0 m.
Dùng: python kiem_hinh_hoc.py SPEC.md [--clip T4C04] [--chi-tiet]
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

VIS_MIN = 0.15
LEAK = 0.03


def words(t):
    return len(re.findall(r"[A-Za-z0-9']+", str(t or "")))


def run(spec, clip=None, detail=False):
    E, R, D = [], [], []
    lms = {str(l["id"]): l for l in spec["VATMOC"]}
    pts = L.build_points(spec)
    shots, states, changes = L.build_states(spec)
    people = L.people_ids(spec)
    dlg = {}
    for r in spec.get("DIENXUAT", []):
        dlg[(str(r["clip"]), int(r["shot"]))] = r
    maxx = max(float(l["x2"]) for l in spec["VATMOC"])
    maxy = max(float(l["y2"]) for l in spec["VATMOC"])
    totals = {}
    prev_side = {}
    for sh in shots:
        k = L.key(sh)
        if clip and k[0] != clip:
            continue
        if sh.get("nen") == 1:
            continue
        tag = "%s s%d" % k
        totals[k[0]] = totals.get(k[0], 0) + float(sh["giay"])
        c0, c1 = L.shot_cams(sh, pts)
        # rủi ro
        for c in (c0,):
            if not (-0.05 <= c.x <= maxx + 0.05 and -0.05 <= c.y <= maxy + 0.05):
                R.append("%s: máy (%.2f, %.2f) nằm ngoài phòng; mô hình vẫn dựng được nhưng hậu cảnh sau máy có thể lẫn." % (tag, c.x, c.y))
            for l in lms.values():
                if l.get("loai") == "cua":
                    dx = max(float(l["x1"]) - c.x, 0, c.x - float(l["x2"]))
                    dy = max(float(l["y1"]) - c.y, 0, c.y - float(l["y2"]))
                    if (dx * dx + dy * dy) ** 0.5 < 1.0:
                        R.append("%s: máy cách %s %.2f m; cửa có thể lọt vào khung (đã gặp ở T4C04 shot 1 bản đầu)." % (tag, l["id"], (dx * dx + dy * dy) ** 0.5))
        vis_ids = {}
        for lid, l in lms.items():
            f0, sx0, _ = L.landmark_visibility(c0, l)
            f1, sx1, _ = L.landmark_visibility(c1, l)
            vis_ids[lid] = (max(f0, f1), sx1 if sx1 is not None else sx0)
        for lid in L.split(sh.get("khong_duoc_thay")):
            if lid not in lms:
                E.append("%s: khong_duoc_thay '%s' không có trong VATMOC" % (tag, lid)); continue
            if vis_ids[lid][0] > LEAK:
                E.append("H01 %s: %s lọt vào khung (%.0f%% mẫu thấy được) dù khai không được thấy" % (tag, lid, vis_ids[lid][0] * 100))
        for lid in L.split(sh.get("thay_duoc")):
            if lid not in lms:
                E.append("%s: thay_duoc '%s' không có trong VATMOC" % (tag, lid)); continue
            if vis_ids[lid][0] < VIS_MIN:
                E.append("H02 %s: %s phải thấy được nhưng chỉ %.0f%% mẫu nằm trong khung" % (tag, lid, vis_ids[lid][0] * 100))
        # người
        st, pst = states.get(k, {}), {}
        idx = shots.index(sh)
        if idx > 0:
            pst = states.get(L.key(shots[idx - 1]), {})
        seen = set()
        for e in people:
            for S in (st, pst):
                s = S.get(e)
                if not s or s.get("x") is None:
                    continue
                hz = L.head_z(spec, e, s.get("tu_the"))
                for cam in (c0, c1):
                    for z in (hz, hz - 0.45):
                        if cam.project((float(s["x"]), float(s["y"]), z))[0]:
                            seen.add(e)
        listed = {}
        for tok in L.split(sh.get("nguoi_trong_khung")):
            listed[tok.rstrip("~")] = tok.endswith("~")
        for e in seen:
            if e not in listed:
                E.append("H03 %s: %s thấy được trong khung nhưng không khai trong nguoi_trong_khung" % (tag, e))
        for e, opt in listed.items():
            if e not in people:
                E.append("%s: nguoi_trong_khung '%s' không phải nhân vật" % (tag, e)); continue
            if not opt and e not in seen:
                E.append("H03 %s: %s khai trong khung nhưng hình học không thấy" % (tag, e))
        spk = sh.get("nguoi_noi")
        d = dlg.get(k)
        if spk:
            if spk not in listed or listed[spk]:
                E.append("H04 %s: người nói %s phải nằm trong khung, không ~" % (tag, spk))
        if d:
            need = 1 + words(d.get("thoai")) / 3.0
            if float(sh["giay"]) + 1e-6 < need:
                E.append("H05 %s: shot %.1f s quá ngắn cho %d từ (cần >= %.2f s)" % (tag, float(sh["giay"]), words(d.get("thoai")), need))
        # đường nối
        a, b = [p for p in ("Chloe", "Martha") if p in st] or [None, None] if False else (None, None)
        ppl = [e for e in people if e in st and st[e].get("x") is not None]
        if len(ppl) >= 2:
            pa, pb = st[ppl[0]], st[ppl[1]]
            ax, ay, bx, by = float(pa["x"]), float(pa["y"]), float(pb["x"]), float(pb["y"])
            ln = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 or 1
            cross = ((bx - ax) * (c0.y - ay) - (by - ay) * (c0.x - ax)) / ln
            if abs(cross) >= 0.6:
                last = prev_side.get(k[0])
                if last and last[1] * cross < 0 and str(sh.get("cat_duong")) != "1":
                    E.append("H06 %s: máy qua phía bên kia đường nối hai người so với shot %d (vượt trục); thêm cat_duong=1 nếu có chủ ý" % (tag, last[0]))
                prev_side[k[0]] = (k[1], cross)
        if detail:
            vis = sorted([(v[1], lid) for lid, v in vis_ids.items() if v[0] >= VIS_MIN and v[1] is not None])
            D.append("%s: hfov %.0f° | thấy từ trái sang phải: %s | người: %s" % (tag, c0.h, ", ".join(x[1] for x in vis) or "-", ", ".join(sorted(seen)) or "-"))
    for c, t in totals.items():
        if not L.clip_duration_ok(t):
            E.append("H05 %s: tổng %.1f s, clip phải 4 đến 15 s" % (c, t))
    return E, R, D


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip"); ap.add_argument("--chi-tiet", action="store_true")
    a = ap.parse_args()
    E, R, D = run(L.load_spec(a.spec), a.clip, a.chi_tiet)
    for d in D: print("  " + d)
    for r in R: print("[RỦI RO] " + r)
    sys.exit(L.report(E, "hình học camera"))


if __name__ == "__main__":
    main()
