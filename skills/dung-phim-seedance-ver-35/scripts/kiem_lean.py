#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm prompt "lean" (ver 26 và 27): L01 đến L07 và V11 (đoạn Khung cuối). Chỉ ERROR hoặc ĐẠT.

Prompt lean là bản gửi Dreamnia (ngắn, khoảng 400 đến 600 từ). Bản đầy đủ cũ vẫn được dựng để các cổng cũ (K, E, N, P, V, C, B) kiểm đặc tả;
kiem_tat_ca.py kiểm bản đầy đủ đó trên một bản sao tạm của xlsx, còn file này kiểm CHÍNH bản lean trong cột Prompt (EN).

Dùng:  python kiem_lean.py --xlsx phim.xlsx [--clip T1C02]

  L01 đủ các phần theo thứ tự: dòng phong cách (mở đầu "Live-action film look"), REFERENCES, SHOTS, AUDIO, CONTINUITY; không còn khối cũ
      (START STATE, SPATIAL LOCK, HARD RULES, TIMELINE, NEGATIVES, FINAL CHECK, LAYOUT LOCK).
  L02 độ dài tối đa 4.500 ký tự (mục tiêu 4.000).
  L03 mỗi shot ghi "Shot n, D s:" với D số nguyên (không ghi từ đến); số shot và tổng thời lượng khớp đặc tả (kể cả đuôi).
  L04 mỗi câu thoại {...} của đặc tả nằm nguyên văn, đúng shot, và không có câu thoại nào khác.
  L05 mọi tài sản của clip, trạm dùng và ảnh khung cuối đều có dòng "@Tên:"; dòng khung cuối dạng "reference for the positions and state of the characters: ...".
  L06 clip có đuôi: có câu "All speech is finished before X s" và X không muộn hơn (bắt đầu đuôi trừ 0,8 s).
  L07 SHOTS không dùng @; mỗi shot ghi ảnh địa điểm bằng 'the location image X' và X có dòng @X trong REFERENCES; mọi trạm của đặc tả xuất hiện trong SHOTS.
  L09 (ver 29) dòng mở đầu không ghi tỉ lệ khung (9:16) hay số giây; có câu tóm tắt lean.summary (chủ thể, bối cảnh, sự việc; tối đa 260 ký tự) ngay trong dòng mở đầu.
  L10 (ver 30) chữ trên hình: đặc tả có text_on_screen thì prompt có khối ON-SCREEN TEXT (giữa SHOTS và AUDIO) với đúng từng dòng `mã | vật | "chữ"`; không có chữ thì không có khối.
  V11 đoạn Khung cuối (shot cuối là đuôi): có đủ tên mọi người của đuôi; câu máy "the camera stands on the <phía> side of the room looking <hướng>" đúng với trạm và vị trí;
      thứ tự "From left to right in the frame:" đúng khi các người ở ô trái-phải khác nhau (từ 3 độ trở lên); không có "behind the table";
      có câu "nobody behind it" khi có vật neo; người có sự kiện bước đi (moves) mà cách vật neo trên 0,8 m thì câu nói về người đó không được ghi "at the table".
"""
import argparse, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vi_tri as VT, tram_may as TM, giong_lib as GL

MAX_LEN = 4500
OLD_BLOCKS = ["START STATE", "SPATIAL LOCK", "HARD RULES", "TIMELINE", "NEGATIVES", "FINAL CHECK", "LAYOUT LOCK", "CAST RULES"]
SEC = ["REFERENCES", "SHOTS", "AUDIO", "CONTINUITY"]
INT_RE = re.compile(r"^\d+$")


def is_lean(text):
    return str(text).lstrip().startswith("Live-action film look")


def split_shots(text):
    """{n: đoạn}, đoạn đuôi (shot cuối) tách riêng bằng tiêu đề 'Shot n, D s, final frame'."""
    out, cur = {}, None
    for ln in text.split("\n"):
        m = re.match(r"^Shot (\d+), ([\d.]+) s(, final frame)?[,:]", ln)
        if m:
            cur = int(m.group(1))
            out[cur] = {"dur": m.group(2), "final": bool(m.group(3)), "text": ln}
        elif cur is not None and ln.strip() and not re.match(r"^(AUDIO|CONTINUITY|REFERENCES|SHOTS|ON-SCREEN TEXT)", ln):
            out[cur]["text"] += "\n" + ln
        elif re.match(r"^(AUDIO|CONTINUITY|ON-SCREEN TEXT)", ln):
            cur = None
    return out


def box_dist(p, b):
    dx = max(b[0] - p[0], 0, p[0] - b[2]); dy = max(b[1] - p[1], 0, p[1] - b[3])
    return math.hypot(dx, dy)


def check_lean(text, c, stations, objs, img_ids=None):
    """c: đặc tả clip (có c['lean'] với tail_xy, tail_station sinh bởi sinh_prompt). Trả về [(mã, thông điệp)]."""
    E = []
    add = lambda code, msg: E.append((code, msg))
    lean = c.get("lean") or {}
    if not is_lean(text):
        add("L01", "prompt không mở đầu bằng 'Live-action film look' (không phải dạng lean)")
        return E
    head = text.lstrip().split("\n")[0]
    if re.search(r"9:16|\b\d+(?:\.\d+)?[- ]seconds?\b", head):
        add("L09", "dòng mở đầu còn ghi tỉ lệ khung hoặc số giây: bỏ, đặt ở cài đặt Dreamnia")
    sm = str(lean.get("summary") or "").strip()
    if not sm:
        add("L09", "đặc tả thiếu lean.summary (câu tóm tắt: chủ thể, bối cảnh, sự việc)")
    elif sm not in head:
        add("L09", "câu tóm tắt lean.summary không nằm trong dòng mở đầu của prompt")
    elif len(sm) > 260:
        add("L09", f"câu tóm tắt dài {len(sm)} ký tự, tối đa 260")
    ost = c.get("text_on_screen") or []
    has_blk = re.search(r"(?m)^ON-SCREEN TEXT\b", text) is not None
    if ost and not has_blk:
        add("L10", "đặc tả có chữ trên hình nhưng prompt lean thiếu khối ON-SCREEN TEXT")
    elif not ost and has_blk:
        add("L10", "prompt lean có khối ON-SCREEN TEXT nhưng đặc tả không có text_on_screen")
    elif ost:
        pos_b = re.search(r"(?m)^ON-SCREEN TEXT\b", text).start()
        a_pos = re.search(r"(?m)^AUDIO\b", text)
        s_pos = re.search(r"(?m)^SHOTS\b", text)
        if a_pos and s_pos and not (s_pos.start() < pos_b < a_pos.start()):
            add("L10", "khối ON-SCREEN TEXT phải nằm giữa SHOTS và AUDIO")
        for t in ost:
            line = f'{t["code"]} | {t["where"]} | "{t["text"]}"'
            if line not in text:
                add("L10", f"thiếu hoặc sai dòng chữ trên hình: {line[:90]}")
    for b in OLD_BLOCKS:
        if re.search(rf"(?m)^{re.escape(b)}\b", text):
            add("L01", f"còn khối cũ '{b}' trong prompt lean")
    pos = []
    for s in SEC:
        m = re.search(rf"(?m)^{s}\b", text)
        if not m:
            add("L01", f"thiếu phần {s}")
        else:
            pos.append(m.start())
    if pos != sorted(pos):
        add("L01", "các phần REFERENCES, SHOTS, AUDIO, CONTINUITY sai thứ tự")
    if len(text) > MAX_LEN:
        add("L02", f"prompt lean dài {len(text)} ký tự, tối đa {MAX_LEN} (mục tiêu 4.000): bỏ câu lặp")
    sh = split_shots(text)
    story = c.get("shots", [])
    tail = c.get("tail")
    want = len(story) + (1 if tail else 0)
    if len(sh) != want:
        add("L03", f"có {len(sh)} shot trong prompt, đặc tả có {want}")
    tot = 0.0
    for n, d in sh.items():
        if not INT_RE.match(d["dur"]):
            add("L03", f"shot {n}: thời lượng '{d['dur']} s' không phải số nguyên")
        tot += float(d["dur"])
    if abs(tot - float(c["dur"])) > 0.01:
        add("L03", f"tổng thời lượng các shot {tot:g} s khác dur {c['dur']}")
    if re.search(r"Shot \d+ \(", text) or re.search(r"\b\d+(\.\d+)?-\d+(\.\d+)?\s*s\b", "\n".join(ln for ln in text.split("\n") if ln.startswith("Shot "))):
        add("L03", "tiêu đề shot còn ghi khoảng từ-đến; chỉ ghi thời lượng")
    # L04 thoại
    for i, s in enumerate(story, start=1):
        want_l = re.findall(r"\{([^}]+)\}", s.get("lean_action") or s["action"])
        got = re.findall(r"\{([^}]+)\}", sh.get(i, {}).get("text", ""))
        if want_l != got:
            add("L04", f"shot {i}: thoại trong prompt {got} khác đặc tả {want_l}")
    allbr = re.findall(r"\{([^}]+)\}", text)
    if len(allbr) != sum(len(re.findall(r"\{([^}]+)\}", s["action"])) for s in story):
        add("L04", "tổng số câu thoại trong prompt khác đặc tả")
    # L05, L07 tham chiếu
    refsec = text.split("SHOTS")[0]
    names = set(re.findall(r"(?m)^@(\w+)", refsec)) | set(re.findall(r"@(\w+)", refsec.split("REFERENCES")[-1]))
    need = list(c.get("refs", [])) + ([c["frame"]] if c.get("frame") else [])
    for n in need:
        if n not in names:
            add("L05", f"thiếu dòng tham chiếu @{n}")
    for st in {s.get("st") for s in story if s.get("st")} | ({tail.get("station")} if tail and tail.get("station") else set()):
        if st not in names:
            add("L05", f"thiếu @{st} (trạm dùng trong shot)")
    if c.get("frame") and not re.search(rf"@{c['frame']}: reference for the positions and state of the characters: ", text):
        add("L05", f"dòng @{c['frame']} phải ghi 'reference for the positions and state of the characters: ...'")
    for v in c.get("voices", []):
        if f"@{v}Voice" not in text:
            add("L05", f"thiếu @{v}Voice")
    shots_txt = text.split("SHOTS", 1)[-1].split("AUDIO")[0]
    if "@" in shots_txt:
        add("L07", "SHOTS còn dùng @ (ver 27: @ chỉ trong REFERENCES; ảnh địa điểm ghi 'the location image X')")
    for n in set(re.findall(r"the location image (\w+)", shots_txt)):
        if n not in names:
            add("L07", f"shot dùng ảnh {n} nhưng REFERENCES không có @{n}")
    for st in {s.get("st") for s in story if s.get("st")}:
        if not re.search(rf"the location image {st}\b", shots_txt):
            add("L07", f"đặc tả dùng trạm {st} nhưng không shot nào ghi 'the location image {st}'")
    # L06 giọng ở đuôi
    if tail:
        m = re.search(r"All speech is finished before ([\d.]+) s", text)
        t0 = float(c["dur"]) - float(tail.get("dur", 1.0))
        if not m:
            add("L06", "thiếu câu 'All speech is finished before X s' (đuôi phải im hẳn)")
        elif float(m.group(1)) > t0 - GL.load().get("dem_truoc_duoi_s", 0.8) + 0.001:
            add("L06", f"X={m.group(1)} s muộn hơn bắt đầu đuôi trừ đệm ({t0 - GL.load().get('dem_truoc_duoi_s', 0.8):.1f} s)")
        if "no voice" not in text:
            add("L06", "thiếu 'no voice' cho đoạn cuối")
    # V11
    if tail and sh:
        last = sh[max(sh)]
        ft = last["text"]
        if not last["final"]:
            add("V11", "shot cuối không phải 'final frame' (đuôi)")
        txy = {k: tuple(v) for k, v in (lean.get("tail_xy") or {}).items()}
        if not txy:
            add("V11", "đặc tả thiếu lean.tail_xy (sinh_prompt phải ghi vị trí đuôi)")
        else:
            for nm in txy:
                if nm not in ft:
                    add("V11", f"khung cuối không nhắc {nm}")
            rec = stations.get(lean.get("tail_station") or tail.get("station"))
            vi = VT.view_info(rec, txy, objs) if rec else None
            m = re.search(r"camera stands on the (\w+) side of the room looking (\w+)", ft)
            if not m:
                add("V11", "khung cuối thiếu câu 'the camera stands on the <phía> side of the room looking <hướng>'")
            elif vi and (m.group(1), m.group(2)) != (vi["cam_side"], vi["look"]):
                add("V11", f"khung cuối ghi máy ở phía {m.group(1)} nhìn {m.group(2)}, tính từ trạm ra phía {vi['cam_side']} nhìn {vi['look']}")
            if rec and len(txy) >= 2:
                offs = {k: TM.screen_info(rec, p)["off"] for k, p in txy.items()}
                ordered = sorted(offs, key=lambda k: -offs[k])
                distinct = all(abs(offs[a] - offs[b]) >= 3 for i, a in enumerate(ordered) for b in ordered[i + 1:])
                mo = re.search(r"From left to right in the frame: (.*?)(?:\.|$)", ft, re.S)
                if distinct:
                    if not mo:
                        add("V11", f"thiếu 'From left to right in the frame:' (các người ở ô khác nhau: {', '.join(ordered)})")
                    else:
                        pos_ = [(ft.find(k, mo.start()), k) for k in ordered]
                        if [k for _, k in sorted(pos_)] != ordered or any(p < 0 for p, _ in pos_):
                            add("V11", f"thứ tự trái-phải ghi sai; tính từ xy và trạm ra: {', '.join(ordered)}")
            if re.search(r"(?i)behind the (signing )?table", ft):
                add("V11", "khung cuối ghi 'behind the table' (mơ hồ, mô hình hiểu thành đứng sau bàn): dùng 'nobody behind it'")
            o, b = VT.anchors(objs, c.get("anchor"), (sum(p[0] for p in txy.values()) / max(1, len(txy)), sum(p[1] for p in txy.values()) / max(1, len(txy)))) if txy else (None, None)
            if o and not re.search(r"(?i)nobody (is )?behind", ft):
                add("V11", "khung cuối thiếu 'nobody behind it' (không ai đứng sau bàn)")
            moved = {nm for s in story for e in (s.get("events") or []) for nm in e.get("moves", [])
                     if any(k in " ".join(e.get("kw", [])).lower() for k in ("step", "walk", "move", "cross"))}
            if b:
                for nm, p in txy.items():
                    if nm in moved and box_dist(p, b) > 0.8:
                        for seg in re.split(r"[;.]", ft):
                            if nm in seg and re.search(r"(?i)at the (signing )?table|table's \w+ edge", seg):
                                add("V11", f"{nm} đã bước ra ở shot trước (cách vật neo {box_dist(p, b):.1f} m) nhưng khung cuối ghi {nm} ở sát bàn: mâu thuẫn nhân quả")
    # L08 (ver 28): vật có ảnh riêng (đạo cụ, đồ tháo được) xuất hiện trong SHOTS thì REFERENCES phải có @ của nó
    ids = set(img_ids if img_ids is not None else (lean.get("img_ids") or []))
    if ids:
        m_ref = re.search(r"(?m)^REFERENCES\b", text)
        m_sh = re.search(r"(?m)^SHOTS\b", text)
        m_au = re.search(r"(?m)^AUDIO\b", text)
        if m_ref and m_sh:
            ref_part = text[m_ref.start():m_sh.start()]
            body = text[m_sh.start():(m_au.start() if m_au and m_au.start() > m_sh.start() else len(text))].lower()
            for o in objs or []:
                if str(o.get("loai", "")) not in ("DAO_CU", "DI_DONG") or o.get("id") not in ids:
                    continue
                kws = [k.strip().lower() for k in str(o.get("kw", "")).split("|") if k.strip()]
                if any(re.search(r"(?<![a-z])" + re.escape(k), body) for k in kws) and f"@{o['id']}" not in ref_part:
                    add("L08", f"'{o['id']}' xuất hiện trong SHOTS nhưng REFERENCES không có dòng @{o['id']}")
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--clip")
    a = ap.parse_args()
    from openpyxl import load_workbook
    import bo_canh_lib as L
    wb = load_workbook(a.xlsx)
    specs = L.specs(wb)
    stations = TM.load_stations_wb(wb)
    objs = L.sheet_rows(wb, "Sổ đồ vật") or []
    img_ids = set()
    if "Ảnh tham chiếu" in wb.sheetnames:
        wsi = wb["Ảnh tham chiếu"]
        for r in range(1, wsi.max_row + 1):
            ten, st = wsi.cell(r, 3).value, str(wsi.cell(r, 7).value or "")
            if ten and ten != "Tên asset" and not st.startswith("Không dùng"):
                img_ids.add(str(ten))
    n_lean, bad = 0, 0
    for cl in L.video_clips(wb):
        if a.clip and cl["clip"] != a.clip:
            continue
        if not is_lean(cl["prompt"]):
            continue
        n_lean += 1
        c = specs.get(cl["clip"])
        if not c:
            print(f"[ERROR] {cl['clip']}: thiếu đặc tả trong tab Đặc tả")
            bad += 1
            continue
        if c.get("frozen"):
            continue
        for code, msg in check_lean(cl["prompt"], c, stations, objs, img_ids):
            print(f"[ERROR] {code} {cl['clip']}: {msg}")
            bad += 1
    print(f"=> {'ĐẠT' if not bad else str(bad) + ' lỗi'} ({n_lean} clip lean)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
