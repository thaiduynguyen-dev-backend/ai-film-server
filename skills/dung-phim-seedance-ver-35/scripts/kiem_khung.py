# -*- coding: utf-8 -*-
"""Kiểm khung hình từng shot của một prompt (ver 17: chỉ ERROR hoặc ĐẠT, không còn cảnh báo).
Dùng độc lập: python kiem_khung.py prompt.txt, hoặc được kiem_prompt.py gọi.

K00 ERROR  không nhận ra người nào từ REFERENCES (cần dòng "@Tên: her|his face, hairstyle and clothing ...")
K01 ERROR  còn dòng 'NOT in this shot' (mọi điều cấm gom xuống NEGATIVES, chỉ dùng từ chung)
K02 ERROR  shot từ trung cảnh trở ra mà người trong khung không ghi dạng  Tên (screen-left|screen-center|screen-right, tư thế, LEFT hand ..., RIGHT hand ...)
K03 ERROR  tay trong khung chưa nêu LEFT hay RIGHT (cận mặt không cần tả tay; nhưng tay đã vào khung thì phải nêu bên)
K05 ERROR  thời gian chết: khoảng giữa hai sự kiện trong một shot dài hơn 3,0 giây
K06 ERROR  shot dài hơn 3,0 giây mà không có mốc thời gian sự kiện nào ('At N s ...' hoặc thoại có mốc)
K07 ERROR  NEGATIVES thiếu câu chung 'No additional people ...'
K08 ERROR  ảnh địa điểm đính kèm khác tập trạm dùng trong các shot (dùng ảnh nào đính kèm ảnh đó, không thừa không thiếu)
K09 ERROR  hướng nhìn hoặc vị trí máy theo la bàn trong dòng shot hoặc dòng ảnh địa điểm ("looking north", "from the west wall", "south-east corner", "diagonal")
K15 ERROR  đuôi tham chiếu (shot "reference tail"): phải là shot cuối, duy nhất, 0,8 đến 1,5 giây, không thoại, không sự kiện truyện (mốc "At N s"), đủ người
K17 ERROR  ver 17: hai người trong cùng một shot (kể cả đuôi) cùng ô (cùng screen-... VÀ cùng tầng) mà không có câu quan hệ ("beside", "side by side", "in front of", "behind"... kèm tên người kia). Hai người không thể chiếm một chỗ; nếu kịch bản cho họ đứng sát nhau thì viết quan hệ đó.
K19 ERROR  ver 17: còn cặp số tọa độ "(x, y)" trong prompt (tọa độ chỉ để tính, không ghi vào prompt)
Chỉ những thứ XUẤT HIỆN trong khung mới cần mô tả; không mô tả thứ không có trong khung.
Kiểm theo nguồn kịch bản (K14 trạng thái đổi không có sự kiện, K18 đuôi chỉ kế thừa, K20 mọi vị trí có nguồn) nằm ở sinh_prompt.py, vì cần đặc tả.
"""
import re, sys

SIZES = [  # (regex, nhãn, lớp)  lớp: cn = cận (không cần tả tay), rong = từ trung cảnh trở ra, insert
    (r"extreme close-up", "extreme-cu", "cn"),
    (r"medium close-up", "medium-cu", "cn"),
    (r"low close-up", "close-up", "cn"),
    (r"close-up", "close-up", "cn"),
    (r"insert", "insert", "insert"),
    (r"medium wide", "medium-wide", "rong"),
    (r"medium shot", "medium", "rong"),
    (r"over[- ]the[- ]shoulder", "ots", "rong"),
    (r"full shot", "full", "rong"),
    (r"two-shot", "two-shot", "rong"),
    (r"wide", "wide", "rong"),
]
HAND_WORDS = re.compile(r"\b(hand|hands|glove|gloves|gloved|finger|fingers|thumb|palm|wrist|knuckle)\b", re.I)
SIDE = re.compile(r"\b(left|right)\b", re.I)


def size_class(size):
    """Lớp cỡ cảnh dùng cho luật mở clip: wide, medium, close, insert."""
    return {"wide": "wide", "two-shot": "wide", "full": "wide", "medium": "medium", "medium-wide": "medium", "ots": "medium",
            "close-up": "close", "medium-cu": "close", "extreme-cu": "close", "insert": "insert"}.get(size)


def sections(text):
    out, cur = {}, None
    heads = ("REFERENCES", "CAST RULES", "SCENE", "SPATIAL LOCK", "START STATE", "CAMERA", "HARD RULES", "TIMELINE", "SOUND", "NEGATIVES")
    for ln in text.split("\n"):
        s = ln.strip()
        h = next((h for h in heads if s == h or s.startswith(h + " (")), None)
        if h:
            cur = h
            out[cur] = []
            continue
        if s.startswith("FINAL CHECK:"):
            cur = "FINAL"
            out[cur] = [ln]
            continue
        if cur:
            out[cur].append(ln)
    return out


def people_names(text):
    return re.findall(r"^@(\w+): (?:her|his) face, hairstyle", text, re.M)


def parse_shots(text):
    sec = sections(text)
    shots = []
    for ln in sec.get("SPATIAL LOCK", []):
        m = re.match(r"^Shot (\d+) \(([\d.]+)-([\d.]+) s\):\s*(.*)$", ln.strip())
        if m:
            n, t0, t1, rest = int(m.group(1)), float(m.group(2)), float(m.group(3)), m.group(4)
        else:   # ver 25: chỉ ghi thời lượng "Shot 1 (3 s):", mốc đầu cộng dồn từ thời lượng các shot trước
            m = re.match(r"^Shot (\d+) \(([\d.]+) s\):\s*(.*)$", ln.strip())
            if not m:
                continue
            n = int(m.group(1))
            t0 = shots[-1]["t1"] if shots else 0.0
            t1, rest = round(t0 + float(m.group(2)), 3), m.group(3)
        head, infr, notin = rest, "", ""
        if "In frame:" in rest:
            head, tail = rest.split("In frame:", 1)
            if "NOT in this shot:" in tail:
                infr, notin = tail.split("NOT in this shot:", 1)
            else:
                infr = tail
        elif "NOT in this shot:" in rest:
            head, notin = rest.split("NOT in this shot:", 1)
        size = lop = None
        low = head[:90].lower()
        for pat, name, cls in SIZES:
            if re.search(pat, low):
                size, lop = name, cls
                break
        mp = re.search(r"(?:close-up|medium close-up|medium shot|medium wide shot|full shot|insert|footplate)[^,:.]*? of ([A-Z][A-Za-z]+)|over-the-shoulder shot onto ([A-Z][A-Za-z]+)", head[:140])
        person = (mp.group(1) or mp.group(2)) if mp else ("two" if "two-shot" in low else "wide")
        ms = re.search(r"location image (\w+)", head)
        shots.append({"n": n, "t0": t0, "t1": t1, "head": head.strip(), "in": infr.strip(), "not": notin.strip(), "size": size, "cls": lop,
                      "person": person, "station": ms.group(1) if ms else None,
                      "tail": bool(re.search(r"reference tail", head[:80], re.I))})
    # timeline theo shot
    tl = "\n".join(sec.get("TIMELINE", []))
    blocks = re.split(r"\n\s*\n", tl.strip())
    for b in blocks:
        m = re.match(r"^([\d.]+)-([\d.]+)s \|", b.strip())
        if not m:
            continue
        for s in shots:
            if abs(s["t0"] - float(m.group(1))) < 1e-6:
                s["action"] = "\n".join(x for x in b.split("\n") if not x.startswith("End state"))
    return shots, sec


def events_of(shot):
    """Mốc thời gian sự kiện của shot: (thời điểm, độ dài chiếm, loại)."""
    ev = []
    act = shot.get("action", "")
    for m in re.finditer(r"\b[Aa]t (\d+(?:\.\d+)?) s\b|\b[Ff]rom (\d+(?:\.\d+)?) s\b|\b[Bb]y (\d+(?:\.\d+)?) s\b", act):
        t = float(next(g for g in m.groups() if g))
        ev.append((t, 0.0, "mốc"))
    for m in re.finditer(r"\{([^}]+)\}", act):
        words = len(m.group(1).split())
        pre = act[max(0, m.start() - 80):m.start()]
        mt = re.findall(r"[Aa]t (\d+(?:\.\d+)?) s", pre)
        t = float(mt[-1]) if mt else (shot["t0"] + shot["t1"]) / 2
        ev.append((t, words / 3.0, "thoại"))
    return sorted(ev)


DIR_RE = re.compile(r"(?i)looking (?:north|south|east|west)|\bfrom (?:the |its |just inside the )?(?:north|south|east|west)(?:-(?:east|west))?(?: wall| end| side| door| entrance)?\b|\b(?:north|south)-(?:east|west)\b|\bdiagonal(?:ly)?\b|\bfrom just inside\b")


REL = re.compile(r"(?i)\b(beside|next to|side by side|in front of|behind|shoulder to shoulder|a step (?:behind|ahead of)|one step (?:behind|ahead of))\b")


def slot_of(blk):
    """Ô của một người trong khung: (bên khung, tầng). Tầng có thể None."""
    ms = re.search(r"screen-(left|center|centre|right)", blk, re.I)
    md = re.search(r"\b(foreground|mid-ground|midground|background)\b", blk, re.I)
    sc = ms.group(1).lower().replace("centre", "center") if ms else None
    dp = md.group(1).lower().replace("midground", "mid-ground") if md else None
    return sc, dp


def check_shots(text, add):
    shots, sec = parse_shots(text)
    names = people_names(text)
    if shots and not names:
        add("ERROR", "K00", "Không nhận ra người nào từ REFERENCES (cần dòng '@Tên: her|his face, hairstyle and clothing ...'); K02, K03 không kiểm được.")
    loc_refs = re.findall(r"^@(\w+): [^\n]*taken from the image", "\n".join(sec.get("REFERENCES", [])), re.M)
    used = []
    for s in shots:
        if s["station"] and s["station"] not in used:
            used.append(s["station"])
    if shots and set(loc_refs) != set(used):
        add("ERROR", "K08", f"Ảnh địa điểm đính kèm {sorted(set(loc_refs))} khác các trạm dùng trong shot {sorted(set(used))}: dùng ảnh nào đính kèm ảnh đó, không thừa không thiếu.")
    for ln in sec.get("REFERENCES", []):
        if "taken from the image" in ln and DIR_RE.search(ln):
            add("ERROR", "K09", f"Dòng ảnh địa điểm còn hướng nhìn hoặc vị trí máy: '{DIR_RE.search(ln).group(0)}' (chỉ mô tả cái nhìn thấy trong ảnh).")
    for s in shots:
        m = DIR_RE.search(s["head"] + " " + re.sub(r"View: camera on[^.]*\.", "", s["in"]))   # ver 25: câu View (V03) được phép nêu hướng máy
        if m:
            add("ERROR", "K09", f"Shot {s['n']}: còn hướng nhìn hoặc vị trí máy theo la bàn: '{m.group(0)}'. Chỉ ghi cỡ cảnh, ảnh địa điểm và bên của khung hình (screen-left|center|right).")
    for s in shots:
        w = f"Shot {s['n']}"
        if s["not"] or "NOT in this shot" in s["head"]:
            add("ERROR", "K01", f"{w}: còn 'NOT in this shot'. Bỏ khỏi shot; mọi điều cấm gom xuống NEGATIVES, chỉ dùng từ chung.")
        infr = s["in"]
        present = [p for p in names if re.search(r"(?<![\w@])" + p + r"(?!\w)", infr)]
        if s["cls"] in ("rong", "insert"):
            for p in present:
                m = re.search(p + r"\s*\(([^()]*)\)", infr)
                if not m:
                    add("ERROR", "K02", f"{w}: {p} có trong khung nhưng chưa ghi dạng '{p} (screen-left|center|right, tư thế, LEFT hand ..., RIGHT hand ...)'.")
                    continue
                blk = m.group(1)
                if not re.search(r"screen-(left|center|centre|right)", blk, re.I):
                    add("ERROR", "K02", f"{w}: {p} thiếu vị trí trong khung (screen-left, screen-center hoặc screen-right).")
                if not re.search(r"\bLEFT hand\b|\bL-hand\b", blk, re.I) or not re.search(r"\bRIGHT hand\b|\bR-hand\b", blk, re.I):
                    add("ERROR", "K03", f"{w}: {p} thiếu LEFT hand hoặc RIGHT hand (mỗi tay trong khung phải nêu trạng thái; tay ngoài khung ghi 'out of frame').")
        else:
            if HAND_WORDS.search(infr) and not re.search(r"(?i)\b(left|right)\b(?:\s+[\w-]+)?\s+(hand|hands|glove|gloves|gloved|finger|fingers|thumb|palm|wrist|knuckle)\b", infr):
                add("ERROR", "K03", f"{w}: tay đã vào khung (hand, glove, finger...) nhưng chưa nêu trái hay phải.")
        dur = s["t1"] - s["t0"]
        if dur > 3.0 and s.get("action") is not None and not s["tail"]:
            ev = events_of(s)
            if not ev:
                add("ERROR", "K06", f"{w} ({dur:.1f} s): không có mốc sự kiện ('At N s ...'); shot dài hơn 3,0 giây phải có sự kiện nhìn thấy được và có mốc giây.")
            else:
                prev, gaps = s["t0"], []
                for t, ln, _ in ev:
                    gaps.append(t - prev)
                    prev = max(prev, t + ln)
                gaps.append(s["t1"] - prev)
                mx = max(gaps)
                if mx > 3.0:
                    add("ERROR", "K05", f"{w}: thời gian chết {mx:.1f} s giữa hai sự kiện (tối đa 3,0 s). Thêm sự kiện nhìn thấy được, hoặc chia thành các shot đổi góc.")
    for s in shots:
        if s["cls"] not in ("rong", "insert"):
            continue
        slots = {}
        for p in [p for p in names if re.search(r"(?<![\w@])" + p + r"(?!\w)", s["in"])]:
            blk = re.search(p + r"\s*\(([^()]*)\)", s["in"])
            if not blk:
                continue
            sc, dp = slot_of(blk.group(1))
            if sc:
                slots.setdefault((sc, dp), []).append((p, blk.group(1)))
        for (sc, dp), who in slots.items():
            if len(who) < 2:
                continue
            for i in range(len(who)):
                for j in range(i + 1, len(who)):
                    (a_, ba), (b_, bb) = who[i], who[j]
                    linked = (REL.search(ba) and re.search(r"(?<!\w)" + b_ + r"(?!\w)", ba)) or (REL.search(bb) and re.search(r"(?<!\w)" + a_ + r"(?!\w)", bb))
                    if not linked:
                        add("ERROR", "K17", f"Shot {s['n']}: {a_} và {b_} cùng ô (screen-{sc}, {dp or 'không ghi tầng'}). Hai người không thể chiếm một chỗ: đổi tầng hoặc bên theo kịch bản, hoặc ghi quan hệ ('beside {b_}', 'one step behind {b_}', 'in front of {b_}').")
    tails = [s for s in shots if s["tail"]]
    if len(tails) > 1:
        add("ERROR", "K15", "Có hơn một đuôi tham chiếu; mỗi clip tối đa một đuôi")
    for s in tails:
        d = s["t1"] - s["t0"]
        if s is not shots[-1]:
            add("ERROR", "K15", f"Shot {s['n']}: đuôi tham chiếu phải là shot cuối của clip")
        if not 0.8 <= d <= 1.5:
            add("ERROR", "K15", f"Shot {s['n']}: đuôi dài {d:.1f} s (đuôi bị cắt ở hậu kỳ, 0,8 đến 1,5 giây)")
        body_ = "\n".join((s.get("action") or "").split("\n")[1:])  # bỏ dòng tiêu đề 'Hard cut at N s'
        if re.search(r"\{[^}]+\}", body_):
            add("ERROR", "K15", f"Shot {s['n']}: đuôi có thoại; đuôi không có sự kiện truyện")
        if re.search(r"\b[Aa]t \d+(?:\.\d+)? s\b", body_):
            add("ERROR", "K15", f"Shot {s['n']}: đuôi có mốc sự kiện 'At N s'; đuôi chỉ giữ vị trí, không diễn biến truyện")
        for p in names:
            if not re.search(r"(?<![\w@])" + p + r"(?!\w)", s["in"]):
                add("ERROR", "K15", f"Shot {s['n']}: đuôi thiếu {p}; đuôi phải cho thấy đủ người và vật clip sau cần")
    neg = "\n".join(sec.get("NEGATIVES", []))
    if neg and not re.search(r"(?i)no (additional|extra|other) (people|person|characters?)", neg + "\n" + "\n".join(sec.get("FINAL", []))):
        add("ERROR", "K07", "NEGATIVES thiếu câu chung 'No additional people, no extra characters, no one else in any shot.'")
    plain = re.sub(r"\{[^}]*\}", "", text)
    # đoạn bản đồ của SPATIAL LOCK (trước dòng "Shot 1") là mô tả phòng cố định, được phép có tọa độ
    plain = re.sub(r"(?s)(SPATIAL LOCK\n).*?(\nShot 1 \()", r"\1\2", plain)
    mc = re.search(r"\(\s*[+-]?\d+(?:\.\d+)?\s*,\s*[+-]?\d+(?:\.\d+)?\s*\)", plain)
    if mc:
        add("ERROR", "K19", f"Còn tọa độ '{mc.group(0)}' trong prompt. Tọa độ chỉ để tính (bo_cuc.py); prompt chỉ ghi bên khung (screen-left|center|right), tầng và quan hệ ('beside', 'behind').")
    return shots


if __name__ == "__main__":
    t = open(sys.argv[1], encoding="utf-8").read()
    items = []
    check_shots(t, lambda lv, code, msg: items.append((lv, code, msg)))
    for lv, c, m in items:
        print(f"[{lv}] {c} {m}")
    print(f"=> {sum(1 for i in items if i[0] == 'ERROR')} lỗi")
    sys.exit(1 if any(i[0] == "ERROR" for i in items) else 0)
