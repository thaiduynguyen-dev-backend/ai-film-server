# -*- coding: utf-8 -*-
"""Sinh prompt video từ bản đặc tả. Dùng:
  python sinh_prompt.py --world the_gioi.json --spec dac_ta.json --xlsx FILE.xlsx [--out clips.json] [--show T2C03]
Ra clips.json (đúng định dạng lệnh `xlsx_tools.py add-video`). Tự chạy kiem_khung (K00 đến K16) trên từng prompt, tự kiểm sổ sự kiện
(K13, K14) và in độ dài. Mục đích: không viết tay các khối lặp (CAST, HARD RULES, SOUND, NEGATIVES, REFERENCES, đuôi tham chiếu),
không lặp lỗi hướng máy, và tính bên khung hình của người và tay từ bảng trạm máy.

the_gioi.json  (một lần cho cả phim): materials, lighting, spatial, room, camera, neg, ids {Tên: dòng @ tham chiếu},
               casts {Tên người: cụm mô tả trong CAST RULES}
dac_ta.json    danh sách clip: clip, canh, dur (tổng, số nguyên, đã gồm đuôi), frame (ảnh đầu), frame_station (trạm của ảnh đầu),
               refs [Tên...], voices [Tên...], open, scene, speak, contact, start, sound, final, phan_bien, muc_rui_ro,
               shots [ {n, t0, t1, st, kind, cam, desc, in, action, end, events} ], tail {...}
  - 'in' là chuỗi viết sẵn HOẶC danh sách mục: chuỗi, hoặc {"person": {name, depth, pose, lh, rh, feet, eyes, xy, facing, screen, state}}.
    Có xy và facing thì bên khung (screen) được TÍNH từ trạm; ghi screen thủ công mà lệch tính toán thì cảnh báo.
  - desc chỉ nói cỡ cảnh, chủ thể, ảnh địa điểm; KHÔNG ghi hướng nhìn hay vị trí máy theo la bàn (K09).
  - **tail** (đuôi tham chiếu): {"dur": 1.0, "station": mặc định frame_station, "people": [ {"person": {...}} ... ], "items": "vật và cảnh trí trong khung",
    "end": "END STATE đầy đủ: Tên at (x, y) ..."}. Công cụ tự thêm shot cuối "reference tail wide shot" dài `dur` giây, tĩnh, không sự kiện truyện,
    không thoại, tại trạm của ảnh đầu. Đuôi bị cắt ở hậu kỳ; khung cuối của nó là ảnh đầu của clip kế. dur tổng = thời điểm cuối shot kể chuyện + dur đuôi.
  - **events** (sổ sự kiện, trên shot nơi sự kiện xảy ra): [ {"id": "tay_roi_cam", "kw": ["glove opens", "lifts away"], "after": "Damian's RIGHT glove is already away from Nora's jaw", "moves": ["Nora"]} ].
    K13 (ERROR): shot sau chứa từ khóa kw của sự kiện đã xảy ra (diễn lại). Công cụ tự thêm câu `after` vào In frame các shot sau. `moves` liệt kê người được phép đổi vị trí hoặc `state` (K14).
  - K14 (WARN): người có xy trong hai shot liền nhau đổi vị trí hơn 0,35 m hoặc đổi `state` mà không có sự kiện nào khai `moves` cho người đó.
Mô tả ảnh trạm trong REFERENCES lấy từ trường mo_ta của bảng trạm (chỉ nội dung nhìn thấy trong ảnh).
"""
import argparse, copy, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_khung as KF
import tram_may as TM

NUMW = {1: "one", 2: "two", 3: "three", 4: "four"}


def person_text(p, rec=None, warns=None, where=""):
    screen = p.get("screen")
    if rec is not None and p.get("xy") and p.get("facing") is not None:
        info = TM.screen_info(rec, tuple(p["xy"]), p["facing"])
        calc = info["screen"]
        if screen and screen != calc and warns is not None:
            warns.append(f"{where}: {p['name']} ghi screen-{screen} nhưng tính từ tọa độ ra screen-{calc}")
        screen = screen or calc
    feet = p.get("feet", "")
    eyes = p.get("eyes", "")
    feet = "feet out of frame" if feet == "out of frame" else feet
    eyes = "face not visible" if eyes == "out of frame" else eyes
    return f"{p['name']} (screen-{screen}, {p.get('depth','mid-ground')}, {p.get('pose','')}; LEFT hand: {p.get('lh','out of frame')}; RIGHT hand: {p.get('rh','out of frame')}; {feet}; {eyes})"


def render_in(items, rec, warns, where):
    if isinstance(items, str):
        return items
    out = []
    for it in items:
        out.append(person_text(it["person"], rec, warns, where) if isinstance(it, dict) and "person" in it else str(it))
    return "; ".join(out)


def ledger(story, clip_id, errs, warns):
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
                        warns.append(f"{clip_id} K14 shot {j+1}: {nm} đổi vị trí hoặc tư thế so với shot {pj+1} mà không có sự kiện nào khai `moves` cho {nm}")
            last[nm] = ((tuple(p["xy"]), p.get("state")), j)
    return notes


def build(c, world, stations, warns, errs):
    story = copy.deepcopy(c["shots"])
    notes = ledger(story, c["clip"], errs, warns)
    for j, s in enumerate(story):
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
            warns.append(f"{c['clip']}: shot kể chuyện cuối kết thúc ở {story[-1]['t1']} s nhưng đuôi bắt đầu ở {t0} s (dur {c['dur']} trừ đuôi {d})")
        items = list(tail["people"])
        if tail.get("items"):
            items.append(tail["items"])
        shots.append({"n": len(story) + 1, "t0": t0, "t1": float(c["dur"]), "st": st, "kind": "reference tail wide shot", "cam": "static hold, no story event",
                      "desc": f"reference tail wide shot of everyone and everything the next clip needs, that uses the location image {st} as the view of the hall; it only holds the final positions for {d:g} second and carries no story event.",
                      "in": items, "action": "The camera holds. No story event: only breathing and a faint flicker of the fire.", "end": tail["end"]})
    used = []
    for s in shots:
        if s.get("st") and s["st"] not in used:
            used.append(s["st"])
    nsh = len(shots)
    cuts = [s["t0"] for s in shots[1:]]
    ids = world["ids"]
    people = [w for w in c["refs"] if w in world["casts"]]
    P = [f"{int(c['dur'])}-second vertical 9:16 video, {nsh} shots joined by {nsh-1} hard cuts at {', '.join(f'{x:g}' for x in cuts)} s, real-time speed, normal playback speed. {c['open']}",
         world["materials"], "", "REFERENCES",
         "Take 100% of the architecture, layout, lighting, colors and materials of the location from all the location reference images provided; do not change any architectural detail."]
    P += [ids[w] for w in c["refs"]]
    for st in used:
        rec = stations.get(st)
        if not rec or not rec.get("mo_ta"):
            warns.append(f"{c['clip']}: trạm {st} chưa có mô tả (mo_ta) trong bảng trạm")
            desc = "the location as in the image"
        else:
            desc = rec["mo_ta"]
        P.append(f"@{st}: {desc}, taken from the image.")
    P.append(f"@{c['frame']}: the last frame of the previous clip; take from it only the positions, poses and condition of the people and of the room at the start. The first shot of this clip uses a camera station and a shot size that both differ from that frame; it starts at the moment right after the frame and the action continues across the cut.")
    for v in c.get("voices", []):
        P.append(f"@{v}Voice: {v}'s voice exactly as in the audio.")
    P.append("Framing, camera angle, crop, exposure, grade and lens are set by this prompt and not by the references; the references are landscape and the video is vertical, so only a vertical slice of each view is visible and the space is never stretched; never show a reference as a still image.")
    P += ["", "CAST RULES", f"Each person maps to the reference of the same name; use only appearance, hairstyle and clothing. Exactly {NUMW[len(people)]} people appear in the whole video, each one continuous, never duplicated, split or swapped; in any shot only the people listed in that shot's In frame line are visible. "
          + "; ".join(world["casts"][p] for p in people) + ". No one else is ever visible.", "", "SCENE", c["scene"] + " " + world["room"], "", "SPATIAL LOCK", world["spatial"]]
    for s in shots:
        rec = stations.get(s.get("st"))
        P.append(f"Shot {s['n']} ({s['t0']:.1f}-{s['t1']:.1f} s): {s['desc']} In frame: {render_in(s['in'], rec, warns, c['clip'] + ' shot ' + str(s['n']))}")
    P.append("No other camera position is used. The camera never orbits.")
    P += ["", "START STATE (0.0 s)", c["start"], "", "CAMERA", world["camera"], "", "HARD RULES (override everything else)"]
    rules = [f"Exactly {nsh-1} cuts, at {', '.join(f'{x:g}' for x in cuts)} s; no sketch lines or still-image frames.",
             f"Exactly {NUMW[len(people)]} people, never duplicated, each keeping identity and clothing in every shot; the left hand and the right hand of each person stay on the sides stated in In frame.",
             "Real-time speed. The action is continuous: the last motion of each shot flows into the first motion of the next, across every cut, with no pause, hold or resting pose; an event that has happened in an earlier shot is never performed again.",
             "The space is enclosed; no sky; a ceiling is visible whenever the upper wall is in frame; never show a reference image as a still.",
             c["speak"], c["contact"],
             "The wall behind each shot is the one named by its location image, exactly as in the references; no new furniture, windows or doors; nothing duplicated or moved."]
    P += [f"{i}. {r}" for i, r in enumerate(rules, 1)]
    P += ["", "TIMELINE"]
    for s in shots:
        cut = "" if s["n"] == 1 else f"Hard cut at {s['t0']:g} s to "
        P.append(f"{s['t0']:g}-{s['t1']:g}s | {cut}Shot {s['n']}, {s['kind']}. Camera: {s['cam']}.\n{s['action']}\nEnd state (in motion): {s['end']}\n")
    P += ["SOUND", c["sound"], "", "NEGATIVES", world["neg"], c["final"], world["lighting"]]
    return "\n".join(P), used, shots


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--world", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--out")
    ap.add_argument("--show")
    a = ap.parse_args()
    world = json.load(open(a.world, encoding="utf-8"))
    specs = json.load(open(a.spec, encoding="utf-8"))
    stations = TM.load_stations(a.xlsx)
    out, bad = [], 0
    for c in specs:
        warns, errs = [], []
        text, used, shots = build(c, world, stations, warns, errs)
        items = []
        KF.check_shots(text, lambda lv, code, msg: items.append((lv, code, msg)))
        e = [i for i in items if i[0] == "ERROR"]
        bad += len(e) + len(errs)
        print(f"{c['clip']}: {len(text)} ký tự, {len(shots)} shot{' (có đuôi)' if c.get('tail') else ''}, trạm {used}, kiem_khung {len(e)} lỗi")
        for lv, code, msg in items:
            print(f"   [{lv}] {code} {msg[:170]}")
        for w in errs:
            print("   [ERROR]", w)
        for w in warns:
            print("   [CẢNH BÁO]", w)
        if a.show == c["clip"]:
            print(text)
        thoai = []
        for s in c["shots"]:
            for m in re.finditer(r"\{([^}]+)\}", s["action"]):
                who = re.search(r"close-up of (\w+)|over-the-shoulder shot onto (\w+)", s["kind"])
                thoai.append("{" + m.group(1) + "} " + ((who.group(1) or who.group(2)) if who else "?"))
        out.append({"clip": c["clip"], "canh": c.get("canh", ""), "thoi_luong": c["dur"], "so_shot": len(shots),
                    "tham_chieu": ", ".join(c["refs"] + used + [c["frame"]]),
                    "audio": ", ".join(f"{v}Voice" for v in c.get("voices", [])) or "không", "anh_dau": c["frame"],
                    "shot_list": "\n".join(f"S{s['n']} | {s['t0']:g}-{s['t1']:g} s | {s['kind']} | trạm {s.get('st')} | {s['cam']}" for s in shots),
                    "prompt": text, "thoai": "; ".join(thoai), "trang_thai_dau": c["start"], "trang_thai_cuoi": shots[-1]["end"],
                    "phan_ung": "", "phan_bien": c.get("phan_bien", ""), "canh_bao": "", "muc_rui_ro": c.get("muc_rui_ro", "Thấp"), "quy_tac": "v9"})
    if a.out:
        json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Đã ghi", a.out)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
