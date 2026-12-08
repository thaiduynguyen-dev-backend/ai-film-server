#!/usr/bin/env python3
"""Kiểm prompt video Seedance theo các quy tắc đã chốt của skill dung-phim-seedance (ver 17: chỉ ERROR hoặc ĐẠT, không còn cảnh báo).

Dùng:
  python kiem_prompt.py prompt.txt [--space closed|open] [--lighting "Lighting: ..."] [--at-rule references|none] [--last-clip none] [--clip T1C09]
  python kiem_prompt.py --xlsx phim_v2.xlsx [--tab "Prompt video T1"] [--space closed|open]

Thoát mã 1 nếu có ERROR. Mã: E01 độ dài (trên 14.500 ký tự là lỗi, giới hạn cứng 15.000), E02 từ cấm, E03 E04 luật @, E05 thiếu khối,
E06 E07 dòng Lighting, E08 E09 E10 dòng mở đầu và timeline, E11 thiếu End state, E12 thoại không có trong SOUND, E13 No background music,
E14 orbit trong phòng kín, E15 thiếu đuôi tham chiếu (bỏ bằng --last-clip none), E16 shot 0 hoặc khung đóng băng, E17 thiếu In frame,
E18 còn tọa độ camera hoặc ống kính trong shot, E19 dòng Materials sai chỗ, E20 End state thiếu "(in motion)", E21 (ver 23: đã gộp vào N03 của kiem_nhip.py),
E22 hơn một chuyển động máy trong một khối, E23 quá 50 tham chiếu, E24 REFERENCES thiếu mệnh đề bắt buộc, E25 không đọc được dòng "N shots joined by", E26 (ver 23, chỉ khi chạy --xlsx) file có Sổ bối cảnh mà prompt thiếu khối LAYOUT LOCK, E27 (ver 24) clip có sự kiện cửa mà thiếu @ảnh phía sau cửa hoặc câu 'Beyond the open door'.
Cộng với K00 đến K19 trong kiem_khung.py (tay trái phải, thời gian chết, hướng máy, đuôi, cùng ô, tọa độ).
Từ khóa nguy cơ bị nền tảng chặn không còn là mức kiểm: in thành dòng dữ liệu "Rủi ro từ khóa" để ghi vào cột Mức rủi ro.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import kiem_khung as KF
import argparse
import re
import sys

LIMIT, TARGET = 15000, 14500
try:
    import json as _json
    MAX_REFS = int(_json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets", "nguong.json"), encoding="utf-8")).get("tham_chieu_toi_da", 50))
except Exception:
    MAX_REFS = 50
BANNED = ["4k", "8k", "ultra hd", "ultra sharp", "masterpiece", "best quality", "extremely detailed",
          "extreme detail", "hyperrealistic", "high resolution", "high quality", "siêu nét", "chất lượng cao",
          "cực kỳ chi tiết", "chi tiết cực độ", "siêu thực", "độ phân giải cao"]
HEADERS = ["REFERENCES", "CAST RULES", "SCENE", "SPATIAL LOCK", "START STATE", "CAMERA", "HARD RULES",
           "TIMELINE", "SOUND", "NEGATIVES"]
MOVES = ["push-in", "pull-out", "truck", "pan", "tilt", "tracking", "follow", "pedestal", "crane", "zoom",
         "orbit", "dolly"]
# Từ khóa nguy cơ kiểm duyệt: GIẢ THUYẾT từ dữ liệu ít, chỉ ghi vào cột Mức rủi ro. Cập nhật theo references/kiem-duyet.md.
KIEM_DUYET = [r"pull the plug", r"unplug", r"life support", r"\bkill\w*", r"\bstab\w*", r"\bhurl\w*", r"\bslap\w*",
              r"\bstrangl\w*", r"\bchok\w*", r"\bpunch\w*", r"\bthreat\w*", r"\bforce[sd]?\b (?:her|him|them)",
              r"\bshatter\w*", r"\bsmash\w*", r"\bhell\b", r"\bbeat(?:s|ing)? (?:her|him|them)"]
NUMWORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}


class Report:
    def __init__(self):
        self.items = []
        self.risk = []
        self.chars = 0

    def add(self, level, code, msg):
        assert level == "ERROR", "ver 17: chỉ có ERROR"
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


def check(text, space="closed", lighting=None, at_rule="references", last_clip=None):
    r = Report()
    n = len(text)
    r.chars = n
    if n > TARGET:
        r.add("ERROR", "E01", f"Dài {n:,} ký tự, vượt {TARGET:,} (giới hạn cứng {LIMIT:,}; trên {TARGET:,} thì dòng Lighting cuối dễ bị cắt). Rút khối lặp, bớt ảnh địa điểm, hoặc tách clip.")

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
            r.add("ERROR", "E03", "Có '@' ngoài khối REFERENCES (luật ver 16: @ chỉ nằm trong khối REFERENCES)")
        for _ln in _ref.split("\n"):
            if re.match(r"^[A-Za-z][A-Za-z0-9]*: ", _ln.strip()) and not _ln.strip().startswith(("Take ", "Framing")):
                r.add("ERROR", "E04", f"Dòng REFERENCES thiếu '@' trước tên asset (ver 16: mọi tham chiếu phải có @): {_ln.strip()[:50]}")
    elif "@" in text:
        r.add("ERROR", "E03", "Có ký tự '@' (đang chạy --at-rule none dành cho clip cũ)")
    _secs3, _ = split_sections(text.split("\n"))
    _heads = [ln for ln in _secs3.get("TIMELINE", []) if re.match(r"^\d+(?:\.\d+)?-\d+(?:\.\d+)?s \|", ln.strip())]
    _shots_w04, _ = KF.parse_shots(text)
    if _heads and _shots_w04 and not _shots_w04[-1].get("tail") and last_clip != "none":
        r.add("ERROR", "E15", "Clip không kết bằng **đuôi tham chiếu** 1 giây (shot reference tail wide, tĩnh, không thoại, đủ người và vật clip sau cần, bị cắt ở hậu kỳ). Ver 14: mọi clip có clip sau cùng cảnh đều kết bằng đuôi, kể cả clip cuối tập khi tập sau mở liền cùng cảnh. Bỏ qua bằng --last-clip none nếu clip sau đổi địa điểm hoặc thời điểm, hoặc đây là clip cuối phim.")
    elif _heads and not _shots_w04 and last_clip != "none":
        r.add("ERROR", "E15", "Không đọc được shot cuối để kiểm đuôi tham chiếu.")
    if re.search(r"(?i)\bshot 0\b|first 0\.1 s|nothing moves", text):
        r.add("ERROR", "E16", "Có shot 0 hoặc khung đóng băng. Quy tắc liền mạch: không shot 0; clip sau mở bằng trạm và cỡ cảnh khác khung cuối clip trước, ở thời điểm ngay sau khung đó (khung-prompt-video.md mục 5).")
    _spat = "\n".join(_secs3.get("SPATIAL LOCK", []))
    _missing = [m.group(1) for ln in _spat.split("\n") for m in [re.match(r"^Shot (\d+) \(", ln)] if m and "In frame:" not in ln]
    if _missing:
        r.add("ERROR", "E17", "Shot " + ", ".join(_missing) + " chưa có 'In frame:' (liệt kê mọi thứ trong khung và trạng thái của chúng).")
    _bad = [m.group(1) for ln in _spat.split("\n") for m in [re.match(r"^Shot (\d+) \(", ln)] if m and re.search(r"(?i)camera at \(|looking (?:north|south|east|west)|height \d|\d+ mm", re.sub(r"View: camera on[^.]*\.", "", ln))]
    if _bad:
        r.add("ERROR", "E18", "Shot " + ", ".join(_bad) + " còn tọa độ camera, hướng nhìn hoặc ống kính; chỉ ghi shot dùng ảnh địa điểm nào (camera.md mục 8).")
    _secs2, _ = split_sections(text.split("\n"))
    _scan = "\n".join(["\n".join(_secs2.get(k, [])) for k in ("SCENE", "START STATE", "TIMELINE", "SOUND")])
    _first = [ln for ln in text.split("\n") if ln.strip()][:1]
    _scan = (" ".join(_first) + "\n" + _scan).lower()
    _hits = sorted({m.group(0) for pat in KIEM_DUYET for m in re.finditer(pat, _scan)})
    if _hits:
        r.risk = _hits  # dữ liệu cho cột Mức rủi ro, không phải mức kiểm (xem references/kiem-duyet.md)

    lines = text.split("\n")
    nonempty = [ln for ln in lines if ln.strip()]
    sections, found = split_sections(lines)
    for h in HEADERS:
        if h not in sections:
            r.add("ERROR", "E05", f"Thiếu khối {h}")
    if "FINAL CHECK" not in sections:
        r.add("ERROR", "E05", "Thiếu dòng FINAL CHECK")

    if len(nonempty) >= 2 and not nonempty[1].startswith("Materials and texture:"):
        r.add("ERROR", "E19", "Dòng 'Materials and texture:' chưa nằm ngay sau dòng mở đầu")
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
            r.add("ERROR", "E25", "Không đọc được câu 'N shots joined by K hard cuts at ...' ở dòng mở đầu")

        for i, (a, b, head, body) in enumerate(blocks):
            length = b - a
            has_dialogue = re.search(r"\{[^}]+\}", body) is not None
            if length > 0.2:
                if "End state" not in body:
                    r.add("ERROR", "E11", f"Khối {a:g}-{b:g}s thiếu 'End state'")
                elif i < len(blocks) - 1:
                    es = body.split("End state", 1)[1].split("\n", 1)[0]
                    if "in motion" not in es:
                        r.add("ERROR", "E20", f"Khối {a:g}-{b:g}s: trạng thái cuối chưa ghi '(in motion)'")
                # ver 23: E21 (khối thoại đủ dài) gộp vào N03 của kiem_nhip.py (từ ÷ 4,0 giây, ngưỡng trong assets/nguong.json)
            cam = re.search(r"Camera:\s*([^\n]*)", head + "\n" + body.split("\n", 1)[0])
            if cam and "drone" not in cam.group(1).lower():
                kinds = {mv for mv in MOVES if mv in cam.group(1).lower()}
                if len(kinds) > 1:
                    r.add("ERROR", "E22", f"Khối {a:g}-{b:g}s có hơn một chuyển động máy: {sorted(kinds)}")

    sound = "\n".join(sections.get("SOUND", []))
    for d in re.findall(r"\{[^}]+\}", tl):
        if d not in sound:
            r.add("ERROR", "E12", f"Câu thoại {d} có trong timeline nhưng không có trong SOUND")
    if sections.get("SOUND") and "no background music" not in sound.lower():
        r.add("ERROR", "E13", "SOUND thiếu 'No background music'")

    refs = [ln for ln in sections.get("REFERENCES", []) if re.match(r"^[A-Za-z0-9_]+: ", ln)]
    if len(refs) > MAX_REFS:
        r.add("ERROR", "E23", f"{len(refs)} tham chiếu (giới hạn bạn ghi {MAX_REFS}, chưa kiểm chứng; chỉnh ở assets/nguong.json)")
    reftext = "\n".join(sections.get("REFERENCES", []))
    if sections.get("REFERENCES"):
        if "never show a reference" not in reftext.lower():
            r.add("ERROR", "E24", "REFERENCES thiếu mệnh đề 'never show a reference as a still image'")
        if "take 100%" not in reftext.lower():
            r.add("ERROR", "E24", "REFERENCES thiếu dòng 'Take 100% of the architecture ...'")
        if "set by this prompt and not by the" not in reftext.lower():
            r.add("ERROR", "E24", "REFERENCES thiếu mệnh đề 'framing ... are set by this prompt and not by the references'")

    if space == "closed":
        scrub2 = low
        for ph in ("no orbit", "no flyby", "never orbits", "the camera never orbits"):
            scrub2 = scrub2.replace(ph, "")
        mo = re.search(r"\b(orbit|orbits|orbiting|flyby|drone)\b", scrub2)
        if mo:
            r.add("ERROR", "E14", f"Có '{mo.group(1)}' trong prompt phòng kín (orbit, flyby, flycam chỉ dùng ở không gian mở)")
    KF.check_shots(text, r.add)
    return r


def print_report(name, r):
    print(f"== {name}")
    for level, code, msg in r.items:
        print(f"  [{level}] {code} {msg}")
    if r.risk:
        print(f"  Rủi ro từ khóa (ghi vào cột Mức rủi ro, không phải lỗi): {', '.join(r.risk)}")
    print(f"  => {'ĐẠT' if not r.errors() else str(r.errors()) + ' lỗi'} ({r.chars:,} ký tự)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?")
    p.add_argument("--xlsx")
    p.add_argument("--tab")
    p.add_argument("--space", choices=["closed", "open"], default="closed")
    p.add_argument("--lighting", help="dòng Lighting cố định của địa điểm để so sánh từng chữ")
    p.add_argument("--last-clip", nargs="?", const="none", choices=["none"], default=None,
                   help="ver 14: mọi clip có clip sau cùng cảnh đều kết bằng đuôi tham chiếu (E15). "
                        "--last-clip none = clip này không cần đuôi (clip sau đổi địa điểm hoặc thời điểm, hoặc clip cuối phim). "
                        "Dùng cùng --clip để chỉ áp cho đúng clip đó.")
    p.add_argument("--ghi-rui-ro", action="store_true", help="(ver 23, với --xlsx) ghi 'Rủi ro từ khóa: ...' vào cột Rủi ro còn mở của clip rồi lưu file")
    p.add_argument("--clip", help="chỉ kiểm clip này (ví dụ T1C09); nên dùng cùng --last-clip")
    p.add_argument("--at-rule", choices=["none", "references"], default="references",
                   help="luật @ (ver 16): references (mặc định) = mọi dòng tham chiếu trong khối REFERENCES phải có @, ngoài khối không @; none = không @ (chỉ cho clip cũ)")
    a = p.parse_args()

    total = 0
    if a.xlsx:
        from openpyxl import load_workbook
        wb = load_workbook(a.xlsx)
        tabs = [a.tab] if a.tab else [n for n in wb.sheetnames if n.startswith("Prompt video")]
        has_bocanh = "Sổ bối cảnh" in wb.sheetnames and wb["Sổ bối cảnh"].max_row >= 4
        import bo_canh_lib as _L
        DOORS, DOBJ = (_L.door_events(wb), _L.door_objects(wb)) if has_bocanh else ({}, {})
        _SP = _L.specs(wb)
        dirty = False
        for tn in tabs:
            ws = wb[tn]
            col = None
            for c in range(1, ws.max_column + 1):
                if ws.cell(row=3, column=c).value == "Prompt (EN)":
                    col = c
            if col is None:
                print(f"Tab {tn}: không thấy cột 'Prompt (EN)'")
                total += 1
                continue
            for row in range(4, ws.max_row + 1):
                text = ws.cell(row=row, column=col).value
                if a.clip and str(ws.cell(row=row, column=1).value) != a.clip:
                    continue
                if text:
                    rep = check(str(text), a.space, a.lighting, a.at_rule, a.last_clip)
                    if has_bocanh and "LAYOUT LOCK" not in str(text):
                        rep.add("ERROR", "E26", "file có Sổ bối cảnh nhưng prompt thiếu khối LAYOUT LOCK (sinh bằng sinh_prompt.py với bien_the; luật 19)")
                    if has_bocanh:   # ver 24 E27: clip có cửa mở/người qua cửa phải kèm ảnh phía sau cửa và câu khóa
                        cid_ = str(ws.cell(row=row, column=1).value)
                        for d in ([] if _SP.get(cid_, {}).get('frozen') else sorted(DOORS.get(cid_, ()))):
                            img = DOBJ[d].get("anh_sau_cua")
                            if img and ("@" + img) not in str(text):
                                rep.add("ERROR", "E27", f"clip có sự kiện cửa {d} nhưng REFERENCES thiếu @{img} (ảnh phía sau cửa)")
                            if img and ("Beyond the open" not in str(text) or img not in str(text).split("Beyond the open", 1)[-1]):
                                rep.add("ERROR", "E27", f"clip có sự kiện cửa {d} nhưng thiếu câu LAYOUT LOCK (Beyond the open <cửa>: exactly as in the reference {img})")
                    print_report(f"{tn} / clip {ws.cell(row=row, column=1).value}", rep)
                    total += rep.errors()
                    if a.ghi_rui_ro and rep.risk:
                        rc = next((c for c in range(1, ws.max_column + 1) if ws.cell(3, c).value in ("Rủi ro còn mở", "Mức rủi ro")), None)
                        if rc:
                            old = str(ws.cell(row, rc).value or "")
                            tag = "Rủi ro từ khóa: " + ", ".join(rep.risk)
                            if tag not in old:
                                ws.cell(row, rc).value = (old + "\n" if old else "") + tag
                                dirty = True
        if a.ghi_rui_ro and dirty:
            wb.save(a.xlsx)
            print("Đã ghi Rủi ro từ khóa vào xlsx")
    elif a.file:
        with open(a.file, encoding="utf-8") as f:
            text = f.read().rstrip("\n")
        rep = check(text, a.space, a.lighting, a.at_rule, a.last_clip)
        print_report(a.file, rep)
        total += rep.errors()
    else:
        p.error("cần file prompt hoặc --xlsx")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
