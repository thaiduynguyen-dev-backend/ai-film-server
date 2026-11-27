#!/usr/bin/env python3
"""Kiểm prompt video Seedance theo các quy tắc đã chốt của skill dung-phim-seedance.

Dùng:
  python kiem_prompt.py prompt.txt [--space closed|open] [--lighting "Lighting: ..."] [--at-rule none|references] [--last-clip close|wide] [--clip T1C09]
  python kiem_prompt.py --xlsx phim_v2.xlsx [--tab "Prompt video T1"] [--space closed|open]

Mức: ERROR (phải sửa), WARN (xem lại), INFO. Thoát mã 1 nếu có ERROR.
Kiểm: độ dài (15.000 cứng, 14.500 mục tiêu), từ cấm, "@" (theo --at-rule), tuổi bằng số, từ khóa
nguy cơ kiểm duyệt (WARN W03, xem references/kiem-duyet.md), kết tập (WARN W11, --last-clip), shot cuối cho thấy đủ người và vật (WARN W04), mỗi shot có "In frame:" (WARN W06), khung hình (K00 đến K12 trong kiem_khung.py: tay trái phải, thời gian chết, hướng máy, hành động toàn thân, chuyển động máy), còn tọa độ camera trong shot (WARN W09), hành động không có phản ứng (WARN W10, theo từ khóa), thứ trong khung chưa có trạng thái trong In frame (WARN W08, theo từ khóa), các khối bắt buộc, dòng
Materials ở đầu và Lighting ở cuối, mốc giây và số cú cắt khớp timeline, "End state (in motion)",
chữ làm dừng, mỗi khối một chuyển động máy, thoại nằm trong SOUND và ở shot cận mặt,
orbit/flyby trong phòng kín, số tham chiếu.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import kiem_khung as KF
import argparse
import re
import sys

LIMIT, TARGET = 15000, 14500
BANNED = ["4k", "8k", "ultra hd", "ultra sharp", "masterpiece", "best quality", "extremely detailed",
          "extreme detail", "hyperrealistic", "high resolution", "high quality", "siêu nét", "chất lượng cao",
          "cực kỳ chi tiết", "chi tiết cực độ", "siêu thực", "độ phân giải cao"]
STOP_WORDS = ["stops dead", "freezes", "frozen", "motionless", "stands still", "holds the pose"]
HEADERS = ["REFERENCES", "CAST RULES", "SCENE", "SPATIAL LOCK", "START STATE", "CAMERA", "HARD RULES",
           "TIMELINE", "SOUND", "NEGATIVES"]
MOVES = ["push-in", "pull-out", "truck", "pan", "tilt", "tracking", "follow", "pedestal", "crane", "zoom",
         "orbit", "dolly"]
# Từ khóa nguy cơ kiểm duyệt: GIẢ THUYẾT từ dữ liệu ít, chỉ báo WARN. Cập nhật theo references/kiem-duyet.md.
KIEM_DUYET = [r"pull the plug", r"unplug", r"life support", r"\bkill\w*", r"\bstab\w*", r"\bhurl\w*", r"\bslap\w*",
              r"\bstrangl\w*", r"\bchok\w*", r"\bpunch\w*", r"\bthreat\w*", r"\bforce[sd]?\b (?:her|him|them)",
              r"\bshatter\w*", r"\bsmash\w*", r"\bhell\b", r"\bbeat(?:s|ing)? (?:her|him|them)"]
NUMWORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, code, msg):
        self.items.append((level, code, msg))

    def errors(self):
        return sum(1 for i in self.items if i[0] == "ERROR")


def split_sections(lines):
    """Trả về dict tên khối -> danh sách dòng (không gồm dòng tiêu đề)."""
    idx = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        for h in HEADERS:
            if s == h or s.startswith(h + " ("):
                idx.append((h, i))
                break
        else:
            if s.startswith("FINAL CHECK:"):
                idx.append(("FINAL CHECK", i))
    out = {}
    for n, (h, i) in enumerate(idx):
        end = idx[n + 1][1] if n + 1 < len(idx) else len(lines)
        out[h] = lines[i + 1:end]
    return out, [h for h, _ in idx]


def check(text, space="closed", lighting=None, at_rule="none", last_clip=None, khung=True):
    r = Report()
    n = len(text)
    if n > LIMIT:
        r.add("ERROR", "E01", f"Dài {n:,} ký tự, vượt giới hạn {LIMIT:,}")
    elif n > TARGET:
        r.add("WARN", "W01", f"Dài {n:,} ký tự, vượt mục tiêu {TARGET:,} (giới hạn cứng {LIMIT:,})")
    else:
        r.add("INFO", "I01", f"Dài {n:,} ký tự (mục tiêu ≤ {TARGET:,})")

    low = text.lower()
    for w in BANNED:
        pat = r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])"
        if re.search(pat, low):
            r.add("ERROR", "E02", f"Từ cấm: '{w}'")
    scrub = re.sub(r"no slow motion", "", low)
    for m in re.finditer(r"\bslow(?:ly|-motion)?\b", scrub):
        r.add("ERROR", "E02", "Từ gây cảm giác chậm: 'slow' (chỉ được dùng trong 'no slow motion')")
        break
    for w in ("cinematic", "shallow depth of field"):
        if w in low:
            r.add("ERROR", "E02", f"Từ cấm: '{w}'")
    if at_rule == "references":
        _secs, _ = split_sections(text.split("\n"))
        _ref = "\n".join(_secs.get("REFERENCES", []))
        _outside = text.replace(_ref, "") if _ref else text
        if "@" in _outside:
            r.add("ERROR", "E03", "Có '@' ngoài khối REFERENCES (luật dự án: chỉ @ trong REFERENCES)")
    elif "@" in text:
        r.add("ERROR", "E03", "Có ký tự '@' (luật dự án: không dùng @; nếu dự án chỉ @ trong REFERENCES thì chạy với --at-rule references)")
    _secs3, _ = split_sections(text.split("\n"))
    _heads = [ln for ln in _secs3.get("TIMELINE", []) if re.match(r"^\d+(?:\.\d+)?-\d+(?:\.\d+)?s \|", ln.strip())]
    _shots_w04, _ = KF.parse_shots(text)
    if _heads and _shots_w04 and not _shots_w04[-1].get("tail") and _shots_w04[-1]["cls"] != "rong" and _shots_w04[-1]["size"] != "insert" and last_clip != "close":
        r.add("WARN", "W04", "Shot cuối là cận mặt hoặc đặc tả. Clip có clip sau mở bằng khung cuối thì kết bằng **đuôi tham chiếu** 1 giây (shot reference tail, wide, bị cắt ở hậu kỳ) hoặc một shot wide kể chuyện cho thấy đủ người và vật (camera.md mục 8). Bỏ qua nếu đây là clip cuối của cảnh, hoặc clip cuối tập kiểu A (--last-clip close).")
    elif _heads and not _shots_w04 and "wide" not in _heads[-1].lower() and last_clip != "close":
        r.add("WARN", "W04", "Không đọc được shot cuối để kiểm đủ người và vật.")
    if re.search(r"(?i)\bshot 0\b|first 0\.1 s|nothing moves", text):
        r.add("WARN", "W05", "Có shot 0 hoặc khung đóng băng. Quy tắc liền mạch: không shot 0; clip sau mở bằng trạm và cỡ cảnh khác khung cuối clip trước, ở thời điểm ngay sau khung đó (khung-prompt-video.md mục 5).")
    _spat = "\n".join(_secs3.get("SPATIAL LOCK", []))
    _missing = [m.group(1) for ln in _spat.split("\n") for m in [re.match(r"^Shot (\d+) \(", ln)] if m and "In frame:" not in ln]
    if _missing:
        r.add("WARN", "W06", "Shot " + ", ".join(_missing) + " chưa có 'In frame:' (liệt kê mọi thứ trong khung và trạng thái của chúng).")
    _bad = [m.group(1) for ln in _spat.split("\n") for m in [re.match(r"^Shot (\d+) \(", ln)] if m and re.search(r"(?i)camera at \(|looking (?:north|south|east|west)|height \d|\d+ mm", ln)]
    if _bad:
        r.add("WARN", "W09", "Shot " + ", ".join(_bad) + " còn tọa độ camera, hướng nhìn hoặc ống kính; nên ghi shot dùng ảnh địa điểm nào (camera.md mục 8, đang thử).")
    _KW = {"đèn tường": r"sconce", "tượng bán thân": r"\bbust", "cửa đôi": r"double door", "lò sưởi và lửa": r"fireplace|\bfire\b|hearth|firelight",
           "đồng hồ": r"clock", "hành lang": r"corridor", "thảm": r"carpet", "đèn chùm": r"chandelier", "cửa sổ và rèm": r"window|drape",
           "mảnh vỡ": r"shards", "sàn": r"marble|floor", "giường": r"\bbed\b", "bàn": r"\btable\b", "cửa gỗ": r"plywood door"}
    _gaps = []
    for ln in _spat.split("\n"):
        m = re.match(r"^Shot (\d+) \(", ln)
        if not m or "In frame:" not in ln:
            continue
        a_ = ln.index("In frame:"); b_ = ln.find(" NOT in this shot:", a_)
        infr = ln[a_:b_ if b_ > 0 else len(ln)]
        rest = (ln[:a_] + (ln[b_:] if b_ > 0 else "")).split(" NOT in this shot:")[0]
        miss = [k for k, pat in _KW.items() if re.search(pat, rest, re.I) and not re.search(pat, infr, re.I)]
        if miss:
            _gaps.append("Shot %s: %s" % (m.group(1), ", ".join(miss)))
    if _gaps:
        r.add("WARN", "W08", "Thứ nhắc trong shot nhưng chưa có trạng thái trong In frame (kiểm theo từ khóa, có thể báo thừa): " + " | ".join(_gaps))
    _ACT = r"(?i)\b(grabs?|grips?|clamps?|seizes?|yanks?|pulls?|tears?|snatches|takes? the|strips?|hurls?|throws?|smash\w*|slaps?|shoves?|pushes?|drags?|lifts? the strap|leans? in|steps? (?:toward|in))\b"
    _REA = r"(?i)\b(flinch\w*|jerks?|recoil\w*|rocks?|steps? back|gasps?|stiffen\w*|tighten\w*|trembl\w*|blinks?|breath\w*|eyes? (?:flick|widen|narrow|drop|lock|harden)\w*|head (?:turns|lifts|dips|tilts)|shoulders? (?:lift|jerk|tighten|drop)|toes? grip\w*|fingers? curl\w*|jaw (?:sets|tightens|firm)|nostrils flare|pupils)\b"
    _noreact = []
    for _b in re.split(r"\n\s*\n", "\n".join(_secs3.get("TIMELINE", []))):
        _lines = [x for x in _b.split("\n") if x.strip() and not x.startswith("End state") and not re.match(r"^[\d.]+-[\d.]+s \|", x.strip())]
        _t = " ".join(_lines)
        if re.search(_ACT, _t) and not re.search(_REA, _t):
            _h = re.match(r"^([\d.]+-[\d.]+s)", _b.strip())
            _noreact.append(_h.group(1) if _h else "?")
    if _noreact:
        r.add("WARN", "W10", "Khối " + ", ".join(_noreact) + " có hành động tác động lên người hoặc vật nhưng chưa thấy phản ứng của chủ thể kia (cơ thể, nét mặt, ánh nhìn): tránh cảnh đứng yên như tượng (phan-ung.md).")
    if last_clip == "tail":
        last_clip = "wide"
    if last_clip in ("close", "wide"):
        _tlines = _secs3.get("TIMELINE", [])
        _hd = [ln for ln in _tlines if re.match(r"^\d+(?:\.\d+)?-\d+(?:\.\d+)?s \|", ln.strip())]
        _lastblk = re.split(r"\n\s*\n", "\n".join(_tlines).strip())[-1].lower()
        if last_clip == "close":
            if _hd and not re.search(r"(?i)close-up|insert", _hd[-1]):
                r.add("WARN", "W11", "Clip cuối tập kiểu A: shot cuối nên là Cận mặt hoặc Đặc tả (ket-tap.md).")
            if not re.search(r"eyes|gaze|expression|pupil|flash|glow|chime|strike|slam|sound|light|breath|jaw|lip", _lastblk):
                r.add("WARN", "W11", "Clip cuối tập kiểu A: khối cuối chưa thấy thay đổi nét mặt hoặc yếu tố mới ở 1 đến 1,5 giây cuối (ket-tap.md).")
        elif _hd and "reference tail" in _hd[-1].lower():
            pass  # kiểu B kết bằng đuôi tham chiếu 1 giây: các luật dưới chỉ áp dụng khi kết bằng shot wide kể chuyện
        else:
            if _hd and "wide" not in _hd[-1].lower():
                r.add("WARN", "W11", "Clip cuối tập kiểu B: shot cuối phải là góc rộng thấy đủ mọi thứ tập sau cần (ket-tap.md mục 2).")
            if len(_hd) >= 2 and not re.search(r"(?i)close-up|insert", _hd[-2]):
                r.add("WARN", "W11", "Clip cuối tập kiểu B: shot ngay trước shot cuối nên là Cận mặt (đỉnh cảm xúc, nét mặt đổi ở đây).")
            if not re.search(r"enter|door|light|flash|glow|chime|strike|slam|sound|steps?|turns?|opens?|falls?|drops?|lunges?", _lastblk):
                r.add("WARN", "W11", "Clip cuối tập kiểu B: khối cuối chưa thấy chuyển động hoặc yếu tố mới nhìn được trong shot rộng (nét mặt không dùng được ở shot rộng).")
        if re.search(r"\bfade|to be continued|subtitle|title card|black screen", _lastblk):
            r.add("WARN", "W11", "Clip cuối tập: không fade, chữ hay 'to be continued'; cắt cứng giữa sự kiện (ket-tap.md).")
    _secs2, _ = split_sections(text.split("\n"))
    _scan = "\n".join(["\n".join(_secs2.get(k, [])) for k in ("SCENE", "START STATE", "TIMELINE", "SOUND")])
    _first = [ln for ln in text.split("\n") if ln.strip()][:1]
    _scan = (" ".join(_first) + "\n" + _scan).lower()
    _hits = sorted({m.group(0) for pat in KIEM_DUYET for m in re.finditer(pat, _scan)})
    if _hits:
        r.add("WARN", "W03", "Từ khóa nguy cơ kiểm duyệt (giả thuyết, xem references/kiem-duyet.md): " + ", ".join(_hits))
    if re.search(r"\b\d+\s*[- ]?years?[- ]?old\b", low):
        r.add("ERROR", "E04", "Có số tuổi (không ghi tuổi, chỉ nhóm tuổi chung)")

    lines = text.split("\n")
    nonempty = [ln for ln in lines if ln.strip()]
    sections, found = split_sections(lines)
    for h in HEADERS:
        if h not in sections:
            r.add("ERROR", "E05", f"Thiếu khối {h}")
    if "FINAL CHECK" not in sections:
        r.add("ERROR", "E05", "Thiếu dòng FINAL CHECK")

    if len(nonempty) >= 2 and not nonempty[1].startswith("Materials and texture:"):
        r.add("WARN", "W02", "Dòng 'Materials and texture:' chưa nằm ngay sau dòng mở đầu")
    if not nonempty or not nonempty[-1].startswith("Lighting:"):
        r.add("ERROR", "E06", "Dòng cuối cùng phải bắt đầu bằng 'Lighting:'")
    elif lighting is not None and nonempty[-1].strip() != lighting.strip():
        r.add("ERROR", "E07", "Dòng Lighting khác dòng cố định của địa điểm (phải giống hệt từng chữ)")

    first = nonempty[0] if nonempty else ""
    m = re.match(r"^(\d+)-second", first)
    duration = float(m.group(1)) if m else None
    if duration is None:
        r.add("ERROR", "E08", "Dòng mở đầu phải bắt đầu bằng 'N-second ...'")

    tl = "\n".join(sections.get("TIMELINE", []))
    blocks = []
    pat = re.compile(r"^(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)s \|(.*)$", re.M)
    ms = list(pat.finditer(tl))
    for i, mm in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(tl)
        blocks.append((float(mm.group(1)), float(mm.group(2)), mm.group(3).strip(), tl[mm.end():end]))
    if not blocks:
        r.add("ERROR", "E09", "Timeline không có khối nào dạng 'a-bs | ...'")
    else:
        if abs(blocks[0][0]) > 1e-6:
            r.add("ERROR", "E09", f"Khối đầu phải bắt đầu ở 0, đang là {blocks[0][0]}")
        for i in range(len(blocks) - 1):
            if abs(blocks[i][1] - blocks[i + 1][0]) > 1e-6:
                r.add("ERROR", "E09", f"Khối {i + 1} kết thúc {blocks[i][1]} nhưng khối {i + 2} bắt đầu {blocks[i + 1][0]}")
        if duration is not None and abs(blocks[-1][1] - duration) > 1e-6:
            r.add("ERROR", "E09", f"Khối cuối kết thúc {blocks[-1][1]} s, clip dài {duration:g} s")
        if len(blocks) > 5:
            r.add("WARN", "W03", f"{len(blocks)} shot (đang thử tối đa 5)")

        mc = re.search(r"joined by (\w+) hard cuts? at (.*?),? real-time", first)
        if mc:
            times = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", mc.group(2))]
            starts = [b[0] for b in blocks[1:]]
            if sorted(times) != sorted(starts):
                r.add("ERROR", "E10", f"Mốc cắt ở dòng mở đầu {times} khác ranh giới các khối {starts}")
            ms2 = re.search(r"(\w+) shots", first)
            if ms2:
                k = NUMWORDS.get(ms2.group(1).lower(), None)
                if k is None and ms2.group(1).isdigit():
                    k = int(ms2.group(1))
                if k is not None and k != len(blocks):
                    r.add("ERROR", "E10", f"Dòng mở đầu nói {k} shot nhưng timeline có {len(blocks)} khối")
        else:
            r.add("WARN", "W04", "Không đọc được câu 'N shots joined by K hard cuts at ...' ở dòng mở đầu")

        for i, (a, b, head, body) in enumerate(blocks):
            length = b - a
            has_dialogue = re.search(r"\{[^}]+\}", body) is not None
            if length > 0.2:
                if "End state" not in body:
                    r.add("ERROR", "E11", f"Khối {a:g}-{b:g}s thiếu 'End state'")
                elif i < len(blocks) - 1:
                    es = body.split("End state", 1)[1].split("\n", 1)[0]
                    if "in motion" not in es:
                        r.add("WARN", "W05", f"Khối {a:g}-{b:g}s: trạng thái cuối chưa ghi '(in motion)'")
                if length < 1.0:
                    r.add("WARN", "W06", f"Khối {a:g}-{b:g}s ngắn hơn 1 giây")
                if has_dialogue and length < 1.5:
                    r.add("WARN", "W06", f"Khối {a:g}-{b:g}s có thoại nhưng ngắn hơn 1,5 giây")
            sw = [w for w in STOP_WORDS if w in body.lower()]
            if sw:
                r.add("WARN", "W07", f"Khối {a:g}-{b:g}s dùng chữ làm dừng: {sw}")
            cam = re.search(r"Camera:\s*([^\n]*)", head + "\n" + body.split("\n", 1)[0])
            if cam and "drone" not in cam.group(1).lower():
                kinds = {mv for mv in MOVES if mv in cam.group(1).lower()}
                if len(kinds) > 1:
                    r.add("WARN", "W08", f"Khối {a:g}-{b:g}s có hơn một chuyển động máy: {sorted(kinds)}")
            if has_dialogue and "close-up" not in head.lower() and "close-up" not in body.lower()[:200] and "over-the-shoulder" not in head.lower():
                r.add("WARN", "W09", f"Khối {a:g}-{b:g}s có thoại nhưng không phải shot cận mặt (mặc định thoại ở cận mặt)")

    sound = "\n".join(sections.get("SOUND", []))
    for d in re.findall(r"\{[^}]+\}", tl):
        if d not in sound:
            r.add("ERROR", "E12", f"Câu thoại {d} có trong timeline nhưng không có trong SOUND")
    if sections.get("SOUND") and "no background music" not in sound.lower():
        r.add("ERROR", "E13", "SOUND thiếu 'No background music'")

    refs = [ln for ln in sections.get("REFERENCES", []) if re.match(r"^[A-Za-z0-9_]+: ", ln)]
    if len(refs) > 50:
        r.add("WARN", "W10", f"{len(refs)} tham chiếu (giới hạn bạn ghi 50, chưa kiểm chứng)")
    reftext = "\n".join(sections.get("REFERENCES", []))
    if sections.get("REFERENCES"):
        if "never show a reference" not in reftext.lower():
            r.add("WARN", "W11", "REFERENCES thiếu mệnh đề 'never show a reference as a still image'")
        if "take 100%" not in reftext.lower():
            r.add("WARN", "W11", "REFERENCES thiếu dòng 'Take 100% of the architecture ...'")
        if "set by this prompt and not by the" not in reftext.lower():
            r.add("WARN", "W11", "REFERENCES thiếu mệnh đề 'framing ... are set by this prompt and not by the references'")

    if space == "closed":
        scrub2 = low
        for ph in ("no orbit", "no flyby", "never orbits", "the camera never orbits"):
            scrub2 = scrub2.replace(ph, "")
        mo = re.search(r"\b(orbit|orbits|orbiting|flyby|drone)\b", scrub2)
        if mo:
            r.add("ERROR", "E14", f"Có '{mo.group(1)}' trong prompt phòng kín (orbit, flyby, flycam chỉ dùng ở không gian mở)")
    if khung:
        KF.check_shots(text, r.add)  # ver 6: In frame có tay trái phải, bỏ NOT in this shot, thời gian chết
    return r


def print_report(name, r):
    print(f"== {name}")
    for level, code, msg in r.items:
        print(f"  [{level}] {code} {msg}")
    print(f"  => {r.errors()} lỗi")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?")
    p.add_argument("--xlsx")
    p.add_argument("--tab")
    p.add_argument("--space", choices=["closed", "open"], default="closed")
    p.add_argument("--lighting", help="dòng Lighting cố định của địa điểm để so sánh từng chữ")
    p.add_argument("--last-clip", nargs="?", const="close", choices=["close", "wide", "tail"], default=None,
                   help="clip cuối tập. close = kiểu A (tập sau không cần tham chiếu): bỏ W04, kết cận mặt, cắt cứng. "
                        "wide hoặc tail = kiểu B (tập sau cần tham chiếu; tail = kết bằng đuôi tham chiếu): giữ W04, kết góc rộng sau một cận mặt đỉnh cảm xúc, cắt cứng. "
                        "Không ghi giá trị = close. Dùng cùng --clip để chỉ áp cho đúng clip cuối tập.")
    p.add_argument("--clip", help="chỉ kiểm clip này (ví dụ T1C09); nên dùng cùng --last-clip")
    p.add_argument("--at-rule", choices=["none", "references"], default="none",
                   help="luật @ của dự án: none = không @; references = chỉ @ trong khối REFERENCES")
    p.add_argument("--no-khung", action="store_true", help="bỏ kiểm khung hình ver 6 (K01 đến K07): chỉ dùng cho clip cũ viết trước ver 6")
    a = p.parse_args()

    total = 0
    if a.xlsx:
        from openpyxl import load_workbook
        wb = load_workbook(a.xlsx)
        tabs = [a.tab] if a.tab else [n for n in wb.sheetnames if n.startswith("Prompt video")]
        for tn in tabs:
            ws = wb[tn]
            col, rcol = None, None
            for c in range(1, ws.max_column + 1):
                if ws.cell(row=3, column=c).value == "Prompt (EN)":
                    col = c
                if ws.cell(row=3, column=c).value == "Quy tắc":
                    rcol = c
            if col is None:
                print(f"Tab {tn}: không thấy cột 'Prompt (EN)'")
                total += 1
                continue
            for row in range(4, ws.max_row + 1):
                text = ws.cell(row=row, column=col).value
                if a.clip and str(ws.cell(row=row, column=1).value) != a.clip:
                    continue
                if text:
                    legacy = (rcol is None) or not re.match(r"^v[789]", str(ws.cell(row=row, column=rcol).value or "").lower())
                    rep = check(str(text), a.space, a.lighting, a.at_rule, a.last_clip, (not a.no_khung) and not legacy)
                    print_report(f"{tn} / clip {ws.cell(row=row, column=1).value}", rep)
                    total += rep.errors()
    elif a.file:
        with open(a.file, encoding="utf-8") as f:
            text = f.read().rstrip("\n")
        rep = check(text, a.space, a.lighting, a.at_rule, a.last_clip, not a.no_khung)
        print_report(a.file, rep)
        total += rep.errors()
    else:
        p.error("cần file prompt hoặc --xlsx")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
