#!/usr/bin/env python3
"""Kiểm nhịp tập từ tab prompt video (kế hoạch trong prompt).

Dùng:
  python kiem_nhip.py --xlsx phim_v2.xlsx [--tab "Prompt video T1"] [--target GIÂY]

In từng clip: thời lượng, số shot, shot trung bình, shot dài nhất, số từ thoại (và phần trăm thời
lượng, tính 2,5 từ mỗi giây), số khối máy "steady" và "quick", số chữ giữ hoặc đứng yên, số chữ
giọng thấp hoặc lạnh. Đuôi tham chiếu (shot "reference tail", bị cắt ở hậu kỳ) không tính vào thời lượng truyện và thống kê shot. Rồi tổng tập và cảnh báo theo ngưỡng trong references/nhip.md. Ngưỡng là
GIẢ THUYẾT (rút từ một video mẫu), chỉ là gợi ý.
"""
import argparse, re, statistics as st, sys

HOLD = r"(?i)\b(holds? there|unflinching|stays?|waits?|settl\w+|resting|still)\b"
LOWV = r"(?i)\b(whisper\w*|quiet\w*|low (?:gravelly |hissing )?voice|restrained|hoarse|flat|cold|gravelly|hissing)\b"
WPS = 2.5

def analyse(prompt):
    i = prompt.find("TIMELINE\n"); j = prompt.find("\nSOUND\n")
    tl = prompt[i:j] if i >= 0 and j > i else ""
    hs3 = re.findall(r"^([\d.]+)-([\d.]+)s \|(.*)$", tl, flags=re.M)
    hs = [(a, b) for a, b, _ in hs3]
    tail = round(sum(float(b) - float(a) for a, b, t in hs3 if "reference tail" in t.lower()), 1)
    shots = [round(float(b) - float(a), 1) for a, b, t in hs3 if "reference tail" not in t.lower()]
    dia = re.findall(r"\{([^}]*)\}", tl)
    words = [len(d.split()) for d in dia]
    voice_lines = re.findall(r"says[^{]*\{", tl)
    return dict(
        dur=(float(hs[-1][1]) if hs else 0.0) - tail, tail=tail, shots=shots, words=words,
        steady=len(re.findall(r"Camera: steady", tl)), quick=len(re.findall(r"Camera: quick", tl)),
        hold=len(re.findall(HOLD, tl)), lowv=len(re.findall(LOWV, " ".join(voice_lines))),
    )

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tab")
    ap.add_argument("--target", type=float, default=None, help="chỉ khi người dùng đặt giới hạn độ dài tập (giây); mặc định không có mục tiêu độ dài")
    a = ap.parse_args()
    import openpyxl
    wb = openpyxl.load_workbook(a.xlsx)
    tabs = [a.tab] if a.tab else [n for n in wb.sheetnames if n.startswith("Prompt video")]
    for tn in tabs:
        ws = wb[tn]
        hdr = {ws.cell(3, c).value: c for c in range(1, ws.max_column + 1)}
        pc = hdr.get("Prompt (EN)")
        print(f"== {tn}")
        tot = 0.0; allshots = []; allwords = 0; nclip = 0; nsteady = nblocks = 0; warns = []
        for r in range(4, ws.max_row + 1):
            cid = ws.cell(r, 1).value; p = ws.cell(r, pc).value if pc else None
            if not cid or not p:
                continue
            d = analyse(str(p)); nclip += 1
            if not d["shots"]:
                continue
            tot += d["dur"]; allshots += d["shots"]; allwords += sum(d["words"])
            nsteady += d["steady"]; nblocks += len(d["shots"])
            mean = sum(d["shots"]) / len(d["shots"])
            print(f"  {cid}: {d['dur']:.0f} s truyện{' + đuôi ' + format(d['tail'], '.1f') + ' s' if d['tail'] else ''} | {len(d['shots'])} shot, TB {mean:.1f} s, dài nhất {max(d['shots']):.1f} s | thoại {sum(d['words'])} từ (~{sum(d['words'])/WPS:.1f} s) | steady {d['steady']}, quick {d['quick']} | chữ giữ {d['hold']}, giọng thấp {d['lowv']}")
            long_lines = [w for w in d["words"] if w > 12]
            if long_lines:
                warns.append(f"{cid}: lượt thoại dài {max(long_lines)} từ (khoảng 12 từ trở xuống)")
            if max(d["shots"]) > 5.5:
                warns.append(f"{cid}: shot dài {max(d['shots']):.1f} s (chỉ giữ lâu ở đỉnh cảm xúc)")
        if not allshots:
            print("  (không có clip)"); continue
        cuts = len(allshots) - nclip + max(nclip - 1, 0)
        print(f"  TỔNG: {tot:.0f} s, {len(allshots)} shot, TB {sum(allshots)/len(allshots):.1f} s, trung vị {st.median(allshots):.1f} s, thoại {allwords} từ (~{allwords/WPS:.0f} s = {100*allwords/WPS/tot:.0f}% thời lượng)")
        print(f"  cú cắt mỗi 10 s (kể cả chỗ nối clip): {cuts/(tot/10):.1f} | khối steady: {100*nsteady/nblocks:.0f}%")
        if a.target and tot > a.target:
            warns.append(f"tập {tot:.0f} s vượt mục tiêu {a.target:.0f} s")
        # ver 7: thời gian chết do kiem_khung.py (K05, K06) kiểm; ở đây chỉ in số liệu tham khảo, không cảnh báo nhịp trung bình hay tỉ lệ thoại
        if sum(allshots) / len(allshots) > 4.0:
            warns.append("shot trung bình trên 4,0 s (xem K05, K06 trong kiem_khung.py)")
        for w in warns:
            print("  [WARN]", w)
    sys.exit(0)

if __name__ == "__main__":
    main()
