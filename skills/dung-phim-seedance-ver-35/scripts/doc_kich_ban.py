#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đọc đầu vào của dự án (kịch bản + hồ sơ nhân vật + tóm tắt tập + thông tin chung), tách cấu trúc và lập BÁO CÁO ĐẦU VÀO.
Tổng quát: không có tên, số tập, địa điểm nào viết cứng. Nhận diện format bằng mẫu, gặp kiểu lạ thì báo chứ không đoán.

Lệnh:
  split   FILE|-                      tách một khối văn bản dán thành: kich_ban, ho_so, tom_tat_tap, thong_tin (in JSON; --outdir ghi từng khối ra .txt)
  parse   --script FILE [--out parsed.json]
  report  --script FILE [--bio FILE] [--outline FILE] [--overview FILE] [--map ghep_ten.json] [--out bao_cao.json]
  episode PARSED.json N               in gọn tập N (mã dòng, thoại, hành động) để chia clip
  rows    PARSED.json [--out rows.json]   dòng phẳng cho lệnh `xlsx_tools.py add-parsed`
  onscreen PARSED.json [--out rows.json] bảng chữ trên hình cho lệnh `xlsx_tools.py add-onscreen`

FILE có thể là .docx (đọc bằng extract-text hoặc pandoc), .txt, .md. Nhận kịch bản tiếng Trung, tiếng Anh hoặc pha trộn
(ví dụ hành động tiếng Trung, thoại tiếng Anh). Skill dịch hành động sang tiếng Anh khi viết prompt; thoại giữ nguyên văn.

Mã dòng: cảnh T{tập}-{cảnh} (ví dụ T1-2); hành động .A{k}; thoại .D{k}; thẻ chữ .C{k}. Chữ trên hình: TXT-01...
"""
import argparse, difflib, json, math, os, re, shutil, subprocess, sys

# ---------------------------------------------------------------- đọc file
def read_text(path):
    if path == "-":
        return sys.stdin.read()
    if not os.path.exists(path):
        sys.exit(f"Không thấy file: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext in (".docx", ".doc", ".odt", ".rtf", ".epub"):
        for cmd in (["extract-text", path], ["pandoc", path, "-t", "markdown", "--wrap=none"]):
            if shutil.which(cmd[0]):
                r = subprocess.run(cmd, capture_output=True, text=True)
                if r.returncode == 0 and r.stdout.strip():
                    return r.stdout
        try:
            import docx  # python-docx
            return "\n".join(p.text for p in docx.Document(path).paragraphs)
        except Exception:
            sys.exit("Không đọc được file Word: cần extract-text, pandoc hoặc python-docx")
    with open(path, encoding="utf-8") as f:
        return f.read()


def cjk_ratio(s):
    letters = [c for c in s if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if "\u4e00" <= c <= "\u9fff") / len(letters)


def strip_md(line):
    line = line.strip()
    line = re.sub(r"^#{1,6}\s*", "", line)
    line = re.sub(r"^\*\*(.*)\*\*$", r"\1", line)
    return line.strip()

# ---------------------------------------------------------------- mẫu nhận diện
EP_RE = re.compile(r"^\s*[*#\s]*(?:(?:EPISODE|Episode|EP|Ep)\.?\s*(\d+)|第\s*(\d+)\s*集)\s*[:：\-–—.]?\s*(.*?)[*\s]*$")
SC_RE = re.compile(r"^\s*[*#\s]*(?:场|場|SCENE|Scene|scene)\s*(\d+)\s*[-–.]\s*(\d+)\s*(.*?)[*\s]*$")
SLUG_ZH = re.compile(r"^\s*(日|夜|晨|早晨|清晨|黄昏|傍晚|午后|下午|凌晨|晚|午)\s*(内外|内|外)\s*(.+?)\s*$")
SLUG_EN = re.compile(r"^\s*(INT\./EXT\.|INT/EXT\.?|INT\.?|EXT\.?)\s+(.+?)\s*(?:[-–—]\s*(DAY|NIGHT|MORNING|AFTERNOON|EVENING|DAWN|DUSK|LATER|CONTINUOUS))?\s*$", re.I)
CAST_RE = re.compile(r"^\s*(?:出场人物|出場人物|出场角色|人物|Cast|CAST|Characters?|Present)\s*[:：]\s*(.+?)\s*$")
CAP_RE = re.compile(r"^\s*[【\[]\s*(话框字幕|字幕|TIME CARD|ON-SCREEN TEXT|ON SCREEN TEXT|Caption|Subtitle|Title|Super|Text|Screen|Insert|Card)\s*[:：]\s*(.+?)\s*[】\]]\s*$", re.I)
ON_SCREEN_KINDS = {"话框字幕", "on-screen text", "on screen text", "text", "screen", "insert"}
DLG_RE = re.compile(r"^(?P<who>[^\s:：△▲►【\[#*(（][^:：△▲【\[]{0,40}?)\s*(?:[（(](?P<tag>[^)）]{1,24})[)）])?\s*[:：]\s*(?P<text>\S.*)$")
END_RE = re.compile(r"^\s*[*#\s]*(?:END OF EPISODE|全集终|本集完|完)\b", re.I)
ACT_MARK = ("△", "▲", "►", "▶")
TOD_ZH = {"日": "day", "夜": "night", "晨": "morning", "早晨": "morning", "清晨": "morning", "黄昏": "evening", "傍晚": "evening",
          "午后": "afternoon", "下午": "afternoon", "凌晨": "dawn", "晚": "evening", "午": "day"}
TIME_WORDS = {"day", "night", "morning", "afternoon", "evening", "dawn", "dusk", "later", "continuous"}
VO_TAGS = {"vo", "v.o.", "v.o", "voice over", "voiceover", "旁白", "画外音"}
PHONE_TAGS = {"phone", "电话", "通话", "视频", "video call", "call", "on phone", "telephone", "phone call"}
OS_TAGS = {"o.s.", "os", "o.c.", "oc", "offscreen", "off-screen", "off screen", "画外"}
CALL_WORDS = re.compile(r"电话|拨通|免提|通话|视频|会议接通|电脑会议|来电|接通|手机响|\b(phone|call|speaker|video call|meeting)\b", re.I)
TIME_CARD_WORDS = re.compile(r"\b(later|morning|afternoon|evening|night|day|days|week|weeks|month|months|year|years|ago|next|hour|hours|minutes?|after|then|delivery)\b", re.I)
STOP = set("the a an of to and or in on at is are was were be been it its this that these those for with as by from our we you your they their i he she his her not no yes do does did".split())


def norm_tag(tag):
    if not tag:
        return None, None
    t = tag.strip().lower().replace(" ", " ")
    if t in VO_TAGS:
        return "VO", None
    if t in PHONE_TAGS:
        return "PHONE", None
    if t in OS_TAGS:
        return "OS", None
    return None, tag.strip()


def split_names(s):
    out = []
    for p in re.split(r"[、，,;；/&]|\band\b|和", s):
        p = re.sub(r"[（(][^)）]*[)）]", "", p).strip(" .　")
        if p:
            out.append(p)
    return out


# ---------------------------------------------------------------- tách khối dán
OVERVIEW_KEYS = ["Episode count", "Target audience", "Key hook", "Story type", "Logline", "Story overview"]


def split_blocks(text):
    lines = text.splitlines()
    marks = []  # (index, block)
    for i, ln in enumerate(lines):
        s = strip_md(ln)
        if re.fullmatch(r"Character bios?", s, re.I):
            marks.append((i, "ho_so"))
        elif re.match(r"Episode title", s, re.I) or (re.fullmatch(r"\d+\.", s) and i + 1 < len(lines) and re.match(r"\s*Episode title", lines[i + 1], re.I)):
            marks.append((i, "tom_tat_tap"))
        elif any(re.match(k, s, re.I) for k in OVERVIEW_KEYS):
            marks.append((i, "thong_tin"))
        elif EP_RE.match(ln) and re.search(r"[:：]", ln) and not re.match(r"\s*Episode title", s, re.I):
            marks.append((i, "kich_ban"))
    blocks = {}
    last = None
    for idx, (i, b) in enumerate(marks):
        end = marks[idx + 1][0] if idx + 1 < len(marks) else len(lines)
        # gộp các mốc liên tiếp cùng loại
        if b == last:
            blocks[b] += "\n" + "\n".join(lines[i:end])
        else:
            blocks[b] = blocks.get(b, "") + ("\n" if b in blocks else "") + "\n".join(lines[i:end])
        last = b
    return blocks


# ---------------------------------------------------------------- tách kịch bản
def parse_script(text):
    eps, ep, sc = [], None, None
    pending_slug = False
    kcount = {}

    def new_scene(epn, scn, rest):
        nonlocal sc, pending_slug
        sc = {"id": f"T{epn}-{scn}", "ep": epn, "n": scn, "place_raw": "", "tod": "", "int_ext": "", "cast": [], "items": [], "header_raw": rest, "continuity": ""}
        kcount[sc["id"]] = {"A": 0, "D": 0, "C": 0}
        pending_slug = True
        ep["scenes"].append(sc)
        if rest:
            apply_slug(rest.strip(" —–-:："))

    def apply_slug(s):
        nonlocal pending_slug
        m = SLUG_ZH.match(s)
        if m:
            sc["tod"] = TOD_ZH.get(m.group(1), m.group(1)); sc["int_ext"] = {"内": "int", "外": "ext", "内外": "int/ext"}[m.group(2)]; sc["place_raw"] = m.group(3).strip()
            pending_slug = False
            return True
        m = SLUG_EN.match(s)
        if m:
            sc["int_ext"] = m.group(1).lower().strip(".").replace("/", "/"); sc["place_raw"] = m.group(2).strip(); sc["tod"] = (m.group(3) or "").lower()
            pending_slug = False
            return True
        parts = [p.strip() for p in re.split(r"\s*[—–]\s*|\s+-\s+", s) if p.strip()]
        if parts and re.fullmatch(r"(?i)INT\.?/EXT\.?|INT\.?|EXT\.?|INTERIOR|EXTERIOR", parts[0]):
            sc["int_ext"] = "int/ext" if "/" in parts[0] else ("int" if parts[0].lower().startswith("int") else "ext")
            parts = parts[1:]
        if parts:
            if parts[-1].split(" ")[0].lower().strip("()") in TIME_WORDS:
                sc["tod"] = parts[-1].lower().strip("()")
                parts = parts[:-1]
            if parts:
                sc["place_raw"] = parts[0] if len(parts) == 1 else ", ".join(parts)
                pending_slug = False
                return True
        return False

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if END_RE.match(line):
            continue
        m = EP_RE.match(line)
        if m and not re.match(r"\s*[*#\s]*Episode title", strip_md(line), re.I):
            n = int(m.group(1) or m.group(2))
            ep = {"n": n, "title": (m.group(3) or "").strip(), "scenes": []}
            eps.append(ep)
            sc = None
            continue
        if ep is None:
            continue
        m = SC_RE.match(line)
        if m:
            new_scene(int(m.group(1)), int(m.group(2)), m.group(3))
            continue
        if sc is None:
            # nội dung trước cảnh đầu tiên của tập: tạo cảnh mặc định
            new_scene(ep["n"], 1, "")
        clean = strip_md(line)
        if pending_slug and not sc["place_raw"] and not clean.startswith(ACT_MARK) and not CAST_RE.match(clean) and not CAP_RE.match(clean):
            if apply_slug(clean):
                continue
        m = CAST_RE.match(clean)
        if m:
            sc["cast"] = split_names(m.group(1))
            continue
        m = CAP_RE.match(clean)
        if m:
            kind_raw = m.group(1)
            k = kcount[sc["id"]]; k["C"] += 1
            typ = "on_screen" if kind_raw.lower() in ON_SCREEN_KINDS else "time_card"
            sc["items"].append({"type": typ, "id": f"{sc['id']}.C{k['C']}", "kind_raw": kind_raw, "text": m.group(2).strip(), "at_start": not sc["items"] or all(i["type"] == "time_card" for i in sc["items"])})
            continue
        if clean.startswith(ACT_MARK):
            k = kcount[sc["id"]]; k["A"] += 1
            sc["items"].append({"type": "action", "id": f"{sc['id']}.A{k['A']}", "text": clean.lstrip("△▲►▶ ").strip()})
            continue
        m = DLG_RE.match(clean)
        if m:
            chan, manner = norm_tag(m.group("tag"))
            k = kcount[sc["id"]]; k["D"] += 1
            sc["items"].append({"type": "dialogue", "id": f"{sc['id']}.D{k['D']}", "who": m.group("who").strip(), "channel": chan or "", "manner": manner or "",
                                "tag_raw": m.group("tag") or "", "text": m.group("text").strip()})
            continue
        k = kcount[sc["id"]]; k["A"] += 1
        sc["items"].append({"type": "action", "id": f"{sc['id']}.A{k['A']}", "text": clean, "no_mark": True})
    # độ liền mạch giữa các cảnh
    prev = None
    for e in eps:
        for s in e["scenes"]:
            if prev is None:
                s["continuity"] = "BAT_DAU"
            else:
                has_card = any(i["type"] == "time_card" and i.get("at_start") for i in s["items"])
                same_place = s["place_raw"] and (s["place_raw"] == prev["place_raw"] or difflib.SequenceMatcher(None, s["place_raw"], prev["place_raw"]).ratio() >= 0.75)
                s["continuity"] = "LIEN_TIEP" if (same_place and not has_card) else "CAT"
            prev = s
    return {"episodes": eps}


# ---------------------------------------------------------------- phân tích
def words(s):
    return len(re.findall(r"[A-Za-z0-9']+", s))


def content_tokens(s, names):
    toks = re.findall(r"[a-z0-9']+", s.lower())
    nm = {t for n in names for t in re.findall(r"[a-z0-9']+", n.lower())}
    return [t for t in toks if t not in STOP and t not in nm]


def quoted_fragments(s):
    out = []
    for pat in (r"“([^”]{8,})”", r"\"([^\"]{8,})\"", r"「([^」]{4,})」"):
        out += re.findall(pat, s)
    return out


def proper_names(text):
    found = {}
    for m in re.finditer(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\b", text):
        found[m.group(1)] = found.get(m.group(1), 0) + 1
    return found


LABEL_STOP = {"Role Type", "Visual Appearance", "Core Tags", "Life Experience", "Character Arc", "Story Type", "Key Hook", "Target Audience",
              "Story Overview", "Episode Title", "Episode Outlines", "Episode Count", "Character Bio", "Personality Relationships"}


def analyse(parsed, bio="", outline="", overview="", mapping=None):
    mapping = mapping or {}
    eps = parsed["episodes"]
    R = {"tong": {}, "format": {}, "nhan_vat": {}, "dia_diem": [], "chu_tren_hinh": [], "the_thoi_gian": [], "co": [], "can_xac_nhan": []}
    scenes = [s for e in eps for s in e["scenes"]]
    items = [i for s in scenes for i in s["items"]]
    dl = [i for i in items if i["type"] == "dialogue"]
    R["tong"] = {"so_tap": len(eps), "so_canh": len(scenes), "canh_moi_tap": {e["n"]: len(e["scenes"]) for e in eps},
                 "dong_thoai": len(dl), "tu_thoai": sum(words(i["text"]) for i in dl), "dong_hanh_dong": sum(1 for i in items if i["type"] == "action")}
    # --- format
    acts = " ".join(i["text"] for i in items if i["type"] == "action")
    dtx = " ".join(i["text"] for i in dl)
    tags = {}
    for i in dl:
        if i["tag_raw"]:
            tags[i["tag_raw"]] = tags.get(i["tag_raw"], 0) + 1
    caps = {}
    for i in items:
        if i["type"] in ("time_card", "on_screen"):
            caps[i["kind_raw"]] = caps.get(i["kind_raw"], 0) + 1
    R["format"] = {"ngon_ngu_hanh_dong": "Trung" if cjk_ratio(acts) > 0.5 else ("Anh" if cjk_ratio(acts) < 0.1 else "pha trộn"),
                   "ngon_ngu_thoai": "Trung" if cjk_ratio(dtx) > 0.5 else ("Anh" if cjk_ratio(dtx) < 0.1 else "pha trộn"),
                   "tieu_de_canh_kieu_slug": sum(1 for s in scenes if s["place_raw"]), "canh_khong_co_dia_diem": [s["id"] for s in scenes if not s["place_raw"]],
                   "tag_thoai": tags, "loai_the_chu": caps, "hanh_dong_khong_co_dau_moc": sum(1 for i in items if i.get("no_mark")),
                   "canh_khong_co_dong_cast": [s["id"] for s in scenes if not s["cast"]], "tat_ca_noi_canh": bool([s for s in scenes if s["int_ext"]]) and all(s["int_ext"] == "int" for s in scenes if s["int_ext"]) and all(s["int_ext"] for s in scenes)}
    # --- nhân vật
    sp = {}
    for s in scenes:
        for i in s["items"]:
            if i["type"] == "dialogue":
                d = sp.setdefault(i["who"], {"dong": 0, "tu": 0, "tap": set(), "kenh": {}})
                d["dong"] += 1; d["tu"] += words(i["text"]); d["tap"].add(s["ep"])
                if i["channel"]:
                    d["kenh"][i["channel"]] = d["kenh"].get(i["channel"], 0) + 1
    cast_all = {}
    for s in scenes:
        for c in s["cast"]:
            cast_all.setdefault(c, set()).add(s["ep"])
    R["nhan_vat"] = {"nguoi_noi": {k: {"dong": v["dong"], "tu": v["tu"], "tap": sorted(v["tap"]), "kenh": v["kenh"]} for k, v in sp.items()},
                     "trong_cast": {k: sorted(v) for k, v in cast_all.items()},
                     "chua_co_ten": sorted({n for n in list(sp) + list(cast_all) if cjk_ratio(n) > 0.5 or re.search(r"\d|名|们|宾|买手", n)})}
    miss = []
    for s in scenes:
        if not s["cast"]:
            continue
        cn = {c.strip().lower() for c in s["cast"]}   # ver 23: không phân biệt hoa thường (Jenova hay viết Cast dạng Title Case, thoại dạng HOA)
        for i in s["items"]:
            if i["type"] == "dialogue" and i["who"].strip().lower() not in cn:
                miss.append(f"{i['id']}: {i['who']} nói nhưng không có trong dòng cast của cảnh")
    R["co"] += [("CAST", m) for m in miss]
    # --- địa điểm
    plc = {}
    for s in scenes:
        if s["place_raw"]:
            p = plc.setdefault(s["place_raw"], {"canh": [], "tap": set(), "int_ext": set(), "tod": set(), "cast": set()})
            p["canh"].append(s["id"]); p["tap"].add(s["ep"]); p["int_ext"].add(s["int_ext"]); p["tod"].add(s["tod"]); p["cast"].update(s["cast"])
    R["dia_diem"] = [{"goc": k, "canh": v["canh"], "tap": sorted(v["tap"]), "trong_ngoai": sorted(x for x in v["int_ext"] if x), "gio": sorted(x for x in v["tod"] if x), "so_nguoi_toi_da": len(v["cast"])} for k, v in plc.items()]
    names_pl = list(plc)
    for x in range(len(names_pl)):
        for y in range(x + 1, len(names_pl)):
            r_ = difflib.SequenceMatcher(None, names_pl[x], names_pl[y]).ratio()
            if r_ >= 0.6:
                R["co"].append(("DIA", f"Địa điểm có tên gần giống: “{names_pl[x]}” và “{names_pl[y]}”: cùng một nơi (một bộ ảnh) hay hai nơi?"))
    R["chuyen_tap"] = []
    for a_, b_ in zip(eps, eps[1:]):
        if a_["scenes"] and b_["scenes"]:
            la, fb = a_["scenes"][-1], b_["scenes"][0]
            R["chuyen_tap"].append({"tu": a_["n"], "den": b_["n"], "noi_tiep": fb["continuity"], "canh_cuoi": f"{la['id']} {la['place_raw']}", "canh_dau": f"{fb['id']} {fb['place_raw']}"})
    # --- chữ trên hình
    allnames = set(sp) | set(cast_all)
    n = 0
    pool = []
    for s in scenes:
        for i in s["items"]:
            if i["type"] == "on_screen":
                n += 1
                row = {"ma": f"TXT-{n:02d}", "tap": s["ep"], "canh": s["id"], "dong": i["id"], "noi_dung": i["text"]}
                R["chu_tren_hinh"].append(row)
                pool.append((row["ma"], i["id"], i["text"], "chữ trong cảnh"))
            elif i["type"] == "time_card":
                R["the_thoi_gian"].append({"tap": s["ep"], "canh": s["id"], "dong": i["id"], "noi_dung": i["text"], "loai_goc": i["kind_raw"]})
            elif i["type"] == "action":
                for q in quoted_fragments(i["text"]):
                    pool.append(("", i["id"], q, "trích trong hành động"))
    seen = set()
    for a in range(len(pool)):
        for b in range(a + 1, len(pool)):
            A, B = pool[a], pool[b]
            if A[2].strip().lower() == B[2].strip().lower():
                continue
            ta, tb = content_tokens(A[2], allnames), content_tokens(B[2], allnames)
            if min(len(ta), len(tb)) < 3:
                continue
            sa, sb = set(ta), set(tb)
            small, big = (sa, sb) if len(sa) <= len(sb) else (sb, sa)
            cont = len(small & big) / len(small)
            if cont >= 0.6 and not (small <= big and len(small) == len(small & big) and (A[2].lower() in B[2].lower() or B[2].lower() in A[2].lower())):
                key = tuple(sorted((A[1], B[1])))
                if key not in seen:
                    seen.add(key)
                    R["co"].append(("CHU", f"{A[1]} ({A[3]}) “{A[2][:90]}” và {B[1]} ({B[3]}) “{B[2][:90]}” giống nhau nhưng khác chữ: cùng một vật mang chữ nên thống nhất"))
    # --- biến thể chính tả
    forms = {}
    texts = [i["text"] for i in items if i["type"] in ("on_screen", "dialogue", "action", "time_card")]
    for t in texts:
        for m in re.finditer(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,3})\b", re.sub(r"[’']s\b", "", t)):
            f = m.group(1)
            forms.setdefault(re.sub(r"\s+", "", f).lower(), set()).add(f)
    for k, v in forms.items():
        if len({x.lower() for x in v}) > 1:
            R["co"].append(("TEN", "Cùng một tên nhưng viết khác nhau: " + " / ".join(sorted(v))))
    # --- tag thoại đặc biệt: chỉ báo sự thật và gợi ý; Claude đọc ngữ cảnh rồi chốt kênh (THIET_BI, NGOAI_KHUNG, NOI_TAM)
    for e in eps:
        for s in e["scenes"]:
            vos = [i for i in s["items"] if i["type"] == "dialogue" and i["channel"] in ("VO", "PHONE", "OS")]
            if vos:
                call = bool(CALL_WORDS.search(" ".join(i["text"] for i in s["items"] if i["type"] == "action")))
                who = ", ".join(sorted({i["who"] for i in vos}))
                hint = "cảnh có từ điện thoại hoặc họp (gợi ý thoại qua thiết bị)" if call else "cảnh không có từ điện thoại hoặc họp (gợi ý độc thoại nội tâm hoặc ngoài khung)"
                R["co"].append(("KENH", f"{s['id']}: {len(vos)} dòng tag {'/'.join(sorted({i['tag_raw'] for i in vos}))} của {who}; {hint}: đọc ngữ cảnh rồi chốt kênh từng dòng"))
    # --- cuối tập
    R["cuoi_tap"] = {e["n"]: [i["text"] for sc in e["scenes"][-1:] for i in sc["items"] if i["type"] == "action"][-2:] for e in eps}
    # --- tên giữa các khối
    sname = set(n for n in allnames if re.search(r"[A-Za-z]", n))
    names_by = {}
    for label, txt in (("hồ sơ nhân vật", bio), ("tóm tắt tập", outline), ("thông tin chung", overview)):
        if not txt:
            continue
        pn = proper_names(txt)
        if label == "hồ sơ nhân vật":
            line_names = {strip_md(l) for l in txt.splitlines() if re.fullmatch(r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}", strip_md(l))}
            cand = line_names or {k for k, v in pn.items() if v >= 2}
        else:
            cand = {k for k, v in pn.items() if v >= 2}
        cand = {c for c in cand if c not in LABEL_STOP}
        names_by[label] = cand
    mapped = set(mapping) | set(mapping.values())
    for label, cand in names_by.items():
        only = sorted(c for c in cand if c not in sname and c not in mapped)
        first_sname = {n.split()[0] for n in sname}
        only = [c for c in only if c.split()[0] not in first_sname]
        if only:
            R["co"].append(("TEN", f"Tên có trong {label} mà không có trong kịch bản: {', '.join(only)} (kịch bản dùng: {', '.join(sorted(n for n in sname if n in sp or n in cast_all)[:12])}). Ghép theo vai trò nếu cùng nhân vật"))
    # --- tóm tắt tập so với kịch bản
    if outline:
        n_out = len(re.findall(r"Episode outlines", outline, re.I))
        if n_out and n_out != len(eps):
            R["co"].append(("TAP", f"Tóm tắt tập có {n_out} tập, kịch bản có {len(eps)} tập"))
    # --- thiếu
    for e in eps:
        if not any(i["type"] == "dialogue" for s in e["scenes"] for i in s["items"]):
            R["co"].append(("TAP", f"Tập {e['n']} không có dòng thoại nào"))
        if not e["scenes"]:
            R["co"].append(("TAP", f"Tập {e['n']} không có cảnh nào"))
    return R


def render_report(R):
    t = R["tong"]
    out = ["# BÁO CÁO ĐẦU VÀO", ""]
    out.append(f"- {t['so_tap']} tập, {t['so_canh']} cảnh (mỗi tập: {', '.join(f'T{k}={v}' for k, v in t['canh_moi_tap'].items())}); {t['dong_thoai']} dòng thoại ({t['tu_thoai']} từ), {t['dong_hanh_dong']} dòng hành động.")
    f = R["format"]
    out.append(f"- Ngôn ngữ: hành động {f['ngon_ngu_hanh_dong']}, thoại {f['ngon_ngu_thoai']}. Tiêu đề cảnh có địa điểm: {f['tieu_de_canh_kieu_slug']}/{t['so_canh']}. Tất cả nội cảnh: {'có' if f['tat_ca_noi_canh'] else 'không'}.")
    out.append(f"- Tag thoại gặp: {f['tag_thoai'] or 'không có'}. Loại thẻ chữ: {f['loai_the_chu'] or 'không có'}.")
    if f["canh_khong_co_dia_diem"]:
        out.append(f"- CẢNH KHÔNG ĐỌC ĐƯỢC ĐỊA ĐIỂM: {f['canh_khong_co_dia_diem']}")
    if f["canh_khong_co_dong_cast"]:
        out.append(f"- Cảnh không có dòng người có mặt: {f['canh_khong_co_dong_cast']}")
    if f["hanh_dong_khong_co_dau_moc"]:
        out.append(f"- {f['hanh_dong_khong_co_dau_moc']} dòng hành động không có dấu △ (đã coi là hành động): kiểm lại nếu là thoại")
    out += ["", "## Nhân vật có thoại"]
    for k, v in R["nhan_vat"]["nguoi_noi"].items():
        out.append(f"- {k}: {v['dong']} dòng, {v['tu']} từ, tập {v['tap']}" + (f", kênh {v['kenh']}" if v["kenh"] else ""))
    if R["nhan_vat"]["chua_co_ten"]:
        out.append(f"- CHƯA CÓ TÊN RIÊNG (cần đặt tên asset): {R['nhan_vat']['chua_co_ten']}")
    out += ["", "## Địa điểm (theo tiêu đề cảnh)"]
    for d in R["dia_diem"]:
        out.append(f"- {d['goc']}: cảnh {', '.join(d['canh'])}; {'/'.join(d['trong_ngoai'])}; giờ {', '.join(d['gio'])}; tối đa {d['so_nguoi_toi_da']} người có tên")
    out += ["", f"## Chữ trên hình ({len(R['chu_tren_hinh'])} chữ trong cảnh, {len(R['the_thoi_gian'])} thẻ thời gian)"]
    for r in R["chu_tren_hinh"]:
        out.append(f"- {r['ma']} {r['dong']}: {r['noi_dung']}")
    for r in R["the_thoi_gian"]:
        out.append(f"- thẻ {r['dong']}: {r['noi_dung']}")
    out += ["", "## Cờ tự động"]
    for kind, msg in R["co"]:
        out.append(f"- [{kind}] {msg}")
    if not R["co"]:
        out.append("- không có")
    out += ["", "## Chuyển tập (LIEN_TIEP = clip cuối tập cần đuôi tham chiếu; CAT = không cần)"]
    for c in R["chuyen_tap"]:
        out.append(f"- T{c['tu']} → T{c['den']}: {c['noi_tiep']} ({c['canh_cuoi']} → {c['canh_dau']})")
    out += ["", "## Khoảnh khắc cuối từng tập (nguồn của đuôi tham chiếu và START STATE tập sau)"]
    for k, v in R["cuoi_tap"].items():
        out.append(f"- T{k}: " + " | ".join(x[:120] for x in v))
    return "\n".join(out)


# ---------------------------------------------------------------- lệnh phụ
def episode_view(parsed, n):
    e = next((x for x in parsed["episodes"] if x["n"] == n), None)
    if not e:
        sys.exit(f"Không có tập {n}")
    print(f"TẬP {n}: {e['title']}")
    for s in e["scenes"]:
        print(f"\n## {s['id']} | {s['place_raw']} | {s['int_ext']} {s['tod']} | nối tiếp: {s['continuity']} | cast: {', '.join(s['cast'])}")
        for i in s["items"]:
            if i["type"] == "dialogue":
                tag = f" ({i['tag_raw']})" if i["tag_raw"] else ""
                print(f"  {i['id']} {i['who']}{tag}: {i['text']}   [{words(i['text'])} từ]")
            elif i["type"] in ("time_card", "on_screen"):
                print(f"  {i['id']} [{i['kind_raw']}] {i['text']}")
            else:
                print(f"  {i['id']} △ {i['text']}")


LOAI = {"action": "Hành động", "dialogue": "Thoại", "time_card": "Thẻ thời gian", "on_screen": "Chữ trong cảnh"}


def flat_rows(parsed):
    rows = []
    for e in parsed["episodes"]:
        for s in e["scenes"]:
            rows.append({"tap": e["n"], "canh": s["id"], "ma": s["id"], "loai": "Cảnh", "nguoi_noi": "", "kenh": "", "cach_noi": "", "noi_dung": f"{s['place_raw']} | {s['int_ext']} {s['tod']} | cast: {', '.join(s['cast'])}", "noi_tiep": s["continuity"]})
            for i in s["items"]:
                rows.append({"tap": e["n"], "canh": s["id"], "ma": i["id"], "loai": LOAI[i["type"]], "nguoi_noi": i.get("who", ""), "kenh": i.get("channel", ""),
                             "cach_noi": i.get("manner", ""), "noi_dung": i["text"], "noi_tiep": ""})
    return rows


# ---------------------------------------------------------------- chia thời lượng (ver 17)
# Mô hình thời gian rút từ hai phim mẫu (giả thuyết, sẽ chỉnh khi có thêm mẫu): một câu thoại ~ 0,314 s/từ + 0,478 s; một hành động
# có sự kiện ~ 0,8 s + 0,05 s/từ (kẹp 1,2 đến 3,0 s); thẻ thời gian 1,0 s; chữ trong cảnh 1,5 s. Hạn mức clip 4 đến 15 s (gồm đuôi 1 s).
T_WORD, T_LINE = 0.314, 0.478
TAIL = 1.0
MAXSTORY = 14.0


def item_seconds(i):
    t = i["type"]
    if t == "dialogue":
        return max(1.0, T_WORD * words(i["text"]) + T_LINE)
    if t == "time_card":
        return 1.0
    if t == "on_screen":
        return 1.5
    return min(3.0, max(1.2, 0.8 + 0.05 * words(i["text"])))


def plan_episode(parsed, n):
    """Mỗi cảnh chia cân bằng thành ceil(tổng/14) clip (cắt ở ranh giới dòng, ưu tiên sau câu thoại); cảnh ngắn liền mạch được gộp vào clip trước nếu còn chỗ."""
    e = next((x for x in parsed["episodes"] if x["n"] == n), None)
    if not e:
        sys.exit(f"Không có tập {n}")

    def mk(sc, its):
        c = {"scenes": [sc["id"]], "items": [i["id"] for i, _ in its], "sec": sum(t for _, t in its), "words": 0, "lines": 0}
        for i, _ in its:
            if i["type"] == "dialogue":
                c["words"] += words(i["text"]); c["lines"] += 1
        return c

    clips, prev_sc = [], None
    for sc in e["scenes"]:
        its = [(i, item_seconds(i)) for i in sc["items"]]
        if not its:
            continue
        total = sum(t for _, t in its)
        k = max(1, math.ceil(total / MAXSTORY))
        target = total / k
        parts, cur, acc = [], [], 0.0
        for idx, (i, t) in enumerate(its):
            cur.append((i, t)); acc += t
            last = idx == len(its) - 1
            nxt = its[idx + 1][1] if not last else 0.0
            if not last and (acc + nxt > MAXSTORY or (len(parts) < k - 1 and acc >= target - 0.5 and (i["type"] == "dialogue" or acc >= target))):
                parts.append(cur); cur, acc = [], 0.0
        if cur:
            parts.append(cur)
        # phần cuối quá ngắn (< 4 s): gom với phần trước rồi chia đôi lại cho cân
        if len(parts) >= 2 and sum(t for _, t in parts[-1]) < 4.0:
            pool = parts[-2] + parts[-1]
            half, acc, cut = sum(t for _, t in pool) / 2, 0.0, 1
            for idx, (_, t) in enumerate(pool[:-1]):
                acc += t
                cut = idx + 1
                if acc >= half:
                    break
            parts[-2:] = [pool[:cut], pool[cut:]]
        for j, part in enumerate(parts):
            c = mk(sc, part)
            if j == 0 and clips and sc["continuity"] == "LIEN_TIEP" and clips[-1]["sec"] + c["sec"] <= MAXSTORY and clips[-1]["scenes"][-1] == (prev_sc or {}).get("id"):
                m = clips[-1]
                m["scenes"] += [x for x in c["scenes"] if x not in m["scenes"]]
                m["items"] += c["items"]; m["sec"] += c["sec"]; m["words"] += c["words"]; m["lines"] += c["lines"]
            else:
                clips.append(c)
        prev_sc = sc
    return e, clips


def render_plan(parsed, n, ng=None):
    e, clips = plan_episode(parsed, n)
    out = [f"BẢNG CHIA THỜI LƯỢNG TẬP {n}: {e['title']}", f"(ước lượng: thoại {T_WORD} s/từ + {T_LINE} s/câu; hành động 1,2 đến 3 s; đuôi {TAIL:g} s mỗi clip)", ""]
    out.append("Clip | Cảnh | Mã dòng | Truyện (s) | +đuôi | Tổng (s) | Từ/câu thoại | Từ/giây (số liệu, không có ngưỡng)")
    tot = 0.0
    for k, c in enumerate(clips, 1):
        sec = round(c["sec"])
        dur = max(5, sec + 1)
        tot += dur
        ws_ = c["words"] / sec if sec else 0
        flag = ""
        out.append(f"T{n}C{k:02d} | {', '.join(c['scenes'])} | {c['items'][0]} .. {c['items'][-1]} ({len(c['items'])}) | {sec} | {TAIL:g} | {dur} | {c['words']} từ / {c['lines']} câu | {ws_:.2f}{flag}")
    out.append("")
    out.append(f"TỔNG: {len(clips)} clip, khoảng {round(tot)} s (gồm {len(clips)} đuôi cắt ở hậu kỳ, thời lượng tập thật khoảng {round(tot - len(clips) * TAIL)} s).")
    out.append("Duyệt bằng cách trả lời 'mặc định' hoặc nêu clip cần gộp, tách, đổi thời lượng.")
    return "\n".join(out)


# ---------------------------------------------------------------------------------------------------------------------
# Ver 21: đọc bảng chia clip và shot do Dreamina (hoặc người dùng) đề xuất
def _norm_q(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2014", "-").replace("\u2013", "-")
    return re.sub(r"\s+", " ", t).strip().lower()


def parse_dreamina_table(text):
    """Bảng markdown có cột Clip, Shot, Giây, Loại shot, Nội dung. Ô Clip để trống ở các dòng tiếp theo thì thừa kế clip trước."""
    shots, clip = [], None
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 5 or set("".join(cells)) <= set("-: "):
            continue
        if cells[0].lower().startswith("clip") or cells[1].lower().startswith("shot"):
            continue
        m = re.search(r"(\d+)", cells[0].replace("*", ""))
        if m:
            clip = int(m.group(1))
        sm = re.search(r"([\d]+(?:[.,]\d+)?)", cells[2])
        if clip is None or not sm or not cells[1]:
            continue
        shots.append({"clip": clip, "shot": cells[1].replace("*", "").strip(), "sec": float(sm.group(1).replace(",", ".")), "loai": cells[3],
                      "noi_dung": " | ".join(cells[4:])})
    return shots


def dreamina_plan(parsed, n, text):
    """Đối chiếu bảng với kịch bản tập n. Trả về (plan, lỗi). Chỉ ERROR hoặc ĐẠT."""
    e = next((x for x in parsed["episodes"] if x["n"] == n), None)
    if not e:
        sys.exit(f"Không có tập {n}")
    shots = parse_dreamina_table(text)
    errs = []
    if not shots:
        return {"clips": []}, ["Không đọc được dòng nào của bảng (cần cột Clip, Shot, Giây, Loại shot, Nội dung dạng bảng markdown)."]
    script = [(it, sc["id"]) for sc in e["scenes"] for it in sc["items"] if it["type"] == "dialogue"]
    snorm = [(_norm_q(it["text"]), it["id"], sid) for it, sid in script]
    pos = 0
    for sh in shots:
        sh["thoai"] = []
        for q in re.findall(r'"([^"]+)"', _norm_q(sh["noi_dung"]).replace("'", "'")):
            hit = next((k for k in range(pos, len(snorm)) if snorm[k][0] == q), None)
            if hit is None:
                # lời có thể đã dùng sớm hơn (lặp hoặc sai thứ tự) hoặc không có trong kịch bản
                where = [k for k in range(len(snorm)) if snorm[k][0] == q]
                if where:
                    errs.append(f"clip {sh['clip']} shot {sh['shot']}: lời thoại '{q[:40]}' đã dùng trước đó hoặc sai thứ tự so với kịch bản ({snorm[where[0]][1]})")
                else:
                    errs.append(f"clip {sh['clip']} shot {sh['shot']}: lời thoại '{q[:50]}' không có nguyên văn trong kịch bản tập {n}")
                continue
            sh["thoai"].append(snorm[hit][1]); pos = hit + 1
    used = {i for sh in shots for i in sh["thoai"]}
    for q, did, sid in snorm:
        if did not in used:
            errs.append(f"dòng thoại {did} ('{q[:40]}') của kịch bản không có trong bảng")
    clips = {}
    for sh in shots:
        c = clips.setdefault(sh["clip"], {"clip": f"T{n}C{sh['clip']:02d}", "shots": [], "sec": 0.0, "thoai": [], "scenes": []})
        c["shots"].append(sh); c["sec"] += sh["sec"]; c["thoai"] += sh["thoai"]
        for did in sh["thoai"]:
            sid = next(s2 for q2, d2, s2 in snorm if d2 == did)
            if sid not in c["scenes"]:
                c["scenes"].append(sid)
    for c in clips.values():
        words_ = {it["id"]: words(it["text"]) for it, _ in script}
        for sh in c["shots"]:
            w = sum(words_[i] for i in sh["thoai"])
            if w and sh["sec"] + 1e-9 < w / 4.0:
                errs.append(f"{c['clip']} shot {sh['shot']}: {sh['sec']:g} s cho {w} từ thoại, cần ít nhất {w / 4.0:.1f} s (4 từ/giây là giới hạn nói được)")
        if not 4 <= c["sec"] <= 15 + 1e-9:
            errs.append(f"{c['clip']}: tổng {c['sec']:g} s ngoài khoảng 4 đến 15 s của một clip")
        if len(c["scenes"]) > 1:
            errs.append(f"{c['clip']}: thoại thuộc {len(c['scenes'])} cảnh ({', '.join(c['scenes'])}); một clip chỉ một địa điểm, chia lại")
    return {"clips": list(clips.values())}, errs


def render_dreamina(plan, errs, n):
    out = [f"BẢNG CHIA CLIP VÀ SHOT CỦA DREAMINA, TẬP {n} (đã đối chiếu với kịch bản)", "Clip | Shot | Giây | Loại shot | Dòng thoại"]
    tot = 0.0
    nshot = 0
    for c in plan["clips"]:
        for sh in c["shots"]:
            out.append(f"{c['clip']} | {sh['shot']} | {sh['sec']:g} | {sh['loai']} | {', '.join(sh['thoai']) or '-'}")
        tot += c["sec"]; nshot += len(c["shots"])
    nclip = len(plan["clips"])
    cuts = nshot - 1
    out.append(f"TỔNG (số liệu, không có ngưỡng): {nclip} clip, {nshot} shot, {tot:g} s, TB {tot / nshot:.1f} s mỗi shot, {cuts} cú cắt = {cuts / tot * 10:.2f} mỗi 10 s.")
    out.append("Dòng △: bảng viết bằng tiếng khác với kịch bản nên mình gán thủ công theo thứ tự (Sổ hành động).")
    out += [f"[ERROR] {x}" for x in errs]
    out.append("=> ĐẠT" if not errs else f"=> {len(errs)} lỗi")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("split"); p.add_argument("file"); p.add_argument("--outdir")
    p = sub.add_parser("parse"); p.add_argument("--script", required=True); p.add_argument("--out")
    p = sub.add_parser("report"); p.add_argument("--script", required=True); p.add_argument("--bio"); p.add_argument("--outline"); p.add_argument("--overview"); p.add_argument("--map"); p.add_argument("--out")
    p = sub.add_parser("episode"); p.add_argument("parsed"); p.add_argument("n", type=int)
    p = sub.add_parser("rows"); p.add_argument("parsed"); p.add_argument("--out")
    p = sub.add_parser("onscreen"); p.add_argument("parsed"); p.add_argument("--out")
    p = sub.add_parser("plan"); p.add_argument("parsed"); p.add_argument("n", type=int); p.add_argument("--nguong")
    p = sub.add_parser("dreamina"); p.add_argument("parsed"); p.add_argument("n", type=int); p.add_argument("--bang", required=True); p.add_argument("--out")
    a = ap.parse_args()

    if a.cmd == "split":
        b = split_blocks(read_text(a.file))
        if a.outdir:
            os.makedirs(a.outdir, exist_ok=True)
            for k, v in b.items():
                with open(os.path.join(a.outdir, k + ".txt"), "w", encoding="utf-8") as f:
                    f.write(v)
        print(json.dumps({k: {"ky_tu": len(v), "dong_dau": v.strip().splitlines()[0][:80] if v.strip() else ""} for k, v in b.items()}, ensure_ascii=False, indent=1))
    elif a.cmd == "parse":
        parsed = parse_script(read_text(a.script))
        txt = json.dumps(parsed, ensure_ascii=False, indent=1)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(txt); print("Đã ghi", a.out)
        else:
            print(txt)
    elif a.cmd == "report":
        parsed = parse_script(read_text(a.script))
        mp = json.load(open(a.map, encoding="utf-8")) if a.map else {}
        R = analyse(parsed, read_text(a.bio) if a.bio else "", read_text(a.outline) if a.outline else "", read_text(a.overview) if a.overview else "", mp)
        print(render_report(R))
        if a.out:
            json.dump({"parsed": parsed, "report": R}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("\nĐã ghi", a.out)
    elif a.cmd == "dreamina":
        d = json.load(open(a.parsed, encoding="utf-8"))
        plan, errs = dreamina_plan(d["parsed"] if "parsed" in d else d, a.n, read_text(a.bang))
        print(render_dreamina(plan, errs, a.n))
        if a.out:
            json.dump(plan, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("Đã ghi", a.out)
        sys.exit(1 if errs else 0)
    elif a.cmd == "plan":
        d = json.load(open(a.parsed, encoding="utf-8"))
        ng = json.load(open(a.nguong, encoding="utf-8")) if a.nguong else json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "nguong.json"), encoding="utf-8"))
        print(render_plan(d.get("parsed", d), a.n, ng))
    elif a.cmd == "episode":
        d = json.load(open(a.parsed, encoding="utf-8"))
        episode_view(d.get("parsed", d), a.n)
    elif a.cmd == "rows":
        d = json.load(open(a.parsed, encoding="utf-8"))
        rows = flat_rows(d.get("parsed", d))
        txt = json.dumps(rows, ensure_ascii=False, indent=1)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(txt); print("Đã ghi", a.out, len(rows), "dòng")
        else:
            print(txt)
    elif a.cmd == "onscreen":
        d = json.load(open(a.parsed, encoding="utf-8"))
        parsed = d.get("parsed", d)
        rows, n = [], 0
        for e in parsed["episodes"]:
            for s in e["scenes"]:
                for i in s["items"]:
                    if i["type"] in ("on_screen", "time_card"):
                        n += 1
                        rows.append({"ma": f"TXT-{n:02d}", "tap": e["n"], "canh": s["id"], "dong": i["id"],
                                     "loai": "Chữ trong cảnh" if i["type"] == "on_screen" else "Thẻ thời gian", "vat_mang_chu": "", "noi_dung": i["text"], "chuan_hoa": "", "co": ""})
        txt = json.dumps(rows, ensure_ascii=False, indent=1)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(txt); print("Đã ghi", a.out, len(rows), "dòng")
        else:
            print(txt)


if __name__ == "__main__":
    main()
