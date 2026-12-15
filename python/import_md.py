# -*- coding: utf-8 -*-
"""Đọc kịch bản dạng Markdown (.md, ví dụ file do Agent viết) và trả JSON cùng hình dạng với import_v20.py.

Không cần skill, không có prompt clip. Chỉ trích những gì đọc được:
  - tiêu đề (dòng # đầu tiên) và số tập (Tập N, Episode N, TN)
  - nhân vật, đạo cụ, địa điểm (mục có tiêu đề Nhân vật / Đạo cụ / Bối cảnh... dạng danh sách, bảng hoặc tiêu đề con)
  - giọng nói (mục Giọng / Voice)
  - cảnh (tiêu đề Cảnh N / Scene N / Beat N), hành động và thoại trong từng cảnh
Chỗ nào không nhận ra thì bỏ qua, không bịa. Nếu không nhận ra gì thì báo lỗi rõ ràng.
"""
import json
import re
import sys
import unicodedata


def fail(msg, code=2):
    sys.stdout.write(json.dumps({"error": msg}, ensure_ascii=False))
    sys.exit(code)


def fold(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"[*_`#>]+", "", s)).strip()


def ident(name):
    """Tên tài sản dùng để gõ @Tên: chỉ chữ và số, viết liền (Mara Voss -> MaraVoss)."""
    parts = re.findall(r"[A-Za-z0-9]+", unicodedata.normalize("NFD", name.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode())
    return "".join(p[:1].upper() + (p[1:].lower() if p.isupper() else p[1:]) for p in parts)[:32]


KINDS = [
    ("char", ("nhan vat", "character", "cast", "dien vien")),
    ("prop", ("dao cu", "prop", "vat pham", "giay to")),
    ("place", ("boi canh", "dia diem", "location", "setting", "bo canh")),
    ("voice", ("giong", "voice", "long tieng")),
    ("ask", ("can xac nhan",)),
]
SCENE = re.compile(r"^(canh|scene|beat|clip|shot|man)\s*[#]?\d+|^\d+\s*[.)]\s+\S")
SKIP_SPEAKER = ("hanh dong", "action", "camera", "sfx", "music", "nhac", "am thanh", "sound", "ghi chu", "note", "chu", "text", "canh", "scene", "noi dung", "mo ta", "boi canh", "thoi luong", "dia diem")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
DIALOG = re.compile(r"^[\s>*\-]*\**([^:*\n]{1,32}?)\**\s*(\([^)]*\))?\s*\**:\**\s*(.+?)\s*$")
# Dòng thoại kiểu KB-TAP: "- Thoai (Mara, nói nhỏ): \"câu thoại\""
KBTAP = re.compile(r"^[\s>*\-]*\**(thoai|thoại|dialogue|dialog)\**\s*\(([^)]+)\)\s*:\s*(.+?)\s*$", re.I)
QUOTE = re.compile(r"^[\"“'‘](.+?)[\"”'’]?$")


def kind_of(title):
    f = fold(title)
    for k, keys in KINDS:
        if any(key in f for key in keys):
            return k
    return None


def item_name(text):
    t = clean(text)
    t = re.sub(r"^@", "", t)
    t = re.split(r"\s*(?::|—|–|\s-\s|\()\s*", t, maxsplit=1)[0].strip()
    return t if 0 < len(t) <= 40 else ""


def run(a):
    try:
        text = open(a.script, encoding="utf-8-sig").read()
    except Exception as e:  # noqa: BLE001
        fail(f"Không đọc được file: {e}")
    lines = text.replace("\r\n", "\n").split("\n")

    title, tap = "", None
    sections = []  # {kind, level, title, body[], children:[{title, body[]}]}
    cur = None
    for ln in lines:
        m = HEAD.match(ln)
        if m:
            level, head = len(m.group(1)), clean(m.group(2))
            if not title and level == 1:
                title = head
            if tap is None:
                t = re.search(r"(?:t[aậ]p|episode|ep)\s*#?(\d+)|\bT(\d+)\b", head, re.I)
                if t:
                    tap = int(t.group(1) or t.group(2))
            k = kind_of(head)
            if not k and SCENE.match(fold(head)):
                k = "scene"
            parent = next((s for s in reversed(sections) if s["level"] < level), None)
            if k is None and parent and parent["kind"] in ("char", "prop", "place", "voice"):
                k = "child:" + parent["kind"]
            cur = {"kind": k, "level": level, "title": head, "body": []}
            sections.append(cur)
        elif cur is not None:
            cur["body"].append(ln)
        else:
            # trước tiêu đề đầu tiên
            cur = {"kind": None, "level": 0, "title": "", "body": [ln]}
            sections.append(cur)

    if tap is None:
        t = re.search(r"(?:t[aậ]p|episode)\s*#?(\d+)", text, re.I)
        tap = int(t.group(1)) if t else (a.tap or 1)

    chars, props, places, voices, beats = [], [], [], [], []

    def add(lst, name, desc=""):
        name = item_name(name)
        if name and all(x[0] != name for x in lst):
            lst.append((name, desc))

    def list_items(body):
        for ln in body:
            s = ln.strip()
            if re.match(r"^\|?\s*:?-{2,}", s):
                continue
            if s.startswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if cells and cells[0] and fold(cells[0]) not in ("ten", "name", "nhan vat", "stt", "#", "dao cu"):
                    yield cells[0], " · ".join(c for c in cells[1:] if c)
            elif re.match(r"^([-*+]|\d+[.)])\s+", s):
                body_txt = re.sub(r"^([-*+]|\d+[.)])\s+", "", s)
                nm = item_name(body_txt)
                yield nm, clean(body_txt[len(nm):]).lstrip(":—–- ").strip() if nm else ""

    asks = []
    for s in sections:
        if s["kind"] == "ask":
            for ln in s["body"]:
                t = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", ln).strip()
                if t and not t.startswith("|") and ln.strip()[:1] in "-*+0123456789":
                    asks.append(clean(t))

    target = {"char": chars, "prop": props, "place": places, "voice": voices}
    for s in sections:
        k = s["kind"]
        if k in target:
            for nm, d in list_items(s["body"]):
                add(target[k], nm, d)
        elif k and k.startswith("child:"):
            body = " ".join(clean(x) for x in s["body"] if x.strip())
            add(target[k.split(":")[1]], s["title"], body[:300])

    for s in sections:
        if s["kind"] != "scene":
            continue
        n = len(beats) + 1
        b = {"id": f"C{n}", "scene": s["title"], "text": "", "dialogs": [], "contact": False, "enter": [], "exit": [], "clip": ""}
        acts = []
        for ln in s["body"]:
            if not ln.strip():
                continue
            km = KBTAP.match(ln)
            if km:
                who = km.group(2).split(",")[0].strip()
                flag = ",".join(km.group(2).split(",")[1:]).strip() or None
                quote = km.group(3).strip().strip("\"“”")
                b["dialogs"].append({"speaker": ident(who) or who, "code": f"D{n}.{len(b['dialogs']) + 1}", "flag": flag, "quote": quote})
                continue
            m = DIALOG.match(ln)
            if m:
                who, _, rest = m.group(1).strip(), m.group(2), m.group(3)
                fw = fold(who)
                q = QUOTE.match(rest.strip())
                loud = who.isupper() or "**" in ln.split(":")[0]
                if not any(fw.startswith(x) for x in SKIP_SPEAKER) and (q or loud) and len(who.split()) <= 3:
                    quote = (q.group(1) if q else rest).strip().strip("\"“”")
                    b["dialogs"].append({"speaker": ident(who) or who, "code": f"D{n}.{len(b['dialogs']) + 1}", "flag": None, "quote": quote})
                    continue
            acts.append(clean(ln))
        b["text"] = " ".join(x for x in acts if x)[:2000]
        beats.append(b)

    char_ids = []
    for nm, _ in chars:
        i = ident(nm)
        if i and i not in char_ids:
            char_ids.append(i)

    def resolve(name):
        """Tên người nói về đúng nhân vật đã khai (MARA, Mara -> MaraVoss)."""
        i = ident(name)
        for c in char_ids:
            if c.lower() == i.lower():
                return c
        hit = [c for c in char_ids if i and c.lower().startswith(i.lower())]
        return hit[0] if len(hit) == 1 else i

    speakers = []
    for b in beats:
        for d in b["dialogs"]:
            d["speaker"] = resolve(d["speaker"])
            if d["speaker"] not in speakers:
                speakers.append(d["speaker"])
    for sp in speakers:
        if sp not in char_ids and sp.lower() not in ("narrator", "vo"):
            char_ids.append(sp)

    assets, plans, seen = [], [], set()

    def asset(nm, typ, desc):
        i = ident(nm)
        if i and i not in seen:
            seen.add(i)
            assets.append({"name": i, "type": typ})
            plans.append({"type": typ, "name": i, "usedFor": nm if nm != i else "", "prompt": "", "ratio": "", "status": desc[:200]})

    descs = {ident(n): d for n, d in chars}
    for i in char_ids:
        asset(i, "Nhân vật", descs.get(i, ""))
    for nm, d in props:
        asset(nm, "Đạo cụ", d)
    for nm, d in places:
        asset(nm, "Địa điểm", d)

    # Tự nối tài sản vào cảnh: tên xuất hiện trong tiêu đề, mô tả hoặc thoại của cảnh (tên gốc, tên ghép, hoặc từng từ của tên tách chữ)
    def variants(a):
        orig = next((p["usedFor"] for p in plans if p["name"] == a["name"] and p["usedFor"]), "")
        split = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", a["name"])
        return {fold(x) for x in (orig, split, a["name"]) if x and len(x) >= 3}

    for b in beats:
        hay = " " + re.sub(r"[^a-z0-9]+", " ", fold(" ".join([b["scene"], b["text"]] + [d["speaker"] + " " + d["quote"] for d in b["dialogs"]]))) + " "
        hits = []
        for a in assets:
            for v in variants(a):
                vv = re.sub(r"[^a-z0-9]+", " ", v).strip()
                if vv and f" {vv} " in hay:
                    hits.append(a["name"])
                    break
        b["enter"] = hits

    voice_plans = [{"name": f"{i}Voice", "who": i, "desc": "", "sample": "", "state": ""} for i in char_ids]
    for nm, d in voices:
        i = resolve(nm.replace("Voice", "").replace("voice", ""))
        for vp in voice_plans:
            if vp["who"] == i:
                vp["desc"] = d
                break
        else:
            if i:
                voice_plans.append({"name": f"{i}Voice", "who": i, "desc": d, "sample": "", "state": ""})

    if not (beats or assets):
        fail("Không nhận ra nội dung kịch bản trong file .md. Cần có các mục có tiêu đề như 'Nhân vật', 'Đạo cụ', 'Bối cảnh' hoặc 'Cảnh 1', 'Cảnh 2'… (dòng bắt đầu bằng #).")

    notes = []
    if not beats:
        notes.append("Không thấy tiêu đề dạng 'Cảnh N', nên chưa tách được cảnh.")
    if not chars:
        notes.append("Không thấy mục 'Nhân vật', nhân vật lấy từ tên người nói thoại.")
    questions = [{"id": i + 1, "q": q} for i, q in enumerate(asks)]
    questions += [{"id": len(questions) + i + 1, "q": f"[Nhập từ .md] {n}"} for i, n in enumerate(notes)]

    # Mỗi cảnh thành một clip trống (chưa có prompt) để Canvas có clip mà soạn; thời lượng ước theo số câu thoại
    clips = []
    for i, b in enumerate(beats):
        b["clip"] = f"T{tap}C{i + 1}"
        secs = max(5, min(15, 5 + 3 * len(b["dialogs"])))
        clips.append({"clip": b["clip"], "beats": [b["id"]], "seconds": secs, "shots": max(1, min(4, 1 + len(b["dialogs"])))})

    out = {
        "source": "kbtap", "tap": tap, "title": title or f"Tập {tap}", "taps": [], "language": "EN", "level": "",
        "meta": {"nguồn": "file .md", "skill": "không kiểm", "cảnh": f"{len(beats)} cảnh"},
        "characters": char_ids, "init": {}, "scenes": [b["scene"] for b in beats],
        "kieu_ket": "", "kieu_ket_ly_do": "", "beats": beats, "clips": clips,
        "assets": assets, "questions": questions,
        "check": {"errors": 0, "warnings": 0, "items": []},
        "estimate": {}, "toolSkill": "", "fileSkill": "", "fileCheck": "",
        "prompts": [], "imagePlans": plans, "voicePlans": voice_plans,
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
