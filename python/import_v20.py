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


# File xuất bởi bản skill tiếng Anh (ví dụ v43) dùng tên tab và tên cột tiếng Anh: đổi về tên tiếng Việt để dùng chung một đường đọc.
EN_HEAD = {"Ep": "Tập", "Scene": "Cảnh", "Line code": "Mã dòng", "Type": "Loại", "Speaker": "Người nói", "Channel": "Kênh",
           "Delivery": "Cách nói", "Content": "Nội dung", "Continuation": "Nối tiếp"}
EN_KIND = {"Scene": "Cảnh", "Action": "Hành động", "Dialogue": "Thoại", "On-screen text": "Chữ"}
EN_TYPE = {"Character": "Nhân vật", "Prop": "Đạo cụ", "Document": "Đạo cụ", "Location": "Địa điểm"}
EN_RISK = {"Low": "Thấp", "Medium": "Trung bình", "High": "Cao"}


def sheet_of(wb, *names):
    for n in names:
        if n in wb.sheetnames:
            return n
    return None


def read_parsed(wb):
    """Tab 'Kịch bản tách': Tập, Cảnh, Mã dòng, Loại, Người nói, Kênh, Cách nói, Nội dung, Nối tiếp."""
    sn = sheet_of(wb, "Kịch bản tách", "Parsed script")
    if not sn:
        return []
    rows, hdr = [], None
    for r in wb[sn].iter_rows(values_only=True):
        c = _cells(r)
        if c and c[0] in ("Tập", "Ep"):
            hdr = [EN_HEAD.get(h, h) for h in c]
            continue
        if hdr and c and c[0].isdigit():
            d = dict(zip(hdr, c))
            d["Loại"] = EN_KIND.get(d.get("Loại", ""), d.get("Loại", ""))
            rows.append(d)
    return rows


def episodes_of(wb, parsed):
    eps = set()
    for s in wb.sheetnames:
        m = re.fullmatch(r"(?:Prompt video|Video prompt) T(\d+)", s)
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
    name = sheet_of(wb, f"Prompt video T{tap}", f"Video prompt T{tap}")
    if not name:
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
        first = col(row, "Ảnh đầu", "First image")
        out.append({
            "clip": clip, "scene": col(row, "Cảnh", "Scene"), "seconds": num(col(row, "Thời lượng", "Duration")),
            "shotCount": int(num(col(row, "Số shot", "Shots"))), "refs": csv(col(row, "Tham chiếu", "Attached references")),
            "audio": csv(col(row, "Audio", "Attached audio")),
            "firstFrame": "" if re.match(r"(không|khong|none)\b", first.lower()) else first,
            "shots": shots, "prompt": prompt, "chars": len(prompt), "blocks": split_blocks(prompt, KP) if prompt else {},
            "dialogue": col(row, "Thoại", "Dialogue"), "startState": col(row, "Trạng thái đầu", "Clip start state"),
            "endState": col(row, "Trạng thái cuối", "Clip end state"),
            "review": col(row, "Phản biện", "Critique"), "warning": col(row, "Rủi ro còn mở", "Cảnh báo", "Open risk"),
            "risk": EN_RISK.get(col(row, "Mức rủi ro", "Risk level"), col(row, "Mức rủi ro", "Risk level")),
            "rule": col(row, "Quy tắc", "Rule"),
        })
    return out


def split_blocks(text, KP=None):
    """Tách prompt ver 35 (mẫu vàng) thành các khối theo tiêu đề 【...】: Generation Goal, Reference Asset Roles,
    Subjects and Relationships, Event Script, Sound, Maintain Consistency."""
    blocks, cur = {}, None
    for ln in text.replace("\r\n", "\n").split("\n"):
        m = re.fullmatch(r"\s*【(.+?)】\s*", ln)
        if m:
            cur = m.group(1).strip()
            blocks[cur] = []
        elif cur is not None:
            blocks[cur].append(ln)
    return {k: "\n".join(v).strip() for k, v in blocks.items()}


def read_plans(wb):
    imgs, voices = [], []
    sn = sheet_of(wb, "Ảnh tham chiếu", "Images")
    if sn:
        hdr = None
        for row in wb[sn].iter_rows(values_only=True):
            c = _cells(row)
            if c and c[0] == "STT":
                hdr = c
                continue
            if hdr and len(c) > 2 and c[2]:
                d = dict(zip(hdr, c))
                st = d.get("Trạng thái", d.get("Status", ""))
                if st.lower() in ("not used", "không dùng"):
                    continue
                t = d.get("Loại", d.get("Type", ""))
                imgs.append({"type": EN_TYPE.get(t, t), "name": d.get("Tên asset", d.get("Asset name", "")),
                             "usedFor": d.get("Đính kèm khi tạo", d.get("Attach when creating", "")),
                             "prompt": d.get("Prompt ảnh (EN)", d.get("Image prompt (EN)", "")), "ratio": d.get("Tỉ lệ", d.get("Ratio", "")), "status": st})
    sn = sheet_of(wb, "Voice tham chiếu", "Voices")
    if sn:
        hdr = None
        for row in wb[sn].iter_rows(values_only=True):
            c = _cells(row)
            if c and c[0] in ("Tên audio", "Audio name"):
                hdr = c
                continue
            if hdr and c and c[0]:
                d = dict(zip(hdr, c))
                voices.append({"name": d.get("Tên audio", d.get("Audio name", "")), "who": d.get("Nhân vật", d.get("Character", "")),
                               "desc": next((v for k, v in d.items() if k.startswith(("Mô tả giọng", "Voice description"))), ""),
                               "sample": d.get("Câu thoại mẫu (EN)", d.get("Sample line (EN)", "")), "state": d.get("Trạng thái", d.get("Status", ""))})
    return imgs, voices


def read_questions(wb):
    """Tab 'Báo cáo đầu vào': STT, Loại, Nội dung cần xác nhận, Mặc định đề xuất, Trả lời, Trạng thái."""
    sn = sheet_of(wb, "Báo cáo đầu vào", "Input report")
    if not sn:
        return []
    qs, hdr = [], None
    for row in wb[sn].iter_rows(values_only=True):
        c = _cells(row)
        if c and c[0] == "STT":
            hdr = c
            continue
        if hdr and c and c[0].isdigit():
            d = dict(zip(hdr, c))
            if d.get("Status", "").lower() == "answered":
                continue  # bản tiếng Anh: câu đã trả lời thì không đưa vào danh sách cần xác nhận
            q = d.get("Nội dung cần xác nhận", d.get("To confirm", ""))
            dflt = d.get("Mặc định đề xuất", d.get("Proposed default", ""))
            qs.append({"id": int(c[0]), "q": f"[{d.get('Loại', d.get('Type', ''))}] {q}" + (f" (Mặc định: {dflt})" if dflt else "")})
    return qs


ISSUE = re.compile(r"^\s*\[ERROR\]\s+(\S+)\s+(.*?):\s+(.*)$|^\s*\[ERROR\]\s+(\S+)\s+(.*)$")


def run_check(skill_dir, prompts):
    """Chạy kiem_mau_vang.py của skill (bộ kiểm prompt ver 35, M01 đến M19) trên từng prompt, trả danh sách lỗi."""
    script = os.path.join(skill_dir, "scripts", "kiem_mau_vang.py")
    if not os.path.exists(script):
        return []
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    items = []
    import tempfile
    for p in prompts:
        if not p.get("prompt"):
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(p["prompt"])
            path = f.name
        try:
            args = [sys.executable, script, path]
            if p.get("seconds"):
                args += ["--total", str(p["seconds"])]
            r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", env=env, timeout=20)
        except Exception as e:  # noqa: BLE001
            items.append({"level": "E", "code": "E00", "where": p["clip"], "msg": f"Không chạy được bộ kiểm: {e}"})
            continue
        finally:
            try:
                os.unlink(path)
            except OSError:
                pass
        for ln in (r.stdout or "").splitlines():
            m = re.match(r"\s*\[ERROR\]\s+(\S+)\s+(.*)$", ln)
            if m:
                items.append({"level": "E", "code": m.group(1), "where": p["clip"], "msg": m.group(2)})
    return items


def run(a):
    skills = os.path.abspath(a.skills)
    sd = os.path.join(skills, "scripts")
    sys.path.insert(0, sd)
    if not a.xlsx:
        fail("Nhập kịch bản từ file xlsx do skill dựng phim (ver 35) xuất. Tool không còn nhận văn bản hoặc .md KB-TAP của skill cũ.")
    KP = None
    try:
        from openpyxl import load_workbook
    except Exception as e:  # noqa: BLE001
        fail(f"Không nạp được openpyxl: {e}")

    wb = load_workbook(a.xlsx, data_only=True)
    if not sheet_of(wb, "Kịch bản tách", "Parsed script") and any(re.fullmatch(r"Kịch bản T\d+", n) for n in wb.sheetnames):
        fail("File này do skill đời cũ (ver 9) tạo (có tab 'Kịch bản T{N}'), tool không còn hỗ trợ. Nhập file do skill dựng phim ver 35 xuất.")
    parsed = read_parsed(wb)
    taps = episodes_of(wb, parsed)
    if not taps:
        fail("File xlsx không có tab 'Prompt video T{N}' (hoặc 'Video prompt T{N}') hay 'Kịch bản tách' (hoặc 'Parsed script'). Chạy skill dựng phim ver 35 để ra file này.")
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

    # Bản tiếng Anh ghi người nói bằng chữ hoa (ELENA) còn tài sản là Elena: đổi về đúng tên tài sản
    by_up = {i["name"].upper(): i["name"] for i in imgs if i["type"] == "Nhân vật" and i["name"]}
    for r in parsed:
        if r.get("Người nói"):
            r["Người nói"] = by_up.get(r["Người nói"].upper(), r["Người nói"])
    for b in beats:
        for dlg in b["dialogs"]:
            dlg["speaker"] = by_up.get(dlg["speaker"].upper(), dlg["speaker"])
    chars = []
    for r in parsed:
        n = r.get("Người nói", "")
        if int(r["Tập"]) == tap and n and n not in chars:
            chars.append(n)

    no_check = bool(getattr(a, "no_check", False))
    items = [] if no_check else (run_check(os.path.abspath(a.skills), [p for p in prompts if p["blocks"]]) if prompts else [])
    ver = "" if no_check else (re.search(r"ver-(\d+)", skills.replace("\\", "/")) or [None, ""])[1]
    title = next((h for h in heads.values() if h), f"Tập {tap}")

    out = {
        "source": "xlsx", "tap": tap, "title": f"Tập {tap}", "taps": taps, "language": "EN", "level": "",
        "meta": {"skill": "không kiểm" if no_check else f"ver {ver}", "cảnh": title}, "characters": chars, "init": {}, "scenes": [b["scene"] for b in beats],
        "kieu_ket": "", "kieu_ket_ly_do": "", "beats": beats,
        "clips": [{"clip": p["clip"], "beats": [b["id"] for b in beats if b["clip"] == p["clip"]], "seconds": p["seconds"], "shots": p["shotCount"]} for p in prompts],
        "assets": [{"name": i["name"], "type": i["type"]} for i in imgs],
        "questions": questions,
        "check": {"errors": len(items), "warnings": 0, "items": items},
        "estimate": {}, "toolSkill": ver, "fileSkill": ver, "fileCheck": "",
        "prompts": prompts, "imagePlans": imgs, "voicePlans": voices,
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
