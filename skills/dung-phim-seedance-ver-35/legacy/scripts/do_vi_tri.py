#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đo vị trí nhân vật trong video thật và so với dự đoán từ đặc tả (ver 25, mã D03, D04, D05). [GIẢ THUYẾT] chưa hiệu chuẩn rộng.

Dùng:
  python do_vi_tri.py VIDEO --xlsx FILE.xlsx --clip T1C02 [--mau "Elena=blond;Julian=black;Chloe=green"] [--xac-nhan duoi,shot3] [--out DIR]

Cách làm: lấy khung ở cuối mỗi shot (0,25 s trước mốc cắt) và khung cuối video (đuôi), nhận người bằng màu đặc trưng
(bảng màu ở dưới; khai báo trong Sổ nhân vật hoặc --mau), đo tâm ngang và chân thấp nhất của mỗi người, rồi so với dự đoán:
  D03  thứ tự trái-phải đo được khác thứ tự dự đoán từ xy và trạm của đặc tả (đảo ngược hoàn toàn nghĩa là mô hình nhìn từ phía đối diện
       trạm: ghi rõ trong thông báo). Thứ tự gần-xa (chân thấp hơn = gần máy hơn) khác dự đoán cũng là D03.
  D04  (với --chuoi) lấy mẫu mỗi 0,5 s: người dịch chuyển nhiều hơn dự kiến hoặc ngược hướng sự kiện (chưa cài đủ: chỉ báo khoảng dịch).
  D05  không đo được (thiếu người, vùng màu quá nhỏ): ERROR, cần Phiếu vị trí thủ công; xác nhận từng khung bằng --xac-nhan.
Chỉ so QUAN HỆ THỨ TỰ, không đo mét. KHÔNG kiểm được "người đứng trước hay sau bàn": luôn in ra khung đã đánh dấu (thư mục --out)
để người xem xác nhận, và in một dòng nhắc cho mỗi khung có từ 2 người. Cần ffmpeg, numpy, Pillow.
"""
import argparse, json, math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# Màu: hàm trên mảng RGB float 0-1 (h, w, 3) trả mặt nạ bool
def _hsv(a):
    import numpy as np
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-9), 0)
    return h, s, mx


def mask_of(kind, a):
    h, s, v = _hsv(a)
    if kind == "green":
        return (h > 95) & (h < 170) & (s > 0.35) & (v > 0.15)
    if kind == "blond":
        return (h > 28) & (h < 60) & (s > 0.18) & (s < 0.7) & (v > 0.6)
    if kind == "black":
        return (v < 0.16) & (s < 0.5)
    if kind == "navy":
        return (h > 200) & (h < 250) & (s > 0.25) & (v > 0.12) & (v < 0.5)
    if kind == "red":
        return ((h < 15) | (h > 340)) & (s > 0.5) & (v > 0.25)
    raise SystemExit(f"màu không biết: {kind} (green, blond, black, navy, red)")


def measure(img, rules, min_area=0.0003):
    """Mỗi người: thành phần liên thông lớn nhất của mặt nạ màu trong dải y 0,25 đến 0,92 (bỏ trần đèn chùm và mặt bàn tiền cảnh)."""
    import numpy as np
    import scipy.ndimage as ndi
    a = np.asarray(img.convert("RGB"), dtype=float) / 255.0
    H, W = a.shape[:2]
    out = {}
    for name, kinds in rules.items():
        best = None
        for k in kinds:
            m = mask_of(k, a)
            m[: int(0.25 * H), :] = False
            m[int((0.72 if k == "black" else 0.92) * H):, :] = False   # đen: bỏ phần dưới (mặt bàn đá đen)
            m = ndi.binary_opening(m, iterations=1)
            lab, n = ndi.label(m)
            if not n:
                continue
            sizes = ndi.sum(m, lab, range(1, n + 1))
            i = int(np.argmax(sizes)) + 1
            if sizes.max() / (H * W) < min_area:
                continue
            ys, xs = np.nonzero(lab == i)
            cand = {"cx": float(xs.mean()) / W, "bottom": float(np.percentile(ys, 97)) / H, "area": float(sizes.max()) / (H * W)}
            if best is None or cand["area"] > best["area"]:
                best = cand
        out[name] = best
    return out


def grab(video, t, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.2f}", "-i", video, "-frames:v", "1", path], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--xlsx")
    ap.add_argument("--clip")
    ap.add_argument("--mau", default="Elena=blond;Julian=black;Chloe=green+red")
    ap.add_argument("--xac-nhan", default="", help="khung đã người xem xác nhận tay: duoi,shot3 (bỏ D05 cho khung đó)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    from PIL import Image
    rules = {}
    for part in a.mau.split(";"):
        n, k = part.split("=")
        rules[n.strip()] = k.strip().split("+")
    import bo_canh_lib as L, tram_may as TM, vi_tri as VT
    from openpyxl import load_workbook
    wb = load_workbook(a.xlsx)
    sp = L.specs(wb)[a.clip]
    stations = TM.load_stations_wb(wb)
    objs = L.sheet_rows(wb, "Sổ đồ vật") or []
    import kiem_vi_tri as KV
    ents = KV._shot_entries(sp)
    shots = sorted(sp["shots"], key=lambda z: z["n"])
    dur = float(sp["dur"])
    times = {sh["n"]: float(sh["t1"]) - 0.25 for sh in shots}
    times[len(shots) + 1] = dur - 0.3
    confirmed = {x.strip() for x in a.xac_nhan.split(",") if x.strip()}
    out = a.out or tempfile.mkdtemp()
    os.makedirs(out, exist_ok=True)
    errs = []
    for n, lab, st, pl in ents:
        xy = KV.xy_of(pl)
        if len(xy) < 2:
            continue
        key = "duoi" if lab == "đuôi" else f"shot{n}"
        p = os.path.join(out, f"{a.clip}_{key}.png")
        grab(a.video, times[n], p)
        got = measure(Image.open(p), {k: v for k, v in rules.items() if k in xy})
        miss = [k for k, v in got.items() if v is None]
        print(f"{a.clip} {lab} (trạm {st}, t={times[n]:.2f}s): " + "; ".join(f"{k}: " + ("không thấy" if v is None else f"x={v['cx']:.2f} chân={v['bottom']:.2f}") for k, v in got.items()) + f"  [{p}]")
        if miss and key not in confirmed:
            errs.append(f"D05 {lab}: không đo được {', '.join(miss)} (vùng màu quá nhỏ hoặc người khuất/cận mặt): làm Phiếu vị trí thủ công rồi chạy lại với --xac-nhan {key}")
            continue
        rec = stations.get(st)
        if not rec or miss:
            continue
        offs = {k: TM.screen_info(rec, v)["off"] for k, v in xy.items()}
        exp = sorted(offs, key=lambda k: -offs[k])
        meas = sorted(got, key=lambda k: got[k]["cx"])
        if meas != exp:
            rev = meas == exp[::-1]
            errs.append(f"D03 {lab}: thứ tự trái-phải đo {', '.join(meas)} nhưng dự đoán từ trạm {st} là {', '.join(exp)}" + ("; ĐẢO NGƯỢC hoàn toàn: mô hình nhìn từ phía đối diện trạm (vị trí tương đối có thể vẫn đúng, xem ảnh và xác nhận tay)" if rev else ""))
        view = VT.view_info(rec, xy, objs, sp.get("anchor"))
        if view:
            exp_d = [k for k in view["order"] if k in xy]
            meas_d = sorted(got, key=lambda k: -got[k]["bottom"])   # chân thấp hơn (y lớn) = gần máy hơn
            if len(exp_d) >= 2 and meas_d != exp_d and key not in confirmed:
                errs.append(f"D03 {lab}: thứ tự gần-xa đo {', '.join(meas_d)} nhưng dự đoán {', '.join(exp_d)}")
        if key not in confirmed:
            print(f"   NHẮC: mở ảnh và xác nhận tay người đứng TRƯỚC hay SAU {view['order'][-1] if view and view['order'][-1].startswith('the ') else 'vật neo'}; công cụ không kiểm được.")
    for e in errs:
        print("[ERROR] " + e)
    print("=> ĐẠT" if not errs else f"=> {len(errs)} lỗi")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
