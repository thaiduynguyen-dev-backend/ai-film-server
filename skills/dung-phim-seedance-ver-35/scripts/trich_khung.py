# -*- coding: utf-8 -*-
"""Trích khung theo từng shot của một video để đối chiếu người trong khung với In frame (ver 22).
Dùng:
  python trich_khung.py VIDEO.mp4 --xlsx FILE.xlsx --clip T1C02 [--out thu_muc] [--per 3]
  python trich_khung.py VIDEO.mp4 --cuts 3.0,6.0,9.0 [--out thu_muc]        (không cần xlsx)
Ghi: <out>/shotN_tX.XXs.png (mỗi shot --per khung: sát đầu, giữa, sát cuối), <out>/tam_anh.jpg (tờ tổng hợp có nhãn),
và in bảng: shot, mốc giây, số người Đặc tả khai trong In frame (nếu có --xlsx); cột "Người thấy trong video" để bạn điền sau khi xem ảnh.
Công cụ KHÔNG đếm người trong ảnh: nó chỉ chuẩn bị khung để nhìn. Kết quả điền vào Phiếu đối chiếu.
Cần ffmpeg; tờ tổng hợp cần Pillow.
"""
import argparse, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path]).stdout.strip())


def shots_from_xlsx(xlsx, clip):
    import bo_canh_lib as L
    from openpyxl import load_workbook
    wb = load_workbook(xlsx)
    sp = L.specs(wb).get(clip)
    if not sp:
        sys.exit(f"Không có Đặc tả của {clip} trong {xlsx}")
    out = []
    for s in sorted(sp.get("shots", []), key=lambda z: z["n"]):
        names = [it["person"]["name"] for it in s.get("in", []) if isinstance(it, dict) and "person" in it]
        out.append((str(s["n"]), s["t0"], s["t1"], names))
    t = sp.get("tail")
    if t and out:
        out.append(("tail", out[-1][2], out[-1][2] + float(t.get("dur", 1.0)), None))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--xlsx")
    ap.add_argument("--clip")
    ap.add_argument("--cuts", help="mốc cắt, giây, cách nhau dấu phẩy")
    ap.add_argument("--out", default="khung_shot")
    ap.add_argument("--per", type=int, default=3)
    a = ap.parse_args()
    dur = duration(a.video)
    if a.xlsx and a.clip:
        shots = shots_from_xlsx(a.xlsx, a.clip)
    elif a.cuts:
        c = [0.0] + [float(x) for x in a.cuts.split(",")] + [dur]
        shots = [(str(i + 1), c[i], c[i + 1], None) for i in range(len(c) - 1)]
    else:
        sys.exit("Cần --xlsx và --clip, hoặc --cuts")
    os.makedirs(a.out, exist_ok=True)
    files = []
    for n, t0, t1, names in shots:
        span = max(t1 - t0, 0.2)
        pts = [t0 + span * f for f in ([0.08, 0.5, 0.92] if a.per >= 3 else [0.1, 0.9][: a.per])][: a.per]
        for t in pts:
            t = min(max(t, 0.0), max(dur - 0.05, 0.0))
            fn = os.path.join(a.out, f"shot{n}_t{t:05.2f}.png")
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", fn])
            if os.path.exists(fn):
                files.append((n, t, fn))
    try:
        from PIL import Image, ImageDraw
        ims = [(n, t, Image.open(f).convert("RGB")) for n, t, f in files]
        if ims:
            w = 270
            ims = [(n, t, im.resize((w, int(im.height * w / im.width)))) for n, t, im in ims]
            cols, h = a.per, ims[0][2].height + 18
            rows = (len(ims) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * w, rows * h), "white")
            d = ImageDraw.Draw(sheet)
            for i, (n, t, im) in enumerate(ims):
                x, y = (i % cols) * w, (i // cols) * h
                sheet.paste(im, (x, y + 18))
                d.text((x + 4, y + 3), f"shot {n}  {t:.2f}s", fill="black")
            sheet.save(os.path.join(a.out, "tam_anh.jpg"), quality=85)
    except ImportError:
        print("(không có Pillow: bỏ tờ tổng hợp)")
    print(f"Video {dur:.2f} s, {len(files)} khung trong {a.out}/ (tờ tổng hợp: tam_anh.jpg)")
    print("| Shot | Giây | Người Đặc tả khai | Người thấy trong video (điền) |")
    for n, t0, t1, names in shots:
        print(f"| {n} | {t0:.1f}-{t1:.1f} | {len(names) if names is not None else '?'}" + (f" ({', '.join(names)})" if names else "") + " | |")


if __name__ == "__main__":
    main()
