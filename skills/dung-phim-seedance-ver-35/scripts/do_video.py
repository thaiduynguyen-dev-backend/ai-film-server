# -*- coding: utf-8 -*-
"""Đo nhịp một video (ver 17). Dùng:
  python do_video.py VIDEO.mp4 [--cut 0.2] [--win 0.5] [--json out.json]
In: thời lượng, các điểm cắt, độ dài từng shot, số cú cắt mỗi 10 giây, tỷ lệ giây có tiếng nói/âm thanh, các đoạn lặng dài.
Mục đích: so video thật với ngưỡng trong assets/nguong.json và với video mẫu; KHÔNG có mã lỗi (chỉ đo, in số liệu).
Cần ffmpeg và ffprobe. Điểm cắt dùng bộ lọc scene của ffmpeg (ngưỡng --cut, mặc định 0.12; chuyển cảnh trong cùng bối cảnh có thể bị sót, thử 0.08; chuyển cảnh mượt có thể bị sót).
Tiếng nói: cửa sổ --win giây có RMS trên -38 dB coi là có âm thanh (gồm cả nhạc và tiếng động; chỉ là ước lượng).
"""
import argparse, json, re, subprocess, sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
    return float(r.stdout.strip())


def cuts(path, thr):
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    raw = sorted(float(m.group(1)) for m in re.finditer(r"pts_time:([\d.]+)", r.stderr))
    out = []
    for t in raw:  # gộp các điểm cách nhau dưới 0,3 s (một cú cắt bị đếm hai lần)
        if not out or t - out[-1] >= 0.3:
            out.append(t)
    return [round(t, 2) for t in out]


def audio_windows(path, win, db=-38.0):
    import array, math
    r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    pcm = array.array("h"); pcm.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    n = int(16000 * win)
    out = []
    for i in range(0, len(pcm) - n + 1, n):
        seg = pcm[i:i + n]
        rms = math.sqrt(sum(x * x for x in seg) / n) / 32768.0
        out.append(20 * math.log10(rms) > db if rms > 0 else False)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--cut", type=float, default=0.12); ap.add_argument("--win", type=float, default=0.5); ap.add_argument("--json")
    a = ap.parse_args()
    d = duration(a.video)
    cs = cuts(a.video, a.cut)
    edges = [0.0] + cs + [d]
    shots = [round(edges[i + 1] - edges[i], 2) for i in range(len(edges) - 1)]
    act = audio_windows(a.video, a.win)
    on = sum(act) * a.win
    gaps, run_len = [], 0
    for i, v in enumerate(act + [True]):
        if not v:
            run_len += 1
        else:
            if run_len * a.win >= 2.0:
                gaps.append((round((i - run_len) * a.win, 1), round(run_len * a.win, 1)))
            run_len = 0
    out = {"thoi_luong": round(d, 2), "diem_cat": cs, "shot": shots, "cat_moi_10s": round(len(cs) / d * 10, 2) if d else 0,
           "giay_co_am": round(on, 1), "ty_le_am": round(on / d, 2) if d else 0, "doan_lang_tu_2s": gaps}
    print(f"{a.video}: {d:.1f} s, {len(shots)} shot (TB {sum(shots) / len(shots):.1f} s, ngắn nhất {min(shots):.1f}, dài nhất {max(shots):.1f}), {out['cat_moi_10s']} cú cắt mỗi 10 s")
    print("Điểm cắt (s): " + ", ".join(f"{c:g}" for c in cs))
    print(f"Giây có âm thanh (gồm cả nhạc nền, chỉ dùng để tìm đoạn lặng): {out['giay_co_am']} s / {d:.1f} s = {out['ty_le_am'] * 100:.0f}%. Đoạn lặng từ 2 s: " + (", ".join(f"{s}s (+{l}s)" for s, l in gaps) or "không"))
    print("Số liệu để so với assets/nguong.json và video mẫu (mẫu: 3,2 đến 3,6 cú cắt/10 s, shot TB ~3 s, 60 đến 80% giây có lời).")
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
