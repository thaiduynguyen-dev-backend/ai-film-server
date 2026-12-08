# -*- coding: utf-8 -*-
"""Sinh prompt video từ bản đặc tả (ver 17). Dùng:
  python sinh_prompt.py --world the_gioi.json --spec dac_ta.json --xlsx FILE.xlsx [--out clips.json] [--show T2C03] [--no-tail T2C09,...]
Ra clips.json (đúng định dạng lệnh `xlsx_tools.py add-video`, kèm khóa `dac_ta`: đặc tả của clip, được ghi vào tab ẩn "Đặc tả").
Chỉ ERROR hoặc ĐẠT. Tự chạy trên từng prompt: kiem_khung (K00 đến K19), kiem_prompt (E01 đến E25), kiem_nhip (N03) và các kiểm theo nguồn dưới đây.
Mục đích: không viết tay các khối lặp (CAST, HARD RULES, SOUND, NEGATIVES, REFERENCES, đuôi tham chiếu), không lặp lỗi hướng máy, tính bên khung hình
của người và tay từ bảng trạm máy, và bảo đảm mọi vị trí bám kịch bản.

the_gioi.json  (một lần cho cả phim): materials, lighting, spatial, room, camera, neg, ids {Tên: dòng @ tham chiếu},
               casts {Tên người: cụm mô tả trong CAST RULES}
dac_ta.json    danh sách clip: clip, canh, dur (tổng, số nguyên, đã gồm đuôi), frame (ảnh đầu), frame_station (trạm của ảnh đầu),
               refs [Tên...], voices [Tên...], open, scene, speak, contact, start, start_xy {Tên: [x, y]} (tùy chọn, để kiem_noi_clip so vị trí),
               sound, final, phan_bien, muc_rui_ro, text_on_screen [ {code, where, text} ] (chữ trên hình nguyên văn, mã TXT-nn),
               shots [ {n, t0, t1, st, kind, cam, desc, in, action, end, events} ], tail {...}
  - 'in' là chuỗi viết sẵn HOẶC danh sách mục: chuỗi, hoặc {"person": {name, depth, pose, lh, rh, feet, eyes, xy, facing, screen, state, rel, nguon}}.
    Có xy và facing thì bên khung (screen) được TÍNH từ trạm; ghi screen thủ công mà lệch tính toán là ERROR.
    `rel` (tùy chọn): quan hệ với người khác theo kịch bản ("beside Vivian", "one step behind Vivian"); cần khi hai người cùng ô (K17).
    `nguon` (bắt buộc cho mỗi người trong In frame dạng danh sách, K20): mã dòng kịch bản có trong tab 'Kịch bản tách' (ví dụ "T1-1.A1", nhiều mã cách nhau dấu phẩy),
    hoặc "KhungCuoi..." / "khung-cuoi-that" (nguồn là khung cuối clip trước), hoặc "de-xuat-toi-thieu" (chi tiết tối thiểu để dựng được shot mà kịch bản không nói; ghi vào Phản biện).
  - desc chỉ nói cỡ cảnh, chủ thể, ảnh địa điểm; KHÔNG ghi hướng nhìn hay vị trí máy theo la bàn (K09). KHÔNG ghi cặp tọa độ (x, y) vào bất kỳ chuỗi nào (K19): xy chỉ nằm trong trường `xy`.
  - **ver 18:** `bien_the` (mã biến thể trong Sổ bối cảnh; BẮT BUỘC khi file có Sổ bối cảnh, lỗi B01 nếu thiếu) làm sinh_prompt (1) chép dòng Lighting của biến thể
    (thay world.lighting), (2) thêm khối LAYOUT LOCK (quan hệ vị trí từ Sổ đồ vật, không tọa độ) trong SPATIAL LOCK và câu bổ sung cho NEGATIVES;
    `layout_lock` (tùy chọn, danh sách câu) thêm câu tay vào khối đó; world.spatial_relation_only = true bỏ bản đồ tọa độ, chỉ giữ LAYOUT LOCK (tiết kiệm ký tự).
  - Shot có từ 2 người trở lên (ô khác nhau) tự được thêm câu "Left to right across the frame: A, B, C." (không cần viết tay).
  - **tail** (đuôi tham chiếu): {"dur": 1.0, "station": mặc định frame_station, "items": "vật và cảnh trí trong khung", "end": tùy chọn, "people": tùy chọn, "add": [ {"person": {..., "nguon": ...}} ]}.
    ĐUÔI CHỈ KẾ THỪA (K18): người trong đuôi được lấy từ trạng thái cuối cùng của họ ở các shot kể chuyện (tư thế, tay, vị trí). Muốn thêm hoặc đổi trạng thái
    thì phải có sự kiện `events` với `moves` cho người đó ở shot kể chuyện; người chưa từng có trạng thái đầy đủ (chỉ xuất hiện ở cận mặt) khai trong `add` kèm nguon.
    Công cụ tự thêm shot cuối "reference tail wide shot" dài `dur` giây, tĩnh, không sự kiện truyện, không thoại, tại trạm của ảnh đầu.
    Đuôi bị cắt ở hậu kỳ; khung cuối của nó là ảnh đầu của clip kế. dur tổng = thời điểm cuối shot kể chuyện + dur đuôi.
  - **events** (sổ sự kiện, trên shot nơi sự kiện xảy ra): [ {"id": "tay_roi_cam", "kw": ["glove opens", "lifts away"], "after": "Damian's RIGHT glove is already away from Nora's jaw", "moves": ["Nora"]} ].
    K13: shot sau chứa từ khóa kw của sự kiện đã xảy ra (diễn lại). Công cụ tự thêm câu `after` vào In frame các shot sau. `moves` liệt kê người được phép đổi vị trí hoặc trạng thái.
  - K14: người có xy trong hai shot liền nhau đổi vị trí hơn 0,35 m hoặc đổi `state` mà không có sự kiện nào khai `moves` cho người đó.
Mô tả ảnh trạm trong REFERENCES lấy từ trường mo_ta của bảng trạm (chỉ nội dung nhìn thấy trong ảnh).
"""
import vi_tri as VT
import giong_lib as GL
import argparse, copy, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_khung as KF
import kiem_prompt as KP
import kiem_nhip as NH
import tram_may as TM
import kiem_lean as KL
import zlib, base64

NUMW = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}


class _NW(dict):
    def __missing__(self, k):
        return str(k)


NUMW = _NW(NUMW)


ORDER = {"left": 0, "center": 1, "centre": 1, "right": 2}


def screen_of(p, rec, errs, where):
    screen = p.get("screen")
    if rec is not None and p.get("xy") and p.get("facing") is not None:
        calc = TM.screen_info(rec, tuple(p["xy"]), p["facing"])["screen"]
        if screen and screen != calc:
            errs.append(f"{where}: {p['name']} ghi screen-{screen} nhưng tính từ tọa độ ra screen-{calc}")
        screen = screen or calc
    return screen


def person_text(p, rec=None, errs=None, where=""):
    screen = screen_of(p, rec, errs if errs is not None else [], where)
    feet = p.get("feet", "")
    eyes = p.get("eyes", "")
    feet = "feet out of frame" if feet == "out of frame" else feet
    eyes = "face not visible" if eyes == "out of frame" else eyes
    rel = f"; {p['rel']}" if p.get("rel") else ""
    lh, rh = p.get('lh', 'out of frame'), p.get('rh', 'out of frame')
    hands = f"LEFT hand and RIGHT hand: {lh}" if lh == rh else f"LEFT hand: {lh}; RIGHT hand: {rh}"   # ver 24: gộp khi hai tay giống nhau (tiết kiệm ký tự)
    return f"{p['name']} (screen-{screen}, {p.get('depth','mid-ground')}, {p.get('pose','')}; {hands}; {feet}; {eyes}{rel})"


def visible_names(items, casts):
    """Ai nhìn thấy trong shot (ver 22): người có `person` trong In frame, hoặc cận mặt ghi tên đứng đầu một mục chữ (Nora's face ...)."""
    out = []
    if isinstance(items, str):  # ver 23: cận mặt viết `in` là một chuỗi bắt đầu bằng "Tên's face"
        items = [items]
    for it in items if isinstance(items, list) else []:
        if isinstance(it, dict) and "person" in it:
            out.append(it["person"]["name"])
        elif isinstance(it, str):
            for nm in casts:
                if re.match(r"(?<!\w)" + re.escape(nm) + r"(?!\w)", it.strip()) and nm not in out:
                    out.append(nm)
    return out


def render_in(items, rec, errs, where):
    if isinstance(items, str):
        return items
    out, persons = [], []
    for it in items:
        if isinstance(it, dict) and "person" in it:
            out.append(person_text(it["person"], rec, errs, where))
            persons.append(it["person"])
        else:
            out.append(str(it))
    scr = [screen_of(p, rec, [], where) for p in persons]
    if len(persons) >= 2 and all(scr) and len(set(scr)) == len(scr):
        order = [p["name"] for _, p in sorted(zip((ORDER.get(x, 1) for x in scr), persons), key=lambda t: t[0])]
        out.append("Left to right across the frame: " + ", ".join(order) + ".")
    return "; ".join(out)


CODE_RE = re.compile(r"T\d+-\d+\.[ADC]\d+")


def check_nguon(clip_id, items, where, errs, valid_codes):
    for it in items if isinstance(items, list) else []:
        if not (isinstance(it, dict) and "person" in it):
            continue
        p = it["person"]
        ng = str(p.get("nguon", "")).strip()
        if not ng:
            errs.append(f"{clip_id} K20 {where}: {p['name']} thiếu `nguon` (mã dòng kịch bản, khung cuối clip trước, hoặc de-xuat-toi-thieu)")
            continue
        low = ng.lower()
        if low.startswith("khungcuoi") or low in ("khung-cuoi-that", "de-xuat-toi-thieu"):
            continue
        codes = CODE_RE.findall(ng)
        if not codes:
            errs.append(f"{clip_id} K20 {where}: {p['name']} nguon '{ng}' không phải mã dòng kịch bản (T1-1.A1), KhungCuoi<Clip>, khung-cuoi-that hay de-xuat-toi-thieu")
        elif valid_codes is not None:
            bad = [c for c in codes if c not in valid_codes]
            if bad:
                errs.append(f"{clip_id} K20 {where}: {p['name']} nguon {bad} không có trong tab 'Kịch bản tách'")


def load_codes(xlsx):
    try:
        import openpyxl
        wb = openpyxl.load_workbook(xlsx, read_only=True)
        if "Kịch bản tách" not in wb.sheetnames:
            return None
        return {str(r[2]) for r in wb["Kịch bản tách"].iter_rows(min_row=4, values_only=True) if r and r[2]}
    except Exception:
        return None


def ledger(story, clip_id, errs):
    """K13 và K14 trên các shot kể chuyện; trả về danh sách ghi chú 'after' cho từng shot."""
    notes = [[] for _ in story]
    for i, s in enumerate(story):
        for ev in s.get("events", []):
            for j in range(i + 1, len(story)):
                text = (story[j].get("action") or "").lower()
                hit = next((k for k in ev.get("kw", []) if k.lower() in text), None)
                if hit:
                    errs.append(f"{clip_id} K13 shot {j+1}: diễn lại sự kiện '{ev['id']}' ('{hit}') đã xảy ra ở shot {i+1}")
                if ev.get("after"):
                    notes[j].append(ev["after"])
    last = {}
    for j, s in enumerate(story):
        items = s["in"] if isinstance(s["in"], list) else []
        for it in items:
            if not (isinstance(it, dict) and "person" in it):
                continue
            p = it["person"]
            if not p.get("xy"):
                continue
            nm, cur = p["name"], (tuple(p["xy"]), p.get("state"))
            if nm in last:
                (pxy, pst), pj = last[nm]
                moved = math.dist(pxy, cur[0]) > 0.35 or (pst and cur[1] and pst != cur[1])
                if moved:
                    ok = any(nm in (ev.get("moves") or []) for k in range(pj, j) for ev in story[k].get("events", []))
                    if not ok:
                        errs.append(f"{clip_id} K14 shot {j+1}: {nm} đổi vị trí hoặc tư thế so với shot {pj+1} mà không có sự kiện nào khai `moves` cho {nm}")
            last[nm] = ((tuple(p["xy"]), p.get("state")), j)
    return notes


STATE_KEYS = ("pose", "lh", "rh", "feet", "state")


def derive_tail(c, story, world, errs, valid_codes):
    """Đuôi chỉ kế thừa (K18): lấy trạng thái cuối cùng (đầy đủ tay trái, tay phải) của từng người ở các shot kể chuyện.
    Đổi hoặc thêm trạng thái chỉ khi có sự kiện `moves` cho người đó ở shot đó hoặc sau đó; người chưa từng có trạng thái đầy đủ khai trong tail.add kèm nguon."""
    tail = c["tail"]
    cid = c["clip"]
    states = {}
    for j, s in enumerate(story):
        for it in (s["in"] if isinstance(s["in"], list) else []):
            if isinstance(it, dict) and "person" in it and "lh" in it["person"] and "rh" in it["person"]:
                states[it["person"]["name"]] = (j, it["person"])
    people = [w for w in c["refs"] if w in world["casts"]]
    given = {}
    for it in tail.get("people", []) + tail.get("add", []):
        if isinstance(it, dict) and "person" in it:
            given[it["person"]["name"]] = it["person"]
    out = []
    for nm in people:
        if nm in states:
            j, p0 = states[nm]
            p = copy.deepcopy(p0)
            if p.get("xy") and p.get("facing") is not None:
                p.pop("screen", None)  # đuôi ở trạm khác: bên khung tính lại từ xy
            q = given.get(nm)
            if q:
                moved = any(nm in (ev.get("moves") or []) for k in range(j, len(story)) for ev in story[k].get("events", []))
                for key in STATE_KEYS:
                    if key in q and q[key] != p0.get(key) and not moved:
                        errs.append(f"{cid} K18 đuôi: {nm} đổi `{key}` ('{p0.get(key)}' ở shot {j+1} thành '{q[key]}') mà không có sự kiện `moves` cho {nm}; đuôi chỉ kế thừa, không thêm trạng thái mới")
                if q.get("xy") and p0.get("xy") and math.dist(q["xy"], p0["xy"]) > 0.35 and not moved:
                    errs.append(f"{cid} K18 đuôi: {nm} đổi vị trí so với shot {j+1} mà không có sự kiện `moves` cho {nm}")
                for key in ("rel", "nguon"):
                    if key in q:
                        p[key] = q[key]
                for key in STATE_KEYS + ("xy", "facing", "eyes", "depth", "screen"):
                    if key in q and moved:
                        p[key] = q[key]
                    elif key in ("eyes", "depth", "screen") and key in q:
                        p[key] = q[key]  # theo trạm đuôi, không phải trạng thái truyện
        elif nm in given:
            p = copy.deepcopy(given[nm])
        else:
            errs.append(f"{cid} K18 đuôi: {nm} chưa từng có trạng thái đầy đủ (tay trái, tay phải) ở shot kể chuyện nào; khai trong tail.add kèm nguon")
            continue
        out.append({"person": p})
    check_nguon(cid, out, "đuôi", errs, valid_codes)
    for it in tail.get("add", []):
        if isinstance(it, dict) and "person" in it and it["person"]["name"] in states:
            errs.append(f"{cid} K18 đuôi: {it['person']['name']} đã có trạng thái ở shot kể chuyện; dùng tail.people để đổi (kèm sự kiện moves), không dùng add")
    items = list(out)
    if tail.get("items"):
        items.append(tail["items"])
    end = tail.get("end") or "; ".join(f"{it['person']['name']} {it['person'].get('pose', '')}" for it in out)
    return items, end


def build(c, world, stations, errs, valid_codes=None, bocanh=None):
    story = copy.deepcopy(c["shots"])
    notes = ledger(story, c["clip"], errs)
    for s_ in story:
        check_nguon(c["clip"], s_["in"], f"shot {s_['n']}", errs, valid_codes)
    vis_story = {}
    for j, s in enumerate(story):
        vis_story[j] = visible_names(s["in"], world["casts"])
        for n in notes[j]:
            if isinstance(s["in"], list):
                s["in"].append(n)
            else:
                s["in"] = s["in"] + "; " + n
    shots = list(story)
    tail = c.get("tail")
    if tail:
        d = float(tail.get("dur", 1.0))
        st = tail.get("station") or c.get("frame_station")
        t0 = round(float(c["dur"]) - d, 3)
        if story and abs(story[-1]["t1"] - t0) > 0.05:
            errs.append(f"{c['clip']}: shot kể chuyện cuối kết thúc ở {story[-1]['t1']} s nhưng đuôi bắt đầu ở {t0} s (dur {c['dur']} trừ đuôi {d})")
        items, tail_end = derive_tail(c, story, world, errs, valid_codes)
        shots.append({"n": len(story) + 1, "t0": t0, "t1": float(c["dur"]), "st": st, "kind": "reference tail wide shot", "cam": "static hold, no story event",
                      "desc": f"reference tail wide shot of everyone and everything the next clip needs, using the location image {st}; it only holds the final positions for {d:g} second, completely silent, with no story event.",
                      "in": items, "action": "The camera holds. No story event: only breathing and small natural body motion.", "end": tail_end})
    used = []
    for s in shots:
        if s.get("st") and s["st"] not in used:
            used.append(s["st"])
    nsh = len(shots)
    cuts = [s["t0"] for s in shots[1:]]
    per_shot = []
    for j2, s2 in enumerate(shots):
        nm_ = vis_story.get(j2) if j2 < len(story) else visible_names(s2["in"], world["casts"])
        per_shot.append(nm_ or [])
    headcount = "; ".join(f"{'the reference tail' if j2 == nsh - 1 and tail else 'shot ' + str(j2 + 1)}: " + (NUMW[len(v)] if len(v) in NUMW else str(len(v))) + (" (" + ", ".join(v) + ")" if v else "") for j2, v in enumerate(per_shot))
    ids = world["ids"]
    people = [w for w in c["refs"] if w in world["casts"]]
    P = [f"{int(c['dur'])}-second vertical 9:16 video, {nsh} shots joined by {nsh-1} hard cuts at {', '.join(f'{x:g}' for x in cuts)} s, real-time speed, normal playback speed. {c['open']}",
         world["materials"], "", "REFERENCES",
         "Take 100% of the architecture, layout, lighting, colors and materials of the location from all the location reference images provided; do not change any architectural detail."]
    P += [ids[w] for w in c["refs"]]
    for st in used:
        rec = stations.get(st)
        if not rec or not rec.get("mo_ta"):
            errs.append(f"{c['clip']}: trạm {st} chưa có mô tả (mo_ta) trong bảng trạm")
            desc = "the location as in the image"
        else:
            desc = rec["mo_ta"]
        P.append(f"@{st}: {desc}, taken from the image.")
    if c.get("frame"):
      P.append(f"@{c['frame']}: the last frame of the previous clip; take from it only the positions, poses and condition of the people and the room. The first shot of this clip differs from that frame in both camera station and shot size, starts right after it, and the action continues across the cut.")
    for v in c.get("voices", []):
        P.append(f"@{v}Voice: {v}'s voice exactly as in the audio.")
    P.append("Framing, camera angle, crop, exposure, grade and lens are set by this prompt and not by the references; the references are landscape and the video is vertical, so only a vertical slice of each view is visible and the space is never stretched; never show a reference as a still image.")
    P += ["", "CAST RULES", f"Each person maps to the reference of the same name; use only appearance, hairstyle and clothing. Nobody is ever duplicated, split or swapped; in any shot only the people listed in that shot's In frame line are visible. "
          + "; ".join(world["casts"][p] for p in people) + ". No one else is ever visible.", "", "SCENE", c["scene"] + " " + world["room"], ""]
    ost = c.get("text_on_screen") or []
    if ost:
        P += ["ON-SCREEN TEXT", "Render each text below exactly as written, letter by letter, in clean legible print, on the named object; no other text appears anywhere in the video."]
        P += [f'{t["code"]} | {t["where"]} | "{t["text"]}"' for t in ost]
        P += [""]
    lock = None
    if bocanh and bocanh.get("variants"):
        import layout_lock as LK
        if not c.get("bien_the"):
            errs.append(f"{c['clip']} B01 spec thiếu 'bien_the' (mã biến thể trong Sổ bối cảnh)")
        else:
            lock = LK.build_lock(bocanh["variants"], bocanh.get("objects", []), c["bien_the"])
            if not lock:
                errs.append(f"{c['clip']} B01 bien_the '{c['bien_the']}' không có trong Sổ bối cảnh")
    spatial = "" if world.get("spatial_relation_only") and lock else world["spatial"]
    P += ["SPATIAL LOCK"] + ([spatial] if spatial else [])
    if lock and (lock["lines"] or c.get("layout_lock")):
        P += ["LAYOUT LOCK (relations, not coordinates): " + " ".join(lock["lines"] + list(c.get("layout_lock", [])))]
    objs = (bocanh or {}).get("objects") or []
    for s in shots:   # ver 24: câu neo khoảng cách bằng mét cho mọi shot có người với tọa độ (kể cả đuôi)
        if isinstance(s["in"], list):
            pp = {it["person"]["name"]: tuple(it["person"]["xy"]) for it in s["in"] if isinstance(it, dict) and "person" in it and it["person"].get("xy")}
            if pp and not any(isinstance(z, str) and z.startswith("Spacing:") for z in s["in"]):
                sp, _ = VT.spacing_facts(pp, objs, c.get("anchor"))
                vw = VT.view_sentence(stations.get(s.get("st")), pp, objs, c.get("anchor"))[0] if len(pp) >= 2 else ""   # ver 25 V03
                s["in"] = list(s["in"]) + ([vw] if vw else []) + ([sp] if sp else [])
    for s in shots:
        rec = stations.get(s.get("st"))
        P.append(f"Shot {s['n']} ({s['t1'] - s['t0']:g} s): {s['desc']} In frame: {render_in(s['in'], rec, errs, c['clip'] + ' shot ' + str(s['n']))}")
    P.append("No other camera position is used. The camera never orbits.")
    start_txt = c["start"]
    if c.get("start_xy"):
        sp0, _ = VT.spacing_facts({k: tuple(v) for k, v in c["start_xy"].items()}, objs, c.get("anchor"))
        if sp0 and "Spacing:" not in start_txt:
            start_txt = start_txt + " " + sp0
    P += ["", "START STATE (0.0 s)", start_txt, "", "CAMERA", world["camera"], "", "HARD RULES (override everything else)"]
    rules = [f"Exactly {nsh-1} cuts, at {', '.join(f'{x:g}' for x in cuts)} s; no sketch lines or still-image frames.",
             f"People visible per shot, no more and no fewer: {headcount}. Nobody is duplicated, each keeps identity and clothing in every shot; the left hand and the right hand of each person stay on the sides stated in In frame.",
             "Real-time speed. The action is continuous: the last motion of each shot flows into the first motion of the next, across every cut, with no pause, hold or resting pose; an event that has happened in an earlier shot is never performed again.",
             world.get("rule_space", "The location stays exactly as in the references: nothing is added, duplicated or moved; never show a reference image as a still."),
             c["speak"], c["contact"],
             world.get("rule_wall", "The background of each shot is the one named by its location image, exactly as in the references; no new furniture, windows or doors; nothing duplicated or moved.")]
    P += [f"{i}. {r}" for i, r in enumerate(rules, 1)]
    P += ["", "TIMELINE"]
    for s in shots:
        cut = "" if s["n"] == 1 else f"Hard cut at {s['t0']:g} s to "
        P.append(f"{s['t0']:g}-{s['t1']:g}s | {cut}Shot {s['n']}, {s['kind']}. Camera: {s['cam']}.\n{s['action']}\nEnd state (in motion): {s['end']}\n")
    neg = world["neg"]
    if ost:
        neg = re.sub(r"no text, no subtitles, no logos", "no text other than the ON-SCREEN TEXT above, no subtitles, no logos", neg)
    if lock and lock["negs"]:
        neg = neg + " " + (", ".join(lock["negs"])).capitalize() + "."
    light = (lock["lighting"] if lock and lock["lighting"] else world["lighting"])
    sound = c["sound"]
    if tail and GL.lines_of(sound):   # ver 24: đuôi im lặng tuyệt đối để cắt ở hậu kỳ
        gstop = float(c["dur"]) - float(tail.get("dur", 1.0)) - GL.load().get("dung_noi_truoc_duoi_s", 0.5)
        sound = sound + f" All dialogue is finished by {gstop:.1f} s. From {gstop:.1f} s to the end of the clip there is no voice, no breath, no speech and no vocal sound of any kind, only quiet room tone."
    P += ["SOUND", sound, "", "NEGATIVES", neg, c["final"], light]
    return "\n".join(P), used, shots


NUMW_L = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def no_at(t):
    """ver 27: trong SHOTS không dùng @; ảnh địa điểm ghi 'the location image X'."""
    t = re.sub(r"background @(\w+)", r"background: the location image \1", t)
    t = re.sub(r"in the view of @(\w+)", r"in the view of the location image \1", t)
    return re.sub(r"@(\w+)", r"the location image \1", t)


def lean_head(s):
    """Phần đầu của shot lean: cỡ cảnh, góc, ảnh nền. Dùng s['lean_head'] nếu có, không thì rút từ desc."""
    if s.get("lean_head"):
        return s["lean_head"]
    d = s["desc"]
    d = re.sub(r", face filling the frame", "", d)
    d = re.sub(r" that uses the location image (\w+) as the view of the room", r" in the view of @\1", d)
    return d.strip()


def lean_text(c, world, shots, used, errs):
    """Prompt lean (ver 26): 400 đến 600 từ, một dòng phong cách, REFERENCES, SHOTS, AUDIO, CONTINUITY. Cần c['lean'] (summary, ref_state, final, cont, tùy chọn dialogue_language, tùy chọn effects, gstop)."""
    ln = c.get("lean") or {}
    for k in ("summary", "cont") + (("ref_state",) if c.get("frame") else ()) + (("final",) if c.get("tail") else ()):
        if not ln.get(k):
            errs.append(f"{c['clip']}: đặc tả thiếu lean.{k} (prompt lean)")
    nsh = len(shots)
    dur = int(c["dur"])
    # ver 29: dòng mở đầu không ghi tỉ lệ khung và số giây (đặt ở cài đặt Dreamnia); có câu tóm tắt (chủ thể, bối cảnh, sự việc).
    P = [f"Live-action film look, {nsh - 1} hard cut{"s" if nsh - 1 != 1 else ""}, real-time speed. " + ln.get("summary", "").strip() + " " + world.get("lean_style", "Fully enclosed room, no sky."), "", "REFERENCES"]
    for w in c["refs"]:
        P.append(world["ids"][w])   # ver 29: giữ "ignore the background" ở dòng nhân vật
    if used:
        P.append(", ".join(f"@{u}" for u in used) + f": the room as seen from {NUMW_L.get(len(used), len(used))} side{'s' if len(used) > 1 else ''}; each shot uses the view named in it.")
    if c.get("frame"):
        P.append(f"@{c['frame']}: reference for the positions and state of the characters: {ln.get('ref_state', '')}")
    vs = c.get("voices", [])
    if vs:
        nm = ", ".join(f"@{v}Voice" for v in vs)
        who = " and ".join([", ".join(vs[:-1]), vs[-1]] if len(vs) > 1 else vs)
        P.append(f"{nm}: the voice{'s' if len(vs) > 1 else ''} of {who}.")
    P += ["", "SHOTS (hard cut on the action, no pause across any cut)"]
    story = [s for s in shots if s.get("kind") != "reference tail wide shot"]
    for s in story:
        d = s["t1"] - s["t0"]
        act = s.get("lean_action") or s["action"]
        cam = "" if s["kind"].startswith("close-up") else " " + s["cam"][:1].upper() + s["cam"][1:] + "."
        P.append(no_at(f"Shot {s['n']}, {d:g} s: {lean_head(s)} {act}{cam}"))
    if c.get("tail"):
        t = shots[-1]
        P.append(no_at(f"Shot {t['n']}, {t['t1'] - t['t0']:g} s, final frame, static wide shot: {ln.get('final', '')}"))
    ost = c.get("text_on_screen") or []   # ver 30: chữ trên hình có khối riêng cả ở bản lean (so_thoai và kiem_lean L10 kiểm)
    if ost:
        P += ["", "ON-SCREEN TEXT", "Render each text below exactly as written, letter by letter, in clean legible print, on the named object; no other text appears anywhere in the video."]
        P += [f'{t["code"]} | {t["where"]} | "{t["text"]}"' for t in ost]
    sound = c["sound"]
    m = re.search(r"Effects: (.*?)\. (?:Dialogue|Natural)", sound)
    eff_raw = ln.get("effects") or (m.group(1) if m else "")
    # ver 30 (theo Prompt Guide 2.5): mỗi hiệu ứng một cặp < >
    eff_plain = re.sub(r"<([^>]*)>", r"\1", eff_raw)
    eff = ", ".join(f"<{x.strip()}>" for x in re.split(r",\s+(?=[A-Za-z])", eff_plain) if x.strip()) if eff_plain.strip() else ""
    tail_start = float(c["dur"]) - float(c.get("tail", {}).get("dur", 0)) if c.get("tail") else None
    speak_end = max([s["t1"] for s in story if re.search(r"\{[^}]+\}", s["action"])] or [0])
    gstop = ln.get("gstop") or (min(speak_end, tail_start - GL.load().get("dem_truoc_duoi_s", 0.8)) if tail_start else speak_end)
    lang = ln.get("dialogue_language")   # ver 30: tùy chọn, khi model nói sai ngôn ngữ hoặc cần giọng vùng (ví dụ "American English", "authentic Los Angeles English")
    speak = (f" Dialogue language: {lang}. Speak only the words in braces, each in its own shot, in the speaker's voice." if lang
             else " Speak only the words in braces, each in its own shot, in English, in the speaker's voice.")
    P += ["", "AUDIO", "(No music) Faint room tone under each line." + (f" Effects: {eff}." if eff else "")
          + speak
          + (f" All speech is finished before {gstop:g} s; from {gstop:g} s to the end, no voice, no breath, only room tone." if c.get("tail") else ""),
          "", "CONTINUITY", ln.get("cont", "")]
    return "\n".join(P)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--world", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--out")
    ap.add_argument("--show")
    ap.add_argument("--no-tail", help="mã clip không cần đuôi (clip sau đổi địa điểm hoặc thời điểm, hoặc clip cuối phim), cách nhau dấu phẩy")
    ap.add_argument("--nguong")
    ap.add_argument("--full", action="store_true", help="giữ prompt đầy đủ kiểu ver 25 trong cột Prompt (mặc định ver 26: lean)")
    a = ap.parse_args()
    world = json.load(open(a.world, encoding="utf-8"))
    specs = json.load(open(a.spec, encoding="utf-8"))
    stations = TM.load_stations(a.xlsx)
    codes = load_codes(a.xlsx)
    bocanh = None
    try:
        from openpyxl import load_workbook as _lw
        import bo_canh_lib as _L
        _wb = _lw(a.xlsx)
        _v = _L.sheet_rows(_wb, "Sổ bối cảnh")
        if _v:
            bocanh = {"variants": _v, "objects": _L.sheet_rows(_wb, "Sổ đồ vật") or []}
    except Exception:
        bocanh = None
    ng = NH.load_nguong(a.nguong)
    no_tail = {x.strip() for x in (a.no_tail or "").split(",") if x.strip()}
    out, bad = [], 0
    for c in specs:
        errs = []
        text, used, shots = build(c, world, stations, errs, codes, bocanh)
        items = []
        rep = KP.check(text, "closed", None, "references", "none" if c["clip"] in no_tail else None)
        items += [(lv, code, msg) for lv, code, msg in rep.items]
        d, words, lines, nerrs = NH.check_clip(c["clip"], text, ng)
        items += [("ERROR", code, msg) for code, msg in nerrs]
        full_text = text
        if not a.full and not c.get("frozen"):
            tl = (shots[-1].get("in") if c.get("tail") and isinstance(shots[-1].get("in"), list) else []) or []
            txy = {it["person"]["name"]: list(it["person"]["xy"]) for it in tl if isinstance(it, dict) and "person" in it and it["person"].get("xy")}
            c.setdefault("lean", {}).update({"tail_xy": txy, "tail_station": (c.get("tail") or {}).get("station") or c.get("frame_station")})
            text = lean_text(c, world, shots, used, errs)
            objs_ = (bocanh or {}).get("objects") or []
            for code, msg in KL.check_lean(text, c, stations, objs_, set(world["ids"])):
                items.append(("ERROR", code, msg))
            c["full_z"] = base64.b64encode(zlib.compress(full_text.encode("utf-8"), 9)).decode("ascii")
        bad += len(items) + len(errs)
        print(f"{c['clip']}: {len(text)} ký tự, {len(shots)} shot{' (có đuôi)' if c.get('tail') else ''}, trạm {used} => {'ĐẠT' if not (items or errs) else str(len(items) + len(errs)) + ' lỗi'}")
        for lv, code, msg in items:
            print(f"   [ERROR] {code} {msg[:200]}")
        for w in errs:
            print("   [ERROR]", w)
        if rep.risk:
            print(f"   Rủi ro từ khóa (ghi vào cột Mức rủi ro, không phải lỗi): {', '.join(rep.risk)}")
        if a.show == c["clip"]:
            print(text)
        thoai = []
        for s in c["shots"]:
            for m in re.finditer(r"\{([^}]+)\}", s["action"]):
                who = re.search(r"close-up of (\w+)|over-the-shoulder shot onto (\w+)", s["kind"])
                thoai.append("{" + m.group(1) + "} " + ((who.group(1) or who.group(2)) if who else "?"))
        out.append({"clip": c["clip"], "canh": c.get("canh", ""), "thoi_luong": c["dur"], "so_shot": len(shots),
                    "tham_chieu": ", ".join(c["refs"] + used + ([c["frame"]] if c.get("frame") else [])),
                    "audio": ", ".join(f"{v}Voice" for v in c.get("voices", [])) or "không", "anh_dau": c.get("frame") or "không (clip đầu của phim)",
                    "shot_list": "\n".join(f"S{s['n']} | {s['t0']:g}-{s['t1']:g} s | {s['kind']} | trạm {s.get('st')} | {s['cam']}" for s in shots),
                    "prompt": text, "thoai": "; ".join(thoai), "trang_thai_dau": c["start"], "trang_thai_cuoi": shots[-1]["end"],
                    "phan_ung": "", "phan_bien": c.get("phan_bien", ""), "rui_ro": "", "muc_rui_ro": c.get("muc_rui_ro", "Thấp") + (" | từ khóa: " + ", ".join(rep.risk) if rep.risk else ""),
                    "quy_tac": "v18", "dac_ta": c})
    if a.out:
        json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Đã ghi", a.out)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
