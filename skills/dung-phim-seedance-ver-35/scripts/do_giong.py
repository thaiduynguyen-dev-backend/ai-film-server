#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đo hoạt động âm thanh (giọng) của video thật để biết giọng có lọt vào đuôi tham chiếu không (ver 24, mã D02).

Dùng:
  python do_giong.py VIDEO.mp4 [--tail 1.0] [--xlsx FILE.xlsx --clip T1C02] [--nguong assets/nguong.json]

In các đoạn có tiếng (giây bắt đầu, giây kết thúc), và với --xlsx so từng câu "Dialogue at X s" của clip với các đoạn đo được
(độ lệch mốc bắt đầu). Thoát mã 1 và in [ERROR] D02 nếu có tiếng trong `--tail` giây cuối (đuôi phải im lặng để cắt ở hậu kỳ).
Phương pháp: RMS theo cửa sổ 0,1 s; "có tiếng" là cửa sổ cao hơn 8% mức lớn nhất; ghép các cửa sổ cách nhau dưới 0,25 s; bỏ đoạn
ngắn hơn 0,15 s. Công cụ KHÔNG phân biệt giọng với tiếng động (bước chân, cửa): trong đuôi, mọi tiếng đều tính vì đuôi phải im.
Độ chính xác khoảng ±0,15 s. [GIẢ THUYẾT] chưa hiệu chuẩn rộng; ngưỡng ở assets/nguong.json, khối "giong".
Cần ffmpeg và numpy.
"""
import argparse, os, re, subprocess, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import giong_lib as GL


def activity(video, g):
    import numpy as np
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", wav], capture_output=True, text=True)
        if r.returncode:
            sys.exit("ffmpeg lỗi: " + r.stderr[-200:])
        w = wave.open(wav)
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
        sr = w.getframerate()
    win = int(sr * g.get("do_ngu_cua_so_s", 0.1))
    rms = [float(np.sqrt(np.mean(x[i:i + win] ** 2))) for i in range(0, len(x) - win + 1, win)]
    mx = max(rms) if rms else 0.0
    thr = mx * g.get("do_ngu_dung_ti_le", 0.08)
    step = g.get("do_ngu_cua_so_s", 0.1)
    on = [r > thr and mx > 0 for r in rms]
    segs, cur = [], None
    for i, v in enumerate(on):
        t = i * step
        if v:
            if cur and t - cur[1] <= 0.25 + step:
                cur[1] = t + step
            else:
                if cur:
                    segs.append(cur)
                cur = [t, t + step]
    if cur:
        segs.append(cur)
    segs = [s for s in segs if s[1] - s[0] >= g.get("do_ngu_toi_thieu_s", 0.15)]
    return len(x) / sr, segs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--tail", type=float, default=1.0)
    ap.add_argument("--xlsx")
    ap.add_argument("--clip")
    ap.add_argument("--nguong")
    a = ap.parse_args()
    g = GL.load(a.nguong)
    dur, segs = activity(a.video, g)
    print(f"{os.path.basename(a.video)}: {dur:.2f} s; đoạn có tiếng: " + ", ".join(f"{s:.2f}-{e:.2f}" for s, e in segs))
    if a.xlsx and a.clip:
        import bo_canh_lib as L
        from openpyxl import load_workbook
        wb = load_workbook(a.xlsx)
        row = next((c for c in L.video_clips(wb) if c["clip"] == a.clip), None)
        if row:
            for t, line in GL.lines_of(row.get("prompt", "")):
                near = min(segs, key=lambda s: abs(s[0] - t), default=None)
                if near:
                    print(f"  câu '{line[:40]}' kế hoạch {t:.1f} s; đo được {near[0]:.2f}-{near[1]:.2f} s (lệch bắt đầu {near[0]-t:+.2f} s, dài {near[1]-near[0]:.2f} s cho {len(line.split())} từ)")
    base = round(dur) if abs(dur - round(dur)) < 0.15 else dur   # video 13,07 s là clip 13 s
    t_tail = base - a.tail
    leak = [(s, e) for s, e in segs if e > t_tail + 1e-9]
    if leak:
        print(f"[ERROR] D02 có tiếng trong {a.tail:g} s cuối (từ {t_tail:.2f} s): " + ", ".join(f"{s:.2f}-{e:.2f}" for s, e in leak) + ". Đuôi không im lặng nên cắt ở hậu kỳ sẽ cụt tiếng; dời câu cuối lên hoặc tăng đệm (N04).")
        sys.exit(1)
    print(f"=> ĐẠT: {a.tail:g} s cuối im lặng")


if __name__ == "__main__":
    main()
