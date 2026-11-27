# -*- coding: utf-8 -*-
"""Kiểm đa dạng góc máy. Dùng:
  python kiem_goc_may.py --xlsx FILE.xlsx [--state FILE.xlsx|state.json] [--tab "Prompt video T2"]
Đọc mọi tab 'Prompt video T{N}' theo thứ tự tập, lấy từng shot: bộ ba (người chính, cỡ cảnh, trạm máy).
  trạm máy = ảnh địa điểm dùng làm góc nhìn của shot (SanhChinhTrai, SanhChinhGoc, ...).
G01 ERROR  cùng bộ ba xuất hiện hai lần trong cửa sổ 3 clip liền (kể cả trong cùng clip)
Đuôi tham chiếu (shot "reference tail", 1 giây, bị cắt ở hậu kỳ) được miễn: không tính vào bộ ba và không kiểm xoay.
Clip có cột "Quy tắc" khác v7 hoặc v8 (hoặc tab không có cột) là clip cũ: vẫn tính vào cửa sổ nhưng không bị báo lỗi.
Cửa sổ chạy xuyên ranh giới tập khi tập trước mở LIEN_MACH (đọc từ trạng thái kịch bản; không có thì coi là liền mạch).
Shot đối shot trong cùng clip (Nora rồi Damian) không bị coi là lặp vì khác người chính.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_khung as KF


def clip_rows(wb, tab=None):
    tabs = [tab] if tab else sorted([n for n in wb.sheetnames if n.startswith("Prompt video")], key=lambda n: int(re.search(r"\d+", n).group(0)))
    out = []
    for tn in tabs:
        ws = wb[tn]
        col = next((c for c in range(1, ws.max_column + 1) if ws.cell(row=3, column=c).value == "Prompt (EN)"), None)
        if col is None:
            continue
        ep = int(re.search(r"\d+", tn).group(0))
        rcol = next((c for c in range(1, ws.max_column + 1) if ws.cell(row=3, column=c).value == "Quy tắc"), None)
        for r in range(4, ws.max_row + 1):
            if ws.cell(row=r, column=1).value and ws.cell(row=r, column=col).value:
                legacy = rcol is None or not re.match(r"^v[789]", str(ws.cell(row=r, column=rcol).value or "").lower())
                out.append((ep, str(ws.cell(row=r, column=1).value), str(ws.cell(row=r, column=col).value), legacy))
    return out


def load_open(state_path):
    if not state_path:
        return {}
    try:
        import kb_tap_reader as K
        st = K.load_state(state_path)
        return {int(k): (v.get("kieu_mo") or "LIEN_MACH") for k, v in (st or {}).get("episodes", {}).items()}
    except Exception:
        return {}


def analyse(rows, openmap):
    errs, table = [], []
    seq = []  # [(clip_id, ep, [shots])]
    legacy_ids = set()
    for ep, cid, prompt, *rest in rows:
        if rest and rest[0]:
            legacy_ids.add(cid)
        shots, _ = KF.parse_shots(prompt)
        cont = bool(re.search(r"@KhungCuoi\w+", prompt))
        seq.append((cid, ep, shots, cont))
    group_start = 0
    exempt = set()  # ver 8: không còn ngoại lệ; shot mở của clip nối phải khác khung cuối clip trước (kiem_noi_clip.py)
    for i, (cid, ep, shots, cont) in enumerate(seq):
        if i > 0 and seq[i - 1][1] != ep and openmap.get(seq[i - 1][1], "LIEN_MACH") == "CUT":
            group_start = i
        lo = max(group_start, i - 2)
        for si, s in enumerate(shots):
            trip = (s["person"], s["size"], s["station"])
            if s.get("tail"):
                continue
            table.append((cid, s["n"], *trip))
            if (i, si) in exempt:
                continue
            found = None
            for j in range(lo, i + 1):
                for sj, t in enumerate(seq[j][2]):
                    if j == i and sj >= si:
                        break
                    if (j, sj) in exempt or t.get("tail"):
                        continue
                    if (t["person"], t["size"], t["station"]) == trip and trip[2]:
                        found = (seq[j][0], t["n"])
                        break
                if found:
                    break
            if found:
                errs.append(("ERROR", "G01", f"{cid} shot {s['n']}: bộ ba (người {trip[0]}, cỡ {trip[1]}, trạm {trip[2]}) đã dùng ở {found[0]} shot {found[1]} (cửa sổ 3 clip). Đổi trạm máy hoặc cỡ cảnh."))
    errs = [e for e in errs if e[2].split()[0].rstrip(":") not in legacy_ids]  # clip viết trước ver 7 chỉ làm nền cho cửa sổ, không báo lỗi
    return errs, table


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tab")
    ap.add_argument("--state")
    ap.add_argument("--only-from", help="chỉ báo lỗi từ clip này trở đi (ví dụ T2C01); các clip trước vẫn tính vào cửa sổ 3 clip (dùng cho phim đã dựng trước ver 7)")
    a = ap.parse_args()
    from openpyxl import load_workbook
    wb = load_workbook(a.xlsx)
    rows = clip_rows(wb, a.tab)
    errs, table = analyse(rows, load_open(a.state or a.xlsx))
    if a.only_from:
        ids = [r[1] for r in rows]
        keep = set(ids[ids.index(a.only_from):]) if a.only_from in ids else set(ids)
        errs = [e for e in errs if e[2].split()[0].rstrip(":") in keep]
    print("clip | shot | người | cỡ | trạm")
    for t in table:
        print(" | ".join(str(x) for x in t))
    for lv, c, m in errs:
        print(f"[{lv}] {c} {m}")
    print(f"=> {len(errs)} lỗi")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
