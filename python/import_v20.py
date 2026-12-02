# -*- coding: utf-8 -*-
"""Cầu nối cho skill dựng phim ver 20 (một skill duy nhất, kịch bản đến từ phần mềm khác).

Đọc file xlsx do skill ver 20 ghi và trả JSON cùng hình dạng với import_tap.py để giao diện dùng chung:
  - Kịch bản tách (tab ẩn)  -> beats (mỗi cảnh một beat), characters, scenes
  - Prompt video T{N}       -> prompts, clips (đọc lại bằng chính kiem_prompt.split_sections của skill)
  - Ảnh/Voice tham chiếu    -> imagePlans, voicePlans, assets
  - Báo cáo đầu vào         -> questions (mục CẦN XÁC NHẬN)
  - Kiểm: chạy kiem_prompt.py của skill, chỉ có ERROR hoặc ĐẠT (không còn W).

Được import_tap.py gọi khi thư mục skill có scripts/doc_kich_ban.py.
"""
import json
import os
import re
import subprocess
import sys


def fail(msg, code=2):
    sys.stdout.write(json.dumps({"error": msg}, ensure_ascii=False))
    sys.exit(code)


def _cells(row):
    return ["" if v is None else str(v).strip() for v in row]


def read_parsed(wb):
    """Tab 'Kịch bản tách': Tập, Cảnh, Mã dòng, Loại, Người nói, Kênh, Cách nói, Nội dung, Nối tiếp."""
    if "Kịch bản tách" not in wb.sheetnames:
        return []
    rows, hdr = [], None
    for r in wb["Kịch bản tách"].iter_rows(values_only=True):
        c = _cells(r)
        if c and c[0] == "Tập":
            hdr = c
            continue
        if hdr and c and c[0].isdigit():
            rows.append(dict(zip(hdr, c)))
    return rows


def episodes_of(wb, parsed):
    eps = set()
    for s in wb.sheetnames:
        m = re.fullmatch(r"Prompt video T(\d+)", s)
        if m:
            eps.add(int(m.group(1)))
    for r in parsed:
        eps.add(int(r["Tập"]))
    return sorted(eps)


def build_beats(parsed, tap):
    """Mỗi cảnh của tập là một beat: gộp hành động, thoại (người nói, kênh, nguyên văn)."""
    beats, order = {}, []
    for r in parsed:
        if int(r["Tập"]) != tap:
            continue
        sc = r["Cảnh"]
        if sc not in beats:
            beats[sc] = {"id": sc, "scene": sc, "text": "", "dialogs": [], "contact": False, "enter": [], "exit": [], "clip": "", "_h": ""}
            order.append(sc)
        b, kind = beats[sc], r["Loại"]
        if kind == "Cảnh":
            b["_h"] = r["Nội dung"]
        elif kind == "Hành động":
            b["text"] = (b["text"] + " " + r["Nội dung"]).strip()
        elif kind == "Thoại":
            flag = r.get("Kênh") or None
            b["dialogs"].append({"speaker": r["Người nói"], "code": r["Mã dòng"], "flag": flag, "quote": r["Nội dung"]})
        elif kind == "Chữ":
            b["text"] = (b["text"] + " [Chữ] " + r["Nội dung"]).strip()
    return [beats[k] for k in order], {k: beats[k]["_h"] for k in order}


def read_prompts(wb, tap, KP):
    name = f"Prompt video T{tap}"
    if name not in wb.sheetnames:
        return []
    ws = wb[name]
    head = {}
    for c in ws[3]:
        if c.value:
            head[str(c.value).strip()] = c.column - 1

    def col(row, *names):
        for n in names:
            for h, i in head.items():
                if h.startswith(n):
                    v = row[i] if i < len(row) else None
                    return "" if v is None else str(v).strip()
        return ""

    def num(x):
        try:
            return float(str(x).replace(",", "."))
        except Exception:  # noqa: BLE001
            return 0

    def csv(x):
        return [y.strip() for y in x.split(",") if y.strip()]

    out = []
    for row in ws.iter_rows(min_row=4, values_only=True):
        clip = col(row, "Clip")
        if not re.fullmatch(r"T\d+C\d+", clip):
            continue
        prompt = col(row, "Prompt (EN)")
        shots = []
        for ln in col(row, "Shot list").split("\n"):
            parts = [x.strip() for x in ln.split("|")]
            if len(parts) >= 3 and re.fullmatch(r"S\d+", parts[0]):
                shots.append({"id": parts[0], "time": parts[1], "frame": parts[2],
                              "station": parts[3] if len(parts) > 3 else "", "move": parts[4] if len(parts) > 4 else ""})
        first = col(row, "Ảnh đầu")
        out.append({
            "clip": clip, "scene": col(row, "Cảnh"), "seconds": num(col(row, "Thời lượng")),
            "shotCount": int(num(col(row, "Số shot"))), "refs": csv(col(row, "Tham chiếu")), "audio": csv(col(row, "Audio")),
            "firstFrame": "" if first.lower() in ("không", "khong", "none") else first,
            "shots": shots, "prompt": prompt, "chars": len(prompt), "blocks": split_blocks(prompt, KP) if prompt else {},
            "dialogue": col(row, "Thoại"), "startState": col(row, "Trạng thái đầu"), "endState": col(row, "Trạng thái cuối"),
            "review": col(row, "Phản biện"), "warning": col(row, "Rủi ro còn mở", "Cảnh báo"), "risk": col(row, "Mức rủi ro"),
            "rule": col(row, "Quy tắc"),
        })
    return out


def split_blocks(text, KP):
    """Tách prompt thành các khối tool hiển thị. ver 20 thêm ON-SCREEN TEXT và LAYOUT LOCK."""
    lines = text.replace("\r\n", "\n").split("\n")
    sec, _ = KP.split_sections(lines)
    first = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if any(s == h or s.startswith(h + " (") for h in KP.HEADERS):
            first = i
            break
    blocks = {"Materials": "\n".join(lines[: first if first is not None else len(lines)]).strip()}
    for h in KP.HEADERS:
        if h in ("NEGATIVES",):
            continue
        if h in sec:
            blocks[h] = "\n".join(sec[h]).strip()
    final_line = next((ln for ln in lines if ln.strip().startswith("FINAL CHECK:")), "")
    parts = [x for x in ("\n".join(sec.get("NEGATIVES", [])).strip(), final_line.strip()) if x]
    if parts:
        blocks["NEGATIVES + FINAL CHECK"] = "\n".join(parts)
    idx = next((i for i, ln in enumerate(lines) if ln.strip().startswith("Lighting:")), None)
    if idx is not None:
        blocks["Lighting"] = "\n".join(lines[idx:]).strip()
    return blocks


def read_plans(wb):
    imgs, voices = [], []
    if "Ảnh tham chiếu" in wb.sheetnames:
        hdr = None
        for row in wb["Ảnh tham chiếu"].iter_rows(values_only=True):
            c = _cells(row)
            if c and c[0] == "STT":
                hdr = c
                continue
            if hdr and len(c) > 2 and c[2]:
                d = dict(zip(hdr, c))
                imgs.append({"type": d.get("Loại", ""), "name": d.get("Tên asset", ""), "usedFor": d.get("Đính kèm khi tạo", ""),
                             "prompt": d.get("Prompt ảnh (EN)", ""), "ratio": d.get("Tỉ lệ", ""), "status": d.get("Trạng thái", "")})
    if "Voice tham chiếu" in wb.sheetnames:
        hdr = None
        for row in wb["Voice tham chiếu"].iter_rows(values_only=True):
            c = _cells(row)
            if c and c[0] == "Tên audio":
                hdr = c
                continue
            if hdr and c and c[0]:
                d = dict(zip(hdr, c))
                voices.append({"name": d.get("Tên audio", ""), "who": d.get("Nhân vật", ""),
                               "desc": next((v for k, v in d.items() if k.startswith("Mô tả giọng")), ""),
                               "sample": d.get("Câu thoại mẫu (EN)", ""), "state": d.get("Trạng thái", "")})
    return imgs, voices


def read_questions(wb):
    """Tab 'Báo cáo đầu vào': STT, Loại, Nội dung cần xác nhận, Mặc định đề xuất, Trả lời, Trạng thái."""
    if "Báo cáo đầu vào" not in wb.sheetnames:
        return []
    qs, hdr = [], None
    for row in wb["Báo cáo đầu vào"].iter_rows(values_only=True):
        c = _cells(row)
        if c and c[0] == "STT":
            hdr = c
            continue
        if hdr and c and c[0].isdigit():
            d = dict(zip(hdr, c))
            q = d.get("Nội dung cần xác nhận", "")
            dflt = d.get("Mặc định đề xuất", "")
            qs.append({"id": int(c[0]), "q": f"[{d.get('Loại', '')}] {q}" + (f" (Mặc định: {dflt})" if dflt else "")})
    return qs


ISSUE = re.compile(r"^\s*\[ERROR\]\s+(\S+)\s+(.*?):\s+(.*)$|^\s*\[ERROR\]\s+(\S+)\s+(.*)$")


def run_check(skill_dir, xlsx, tab):
    """Chạy kiem_prompt.py của skill trên một tab, trả danh sách lỗi (chỉ ERROR)."""
    script = os.path.join(skill_dir, "scripts", "kiem_prompt.py")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, script, "--xlsx", xlsx, "--tab", tab], capture_output=True, text=True, encoding="utf-8", env=env, timeout=50)
    items, clip = [], ""
    for ln in (r.stdout or "").splitlines():
        m = re.match(r"==\s+.*?/\s+clip\s+(\S+)", ln)
        if m:
            clip = m.group(1)
            continue
        m = re.match(r"\s*\[ERROR\]\s+(\S+)\s+(.*)$", ln)
        if m:
            code, rest = m.group(1), m.group(2)
            where, _, msg = rest.partition(": ")
            if not msg:
                where, msg = clip, rest
            else:
                where = f"{clip} {where}".strip()
            items.append({"level": "E", "code": code, "where": where, "msg": msg})
    if not items and r.returncode not in (0, 1):
        items.append({"level": "E", "code": "E00", "where": "kiểm", "msg": f"Không chạy được bộ kiểm: {(r.stderr or '').strip().splitlines()[-1:] or r.returncode}"})
    return items


def run(a):
    skills = os.path.abspath(a.skills)
    sd = os.path.join(skills, "scripts")
    sys.path.insert(0, sd)
    if not a.xlsx:
        fail("Skill ver 20 nhập từ file xlsx do skill xuất. Dán văn bản hoặc .md KB-TAP chỉ dùng cho skill ver 9.")
    try:
        import kiem_prompt as KP
        from openpyxl import load_workbook
    except Exception as e:  # noqa: BLE001
        fail(f"Không nạp được script của skill: {e}")

    wb = load_workbook(a.xlsx, data_only=True)
    if "Kịch bản tách" not in wb.sheetnames and any(re.fullmatch(r"Kịch bản T\d+", n) for n in wb.sheetnames):
        fail("File này do skill ver 9 tạo (có tab 'Kịch bản T{N}', không có 'Kịch bản tách'). Chọn skill ver 9 ở ô 'Skill dựng phim', hoặc nhập file do skill ver 20 xuất.")
    parsed = read_parsed(wb)
    taps = episodes_of(wb, parsed)
    if not taps:
        fail("File xlsx không có tab 'Prompt video T{N}' hoặc 'Kịch bản tách'. Chạy skill dựng phim ver 20 để ra file này.")
    tap = a.tap if a.tap in taps else taps[-1]

    beats, heads = build_beats(parsed, tap)
    prompts = read_prompts(wb, tap, KP)
    imgs, voices = read_plans(wb)
    questions = read_questions(wb)

    # gán clip cho beat (cảnh) theo cột Cảnh của tab prompt, ví dụ T1-C1 hay T1-1
    norm = lambda s: re.sub(r"[^0-9]", "", s.split("-", 1)[-1]) if s else ""  # noqa: E731
    for b in beats:
        for p in prompts:
            if p["scene"] and (p["scene"] == b["scene"] or norm(p["scene"]) == norm(b["scene"])):
                b["clip"] = p["clip"]
                break
        b.pop("_h", None)

    chars = []
    for r in parsed:
        n = r.get("Người nói", "")
        if int(r["Tập"]) == tap and n and n not in chars:
            chars.append(n)

    items = run_check(os.path.abspath(a.skills), a.xlsx, f"Prompt video T{tap}") if prompts else []
    ver = (re.search(r"ver-(\d+)", skills.replace("\\", "/")) or [None, ""])[1]
    title = next((h for h in heads.values() if h), f"Tập {tap}")

    out = {
        "source": "xlsx", "tap": tap, "title": f"Tập {tap}", "taps": taps, "language": "EN", "level": "",
        "meta": {"skill": f"ver {ver}", "cảnh": title}, "characters": chars, "init": {}, "scenes": [b["scene"] for b in beats],
        "kieu_ket": "", "kieu_ket_ly_do": "", "beats": beats,
        "clips": [{"clip": p["clip"], "beats": [b["id"] for b in beats if b["clip"] == p["clip"]], "seconds": p["seconds"], "shots": p["shotCount"]} for p in prompts],
        "assets": [{"name": i["name"], "type": i["type"]} for i in imgs],
        "questions": questions,
        "check": {"errors": len(items), "warnings": 0, "items": items},
        "estimate": {}, "toolSkill": ver, "fileSkill": ver, "fileCheck": "",
        "prompts": prompts, "imagePlans": imgs, "voicePlans": voices,
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
