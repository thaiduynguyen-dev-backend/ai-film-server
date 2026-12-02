#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm nhịp clip từ tab prompt video (ver 17: chỉ ERROR hoặc ĐẠT; ngưỡng ở assets/nguong.json).

Dùng:
  python kiem_nhip.py --xlsx phim_v2.xlsx [--tab "Prompt video T1"] [--nguong assets/nguong.json]
  python kiem_nhip.py prompt.txt [--clip T1C01]

Mã:
  N01 ERROR  mật độ thoại: clip có từ 2 câu thoại trở lên mà số từ thoại ÷ thời lượng truyện (không tính đuôi) dưới ngưỡng (mặc định 2,0 từ/giây; ver 18 nâng 1,8 lên 2,5, ver 20 hạ về 2,0 vì nhịp bị nhanh).
             Cách sửa: gộp thêm beat kịch bản vào clip hoặc rút ngắn clip; thoại và hành động diễn ra cùng lúc. Không kéo clip cho đủ 15 giây.
  N02 ERROR  shot đầu clip có thoại mà câu đầu bắt đầu muộn hơn ngưỡng (mặc định 1,5 giây).
  N03 ERROR  shot có thoại dài hơn số từ ÷ 2,8 + 1,5 giây (đệm không khí quanh lời).
  N04 ERROR  clip từ 3 shot kể chuyện trở lên mà không có khối máy quick hoặc handheld nào.
Đuôi tham chiếu không tính vào thời lượng truyện. Số liệu (từ mỗi giây, câu mỗi 10 giây, shot trung bình, đoạn thoại dài nhất) in ra như dữ liệu, không phải cảnh báo.
Thời gian chết (đoạn không sự kiện quá 3 giây) do kiem_khung.py K05, K06 kiểm. Thoát mã 1 nếu có ERROR.
"""
import argparse, json, os, re, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kiem_khung as KF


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
    dur = d["dur"]
    dens = words / dur if dur else 0.0
    if lines >= 2 and cid not in ng.get("mien_mat_do_clip", []) and dens < ng["mat_do_thoai_toi_thieu_tu_moi_giay"]:
        need = ng["mat_do_thoai_toi_thieu_tu_moi_giay"]
        errs.append(("N01", f"mật độ thoại {dens:.2f} từ/giây ({words} từ, {lines} câu trong {dur:.0f} s truyện), cần từ {need:g}. Gộp thêm beat kịch bản vào clip hoặc rút clip còn khoảng {words / need:.0f} s; thoại và hành động diễn ra cùng lúc."))
    if d["per"] and d["per"][0]["words"] and d["per"][0]["first"] is not None and d["per"][0]["first"] - d["per"][0]["t0"] > ng["cau_thoai_dau_muon_nhat_giay"]:
        errs.append(("N02", f"shot 1 có thoại nhưng câu đầu bắt đầu ở {d['per'][0]['first']:.1f} s (tối đa {ng['cau_thoai_dau_muon_nhat_giay']:g} s)."))
    for p in d["per"]:
        if p["words"]:
            cap = p["words"] / ng["shot_thoai_toi_da_he_so_tu_moi_giay"] + ng["shot_thoai_toi_da_cong_giay"]
            if p["dur"] > cap + 1e-9:
                errs.append(("N03", f"shot {p['n']} dài {p['dur']:.1f} s cho {p['words']} từ thoại; tối đa {cap:.1f} s (từ ÷ {ng['shot_thoai_toi_da_he_so_tu_moi_giay']:g} + {ng['shot_thoai_toi_da_cong_giay']:g})."))
    if len(d["per"]) >= ng["so_khoi_toi_thieu_de_kiem_may"] and d["quick"] < ng["khoi_may_quick_toi_thieu"]:
        errs.append(("N04", f"{len(d['per'])} shot kể chuyện mà không có khối máy quick hoặc handheld nào."))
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
