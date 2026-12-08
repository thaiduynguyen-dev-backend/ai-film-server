# -*- coding: utf-8 -*-
"""Neo vị trí bằng mét (ver 24). Một nguồn tính cho cả sinh_prompt (dựng câu "Spacing:") và kiem_vi_tri.py (P01 đến P05).

Câu neo chỉ nói quan hệ và khoảng cách làm tròn 0,5 m, không ghi tọa độ và không nói hướng la bàn:
  Spacing: Elena is two metres from the signing table with empty floor between; Julian is half a metre from the table; ...
Chỉ đo khoảng cách người đến vật cố định gần nhất (hộp trong Sổ đồ vật) và giữa từng cặp người.
"""
import math, re

WORDS = {0.5: "half a metre", 1.0: "one metre", 1.5: "one and a half metres", 2.0: "two metres", 2.5: "two and a half metres",
         3.0: "three metres", 3.5: "three and a half metres", 4.0: "four metres", 4.5: "four and a half metres", 5.0: "five metres",
         6.0: "six metres", 7.0: "seven metres", 8.0: "eight metres"}


PAIR_MIN = 2.0   # ver 25: chỉ nêu cặp cách nhau từ 2 m (khoảng cách tới vật neo, phía của vật neo và câu View đã định vị người)


def rnd(d):
    """Làm tròn 0,5 m (trên 5 m làm tròn 1 m)."""
    if d < 0.25:
        return 0.0
    if d <= 5.0:
        return max(0.5, round(d * 2) / 2)
    return float(round(d))


def words(d):
    r = rnd(d)
    return WORDS.get(r, f"{r:g} metres")


def box_dist(p, box):
    x0, y0, x1, y1 = box
    dx = max(x0 - p[0], 0, p[0] - x1)
    dy = max(y0 - p[1], 0, p[1] - y1)
    return math.hypot(dx, dy)


def parse_box(s):
    try:
        v = [float(x) for x in str(s).split(",")]
        return tuple(v) if len(v) == 4 else None
    except Exception:
        return None


def anchors(objects, anchor_id=None, around=None):
    """Chọn vật neo: anchor_id nếu có, không thì vật cố định có hộp, có mặt tiếp cận, diện tích >= 1 m2, gần `around` nhất."""
    cand = []
    for o in objects or []:
        b = parse_box(o.get("hop"))
        if o.get("loai") != "CO_DINH" or not b or not str(o.get("mat") or "").strip():
            continue
        if anchor_id and o["id"] == anchor_id:
            return o, b
        if (b[2] - b[0]) * (b[3] - b[1]) >= 1.0 and (b[2] - b[0]) >= 0.8 and (b[3] - b[1]) >= 0.8:
            cand.append((o, b))
    if anchor_id or not cand:
        return None, None
    c = around or (0, 0)
    cand.sort(key=lambda t: box_dist(c, t[1]))
    return cand[0]


def short_name(o):
    return (re.split(r"\|", o.get("kw") or o["id"])[0] or o["id"]).strip()


def comp(deg):
    """Hướng la bàn gần nhất trong bốn hướng (0=E, 90=N, 180=W, 270=S)."""
    d = round((deg % 360) / 90) % 4
    return ["east", "north", "west", "south"][d]


def side_of(p, b):
    """Phía của hộp b mà điểm p nằm (south/north/west/east; 'on' nếu nằm trong hộp)."""
    x0, y0, x1, y1 = b
    ox = p[0] - x1 if p[0] > x1 else (p[0] - x0 if p[0] < x0 else 0.0)
    oy = p[1] - y1 if p[1] > y1 else (p[1] - y0 if p[1] < y0 else 0.0)
    if ox == 0 and oy == 0:
        return "on"
    if abs(oy) >= abs(ox):
        return "north" if oy > 0 else "south"
    return "east" if ox > 0 else "west"


def seg_hits(p0, p1, box, shrink=0.05):
    """Đoạn p0-p1 cắt hộp (thu nhỏ shrink mỗi cạnh)?"""
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = x0 + shrink, y0 + shrink, x1 - shrink, y1 - shrink
    if x0 >= x1 or y0 >= y1:
        return False
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
        if abs(pp) < 1e-9:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def view_info(rec, people, objects, anchor_id=None):
    """V03: góc nhìn máy từ trạm rec ({'cam','look'}) và thứ tự gần-xa. Trả về dict hoặc None."""
    if not rec or not people:
        return None
    cam, look = rec["cam"], rec["look"]
    vx, vy = look[0] - cam[0], look[1] - cam[1]
    n = math.hypot(vx, vy) or 1.0
    ux, uy = vx / n, vy / n
    depth = {k: (p[0] - cam[0]) * ux + (p[1] - cam[1]) * uy for k, p in people.items()}
    cx = sum(p[0] for p in people.values()) / len(people)
    cy = sum(p[1] for p in people.values()) / len(people)
    o, b = anchors(objects, anchor_id, (cx, cy))
    tname = None
    if o:
        tname = "the " + short_name(o)
        c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        depth[tname] = (c[0] - cam[0]) * ux + (c[1] - cam[1]) * uy
    order = sorted(depth, key=lambda k: depth[k])
    camw = comp(math.degrees(math.atan2(cam[1], cam[0])))
    lookw = comp(math.degrees(math.atan2(vy, vx)))
    return {"cam_side": camw, "look": lookw, "order": order, "view_deg": math.degrees(math.atan2(vy, vx)) % 360}


def view_sentence(rec, people, objects, anchor_id=None):
    v = view_info(rec, people, objects, anchor_id)
    if not v:
        return "", None
    return (f"View: camera on the {v['cam_side']} side looking {v['look']}; nearest to farthest: {', '.join(v['order'])}.", v)


def read_view(text):
    m = re.search(r"View: camera on the (\w+) side looking (\w+); nearest to farthest: ([^.]*)\.", text)
    if not m:
        return None
    return {"cam_side": m.group(1), "look": m.group(2), "order": [x.strip() for x in m.group(3).split(", ")]}


def spacing_facts(people, objects, anchor_id=None):
    """people: {tên: (x, y)}. Trả về (câu, dữ kiện) với dữ kiện dùng cho kiểm P01.
    facts = {"anchor": tên vật, "obj": {tên: mét làm tròn}, "pair": {(a,b): mét làm tròn}}"""
    if not people:
        return "", {}
    cx = sum(p[0] for p in people.values()) / len(people)
    cy = sum(p[1] for p in people.values()) / len(people)
    o, b = anchors(objects, anchor_id, (cx, cy))
    facts = {"anchor": None, "obj": {}, "pair": {}, "side": {}}
    parts = []
    names = list(people)
    if o:
        nm = short_name(o)
        facts["anchor"] = nm
        first = True
        for n in names:
            d = box_dist(people[n], b)
            sd = side_of(people[n], b)
            facts["obj"][n] = rnd(d)
            facts["side"][n] = sd
            ref = nm if first else nm.split()[-1]   # lần đầu tên đủ, sau đó chỉ từ cuối ("table")
            first = False
            if d < 0.25:
                parts.append(f"{n} stands at the {sd} side of the {ref}")
            elif d >= 1.5:
                parts.append(f"{n} is {words(d)} from the {ref} on its {sd} side with empty floor between")
            else:
                parts.append(f"{n} is {words(d)} from the {ref} on its {sd} side")
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, c2 = names[i], names[j]
            d = math.dist(people[a], people[c2])
            facts["pair"][(a, c2)] = rnd(d)
            if rnd(d) >= PAIR_MIN:
                parts.append(f"{a} is {words(d)} from {c2}")
    if not parts:
        return "", facts
    return "Spacing: " + "; ".join(parts) + ".", facts


NUM_RE = {v: k for k, v in WORDS.items()}


def read_spacing(text):
    """Đọc câu Spacing trong một đoạn prompt: trả về {"obj": {tên: mét}, "pair": {(a,b): mét}} hoặc None."""
    m = re.search(r"Spacing: ([^\n]*?\.)(?=[;\s]|$)", text)
    if not m:
        return None
    out = {"obj": {}, "pair": {}, "anchor": None, "side": {}}
    num = "|".join(sorted((re.escape(w) for w in NUM_RE), key=len, reverse=True))
    for part in m.group(1).rstrip(".").split("; "):
        mm = re.match(rf"(\w+) is ({num}) from the ([\w \-]+?)(?: on its (\w+) side)?(?: with empty floor between)?$", part)
        if mm:
            out["obj"][mm.group(1)] = NUM_RE[mm.group(2)]
            out["anchor"] = mm.group(3)
            if mm.group(4):
                out["side"][mm.group(1)] = mm.group(4)
            continue
        mm = re.match(r"(\w+) stands at the (?:(\w+) side of the )?([\w \-]+)$", part)
        if mm:
            out["obj"][mm.group(1)] = 0.0
            out["anchor"] = mm.group(3)
            if mm.group(2):
                out["side"][mm.group(1)] = mm.group(2)
            continue
        mm = re.match(rf"(\w+) is ({num}) from (\w+)$", part)
        if mm:
            out["pair"][(mm.group(1), mm.group(3))] = NUM_RE[mm.group(2)]
    return out
