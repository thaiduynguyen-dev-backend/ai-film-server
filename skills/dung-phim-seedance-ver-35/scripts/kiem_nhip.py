#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm nhịp clip từ tab prompt video (ver 17: chỉ ERROR hoặc ĐẠT; ngưỡng ở assets/nguong.json).

Dùng:
  python kiem_nhip.py --xlsx phim_v2.xlsx [--tab "Prompt video T1"] [--nguong assets/nguong.json]
  python kiem_nhip.py prompt.txt [--clip T1C01]

Ver 21: KHÔNG còn ngưỡng nhịp nào chặn clip (không sàn mật độ thoại, không trần cú cắt, không buộc máy quick): nhịp do kịch bản
và bảng chia clip của Dreamina quyết (cảnh cãi nhau cắt nhanh, cảnh lắng cắt chậm). Số liệu in ra như dữ liệu để người dùng xem.
Mã còn lại (kiểm vật lý, không phải nhịp):
  N03 ERROR  shot có thoại ngắn hơn số từ ÷ 4,0 giây: lời không kịp nói (hoặc phải nói quá nhanh). Cách sửa: kéo dài shot hoặc chuyển bớt lời sang shot kế.
  N04 ERROR (ver 24) câu thoại cuối xong muộn hơn (bắt đầu đuôi - 0,8 s) theo tốc độ nói thận trọng: giọng sẽ lọt vào đuôi và không cắt được ở hậu kỳ.
Đuôi tham chiếu không tính vào thời lượng truyện. Số liệu (từ mỗi giây, câu mỗi 10 giây, shot trung bình, đoạn thoại dài nhất) in ra như dữ liệu, không phải cảnh báo.
Thời gian chết (đoạn không sự kiện quá 3 giây) do kiem_khung.py K05, K06 kiểm. Thoát mã 1 nếu có ERROR.
"""
import argparse, json, os, re, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kiem_khung as KF
import giong_lib as GL


def load_nguong(path=None):
    path = path or os.path.join(HERE, "..", "assets", "nguong.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def clip_stats(prompt):
    shots, sec = KF.parse_shots(prompt)
    story = [s for s in shots if not s["tail"]]
    tail = sum(s["t1"] - s["t0"] for s in shots if s["tail"])
    per = []
    for s in story:
        act = s.get("action") or ""
        words = sum(len(m.group(1).split()) for m in re.finditer(r"\{([^}]+)\}", act))
        lines = len(re.findall(r"\{[^}]+\}", act))
        first_t = None
        if words:
            ev = [e for e in KF.events_of(s) if e[2] == "thoại"]
            first_t = ev[0][0] if ev else s["t0"]
        per.append({"n": s["n"], "dur": s["t1"] - s["t0"], "t0": s["t0"], "words": words, "lines": lines, "first": first_t})
    tl = "\n".join(sec.get("TIMELINE", []))
    cams = [m.group(1).strip().lower() for blk in re.split(r"\n\s*\n", tl.strip()) if "reference tail" not in blk.split("\n")[0].lower()
            for m in [re.search(r"Camera: ([^.\n]+)", blk)] if m]
    quick = sum(1 for c in cams if c.startswith("quick") or "handheld" in c)
    return {"dur": story[-1]["t1"] if story else 0.0, "tail": tail, "per": per, "quick": quick, "ncam": len(cams)}


def check_clip(cid, prompt, ng):
    errs = []
    d = clip_stats(prompt)
    words = sum(p["words"] for p in d["per"])
    lines = sum(p["lines"] for p in d["per"])
    for p in d["per"]:
        if p["words"]:
            need = p["words"] / ng["shot_thoai_toi_thieu_tu_moi_giay"]
            if p["dur"] + 1e-9 < need:
                errs.append(("N03", f"shot {p['n']} dài {p['dur']:.1f} s cho {p['words']} từ thoại; cần ít nhất {need:.1f} s (từ ÷ {ng['shot_thoai_toi_thieu_tu_moi_giay']:g})."))
    # ver 24 N04: câu thoại cuối phải xong trước đuôi tham chiếu ít nhất dem_truoc_duoi_s giây (đuôi phải im lặng hoàn toàn để cắt ở hậu kỳ)
    if d["tail"]:
        g = GL.load()
        end = GL.last_end(prompt, g)
        end = None if end is None else end + g.get('lag_inicio_s', 0.0)
        t_tail = d["dur"]
        need = g.get("dem_truoc_duoi_s", 0.8)
        if end is not None and end > t_tail - need + 1e-9:
            errs.append(("N04", f"câu thoại cuối dự kiến xong ở {end:.1f} s (tốc độ thận trọng {g.get('tu_moi_giay', 2.8):g} từ/giây, cộng {g.get('ngat_them_s', 0.2):g} s mỗi chỗ ngắt và {g.get('lag_inicio_s', 0):g} s trễ khởi đầu) nhưng đuôi bắt đầu ở {t_tail:.1f} s; cần xong trước {t_tail - need:.1f} s (đệm {need:g} s). Dời câu lên, chuyển lời sang clip sau, thêm shot phản ứng im lặng sau câu cuối hoặc kéo dài clip."))
    return d, words, lines, errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--xlsx")
    ap.add_argument("--tab")
    ap.add_argument("--clip", default="clip")
    ap.add_argument("--nguong")
    a = ap.parse_args()
    ng = load_nguong(a.nguong)
    items = []  # (tab, clip, prompt)
    if a.xlsx:
        import openpyxl
        wb = openpyxl.load_workbook(a.xlsx)
        tabs = [a.tab] if a.tab else [n for n in wb.sheetnames if n.startswith("Prompt video")]
        for tn in tabs:
            ws = wb[tn]
            hdr = {ws.cell(3, c).value: c for c in range(1, ws.max_column + 1)}
            pc = hdr.get("Prompt (EN)")
            for r in range(4, ws.max_row + 1):
                if ws.cell(r, 1).value and pc and ws.cell(r, pc).value:
                    items.append((tn, str(ws.cell(r, 1).value), str(ws.cell(r, pc).value)))
    elif a.file:
        items.append(("(file)", a.clip, open(a.file, encoding="utf-8").read()))
    else:
        ap.error("cần file prompt hoặc --xlsx")
    total_err = 0
    cur = None
    tot = dict(dur=0.0, words=0, lines=0, shots=[], cuts=0, n=0)
    for tn, cid, prompt in items:
        if tn != cur:
            if cur is not None:
                _tong(tot)
            print(f"== {tn}")
            cur = tn
            tot = dict(dur=0.0, words=0, lines=0, shots=[], cuts=0, n=0)
        d, words, lines, errs = check_clip(cid, prompt, ng)
        durs = [p["dur"] for p in d["per"]]
        mean = sum(durs) / len(durs) if durs else 0
        print(f"  {cid}: {d['dur']:.0f} s truyện{' + đuôi ' + format(d['tail'], '.1f') + ' s' if d['tail'] else ''} | {len(durs)} shot, TB {mean:.1f} s | thoại {words} từ, {lines} câu, {words / d['dur'] if d['dur'] else 0:.2f} từ/giây | máy quick/handheld {d['quick']}/{d['ncam']} => {'ĐẠT' if not errs else str(len(errs)) + ' lỗi'}")
        for code, msg in errs:
            print(f"     [ERROR] {code} {msg}")
        total_err += len(errs)
        tot["dur"] += d["dur"]; tot["words"] += words; tot["lines"] += lines; tot["shots"] += durs; tot["n"] += 1
    if cur is not None:
        _tong(tot)
    print(f"=> {'ĐẠT' if not total_err else str(total_err) + ' lỗi'}")
    sys.exit(1 if total_err else 0)


def _tong(t):
    if not t["shots"]:
        print("  (không có clip)")
        return
    cuts = len(t["shots"]) - t["n"] + max(t["n"] - 1, 0)
    print(f"  TỔNG: {t['dur']:.0f} s truyện, {len(t['shots'])} shot, TB {sum(t['shots'])/len(t['shots']):.1f} s, trung vị {st.median(t['shots']):.1f} s | thoại {t['words']} từ, {t['lines']} câu = {t['words']/t['dur']:.2f} từ/giây, {10*t['lines']/t['dur']:.1f} câu mỗi 10 s | cú cắt mỗi 10 s (kể cả chỗ nối clip) {cuts/(t['dur']/10):.1f}")


if __name__ == "__main__":
    main()
