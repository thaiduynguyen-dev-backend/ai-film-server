#!/usr/bin/env python3
"""Kiểm nối clip (ver 17: chỉ ERROR hoặc ĐẠT): trạng thái cuối clip trước phải khớp START STATE clip sau, VÀ mọi người hoặc vật xuất hiện phải có nguồn.

Dùng:
  python kiem_noi_clip.py --xlsx phim.xlsx [--tab "Prompt video T2"]

Cặp clip liền nhau (cả khi sang tập kế, nếu tập trước mở LIEN_MACH hoặc không có thông tin) mà clip sau có Ảnh đầu (khác "không"):
  - vị trí (mét) của từng nhân vật: lấy từ tab ẩn "Đặc tả" (xy của người ở shot cuối hoặc đuôi clip trước so với `start_xy` của clip sau); lệch quá 0,35 m là ERROR.
    Prompt không còn chứa tọa độ (K19), nên không có tab Đặc tả thì bước này không chạy;
  - ERROR "xuất hiện không có nguồn": nhân vật có trong START STATE (hoặc CAST RULES) clip sau nhưng không có trong End state clip trước,
    trừ khi START STATE ghi người đó ở ngoài phòng ("outside", "beyond the closed door", "off-screen") VÀ TIMELINE clip sau có cảnh vào
    ("enters", "walks in", "steps in", "opens the door") trước lần đầu người đó vào khung (dòng In frame);
  - ERROR: người có ở cuối clip trước và có trong clip sau (REFERENCES) mà START STATE clip sau không nói người đó ở đâu;
  - ERROR: shot 1 của clip sau cùng trạm hoặc cùng cỡ cảnh với shot kể chuyện cuối của clip trước;
  - ERROR: ảnh đầu @KhungCuoi<Clip> không phải khung cuối của clip ngay trước.
Không thay cho việc đối chiếu với khung cuối THẬT của video clip trước (Sổ chuẩn: ai trong khung, ai ngoài khung).
"""
import argparse, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_khung as KF

POS = re.compile(r"([A-Z][A-Za-z]+) at \((-?\d+(?:\.\d+)?), ?([+-]?\d+(?:\.\d+)?)\)")
OUTSIDE = r"(?:outside|beyond the (?:closed )?(?:double )?door|off-screen|not in the (?:room|hall)|behind the closed)"
ENTER = r"(?i)\b(enters?|walks? in|steps? in|comes? in|opens? the (?:double )?door|pushes? the (?:double )?door)\b"
TOL = 0.35


def last_end(prompt):
    j = prompt.find("\nSOUND\n")
    k = prompt.rfind("End state (in motion):", 0, j if j > 0 else len(prompt))
    if k < 0:
        return ""
    e = prompt.find("\n", k)
    return prompt[k:e if e > 0 else len(prompt)]


def start_state(prompt):
    a = prompt.find("START STATE (0.0 s)\n")
    if a < 0:
        return ""
    a += len("START STATE (0.0 s)\n")
    b = prompt.find("\nCAMERA\n", a)
    return prompt[a:b if b > 0 else len(prompt)]


def positions(s):
    return {m.group(1): (float(m.group(2)), float(m.group(3))) for m in POS.finditer(s)}


def sentence_of(s, name):
    for part in re.split(r"(?<=[.;])\s+", s):
        if re.search(r"(?<!\w)" + name + r"(?!\w)", part):
            return part
    return ""


def opening_check(prev_id, prev_prompt, cur_id, cur_prompt):
    """Luật mở clip ver 14: shot 1 của clip nối bằng ảnh đầu phải khác SHOT KỂ CHUYỆN CUỐI của clip trước (ngay trước đuôi)
    ở CẢ trạm lẫn cỡ cảnh (ERROR)."""
    msgs = []
    ps, _ = KF.parse_shots(prev_prompt)
    cs, _ = KF.parse_shots(cur_prompt)
    if not ps or not cs:
        return msgs
    narr = [s for s in ps if not s.get("tail")]
    tail = next((s for s in ps if s.get("tail")), None)
    a, b = (narr[-1] if narr else ps[-1]), cs[0]
    if a["station"] and b["station"] and a["station"] == b["station"]:
        msgs.append(("ERROR", f"K21 shot 1 của {cur_id} dùng cùng trạm {b['station']} với shot kể chuyện cuối của {prev_id}: phải khác trạm (góc máy)"))
    if KF.size_class(a["size"]) and KF.size_class(a["size"]) == KF.size_class(b["size"]):
        msgs.append(("ERROR", f"K21 shot 1 của {cur_id} ({b['size']}) cùng cỡ cảnh với shot kể chuyện cuối của {prev_id} ({a['size']}): phải khác cỡ cảnh"))
    return msgs


def pair_check(prev_id, prev_prompt, cur_id, cur_prompt):
    msgs = []
    e, s = last_end(prev_prompt), start_state(cur_prompt)
    pe, ps = positions(e), positions(s)
    for n in sorted(set(pe) & set(ps)):
        d = math.dist(pe[n], ps[n])
        if d > TOL:
            msgs.append(("ERROR", f"K21 {n}: cuối {prev_id} ở {pe[n]} nhưng đầu {cur_id} ở {ps[n]} (lệch {d:.2f} m)"))
    people = KF.people_names(cur_prompt) or sorted(set(ps) | set(pe))
    shots, _ = KF.parse_shots(cur_prompt)
    for n in people:
        in_start = n in ps or re.search(r"(?<!\w)" + n + r"(?!\w)", s)
        in_prev = n in pe or re.search(r"(?<!\w)" + n + r"(?!\w)", e)
        if in_start and not in_prev:
            sent = sentence_of(s, n)
            if re.search(OUTSIDE, sent, re.I):
                first = next((sh for sh in shots if re.search(r"(?<!\w)" + n + r"(?!\w)", sh["in"])), None)
                if first is not None:
                    tl = "\n".join(x.get("action", "") for x in shots if x["n"] <= first["n"])
                    if not re.search(ENTER, tl):
                        msgs.append(("ERROR", f"K21 {n}: ở ngoài phòng ở START STATE nhưng vào khung ở shot {first['n']} mà TIMELINE không có cảnh vào (enters, walks in, opens the door...)"))
            else:
                msgs.append(("ERROR", f"K21 {n}: có trong START STATE của {cur_id} nhưng không có trong End state của {prev_id}: xuất hiện không có nguồn (cần có ở khung cuối clip trước, hoặc START STATE ghi ở ngoài phòng kèm cảnh vào)"))
        elif in_prev and not in_start:
            msgs.append(("ERROR", f"K21 {n}: có ở cuối {prev_id} và có trong {cur_id} nhưng START STATE của {cur_id} không nói {n} ở đâu (trong khung, ở ngoài phòng kèm cảnh vào, hoặc đã rời đi)"))
    return msgs


def load_open(path):
    """Tập N có mở LIEN_MACH vào tập N+1 không: đọc từ tab 'Kịch bản tách' (cột Nối tiếp của cảnh đầu tập N+1: LIEN_TIEP hoặc CAT);
    không có tab thì coi mọi tập là liền mạch."""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True)
        if "Kịch bản tách" not in wb.sheetnames:
            return {}
        ws = wb["Kịch bản tách"]
        hdr = [c for c in next(ws.iter_rows(min_row=3, max_row=3, values_only=True))]
        ix = {h: i for i, h in enumerate(hdr)}
        first = {}
        for r in ws.iter_rows(min_row=4, values_only=True):
            if r and r[ix["Loại"]] == "Cảnh" and int(r[ix["Tập"]]) not in first:
                first[int(r[ix["Tập"]])] = r[ix["Nối tiếp"]]
        return {ep - 1: ("CUT" if v == "CAT" else "LIEN_MACH") for ep, v in first.items() if ep > 1}
    except Exception:
        return {}


def load_spec(path):
    """Tab ẩn 'Đặc tả' (sinh_prompt.py ghi qua xlsx_tools add-video): {clip: spec dict}."""
    try:
        import json, openpyxl
        wb = openpyxl.load_workbook(path, read_only=True)
        if "Đặc tả" not in wb.sheetnames:
            return {}
        out = {}
        for r in wb["Đặc tả"].iter_rows(min_row=4, values_only=True):
            if r and r[0] and r[1]:
                out[str(r[0])] = json.loads(r[1])
        return out
    except Exception:
        return {}


def end_xy(spec):
    """Vị trí cuối clip (mét) từ đặc tả: người ở đuôi nếu có, không thì ở shot kể chuyện cuối."""
    out = {}
    people = []
    if spec.get("tail"):
        people = [it["person"] for it in spec["tail"].get("people", []) if isinstance(it, dict) and "person" in it]
    if not people and spec.get("shots"):
        last = spec["shots"][-1].get("in")
        people = [it["person"] for it in last if isinstance(it, dict) and "person" in it] if isinstance(last, list) else []
    for p in people:
        if p.get("xy"):
            out[p["name"]] = tuple(p["xy"])
    return out


def spec_position_check(prev_id, cur_id, spec):
    msgs = []
    sp, sc = spec.get(str(prev_id)), spec.get(str(cur_id))
    if not sp or not sc:
        return msgs
    e, st = end_xy(sp), {k: tuple(v) for k, v in (sc.get("start_xy") or {}).items()}
    for n in sorted(set(e) & set(st)):
        d = math.dist(e[n], st[n])
        if d > TOL:
            msgs.append(("ERROR", f"K21 {n}: cuối {prev_id} ở {e[n]} nhưng đầu {cur_id} ở {st[n]} (lệch {d:.2f} m, theo tab Đặc tả)"))
    return msgs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tab")
    a = ap.parse_args()
    import openpyxl
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    wb = openpyxl.load_workbook(a.xlsx)
    tabs = [a.tab] if a.tab else sorted([n for n in wb.sheetnames if n.startswith("Prompt video")], key=lambda n: int(re.search(r"\d+", n).group(0)))
    openmap = load_open(a.xlsx)
    spec = load_spec(a.xlsx)
    rows = []  # (tập, clip, ảnh đầu, prompt)
    for tn in tabs:
        ws = wb[tn]
        hdr = {ws.cell(3, c).value: c for c in range(1, ws.max_column + 1)}
        ep = int(re.search(r"\d+", tn).group(0))
        for r in range(4, ws.max_row + 1):
            if ws.cell(r, 1).value:
                rows.append((ep, ws.cell(r, 1).value, str(ws.cell(r, hdr["Ảnh đầu"]).value or "không"), ws.cell(r, hdr["Prompt (EN)"]).value or ""))
    errors = 0
    print("== nối clip")
    for i in range(1, len(rows)):
        prev, cur = rows[i - 1], rows[i]
        if cur[2].strip().lower() in ("không", "khong", "", "none"):
            continue
        if prev[0] != cur[0] and openmap.get(prev[0], "LIEN_MACH") == "CUT":
            continue
        msgs = pair_check(prev[1], prev[3], cur[1], cur[3])
        msgs += opening_check(prev[1], prev[3], cur[1], cur[3])
        msgs += spec_position_check(prev[1], cur[1], spec)
        mf = re.search(r"^@KhungCuoi(\w+):", cur[3], re.M)
        if mf and mf.group(1) != str(prev[1]):
            msgs.append(("ERROR", f"K21 ảnh đầu @KhungCuoi{mf.group(1)} không phải khung cuối của clip trước ({prev[1]}): đính kèm đúng last frame của clip ngay trước"))
        print(f"-- {prev[1]} -> {cur[1]}: " + ("khớp" if not msgs else f"{len(msgs)} điểm"))
        for lv, m in msgs:
            print(f"   [{lv}] {m}")
            errors += lv == "ERROR"
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
