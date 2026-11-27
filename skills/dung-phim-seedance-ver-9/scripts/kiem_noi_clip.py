#!/usr/bin/env python3
"""Kiểm nối clip: trạng thái cuối clip trước phải khớp START STATE clip sau, VÀ mọi người hoặc vật xuất hiện phải có nguồn.

Dùng:
  python kiem_noi_clip.py --xlsx phim.xlsx [--tab "Prompt video T2"] [--state FILE]

Cặp clip liền nhau (cả khi sang tập kế, nếu tập trước mở LIEN_MACH hoặc không có thông tin) mà clip sau có Ảnh đầu (khác "không"):
  - so vị trí "Tên at (x, y)" của từng nhân vật, lệch quá 0,35 m là ERROR;
  - ERROR "xuất hiện không có nguồn": nhân vật có trong START STATE (hoặc CAST RULES) clip sau nhưng không có trong End state clip trước,
    trừ khi START STATE ghi người đó ở ngoài phòng ("outside", "beyond the closed door", "off-screen") VÀ TIMELINE clip sau có cảnh vào
    ("enters", "walks in", "steps in", "opens the door") trước lần đầu người đó vào khung (dòng In frame);
  - WARN: người có ở clip trước mà biến mất ở clip sau; các từ chỉ đồ vật chỉ có một bên.
Nếu End state và START STATE tạo từ cùng một chuỗi thì kiểm này luôn qua. Không thay cho việc đối chiếu với khung cuối THẬT
của video clip trước (Sổ chuẩn: ai trong khung, ai ngoài khung).
"""
import argparse, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_khung as KF

POS = re.compile(r"([A-Z][A-Za-z]+) at \((-?\d+(?:\.\d+)?), ?([+-]?\d+(?:\.\d+)?)\)")
OBJ = ["bag", "phone", "glass", "shards", "sheets", "pen", "certificate", "graze", "notice"]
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


def objs(s):
    low = s.lower()
    return {w for w in OBJ if re.search(r"\b" + w, low)}


def sentence_of(s, name):
    for part in re.split(r"(?<=[.;])\s+", s):
        if re.search(r"(?<!\w)" + name + r"(?!\w)", part):
            return part
    return ""


def opening_check(prev_id, prev_prompt, cur_id, cur_prompt):
    """Luật mở clip: shot 1 của clip nối bằng ảnh đầu phải khác khung cuối clip trước ở CẢ trạm lẫn cỡ cảnh."""
    msgs = []
    ps, _ = KF.parse_shots(prev_prompt)
    cs, _ = KF.parse_shots(cur_prompt)
    if not ps or not cs:
        return msgs
    a, b = ps[-1], cs[0]
    if a["station"] and b["station"] and a["station"] == b["station"]:
        msgs.append(("ERROR", f"shot 1 của {cur_id} dùng cùng trạm {b['station']} với shot cuối {prev_id}: phải khác trạm (góc máy) so với ảnh đầu"))
    if KF.size_class(a["size"]) and KF.size_class(a["size"]) == KF.size_class(b["size"]):
        msgs.append(("ERROR", f"shot 1 của {cur_id} ({b['size']}) cùng cỡ cảnh với shot cuối {prev_id} ({a['size']}): phải khác cỡ cảnh so với ảnh đầu"))
    return msgs


def tail_check(prev_id, prev_prompt, cur_id, cur_prompt):
    """Đuôi tham chiếu của clip hiện tại nên cùng trạm với ảnh đầu (shot cuối clip trước). Giả thuyết, WARN."""
    ps, _ = KF.parse_shots(prev_prompt)
    cs, _ = KF.parse_shots(cur_prompt)
    if cs and ps and cs[-1].get("tail") and cs[-1]["station"] != ps[-1]["station"]:
        return [("WARN", f"đuôi của {cur_id} ở trạm {cs[-1]['station']} khác trạm của ảnh đầu ({ps[-1]['station']}): đề xuất đuôi cùng trạm với ảnh đầu để giữ bố cục (giả thuyết, xem khung-hinh.md)")]
    return []


def pair_check(prev_id, prev_prompt, cur_id, cur_prompt):
    msgs = []
    e, s = last_end(prev_prompt), start_state(cur_prompt)
    pe, ps = positions(e), positions(s)
    for n in sorted(set(pe) & set(ps)):
        d = math.dist(pe[n], ps[n])
        if d > TOL:
            msgs.append(("ERROR", f"{n}: cuối {prev_id} ở {pe[n]} nhưng đầu {cur_id} ở {ps[n]} (lệch {d:.2f} m)"))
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
                        msgs.append(("ERROR", f"{n}: ở ngoài phòng ở START STATE nhưng vào khung ở shot {first['n']} mà TIMELINE không có cảnh vào (enters, walks in, opens the door...)"))
            else:
                msgs.append(("ERROR", f"{n}: có trong START STATE của {cur_id} nhưng không có trong End state của {prev_id}: xuất hiện không có nguồn (cần có ở khung cuối clip trước, hoặc START STATE ghi ở ngoài phòng kèm cảnh vào)"))
        elif in_prev and not in_start:
            msgs.append(("WARN", f"{n}: có ở cuối {prev_id} nhưng không có ở đầu {cur_id} (đã rời khung? cần cảnh ra)"))
    oe, os_ = objs(e), objs(s)
    for w in sorted(oe ^ os_):
        msgs.append(("WARN", f"đồ '{w}' chỉ nhắc ở {'cuối ' + prev_id if w in oe else 'đầu ' + cur_id}"))
    return msgs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tab")
    ap.add_argument("--state")
    a = ap.parse_args()
    import openpyxl
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kiem_goc_may as G
    wb = openpyxl.load_workbook(a.xlsx)
    tabs = [a.tab] if a.tab else sorted([n for n in wb.sheetnames if n.startswith("Prompt video")], key=lambda n: int(re.search(r"\d+", n).group(0)))
    openmap = G.load_open(a.state or a.xlsx)
    rows = []  # (tập, clip, ảnh đầu, prompt, áp dụng luật mở clip v8)
    for tn in tabs:
        ws = wb[tn]
        hdr = {ws.cell(3, c).value: c for c in range(1, ws.max_column + 1)}
        ep = int(re.search(r"\d+", tn).group(0))
        for r in range(4, ws.max_row + 1):
            if ws.cell(r, 1).value:
                rule = str(ws.cell(r, hdr["Quy tắc"]).value or "") if "Quy tắc" in hdr else ""
                rows.append((ep, ws.cell(r, 1).value, str(ws.cell(r, hdr["Ảnh đầu"]).value or "không"), ws.cell(r, hdr["Prompt (EN)"]).value or "", re.match(r"^v[89]", rule.lower())))
    errors = 0
    print("== nối clip")
    for i in range(1, len(rows)):
        prev, cur = rows[i - 1], rows[i]
        if cur[2].strip().lower() in ("không", "khong", "", "none"):
            continue
        if prev[0] != cur[0] and openmap.get(prev[0], "LIEN_MACH") == "CUT":
            continue
        msgs = pair_check(prev[1], prev[3], cur[1], cur[3])
        if cur[4]:
            msgs += opening_check(prev[1], prev[3], cur[1], cur[3])
            msgs += tail_check(prev[1], prev[3], cur[1], cur[3])
        mf = re.search(r"^@KhungCuoi(\w+):", cur[3], re.M)
        if mf and mf.group(1) != str(prev[1]):
            msgs.append(("ERROR", f"ảnh đầu @KhungCuoi{mf.group(1)} không phải khung cuối của clip trước ({prev[1]}): đính kèm đúng last frame của clip ngay trước"))
        print(f"-- {prev[1]} -> {cur[1]}: " + ("khớp" if not msgs else f"{len(msgs)} điểm"))
        for lv, m in msgs:
            print(f"   [{lv}] {m}")
            errors += lv == "ERROR"
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
